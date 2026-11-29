"""PR-6a: congelado y verificación de una copia SQLite con su acta (`ARTIFACT_STORAGE_DECISION.md` §8.2).

Criterios R8–R17, A1, A2a, A2b, A3a, A4, A5, A6a y A7–A17, más complementarias. Todo con bases SINTÉTICAS y recursos
en `tmp_path`: un guardián automático falla ante cualquier conexión SQLite a `data/` del repositorio. No publica en
el almacén, no escribe en el libro y no entrena."""
from __future__ import annotations

import builtins
import errno
import hashlib
import io
import json
import os
import shutil
import sqlite3
import stat
import subprocess
import sys
import textwrap
import tracemalloc
from pathlib import Path
from types import SimpleNamespace

import pytest

import scripts.freeze_training_db as script
from config.settings import PROJECT_ROOT
from src.evaluation import dataset_freeze as df
from src.evaluation.calibration_governance import canonical_json, parse_utc
from src.storage.history_repository import HistoryRepository
from tests.unit.calibration_governance_factories import git, git_accept, git_init, seed_events

REAL_CONNECT = sqlite3.connect
DB, ACTA = "frozen.db", "freeze_record.json"
REQUIRED = ("event_snapshots", "feature_snapshots", "event_results")


@pytest.fixture(autouse=True)
def never_open_real_data(monkeypatch):
    """Ninguna prueba abre una base bajo `data/` del repositorio."""
    forbidden = str(PROJECT_ROOT / "data")

    def guarded(database, *args, **kwargs):
        assert forbidden not in str(database), f"conexión prohibida a datos reales: {database}"
        return REAL_CONNECT(database, *args, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", guarded)


# ---------------------------------------------------------------------
# Ayudantes
# ---------------------------------------------------------------------


@pytest.fixture(scope="module")
def template_db(tmp_path_factory) -> Path:
    """Base sintética con el esquema real del histórico y datos inventados (modo `delete`)."""
    path = tmp_path_factory.mktemp("plantilla") / "template.db"
    seed_events(HistoryRepository(db_path=path), 12)
    return path


@pytest.fixture
def source(tmp_path, template_db) -> Path:
    directory = tmp_path / "origen"
    directory.mkdir()
    path = directory / "source.db"
    shutil.copyfile(template_db, path)
    return path


@pytest.fixture
def code_repo(tmp_path) -> Path:
    """Repositorio Git temporal que hace de «repositorio del código»: limpio y con un commit."""
    root = tmp_path / "code"
    root.mkdir()
    git_init(root)
    (root / "modulo.py").write_text("x = 1\n")
    git_accept(root)
    return root


@pytest.fixture
def dest(tmp_path) -> Path:
    return tmp_path / "destino"


def do_freeze(source, dest, code_repo, **kwargs):
    return df.freeze(source, dest, repo_root=code_repo, **kwargs)


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def listing(directory: Path):
    return sorted(os.listdir(directory)) if os.path.isdir(directory) else None


def full_state(path: Path) -> dict:
    """Bytes y metadatos (sin `atime`) de un árbol: para afirmar que NADA cambió."""
    entries = {}
    candidates = [path] if not path.is_dir() or path.is_symlink() else [path / n for n in sorted(os.listdir(path))]
    for item in candidates:
        info = os.lstat(item)
        digest = sha(item) if stat.S_ISREG(info.st_mode) and os.access(item, os.R_OK) else None
        entries[item.name] = (info.st_mode, info.st_ino, info.st_nlink, info.st_size, info.st_mtime_ns,
                              info.st_ctime_ns, digest)
    return entries


def read_acta(dest: Path) -> dict:
    return json.loads((dest / ACTA).read_bytes())


def write_acta(dest: Path, data) -> None:
    payload = data if isinstance(data, bytes) else canonical_json(data)
    (dest / ACTA).write_bytes(payload)


def reseal(dest: Path, mutate) -> None:
    """Modifica la copia ya congelada y rehace un acta COHERENTE con ella (para aislar una comprobación)."""
    copy = dest / DB
    os.chmod(copy, 0o644)
    connection = REAL_CONNECT(copy)
    mutate(connection)
    connection.commit()
    connection.close()
    os.chmod(copy, 0o444)
    record = read_acta(dest)
    reader = REAL_CONNECT(copy.as_uri() + "?mode=ro", uri=True)
    names = [r[0] for r in reader.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    record["table_rows"] = {
        n: reader.execute(f'SELECT COUNT(*) FROM "{n}"').fetchone()[0] for n in names if not n.startswith("sqlite_")
    }
    reader.close()
    record["db_sha256"], record["db_size_bytes"] = sha(copy), copy.stat().st_size
    write_acta(dest, record)


def count(path: Path, table: str = "event_results") -> int:
    connection = REAL_CONNECT(path.as_uri() + "?mode=ro", uri=True)
    try:
        return connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    finally:
        connection.close()


INSERT_RESULT = (
    "INSERT INTO event_results(event_id, sport, result, recorded_at, source) "
    "VALUES(?, 'TENNIS', 'CANCELLED', '2026-09-01T00:00:00+00:00', 'sintetico')"
)


def writer_connection(path: Path) -> sqlite3.Connection:
    return REAL_CONNECT(path, isolation_level=None, timeout=0)


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


def fail_when(monkeypatch, name: str, predicate, exception=None, *, times: int = 1, after: bool = False):
    """Sustituye `df.<name>` por una envoltura que lanza `exception` las primeras `times` veces que `predicate` se
    cumple (con `after`, DESPUÉS de ejecutar la operación real)."""
    real = getattr(df, name)
    state = {"left": times, "hits": 0}

    def wrapper(*args):
        if state["left"] > 0 and predicate(*args):
            state["left"] -= 1
            state["hits"] += 1
            if after:
                real(*args)
            raise exception if exception is not None else OSError(errno.EIO, "fallo inyectado")
        return real(*args)

    monkeypatch.setattr(df, name, wrapper)
    return state


def assert_incomplete_without_record(info, dest: Path, copy_sha: str) -> None:
    assert listing(dest) == [DB], info.value
    assert sha(dest / DB) == copy_sha and os.stat(dest / DB).st_nlink == 1
    assert "NO uses este destino" in str(info.value)


@pytest.fixture
def copy_hashes(monkeypatch):
    """SHA-256 de la copia en el instante de publicarla."""
    seen = []
    real = df._link

    def spy(src, dst):
        if Path(dst).name == DB:
            seen.append(sha(src))
        return real(src, dst)

    monkeypatch.setattr(df, "_link", spy)
    return seen


# ---------------------------------------------------------------------
# A1: éxito
# ---------------------------------------------------------------------


def test_a1_successful_freeze_leaves_two_files_a_conforming_record_and_verifies(source, dest, code_repo):
    before = sha(source)
    announced = []
    result = do_freeze(source, dest, code_repo, announce=announced.append)
    assert listing(dest) == sorted([DB, ACTA]) and announced == [result]
    info = os.stat(dest / DB)
    assert stat.S_IMODE(info.st_mode) == 0o444 and info.st_nlink == 1
    assert stat.S_IMODE(os.stat(dest).st_mode) == 0o700
    data = (dest / ACTA).read_bytes()
    record = json.loads(data)
    assert data == canonical_json(record) and not data.endswith(b"\n") and set(record) == set(df._RECORD_KEYS)
    assert record["db_sha256"] == sha(dest / DB) and record["db_size_bytes"] == info.st_size
    assert record["integrity_check"] == "ok" and record["method"] == "sqlite_backup_api"
    assert record["document_type"] == "sqlite_freeze_record" and record["schema_version"] == 1
    assert record["sqlite_version"] == sqlite3.sqlite_version
    assert record["table_rows"] == {t: count(source, t) for t in REQUIRED}
    assert record["git_commit"] == git(code_repo, "rev-parse", "HEAD") and record["git_tree_clean"] is True
    parse_utc(record["frozen_at_utc"], "frozen_at_utc")
    assert str(source) not in data.decode() and str(dest) not in data.decode()  # sin rutas
    assert df.verify(dest) == record == result.record
    assert sha(source) == before and listing(source.parent) == ["source.db"]


def test_the_frozen_copy_is_not_a_wal_database_and_has_the_required_schema(source, dest, code_repo):
    do_freeze(source, dest, code_repo)
    assert (dest / DB).read_bytes()[18:20] == b"\x01\x01"
    assert len(df.required_schema()) == 12


# ---------------------------------------------------------------------
# R8: verify no altera nada y atime no cuenta
# ---------------------------------------------------------------------


@pytest.fixture
def frozen(source, dest, code_repo) -> Path:
    do_freeze(source, dest, code_repo)
    return dest


def test_r8_verify_changes_nothing_when_it_passes_and_when_it_fails(frozen):
    before = full_state(frozen)
    df.verify(frozen)
    assert full_state(frozen) == before
    record = read_acta(frozen)
    write_acta(frozen, {**record, "db_sha256": "0" * 64})
    before = full_state(frozen)
    with pytest.raises(df.FreezeRejected, match="SHA-256"):
        df.verify(frozen)
    assert full_state(frozen) == before


@pytest.mark.parametrize("field,passes", [("st_atime_ns", True), ("st_mtime_ns", False), ("st_ctime_ns", False)])
def test_r8_atime_is_excluded_from_the_comparison_and_other_metadata_is_not(frozen, monkeypatch, field, passes):
    real = df._lstat
    calls = {}

    def drifting(path):
        info = real(path)
        fields = {n: getattr(info, n) for n in dir(info) if n.startswith("st_")}
        if Path(path).name in (DB, ACTA):
            calls[path] = calls.get(path, 0) + 1
            fields[field] += calls[path]  # cambia en cada lectura de metadatos
        return SimpleNamespace(**fields)

    monkeypatch.setattr(df, "_lstat", drifting)
    if passes:
        df.verify(frozen)
    else:
        with pytest.raises(df.FreezeRejected, match="cambiaron durante la verificación"):
            df.verify(frozen)


def test_r8_a_content_change_during_verification_is_detected(frozen, monkeypatch):
    real = df._inspect

    def meddling(path):
        result = real(path)
        (frozen / "intruso").write_text("x")
        return result

    monkeypatch.setattr(df, "_inspect", meddling)
    with pytest.raises(df.FreezeRejected, match="cambiaron durante la verificación"):
        df.verify(frozen)


# ---------------------------------------------------------------------
# R9–R17: contenido, solo lectura y espera
# ---------------------------------------------------------------------


def to_wal(path: Path) -> sqlite3.Connection:
    connection = writer_connection(path)
    assert connection.execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal"
    connection.execute("PRAGMA wal_autocheckpoint=0")
    return connection


def test_r9_a_committed_transaction_living_only_in_the_wal_is_copied(source, dest, code_repo):
    writer = to_wal(source)
    writer.execute(INSERT_RESULT, ("espn_tennis_atp_wal",))
    wal = source.with_name("source.db-wal")
    assert wal.stat().st_size > 0
    base = count(source)
    do_freeze(source, dest, code_repo)
    writer.close()
    assert count(dest / DB) == base == 13
    assert (dest / DB).read_bytes()[18:20] == b"\x01\x01"
    assert listing(dest) == sorted([DB, ACTA])


@pytest.mark.parametrize("mode", ["wal", "delete"])
def test_r10_an_uncommitted_transaction_is_not_copied(source, dest, code_repo, mode):
    writer = to_wal(source) if mode == "wal" else writer_connection(source)
    writer.execute(INSERT_RESULT, ("espn_tennis_atp_confirmada",))
    writer.execute("BEGIN IMMEDIATE")
    writer.execute(INSERT_RESULT, ("espn_tennis_atp_abierta",))
    do_freeze(source, dest, code_repo)
    writer.execute("ROLLBACK")
    writer.close()
    connection = REAL_CONNECT((dest / DB).as_uri() + "?mode=ro", uri=True)
    found = {r[0] for r in connection.execute("SELECT event_id FROM event_results WHERE source='sintetico'")}
    connection.close()
    assert found == {"espn_tennis_atp_confirmada"}


def test_consistency_two_tables_written_in_one_transaction_never_appear_half_applied(source, dest, code_repo):
    writer = to_wal(source)
    writer.execute("CREATE TABLE par_a(x)")
    writer.execute("CREATE TABLE par_b(x)")
    for i in range(5):
        writer.execute("BEGIN")
        writer.execute("INSERT INTO par_a VALUES(?)", (i,))
        writer.execute("INSERT INTO par_b VALUES(?)", (i,))
        writer.execute("COMMIT")
    writer.execute("BEGIN IMMEDIATE")
    writer.execute("INSERT INTO par_a VALUES(99)")
    result = do_freeze(source, dest, code_repo)
    writer.execute("ROLLBACK")
    writer.close()
    assert result.record["table_rows"]["par_a"] == result.record["table_rows"]["par_b"] == 5


def exclusive_lock(path: Path) -> sqlite3.Connection:
    writer = writer_connection(path)
    writer.execute("BEGIN EXCLUSIVE")
    writer.execute(INSERT_RESULT, ("espn_tennis_atp_bloqueo",))
    return writer


def test_r11_a_lock_longer_than_the_maximum_wait_is_rejected_and_cleaned(source, dest, code_repo):
    before = sha(source)
    writer = exclusive_lock(source)
    clock, states = Clock(), []

    def advance(status):
        states.append(status)
        assert len(states) <= 5, "la espera no se abortó al superar el máximo"
        clock.now += 25  # tercer aviso: 75 s >= 60 s

    with pytest.raises(df.FreezeRejected, match="espera por bloqueos"):
        do_freeze(source, dest, code_repo, clock=clock, on_progress=advance)
    writer.execute("ROLLBACK")
    writer.close()
    assert states == [5, 5, 5] and not os.path.lexists(dest) and sha(source) == before


def test_r11_the_default_maximum_wait_is_sixty_seconds_inclusive(source, dest, code_repo):
    assert df.DEFAULT_LOCK_WAIT_SECONDS == 60.0
    writer = exclusive_lock(source)
    clock, calls = Clock(), []

    def advance(status):
        calls.append(status)
        assert len(calls) <= 5, "la espera no se abortó al alcanzar el máximo"  # falla en vez de colgarse
        clock.now = 1000.0 + (59.999 if len(calls) == 1 else 60.0)

    with pytest.raises(df.FreezeRejected, match="espera por bloqueos"):
        do_freeze(source, dest, code_repo, clock=clock, on_progress=advance)
    writer.close()
    assert len(calls) == 2


def test_r13_a_lock_released_in_time_lets_a_late_finishing_step_complete(source, dest, code_repo):
    writer = exclusive_lock(source)
    clock, states = Clock(), []

    def hook(status):
        states.append(status)
        if status == 5:
            writer.execute("COMMIT")  # liberado con el reloj aún por debajo del máximo
        else:
            clock.now += 10_000  # el paso terminado llega «tarde»: no se aborta

    do_freeze(source, dest, code_repo, clock=clock, on_progress=hook)
    writer.close()
    assert states == [5, 101] and df.verify(dest)


def test_r14_an_active_writer_committing_between_retries_is_fully_included(source, dest, code_repo):
    base = count(source)
    writer = writer_connection(source)
    writer.execute("BEGIN EXCLUSIVE")
    writer.execute(INSERT_RESULT, ("espn_tennis_atp_w1",))
    clock, states, written = Clock(), [], [1]

    def hook(status):
        states.append(status)
        if status != 5:
            return
        writer.execute("COMMIT")
        if written[0] < 5:
            written[0] += 1
            writer.execute("BEGIN EXCLUSIVE")
            writer.execute(INSERT_RESULT, (f"espn_tennis_atp_w{written[0]}",))

    do_freeze(source, dest, code_repo, clock=clock, on_progress=hook)
    writer.close()
    assert states == [5, 5, 5, 5, 5, 101] and count(dest / DB) == base + 5


def unreadable(path: Path) -> None:
    os.chmod(path, 0o000)


def wal_without_auxiliaries(path: Path) -> None:
    connection = to_wal(path)
    connection.execute(INSERT_RESULT, ("espn_tennis_atp_x",))
    connection.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    connection.close()
    for suffix in ("-wal", "-shm"):
        auxiliary = path.with_name(path.name + suffix)
        if auxiliary.exists():
            auxiliary.unlink()


def not_a_database(path: Path) -> None:
    path.write_bytes(b"esto no es sqlite" * 100)


@pytest.mark.parametrize("breaker", [unreadable, wal_without_auxiliaries, not_a_database])
def test_r12_a_source_that_cannot_be_read_only_fails_without_publishing(source, dest, code_repo, monkeypatch, breaker):
    breaker(source)
    if breaker is wal_without_auxiliaries:
        try:
            probe = REAL_CONNECT(source.as_uri() + "?mode=ro", uri=True)
            probe.execute("SELECT COUNT(*) FROM event_results").fetchone()
            probe.close()
            pytest.skip("esta compilación de SQLite abre en mode=ro un WAL sin auxiliares")
        except sqlite3.OperationalError:
            pass
    names = listing(source.parent)
    mode, size = os.stat(source).st_mode, os.stat(source).st_size
    opened = []
    guarded = sqlite3.connect
    monkeypatch.setattr(sqlite3, "connect", lambda db, *a, **k: opened.append(str(db)) or guarded(db, *a, **k))
    with pytest.raises(df.FreezeRejected):
        do_freeze(source, dest, code_repo)
    assert not os.path.lexists(dest)
    assert [o for o in opened if "source.db" in o] == [source.as_uri() + "?mode=ro"]  # sin reintento en escritura
    assert listing(source.parent) == names and (os.stat(source).st_mode, os.stat(source).st_size) == (mode, size)


def make_hot_journal(path: Path) -> None:
    bulk = REAL_CONNECT(path)
    bulk.execute("CREATE TABLE relleno(x TEXT)")
    bulk.executemany("INSERT INTO relleno VALUES(?)", [("r" * 400,) for _ in range(5000)])
    bulk.commit()
    bulk.close()
    clean = sha(path)
    code = (
        "import sqlite3, os, sys\n"
        "c = sqlite3.connect(sys.argv[1], isolation_level=None)\n"
        "c.execute('PRAGMA synchronous=FULL'); c.execute('PRAGMA cache_size=10'); c.execute('PRAGMA cache_spill=ON')\n"
        "c.execute('BEGIN IMMEDIATE'); c.execute(\"UPDATE relleno SET x = 'SUCIO' || x\")\n"
        "os._exit(9)\n"
    )
    subprocess.run([sys.executable, "-I", "-c", code, str(path)], check=False)
    journal = path.with_name(path.name + "-journal")
    assert sha(path) != clean and journal.stat().st_size > 0  # precondición: diario pendiente de recuperar


def test_r15_a_pending_hot_journal_is_rejected_and_left_untouched(source, dest, code_repo):
    make_hot_journal(source)
    journal = source.with_name("source.db-journal")
    before = (sha(source), sha(journal))
    with pytest.raises(df.FreezeRejected, match="OperationalError"):
        do_freeze(source, dest, code_repo)
    assert (sha(source), sha(journal)) == before and not os.path.lexists(dest)


@pytest.mark.parametrize("scenario", ["success", "lock_timeout", "unreadable", "hot_journal"])
def test_r16_every_connection_to_the_source_is_a_read_only_uri(source, dest, code_repo, monkeypatch, scenario):
    writer = None
    if scenario == "lock_timeout":
        writer = exclusive_lock(source)
    elif scenario == "unreadable":
        unreadable(source)
    elif scenario == "hot_journal":
        make_hot_journal(source)
    calls = []
    guarded = sqlite3.connect

    def spy(database, *args, **kwargs):
        calls.append((str(database), args, kwargs))
        return guarded(database, *args, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", spy)
    clock = Clock()
    hook = (lambda status: setattr(clock, "now", clock.now + 100)) if scenario == "lock_timeout" else None
    if scenario == "success":
        do_freeze(source, dest, code_repo, clock=clock, on_progress=hook)
    else:
        with pytest.raises(df.FreezeRejected):
            do_freeze(source, dest, code_repo, clock=clock, on_progress=hook)
    if writer is not None:
        writer.close()
    to_source = [c for c in calls if str(source) in c[0] or source.as_uri() in c[0]]
    assert len(to_source) == 1
    database, _, kwargs = to_source[0]
    assert database == source.as_uri() + "?mode=ro" and kwargs == {"uri": True, "timeout": 0}
    assert "immutable" not in database and "nolock" not in database


def test_r16_only_the_backup_runs_on_the_source(source, dest, code_repo, monkeypatch):
    """Sobre la conexión del origen no se ejecuta ninguna consulta ni PRAGMA."""
    statements = []
    guarded = sqlite3.connect

    def spy(database, *args, **kwargs):
        connection = guarded(database, *args, **kwargs)
        if str(database) == source.as_uri() + "?mode=ro":
            connection.set_trace_callback(statements.append)
        return connection

    monkeypatch.setattr(sqlite3, "connect", spy)
    do_freeze(source, dest, code_repo)
    assert statements == []


@pytest.mark.parametrize("keep_shm", [True, False], ids=["con_shm", "sin_shm"])
def test_r17_without_concurrent_writes_the_main_file_and_the_wal_do_not_change(tmp_path, source, dest, code_repo, keep_shm):
    writer = to_wal(source)
    writer.execute(INSERT_RESULT, ("espn_tennis_atp_r17",))
    origin = tmp_path / "wal_en_reposo"
    origin.mkdir()
    for suffix in ("", "-wal") + (("-shm",) if keep_shm else ()):
        shutil.copyfile(str(source) + suffix, origin / ("s.db" + suffix))
    writer.close()  # los archivos están preparados; nadie escribe en `origin` a partir de aquí
    database, wal = origin / "s.db", origin / "s.db-wal"
    assert (origin / "s.db-shm").exists() is keep_shm and wal.stat().st_size > 0
    before = (sha(database), sha(wal))
    do_freeze(database, dest, code_repo)
    assert (sha(database), sha(wal)) == before  # nada se afirma sobre el -shm
    assert count(dest / DB) == 13


# ---------------------------------------------------------------------
# A2a, A2b, A3a, A4, A5: fallos tras publicar la copia
# ---------------------------------------------------------------------


def staged_db(path, *_):
    return ".staging-" in str(path) and Path(path).name == DB


def record_temp(path, *_):
    return Path(path).name.endswith(".tmp")


AFTER_PUBLICATION_FAULTS = {
    "retirar_temporal_de_la_copia": ("_unlink", staged_db),
    "fsync_destino_tras_copia": ("_fsync_path", lambda p: Path(p).name == "destino"),
    "crear_temporal_del_acta": ("_create_exclusive", record_temp),
    "escribir_acta": ("_write_all", lambda fd, data: True),
    "sincronizar_acta": ("_fsync_descriptor", lambda fd: True),
    "enlazar_acta": ("_link", lambda src, dst: Path(dst).name == ACTA),
    "retirar_temporal_del_acta": ("_unlink", record_temp),
}


@pytest.mark.parametrize("step", sorted(AFTER_PUBLICATION_FAULTS))
def test_a2a_a_failure_after_publishing_the_copy_leaves_no_record_and_the_copy_intact(
    source, dest, code_repo, monkeypatch, copy_hashes, step
):
    name, predicate = AFTER_PUBLICATION_FAULTS[step]
    state = fail_when(monkeypatch, name, predicate)
    announced = []
    with pytest.raises(df.FreezeIncomplete) as info:
        do_freeze(source, dest, code_repo, announce=announced.append)
    assert state["hits"] == 1 and announced == []
    assert_incomplete_without_record(info, dest, copy_hashes[0])


@pytest.mark.parametrize("which", [2, 3], ids=["fsync_padre", "fsync_final"])
def test_a2a_a_failing_directory_sync_after_publication(source, dest, code_repo, monkeypatch, copy_hashes, which):
    real = df._fsync_path
    directories = []

    def failing(path):
        if Path(path).is_dir():
            directories.append(Path(path).name)
            if len(directories) == which:
                raise OSError(errno.EIO, "fallo inyectado")
        return real(path)

    monkeypatch.setattr(df, "_fsync_path", failing)
    with pytest.raises(df.FreezeIncomplete) as info:
        do_freeze(source, dest, code_repo)
    assert directories[:which] == ["destino", dest.parent.name, "destino"][:which]
    assert_incomplete_without_record(info, dest, copy_hashes[0])  # con `fsync_final`, el acta enlazada se retiró


def test_a2a_an_auxiliary_file_next_to_the_published_copy_is_an_incomplete_run(source, dest, code_repo, monkeypatch):
    real = df._link

    def link_and_pollute(src, dst):
        real(src, dst)
        if Path(dst).name == DB:
            (dest / (DB + "-wal")).write_text("ajeno")

    monkeypatch.setattr(df, "_link", link_and_pollute)
    with pytest.raises(df.FreezeIncomplete, match="auxiliares"):
        do_freeze(source, dest, code_repo)
    assert listing(dest) == [DB, DB + "-wal"] and (dest / (DB + "-wal")).read_text() == "ajeno"


def test_a2a_failing_to_report_success_is_not_success(source, dest, code_repo, copy_hashes):
    def broken_pipe(result):
        raise BrokenPipeError("salida cerrada")

    with pytest.raises(df.FreezeIncomplete) as info:
        do_freeze(source, dest, code_repo, announce=broken_pipe)
    assert_incomplete_without_record(info, dest, copy_hashes[0])


def test_a2b_when_the_linked_record_cannot_be_removed_the_run_reports_what_remains(source, dest, code_repo, monkeypatch):
    fail_when(monkeypatch, "_unlink", lambda p: Path(p).name == ACTA, times=99)
    announced = []

    def failing_announce(result):
        announced.append("intentado")
        raise OSError(errno.EIO, "fallo inyectado")

    with pytest.raises(df.FreezeIncomplete) as info:
        do_freeze(source, dest, code_repo, announce=failing_announce)
    message = str(info.value)
    assert set(info.value.remaining) == {DB, ACTA} and ACTA in message and "no se pudo retirar" in message
    assert "congelado completo" not in message and "NO uses este destino" in message
    assert df.verify(dest)  # límite documentado: `verify` comprueba consistencia, no el éxito anterior


def test_a_temporary_that_cannot_be_removed_is_reported_and_verify_rejects(source, dest, code_repo, monkeypatch):
    fail_when(monkeypatch, "_unlink", record_temp, times=99)
    with pytest.raises(df.FreezeIncomplete) as info:
        do_freeze(source, dest, code_repo)
    assert any(name.endswith(".tmp") for name in info.value.remaining) and ACTA not in info.value.remaining
    assert "no se pudo retirar el temporal del acta" in str(info.value)
    with pytest.raises(df.FreezeRejected):
        df.verify(dest)


@pytest.fixture
def incomplete(source, dest, code_repo, monkeypatch) -> Path:
    fail_when(monkeypatch, "_link", lambda src, dst: Path(dst).name == ACTA)
    with pytest.raises(df.FreezeIncomplete):
        do_freeze(source, dest, code_repo)
    monkeypatch.undo()
    return dest


def test_a3a_verify_rejects_the_incomplete_destination_without_touching_it(incomplete):
    before = full_state(incomplete)
    with pytest.raises(df.FreezeRejected, match="exactamente"):
        df.verify(incomplete)
    assert full_state(incomplete) == before


def test_a4_retrying_the_same_destination_is_rejected_and_changes_nothing(source, incomplete, code_repo):
    before = full_state(incomplete)
    with pytest.raises(df.FreezeRejected, match="ya existe"):
        do_freeze(source, incomplete, code_repo)
    assert full_state(incomplete) == before


def test_a5_a_new_destination_succeeds_and_leaves_the_incomplete_one_alone(source, incomplete, code_repo, tmp_path):
    before = full_state(incomplete)
    second = tmp_path / "destino_nuevo"
    do_freeze(source, second, code_repo)
    assert df.verify(second) and full_state(incomplete) == before


def test_a6a_a_process_killed_between_the_copy_and_the_record(source, dest, code_repo):
    code = textwrap.dedent(
        """
        import os, sys
        from pathlib import Path
        from src.evaluation import dataset_freeze as df
        real = df._link
        def link(src, dst):
            if Path(dst).name == "freeze_record.json":
                os._exit(9)
            real(src, dst)
        df._link = link
        df.freeze(sys.argv[1], sys.argv[2], repo_root=Path(sys.argv[3]))
        """
    )
    done = subprocess.run(
        [sys.executable, "-c", code, str(source), str(dest), str(code_repo)], cwd=PROJECT_ROOT, capture_output=True,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    assert done.returncode == 9, done.stderr
    assert DB in listing(dest) and ACTA not in listing(dest)
    before = full_state(dest)
    with pytest.raises(df.FreezeRejected):
        df.verify(dest)
    with pytest.raises(df.FreezeRejected, match="ya existe"):
        do_freeze(source, dest, code_repo)
    assert full_state(dest) == before


# ---------------------------------------------------------------------
# A7 y A8: acta no válida o sin copia
# ---------------------------------------------------------------------


def edit(**changes):
    return lambda record: canonical_json({**record, **changes})


def without(key):
    return lambda record: canonical_json({k: v for k, v in record.items() if k != key})


def rows(change):
    def apply(record):
        table_rows = dict(record["table_rows"])
        change(table_rows)
        return canonical_json({**record, "table_rows": table_rows})

    return apply


def raw(old: bytes, new: bytes):
    def apply(record):
        data = canonical_json(record)
        assert old in data
        return data.replace(old, new, 1)

    return apply


RECORD_MUTATIONS = {
    "truncada": lambda r: canonical_json(r)[:-5],
    "vacia": lambda r: b"",
    "con_espacios": lambda r: json.dumps(r, sort_keys=True).encode(),
    "salto_final": lambda r: canonical_json(r) + b"\n",
    "claves_sin_ordenar": lambda r: json.dumps(dict(reversed(list(r.items()))), separators=(",", ":")).encode(),
    "clave_duplicada": raw(b"{", b'{"method":"sqlite_backup_api",'),
    "clave_de_mas": edit(extra=1),
    "clave_de_menos": without("method"),
    "tamano_decimal": raw(b'"db_size_bytes":', b'"db_size_bytes":1.0,"x":'),
    "version_booleana": edit(schema_version=True),
    "version_2": edit(schema_version=2),
    "tipo_distinto": edit(document_type="otro"),
    "metodo_distinto": edit(method="cp"),
    "sqlite_corta": edit(sqlite_version="3.51"),
    "sha_mayusculas": lambda r: canonical_json({**r, "db_sha256": r["db_sha256"].upper()}),
    "sha_distinto": edit(db_sha256="0" * 64),
    "tamano_distinto": lambda r: canonical_json({**r, "db_size_bytes": r["db_size_bytes"] + 1}),
    "tamano_cero": edit(db_size_bytes=0),
    "tamano_booleano": edit(db_size_bytes=True),
    "integridad": edit(integrity_check="OK"),
    "recuento_distinto": rows(lambda t: t.update(event_results=t["event_results"] + 1)),
    "recuento_negativo": rows(lambda t: t.update(event_results=-1)),
    "recuento_booleano": rows(lambda t: t.update(event_results=True)),
    "falta_tabla_requerida": rows(lambda t: t.pop("event_results")),
    "tabla_inventada": rows(lambda t: t.update(fantasma=0)),
    "tabla_reservada": rows(lambda t: t.update(sqlite_sequence=3)),
    "filas_no_objeto": edit(table_rows=[]),
    "fecha_sin_microsegundos": edit(frozen_at_utc="2026-12-01T10:00:00Z"),
    "fecha_con_desplazamiento": edit(frozen_at_utc="2026-12-01T10:00:00.000000+00:00"),
    "fecha_imposible": edit(frozen_at_utc="2026-13-01T10:00:00.000000Z"),
    "commit_corto": edit(git_commit="abc"),
    "arbol_texto": edit(git_tree_clean="false"),
    "arbol_entero": edit(git_tree_clean=0),
    "nan": raw(b'"db_size_bytes":', b'"db_size_bytes":NaN,"x":'),
    "no_ascii": lambda r: canonical_json(r)[:-1] + "é}".encode("utf-8"),
    "no_objeto": lambda r: b"[]",
    "demasiado_grande": lambda r: canonical_json(r) + b" " * (df.MAX_RECORD_BYTES + 1),
    "anidada": lambda r: b"[" * 30_000 + b"]" * 30_000,
}


@pytest.mark.parametrize("mutation", sorted(RECORD_MUTATIONS))
def test_a7_an_invalid_or_mismatching_record_is_rejected(frozen, mutation):
    write_acta(frozen, RECORD_MUTATIONS[mutation](read_acta(frozen)))
    before = full_state(frozen)
    with pytest.raises(df.FreezeRejected):
        df.verify(frozen)
    assert full_state(frozen) == before


def sized_record(base: dict, size: int) -> bytes:
    record = {**base, "table_rows": {name: 0 for name in REQUIRED}}
    record["table_rows"]["t"] = 0
    missing = size - len(canonical_json(record))
    del record["table_rows"]["t"]
    record["table_rows"]["t" + "x" * missing] = 0
    data = canonical_json(record)
    assert len(data) == size
    return data


def test_a7_the_record_size_limit_is_inclusive_and_checked_before_parsing(frozen):
    base = read_acta(frozen)
    assert df.MAX_RECORD_BYTES == 65_536
    assert df.parse_record(sized_record(base, 65_536))
    with pytest.raises(df.FreezeRejected, match="más de 65536 bytes"):
        df.parse_record(sized_record(base, 65_537))
    with pytest.raises(df.FreezeRejected, match="más de 65536 bytes"):
        df.parse_record(b"x" * 65_537)


def test_a8_a_record_without_its_copy(frozen, source, code_repo):
    os.unlink(frozen / DB)
    before = full_state(frozen)
    with pytest.raises(df.FreezeRejected, match="exactamente"):
        df.verify(frozen)
    with pytest.raises(df.FreezeRejected, match="ya existe"):
        do_freeze(source, frozen, code_repo)
    assert full_state(frozen) == before


# ---------------------------------------------------------------------
# A9: fallos previos a publicar la copia
# ---------------------------------------------------------------------


BEFORE_PUBLICATION_FAULTS = {
    "crear_temporal": ("_mkdir", lambda p: Path(p).name.startswith(".staging-")),
    "backup": ("_backup", lambda *a: True),
    "cabecera": ("_check_header", lambda p: True),
    "integridad_y_esquema": ("_inspect", lambda p: True),
    "permisos": ("_chmod_read_only", lambda p: True),
    "crear_copia_temporal": ("_create_exclusive", staged_db),
    "sincronizar_copia": ("_fsync_copy", lambda d: True),
    "serializar_acta": ("serialize_record", lambda r: True),
    "enlazar_copia": ("_link", lambda src, dst: Path(dst).name == DB),
}


@pytest.mark.parametrize("step", sorted(BEFORE_PUBLICATION_FAULTS))
def test_a9_an_expected_failure_before_publication_leaves_no_destination_and_allows_retry(
    source, dest, code_repo, monkeypatch, step
):
    name, predicate = BEFORE_PUBLICATION_FAULTS[step]
    state = fail_when(monkeypatch, name, predicate)
    with pytest.raises(df.FreezeRejected):
        do_freeze(source, dest, code_repo)
    assert state["hits"] == 1 and not os.path.lexists(dest)
    do_freeze(source, dest, code_repo)
    assert df.verify(dest)


def test_a9_a_record_too_large_is_rejected_before_publishing_the_copy(source, dest, code_repo, monkeypatch):
    monkeypatch.setattr(df, "MAX_RECORD_BYTES", 50)
    with pytest.raises(df.FreezeRejected, match="supera el máximo"):
        do_freeze(source, dest, code_repo)
    assert not os.path.lexists(dest)


def test_a_cleanup_failure_before_publication_is_reported(source, dest, code_repo, monkeypatch):
    fail_when(monkeypatch, "_inspect", lambda p: True)
    fail_when(monkeypatch, "_unlink", staged_db, times=99)
    with pytest.raises(df.FreezeRejected) as info:
        do_freeze(source, dest, code_repo)
    assert "no se pudo retirar el directorio temporal" in str(info.value) and "quedó en el destino" in str(info.value)
    assert os.path.isdir(dest) and DB not in listing(dest)


# ---------------------------------------------------------------------
# A10 y A11: destino y colisiones
# ---------------------------------------------------------------------


@pytest.mark.parametrize("shape", ["directo", "anidado", "padre_enlazado", "puntos"])
def test_a10_a_destination_inside_the_repository_is_rejected(tmp_path, source, code_repo, shape):
    (code_repo / "sub").mkdir()
    if shape == "directo":
        target = code_repo / "nuevo"
    elif shape == "anidado":
        target = code_repo / "sub" / "nuevo"
    elif shape == "padre_enlazado":
        os.symlink(code_repo / "sub", tmp_path / "atajo")
        target = tmp_path / "atajo" / "nuevo"
    else:
        target = Path(f"{tmp_path}/origen/../code/nuevo")
    before = sorted(str(p) for p in code_repo.rglob("*") if ".git" not in p.parts)
    with pytest.raises(df.FreezeRejected, match="repositorio"):
        do_freeze(source, target, code_repo)
    assert sorted(str(p) for p in code_repo.rglob("*") if ".git" not in p.parts) == before


def test_a10_the_real_repository_is_rejected_by_default(source):
    target = PROJECT_ROOT / "no_debe_crearse_pr6a"
    with pytest.raises(df.FreezeRejected, match="repositorio"):
        df.freeze(source, target)
    assert not os.path.lexists(target)


@pytest.mark.parametrize("bad", ["relativa/destino", "", "/"])
def test_a_destination_must_be_a_new_absolute_path(source, code_repo, bad):
    with pytest.raises(df.FreezeRejected):
        do_freeze(source, bad, code_repo)


def test_a11a_a_destination_created_by_someone_else_just_before_mkdir_is_kept(source, dest, code_repo, monkeypatch):
    real = df._mkdir

    def race(path):
        if Path(path) == dest.resolve():
            dest.mkdir()
        return real(path)

    monkeypatch.setattr(df, "_mkdir", race)
    with pytest.raises(df.FreezeRejected, match="ya existe"):
        do_freeze(source, dest, code_repo)
    assert listing(dest) == []  # el directorio ajeno sigue ahí, aunque esté vacío


def test_a_failing_destination_creation_leaves_nothing(source, dest, code_repo, monkeypatch):
    fail_when(monkeypatch, "_mkdir", lambda p: Path(p).name == "destino", PermissionError(errno.EACCES, "sin acceso"))
    with pytest.raises(df.FreezeRejected, match="PermissionError"):
        do_freeze(source, dest, code_repo)
    assert not os.path.lexists(dest)


def test_interruption_right_after_creating_the_destination_is_cleaned(source, dest, code_repo, monkeypatch):
    fail_when(monkeypatch, "_mkdir", lambda p: Path(p).name == "destino", KeyboardInterrupt(), after=True)
    with pytest.raises(KeyboardInterrupt):
        do_freeze(source, dest, code_repo)
    assert not os.path.lexists(dest)


def test_interruption_before_the_temporary_directory_is_confirmed_keeps_and_reports_it(
    source, dest, code_repo, monkeypatch, capsys
):
    """Sin identidad confirmada no se borra: el directorio (vacío) queda y se informa; la interrupción se propaga."""
    fail_when(monkeypatch, "_mkdir", lambda p: Path(p).name.startswith(".staging-"), KeyboardInterrupt(), after=True)
    with pytest.raises(KeyboardInterrupt):
        do_freeze(source, dest, code_repo)
    left = listing(dest)
    assert len(left) == 1 and left[0].startswith(".staging-") and listing(dest / left[0]) == []
    err = capsys.readouterr().err
    assert "se conserva" in err and left[0] in err


def test_a_missing_parent_is_rejected(tmp_path, source, code_repo):
    with pytest.raises(df.FreezeRejected, match="padre"):
        do_freeze(source, tmp_path / "no_existe" / "destino", code_repo)
    assert not (tmp_path / "no_existe").exists()


@pytest.mark.parametrize("kind", ["directorio_vacio", "archivo", "enlace_a_directorio", "enlace_roto"])
def test_a11a_an_existing_destination_is_never_replaced(tmp_path, source, dest, code_repo, kind):
    other = tmp_path / "otro"
    other.mkdir()
    if kind == "directorio_vacio":
        dest.mkdir()
    elif kind == "archivo":
        dest.write_text("ajeno")
    elif kind == "enlace_a_directorio":
        os.symlink(other, dest)
    else:
        os.symlink(tmp_path / "nada", dest)
    info = os.lstat(dest)
    with pytest.raises(df.FreezeRejected, match="ya existe"):
        do_freeze(source, dest, code_repo)
    after = os.lstat(dest)
    assert (after.st_ino, after.st_mode, after.st_mtime_ns) == (info.st_ino, info.st_mode, info.st_mtime_ns)
    assert os.listdir(other) == [] and not (tmp_path / "nada").exists()


def plant_before_link(monkeypatch, dest: Path, name: str) -> dict:
    """Crea un archivo AJENO con ese nombre justo antes de que la herramienta lo enlace."""
    seen = {}
    real = df._link

    def link(src, dst):
        if Path(dst).name == name:
            Path(dst).write_text("archivo ajeno")
            seen["state"] = full_state(Path(dst))
        return real(src, dst)

    monkeypatch.setattr(df, "_link", link)
    return seen


def test_a11b_a_foreign_file_where_the_copy_goes_is_kept_and_the_run_is_rejected(source, dest, code_repo, monkeypatch):
    seen = plant_before_link(monkeypatch, dest, DB)
    with pytest.raises(df.FreezeRejected, match="no se retiró el destino"):
        do_freeze(source, dest, code_repo)
    assert listing(dest) == [DB] and full_state(dest / DB) == seen["state"]


def test_a11c_a_foreign_record_is_left_untouched_and_the_run_is_incomplete(
    source, dest, code_repo, monkeypatch, copy_hashes
):
    seen = plant_before_link(monkeypatch, dest, ACTA)
    with pytest.raises(df.FreezeIncomplete) as info:
        do_freeze(source, dest, code_repo)
    assert full_state(dest / ACTA) == seen["state"]  # mismo inodo, bytes y metadatos
    assert listing(dest) == sorted([DB, ACTA]) and sha(dest / DB) == copy_hashes[0]
    message = str(info.value)
    assert "esta ejecución no publicó su acta" in message and "se conserva" in message


def test_a_foreign_record_survives_a_failure_that_happens_before_the_record_step(
    source, dest, code_repo, monkeypatch
):
    real = df._link

    def link_then_plant(src, dst):
        real(src, dst)
        if Path(dst).name == DB:
            (dest / ACTA).write_text("ajeno")
            raise OSError(errno.EIO, "fallo inyectado")

    monkeypatch.setattr(df, "_link", link_then_plant)
    with pytest.raises(df.FreezeIncomplete, match="se conserva"):
        do_freeze(source, dest, code_repo)
    assert (dest / ACTA).read_text() == "ajeno"


# ---------------------------------------------------------------------
# Solo se retira lo propio: colisiones al crear los temporales
# ---------------------------------------------------------------------


def tree_state(root: Path) -> dict:
    """Todo lo que cuelga de `root`, sin seguir enlaces: tipo, inodo, tamaño, `mtime` y contenido."""
    state = {}
    for path in [root, *sorted(root.rglob("*"))] if root.is_dir() and not root.is_symlink() else [root]:
        info = os.lstat(path)
        if stat.S_ISLNK(info.st_mode):
            content = os.readlink(path)
        else:
            content = path.read_bytes() if stat.S_ISREG(info.st_mode) else None
        state[str(path)] = (info.st_mode, info.st_ino, info.st_size, content)
    return state


def foreign_directory(path: Path) -> Path:
    """Un directorio ajeno con archivos, entre ellos nombres que la herramienta usa en su temporal."""
    path.mkdir()
    for name in (DB, DB + "-wal", "otro.txt"):
        (path / name).write_text(f"ajeno {name}")
    return path


@pytest.mark.parametrize("kind", ["directorio", "directorio_vacio", "archivo", "enlace_a_directorio_externo"])
def test_a_collision_creating_the_temporary_directory_keeps_the_foreign_object(
    tmp_path, source, dest, code_repo, monkeypatch, kind
):
    external = foreign_directory(tmp_path / "externo")
    real = df._mkdir
    planted = {}

    def collide(path):
        path = Path(path)
        if path.name.startswith(".staging-"):
            if kind == "directorio":
                foreign_directory(path)
            elif kind == "directorio_vacio":
                path.mkdir()
            elif kind == "archivo":
                path.write_text("ajeno")
            else:
                os.symlink(external, path)
            planted["path"], planted["state"] = path, tree_state(path)
        return real(path)

    monkeypatch.setattr(df, "_mkdir", collide)
    before_external = tree_state(external)
    with pytest.raises(df.FreezeRejected) as info:
        do_freeze(source, dest, code_repo)
    path = planted["path"]
    assert tree_state(path) == planted["state"]  # intacto, con su contenido
    assert tree_state(external) == before_external  # nada se borró a través del enlace
    assert listing(dest) == [path.name]
    message = str(info.value)
    assert "FileExistsError" in message and "se conserva" in message and path.name in message


@pytest.mark.parametrize("kind", ["archivo", "enlace_a_archivo_externo", "directorio"])
def test_a_collision_creating_the_record_temporary_keeps_the_foreign_object(
    tmp_path, source, dest, code_repo, monkeypatch, copy_hashes, kind
):
    external = tmp_path / "externo.txt"
    external.write_text("externo ajeno")
    real = df._create_exclusive
    planted = {}

    def collide(path):
        path = Path(path)
        if not path.name.endswith(".tmp"):  # la copia temporal también se crea en exclusiva
            return real(path)
        if kind == "archivo":
            path.write_text("ajeno")
        elif kind == "enlace_a_archivo_externo":
            os.symlink(external, path)
        else:
            foreign_directory(path)
        planted["path"], planted["state"] = path, tree_state(path)
        return real(path)

    monkeypatch.setattr(df, "_create_exclusive", collide)
    before_external = tree_state(external)
    with pytest.raises(df.FreezeIncomplete) as info:
        do_freeze(source, dest, code_repo)
    path = planted["path"]
    assert tree_state(path) == planted["state"] and tree_state(external) == before_external
    assert listing(dest) == sorted([DB, path.name]) and sha(dest / DB) == copy_hashes[0]
    assert "se conserva" in str(info.value) and path.name in info.value.remaining


@pytest.mark.parametrize("phase", ["antes_de_publicar", "despues_de_publicar"])
def test_foreign_content_inside_the_own_temporary_directory_is_kept(source, dest, code_repo, monkeypatch, phase):
    real = df._backup
    planted = {}

    def backup_then_intrude(origin, staged, *args):
        result = real(origin, staged, *args)
        intruder = staged.parent / "ajeno.txt"
        intruder.write_text("ajeno")
        planted["path"] = intruder
        return result

    monkeypatch.setattr(df, "_backup", backup_then_intrude)
    if phase == "antes_de_publicar":
        fail_when(monkeypatch, "_inspect", lambda p: True)
        expected = df.FreezeRejected
    else:
        expected = df.FreezeIncomplete
    with pytest.raises(expected, match="no se pudo retirar el directorio temporal"):
        do_freeze(source, dest, code_repo)
    intruder = planted["path"]
    assert intruder.read_text() == "ajeno" and listing(intruder.parent) == ["ajeno.txt"]
    assert (DB in listing(dest)) is (phase == "despues_de_publicar") and ACTA not in listing(dest)


def test_a_temporary_directory_replaced_by_a_foreign_one_is_kept(source, dest, code_repo, monkeypatch):
    planted = {}

    def replace_then_fail(path):
        staging = Path(path).parent
        os.rename(staging, staging.parent.parent / "temporal_movido")
        foreign_directory(staging)
        planted["path"], planted["state"] = staging, tree_state(staging)
        raise OSError(errno.EIO, "fallo inyectado")

    monkeypatch.setattr(df, "_inspect", replace_then_fail)
    with pytest.raises(df.FreezeRejected, match="se conserva"):
        do_freeze(source, dest, code_repo)
    assert tree_state(planted["path"]) == planted["state"]


def test_a_record_temporary_replaced_by_a_foreign_file_is_kept(source, dest, code_repo, monkeypatch):
    planted = {}

    def replace_then_fail(descriptor):
        temporary = next(dest.glob(".freeze_record.json.*.tmp"))
        other = dest.parent / "sustituto"
        other.write_text("sustituto ajeno")
        os.replace(other, temporary)
        planted["path"], planted["state"] = temporary, tree_state(temporary)
        raise OSError(errno.EIO, "fallo inyectado")

    monkeypatch.setattr(df, "_fsync_descriptor", replace_then_fail)
    with pytest.raises(df.FreezeIncomplete, match="se conserva"):
        do_freeze(source, dest, code_repo)
    assert tree_state(planted["path"]) == planted["state"] and ACTA not in listing(dest)


# ---------------------------------------------------------------------
# Identidad de la copia temporal
# ---------------------------------------------------------------------


@pytest.mark.parametrize("mode", ["delete", "wal"])
def test_sqlite_writes_into_the_exclusively_created_file(source, dest, code_repo, monkeypatch, mode):
    """La copia publicada es el MISMO archivo que se creó vacío y en exclusiva: SQLite no lo reemplaza."""
    writer = to_wal(source) if mode == "wal" else writer_connection(source)
    writer.execute(INSERT_RESULT, ("espn_tennis_atp_identidad",))  # en WAL, así existe el `-wal`
    created = {}
    real = df._create_exclusive

    def spy(path):
        descriptor = real(path)
        if Path(path).name == DB:
            info = os.fstat(descriptor)
            created.update(identity=(info.st_dev, info.st_ino), size=info.st_size, links=info.st_nlink, path=Path(path))
        return descriptor

    monkeypatch.setattr(df, "_create_exclusive", spy)
    do_freeze(source, dest, code_repo)
    writer.close()
    published = os.stat(dest / DB)
    assert created["size"] == 0 and created["links"] == 1 and created["path"].parent.name.startswith(".staging-")
    assert (published.st_dev, published.st_ino) == created["identity"] and published.st_size > 0
    assert count(dest / DB) == 13 and df.verify(dest)


def test_the_identity_comes_from_the_creation_descriptor_and_it_stays_open_until_the_end(
    source, dest, code_repo, monkeypatch
):
    seen = {}
    real_identity, real_close = df._descriptor_identity, os.close

    def identity(descriptor):
        result = real_identity(descriptor)
        seen.setdefault("descriptor", descriptor)
        return result

    def check_open(result):
        info = os.fstat(seen["descriptor"])  # sigue abierto al anunciar el éxito
        assert (info.st_dev, info.st_ino) == (os.stat(dest / DB).st_dev, os.stat(dest / DB).st_ino)
        seen["announced"] = True

    monkeypatch.setattr(df, "_descriptor_identity", identity)
    do_freeze(source, dest, code_repo, announce=check_open)
    assert seen["announced"]
    with pytest.raises(OSError):
        os.fstat(seen["descriptor"])  # cerrado al terminar


def put_foreign(path: Path, kind: str, external: Path) -> dict:
    """Sustituye lo que haya en `path` por un objeto AJENO y devuelve su estado."""
    if os.path.lexists(path):
        os.unlink(path)
    if kind == "archivo":
        path.write_text("copia ajena")
    elif kind == "base_ajena":
        connection = REAL_CONNECT(path)
        connection.execute("CREATE TABLE ajena(x)")
        connection.commit()
        connection.close()
    elif kind == "enlace_externo":
        os.symlink(external, path)
    else:
        os.symlink(external.parent / "no_existe", path)
    return tree_state(path)


@pytest.fixture
def external(tmp_path) -> Path:
    path = tmp_path / "externo.db"
    connection = REAL_CONNECT(path)
    connection.execute("CREATE TABLE externa(x)")
    connection.commit()
    connection.close()
    return path


def staged_in(dest: Path) -> Path:
    return next(dest.glob(".staging-*")) / DB


@pytest.fixture
def calls(monkeypatch) -> list:
    """Registra qué pasos del acta y de la publicación llegan a ejecutarse sobre la ejecución."""
    log = []
    for name in ("_check_header", "_inspect", "sha256_file", "serialize_record", "_link"):
        real = getattr(df, name)
        monkeypatch.setattr(df, name, lambda *a, _n=name, _r=real: log.append(_n) or _r(*a))
    return log


def assert_kept_and_not_published(info, dest: Path, path: Path, state: dict) -> None:
    assert tree_state(path) == state, "el objeto ajeno cambió"
    assert listing(dest) == [path.parent.name] and DB in listing(path.parent)
    message = str(info.value)
    assert "se conserva" in message and path.parent.name in message


FOREIGN_KINDS = ["archivo", "base_ajena", "enlace_externo", "enlace_roto"]


@pytest.mark.parametrize("kind", FOREIGN_KINDS)
def test_a_copy_substituted_before_sqlite_opens_it_is_neither_written_nor_published(
    source, dest, code_repo, monkeypatch, external, calls, kind
):
    planted = {}
    guarded = sqlite3.connect

    def substitute_then_connect(database, *args, **kwargs):
        if ".staging-" in str(database) and not planted:
            path = staged_in(dest)
            planted.update(path=path, state=put_foreign(path, kind, external))
        return guarded(database, *args, **kwargs)

    before_external = tree_state(external)
    monkeypatch.setattr(sqlite3, "connect", substitute_then_connect)
    with pytest.raises(df.FreezeRejected) as info:
        do_freeze(source, dest, code_repo)
    assert tree_state(external) == before_external and not (external.parent / "no_existe").exists()
    assert tree_state(planted["path"]) == planted["state"]
    assert calls == [] and listing(dest) == [planted["path"].parent.name]


def test_a_copy_substituted_while_the_backup_runs_is_not_written_nor_published(
    source, dest, code_repo, external, calls
):
    writer = exclusive_lock(source)
    clock, planted = Clock(), {}

    def hook(status):
        if status == 5 and not planted:  # SQLite ya abrió la copia propia y aún no ha escrito
            path = staged_in(dest)
            planted.update(path=path, state=put_foreign(path, "base_ajena", external))
            writer.execute("COMMIT")

    with pytest.raises(df.FreezeRejected) as info:
        do_freeze(source, dest, code_repo, clock=clock, on_progress=hook)
    writer.close()
    assert tree_state(planted["path"]) == planted["state"] and "_link" not in calls
    assert listing(dest) == [planted["path"].parent.name]


@pytest.mark.parametrize(
    "point,never_called",
    [
        ("_backup", ["_check_header", "_inspect", "serialize_record", "_link"]),  # antes de calcular el acta
        ("_inspect", ["sha256_file", "serialize_record", "_link"]),
        ("serialize_record", ["_link"]),  # antes de publicar
    ],
)
@pytest.mark.parametrize("kind", FOREIGN_KINDS)
def test_a_substituted_copy_stops_the_run_before_the_next_step(
    source, dest, code_repo, monkeypatch, external, calls, point, never_called, kind
):
    real = getattr(df, point)
    planted = {}

    def run_then_substitute(*args):
        result = real(*args)
        path = staged_in(dest)
        planted.update(path=path, state=put_foreign(path, kind, external))
        calls.clear()
        return result

    monkeypatch.setattr(df, point, run_then_substitute)
    with pytest.raises(df.FreezeRejected) as info:
        do_freeze(source, dest, code_repo)
    assert [name for name in calls if name in never_called] == []
    assert_kept_and_not_published(info, dest, planted["path"], planted["state"])


@pytest.mark.parametrize("kind", FOREIGN_KINDS)
@pytest.mark.parametrize("point", ["_inspect", "_chmod_read_only", "_fsync_copy", "serialize_record"])
def test_a_substituted_copy_survives_the_cleanup_of_a_failing_run(
    source, dest, code_repo, monkeypatch, external, point, kind
):
    """El defecto corregido: un fallo antes de publicar ya no borra lo que hayan puesto en lugar de la copia."""
    planted = {}

    def substitute_then_fail(*args):
        path = staged_in(dest)
        planted.update(path=path, state=put_foreign(path, kind, external))
        raise OSError(errno.EIO, "fallo inyectado")

    monkeypatch.setattr(df, point, substitute_then_fail)
    with pytest.raises(df.FreezeRejected) as info:
        do_freeze(source, dest, code_repo)
    assert "fallo inyectado" in str(info.value)
    assert_kept_and_not_published(info, dest, planted["path"], planted["state"])


def test_a_substitution_does_not_change_the_permissions_of_the_foreign_file(source, dest, code_repo, monkeypatch):
    real = df._chmod_read_only
    planted = {}

    def substitute_then_chmod(descriptor):
        path = staged_in(dest)
        os.unlink(path)
        path.write_text("ajeno")
        os.chmod(path, 0o640)
        planted["path"] = path
        return real(descriptor)

    monkeypatch.setattr(df, "_chmod_read_only", substitute_then_chmod)
    with pytest.raises(df.FreezeRejected):
        do_freeze(source, dest, code_repo)
    assert stat.S_IMODE(os.stat(planted["path"]).st_mode) == 0o640 and planted["path"].read_text() == "ajeno"


def external_state(external: Path) -> tuple:
    """Bytes, número de enlaces e inodo del archivo externo."""
    info = os.stat(external)
    return external.read_bytes(), info.st_nlink, info.st_ino


def assert_published_name_is_the_foreign_object(published: Path, substitute: Path, kind: str, external: Path) -> None:
    """El nombre publicado es el MISMO objeto ajeno: si es un enlace simbólico, el propio enlace, sin seguirlo."""
    assert os.lstat(published).st_ino == os.lstat(substitute).st_ino
    if kind.startswith("enlace"):
        assert published.is_symlink() and os.readlink(published) == os.readlink(substitute)
        assert os.readlink(published) == str(external if kind == "enlace_externo" else external.parent / "no_existe")
    else:
        assert not published.is_symlink() and published.read_bytes() == substitute.read_bytes()


@pytest.mark.parametrize("kind", FOREIGN_KINDS)
def test_a_substitution_at_the_moment_of_linking_is_not_accepted_as_the_own_copy(
    source, dest, code_repo, monkeypatch, external, kind
):
    real = df._link
    planted = {}

    def substitute_then_link(src, dst):
        if Path(dst).name == DB:
            planted.update(path=Path(src), state=put_foreign(Path(src), kind, external))
        return real(src, dst)

    created = {}
    real_identity = df._descriptor_identity
    monkeypatch.setattr(df, "_descriptor_identity", lambda d: created.setdefault("copy", real_identity(d)))
    before = external_state(external)
    assert before[1] == 1
    monkeypatch.setattr(df, "_link", substitute_then_link)
    with pytest.raises(df.FreezeRejected, match="no es la copia que creó esta ejecución"):
        do_freeze(source, dest, code_repo)
    path = planted["path"]
    assert external_state(external) == before  # mismos bytes, mismo número de enlaces, mismo inodo
    assert not (external.parent / "no_existe").exists()
    assert tree_state(path) == planted["state"]
    # Límite sin atomicidad: queda un nombre `frozen.db` que es el objeto AJENO; se conserva, no es la copia propia,
    # no hay acta y `verify` lo rechaza.
    published = dest / DB
    assert_published_name_is_the_foreign_object(published, path, kind, external)
    assert (os.lstat(published).st_dev, os.lstat(published).st_ino) != created["copy"]
    assert listing(dest) == sorted([DB, path.parent.name]) and ACTA not in listing(dest)
    with pytest.raises(df.FreezeRejected):
        df.verify(dest)
    assert external_state(external) == before


@pytest.mark.parametrize("kind", FOREIGN_KINDS)
def test_a_substitution_at_the_moment_of_linking_the_record_keeps_the_foreign_object(
    source, dest, code_repo, monkeypatch, external, copy_hashes, kind
):
    real = df._link
    planted = {}

    def substitute_then_link(src, dst):
        if Path(dst).name == ACTA:
            planted.update(path=Path(src), state=put_foreign(Path(src), kind, external))
        return real(src, dst)

    before = external_state(external)
    monkeypatch.setattr(df, "_link", substitute_then_link)
    announced = []
    with pytest.raises(df.FreezeIncomplete, match="se conserva"):
        do_freeze(source, dest, code_repo, announce=announced.append)
    path = planted["path"]
    assert external_state(external) == before and announced == []
    assert tree_state(path) == planted["state"]
    assert_published_name_is_the_foreign_object(dest / ACTA, path, kind, external)
    assert listing(dest) == sorted([DB, ACTA, path.name]) and sha(dest / DB) == copy_hashes[0]
    with pytest.raises(df.FreezeRejected):
        df.verify(dest)


def test_both_publications_link_without_following_symlinks(source, dest, code_repo, monkeypatch):
    calls = []
    real = os.link

    def spy(src, dst, **kwargs):
        calls.append((Path(dst).name, kwargs))
        return real(src, dst, **kwargs)

    monkeypatch.setattr(os, "link", spy)
    do_freeze(source, dest, code_repo)
    assert calls == [(DB, {"follow_symlinks": False}), (ACTA, {"follow_symlinks": False})]


@pytest.mark.parametrize(
    "unsupported",
    [NotImplementedError("link: follow_symlinks unavailable"), OSError(errno.ENOTSUP, "no admitido")],
    ids=["no_implementado", "enotsup"],
)
@pytest.mark.parametrize("name", [DB, ACTA], ids=["copia", "acta"])
def test_a_platform_without_that_option_fails_without_a_retry_that_follows_links(
    source, dest, code_repo, monkeypatch, copy_hashes, name, unsupported
):
    calls = []
    real = os.link

    def platform_without_option(src, dst, **kwargs):
        calls.append((Path(dst).name, kwargs))
        if Path(dst).name == name:
            raise unsupported
        return real(src, dst, **kwargs)

    monkeypatch.setattr(os, "link", platform_without_option)
    expected = df.FreezeRejected if name == DB else df.FreezeIncomplete
    with pytest.raises(expected) as info:
        do_freeze(source, dest, code_repo)
    assert [c for c in calls if c[0] == name] == [(name, {"follow_symlinks": False})]  # un solo intento
    assert all(kwargs == {"follow_symlinks": False} for _, kwargs in calls)
    if name == DB:
        assert not os.path.lexists(dest)
    else:
        assert listing(dest) == [DB] and sha(dest / DB) == copy_hashes[0]
    if isinstance(unsupported, NotImplementedError):
        assert "sin seguir enlaces simbólicos" in str(info.value)


@pytest.mark.parametrize("kind", FOREIGN_KINDS)
def test_a_temporary_copy_substituted_after_publication_is_kept_and_the_run_is_incomplete(
    source, dest, code_repo, monkeypatch, external, copy_hashes, kind
):
    real = df._link
    planted = {}

    def link_then_substitute(src, dst):
        real(src, dst)
        if Path(dst).name == DB:
            planted.update(path=Path(src), state=put_foreign(Path(src), kind, external))

    monkeypatch.setattr(df, "_link", link_then_substitute)
    with pytest.raises(df.FreezeIncomplete, match="se conserva"):
        do_freeze(source, dest, code_repo)
    path = planted["path"]
    assert tree_state(path) == planted["state"] and sha(dest / DB) == copy_hashes[0]
    assert listing(dest) == sorted([DB, path.parent.name])


def test_a_foreign_file_already_at_the_temporary_copy_name_is_kept(source, dest, code_repo, monkeypatch):
    real = df._create_exclusive
    planted = {}

    def collide(path):
        path = Path(path)
        if path.name == DB:
            path.write_text("ajeno")
            planted.update(path=path, state=tree_state(path))
        return real(path)

    monkeypatch.setattr(df, "_create_exclusive", collide)
    with pytest.raises(df.FreezeRejected, match="FileExistsError") as info:
        do_freeze(source, dest, code_repo)
    assert_kept_and_not_published(info, dest, planted["path"], planted["state"])


@pytest.mark.parametrize("exception", [KeyboardInterrupt(), OSError(errno.EIO, "fallo inyectado")], ids=["interrupcion", "error"])
def test_without_a_recorded_identity_the_temporary_copy_is_kept_and_reported(
    source, dest, code_repo, monkeypatch, capsys, exception
):
    fail_when(monkeypatch, "_descriptor_identity", lambda d: True, exception)
    expected = KeyboardInterrupt if isinstance(exception, KeyboardInterrupt) else df.FreezeRejected
    with pytest.raises(expected) as info:
        do_freeze(source, dest, code_repo)
    staging = next(dest.glob(".staging-*"))
    assert listing(dest) == [staging.name] and listing(staging) == [DB] and (staging / DB).stat().st_size == 0
    report = capsys.readouterr().err if expected is KeyboardInterrupt else str(info.value)
    assert "frozen.db no consta como creado por esta ejecución: se conserva" in report


@pytest.mark.parametrize("suffix", ["-journal", "-wal", "-shm"])
def test_the_three_known_sqlite_auxiliaries_are_removed_by_name_inside_the_confirmed_temporary(
    source, dest, code_repo, monkeypatch, suffix
):
    """Excepción documentada: su identidad no puede confirmarse; se retiran solo dentro del temporal propio."""
    real = df._inspect

    planted = []

    def inspect_then_plant(path):
        result = real(path)
        if Path(path).parent.name.startswith(".staging-"):  # solo en el temporal, no al verificar después
            auxiliary = Path(path).parent / (DB + suffix)
            auxiliary.write_text("auxiliar")
            planted.append(auxiliary)
        return result

    monkeypatch.setattr(df, "_inspect", inspect_then_plant)
    do_freeze(source, dest, code_repo)
    assert len(planted) == 1 and not planted[0].exists()
    assert listing(dest) == sorted([DB, ACTA]) and df.verify(dest)


@pytest.mark.parametrize("why", ["copia_sustituida", "temporal_sustituido"])
def test_auxiliaries_are_not_removed_when_the_identity_does_not_match(source, dest, code_repo, monkeypatch, why):
    planted = {}

    def break_identity(path):
        staging = Path(path).parent
        if why == "copia_sustituida":
            os.unlink(path)
            Path(path).write_text("copia ajena")
        else:
            os.rename(staging, staging.parent.parent / "temporal_movido")
            staging.mkdir()
        for suffix in ("-journal", "-wal", "-shm"):
            (staging / (DB + suffix)).write_text("auxiliar ajeno")
        planted.update(path=staging, state=tree_state(staging))
        raise OSError(errno.EIO, "fallo inyectado")

    monkeypatch.setattr(df, "_inspect", break_identity)
    with pytest.raises(df.FreezeRejected, match="se conserva"):
        do_freeze(source, dest, code_repo)
    assert tree_state(planted["path"]) == planted["state"]


# ---------------------------------------------------------------------
# verify con memoria acotada
# ---------------------------------------------------------------------

HUGE = 256 * 1024 * 1024  # archivos dispersos: ocupan apenas disco, pero leerlos enteros reservaría 256 MiB
MEMORY_BOUND = 8 * 1024 * 1024


def make_sparse(path: Path, size: int = HUGE) -> None:
    with open(path, "wb") as handle:
        handle.truncate(size)


def opened_paths(monkeypatch) -> list:
    """Registra toda apertura de archivos (`open` e `io.open`, que es la que usa `pathlib`)."""
    seen = []
    real = io.open

    def spy(file, *args, **kwargs):
        seen.append(str(file))
        return real(file, *args, **kwargs)

    monkeypatch.setattr(io, "open", spy)
    monkeypatch.setattr(builtins, "open", spy)
    return seen


def verify_rejects_within_memory_bound(directory: Path, match: str) -> None:
    names = listing(directory)
    before = {n: os.lstat(directory / n).st_mtime_ns for n in names}
    tracemalloc.start()
    try:
        with pytest.raises(df.FreezeRejected, match=match):
            df.verify(directory)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert peak < MEMORY_BOUND, f"pico de {peak} bytes"
    assert listing(directory) == names and {n: os.lstat(directory / n).st_mtime_ns for n in names} == before


def test_an_oversized_record_is_rejected_without_reading_it_whole(frozen):
    with open(frozen / ACTA, "r+b") as handle:
        handle.truncate(HUGE)
    verify_rejects_within_memory_bound(frozen, "más de 65536 bytes")


def test_a_huge_extra_file_is_rejected_without_being_opened(frozen, monkeypatch):
    make_sparse(frozen / "volcado.bin")
    seen = opened_paths(monkeypatch)
    verify_rejects_within_memory_bound(frozen, "exactamente")
    assert not [p for p in seen if p.endswith("volcado.bin")]
    assert [p for p in seen if p.endswith(ACTA)]  # control: el registro de aperturas funciona


def test_a_huge_replaced_copy_is_hashed_in_chunks(frozen):
    os.unlink(frozen / DB)
    make_sparse(frozen / DB)
    os.chmod(frozen / DB, 0o444)
    verify_rejects_within_memory_bound(frozen, "tamaño")


# ---------------------------------------------------------------------
# A12 y A13: contenido y permisos del destino
# ---------------------------------------------------------------------


@pytest.mark.parametrize(
    "extra", [".DS_Store", DB + "-wal", DB + "-shm", DB + "-journal", ".freeze_record.json.0000.tmp", "otro/"]
)
def test_a12_any_extra_entry_makes_verify_fail(frozen, extra):
    if extra.endswith("/"):
        (frozen / extra).mkdir()
    else:
        (frozen / extra).write_text("x")
    before = full_state(frozen)
    with pytest.raises(df.FreezeRejected, match="exactamente"):
        df.verify(frozen)
    assert full_state(frozen) == before


@pytest.mark.parametrize("breaker", ["modo_0644", "segundo_enlace", "copia_enlace", "acta_enlace", "copia_directorio"])
def test_a13_permissions_links_and_types_are_required(tmp_path, frozen, breaker):
    outside = tmp_path / "fuera"
    outside.mkdir()
    if breaker == "modo_0644":
        os.chmod(frozen / DB, 0o644)
    elif breaker == "segundo_enlace":
        os.link(frozen / DB, outside / "otro_nombre")
    elif breaker in ("copia_enlace", "acta_enlace"):
        name = DB if breaker == "copia_enlace" else ACTA
        os.rename(frozen / name, outside / name)
        os.symlink(outside / name, frozen / name)
    else:
        os.unlink(frozen / DB)
        (frozen / DB).mkdir()
    with pytest.raises(df.FreezeRejected):
        df.verify(frozen)


@pytest.mark.parametrize("bad", ["relativo", "inexistente", "archivo", "enlace"])
def test_verify_rejects_invalid_arguments(tmp_path, frozen, bad):
    argument = {
        "relativo": "destino", "inexistente": tmp_path / "nada", "archivo": frozen / ACTA, "enlace": tmp_path / "enlace",
    }[bad]
    if bad == "enlace":
        os.symlink(frozen, argument)
    with pytest.raises(df.FreezeRejected):
        df.verify(argument)


def test_verify_checks_the_header_before_opening_sqlite(frozen, monkeypatch):
    copy = frozen / DB
    os.chmod(copy, 0o644)
    data = bytearray(copy.read_bytes())
    data[18:20] = b"\x02\x02"
    copy.write_bytes(bytes(data))
    os.chmod(copy, 0o444)
    write_acta(frozen, {**read_acta(frozen), "db_sha256": sha(copy)})
    opened = []
    guarded = sqlite3.connect
    monkeypatch.setattr(sqlite3, "connect", lambda db, *a, **k: opened.append(str(db)) or guarded(db, *a, **k))
    with pytest.raises(df.FreezeRejected, match="WAL"):
        df.verify(frozen)
    assert opened == [] and listing(frozen) == sorted([DB, ACTA])


def test_verify_opens_the_copy_only_read_only(frozen, monkeypatch):
    opened = []
    guarded = sqlite3.connect
    monkeypatch.setattr(sqlite3, "connect", lambda db, *a, **k: opened.append(str(db)) or guarded(db, *a, **k))
    df.verify(frozen)
    assert [o for o in opened if o != ":memory:"] == [(frozen / DB).as_uri() + "?mode=ro"]


# ---------------------------------------------------------------------
# A14 y A15: Git
# ---------------------------------------------------------------------


@pytest.mark.parametrize("case", ["ausente", "falla", "sin_repositorio", "sin_commit", "subdirectorio"])
def test_a14_without_a_readable_git_state_nothing_is_created(tmp_path, source, dest, code_repo, monkeypatch, case):
    root = code_repo
    if case == "ausente":
        def missing(*args):
            raise FileNotFoundError("git")

        monkeypatch.setattr(df, "_git_run", missing)
    elif case == "falla":
        monkeypatch.setattr(df, "_git_run", lambda *a: SimpleNamespace(returncode=128, stdout=b""))
    elif case == "sin_repositorio":
        root = tmp_path / "plano"
        root.mkdir()
    elif case == "sin_commit":
        root = tmp_path / "vacio"
        root.mkdir()
        git_init(root)
    else:
        root = code_repo / "sub"
        root.mkdir()
    with pytest.raises(df.FreezeRejected):
        df.freeze(source, dest, repo_root=root)
    assert not os.path.lexists(dest)


def test_a15_a_dirty_tree_is_recorded_and_not_rejected(source, dest, code_repo):
    (code_repo / "sin_rastrear.txt").write_text("x")
    result = do_freeze(source, dest, code_repo)
    assert result.record["git_tree_clean"] is False and df.verify(dest)


def test_git_environment_variables_cannot_redirect_the_repository(tmp_path, source, dest, code_repo, monkeypatch):
    other = tmp_path / "otro_repo"
    other.mkdir()
    git_init(other)
    (other / "y").write_text("y")
    git_accept(other, "otro")
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(other))
    result = do_freeze(source, dest, code_repo)
    monkeypatch.delenv("GIT_DIR")
    monkeypatch.delenv("GIT_WORK_TREE")
    assert result.record["git_commit"] == git(code_repo, "rev-parse", "HEAD")


# ---------------------------------------------------------------------
# A16 y A17: esquema requerido y tablas ajenas
# ---------------------------------------------------------------------


def script_sql(*statements):
    def apply(connection):
        for statement in statements:
            connection.execute(statement)

    return apply


SCHEMA_BREAKERS = {
    "sin_indice": script_sql("DROP INDEX idx_event_results_event"),
    "sin_trigger": script_sql("DROP TRIGGER trg_feature_snapshots_no_delete"),
    "trigger_homonimo_vacio": script_sql(
        "DROP TRIGGER trg_event_results_no_delete",
        "CREATE TRIGGER trg_event_results_no_delete BEFORE DELETE ON event_results BEGIN SELECT 1; END",
    ),
    "indice_distinto": script_sql(
        "DROP INDEX idx_event_results_event", "CREATE INDEX idx_event_results_event ON event_results(sport)"
    ),
    "tabla_con_otra_columna": script_sql("ALTER TABLE event_results ADD COLUMN extra TEXT"),
}


@pytest.mark.parametrize("breaker", sorted(SCHEMA_BREAKERS))
def test_a16_a_missing_or_different_schema_object_is_rejected_when_freezing(source, dest, code_repo, breaker):
    connection = REAL_CONNECT(source)
    SCHEMA_BREAKERS[breaker](connection)
    connection.commit()
    connection.close()
    before = sha(source)
    with pytest.raises(df.FreezeRejected, match="esquema requerido"):
        do_freeze(source, dest, code_repo)
    assert not os.path.lexists(dest) and sha(source) == before  # nunca crea ni repara


@pytest.mark.parametrize("breaker", sorted(SCHEMA_BREAKERS))
def test_a16_a_missing_or_different_schema_object_is_rejected_when_verifying(frozen, breaker):
    reseal(frozen, SCHEMA_BREAKERS[breaker])
    before = full_state(frozen)
    with pytest.raises(df.FreezeRejected, match="esquema requerido"):
        df.verify(frozen)
    assert full_state(frozen) == before


def test_reseal_without_a_schema_change_still_verifies(frozen):
    reseal(frozen, script_sql("CREATE TABLE extra(x)"))
    assert df.verify(frozen)["table_rows"]["extra"] == 0


def test_a17_every_non_reserved_table_is_counted(source, dest, code_repo):
    connection = REAL_CONNECT(source)
    connection.execute("CREATE TABLE raw_captures(x)")
    connection.executemany("INSERT INTO raw_captures VALUES(?)", [(i,) for i in range(7)])
    connection.execute('CREATE TABLE "con ""comillas"" y espacio"(y)')
    connection.execute("CREATE TRIGGER extra_trigger AFTER INSERT ON raw_captures BEGIN SELECT 1; END")
    connection.commit()
    connection.close()
    record = do_freeze(source, dest, code_repo).record
    assert record["table_rows"]["raw_captures"] == 7 and record["table_rows"]['con "comillas" y espacio'] == 0
    assert set(record["table_rows"]) == set(REQUIRED) | {"raw_captures", 'con "comillas" y espacio'}
    assert df.verify(dest)


def break_integrity(path: Path) -> None:
    """Índice ajeno al esquema requerido cuyo contenido deja de corresponder a su definición (se cambia, en los
    bytes, la columna que declara): `integrity_check` deja de devolver «ok»."""
    connection = REAL_CONNECT(path)
    connection.execute("CREATE TABLE zeta(a, b)")
    connection.executemany("INSERT INTO zeta VALUES(?, ?)", [(i, -i) for i in range(1, 20)])
    connection.execute("CREATE INDEX zeta_idx ON zeta(a)")
    connection.commit()
    connection.close()
    data = path.read_bytes()
    declared = b"CREATE INDEX zeta_idx ON zeta(a)"
    assert data.count(declared) == 1
    path.write_bytes(data.replace(declared, b"CREATE INDEX zeta_idx ON zeta(b)"))


def integrity_of(path: Path):
    connection = REAL_CONNECT(path.as_uri() + "?mode=ro", uri=True)
    try:
        return connection.execute("PRAGMA integrity_check").fetchall()
    finally:
        connection.close()


def test_a_source_failing_integrity_check_is_rejected_when_freezing(source, dest, code_repo):
    break_integrity(source)
    assert integrity_of(source) != [("ok",)]  # precondición
    with pytest.raises(df.FreezeRejected, match="integrity_check"):
        do_freeze(source, dest, code_repo)
    assert not os.path.lexists(dest)


def test_a_copy_failing_integrity_check_is_rejected_when_verifying(frozen):
    os.chmod(frozen / DB, 0o644)
    break_integrity(frozen / DB)
    reseal(frozen, lambda connection: None)
    assert integrity_of(frozen / DB) != [("ok",)]  # precondición: el acta es coherente, solo falla la integridad
    with pytest.raises(df.FreezeRejected, match="integrity_check"):
        df.verify(frozen)


def test_the_destination_is_checked_again_after_creating_it(source, dest, code_repo, monkeypatch):
    real = df._assert_outside_repository
    seen = []

    def second_time_fails(candidate, repo_root):
        seen.append(os.path.isdir(candidate))
        if len(seen) == 2:
            raise df.FreezeRejected("el destino no puede ser el repositorio ni estar dentro de él")
        return real(candidate, repo_root)

    monkeypatch.setattr(df, "_assert_outside_repository", second_time_fails)
    with pytest.raises(df.FreezeRejected, match="repositorio"):
        do_freeze(source, dest, code_repo)
    assert seen == [False, True] and not os.path.lexists(dest)


def test_a_second_hard_link_on_the_published_copy_is_incomplete(tmp_path, source, dest, code_repo, monkeypatch):
    real = df._link

    def link_twice(src, dst):
        real(src, dst)
        if Path(dst).name == DB:
            os.link(dst, tmp_path / "otro_nombre")

    monkeypatch.setattr(df, "_link", link_twice)
    with pytest.raises(df.FreezeIncomplete, match="un solo enlace"):
        do_freeze(source, dest, code_repo)
    assert listing(dest) == [DB]


def test_git_is_queried_without_optional_locks_and_without_redirecting_variables(source, dest, code_repo, monkeypatch):
    calls = []
    real = subprocess.run

    def spy(command, *args, **kwargs):
        calls.append((list(command), kwargs.get("env") or {}))
        return real(command, *args, **kwargs)

    monkeypatch.setenv("GIT_INDEX_FILE", "/no/debe/usarse")
    monkeypatch.setattr(df.subprocess, "run", spy)
    do_freeze(source, dest, code_repo)
    assert [c[0][-1] for c in calls] == ["--show-toplevel", "HEAD^{commit}", "--untracked-files=all"]
    for command, env in calls:
        assert command[:2] == ["git", "--no-optional-locks"]
        assert [k for k in env if k.startswith("GIT_")] == ["GIT_NO_REPLACE_OBJECTS"]


# ---------------------------------------------------------------------
# Complementarias: errores e interrupciones
# ---------------------------------------------------------------------


@pytest.mark.parametrize("exception", [KeyboardInterrupt(), RuntimeError("defecto inesperado")], ids=["interrupcion", "inesperada"])
@pytest.mark.parametrize("step", ["backup_en_curso", "integridad_y_esquema", "sincronizar_copia", "antes_de_enlazar"])
def test_interruption_before_the_copy_is_published_propagates_after_cleanup(
    source, dest, code_repo, monkeypatch, step, exception
):
    kwargs = {}
    writer = None
    if step == "backup_en_curso":
        writer = exclusive_lock(source)

        def interrupt(status):
            raise exception

        kwargs["on_progress"] = interrupt
    elif step == "integridad_y_esquema":
        fail_when(monkeypatch, "_inspect", lambda p: True, exception)
    elif step == "sincronizar_copia":
        fail_when(monkeypatch, "_fsync_copy", lambda d: True, exception)
    else:
        fail_when(monkeypatch, "_link", lambda src, dst: Path(dst).name == DB, exception)
    with pytest.raises(type(exception)):
        do_freeze(source, dest, code_repo, **kwargs)
    if writer is not None:
        writer.close()
    assert not os.path.lexists(dest)


AFTER_LINK_POINTS = {
    "justo_tras_enlazar_la_copia": ("_link", lambda src, dst: Path(dst).name == DB, True),
    "retirando_el_temporal": ("_unlink", staged_db, False),
    "escribiendo_el_acta": ("_write_all", lambda fd, data: True, False),
    "justo_tras_enlazar_el_acta": ("_link", lambda src, dst: Path(dst).name == ACTA, True),
    "sincronizando_al_final": ("_fsync_path", lambda p: Path(p).name == "destino" and (Path(p) / ACTA).exists(), False),
}


@pytest.mark.parametrize("exception", [KeyboardInterrupt(), RuntimeError("defecto inesperado")], ids=["interrupcion", "inesperada"])
@pytest.mark.parametrize("point", sorted(AFTER_LINK_POINTS))
def test_interruption_after_the_copy_is_published_is_incomplete_and_withdraws_the_own_record(
    source, dest, code_repo, monkeypatch, copy_hashes, point, exception
):
    name, predicate, after = AFTER_LINK_POINTS[point]
    state = fail_when(monkeypatch, name, predicate, exception, after=after)
    with pytest.raises(df.FreezeIncomplete) as info:
        do_freeze(source, dest, code_repo)
    assert state["hits"] == 1 and info.value.cause is exception
    assert_incomplete_without_record(info, dest, copy_hashes[0])


def test_the_phase_is_decided_by_identity_not_by_an_internal_mark(source, dest, code_repo, monkeypatch):
    """Si `frozen.db` no es el archivo que esta ejecución enlazó, la copia propia no está publicada."""
    real = df._link

    def replace_after_link(src, dst):
        real(src, dst)
        if Path(dst).name == DB:
            os.unlink(dst)
            Path(dst).write_text("ajeno")
            raise OSError(errno.EIO, "fallo inyectado")

    monkeypatch.setattr(df, "_link", replace_after_link)
    with pytest.raises(df.FreezeRejected):
        do_freeze(source, dest, code_repo)
    assert (dest / DB).read_text() == "ajeno"


def test_an_unverifiable_phase_is_treated_as_published(source, dest, code_repo, monkeypatch):
    def blind(path):
        if Path(path).name == DB and Path(path).parent.name == "destino":
            raise PermissionError(errno.EACCES, "sin acceso")
        return os.lstat(path)

    monkeypatch.setattr(df, "_lstat", blind)
    with pytest.raises(df.FreezeIncomplete):
        do_freeze(source, dest, code_repo)


@pytest.mark.parametrize("how", ["sustituida", "no_comprobable", "sin_acceso_a_borrar"])
def test_a_record_whose_identity_cannot_be_confirmed_is_kept(source, dest, code_repo, monkeypatch, how):
    """Complementaria: identidad del acta distinta o no confirmable. Se conserva, se informa y es código 4."""
    replacement = {}

    def sabotage(result):
        path = dest / ACTA
        if how == "sustituida":
            other = dest.parent / "sustituto"
            other.write_text("sustituto ajeno")
            os.replace(other, path)
            replacement["state"] = full_state(path)
        elif how == "no_comprobable":
            real = df._lstat

            def blind(target):
                if Path(target) == path:
                    raise PermissionError(errno.EACCES, "sin acceso")
                return real(target)

            monkeypatch.setattr(df, "_lstat", blind)
        else:
            fail_when(monkeypatch, "_unlink", lambda p: Path(p) == path, times=99)
        raise RuntimeError("fallo tras enlazar el acta")

    with pytest.raises(df.FreezeIncomplete) as info:
        do_freeze(source, dest, code_repo, announce=sabotage)
    assert os.path.lexists(dest / ACTA) and ACTA in info.value.remaining
    if how == "sustituida":
        assert full_state(dest / ACTA) == replacement["state"] and "se conserva" in str(info.value)
    elif how == "no_comprobable":
        assert "no se pudo confirmar la identidad" in str(info.value) and "se conserva" in str(info.value)
    else:
        assert "no se pudo retirar" in str(info.value)


# ---------------------------------------------------------------------
# Complementarias: argumentos, origen, línea de órdenes y límites de importación
# ---------------------------------------------------------------------


@pytest.mark.parametrize("bad", [0, -1, float("nan"), float("inf"), True, "60", None])
def test_the_lock_wait_must_be_a_finite_positive_number(source, dest, code_repo, bad):
    with pytest.raises(df.FreezeRejected, match="finito y positivo"):
        do_freeze(source, dest, code_repo, lock_wait_seconds=bad)
    assert not os.path.lexists(dest)


@pytest.mark.parametrize("kind", ["inexistente", "directorio"])
def test_the_source_must_be_an_existing_regular_file(tmp_path, dest, code_repo, kind):
    path = tmp_path / "no_existe.db"
    if kind == "directorio":
        path.mkdir()
    with pytest.raises(df.FreezeRejected, match="origen"):
        do_freeze(path, dest, code_repo)
    assert not os.path.lexists(dest) and (kind == "directorio" or not path.exists())


def test_a_symlinked_source_is_resolved_to_the_regular_file(tmp_path, source, dest, code_repo):
    os.symlink(source, tmp_path / "enlace.db")
    do_freeze(tmp_path / "enlace.db", dest, code_repo)
    assert df.verify(dest)


def test_paths_with_spaces_question_marks_and_hashes_open_the_intended_file(tmp_path, source, code_repo):
    odd = tmp_path / "con espacio ? y #"
    odd.mkdir()
    shutil.copyfile(source, odd / "base ?mode=rw #1.db")
    do_freeze(odd / "base ?mode=rw #1.db", odd / "destino ? #", code_repo)
    assert df.verify(odd / "destino ? #") and listing(odd) == sorted(["base ?mode=rw #1.db", "destino ? #"])


def test_cli_exit_codes(tmp_path, source, code_repo, monkeypatch, capsys):
    good = tmp_path / "ok"
    assert script.main(["freeze", "--source", str(source), "--dest", str(good)], repo_root=code_repo) == 0
    assert "congelado completo" in capsys.readouterr().out
    assert script.main(["verify", "--dest", str(good)]) == 0
    assert "no acredita" in capsys.readouterr().out
    assert script.main(["freeze", "--source", str(source), "--dest", str(good)], repo_root=code_repo) == 2
    assert "RECHAZADO" in capsys.readouterr().err
    assert script.main(["verify", "--dest", str(tmp_path / "nada")]) == 2
    for value in ("0", "-5", "nan", "inf"):
        assert script.main(
            ["freeze", "--source", str(source), "--dest", str(tmp_path / "v"), "--lock-wait-seconds", value],
            repo_root=code_repo,
        ) == 2
    fail_when(monkeypatch, "_link", lambda src, dst: Path(dst).name == ACTA)
    capsys.readouterr()
    assert script.main(["freeze", "--source", str(source), "--dest", str(tmp_path / "mal")], repo_root=code_repo) == 4
    captured = capsys.readouterr()
    assert "INCOMPLETO (código 4)" in captured.err and "congelado completo" not in captured.out


@pytest.mark.parametrize(
    "argv",
    [[], ["freeze"], ["freeze", "--source", "a"], ["verify"], ["freeze", "--source", "a", "--dest", "/x", "--lock-wait-seconds", "abc"]],
)
def test_cli_argument_errors_exit_2(argv, capsys):
    with pytest.raises(SystemExit) as info:
        script.main(argv)
    assert info.value.code == 2


def test_cli_has_no_default_paths_and_no_repository_root_option(capsys):
    with pytest.raises(SystemExit):
        script.main(["freeze", "--help"])
    text = capsys.readouterr().out
    assert "--repo-root" not in text and "NO es un límite total" in " ".join(text.split())


def test_cli_end_to_end_as_a_process(tmp_path, source):
    target = tmp_path / "proceso"
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    command = [sys.executable, str(PROJECT_ROOT / "scripts" / "freeze_training_db.py")]
    done = subprocess.run(command + ["freeze", "--source", str(source), "--dest", str(target)], capture_output=True, env=env)
    assert done.returncode == 0, done.stderr
    assert subprocess.run(command + ["verify", "--dest", str(target)], capture_output=True, env=env).returncode == 0
    assert subprocess.run(command + ["verify", "--dest", str(tmp_path)], capture_output=True, env=env).returncode == 2


def test_the_new_files_do_not_touch_the_store_or_the_package_modules():
    for relative in ("src/evaluation/dataset_freeze.py", "scripts/freeze_training_db.py"):
        text = (PROJECT_ROOT / relative).read_text(encoding="utf-8")
        for forbidden in (
            "artifact_store", "local_filesystem_store", "LocalFilesystemStore", "artifact_package", "package_loaders",
            "model_registry_v2", "safe_artifact_format", "safe_artifact_export", "DB_PATH", "ledger.jsonl", "joblib",
        ):
            assert forbidden not in text, (relative, forbidden)
