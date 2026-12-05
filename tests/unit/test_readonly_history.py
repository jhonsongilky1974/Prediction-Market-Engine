"""PR-6b: apertura de solo lectura (`ARTIFACT_STORAGE_DECISION.md` §8.2, criterios R1 a R7). Todo sintético."""
from __future__ import annotations

import hashlib
import inspect
import os
import shutil
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pytest

from src.evaluation import dataset_freeze as df
from src.evaluation import readonly_history as roh
from src.evaluation.readonly_history import ReadOnlyHistoryError, ReadOnlyHistoryRepository, read_only_uri
from src.models.tennis_baseline import build_tennis_training_dataset
from src.storage.history_repository import HISTORY_SCHEMA_SQL, HistoryRepository
from tests.unit.governed_run_factories import never_open_real_data, seed  # noqa: F401
from tests.unit.tennis_preevent_factories import make_tennis_record

REAL_CONNECT = sqlite3.connect


@pytest.fixture(scope="module")
def template_db(tmp_path_factory) -> Path:
    path = tmp_path_factory.mktemp("plantilla") / "template.db"
    seed(HistoryRepository(db_path=path), 12)
    return path


@pytest.fixture
def db(tmp_path, template_db) -> Path:
    path = tmp_path / "copia.db"
    shutil.copyfile(template_db, path)
    return path


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def listing(directory: Path):
    return sorted(os.listdir(directory))


def dataset_signature(repo) -> list:
    dataset = build_tennis_training_dataset(repo)
    return [(s.event_id, s.label, s.feature_snapshot_id, sorted(s.features)) for s in dataset.samples]


@pytest.mark.parametrize("mode", [0o444, 0o644])
def test_r1_opening_and_reconstruction_with_both_permissions_leave_bytes_and_listing_identical(db, mode):
    os.chmod(db, mode)
    before, names = sha(db), listing(db.parent)
    repo = ReadOnlyHistoryRepository(db)
    assert len(dataset_signature(repo)) == 12
    assert sha(db) == before and listing(db.parent) == names
    assert os.stat(db).st_mode & 0o777 == mode


def test_the_parent_initializer_is_never_called_and_no_schema_is_executed(db, monkeypatch):
    def forbidden(self, *args, **kwargs):
        raise AssertionError("no se debe llamar al inicializador del padre")

    monkeypatch.setattr(HistoryRepository, "__init__", forbidden)
    before = sha(db)
    ReadOnlyHistoryRepository(db)
    assert sha(db) == before


def _write_methods():
    return sorted(
        name for name, member in inspect.getmembers(HistoryRepository, inspect.isfunction)
        if name.startswith("save_") or name == "batch_write"
    )


def test_r2_the_pinned_list_of_write_methods_is_complete():
    """Si `HistoryRepository` gana un método de escritura, esta prueba obliga a cubrirlo en R2."""
    assert _write_methods() == ["batch_write", "save_event_result", "save_event_snapshot", "save_feature_snapshot"]


def test_r2_every_write_method_fails_and_the_bytes_stay_equal(db):
    before, names = sha(db), listing(db.parent)
    repo = ReadOnlyHistoryRepository(db)
    moment = datetime(2025, 1, 1, tzinfo=timezone.utc)
    record = make_tennis_record("espn_tennis_atp_9999", moment)
    with pytest.raises(sqlite3.OperationalError):
        repo.save_event_snapshot(record, source="t", captured_at=moment)
    with pytest.raises(sqlite3.Error):
        repo.save_feature_snapshot("espn_tennis_atp_9999", 1, "v", moment, {"a": 1}, computed_at=moment)
    with pytest.raises(sqlite3.OperationalError):
        repo.save_event_result("espn_tennis_atp_9999", "TENNIS", "PARTICIPANT_A_WON", "t", recorded_at=moment)
    with pytest.raises(ReadOnlyHistoryError):
        with repo.batch_write():
            pass
    assert sha(db) == before and listing(db.parent) == names


def required_object_names():
    return sorted(row[1] for row in df.required_schema())


@pytest.mark.parametrize("name", required_object_names())
def test_r3_a_database_missing_any_of_the_twelve_objects_fails_and_nothing_is_repaired(tmp_path, name):
    assert len(required_object_names()) == 12
    path = tmp_path / "incompleta.db"
    connection = REAL_CONNECT(path)
    connection.executescript(HISTORY_SCHEMA_SQL)
    kind = next(row[0] for row in df.required_schema() if row[1] == name)
    connection.execute(f'DROP {kind.upper()} "{name}"')
    connection.commit()
    connection.close()
    before, names = sha(path), listing(tmp_path)
    with pytest.raises(ReadOnlyHistoryError, match="esquema requerido"):
        ReadOnlyHistoryRepository(path)
    assert sha(path) == before and listing(tmp_path) == names


def test_r3_an_object_with_a_different_definition_fails(tmp_path):
    path = tmp_path / "distinta.db"
    connection = REAL_CONNECT(path)
    connection.executescript(HISTORY_SCHEMA_SQL.replace("source TEXT NOT NULL,\n    captured_at", "source TEXT,\n    captured_at", 1))
    connection.close()
    before = sha(path)
    with pytest.raises(ReadOnlyHistoryError, match="esquema requerido"):
        ReadOnlyHistoryRepository(path)
    assert sha(path) == before


def test_r4_a_missing_path_fails_and_is_not_created(tmp_path):
    path = tmp_path / "no_existe.db"
    with pytest.raises(ReadOnlyHistoryError, match="no se crea"):
        ReadOnlyHistoryRepository(path)
    assert listing(tmp_path) == []


def test_a_directory_is_not_a_database(tmp_path):
    with pytest.raises(ReadOnlyHistoryError):
        ReadOnlyHistoryRepository(tmp_path)


@pytest.mark.parametrize("suffix", ["-wal", "-shm", "-journal"])
def test_r5_auxiliary_files_are_rejected_before_sqlite_is_opened(db, monkeypatch, suffix):
    aux = Path(str(db) + suffix)
    aux.write_bytes(b"x")
    before = (sha(db), sha(aux), listing(db.parent))

    def forbidden(*args, **kwargs):
        raise AssertionError("SQLite no debe abrirse")

    monkeypatch.setattr(sqlite3, "connect", forbidden)
    with pytest.raises(ReadOnlyHistoryError, match="auxiliar"):
        ReadOnlyHistoryRepository(db)
    assert (sha(db), sha(aux), listing(db.parent)) == before


def test_r5_a_wal_copy_is_rejected_before_sqlite_is_opened(tmp_path, template_db, monkeypatch):
    path = tmp_path / "wal.db"
    shutil.copyfile(template_db, path)
    connection = REAL_CONNECT(path)
    assert connection.execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal"
    connection.close()
    for suffix in ("-wal", "-shm"):
        if os.path.exists(str(path) + suffix):
            os.unlink(str(path) + suffix)
    before = sha(path)
    monkeypatch.setattr(sqlite3, "connect", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no abrir")))
    with pytest.raises(ReadOnlyHistoryError, match="WAL"):
        ReadOnlyHistoryRepository(path)
    assert sha(path) == before


def test_r6_the_adapter_and_the_original_repository_build_the_same_dataset(db, tmp_path):
    other = tmp_path / "otra.db"
    shutil.copyfile(db, other)
    assert dataset_signature(ReadOnlyHistoryRepository(db)) == dataset_signature(HistoryRepository(db_path=other))


def test_r7_paths_with_spaces_question_marks_and_hashes_open_the_requested_file(tmp_path, template_db):
    decoys = tmp_path / "x y"  # lo que una URI mal escapada abriría
    seed(HistoryRepository(db_path=decoys), 3)
    for name in ("con espacio y ?interrogante #almohadilla.db", "x y?z#w.db"):
        path = tmp_path / name
        shutil.copyfile(template_db, path)
        repo = ReadOnlyHistoryRepository(path)
        assert len(dataset_signature(repo)) == 12  # no los 3 del señuelo
        assert listing(tmp_path).count(name) == 1


def test_r16_style_every_connection_is_a_read_only_uri_without_immutable(db, monkeypatch):
    seen = []

    def spy(database, *args, **kwargs):
        seen.append((database, kwargs))
        return REAL_CONNECT(database, *args, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", spy)
    repo = ReadOnlyHistoryRepository(db)
    dataset_signature(repo)
    on_file = [(database, kwargs) for database, kwargs in seen if database != ":memory:"]  # `:memory:` = esquema de referencia
    assert on_file and all(kwargs.get("uri") is True and str(database).endswith("?mode=ro") for database, kwargs in on_file)
    assert not any("immutable" in str(database) or "nolock" in str(database) for database, _ in on_file)


def test_the_uri_is_built_from_the_resolved_and_escaped_path(tmp_path):
    path = tmp_path / "a b?c#d.db"
    assert read_only_uri(path) == "file:" + str(path).replace(" ", "%20").replace("?", "%3F").replace("#", "%23") + "?mode=ro"
