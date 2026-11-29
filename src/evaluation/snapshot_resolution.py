"""Resolución de manifiestos de instantánea desde el almacén (PR-5; alcance en `ARTIFACT_STORAGE_DECISION.md` §8.1).

El libro de calibración y el evaluador resuelven el manifiesto de un `SNAPSHOT_FROZEN` por RUTA (comportamiento
heredado, sin cambios) o por CLAVE (`manifest_key`) desde el almacén:

* Una referencia por clave se resuelve solo en el almacén y una por ruta solo en el repositorio: si la resolución
  falla, no se recurre al otro modo. En el modo por clave, `manifest_sha256` es obligatorio e igual a `manifest_key`.
* El blob por clave se lee con un lector YA CONSTRUIDO (inyectado) y se comprueba, por este orden: el límite de
  262 144 bytes inclusive, ANTES de analizar; que el SHA-256 de los bytes recibidos coincide con la clave; que son
  ASCII; el análisis estricto (sin claves JSON duplicadas, `NaN` ni `Infinity`, `-Infinity` incluido); la validación del
  manifiesto; y que los bytes coinciden byte por byte con `manifest_bytes()` del manifiesto validado. Estas exigencias
  se aplican solo al modo por clave.
* Se distinguen tres fallos: cadena de hashes rota (`LedgerIntegrityError`, en el libro, antes de resolver nada),
  falta de acceso al almacén (`ManifestUnverifiedError`) y blob ausente, corrupto o inválido en un almacén accesible
  (`ManifestError`). Solo se captura una lista cerrada de excepciones del almacén; el resto se propaga.

No deserializa nada, no escribe en el almacén ni en el libro, no cambia las comprobaciones de `BASE_TRAINED` y
`CALIBRATOR_TRAINED` y no desbloquea `ELEGIBLE`. Su fusión no autoriza registrar ningún `SNAPSHOT_FROZEN` real.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple

from src.evaluation.calibration_governance import (
    LedgerManifestResolver,
    ManifestError,
    ManifestUnverifiedError,
    manifest_bytes,
    sha256_hex,
    validate_snapshot_manifest,
)
from src.storage.artifact_store import (
    ArtifactIntegrityError,
    ArtifactNotFoundError,
    ArtifactReader,
    StoreConfigurationError,
)

logger = logging.getLogger(__name__)

# Límite inclusive: un blob de exactamente 262 144 bytes se acepta y uno de 262 145 se rechaza. Se aplica aquí porque
# el lector no expone su propio tope. Coincide con el tope de los demás blobs del almacén y no se aumenta.
MAX_SNAPSHOT_MANIFEST_BYTES = 262_144


def _reject_duplicates(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
    result: Dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ManifestError(f"manifiesto: clave JSON duplicada {key!r}")
        result[key] = value
    return result


def _reject_constant(name: str) -> Any:
    raise ManifestError(f"manifiesto: constante JSON no admitida {name!r}")


def parse_snapshot_manifest_blob(data: Any, *, manifest_key: str) -> Dict[str, Any]:
    """Valida los bytes de un manifiesto de instantánea leído por clave y devuelve el manifiesto.

    Orden: tipo, límite de tamaño (ANTES de analizar), SHA-256 de los bytes recibidos igual a `manifest_key`,
    ASCII, análisis estricto, `validate_snapshot_manifest` y comparación byte por byte con `manifest_bytes()`.
    Cualquier incumplimiento lanza `ManifestError`."""
    if type(data) is not bytes:
        raise ManifestError("manifiesto: el lector debe devolver exactamente bytes")
    if len(data) > MAX_SNAPSHOT_MANIFEST_BYTES:
        raise ManifestError(f"manifiesto de {len(data)} bytes: supera el máximo de {MAX_SNAPSHOT_MANIFEST_BYTES}")
    if sha256_hex(data) != manifest_key:
        raise ManifestError("manifiesto: el SHA-256 de los bytes recibidos no coincide con la clave solicitada")
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError as exc:
        raise ManifestError("manifiesto: no es ASCII") from exc
    try:
        manifest = json.loads(text, object_pairs_hook=_reject_duplicates, parse_constant=_reject_constant)
    except (ValueError, RecursionError) as exc:
        raise ManifestError(f"manifiesto ilegible: {type(exc).__name__}") from exc
    validate_snapshot_manifest(manifest)
    if manifest_bytes(manifest) != data:
        raise ManifestError("manifiesto: los bytes no coinciden byte por byte con manifest_bytes() del manifiesto validado")
    return manifest


class StoreManifestResolver:
    """Resuelve manifiestos por clave con un lector del almacén inyectado (solo lectura)."""

    def __init__(self, reader: ArtifactReader) -> None:
        if not isinstance(reader, ArtifactReader):
            raise TypeError("reader debe ser un ArtifactReader")
        self._reader = reader

    def resolve_key(self, manifest_key: str) -> Dict[str, Any]:
        try:
            data = self._reader.get(manifest_key)
        except StoreConfigurationError as exc:
            raise ManifestUnverifiedError(reason=f"el almacén no está accesible ({type(exc).__name__})") from None
        except (ArtifactNotFoundError, ArtifactIntegrityError) as exc:
            raise ManifestError(
                f"blob del manifiesto {manifest_key} ausente o corrupto en el almacén ({type(exc).__name__})"
            ) from None
        return parse_snapshot_manifest_blob(data, manifest_key=manifest_key)


def build_resolver(repo_root: Path, reader: Optional[ArtifactReader] = None) -> LedgerManifestResolver:
    """Resolutor del libro: por ruta en el repositorio y, si hay `reader`, por clave en el almacén. Sin `reader`, una
    entrada por clave queda sin verificar (`ManifestUnverifiedError`), nunca resuelta por ruta."""
    return LedgerManifestResolver(repo_root, None if reader is None else StoreManifestResolver(reader))


def open_manifest_reader_from_environment(environ: Optional[Mapping[str, str]] = None) -> Optional[ArtifactReader]:
    """Vista de solo lectura del almacén local de `PME_ARTIFACT_STORE_ROOT`, o `None` si la configuración no permite
    abrirlo (motivo en el log, sin rutas). Es el único punto de este módulo que consulta el entorno."""
    from src.storage.local_filesystem_store import LocalFilesystemStore  # perezoso: importar el módulo no abre nada

    try:
        store = LocalFilesystemStore.from_environment(max_blob_bytes=MAX_SNAPSHOT_MANIFEST_BYTES, environ=environ)
    except StoreConfigurationError as exc:
        logger.warning("almacén de manifiestos NO disponible: configuración: %s", type(exc).__name__)
        return None
    return store.reader()
