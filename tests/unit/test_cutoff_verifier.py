"""PR-6b: verificador del corte temporal (`ARTIFACT_STORAGE_DECISION.md` §8.2, criterios C1 a C11). Todo sintético."""
from __future__ import annotations

import json
import shutil
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

import pytest

from src.evaluation import training_run_receipt as trr
from src.evaluation.readonly_history import ReadOnlyHistoryRepository
from src.features.registry import CURRENT_FEATURE_SET_VERSION
from src.models.schemas import EventStatus
from src.models.tennis_baseline import DEFAULT_TRAIN_FRACTION, DEFAULT_VALIDATION_FRACTION, build_tennis_training_dataset
from src.storage.history_repository import HistoryRepository
from tests.unit.governed_run_factories import (  # noqa: F401
    build_world, freeze_world, never_open_real_data, run_base, seed, tree,
)
from tests.unit.tennis_preevent_factories import make_tennis_record, synthetic_features

REAL_CONNECT = sqlite3.connect
CUTOFF_TEXT = "2025-06-01T00:00:00Z"
CUTOFF = datetime(2025, 6, 1, tzinfo=timezone.utc)
MICRO = timedelta(microseconds=1)
HOUR = timedelta(hours=1)
FRACTIONS = dict(train_fraction=DEFAULT_TRAIN_FRACTION, validation_fraction=DEFAULT_VALIDATION_FRACTION)


def iso(moment: datetime) -> str:
    return moment.isoformat()


def raw_event(
    path: Path, event_id: str, *, computed_at: Any, recorded_at: Any, start_time: Any, captured_at: Any = None,
    data_cutoff: Any = None, settled_at: Any = None, result: str = "PARTICIPANT_A_WON", features: Optional[dict] = None,
    snapshot_event_id: Optional[str] = None, only: Optional[str] = None,
) -> None:
    """Inserta filas con los valores EXACTOS indicados (texto, bytes o `None`), sin pasar por la API tipada.
    `only` limita a una tabla ('features', 'snapshot', 'result') para añadir filas extra a un evento existente."""
    connection = REAL_CONNECT(path)
    try:
        record = make_tennis_record(event_id, None, EventStatus.SCHEDULED).model_dump_json()
        captured = computed_at if captured_at is None else captured_at
        snapshot_id = None
        if only in (None, "snapshot", "features"):
            cursor = connection.execute(
                "INSERT INTO event_snapshots (event_id, sport, source, captured_at, event_start_time, data_quality_json, "
                "normalized_record_json) VALUES (?, 'TENNIS', 'test', ?, ?, '{}', ?)",
                (snapshot_event_id or event_id, captured, start_time, record),
            )
            snapshot_id = cursor.lastrowid
        if only in (None, "features"):
            connection.execute(
                "INSERT INTO feature_snapshots (event_id, event_snapshot_id, feature_set_version, data_cutoff_timestamp, "
                "computed_at, features_json) VALUES (?, ?, ?, ?, ?, ?)",
                (event_id, snapshot_id, CURRENT_FEATURE_SET_VERSION,
                 computed_at if data_cutoff is None else data_cutoff, computed_at,
                 json.dumps(features or synthetic_features())),
            )
        if only in (None, "result"):
            connection.execute(
                "INSERT INTO event_results (event_id, sport, result, settled_at, recorded_at, source) "
                "VALUES (?, 'TENNIS', ?, ?, ?, 'test')",
                (event_id, result, settled_at, recorded_at),
            )
        connection.commit()
    finally:
        connection.close()


@pytest.fixture
def db(tmp_path) -> Path:
    path = tmp_path / "base.db"
    seed(HistoryRepository(db_path=path), 6)  # eventos válidos de enero de 2025
    return path


def check(path: Path, cutoff: datetime = CUTOFF):
    return trr.reconstruct(ReadOnlyHistoryRepository(path), cutoff, **FRACTIONS)


def participants(path: Path) -> set:
    return {s.event_id for s in build_tennis_training_dataset(ReadOnlyHistoryRepository(path)).samples}


def normal(event_id: str, **overrides) -> dict:
    """Un evento válido y participante, 10 horas antes del corte salvo que se indique."""
    base = dict(
        computed_at=iso(CUTOFF - 10 * HOUR), start_time=iso(CUTOFF - 5 * HOUR), recorded_at=iso(CUTOFF - HOUR),
    )
    base.update(overrides)
    return dict(event_id=event_id, **base)


# --- C1: cada columna exactamente igual al corte --------------------------------------------------------------

EQUAL_CASES = {
    "event_results.recorded_at": (dict(recorded_at=iso(CUTOFF)), True),
    "event_results.settled_at": (dict(settled_at=iso(CUTOFF)), True),
    "feature_snapshots.computed_at": (
        dict(computed_at=iso(CUTOFF), start_time=iso(CUTOFF + 5 * HOUR), recorded_at=iso(CUTOFF - HOUR)), False),
    "feature_snapshots.data_cutoff_timestamp": (
        dict(data_cutoff=iso(CUTOFF), start_time=iso(CUTOFF + 5 * HOUR), recorded_at=iso(CUTOFF - 20 * HOUR)), False),
    "event_snapshots.captured_at": (
        dict(captured_at=iso(CUTOFF), start_time=iso(CUTOFF + 5 * HOUR), recorded_at=iso(CUTOFF - 20 * HOUR)), False),
    "event_snapshots.event_start_time": (
        dict(start_time=iso(CUTOFF), computed_at=iso(CUTOFF - 5 * HOUR), recorded_at=iso(CUTOFF - HOUR)), True),
}


@pytest.mark.parametrize("column", sorted(EQUAL_CASES))
def test_c1_each_column_exactly_equal_to_the_cutoff_is_admitted(db, column):
    overrides, participates = EQUAL_CASES[column]
    raw_event(db, **normal("espn_tennis_atp_9001", **overrides))
    result = check(db)
    assert ("espn_tennis_atp_9001" in participants(db)) is participates
    if column in result.report.later_non_participating:
        assert result.report.later_non_participating[column] == 0  # igual al corte no es posterior


# --- C2: un microsegundo posterior en una fila participante ----------------------------------------------------

LATER_CASES = {
    "event_results.recorded_at": dict(recorded_at=iso(CUTOFF + MICRO)),
    "event_results.settled_at": dict(settled_at=iso(CUTOFF + MICRO)),
    "feature_snapshots.computed_at": dict(
        computed_at=iso(CUTOFF + MICRO), start_time=iso(CUTOFF + 5 * HOUR), recorded_at=iso(CUTOFF + 2 * HOUR)),
    "feature_snapshots.data_cutoff_timestamp": dict(
        data_cutoff=iso(CUTOFF + MICRO), start_time=iso(CUTOFF + 2 * HOUR)),
    "event_snapshots.captured_at": dict(captured_at=iso(CUTOFF + MICRO), start_time=iso(CUTOFF + 2 * HOUR)),
    "event_snapshots.event_start_time": dict(start_time=iso(CUTOFF + MICRO)),
}


@pytest.mark.parametrize("column", sorted(LATER_CASES))
def test_c2_one_microsecond_later_in_a_participating_row_aborts_and_names_the_column(db, column):
    raw_event(db, **normal("espn_tennis_atp_9002", **LATER_CASES[column]))
    if column.startswith(("feature", "event_snapshots")):
        assert "espn_tennis_atp_9002" in participants(db)  # la fila de verdad participa
    with pytest.raises(trr.CutoffViolation) as info:
        check(db)
    assert f"{column}:later" in info.value.violations
    assert column in str(info.value)


# --- C3, C4 ---------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("field", ["recorded_at", "settled_at"])
def test_c3_a_later_result_in_a_candidate_that_would_be_excluded_aborts(db, field):
    raw_event(db, **normal(
        "espn_tennis_atp_9003", result="CANCELLED", **{field: iso(CUTOFF + MICRO)}))
    assert "espn_tennis_atp_9003" not in participants(db)  # el evento acaba excluido
    with pytest.raises(trr.CutoffViolation) as info:
        check(db)
    assert f"event_results.{field}:later" in info.value.violations


def test_c4_an_absent_settled_at_is_admitted(db):
    raw_event(db, **normal("espn_tennis_atp_9004", settled_at=None))
    assert check(db).report.candidate_events == 7


# --- C5: fila de features no participante posterior ------------------------------------------------------------


def test_c5_a_later_non_participating_feature_row_is_admitted_counted_and_changes_no_partition(tmp_path):
    path = tmp_path / "grande.db"
    seed(HistoryRepository(db_path=path), 160)  # llega a junio de 2025: el corte de esta prueba es el del mundo completo
    cutoff = datetime(2025, 12, 31, tzinfo=timezone.utc)
    before = check(path, cutoff)
    later = iso(cutoff + HOUR)
    raw_event(
        path, "espn_tennis_atp_0005", computed_at=later, data_cutoff=later, start_time=iso(datetime(2025, 1, 6, 17, tzinfo=timezone.utc)),
        recorded_at=iso(datetime(2025, 1, 6, 20, tzinfo=timezone.utc)), only="features",
    )  # snapshot y features posteriores a su propio inicio: excluidos, no participan
    after = check(path, cutoff)
    assert after.report.later_non_participating == {
        "feature_snapshots.computed_at": 1, "feature_snapshots.data_cutoff_timestamp": 1,
        "event_snapshots.captured_at": 1, "event_snapshots.event_start_time": 0,
    }
    assert after.partitions == before.partitions
    assert trr.partition_summary(after.partitions) == trr.partition_summary(before.partitions)


# --- C6: marcas ambiguas ---------------------------------------------------------------------------------------

AMBIGUOUS = [
    "2025-01-01T00:00:00", "2025-01-01", "2025-01-01T00:00:00+02:00", "no-es-una-fecha", b"\x00bytes",
    "2025-01-01T00:00:00.1234567Z",
]
COLUMNS = [
    ("event_results", "recorded_at"), ("event_results", "settled_at"), ("feature_snapshots", "computed_at"),
    ("feature_snapshots", "data_cutoff_timestamp"), ("event_snapshots", "captured_at"),
    ("event_snapshots", "event_start_time"),
]
FIELD = {
    "recorded_at": "recorded_at", "settled_at": "settled_at", "computed_at": "computed_at",
    "data_cutoff_timestamp": "data_cutoff", "captured_at": "captured_at", "event_start_time": "start_time",
}


@pytest.mark.parametrize("participates", [True, False])
@pytest.mark.parametrize("value", AMBIGUOUS, ids=lambda v: repr(v)[:24])
@pytest.mark.parametrize("table,column", COLUMNS)
def test_c6_ambiguous_values_abort_whether_the_row_participates_or_not(db, table, column, value, participates):
    if participates:
        raw_event(db, **normal("espn_tennis_atp_9006", **{FIELD[column]: value}))
    else:  # fila EXTRA de un evento candidato: ni siquiera es la elegida
        only = {"event_results": "result", "feature_snapshots": "features", "event_snapshots": "snapshot"}[table]
        raw_event(db, **normal("espn_tennis_atp_0002", **{FIELD[column]: value}), only=only)
    with pytest.raises(trr.CutoffViolation) as info:
        check(db)
    assert any(key.startswith(f"{table}.{column}:") for key in info.value.violations), info.value.violations


# --- C7, C8 ----------------------------------------------------------------------------------------------------


def test_c7_z_and_plus_zero_are_equivalent(tmp_path):
    results = []
    for suffix in ("Z", "+00:00"):
        path = tmp_path / f"equiv_{suffix[0]}.db"
        seed(HistoryRepository(db_path=path), 6)
        stamp = lambda moment: moment.strftime("%Y-%m-%dT%H:%M:%S") + suffix  # noqa: E731
        raw_event(path, **normal(
            "espn_tennis_atp_9007", computed_at=stamp(CUTOFF - 10 * HOUR), start_time=stamp(CUTOFF - 5 * HOUR),
            recorded_at=stamp(CUTOFF - HOUR)))
        result = check(path)
        results.append((participants(path), result.report))
    assert results[0] == results[1] and "espn_tennis_atp_9007" in results[0][0]


def test_c7_a_textual_order_that_contradicts_the_chronological_one_aborts(db):
    raw_event(db, **normal("espn_tennis_atp_0001", recorded_at="2025-02-02T10:00:00Z"), only="result")
    raw_event(db, **normal("espn_tennis_atp_0001", recorded_at="2025-02-02T10:00:00.5+00:00"), only="result")
    with pytest.raises(trr.CutoffViolation) as info:
        check(db)
    assert "event_results.recorded_at:textual_order_differs_from_chronological" in info.value.violations


def test_c8_a_recorded_at_tie_with_a_different_result_aborts(db):
    raw_event(db, **normal("espn_tennis_atp_0001", recorded_at="2025-02-02T10:00:00Z",
                                                  result="PARTICIPANT_B_WON"), only="result")
    raw_event(db, **normal("espn_tennis_atp_0001", recorded_at="2025-02-02T10:00:00+00:00",
                                                  result="PARTICIPANT_A_WON"), only="result")
    with pytest.raises(trr.CutoffViolation) as info:
        check(db)
    assert "event_results.recorded_at:tie_with_different_result" in info.value.violations


def test_c8_a_tie_with_the_same_result_is_not_a_conflict(db):
    for stamp in ("2025-02-02T10:00:00Z", "2025-02-02T10:00:00+00:00"):
        raw_event(db, **normal("espn_tennis_atp_0001", recorded_at=stamp), only="result")
    check(db)


# --- C9: el argumento del corte --------------------------------------------------------------------------------

FROZEN = "2025-12-31T12:00:00.000000Z"


@pytest.mark.parametrize("text", [
    "2025-06-01T00:00:00.5Z", "2025-06-01T00:00:00", "2025-06-01", "2025-06-01T00:00:00+02:00", "2026-01-01T00:00:00Z",
    "no", "", None, 20250601, "2025-13-01T00:00:00Z",
])
def test_c9_a_cutoff_with_fraction_without_zone_or_after_the_freeze_is_rejected(text):
    with pytest.raises(trr.RunRejected):
        trr.parse_cutoff(text, FROZEN)


@pytest.mark.parametrize("text", ["2025-06-01T00:00:00Z", "2025-06-01T00:00:00+00:00", "2025-12-31T12:00:00Z"])
def test_c9_valid_cutoffs_are_normalized(text):
    moment, canonical = trr.parse_cutoff(text, FROZEN)
    assert canonical.endswith("Z") and moment.tzinfo is not None


def test_c9_a_rejected_cutoff_writes_nothing_through_the_governed_run(tmp_path):
    world = build_world(tmp_path)
    before = (tree(world.freeze_dir), tree(world.attempt))
    for text in ("2025-06-01T00:00:00.5Z", "2999-01-01T00:00:00Z", "2025-06-01T00:00:00"):
        assert run_base(world, cutoff_utc=text) == 2
    assert (tree(world.freeze_dir), tree(world.attempt)) == before


# --- C10: el límite --------------------------------------------------------------------------------------------


def test_c10_a_later_date_inside_features_json_is_not_detected_and_the_test_pins_the_limit(db):
    raw_event(db, **normal(
        "espn_tennis_atp_9010", features={**synthetic_features(), "last_match_date": "2999-01-01T00:00:00Z"}))
    assert "espn_tennis_atp_9010" in participants(db)
    check(db)  # NO aborta: `features_json` y `normalized_record_json` no se certifican (límite documentado)


# --- C11: un fallo por corte deja la copia byte a byte igual ----------------------------------------------------


def test_c11_a_cutoff_failure_leaves_the_copy_byte_for_byte_identical_and_writes_no_artifact(tmp_path):
    world = build_world(tmp_path, freeze=False)
    raw_event(world.source, **normal("espn_tennis_atp_9011", recorded_at="2025-12-31T01:00:00Z"))
    freeze_world(world)
    before = tree(world.freeze_dir)
    assert run_base(world) == 2
    assert tree(world.freeze_dir) == before
    assert tree(world.attempt) == {}  # ni artefactos, ni recibo, ni siquiera los subdirectorios
