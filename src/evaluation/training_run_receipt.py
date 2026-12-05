"""Ejecución gobernada del entrenamiento de tenis, verificador del corte temporal y recibo (PR-6b; contrato en
`ARTIFACT_STORAGE_DECISION.md` §8.2).

Tres piezas, todas locales y sin escribir en el libro ni en el almacén:

1. `verify_cutoff`: verificador del corte temporal acoplado a la regla de selección de
   `build_tennis_training_dataset` (un snapshot por evento). Compara marcas como instantes con precisión de
   microsegundos (la igualdad se admite) y NUNCA filtra ni recorta: o todo es admisible o aborta con recuentos por
   columna. Límite: solo se comprueban las columnas enumeradas; no se certifica la procedencia temporal de lo que
   contienen `features_json` ni `normalized_record_json`.
2. El recibo: JSON canónico de lectura estricta, fuera de Git, sin rutas, listas de `event_id` ni métricas. NO está
   firmado y lo emite el proceso que describe: muestra coherencia entre archivos, no es una prueba independiente.
3. `run_governed_base` / `run_governed_calibrator`: precondiciones (nada se escribe si fallan), directorio de intento
   con bloqueo, entrenamiento directamente en `models/`, verificación final y publicación del recibo como ÚLTIMO
   efecto. Si algo falla tras escribir y antes del recibo, los archivos que creó esa ejecución se mueven a
   `invalid/<run_id>/` (sin borrar ni sobrescribir). Muerte del proceso o corte de energía pueden dejar archivos sin
   recibo: PR-6b nunca los acepta.

Códigos de salida: 0 completado o `INSUFFICIENT_HISTORY` (sin artefactos ni recibo); 2 precondición incumplida o fallo
con limpieza lograda; 4 no se pudieron mover todos los archivos (se informan los movidos y los no movidos).
"""
from __future__ import annotations

import json
import os
import platform
import re
import secrets
import sqlite3
import stat
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

from src.evaluation.calibration_governance import (
    GovernanceError,
    canonical_json,
    entries_of,
    ids_sha256,
    parse_utc,
    read_ledger,
    sha256_file,
    sha256_hex,
    verify_artifact_sidecar,
    verify_prereg_precedes_training,
)
from src.evaluation.committed_files import (
    CommittedFileError,
    CommittedSet,
    LEDGER_RELPATH,
    candidate_relpath,
    current_head,
    pin_committed_files,
    prereg_relpath,
    read_clean_head,
    require_canonical,
)
from src.evaluation.dataset_freeze import (
    AUXILIARY_SUFFIXES,
    DB_NAME,
    RECORD_NAME,
    FreezeRejected,
    _assert_outside_repository,
    _identity,
    verify as verify_frozen_copy,
)
from src.evaluation.readonly_history import ReadOnlyHistoryError, ReadOnlyHistoryRepository
from src.models.base import ModelStatus
from src.models.preevent_snapshots import MIN_SNAPSHOT_LEAD_MINUTES
from src.models.tennis_baseline import (
    DEFAULT_TRAIN_FRACTION,
    DEFAULT_VALIDATION_FRACTION,
    MIN_EVENTS_FOR_RETRAIN,
    MIN_PARTITION_EVENTS,
    TRAINING_DATASET_SPEC_VERSION,
    TennisTrainingDataset,
    build_tennis_training_dataset,
    split_events_temporally,
    train_tennis_baseline_model,
)

EXIT_REJECTED = 2
EXIT_INCOMPLETE = 4

RECEIPT_SCHEMA_VERSION = 1
RECEIPT_DOCUMENT_TYPE = "training_run_receipt"
MAX_RECEIPT_BYTES = 65_536  # inclusive
BASE_RECEIPT_NAME = "base_run_receipt.json"
CALIBRATOR_RECEIPT_NAME = "calibrator_run_receipt.json"
LOCK_NAME = "attempt.lock"
MODELS_DIR_NAME, RECEIPTS_DIR_NAME, INVALID_DIR_NAME = "models", "receipts", "invalid"
_ATTEMPT_ENTRIES = frozenset((MODELS_DIR_NAME, RECEIPTS_DIR_NAME, INVALID_DIR_NAME, LOCK_NAME))

TENNIS_EVENT_PREFIX = "espn_tennis_"  # el mismo que usa `build_tennis_training_dataset`
PARTITION_NAMES = ("labeled", "train", "validation", "test")
LATER_COLUMNS = (
    "feature_snapshots.computed_at",
    "feature_snapshots.data_cutoff_timestamp",
    "event_snapshots.captured_at",
    "event_snapshots.event_start_time",
)

_TIME_FORMAT = "%Y-%m-%dT%H:%M:%S.%fZ"
_RECEIPT_TIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{6}Z")
_CUTOFF_TEXT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:Z|\+00:00)")
_DB_INSTANT = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})(?:\.([0-9]{1,6}))?(?:Z|\+00:00)"
)
_HEX64 = re.compile(r"[0-9a-f]{64}")
_HEX40 = re.compile(r"[0-9a-f]{40}")
_SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
_ENTRYPOINT = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_./-]*")
_VERSION_TEXT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.+-]{0,63}")


class RunRejected(GovernanceError):
    """Precondición de la ejecución gobernada incumplida: no se escribió nada. Código 2."""


class CutoffViolation(GovernanceError):
    """El corte temporal no se cumple. `violations` informa los recuentos por columna; nada se filtra."""

    def __init__(self, violations: Mapping[str, int]) -> None:
        self.violations = dict(violations)
        detail = ", ".join(f"{column}={count}" for column, count in sorted(self.violations.items()))
        super().__init__(f"corte temporal incumplido ({detail}); no se filtra ni se recorta nada")


def _utc_now() -> datetime:
    """Reloj local; las pruebas lo sustituyen."""
    return datetime.now(timezone.utc)


def format_time(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).strftime(_TIME_FORMAT)


# ---------------------------------------------------------------------
# 1. Corte temporal
# ---------------------------------------------------------------------


def parse_cutoff(text: Any, frozen_at_utc: str) -> Tuple[datetime, str]:
    """`cutoff_utc` explícito, en UTC (`Z` o `+00:00`), sin fracciones y no posterior a `frozen_at_utc`.
    Devuelve el instante y su forma canónica `YYYY-MM-DDTHH:MM:SSZ`."""
    if type(text) is not str or _CUTOFF_TEXT.fullmatch(text) is None:
        raise RunRejected("cutoff_utc debe ser UTC explícito (Z o +00:00) y sin fracciones de segundo")
    try:
        cutoff = parse_utc(text, "cutoff_utc")
    except GovernanceError as exc:
        raise RunRejected(f"cutoff_utc no es una fecha real: {exc}") from exc
    frozen = datetime.strptime(frozen_at_utc, _TIME_FORMAT).replace(tzinfo=timezone.utc)
    if cutoff > frozen:
        raise RunRejected("cutoff_utc es posterior al instante de congelado de la copia")
    return cutoff, cutoff.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_db_instant(value: Any) -> Optional[datetime]:
    """Marca de la base como instante UTC, o `None` si es ambigua: no es texto, sin zona, solo fecha, con
    desplazamiento distinto de cero, con más de seis decimales o ilegible."""
    if type(value) is not str:
        return None
    match = _DB_INSTANT.fullmatch(value)
    if match is None:
        return None
    year, month, day, hour, minute, second, fraction = match.groups()
    try:
        return datetime(
            int(year), int(month), int(day), int(hour), int(minute), int(second),
            int((fraction or "0").ljust(6, "0")), tzinfo=timezone.utc,
        )
    except ValueError:
        return None


@dataclass(frozen=True)
class CutoffReport:
    candidate_events: int
    later_non_participating: Dict[str, int]


@dataclass(frozen=True)
class _Rows:
    features_by_event: Dict[str, List[Tuple[Any, ...]]]
    results_by_event: Dict[str, List[Tuple[Any, ...]]]
    snapshots_by_event: Dict[str, List[Tuple[Any, ...]]]
    feature_rows: List[Tuple[Any, ...]]

    @property
    def candidates(self) -> List[str]:
        return sorted(set(self.features_by_event) & set(self.results_by_event))


def _load_rows(hist: Any) -> _Rows:
    with hist._connect() as connection:
        feature_rows = connection.execute(
            "SELECT id, event_id, event_snapshot_id, computed_at, data_cutoff_timestamp FROM feature_snapshots"
        ).fetchall()
        result_rows = connection.execute(
            "SELECT id, event_id, result, settled_at, recorded_at FROM event_results ORDER BY recorded_at ASC, id ASC"
        ).fetchall()
        snapshot_rows = connection.execute(
            "SELECT id, event_id, captured_at, event_start_time FROM event_snapshots"
        ).fetchall()
    features: Dict[str, List[Tuple[Any, ...]]] = {}
    for row in feature_rows:
        if isinstance(row[1], str) and row[1].startswith(TENNIS_EVENT_PREFIX):
            features.setdefault(row[1], []).append(row)
    results: Dict[str, List[Tuple[Any, ...]]] = {}
    for row in result_rows:
        if isinstance(row[1], str) and row[1].startswith(TENNIS_EVENT_PREFIX):
            results.setdefault(row[1], []).append(row)
    snapshots: Dict[str, List[Tuple[Any, ...]]] = {}
    for row in snapshot_rows:
        snapshots.setdefault(row[1], []).append(row)
    return _Rows(features, results, snapshots, list(feature_rows))


class _Tally:
    def __init__(self) -> None:
        self.violations: Dict[str, int] = {}
        self.later: Dict[str, int] = {column: 0 for column in LATER_COLUMNS}

    def violate(self, column: str, kind: str) -> None:
        key = f"{column}:{kind}"
        self.violations[key] = self.violations.get(key, 0) + 1


def _check_ambiguity(rows: _Rows) -> None:
    """Fase independiente del corte y de los participantes, que debe ir ANTES de construir el dataset (el constructor
    no tolera marcas ilegibles): ausentes y ambiguas en CUALQUIER fila de un evento candidato, empate de `recorded_at`
    con distinto resultado y orden textual distinto del cronológico."""
    tally = _Tally()
    for event_id in rows.candidates:
        instants: List[Tuple[datetime, Any, Tuple[Any, ...]]] = []
        for row in rows.results_by_event[event_id]:
            if row[4] is None:
                tally.violate("event_results.recorded_at", "absent")
            else:
                recorded = parse_db_instant(row[4])
                if recorded is None:
                    tally.violate("event_results.recorded_at", "ambiguous")
                else:
                    instants.append((recorded, row[2], row))
            if row[3] is not None and parse_db_instant(row[3]) is None:
                tally.violate("event_results.settled_at", "ambiguous")
        by_instant: Dict[datetime, set] = {}
        for instant, value, _ in instants:
            by_instant.setdefault(instant, set()).add(value)
        if any(len(values) > 1 for values in by_instant.values()):
            tally.violate("event_results.recorded_at", "tie_with_different_result")
        if instants:
            chosen: Optional[Tuple[Any, ...]] = None  # misma regla que el constructor: texto, `>` estricto
            for _, _, row in instants:
                if chosen is None or row[4] > chosen[4]:
                    chosen = row
            chosen_instant = next(instant for instant, _, row in instants if row is chosen)
            if chosen_instant != max(instant for instant, _, _ in instants):
                tally.violate("event_results.recorded_at", "textual_order_differs_from_chronological")
        for row in rows.features_by_event[event_id]:
            for column, value in (("computed_at", row[3]), ("data_cutoff_timestamp", row[4])):
                if value is None:
                    tally.violate(f"feature_snapshots.{column}", "absent")
                elif parse_db_instant(value) is None:
                    tally.violate(f"feature_snapshots.{column}", "ambiguous")
        for row in rows.snapshots_by_event.get(event_id, []):
            if row[2] is None:
                tally.violate("event_snapshots.captured_at", "absent")
            elif parse_db_instant(row[2]) is None:
                tally.violate("event_snapshots.captured_at", "ambiguous")
            if row[3] is not None and parse_db_instant(row[3]) is None:
                tally.violate("event_snapshots.event_start_time", "ambiguous")
    if tally.violations:
        raise CutoffViolation(tally.violations)


def _check_later(rows: _Rows, dataset: TennisTrainingDataset, cutoff: datetime) -> CutoffReport:
    """Valores posteriores al corte. Participante = fila de features elegida como muestra del dataset y su fila de
    `event_snapshots`. Resultados: abortan siempre. Filas de features/snapshots: abortan si participan; si no, se
    cuentan. Los ausentes de `event_start_time` abortan solo si la fila participa."""
    participating_features = {sample.feature_snapshot_id for sample in dataset.samples}
    participating_snapshots = {row[2] for row in rows.feature_rows if row[0] in participating_features}
    tally = _Tally()

    def later_than_cutoff(value: Any) -> bool:
        instant = parse_db_instant(value)
        return instant is not None and instant > cutoff

    for event_id in rows.candidates:
        for row in rows.results_by_event[event_id]:
            if later_than_cutoff(row[4]):
                tally.violate("event_results.recorded_at", "later")
            if row[3] is not None and later_than_cutoff(row[3]):
                tally.violate("event_results.settled_at", "later")
        for row in rows.features_by_event[event_id]:
            participates = row[0] in participating_features
            for column, value in (("computed_at", row[3]), ("data_cutoff_timestamp", row[4])):
                if later_than_cutoff(value):
                    if participates:
                        tally.violate(f"feature_snapshots.{column}", "later")
                    else:
                        tally.later[f"feature_snapshots.{column}"] += 1
        for row in rows.snapshots_by_event.get(event_id, []):
            participates = row[0] in participating_snapshots
            if row[3] is None and participates:
                tally.violate("event_snapshots.event_start_time", "absent")
            for column, value in (("captured_at", row[2]), ("event_start_time", row[3])):
                if value is not None and later_than_cutoff(value):
                    if participates:
                        tally.violate(f"event_snapshots.{column}", "later")
                    else:
                        tally.later[f"event_snapshots.{column}"] += 1
    if tally.violations:
        raise CutoffViolation(tally.violations)
    return CutoffReport(len(rows.candidates), tally.later)


def verify_cutoff(hist: Any, dataset: TennisTrainingDataset, cutoff: datetime) -> CutoffReport:
    """Aplica la tabla de columnas del contrato sobre un dataset ya construido. Aborta (`CutoffViolation`) con
    recuentos por columna y NUNCA filtra ni recorta. Los eventos no candidatos no se examinan."""
    rows = _load_rows(hist)
    _check_ambiguity(rows)
    return _check_later(rows, dataset, cutoff)


# ---------------------------------------------------------------------
# Particiones
# ---------------------------------------------------------------------


def compute_partitions(
    dataset: TennisTrainingDataset, *, train_fraction: float, validation_fraction: float
) -> Optional[Dict[str, List[str]]]:
    """Identificadores ordenados de `labeled`, `train`, `validation` y `test`, o `None` si no hay tres particiones."""
    labeled = sorted({sample.event_id for sample in dataset.samples})
    try:
        train, validation, test = split_events_temporally(
            dataset, train_fraction=train_fraction, validation_fraction=validation_fraction
        )
    except ValueError:
        return None
    return {
        "labeled": labeled,
        "train": sorted({s.event_id for s in train.samples}),
        "validation": sorted({s.event_id for s in validation.samples}),
        "test": sorted({s.event_id for s in test.samples}),
    }


def partition_summary(partitions: Mapping[str, Sequence[str]], names: Sequence[str] = PARTITION_NAMES) -> Dict[str, Any]:
    return {name: {"count": len(partitions[name]), "ids_sha256": ids_sha256(list(partitions[name]))} for name in names}


@dataclass(frozen=True)
class Reconstruction:
    dataset: TennisTrainingDataset
    report: CutoffReport
    partitions: Optional[Dict[str, List[str]]]


def reconstruct(hist: Any, cutoff: datetime, *, train_fraction: float, validation_fraction: float) -> Reconstruction:
    """Reconstruye el dataset desde la copia, aplica el corte (aborta, no filtra) y particiona."""
    rows = _load_rows(hist)
    _check_ambiguity(rows)  # antes de construir: el constructor no tolera marcas ilegibles
    dataset = build_tennis_training_dataset(hist)
    report = _check_later(rows, dataset, cutoff)
    return Reconstruction(
        dataset, report, compute_partitions(dataset, train_fraction=train_fraction, validation_fraction=validation_fraction)
    )


# ---------------------------------------------------------------------
# 2. Recibo
# ---------------------------------------------------------------------

_IDENTITY_KEYS = ("schema_version", "document_type", "run_id", "role", "started_at_utc", "finished_at_utc")
_CODE_KEYS = ("git_commit", "git_tree_clean", "entrypoint")
_ENVIRONMENT_KEYS = ("python_version", "scikit_learn_version", "numpy_version", "joblib_version")
_DATA_KEYS = (
    "freeze_record_sha256", "db_sha256", "db_sha256_before", "db_sha256_after", "cutoff_utc", "prereg_id",
)
_GOVERNANCE_KEYS = ("ledger_sha256", "prereg_sha256")
_ARTIFACT_KEYS = ("model_version", "artifact_sha256", "metadata_sha256", "trained_at")
_DIAGNOSTIC_KEYS = ("exclusions", "later_non_participating")
_BASE_KEYS = (
    "train_fraction", "validation_fraction", "min_samples", "min_partition_events", "min_snapshot_lead_minutes",
    "feature_set_version", "training_dataset_spec_version", "partitions",
)
_CALIBRATOR_KEYS = (
    "candidate_registry_sha256", "cv_folds", "base_model_version", "base_run_receipt_sha256", "attempt_id",
    "snapshot_id", "partitions",
)
_COMMON_KEYS = (
    *_IDENTITY_KEYS, *_CODE_KEYS, *_ENVIRONMENT_KEYS, *_DATA_KEYS, *_GOVERNANCE_KEYS, *_ARTIFACT_KEYS, *_DIAGNOSTIC_KEYS,
)
ROLE_KEYS = {
    "base": frozenset((*_COMMON_KEYS, *_BASE_KEYS)),
    "calibrator": frozenset((*_COMMON_KEYS, *_CALIBRATOR_KEYS)),
}
ROLE_PARTITIONS = {"base": PARTITION_NAMES, "calibrator": ("validation",)}


def environment_versions() -> Dict[str, str]:
    import joblib
    import numpy
    import sklearn

    return {
        "python_version": platform.python_version(),
        "scikit_learn_version": sklearn.__version__,
        "numpy_version": numpy.__version__,
        "joblib_version": joblib.__version__,
    }


def validate_receipt(receipt: Any) -> Dict[str, Any]:
    def require(condition: bool, what: str) -> None:
        if not condition:
            raise RunRejected(f"recibo no válido: {what}")

    require(type(receipt) is dict, "no es un objeto")
    role = receipt.get("role")
    require(role in ROLE_KEYS, "role")
    require(set(receipt) == ROLE_KEYS[role], "claves distintas de las exigidas")

    def text(key: str, pattern: "re.Pattern[str]") -> None:
        require(type(receipt[key]) is str and pattern.fullmatch(receipt[key]) is not None, key)

    def integer(key: str, minimum: int = 0) -> None:
        require(type(receipt[key]) is int and receipt[key] >= minimum, key)

    require(type(receipt["schema_version"]) is int and receipt["schema_version"] == RECEIPT_SCHEMA_VERSION, "schema_version")
    require(receipt["document_type"] == RECEIPT_DOCUMENT_TYPE, "document_type")
    text("run_id", _SAFE_ID)
    text("started_at_utc", _RECEIPT_TIME)
    text("finished_at_utc", _RECEIPT_TIME)
    started, finished = (datetime.strptime(receipt[k], _TIME_FORMAT) for k in ("started_at_utc", "finished_at_utc"))
    require(started <= finished, "started_at_utc posterior a finished_at_utc")
    text("git_commit", _HEX40)
    require(receipt["git_tree_clean"] is True, "git_tree_clean debe ser verdadero")
    text("entrypoint", _ENTRYPOINT)
    require(".." not in receipt["entrypoint"].split("/") and not receipt["entrypoint"].startswith("/"), "entrypoint")
    for key in _ENVIRONMENT_KEYS:
        text(key, _VERSION_TEXT)
    for key in ("freeze_record_sha256", "db_sha256", "db_sha256_before", "db_sha256_after", "ledger_sha256",
                "prereg_sha256", "artifact_sha256", "metadata_sha256"):
        text(key, _HEX64)
    require(receipt["db_sha256"] == receipt["db_sha256_before"] == receipt["db_sha256_after"], "los hashes de la copia difieren")
    require(
        type(receipt["cutoff_utc"]) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", receipt["cutoff_utc"]) is not None,
        "cutoff_utc",
    )
    text("prereg_id", _SAFE_ID)
    text("model_version", _SAFE_ID)
    text("trained_at", _RECEIPT_TIME)
    trained = datetime.strptime(receipt["trained_at"], _TIME_FORMAT)
    require(started <= trained <= finished, "trained_at fuera de [started_at_utc, finished_at_utc]")

    partitions = receipt["partitions"]
    require(type(partitions) is dict and set(partitions) == set(ROLE_PARTITIONS[role]), "partitions")
    for name, item in partitions.items():
        require(type(item) is dict and set(item) == {"count", "ids_sha256"}, f"partitions.{name}")
        require(type(item["count"]) is int and item["count"] > 0, f"partitions.{name}.count")
        require(type(item["ids_sha256"]) is str and _HEX64.fullmatch(item["ids_sha256"]) is not None, f"partitions.{name}.ids_sha256")
    exclusions = receipt["exclusions"]
    require(type(exclusions) is dict and all(type(k) is str and type(v) is int and v >= 0 for k, v in exclusions.items()), "exclusions")
    later = receipt["later_non_participating"]
    require(
        type(later) is dict and set(later) == set(LATER_COLUMNS) and all(type(v) is int and v >= 0 for v in later.values()),
        "later_non_participating",
    )
    if role == "base":
        for key in ("train_fraction", "validation_fraction"):
            require(type(receipt[key]) is float and 0.0 < receipt[key] < 1.0, key)
        for key in ("min_samples", "min_partition_events", "min_snapshot_lead_minutes"):
            integer(key, 1)
        text("feature_set_version", _VERSION_TEXT)
        text("training_dataset_spec_version", _VERSION_TEXT)
    else:
        text("candidate_registry_sha256", _HEX64)
        text("base_run_receipt_sha256", _HEX64)
        integer("cv_folds", 2)
        text("base_model_version", _SAFE_ID)
        text("attempt_id", _SAFE_ID)
        text("snapshot_id", _SAFE_ID)
    return receipt


def serialize_receipt(receipt: Mapping[str, Any]) -> bytes:
    """Bytes canónicos de un recibo válido: sin salto de línea final y dentro del tope."""
    data = canonical_json(validate_receipt(dict(receipt)))
    if len(data) > MAX_RECEIPT_BYTES:
        raise RunRejected(f"recibo de {len(data)} bytes: supera el máximo de {MAX_RECEIPT_BYTES}")
    return data


def _reject_duplicate_keys(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
    result: Dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise RunRejected(f"recibo no válido: clave duplicada {key!r}")
        result[key] = value
    return result


def _reject_constant(name: str) -> Any:
    raise RunRejected(f"recibo no válido: constante no admitida {name!r}")


def parse_receipt(data: bytes) -> Dict[str, Any]:
    """Lectura estricta: tope antes de analizar, ASCII, sin duplicados ni constantes no finitas y bytes idénticos a
    la forma canónica."""
    if type(data) is not bytes:
        raise RunRejected("recibo no válido: no son bytes")
    if len(data) > MAX_RECEIPT_BYTES:
        raise RunRejected(f"recibo de más de {MAX_RECEIPT_BYTES} bytes")
    try:
        receipt = json.loads(data.decode("ascii"), object_pairs_hook=_reject_duplicate_keys, parse_constant=_reject_constant)
    except (ValueError, RecursionError) as exc:  # UnicodeDecodeError es un ValueError
        raise RunRejected(f"recibo ilegible: {type(exc).__name__}") from exc
    if serialize_receipt(receipt) != data:
        raise RunRejected("recibo no válido: los bytes no son la forma canónica")
    return receipt


def read_receipt_file(path: Path) -> Tuple[Dict[str, Any], str]:
    """`(recibo, sha256)` de un archivo regular, leyendo como mucho `MAX_RECEIPT_BYTES + 1` bytes."""
    try:
        info = os.lstat(path)
        if not stat.S_ISREG(info.st_mode):
            raise RunRejected("el recibo no es un archivo regular")
        with open(path, "rb") as handle:
            data = handle.read(MAX_RECEIPT_BYTES + 1)
    except OSError as exc:
        raise RunRejected(f"recibo ausente o ilegible ({type(exc).__name__})") from exc
    return parse_receipt(data), sha256_hex(data)


# ---------------------------------------------------------------------
# 3. Directorio de intento, bloqueo, movimiento a `invalid/`
# ---------------------------------------------------------------------


def _move_file(source: Path, destination: Path) -> None:
    """Mueve sin sobrescribir (punto de inyección de las pruebas)."""
    if os.path.lexists(destination):
        raise FileExistsError(destination)
    os.rename(source, destination)


def _listing(directory: Path) -> List[str]:
    return sorted(os.listdir(directory))


def _require_resolved(path: Path, what: str) -> None:
    try:
        resolved = Path(os.path.realpath(path))
    except (OSError, ValueError) as exc:
        raise RunRejected(f"{what}: no se pudo resolver") from exc
    if not path.is_absolute() or resolved != path:
        raise RunRejected(f"{what}: debe ser una ruta absoluta ya resuelta, sin enlaces simbólicos ni '..'")


class _Attempt:
    """Directorio de intento: `models/`, `receipts/`, `invalid/` y un archivo de bloqueo, de uso exclusivo."""

    def __init__(self, path: Any, repo_root: Path) -> None:
        text = os.fspath(path)
        self.path = Path(text)
        if not self.path.is_absolute():
            raise RunRejected("--attempt-dir debe ser una ruta absoluta")
        _require_resolved(self.path, "--attempt-dir")
        try:
            info = os.lstat(self.path)
        except OSError as exc:
            raise RunRejected("--attempt-dir no existe (la herramienta no lo crea)") from exc
        if not stat.S_ISDIR(info.st_mode):
            raise RunRejected("--attempt-dir no es un directorio")
        try:
            _assert_outside_repository(self.path, repo_root)
        except FreezeRejected as exc:
            raise RunRejected(f"--attempt-dir: {exc}") from exc
        unexpected = sorted(set(os.listdir(self.path)) - _ATTEMPT_ENTRIES)
        if unexpected:
            raise RunRejected(f"--attempt-dir contiene archivos ajenos: {', '.join(unexpected)}")
        if LOCK_NAME in os.listdir(self.path):
            raise RunRejected("el directorio de intento está bloqueado (retira a mano un bloqueo abandonado)")
        self.models = self.path / MODELS_DIR_NAME
        self.receipts = self.path / RECEIPTS_DIR_NAME
        self.invalid = self.path / INVALID_DIR_NAME
        self._lock: Optional[Path] = None
        for directory in (self.models, self.receipts, self.invalid):
            if os.path.lexists(directory) and not stat.S_ISDIR(os.lstat(directory).st_mode):
                raise RunRejected(f"{directory.name} no es un directorio real")

    def acquire(self) -> None:
        lock = self.path / LOCK_NAME
        try:
            descriptor = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError as exc:
            raise RunRejected("el directorio de intento está bloqueado") from exc
        except OSError as exc:
            raise RunRejected(f"no se pudo tomar el bloqueo ({type(exc).__name__})") from exc
        os.close(descriptor)
        self._lock = lock
        for directory in (self.models, self.receipts, self.invalid):
            os.makedirs(directory, exist_ok=True)

    def release(self) -> None:
        if self._lock is not None:
            try:
                os.unlink(self._lock)
            except OSError:
                pass
            self._lock = None


def _require_clean_attempt(attempt: _Attempt) -> None:
    for directory in (attempt.models, attempt.receipts):
        if os.path.lexists(directory) and _listing(directory):
            raise RunRejected("models/ o receipts/ no están vacíos: la ejecución base exige un intento limpio")


def _move_created(attempt: _Attempt, run_id: str, created: Sequence[str]) -> Tuple[List[str], List[str]]:
    """Mueve los archivos creados por esta ejecución a `invalid/<run_id>/`. `(movidos, no_movidos)`."""
    names = sorted(created)
    if not names:
        return [], []
    target = attempt.invalid / run_id
    try:
        os.mkdir(target)
    except OSError:
        return [], names
    moved: List[str] = []
    remaining: List[str] = []
    for name in names:
        try:
            _move_file(attempt.models / name, target / name)
            moved.append(name)
        except OSError:
            remaining.append(name)
    return moved, remaining


def _publish_receipt(directory: Path, name: str, data: bytes, run_id: str) -> None:
    """Escribe en un temporal dentro de `receipts/` y publica SIN sobrescribir: es el último efecto."""
    temporary = directory / f".{name}.{run_id}.tmp"
    final = directory / name
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o444)
    try:
        view = memoryview(data)
        while view:
            written = os.write(descriptor, view)
            view = view[written:]
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    try:
        os.link(temporary, final)  # falla si el nombre está ocupado
    finally:
        try:
            os.unlink(temporary)
        except OSError:
            pass
    directory_descriptor = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(directory_descriptor)
    finally:
        os.close(directory_descriptor)


# ---------------------------------------------------------------------
# Precondiciones comunes
# ---------------------------------------------------------------------


@dataclass
class _Prepared:
    repo_root: Path
    commit: str
    freeze_dir: Path
    db_path: Path
    acta: Dict[str, Any]
    freeze_record_sha256: str
    cutoff: Optional[datetime]
    cutoff_text: Optional[str]
    prereg_id: str
    ledger_path: Path
    entries: List[Dict[str, Any]]
    committed: CommittedSet
    prereg_relpath: str
    prereg_sha256: str
    attempt: _Attempt
    candidate_relpath: Optional[str] = None
    candidate_bytes: Optional[bytes] = None


def _prepare(
    *, repo_root: Any, live_db_path: Any, db_path: Any, freeze_record: Any, cutoff_utc: Any, prereg_id: Any,
    ledger: Any, attempt_dir: Any, candidate_registry: Any = None,
) -> _Prepared:
    root = Path(os.fspath(repo_root))
    try:
        commit, clean = read_clean_head(root)
    except CommittedFileError as exc:
        raise RunRejected(str(exc)) from exc
    if not clean:
        raise RunRejected("el árbol de Git no está limpio (incluidos los archivos sin seguimiento)")

    db = Path(os.fspath(db_path))
    record = Path(os.fspath(freeze_record))
    for path, name, what in ((db, DB_NAME, "--db-path"), (record, RECORD_NAME, "--freeze-record")):
        if not path.is_absolute() or path.name != name:
            raise RunRejected(f"{what} debe ser una ruta absoluta a {name}")
    if db.parent != record.parent:
        raise RunRejected("--db-path y --freeze-record deben estar en el mismo directorio de congelado")
    freeze_dir = db.parent
    _require_resolved(freeze_dir, "directorio de congelado")
    try:
        _assert_outside_repository(freeze_dir, root)
    except FreezeRejected as exc:
        raise RunRejected(f"directorio de congelado: {exc}") from exc
    try:
        acta = verify_frozen_copy(freeze_dir)  # copia completa, 0444, un enlace, sin auxiliares, hash = acta
    except FreezeRejected as exc:
        raise RunRejected(f"la copia no es una copia congelada válida: {exc}") from exc
    try:
        live = os.stat(os.fspath(live_db_path))
    except OSError:
        live = None
    if live is not None and _identity(live) == _identity(os.stat(db)):
        raise RunRejected("la copia es el mismo archivo que la base viva (dispositivo e inodo)")

    cutoff, cutoff_text = (None, None) if cutoff_utc is None else parse_cutoff(cutoff_utc, acta["frozen_at_utc"])
    attempt = _Attempt(attempt_dir, root)

    ledger_rel = LEDGER_RELPATH
    require_canonical(root, ledger, ledger_rel, "--ledger")
    prereg_rel = prereg_relpath(prereg_id)
    relpaths = [ledger_rel, prereg_rel]
    candidate_rel = candidate_bytes = None
    if candidate_registry is not None:
        candidate_rel = candidate_relpath(root, candidate_registry)
        relpaths.append(candidate_rel)
    try:
        committed = pin_committed_files(root, relpaths, commit=commit)
    except CommittedFileError as exc:
        raise RunRejected(str(exc)) from exc
    if candidate_rel is not None:
        candidate_bytes = (root / Path(*candidate_rel.split("/"))).read_bytes()

    ledger_path = root / Path(*ledger_rel.split("/"))
    entries = read_ledger(ledger_path)
    prereg_sha = committed.sha256_of(prereg_rel)
    signed = entries_of(entries, "PREREG_SIGNED", prereg_id=prereg_id)
    if not signed:
        raise RunRejected(f"no existe PREREG_SIGNED para {prereg_id!r}: no se entrena sin preregistro firmado")
    if signed[0]["payload"]["prereg_sha256"] != prereg_sha:
        raise RunRejected("el documento de preregistro no coincide con el hash firmado en el libro")
    return _Prepared(
        root, commit, freeze_dir, db, acta, sha256_file(record), cutoff, cutoff_text, prereg_id, ledger_path, entries,
        committed, prereg_rel, prereg_sha, attempt, candidate_rel, candidate_bytes,
    )


def apply_cutoff(prepared: _Prepared, cutoff_utc: Any) -> None:
    """Fija el corte cuando no vino por argumento (el publicador lo toma del recibo)."""
    prepared.cutoff, prepared.cutoff_text = parse_cutoff(cutoff_utc, prepared.acta["frozen_at_utc"])


def _check_started(prepared: _Prepared, started: datetime) -> None:
    """Preregistro firmado y registrado estrictamente antes del inicio, y copia congelada antes de empezar."""
    try:
        verify_prereg_precedes_training(prepared.entries, prepared.prereg_id, format_time(started))
    except GovernanceError as exc:
        raise RunRejected(str(exc)) from exc
    frozen = datetime.strptime(prepared.acta["frozen_at_utc"], _TIME_FORMAT).replace(tzinfo=timezone.utc)
    if frozen > started:
        raise RunRejected("la copia figura congelada después del inicio de la ejecución (reloj local)")


def _open_history(prepared: _Prepared) -> ReadOnlyHistoryRepository:
    if sha256_file(prepared.db_path) != prepared.acta["db_sha256"]:
        raise RunRejected("el SHA-256 de la copia no coincide con el acta antes de abrirla")
    return ReadOnlyHistoryRepository(prepared.db_path)


def _recheck_after_use(prepared: _Prepared) -> None:
    """Tras la última lectura y antes del recibo: la copia, `HEAD` y los archivos de gobierno siguen iguales."""
    if sha256_file(prepared.db_path) != prepared.acta["db_sha256"]:
        raise RunRejected("el SHA-256 de la copia cambió durante la ejecución")
    try:
        prepared.committed.recheck()
        commit, clean = read_clean_head(prepared.repo_root)
    except CommittedFileError as exc:
        raise RunRejected(str(exc)) from exc
    if commit != prepared.commit or not clean:
        raise RunRejected("HEAD cambió o el árbol dejó de estar limpio durante la ejecución")


def _fail(message: str) -> int:
    print(f"RECHAZADO (fail-closed): {message}", file=sys.stderr, flush=True)
    return EXIT_REJECTED


_EXPECTED = (GovernanceError, FreezeRejected, ReadOnlyHistoryError, OSError, sqlite3.Error)


class _TrainerFailed(Exception):
    def __init__(self, cause: Exception) -> None:
        self.cause = cause
        super().__init__(f"{type(cause).__name__}: {cause}")


def _new_run_id(started: datetime) -> str:
    return f"run_{started:%Y%m%dT%H%M%S}_{secrets.token_hex(4)}"


def _read_json_file(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _guarded(
    attempt: _Attempt, run_id: str, before: Sequence[str], body: Callable[[], int], what: str
) -> int:
    """Ejecuta `body` tras escribir en `models/`. Fallo previsto: mueve lo creado y devuelve 2 (4 si no se pudo mover
    todo). Excepción inesperada o interrupción capturable: intenta el mismo movimiento y la propaga."""

    def cleanup() -> Tuple[List[str], List[str]]:
        created = [name for name in _listing(attempt.models) if name not in set(before)]
        return _move_created(attempt, run_id, created)

    try:
        return body()
    except (_TrainerFailed, *_EXPECTED) as exc:  # fallo previsto
        moved, remaining = cleanup()
        cause = exc.cause if isinstance(exc, _TrainerFailed) else exc
        print(f"FALLO en {what}: {type(cause).__name__}: {cause}", file=sys.stderr, flush=True)
        if remaining:
            print(
                f"INCOMPLETO (código 4): movidos a invalid/{run_id}/: {', '.join(moved) or 'ninguno'}; "
                f"NO movidos (siguen en models/, sin recibo, no son aceptables): {', '.join(remaining)}",
                file=sys.stderr, flush=True,
            )
            return EXIT_INCOMPLETE
        print(f"Sin recibo. Archivos movidos a invalid/{run_id}/: {', '.join(moved) or 'ninguno'}", file=sys.stderr, flush=True)
        return EXIT_REJECTED
    except BaseException:
        moved, remaining = cleanup()
        print(
            f"INTERRUMPIDO sin recibo. Movidos a invalid/{run_id}/: {', '.join(moved) or 'ninguno'}; "
            f"no movidos: {', '.join(remaining) or 'ninguno'}", file=sys.stderr, flush=True,
        )
        raise


# ---------------------------------------------------------------------
# Ejecución base
# ---------------------------------------------------------------------


def _sidecar_partition_problem(sidecar: Mapping[str, Any], partitions: Mapping[str, Sequence[str]]) -> Optional[str]:
    for key, name in (("train_event_ids", "train"), ("validation_event_ids", "validation"), ("test_event_ids", "test")):
        if sorted(sidecar.get(key) or []) != list(partitions[name]):
            return f"{key} del sidecar no coincide con la partición reconstruida"
    return None


def _parse_trained_at(value: Any) -> datetime:
    return parse_utc(value, "trained_at")


def run_governed_base(
    *, repo_root: Any, live_db_path: Any, db_path: Any, freeze_record: Any, cutoff_utc: Any, prereg_id: Any, ledger: Any,
    attempt_dir: Any, min_samples: int, validation_fraction: float,
    entrypoint: str = "scripts/train_tennis_model.py",
) -> int:
    """Ejecución base gobernada. Devuelve el código de salida (0, 2 o 4)."""
    try:
        if type(min_samples) is not int or min_samples < MIN_EVENTS_FOR_RETRAIN:
            raise RunRejected(f"--min-samples inferior a la política ({MIN_EVENTS_FOR_RETRAIN})")
        if validation_fraction != DEFAULT_VALIDATION_FRACTION:
            raise RunRejected("fracción de validación no estándar")
        prepared = _prepare(
            repo_root=repo_root, live_db_path=live_db_path, db_path=db_path, freeze_record=freeze_record,
            cutoff_utc=cutoff_utc, prereg_id=prereg_id, ledger=ledger, attempt_dir=attempt_dir,
        )
        _check_started(prepared, _utc_now())
        hist = _open_history(prepared)
        reconstruction = reconstruct(
            hist, prepared.cutoff, train_fraction=DEFAULT_TRAIN_FRACTION, validation_fraction=validation_fraction
        )
        if sha256_file(prepared.db_path) != prepared.acta["db_sha256"]:
            raise RunRejected("el SHA-256 de la copia cambió durante la lectura")
        _require_clean_attempt(prepared.attempt)  # antes de escribir nada (ni siquiera el bloqueo)
    except (RunRejected, CutoffViolation, *_EXPECTED) as exc:
        return _fail(str(exc))

    attempt = prepared.attempt
    try:
        attempt.acquire()
    except RunRejected as exc:
        return _fail(str(exc))
    try:
        try:
            _require_clean_attempt(attempt)  # y otra vez ya con el bloqueo tomado
            started = _utc_now()
            _check_started(prepared, started)
        except RunRejected as exc:
            return _fail(str(exc))
        run_id = _new_run_id(started)
        before = _listing(attempt.models)
        result: Dict[str, Any] = {}

        def body() -> int:
            try:
                status, artifact, warnings = train_tennis_baseline_model(
                    hist, models_dir=attempt.models, min_samples=min_samples, validation_fraction=validation_fraction,
                    train_fraction=DEFAULT_TRAIN_FRACTION, min_partition_events=MIN_PARTITION_EVENTS,
                )
            except Exception as exc:  # noqa: BLE001 -- la tabla de fallos trata igual cualquier excepción del entrenador
                raise _TrainerFailed(exc) from exc
            if status != ModelStatus.TRAINED or artifact is None:
                if [name for name in _listing(attempt.models) if name not in set(before)]:
                    raise RunRejected("el entrenador no entrenó pero dejó archivos en models/")
                print(f"model_status: {status.value}", flush=True)
                for warning in warnings:
                    print(f"  aviso: {warning}", flush=True)
                print("Ningún modelo entrenado: sin artefactos y sin recibo.", flush=True)
                return 0
            receipt_bytes, summary = _finish_base(
                prepared, attempt, run_id, started, before, artifact, reconstruction, min_samples, validation_fraction, entrypoint
            )
            _publish_receipt(attempt.receipts, BASE_RECEIPT_NAME, receipt_bytes, run_id)
            result.update(summary)
            return -1  # éxito: se imprime tras salir del bloque protegido

        code = _guarded(attempt, run_id, before, body, "la ejecución base")
        if code != -1:
            return code
        print(f"entrenamiento base gobernado completo: {result['model_version']}", flush=True)
        print(f"recibo: {BASE_RECEIPT_NAME} (sha256={result['receipt_sha256']})", flush=True)
        print(f"db_sha256={prepared.acta['db_sha256']} cutoff_utc={prepared.cutoff_text}", flush=True)
        print("El recibo no está firmado ni prueba de forma independiente el entrenamiento; no autoriza registrar, "
              "publicar ni operar.", flush=True)
        return 0
    finally:
        attempt.release()


def _finish_base(
    prepared: _Prepared, attempt: _Attempt, run_id: str, started: datetime, before: Sequence[str], artifact: Any,
    reconstruction: Reconstruction, min_samples: int, validation_fraction: float, entrypoint: str,
) -> Tuple[bytes, Dict[str, Any]]:
    created = [name for name in _listing(attempt.models) if name not in set(before)]
    version = artifact.model_version
    expected = [f"{version}.joblib", f"{version}.metadata.json"]
    if sorted(created) != sorted(expected):
        raise RunRejected(f"el entrenador debía crear exactamente {expected}; creó {sorted(created)}")
    _final_verification(prepared)
    metadata_path = attempt.models / f"{version}.metadata.json"
    metadata_sha = sha256_file(metadata_path)
    sidecar = verify_artifact_sidecar(attempt.models, version, metadata_sha, artifact.artifact_sha256)
    if sidecar.get("file_path") != str(attempt.models / f"{version}.joblib"):
        raise RunRejected("el file_path del sidecar no apunta al archivo definitivo de models/")
    partitions = reconstruction.partitions
    if partitions is None:
        raise RunRejected("no se pudieron reconstruir las particiones tras entrenar")
    problem = _sidecar_partition_problem(sidecar, partitions)
    if problem:
        raise RunRejected(problem)
    if sidecar.get("validation_fraction") != validation_fraction:
        raise RunRejected("validation_fraction del sidecar no coincide")
    trained_at = artifact.trained_at
    finished = _utc_now()
    if not (started <= trained_at <= finished):
        raise RunRejected("trained_at fuera del intervalo de la ejecución (reloj local)")
    receipt = {
        "schema_version": RECEIPT_SCHEMA_VERSION, "document_type": RECEIPT_DOCUMENT_TYPE, "run_id": run_id,
        "role": "base", "started_at_utc": format_time(started), "finished_at_utc": format_time(finished),
        "git_commit": prepared.commit, "git_tree_clean": True, "entrypoint": entrypoint,
        **environment_versions(),
        "freeze_record_sha256": prepared.freeze_record_sha256, "db_sha256": prepared.acta["db_sha256"],
        "db_sha256_before": prepared.acta["db_sha256"], "db_sha256_after": prepared.acta["db_sha256"],
        "cutoff_utc": prepared.cutoff_text, "prereg_id": prepared.prereg_id,
        "ledger_sha256": prepared.committed.sha256_of(LEDGER_RELPATH), "prereg_sha256": prepared.prereg_sha256,
        "train_fraction": DEFAULT_TRAIN_FRACTION, "validation_fraction": validation_fraction,
        "min_samples": min_samples, "min_partition_events": MIN_PARTITION_EVENTS,
        "min_snapshot_lead_minutes": MIN_SNAPSHOT_LEAD_MINUTES,
        "feature_set_version": artifact.feature_set_version,
        "training_dataset_spec_version": TRAINING_DATASET_SPEC_VERSION,
        "partitions": partition_summary(partitions),
        "model_version": version, "artifact_sha256": artifact.artifact_sha256, "metadata_sha256": metadata_sha,
        "trained_at": format_time(trained_at),
        "exclusions": dict(reconstruction.dataset.exclusions),
        "later_non_participating": dict(reconstruction.report.later_non_participating),
    }
    data = serialize_receipt(receipt)
    return data, {"model_version": version, "receipt_sha256": sha256_hex(data)}


def _final_verification(prepared: _Prepared) -> None:
    """Verificación final antes del recibo (punto de inyección de las pruebas)."""
    _recheck_after_use(prepared)


# ---------------------------------------------------------------------
# Ejecución del calibrador
# ---------------------------------------------------------------------


def _same_cutoff(left: Any, right: Any) -> bool:
    return parse_utc(left, "cutoff_utc") == parse_utc(right, "cutoff_utc")


def _attempt_closed(entries: Sequence[Dict[str, Any]], attempt_id: str) -> bool:
    return bool(entries_of(entries, "FINAL_VERDICT", attempt_id=attempt_id)) or bool(
        entries_of(entries, "ATTEMPT_ABANDONED", attempt_id=attempt_id)
    )


@dataclass
class _BaseEvidence:
    receipt: Dict[str, Any]
    receipt_sha256: str
    sidecar: Dict[str, Any]
    names: List[str]
    hashes: Dict[str, str]
    attempt_id: str
    snapshot_id: str


def _check_base_evidence(prepared: _Prepared, reconstruction: Reconstruction) -> _BaseEvidence:
    """Recibo base válido y salida base respaldada por él; libro, registro candidato y validación reconstruida."""
    attempt = prepared.attempt
    if _listing(attempt.receipts) != [BASE_RECEIPT_NAME]:
        raise RunRejected("receipts/ debe contener exactamente el recibo base")
    receipt, receipt_sha = read_receipt_file(attempt.receipts / BASE_RECEIPT_NAME)
    if receipt["role"] != "base":
        raise RunRejected("el recibo base no tiene el papel 'base'")
    for key, expected in (
        ("db_sha256", prepared.acta["db_sha256"]), ("freeze_record_sha256", prepared.freeze_record_sha256),
        ("cutoff_utc", prepared.cutoff_text), ("prereg_id", prepared.prereg_id),
    ):
        if receipt[key] != expected:
            raise RunRejected(f"el recibo base discrepa de esta ejecución en {key}")
    version = receipt["model_version"]
    sidecar = verify_artifact_sidecar(attempt.models, version, receipt["metadata_sha256"], receipt["artifact_sha256"])
    expected_names = sorted([f"{version}.joblib", f"{version}.metadata.json"])
    names = _listing(attempt.models)
    if names != expected_names:
        raise RunRejected("models/ debe contener exactamente los archivos del modelo base respaldados por su recibo")
    if sidecar.get("file_path") != str(attempt.models / f"{version}.joblib"):
        raise RunRejected("el file_path del sidecar base no apunta a models/")
    partitions = reconstruction.partitions
    if partitions is None:
        raise RunRejected("no se pudieron reconstruir las particiones")
    problem = _sidecar_partition_problem(sidecar, partitions)
    if problem:
        raise RunRejected(problem)
    summary = partition_summary(partitions)
    if receipt["partitions"] != summary:
        raise RunRejected("la validación reconstruida no es exactamente la del recibo base")

    candidate = json.loads((prepared.candidate_bytes or b"{}").decode("utf-8"))
    attempt_id, snapshot_id = candidate.get("attempt_id"), candidate.get("snapshot_id")
    if candidate.get("prereg_id") != prepared.prereg_id:
        raise RunRejected("el registro candidato declara otro preregistro")
    frozen = entries_of(prepared.entries, "SNAPSHOT_FROZEN", attempt_id=attempt_id, snapshot_id=snapshot_id)
    if len(frozen) != 1:
        raise RunRejected("el libro no tiene un SNAPSHOT_FROZEN del intento del registro candidato")
    if frozen[0]["payload"]["db_sha256"] != prepared.acta["db_sha256"] or not _same_cutoff(
        frozen[0]["payload"]["cutoff_utc"], prepared.cutoff_text
    ):
        raise RunRejected("el SNAPSHOT_FROZEN del intento no corresponde a esta copia y este corte")
    if _attempt_closed(prepared.entries, attempt_id):
        raise RunRejected("el intento está cerrado (FINAL_VERDICT o ATTEMPT_ABANDONED)")
    if entries_of(prepared.entries, "CALIBRATOR_TRAINED", attempt_id=attempt_id):
        raise RunRejected("el intento ya tiene un calibrador registrado")
    bases = entries_of(
        prepared.entries, "BASE_TRAINED", attempt_id=attempt_id, base_model_version=version,
        base_artifact_sha256=receipt["artifact_sha256"], base_metadata_sha256=receipt["metadata_sha256"],
    )
    if len(bases) != 1:
        raise RunRejected("el libro no tiene un BASE_TRAINED que coincida con el recibo base")
    hashes = {name: sha256_file(attempt.models / name) for name in names}
    return _BaseEvidence(receipt, receipt_sha, sidecar, names, hashes, attempt_id, snapshot_id)


def run_governed_calibrator(
    *, repo_root: Any, live_db_path: Any, db_path: Any, freeze_record: Any, cutoff_utc: Any, prereg_id: Any, ledger: Any,
    attempt_dir: Any, candidate_registry: Any, cv_folds: int,
    entrypoint: str = "scripts/train_tennis_calibrator.py",
) -> int:
    """Ejecución gobernada del calibrador. Devuelve el código de salida (0, 2 o 4)."""
    from src.calibration.tennis_calibrator_training import train_tennis_calibrator
    from src.evaluation.candidate_registry import load_candidate_registry

    try:
        if type(cv_folds) is not int or cv_folds < 2:
            raise RunRejected("--cv-folds debe ser un entero de al menos 2")
        prepared = _prepare(
            repo_root=repo_root, live_db_path=live_db_path, db_path=db_path, freeze_record=freeze_record,
            cutoff_utc=cutoff_utc, prereg_id=prereg_id, ledger=ledger, attempt_dir=attempt_dir,
            candidate_registry=candidate_registry,
        )
        _check_started(prepared, _utc_now())
        hist = _open_history(prepared)
        reconstruction = reconstruct(
            hist, prepared.cutoff, train_fraction=DEFAULT_TRAIN_FRACTION, validation_fraction=DEFAULT_VALIDATION_FRACTION
        )
        evidence = _check_base_evidence(prepared, reconstruction)
        candidates_dir = prepared.repo_root / "governance" / "calibration" / "candidates"
        policy = load_candidate_registry(
            Path(os.fspath(candidate_registry)), models_dir=prepared.attempt.models, ledger_path=prepared.ledger_path,
            allowed_dir=candidates_dir,
        )
        if sha256_file(prepared.db_path) != prepared.acta["db_sha256"]:
            raise RunRejected("el SHA-256 de la copia cambió durante la lectura")
    except (RunRejected, CutoffViolation, *_EXPECTED) as exc:
        return _fail(str(exc))

    attempt = prepared.attempt
    try:
        attempt.acquire()
    except RunRejected as exc:
        return _fail(str(exc))
    try:
        try:
            if _listing(attempt.models) != evidence.names or _listing(attempt.receipts) != [BASE_RECEIPT_NAME]:
                raise RunRejected("models/ o receipts/ cambiaron tras las comprobaciones")
            started = _utc_now()
            _check_started(prepared, started)
        except RunRejected as exc:
            return _fail(str(exc))
        run_id = _new_run_id(started)
        before = _listing(attempt.models)
        result: Dict[str, Any] = {}

        def body() -> int:
            try:
                status, artifact, warnings = train_tennis_calibrator(
                    hist, models_dir=attempt.models, cv_folds=cv_folds, registry=policy
                )
            except Exception as exc:  # noqa: BLE001
                raise _TrainerFailed(exc) from exc
            if status != ModelStatus.TRAINED or artifact is None:
                if [name for name in _listing(attempt.models) if name not in set(before)]:
                    raise RunRejected("el entrenador no entrenó pero dejó archivos en models/")
                print(f"status: {status.value}", flush=True)
                for warning in warnings:
                    print(f"  aviso: {warning}", flush=True)
                print("Ningún calibrador ajustado: sin artefactos y sin recibo.", flush=True)
                return 0
            receipt_bytes, summary = _finish_calibrator(
                prepared, attempt, run_id, started, before, artifact, reconstruction, evidence, cv_folds, entrypoint
            )
            _publish_receipt(attempt.receipts, CALIBRATOR_RECEIPT_NAME, receipt_bytes, run_id)
            result.update(summary)
            return -1

        code = _guarded(attempt, run_id, before, body, "la ejecución del calibrador")
        if code != -1:
            return code
        print(f"calibrador gobernado completo: {result['model_version']}", flush=True)
        print(f"recibo: {CALIBRATOR_RECEIPT_NAME} (sha256={result['receipt_sha256']})", flush=True)
        print("El recibo no está firmado ni prueba de forma independiente el entrenamiento; no autoriza registrar, "
              "evaluar ni operar.", flush=True)
        return 0
    finally:
        attempt.release()


def _finish_calibrator(
    prepared: _Prepared, attempt: _Attempt, run_id: str, started: datetime, before: Sequence[str], artifact: Any,
    reconstruction: Reconstruction, evidence: _BaseEvidence, cv_folds: int, entrypoint: str,
) -> Tuple[bytes, Dict[str, Any]]:
    created = [name for name in _listing(attempt.models) if name not in set(before)]
    version = artifact.calibrator_version
    expected = [f"{version}.joblib", f"{version}.metadata.json"]
    if sorted(created) != sorted(expected):
        raise RunRejected(f"el entrenador debía crear exactamente {expected}; creó {sorted(created)}")
    _final_verification(prepared)
    if {name: sha256_file(attempt.models / name) for name in evidence.names} != evidence.hashes:
        raise RunRejected("los archivos del modelo base cambiaron durante la ejecución")
    if _listing(attempt.receipts) != [BASE_RECEIPT_NAME] or read_receipt_file(attempt.receipts / BASE_RECEIPT_NAME)[1] != evidence.receipt_sha256:
        raise RunRejected("el recibo base cambió durante la ejecución")
    metadata_sha = sha256_file(attempt.models / f"{version}.metadata.json")
    sidecar = verify_artifact_sidecar(attempt.models, version, metadata_sha, artifact.artifact_sha256)
    if sidecar.get("file_path") != str(attempt.models / f"{version}.joblib"):
        raise RunRejected("el file_path del sidecar no apunta al archivo definitivo de models/")
    if sidecar.get("base_model_version") != evidence.receipt["model_version"] or sidecar.get("cv_folds") != cv_folds:
        raise RunRejected("el sidecar del calibrador no corresponde al modelo base o a los pliegues pedidos")
    partitions = reconstruction.partitions
    validation = partitions["validation"] if partitions else []
    if sidecar.get("n_calibration_events") != len(validation):
        raise RunRejected("el calibrador no se ajustó con exactamente la validación reconstruida")
    trained_at = artifact.trained_at
    finished = _utc_now()
    if not (started <= trained_at <= finished):
        raise RunRejected("trained_at fuera del intervalo de la ejecución (reloj local)")
    receipt = {
        "schema_version": RECEIPT_SCHEMA_VERSION, "document_type": RECEIPT_DOCUMENT_TYPE, "run_id": run_id,
        "role": "calibrator", "started_at_utc": format_time(started), "finished_at_utc": format_time(finished),
        "git_commit": prepared.commit, "git_tree_clean": True, "entrypoint": entrypoint,
        **environment_versions(),
        "freeze_record_sha256": prepared.freeze_record_sha256, "db_sha256": prepared.acta["db_sha256"],
        "db_sha256_before": prepared.acta["db_sha256"], "db_sha256_after": prepared.acta["db_sha256"],
        "cutoff_utc": prepared.cutoff_text, "prereg_id": prepared.prereg_id,
        "ledger_sha256": prepared.committed.sha256_of(LEDGER_RELPATH), "prereg_sha256": prepared.prereg_sha256,
        "candidate_registry_sha256": prepared.committed.sha256_of(prepared.candidate_relpath or ""),
        "cv_folds": cv_folds, "base_model_version": evidence.receipt["model_version"],
        "base_run_receipt_sha256": evidence.receipt_sha256, "attempt_id": evidence.attempt_id,
        "snapshot_id": evidence.snapshot_id,
        "partitions": partition_summary(partitions or {"validation": []}, ("validation",)),
        "model_version": version, "artifact_sha256": artifact.artifact_sha256, "metadata_sha256": metadata_sha,
        "trained_at": format_time(trained_at),
        "exclusions": dict(reconstruction.dataset.exclusions),
        "later_non_participating": dict(reconstruction.report.later_non_participating),
    }
    data = serialize_receipt(receipt)
    return data, {"model_version": version, "receipt_sha256": sha256_hex(data)}
