"""Congelado y verificación de una copia completa de una base SQLite, con su acta (PR-6a; contrato en
`ARTIFACT_STORAGE_DECISION.md` §8.2).

`freeze(source, dest)` crea un destino NUEVO fuera del repositorio con exactamente `frozen.db` (0444, un enlace) y
`freeze_record.json`. `verify(dest)` comprueba, sin escribir, que ambos archivos son coherentes.

* El origen se abre solo con una URI `mode=ro` (sin `immutable` ni `nolock`) y sobre él solo se ejecuta la API de
  backup: ninguna consulta, `journal_mode`, `checkpoint` ni recuperación, y nunca un reintento en escritura. En un
  origen WAL, SQLite puede crear o modificar su `-shm`.
* El plazo acota SOLO la espera por bloqueos. No hay límite total: la copia en curso, `integrity_check`, los
  recuentos, los hashes y `fsync` no se interrumpen por plazo.
* Nada se publica renombrando ni sobrescribiendo: solo `mkdir`, creación exclusiva y enlaces físicos que no siguen
  enlaces simbólicos; si la plataforma no lo admite, no se publica.
* Solo se retira lo que ESTA ejecución creó: un temporal cuya identidad no se confirmó (nombre ya ocupado, sustituido)
  y cualquier contenido ajeno se conservan y se informan. La copia temporal se crea vacía y en exclusiva, su identidad
  se toma del descriptor de creación (abierto hasta el final) y debe coincidir antes de escribir en ella, de calcular
  el acta, de publicarla y de retirarla. Excepción: los tres auxiliares conocidos de SQLite, cuya identidad no puede
  confirmarse, se retiran por nombre solo dentro del temporal propio. Ninguna comprobación es atómica con lo que sigue.
* Errores: `FreezeRejected` (código 2, fallo previsto sin copia publicada) y `FreezeIncomplete` (código 4, fallo
  posterior a publicar la copia que se logra reportar). Una excepción inesperada o una interrupción capturable ANTES
  de publicar la copia se propaga tras intentar la limpieza; DESPUÉS, mientras la función la capture, se convierte en
  `FreezeIncomplete`. Quien opera no usa un destino sin haber recibido un código 0.
* El destino es privado y de uso exclusivo mientras dura `freeze`. La comprobación de identidad del acta y su borrado
  NO son atómicos.

`verify` comprueba consistencia: no infiere el código de salida de la ejecución original ni acredita durabilidad. No
escribe en el almacén ni en el libro, no entrena y no desbloquea nada.
"""
from __future__ import annotations

import errno
import json
import math
import os
import re
import secrets
import sqlite3
import stat
import subprocess
import sys
import time
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Mapping, Optional, Tuple

from config.settings import PROJECT_ROOT
from src.evaluation.calibration_governance import GovernanceError, canonical_json, sha256_file, sha256_hex
from src.storage.history_repository import HISTORY_SCHEMA_SQL

DB_NAME = "frozen.db"
RECORD_NAME = "freeze_record.json"
FINAL_NAMES = frozenset((DB_NAME, RECORD_NAME))
AUXILIARY_SUFFIXES = ("-journal", "-wal", "-shm")
REQUIRED_TABLES = ("event_snapshots", "feature_snapshots", "event_results")

DEFAULT_LOCK_WAIT_SECONDS = 60.0
RETRY_SLEEP_SECONDS = 0.1
_SQLITE_BUSY, _SQLITE_LOCKED = 5, 6  # Python 3.9 no expone las constantes

RECORD_SCHEMA_VERSION = 1
RECORD_DOCUMENT_TYPE = "sqlite_freeze_record"
RECORD_METHOD = "sqlite_backup_api"
MAX_RECORD_BYTES = 65_536  # inclusive
_FROZEN_AT_FORMAT = "%Y-%m-%dT%H:%M:%S.%fZ"
_FROZEN_AT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{6}Z")
_SQLITE_VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
_HEX64 = re.compile(r"[0-9a-f]{64}")
_HEX40 = re.compile(r"[0-9a-f]{40}")
_RECORD_KEYS = frozenset((
    "schema_version", "document_type", "method", "sqlite_version", "db_size_bytes", "db_sha256", "integrity_check",
    "table_rows", "frozen_at_utc", "git_commit", "git_tree_clean",
))
_SCHEMA_QUERY = "SELECT type, name, tbl_name, sql FROM sqlite_master"


class FreezeRejected(Exception):
    """Fallo previsto sin copia publicada (`freeze`), o verificación no superada (`verify`). Código 2."""


class FreezeIncomplete(Exception):
    """La copia ya estaba publicada y la ejecución no terminó. Código 4: ese destino no se usa en el flujo gobernado."""

    def __init__(self, cause: BaseException, notes: List[str], remaining: List[str]) -> None:
        self.cause = cause
        self.notes = tuple(notes)
        self.remaining = tuple(remaining)
        parts = [f"congelado INCOMPLETO: {type(cause).__name__}: {cause}"]
        parts.extend(self.notes)
        parts.append("quedó en el destino: " + (", ".join(self.remaining) if self.remaining else "nada"))
        super().__init__(". ".join(parts))


class _LockWaitExpired(FreezeRejected):
    pass


class _NotOwned(FreezeRejected):
    """No consta que esta ejecución creara ese objeto: se conserva."""


@dataclass(frozen=True)
class FreezeResult:
    destination: Path
    record: Dict[str, Any]


# ---------------------------------------------------------------------
# Operaciones de archivo (envoltorios propios: puntos de inyección de las pruebas)
# ---------------------------------------------------------------------


def _lstat(path: Path) -> os.stat_result:
    return os.lstat(path)


def _link(source: Path, destination: Path) -> None:
    """Enlace físico que no sobrescribe (falla si el nombre está ocupado) ni sigue enlaces simbólicos: si `source` se
    sustituyó por uno, se enlaza el propio enlace y su destino no se toca. Sin alternativa si no se admite."""
    try:
        os.link(source, destination, follow_symlinks=False)
    except NotImplementedError as exc:
        raise FreezeRejected("la plataforma no permite enlazar sin seguir enlaces simbólicos: no se publica") from exc


def _unlink(path: Path) -> None:
    os.unlink(path)


def _rmdir(path: Path) -> None:
    os.rmdir(path)


def _mkdir(path: Path) -> None:
    os.mkdir(path, 0o700)  # falla si ya existe: nunca reutiliza un directorio


def _chmod_read_only(descriptor: int) -> None:
    os.fchmod(descriptor, 0o444)  # por el descriptor: nunca cambia los permisos de otro archivo


def _create_exclusive(path: Path) -> int:
    return os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)


def _write_all(descriptor: int, data: bytes) -> None:
    view = memoryview(data)
    while view:
        view = view[os.write(descriptor, view):]


def _fsync_descriptor(descriptor: int) -> None:
    os.fsync(descriptor)


def _fsync_copy(descriptor: int) -> None:
    os.fsync(descriptor)


def _fsync_path(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _identity(info: os.stat_result) -> Tuple[int, int]:
    return info.st_dev, info.st_ino


def _descriptor_identity(descriptor: int) -> Tuple[int, int]:
    return _identity(os.fstat(descriptor))


def _exists_and_is_own(path: Path, identity: Optional[Tuple[int, int]]) -> bool:
    """`False` si no hay nada en `path`; `True` si lo que hay es lo que esta ejecución creó. En otro caso (identidad
    no confirmada o distinta) lanza `_NotOwned`. Comprobar y borrar después NO es atómico."""
    try:
        info = _lstat(path)
    except FileNotFoundError:
        return False
    if identity is None or _identity(info) != identity:
        raise _NotOwned(f"{path.name} no consta como creado por esta ejecución: se conserva")
    return True


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _listing(directory: Path) -> List[str]:
    try:
        return sorted(os.listdir(directory))
    except FileNotFoundError:
        return []
    except OSError as exc:
        return [f"(destino ilegible: {errno.errorcode.get(exc.errno or 0, 'OSError')})"]


def _warn(message: str) -> None:
    print(message, file=sys.stderr, flush=True)


# ---------------------------------------------------------------------
# Git y destino
# ---------------------------------------------------------------------


def _git_run(repo_root: Path, *args: str) -> subprocess.CompletedProcess:
    environment = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    environment["GIT_NO_REPLACE_OBJECTS"] = "1"
    return subprocess.run(
        ["git", "--no-optional-locks", "-C", str(repo_root), *args], capture_output=True, check=False, env=environment
    )


def read_git_state(repo_root: Path) -> Tuple[str, bool]:
    """`(HEAD, árbol_limpio)` del repositorio cuya raíz es EXACTAMENTE `repo_root`. Un árbol sucio no se rechaza."""

    def query(*args: str) -> str:
        try:
            result = _git_run(repo_root, *args)
        except OSError as exc:
            raise FreezeRejected(f"Git no está disponible ({type(exc).__name__})") from exc
        if result.returncode != 0:
            raise FreezeRejected(f"falló la consulta de Git {args[0]!r} (código {result.returncode})")
        return result.stdout.decode("utf-8", errors="replace")

    top = query("rev-parse", "--show-toplevel").strip()
    try:
        if not os.path.samefile(top, repo_root):
            raise FreezeRejected("la raíz del código no es la raíz de un repositorio Git")
    except OSError as exc:
        raise FreezeRejected("no se pudo comprobar la raíz del repositorio Git") from exc
    commit = query("rev-parse", "--verify", "HEAD^{commit}").strip()
    if _HEX40.fullmatch(commit) is None:
        raise FreezeRejected("Git no devolvió un commit de 40 caracteres hexadecimales")
    return commit, query("status", "--porcelain", "--untracked-files=all") == ""


def _assert_outside_repository(candidate: Path, repo_root: Path) -> None:
    """Criterio de D3: ni `candidate` ni un ancestro ES físicamente (`st_dev`, `st_ino`) la raíz del repositorio.
    Los componentes inexistentes se saltan; cualquier otro error rechaza."""
    try:
        repository = _identity(os.stat(repo_root))
    except OSError as exc:
        raise FreezeRejected("no se pudo comprobar la raíz del repositorio") from exc
    for current in (candidate, *candidate.parents):
        try:
            info = os.stat(current)
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError as exc:
            raise FreezeRejected("no se pudo comprobar que el destino esté fuera del repositorio") from exc
        if _identity(info) == repository:
            raise FreezeRejected("el destino no puede ser el repositorio ni estar dentro de él")


def _check_destination(dest: Any, repo_root: Path) -> Path:
    """Ruta física del destino NUEVO: absoluta, con padre existente, sin existir de ninguna forma y fuera del repo."""
    text = os.fspath(dest)
    if not os.path.isabs(text):
        raise FreezeRejected("el destino debe ser una ruta absoluta")
    raw = Path(text)
    if raw.name in ("", "..") or os.path.lexists(raw):
        raise FreezeRejected("el destino ya existe o no es un nombre de directorio nuevo")
    try:
        parent = raw.parent.resolve(strict=True)
    except (OSError, RuntimeError, ValueError) as exc:
        raise FreezeRejected("el directorio padre del destino no existe o no se puede resolver") from exc
    if not parent.is_dir():
        raise FreezeRejected("el padre del destino no es un directorio")
    target = parent / raw.name
    if os.path.lexists(target):
        raise FreezeRejected("el destino ya existe")
    _assert_outside_repository(target, repo_root)
    return target


def _resolve_source(source: Any) -> Path:
    try:
        resolved = Path(os.fspath(source)).resolve(strict=True)
    except (OSError, RuntimeError, ValueError) as exc:
        raise FreezeRejected("el origen no existe o no se puede resolver") from exc
    if not resolved.is_file():
        raise FreezeRejected("el origen no es un archivo regular")
    return resolved


# ---------------------------------------------------------------------
# SQLite
# ---------------------------------------------------------------------


@contextmanager
def _read_only(path: Path) -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0)
    try:
        yield connection
    finally:
        connection.close()


def _backup(
    source: Path,
    staged: Path,
    lock_wait_seconds: float,
    clock: Callable[[], float],
    on_progress: Optional[Callable[[int], None]],
    confirm_target: Callable[[], None],
) -> str:
    """Copia en un solo paso sobre el archivo YA creado y devuelve `frozen_at_utc`. Deja la copia en modo de diario
    `delete`. `mode=rw` impide que SQLite cree otro archivo, y `confirm_target` se comprueba antes de escribir."""
    with _read_only(source) as origin:
        target = sqlite3.connect(staged.as_uri() + "?mode=rw", uri=True)
        try:
            confirm_target()  # lo que SQLite abrió es el archivo que creó esta ejecución
            started = clock()

            def progress(status: int, remaining: int, total: int) -> None:
                if on_progress is not None:
                    on_progress(status)
                # Solo se aborta mientras está ocupado o bloqueado: un paso terminado nunca se aborta.
                if status in (_SQLITE_BUSY, _SQLITE_LOCKED) and clock() - started >= lock_wait_seconds:
                    raise _LockWaitExpired(f"se agotó la espera por bloqueos del origen ({lock_wait_seconds} s)")

            origin.backup(target, pages=-1, progress=progress, sleep=RETRY_SLEEP_SECONDS)
            frozen_at = _utc_now().strftime(_FROZEN_AT_FORMAT)
            mode = target.execute("PRAGMA journal_mode=DELETE").fetchone()
            if mode is None or mode[0] != "delete":
                raise FreezeRejected("no se pudo fijar el modo de diario `delete` en la copia")
        finally:
            target.close()
    return frozen_at


def _check_header(path: Path) -> None:
    with open(path, "rb") as handle:
        header = handle.read(20)
    if len(header) < 20 or not header.startswith(b"SQLite format 3\x00"):
        raise FreezeRejected("la copia no tiene cabecera de SQLite")
    if header[18:20] != b"\x01\x01":
        raise FreezeRejected("la copia está en modo WAL o en un formato no admitido")


def required_schema() -> frozenset:
    """Los 12 objetos `(tipo, nombre, tabla, sql)` que SQLite registra al ejecutar `HISTORY_SCHEMA_SQL`."""
    reference = sqlite3.connect(":memory:")
    try:
        reference.executescript(HISTORY_SCHEMA_SQL)
        rows = reference.execute(_SCHEMA_QUERY).fetchall()
    finally:
        reference.close()
    return frozenset(tuple(row) for row in rows if not row[1].startswith("sqlite_"))


def _inspect(path: Path) -> Dict[str, int]:
    """Integridad, esquema requerido y filas por tabla, con una conexión de solo lectura."""
    with _read_only(path) as connection:
        if connection.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise FreezeRejected("la copia no supera `integrity_check`")
        present = {tuple(row) for row in connection.execute(_SCHEMA_QUERY).fetchall()}
        missing = sorted(row[1] for row in required_schema() - present)
        if missing:
            raise FreezeRejected(f"esquema requerido ausente o con otra definición: {', '.join(missing)}")
        tables = [row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()]
        counts: Dict[str, int] = {}
        for name in sorted(tables):
            if name.startswith("sqlite_"):
                continue
            quoted = '"' + name.replace('"', '""') + '"'
            counts[name] = connection.execute(f"SELECT COUNT(*) FROM {quoted}").fetchone()[0]
    return counts


# ---------------------------------------------------------------------
# Acta
# ---------------------------------------------------------------------


def _validate_record(record: Any) -> Dict[str, Any]:
    def require(condition: bool, what: str) -> None:
        if not condition:
            raise FreezeRejected(f"acta no válida: {what}")

    def text(key: str, pattern: "re.Pattern[str]") -> None:
        require(type(record[key]) is str and pattern.fullmatch(record[key]) is not None, key)

    require(type(record) is dict and set(record) == _RECORD_KEYS, "claves distintas de las exigidas")
    require(type(record["schema_version"]) is int and record["schema_version"] == RECORD_SCHEMA_VERSION, "schema_version")
    require(record["document_type"] == RECORD_DOCUMENT_TYPE, "document_type")
    require(record["method"] == RECORD_METHOD, "method")
    text("sqlite_version", _SQLITE_VERSION)
    require(type(record["db_size_bytes"]) is int and record["db_size_bytes"] > 0, "db_size_bytes")
    text("db_sha256", _HEX64)
    require(record["integrity_check"] == "ok", "integrity_check")
    rows = record["table_rows"]
    require(type(rows) is dict, "table_rows")
    require(all(type(count) is int and count >= 0 for count in rows.values()), "table_rows: recuento")
    require(not any(name.startswith("sqlite_") for name in rows), "table_rows: tabla reservada")
    require(all(name in rows for name in REQUIRED_TABLES), "table_rows: faltan tablas requeridas")
    text("frozen_at_utc", _FROZEN_AT)
    try:
        datetime.strptime(record["frozen_at_utc"], _FROZEN_AT_FORMAT)
    except ValueError as exc:
        raise FreezeRejected("acta no válida: frozen_at_utc no es una fecha real") from exc
    text("git_commit", _HEX40)
    require(type(record["git_tree_clean"]) is bool, "git_tree_clean")
    return record


def serialize_record(record: Mapping[str, Any]) -> bytes:
    """Bytes canónicos de un acta válida, sin salto de línea final y dentro del tope."""
    validated = _validate_record(dict(record))
    try:
        data = canonical_json(validated)
    except GovernanceError as exc:
        raise FreezeRejected(f"acta no serializable: {exc}") from exc
    if len(data) > MAX_RECORD_BYTES:
        raise FreezeRejected(f"acta de {len(data)} bytes: supera el máximo de {MAX_RECORD_BYTES}")
    return data


def _reject_duplicates(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
    result: Dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise FreezeRejected(f"acta no válida: clave duplicada {key!r}")
        result[key] = value
    return result


def _reject_number(value: str) -> Any:
    raise FreezeRejected(f"acta no válida: número no admitido {value!r}")


def parse_record(data: bytes) -> Dict[str, Any]:
    """Lectura estricta: tope antes de analizar, sin duplicados ni decimales y bytes idénticos a la forma canónica."""
    if len(data) > MAX_RECORD_BYTES:
        raise FreezeRejected(f"acta de más de {MAX_RECORD_BYTES} bytes")
    try:
        record = json.loads(
            data.decode("ascii"), object_pairs_hook=_reject_duplicates, parse_float=_reject_number,
            parse_constant=_reject_number,
        )
    except (ValueError, RecursionError) as exc:  # UnicodeDecodeError es un ValueError
        raise FreezeRejected(f"acta ilegible: {type(exc).__name__}") from exc
    if serialize_record(_validate_record(record)) != data:
        raise FreezeRejected("acta no válida: los bytes no son la forma canónica")
    return record


# ---------------------------------------------------------------------
# Congelado
# ---------------------------------------------------------------------


class _Run:
    """Lo que esta ejecución ha creado, para limpiar solo lo propio."""

    def __init__(self) -> None:
        self.dest: Optional[Path] = None
        self.dest_created = False
        self.staging: Optional[Path] = None
        self.staging_identity: Optional[Tuple[int, int]] = None
        self.staged_identity: Optional[Tuple[int, int]] = None
        self.staged_descriptor: Optional[int] = None
        self.record_temp: Optional[Path] = None
        self.record_identity: Optional[Tuple[int, int]] = None

    def copy_published(self) -> bool:
        """La fase se decide por lo que hay en el destino (¿es el archivo que esta ejecución enlazó?), no por una
        marca interna. Si no puede comprobarse, se supone publicada (resultado más restrictivo)."""
        if self.dest is None or self.staged_identity is None:
            return False
        try:
            info = _lstat(self.dest / DB_NAME)
        except FileNotFoundError:
            return False
        except OSError:
            return True
        return _identity(info) == self.staged_identity

    def require_staged_copy(self) -> None:
        """La copia temporal sigue siendo el archivo que esta ejecución creó; si no, se detiene sin tocarlo."""
        assert self.staging is not None
        path = self.staging / DB_NAME
        if not _exists_and_is_own(path, self.staged_identity):
            raise _NotOwned(f"{DB_NAME} temporal ha desaparecido")

    def release(self) -> None:
        """Cierra el descriptor de la copia, ya sin conexiones SQLite abiertas (cerrarlo antes soltaría sus
        bloqueos). Mientras estuvo abierto, su inodo no pudo reutilizarse."""
        if self.staged_descriptor is not None:
            descriptor, self.staged_descriptor = self.staged_descriptor, None
            try:
                os.close(descriptor)
            except OSError:
                pass

    def remove_staging(self) -> None:
        """Retira el directorio temporal propio. La copia, solo si su identidad coincide; si falta o no coincide, se
        conserva y no se retira nada más. Los tres auxiliares de SQLite, por nombre y solo dentro de un temporal cuya
        identidad esté confirmada. Cualquier otro contenido se conserva, y entonces `rmdir` falla."""
        if self.staging is None or not _exists_and_is_own(self.staging, self.staging_identity):
            return
        copy = self.staging / DB_NAME
        if _exists_and_is_own(copy, self.staged_identity):
            _unlink(copy)
        for suffix in AUXILIARY_SUFFIXES:
            auxiliary = self.staging / (DB_NAME + suffix)
            if os.path.lexists(auxiliary):
                _unlink(auxiliary)
        _rmdir(self.staging)

    def remove_record_temp(self) -> None:
        if self.record_temp is not None and _exists_and_is_own(self.record_temp, self.record_identity):
            _unlink(self.record_temp)

    def _remove_temporaries(self, notes: List[str]) -> None:
        for label, remove in (("el temporal del acta", self.remove_record_temp), ("el directorio temporal", self.remove_staging)):
            try:
                remove()
            except _NotOwned as exc:
                notes.append(f"no se retiró {label}: {exc}")
            except Exception as exc:  # una interrupción nueva (BaseException) sí se propaga: sin garantías
                notes.append(f"no se pudo retirar {label} ({type(exc).__name__})")

    def clean_before_publication(self) -> List[str]:
        notes: List[str] = []
        self._remove_temporaries(notes)
        if self.dest_created and self.dest is not None:
            try:
                _rmdir(self.dest)  # nunca recursivo: solo si quedó vacío
            except FileNotFoundError:
                pass
            except Exception as exc:
                notes.append(f"no se retiró el destino ({type(exc).__name__}; solo se retira si queda vacío)")
        return notes

    def _withdraw_record(self, notes: List[str]) -> None:
        """Retira el acta SOLO si su identidad es la del temporal que esta ejecución creó. La comprobación y el
        borrado no son atómicos: se opera bajo el uso exclusivo del destino."""
        assert self.dest is not None
        path = self.dest / RECORD_NAME
        try:
            info = _lstat(path)
        except FileNotFoundError:
            return
        except Exception as exc:
            notes.append(f"no se pudo confirmar la identidad de {RECORD_NAME} ({type(exc).__name__}): se conserva")
            return
        if self.record_identity is None or _identity(info) != self.record_identity:
            notes.append(f"{RECORD_NAME} no es el acta que enlazó esta ejecución (no publicó su acta o fue sustituida): se conserva")
            return
        try:
            _unlink(path)
            _fsync_path(self.dest)
        except Exception as exc:
            notes.append(f"no se pudo retirar o sincronizar la retirada del acta ({type(exc).__name__})")

    def abort_after_publication(self) -> List[str]:
        notes: List[str] = []
        self._withdraw_record(notes)
        self._remove_temporaries(notes)
        notes.append(
            "NO uses este destino en el flujo gobernado aunque `verify` devuelva 0: repite `freeze` en un destino nuevo"
        )
        return notes


def _check_lock_wait(value: Any) -> float:
    if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
        raise FreezeRejected("la espera por bloqueos debe ser un número finito y positivo")
    return float(value)


def freeze(
    source: Any,
    dest: Any,
    *,
    lock_wait_seconds: float = DEFAULT_LOCK_WAIT_SECONDS,
    repo_root: Path = PROJECT_ROOT,
    clock: Callable[[], float] = time.monotonic,
    on_progress: Optional[Callable[[int], None]] = None,
    announce: Optional[Callable[[FreezeResult], None]] = None,
) -> FreezeResult:
    """Congela `source` en el destino NUEVO `dest`. Ver el docstring del módulo para errores y garantías.

    `repo_root`, `clock` y `on_progress` solo los inyectan las pruebas (no son argumentos de línea de órdenes).
    `announce` se ejecuta tras el último efecto y DENTRO de la zona protegida: si informar del éxito falla, la
    ejecución no ha tenido éxito."""
    run = _Run()
    try:
        wait = _check_lock_wait(lock_wait_seconds)
        origin = _resolve_source(source)
        commit, tree_clean = read_git_state(repo_root)
        target = _check_destination(dest, repo_root)
        run.dest = target
        # Se anota ANTES de crear, para que una interrupción justo después no deje el destino sin limpiar; si la
        # creación falla, no es nuestro. La limpieza es `rmdir`: solo retira un directorio vacío.
        run.dest_created = True
        try:
            _mkdir(target)
        except OSError as exc:
            run.dest_created = False
            if isinstance(exc, FileExistsError):
                raise FreezeRejected("el destino ya existe") from exc
            raise
        os.chmod(target, 0o700)
        if not stat.S_ISDIR(_lstat(target).st_mode):
            raise FreezeRejected("el destino creado no es un directorio")
        _assert_outside_repository(target.resolve(strict=True), repo_root)

        run.staging = target / f".staging-{secrets.token_hex(8)}"
        _mkdir(run.staging)  # si el nombre está ocupado, no se confirma como propio y se conserva
        run.staging_identity = _identity(_lstat(run.staging))
        os.chmod(run.staging, 0o700)
        staged = run.staging / DB_NAME
        run.staged_descriptor = _create_exclusive(staged)
        run.staged_identity = _descriptor_identity(run.staged_descriptor)
        frozen_at = _backup(origin, staged, wait, clock, on_progress, run.require_staged_copy)
        run.require_staged_copy()  # antes de calcular el acta
        _check_header(staged)
        table_rows = _inspect(staged)
        run.require_staged_copy()
        _chmod_read_only(run.staged_descriptor)
        _fsync_copy(run.staged_descriptor)
        info = os.fstat(run.staged_descriptor)
        record = {
            "schema_version": RECORD_SCHEMA_VERSION, "document_type": RECORD_DOCUMENT_TYPE, "method": RECORD_METHOD,
            "sqlite_version": sqlite3.sqlite_version, "db_size_bytes": info.st_size, "db_sha256": sha256_file(staged),
            "integrity_check": "ok", "table_rows": table_rows, "frozen_at_utc": frozen_at, "git_commit": commit,
            "git_tree_clean": tree_clean,
        }
        record_bytes = serialize_record(record)  # antes de publicar: un acta no emisible no deja una copia huérfana

        run.require_staged_copy()  # antes de publicar
        published = target / DB_NAME
        _link(staged, published)
        if _identity(_lstat(published)) != run.staged_identity:
            raise _NotOwned(f"lo enlazado como {DB_NAME} no es la copia que creó esta ejecución: se conserva")
        run.remove_staging()
        _fsync_path(target)
        _fsync_path(target.parent)
        if _lstat(published).st_nlink != 1:
            raise FreezeRejected("la copia publicada no tiene un solo enlace físico")
        auxiliaries = [DB_NAME + suffix for suffix in AUXILIARY_SUFFIXES if os.path.lexists(target / (DB_NAME + suffix))]
        if auxiliaries:
            raise FreezeRejected(f"hay archivos auxiliares junto a la copia: {', '.join(auxiliaries)}")

        run.record_temp = target / f".{RECORD_NAME}.{secrets.token_hex(8)}.tmp"
        descriptor = _create_exclusive(run.record_temp)
        try:
            run.record_identity = _descriptor_identity(descriptor)
            _write_all(descriptor, record_bytes)
            _fsync_descriptor(descriptor)
        finally:
            os.close(descriptor)
        try:
            _link(run.record_temp, target / RECORD_NAME)
        except FileExistsError as exc:
            raise FreezeRejected(f"{RECORD_NAME} ya está ocupado: esta ejecución no publicó su acta") from exc
        run.remove_record_temp()
        _fsync_path(target)

        result = FreezeResult(destination=target, record=record)
        if announce is not None:
            announce(result)
        return result
    except BaseException as exc:
        if run.copy_published():
            notes = run.abort_after_publication()
            assert run.dest is not None
            raise FreezeIncomplete(exc, notes, _listing(run.dest)) from exc
        notes = run.clean_before_publication()
        remaining = _listing(run.dest) if run.dest_created and run.dest is not None else []
        if remaining:
            notes.append("quedó en el destino: " + ", ".join(remaining))
        if isinstance(exc, (FreezeRejected, OSError, sqlite3.Error, GovernanceError)):
            detail = str(exc) if isinstance(exc, FreezeRejected) else f"{type(exc).__name__}: {exc}"
            raise FreezeRejected(". ".join([detail, *notes])) from exc
        if notes:
            _warn("congelado abortado antes de publicar la copia. " + ". ".join(notes))
        raise
    finally:
        run.release()


# ---------------------------------------------------------------------
# Verificación
# ---------------------------------------------------------------------


def _metadata(info: os.stat_result) -> Tuple[int, ...]:
    """Metadatos comparados por `verify`: tipo y permisos, dispositivo, inodo, enlaces, tamaño, `mtime` y `ctime`.
    `atime` queda fuera: leer los archivos puede cambiarlo."""
    return (info.st_mode, info.st_dev, info.st_ino, info.st_nlink, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _read_record_bytes(path: Path) -> bytes:
    """Como máximo `MAX_RECORD_BYTES + 1` bytes: basta para saber que supera el tope, sin leer el resto."""
    with open(path, "rb") as handle:
        return handle.read(MAX_RECORD_BYTES + 1)


def _snapshot(directory: Path) -> Dict[str, Tuple[Tuple[int, ...], Optional[str]]]:
    """Listado y metadatos de todas las entradas, y contenido SOLO de los dos archivos esperados, con memoria acotada:
    la copia se resume por tramos y del acta se lee hasta el tope. El contenido de un archivo ajeno no se lee."""
    state: Dict[str, Tuple[Tuple[int, ...], Optional[str]]] = {}
    for name in sorted(os.listdir(directory)):
        info = _lstat(directory / name)
        digest: Optional[str] = None
        if name in FINAL_NAMES and stat.S_ISREG(info.st_mode):
            try:
                if name == DB_NAME:
                    digest = sha256_file(directory / name)
                else:
                    digest = sha256_hex(_read_record_bytes(directory / name))
            except (OSError, GovernanceError):
                digest = None  # ilegible: las comprobaciones posteriores lo rechazan
        state[name] = (_metadata(info), digest)
    return state


def _check_frozen_directory(directory: Path, state: Mapping[str, Any]) -> Dict[str, Any]:
    if set(state) != FINAL_NAMES:
        raise FreezeRejected(f"el destino debe contener exactamente {', '.join(sorted(FINAL_NAMES))}; contiene: "
                             f"{', '.join(sorted(state)) or 'nada'}")
    infos = {name: _lstat(directory / name) for name in sorted(FINAL_NAMES)}
    irregular = [name for name, info in infos.items() if not stat.S_ISREG(info.st_mode)]
    if irregular:
        raise FreezeRejected(f"no son archivos regulares: {', '.join(irregular)}")
    copy = directory / DB_NAME
    if stat.S_IMODE(infos[DB_NAME].st_mode) != 0o444:
        raise FreezeRejected("la copia no está en 0444")
    if infos[DB_NAME].st_nlink != 1:
        raise FreezeRejected("la copia no tiene un solo enlace físico")
    record = parse_record(_read_record_bytes(directory / RECORD_NAME))
    if infos[DB_NAME].st_size != record["db_size_bytes"]:
        raise FreezeRejected("el tamaño de la copia no coincide con el acta")
    if sha256_file(copy) != record["db_sha256"]:
        raise FreezeRejected("el SHA-256 de la copia no coincide con el acta")
    _check_header(copy)
    if _inspect(copy) != record["table_rows"]:
        raise FreezeRejected("los recuentos por tabla no coinciden con el acta")
    return record


def verify(dest: Any) -> Dict[str, Any]:
    """Verifica, sin escribir ni reparar, el destino de un congelado y devuelve su acta. Cualquier incumplimiento
    lanza `FreezeRejected`; los errores inesperados se propagan. Comprueba CONSISTENCIA: no infiere el código de
    salida de la ejecución original ni acredita durabilidad."""
    try:
        text = os.fspath(dest)
        if not os.path.isabs(text):
            raise FreezeRejected("el destino debe ser una ruta absoluta")
        directory = Path(text)
        if not stat.S_ISDIR(_lstat(directory).st_mode):
            raise FreezeRejected("el destino no es un directorio real")
        before = _snapshot(directory)
        failure: Optional[Exception] = None
        record: Dict[str, Any] = {}
        try:
            record = _check_frozen_directory(directory, before)
        except (FreezeRejected, OSError, sqlite3.Error, GovernanceError) as exc:
            failure = exc
        if _snapshot(directory) != before:
            raise FreezeRejected("los bytes, el listado o los metadatos cambiaron durante la verificación")
        if failure is not None:
            raise failure
        return record
    except FreezeRejected:
        raise
    except (OSError, sqlite3.Error, GovernanceError) as exc:
        raise FreezeRejected(f"{type(exc).__name__}: {exc}") from exc
