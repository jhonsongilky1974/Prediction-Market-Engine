"""Réplica verificada, auditoría por re-hash y restauración de blobs (alcance PR-1b; ver
`ARTIFACT_STORAGE_DECISION.md` §2 D18, §5 y §8).

Este módulo copia blobs de un almacén a otro, comprueba que la copia es COMPLETA y ÍNTEGRA y los restaura en un
almacén nuevo. Trabaja solo con las interfaces del contrato (`ArtifactReader` y `ArtifactStore`): no conoce rutas
ni formatos de artefacto y no deserializa nada.

Qué hace
--------
* `replicate`: verifica en el almacén de origen CADA clave pedida (relectura con hash) antes de escribir nada;
  copia cada blob a la réplica (que lo vuelve a verificar al publicarlo, sin sobrescribir) y publica AL FINAL un
  manifiesto de réplica: un documento canónico con las claves y los tamaños. Su clave es el SHA-256 de sus bytes.
* `audit`: relee el manifiesto y cada blob de la réplica y devuelve un informe por clave (OK, MISSING, CORRUPT o
  UNAVAILABLE). Solo es `recoverable` si el manifiesto es válido y TODAS las claves están y verifican. Con un lector
  de origen opcional compara también el origen. No escribe nada.
* `restore`: exige `audit` recuperable, copia cada blob a un almacén destino, vuelve a leerlo del destino y
  comprueba que son los mismos bytes. Si la réplica no es recuperable no escribe nada en el destino.

Lo que NO hace (límites declarados)
-----------------------------------
* **No demuestra que el medio sea independiente.** Una restauración correcta prueba el PROCEDIMIENTO y la
  integridad de los bytes; no prueba que la réplica sobreviva a la pérdida del equipo, del disco o de la cuenta
  (D11, D1). `independent_medium_verified` es siempre `False`.
* El almacén no tiene operación de listado (PR-1): las claves a proteger las aporta quien llama, y la clave del
  manifiesto debe guardarse FUERA de la réplica (por ejemplo en Git) porque es lo único que permite detectar que
  falta algo. No examina blobs de la réplica ausentes del manifiesto.
* No decide qué claves proteger (la clausura de un paquete de modelo no se calcula aquí), no limpia, no aplica
  retención (D10) y no implementa ningún backend remoto (D1, D23).
* Una restauración parcial deja blobs válidos (son direccionados por contenido) pero se informa como incompleta.
"""
from __future__ import annotations

import json
import os
import stat
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple, Union

from src.storage.artifact_store import (
    ArtifactIntegrityError,
    ArtifactNotFoundError,
    ArtifactReader,
    ArtifactStore,
    ArtifactStoreError,
    StoreConfigurationError,
    compute_key,
    validate_key,
)

MANIFEST_SCHEMA_VERSION = 1
MANIFEST_DOCUMENT_TYPE = "artifact_replica_manifest"
MAX_KEYS = 10_000
MAX_MANIFEST_BYTES = 2 * 1024 * 1024
MAX_KEYS_FILE_BYTES = 1024 * 1024

REPLICA_ROOT_ENV_VAR = "PME_ARTIFACT_REPLICA_ROOT"
PRIMARY_ROOT_ENV_VAR = "PME_ARTIFACT_STORE_ROOT"

OK = "OK"
MISSING = "MISSING"
CORRUPT = "CORRUPT"
UNAVAILABLE = "UNAVAILABLE"
INVALID = "INVALID"

_MANIFEST_KEYS = frozenset(("schema_version", "document_type", "entries"))
_ENTRY_KEYS = frozenset(("key", "size"))


class ReplicaError(ArtifactStoreError):
    """Base de los errores de réplica, auditoría y restauración (fail-closed)."""


class ReplicaRejected(ReplicaError):
    """Entrada inválida o precondición incumplida; no se escribió nada."""


class ReplicaNotRecoverableError(ReplicaError):
    """La réplica no permite recuperar todo lo que declara su manifiesto; no se escribió nada en el destino."""

    def __init__(self, message: str, report: "AuditReport") -> None:
        super().__init__(message)
        self.report = report


class ReplicaIncompleteError(ReplicaError):
    """La operación se interrumpió tras escribir parte de los blobs: `done` y `pending` son claves."""

    def __init__(self, message: str, done: Sequence[str], pending: Sequence[str]) -> None:
        super().__init__(message)
        self.done = tuple(done)
        self.pending = tuple(pending)


@dataclass(frozen=True)
class EntryStatus:
    key: str
    size: int
    replica: str
    primary: Optional[str] = None


@dataclass(frozen=True)
class AuditReport:
    manifest_key: str
    manifest_status: str
    entries: Tuple[EntryStatus, ...]
    recoverable: bool
    independent_medium_verified: bool = False  # siempre falso: el código no puede demostrarlo

    def problems(self) -> List[EntryStatus]:
        return [entry for entry in self.entries if entry.replica != OK]


@dataclass(frozen=True)
class ReplicationResult:
    manifest_key: str
    entries: int
    total_bytes: int
    newly_copied: int
    already_present: int


@dataclass(frozen=True)
class RestoreResult:
    manifest_key: str
    restored: int
    total_bytes: int


# --- claves y manifiesto -----------------------------------------------------------------------------------------


def normalize_keys(keys: Iterable[Any]) -> List[str]:
    """Claves válidas, sin repetir y en orden; entre 1 y `MAX_KEYS`. Un duplicado o una clave inválida se rechaza."""
    if isinstance(keys, (str, bytes)):
        raise ReplicaRejected("las claves deben ser un iterable de claves, no un texto")
    ordered: List[str] = []
    seen = set()
    for item in keys:
        try:
            key = validate_key(item)
        except ArtifactStoreError as exc:
            raise ReplicaRejected("hay una clave inválida en la lista") from exc
        if key in seen:
            raise ReplicaRejected("hay una clave repetida en la lista")
        seen.add(key)
        ordered.append(key)
        if len(ordered) > MAX_KEYS:
            raise ReplicaRejected(f"hay más de {MAX_KEYS} claves")
    if not ordered:
        raise ReplicaRejected("la lista de claves está vacía")
    return sorted(ordered)


def serialize_manifest(entries: Sequence[Tuple[str, int]]) -> bytes:
    document = {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "document_type": MANIFEST_DOCUMENT_TYPE,
        "entries": [{"key": key, "size": size} for key, size in entries],
    }
    return json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")


def _reject_duplicate_keys(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
    result: Dict[str, Any] = {}
    for name, value in pairs:
        if name in result:
            raise ValueError("clave duplicada en el JSON")
        result[name] = value
    return result


def _reject_constant(name: str) -> Any:
    raise ValueError("constante no admitida en el JSON")


def parse_manifest(data: bytes) -> List[Tuple[str, int]]:
    """Lectura estricta: JSON canónico exacto, claves del esquema, entradas ordenadas, sin repetidos."""
    if type(data) is not bytes or len(data) == 0 or len(data) > MAX_MANIFEST_BYTES:
        raise ReplicaRejected("el manifiesto de réplica está vacío o supera el tamaño máximo")
    try:
        document = json.loads(data.decode("ascii"), object_pairs_hook=_reject_duplicate_keys, parse_constant=_reject_constant)
    except (UnicodeDecodeError, ValueError, RecursionError) as exc:
        raise ReplicaRejected("el manifiesto de réplica no es un JSON válido") from exc
    if not isinstance(document, dict) or set(document) != _MANIFEST_KEYS:
        raise ReplicaRejected("el manifiesto de réplica no tiene los campos del esquema")
    if document["schema_version"] != MANIFEST_SCHEMA_VERSION or type(document["schema_version"]) is not int:
        raise ReplicaRejected("versión de esquema del manifiesto de réplica no admitida")
    if document["document_type"] != MANIFEST_DOCUMENT_TYPE:
        raise ReplicaRejected("tipo de documento del manifiesto de réplica no admitido")
    raw_entries = document["entries"]
    if not isinstance(raw_entries, list) or not 1 <= len(raw_entries) <= MAX_KEYS:
        raise ReplicaRejected("el manifiesto de réplica no tiene entre 1 y el máximo de entradas")
    entries: List[Tuple[str, int]] = []
    for raw in raw_entries:
        if not isinstance(raw, dict) or set(raw) != _ENTRY_KEYS:
            raise ReplicaRejected("una entrada del manifiesto de réplica no tiene los campos del esquema")
        size = raw["size"]
        if type(size) is not int or size < 0:
            raise ReplicaRejected("el tamaño de una entrada del manifiesto de réplica no es un entero válido")
        try:
            entries.append((validate_key(raw["key"]), size))
        except ArtifactStoreError as exc:
            raise ReplicaRejected("una clave del manifiesto de réplica es inválida") from exc
    if [key for key, _ in entries] != sorted({key for key, _ in entries}):
        raise ReplicaRejected("las entradas del manifiesto de réplica no están ordenadas o hay claves repetidas")
    if serialize_manifest(entries) != data:
        raise ReplicaRejected("el manifiesto de réplica no está en forma canónica")
    return entries


# --- sondeo ------------------------------------------------------------------------------------------------------


def _probe(reader: ArtifactReader, key: str, size: int) -> str:
    try:
        data = reader.get(key)
    except ArtifactNotFoundError:
        return MISSING
    except ArtifactIntegrityError:
        return CORRUPT
    except StoreConfigurationError:
        return UNAVAILABLE
    return OK if len(data) == size else CORRUPT


def _read_manifest(replica: ArtifactReader, manifest_key: Any) -> Tuple[str, List[Tuple[str, int]]]:
    """`(estado, entradas)`; entradas vacías salvo si el estado es OK. Nunca lanza por un fallo esperado."""
    try:
        key = validate_key(manifest_key)
    except ArtifactStoreError:
        return INVALID, []
    try:
        data = replica.get(key)
    except ArtifactNotFoundError:
        return MISSING, []
    except ArtifactIntegrityError:
        return CORRUPT, []
    except StoreConfigurationError:
        return UNAVAILABLE, []
    try:
        return OK, parse_manifest(data)
    except ReplicaRejected:
        return INVALID, []


# --- operaciones -------------------------------------------------------------------------------------------------


def replicate(primary: ArtifactReader, replica: ArtifactStore, keys: Iterable[Any]) -> ReplicationResult:
    """Copia `keys` de `primary` a `replica` y publica el manifiesto al final. Devuelve la clave del manifiesto.

    Primero relee y verifica en el origen CADA clave: si falta o está corrupta, no se escribe nada en la réplica."""
    ordered = normalize_keys(keys)
    sizes: Dict[str, int] = {}
    for key in ordered:
        try:
            sizes[key] = len(primary.get(key))
        except ArtifactStoreError as exc:
            raise ReplicaRejected(f"el origen no entrega íntegra la clave {key[:12]}…: {type(exc).__name__}") from exc
    done: List[str] = []
    newly = already = 0
    try:
        for key in ordered:
            data = primary.get(key)
            existed = replica.exists(key)
            if replica.put(data) != key or replica.get(key) != data:
                raise ReplicaError("la réplica no devolvió los mismos bytes publicados")
            done.append(key)
            if existed:
                already += 1
            else:
                newly += 1
        manifest = serialize_manifest([(key, sizes[key]) for key in ordered])
        manifest_key = replica.put(manifest)
        if manifest_key != compute_key(manifest) or replica.get(manifest_key) != manifest:
            raise ReplicaError("la réplica no devolvió el manifiesto publicado")
    except ArtifactStoreError as exc:
        raise ReplicaIncompleteError(
            f"la réplica quedó incompleta ({type(exc).__name__}); no hay manifiesto: no es recuperable",
            done, [key for key in ordered if key not in done],
        ) from exc
    return ReplicationResult(manifest_key, len(ordered), sum(sizes.values()), newly, already)


def audit(
    replica: ArtifactReader, manifest_key: Any, *, primary: Optional[ArtifactReader] = None
) -> AuditReport:
    """Informe de solo lectura. `recoverable` exige manifiesto válido y todas las claves OK en la réplica."""
    status, entries = _read_manifest(replica, manifest_key)
    key_text = manifest_key if isinstance(manifest_key, str) else ""
    if status != OK:
        return AuditReport(key_text, status, (), False)
    report = []
    for key, size in entries:
        report.append(
            EntryStatus(key, size, _probe(replica, key, size), None if primary is None else _probe(primary, key, size))
        )
    recoverable = all(item.replica == OK for item in report)
    return AuditReport(key_text, OK, tuple(report), recoverable)


def restore(replica: ArtifactReader, manifest_key: Any, target: ArtifactStore) -> RestoreResult:
    """Restaura en `target` todo lo que declara el manifiesto. Sin réplica recuperable no escribe nada."""
    report = audit(replica, manifest_key)
    if not report.recoverable:
        raise ReplicaNotRecoverableError(
            f"la réplica NO es recuperable (manifiesto {report.manifest_status}, "
            f"{len(report.problems())} entradas con problemas); no se escribió nada en el destino", report,
        )
    done: List[str] = []
    total = 0
    keys = [entry.key for entry in report.entries]
    try:
        for key in keys:
            data = replica.get(key)
            if target.put(data) != key or target.get(key) != data:
                raise ReplicaError("el destino no devolvió los mismos bytes restaurados")
            done.append(key)
            total += len(data)
    except ArtifactStoreError as exc:
        raise ReplicaIncompleteError(
            f"la restauración quedó incompleta ({type(exc).__name__})", done, [k for k in keys if k not in done],
        ) from exc
    return RestoreResult(report.manifest_key, len(keys), total)


# --- raíces locales (la capa que conoce rutas) -------------------------------------------------------------------


def resolve_root_from_environment(name: str, environ: Optional[Mapping[str, str]] = None) -> str:
    source = os.environ if environ is None else environ
    value = source.get(name)
    if not isinstance(value, str) or value == "":
        raise StoreConfigurationError(f"{name} no está definida o está vacía")
    return value


def _ancestry_identities(path: Union[str, "os.PathLike[str]"]) -> set:
    """`(st_dev, st_ino)` del directorio y de todos sus ancestros; un error de acceso rechaza (fail-closed)."""
    identities = set()
    current = Path(os.fspath(path)).resolve(strict=True)
    while True:
        info = os.stat(current)
        identities.add((info.st_dev, info.st_ino))
        if current.parent == current:
            return identities
        current = current.parent


def assert_disjoint_roots(first: Union[str, "os.PathLike[str]"], second: Union[str, "os.PathLike[str]"]) -> None:
    """Rechaza raíces iguales o anidadas, decidiendo por identidad física (no por texto)."""
    try:
        a, b = Path(os.fspath(first)).resolve(strict=True), Path(os.fspath(second)).resolve(strict=True)
        ids_a, ids_b = _ancestry_identities(a), _ancestry_identities(b)
        info_a, info_b = os.stat(a), os.stat(b)
    except (OSError, RuntimeError, ValueError) as exc:
        raise ReplicaRejected("no se pudieron comprobar las raíces (deben existir y ser accesibles)") from exc
    if (info_a.st_dev, info_a.st_ino) in ids_b or (info_b.st_dev, info_b.st_ino) in ids_a:
        raise ReplicaRejected("las raíces no pueden ser la misma ni estar una dentro de la otra")


def same_filesystem(first: Union[str, "os.PathLike[str]"], second: Union[str, "os.PathLike[str]"]) -> bool:
    """`True` si ambos directorios están en el mismo dispositivo: entonces la réplica NO es un medio distinto."""
    try:
        return os.stat(first).st_dev == os.stat(second).st_dev
    except OSError as exc:
        raise ReplicaRejected("no se pudo comprobar el dispositivo de una raíz") from exc


def open_local_store(root: Union[str, "os.PathLike[str]"], *, max_blob_bytes: int):
    """Almacén local sobre `root` (absoluta, preexistente y fuera del repositorio: lo exige el propio almacén)."""
    from src.storage.local_filesystem_store import LocalFilesystemStore

    return LocalFilesystemStore(root, max_blob_bytes=max_blob_bytes)


def read_keys_file(path: Union[str, "os.PathLike[str]"]) -> List[str]:
    """Una clave por línea, sin líneas en blanco ni comentarios; archivo regular de hasta `MAX_KEYS_FILE_BYTES`."""
    try:
        info = os.lstat(path)
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_KEYS_FILE_BYTES:
            raise ReplicaRejected("el archivo de claves no es un archivo regular o es demasiado grande")
        text = Path(path).read_bytes().decode("ascii")
    except (OSError, UnicodeDecodeError) as exc:
        raise ReplicaRejected("no se pudo leer el archivo de claves") from exc
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines
