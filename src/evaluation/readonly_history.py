"""Apertura de SOLO LECTURA del histórico (PR-6b; contrato en `ARTIFACT_STORAGE_DECISION.md` §8.2).

`ReadOnlyHistoryRepository` hereda de `HistoryRepository` SIN modificar su módulo y SIN llamar a su inicialización:
no ejecuta el esquema, no crea triggers ni migra. Cada conexión usa una URI `file:` con `mode=ro`, construida desde la
ruta resuelta y escapada (nunca `immutable=1`, que haría ignorar bloqueos y diarios). `batch_write` falla, porque la
versión heredada abre su propia conexión de escritura.

Antes de usarlo se rechazan las copias en WAL y los archivos auxiliares y se comprueba, en solo lectura, el esquema
requerido (los 12 objetos de `HISTORY_SCHEMA_SQL`). Queda una ventana entre comprobar y abrir: el hash anterior y
posterior de la copia es la comprobación de que los bytes no cambiaron.

Depende del método privado `HistoryRepository._connect`: una prueba fija que TODOS los métodos de escritura fallan.
"""
from __future__ import annotations

import os
import sqlite3
import stat
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator
from urllib.parse import quote

from src.evaluation.calibration_governance import GovernanceError
from src.evaluation.dataset_freeze import AUXILIARY_SUFFIXES, required_schema
from src.storage.history_repository import HistoryRepository

_SCHEMA_QUERY = "SELECT type, name, tbl_name, sql FROM sqlite_master"
_HEADER = b"SQLite format 3\x00"


class ReadOnlyHistoryError(GovernanceError):
    """La base no puede abrirse en solo lectura o no cumple lo exigido. Nada se crea ni se repara."""


def _resolve_existing_file(path: Any) -> Path:
    try:
        resolved = Path(os.fspath(path)).resolve(strict=True)
    except (OSError, RuntimeError, ValueError, TypeError) as exc:
        raise ReadOnlyHistoryError("la base no existe o no se puede resolver (no se crea)") from exc
    try:
        if not stat.S_ISREG(os.stat(resolved).st_mode):
            raise ReadOnlyHistoryError("la base no es un archivo regular")
    except OSError as exc:
        raise ReadOnlyHistoryError("no se pudo comprobar la base") from exc
    return resolved


def _check_not_wal_and_no_auxiliaries(path: Path) -> None:
    for suffix in AUXILIARY_SUFFIXES:
        if os.path.lexists(str(path) + suffix):
            raise ReadOnlyHistoryError(f"la base tiene un archivo auxiliar {suffix!r}: se rechaza sin abrirla")
    try:
        with open(path, "rb") as handle:
            header = handle.read(20)
    except OSError as exc:
        raise ReadOnlyHistoryError("la base no se pudo leer") from exc
    if len(header) < 20 or not header.startswith(_HEADER):
        raise ReadOnlyHistoryError("el archivo no tiene cabecera de SQLite")
    if header[18:20] != b"\x01\x01":
        raise ReadOnlyHistoryError("la base está en modo WAL o en un formato no admitido")


def read_only_uri(path: Path) -> str:
    """URI `file:` con `mode=ro` desde la ruta ya resuelta; los espacios, `?` y `#` se escapan."""
    return "file:" + quote(str(path), safe="/") + "?mode=ro"


class ReadOnlyHistoryRepository(HistoryRepository):
    """Vista de solo lectura de una base con el esquema del histórico. No llama a `HistoryRepository.__init__`."""

    def __init__(self, db_path: Any) -> None:  # noqa: D107 -- no se llama al inicializador del padre a propósito
        resolved = _resolve_existing_file(db_path)
        _check_not_wal_and_no_auxiliaries(resolved)
        self.db_path = resolved
        try:
            with self._connect() as connection:
                present = {tuple(row) for row in connection.execute(_SCHEMA_QUERY).fetchall()}
        except sqlite3.Error as exc:
            raise ReadOnlyHistoryError(f"no se pudo abrir en solo lectura: {type(exc).__name__}") from exc
        missing = sorted(row[1] for row in required_schema() - present)
        if missing:
            raise ReadOnlyHistoryError(f"esquema requerido ausente o con otra definición: {', '.join(missing)}")

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(read_only_uri(Path(self.db_path)), uri=True, timeout=30.0)
        try:
            connection.execute("PRAGMA foreign_keys = ON")
            yield connection
            connection.commit()
        finally:
            connection.close()

    @contextmanager
    def batch_write(self) -> Iterator[sqlite3.Connection]:
        raise ReadOnlyHistoryError("la apertura de solo lectura no admite escrituras por lotes")
        yield  # pragma: no cover -- hace de esto un generador para `contextmanager`
