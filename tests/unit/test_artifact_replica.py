"""Réplica verificada, auditoría y restauración de blobs (alcance PR-1b). Todo sintético: bytes inventados, tres
raíces temporales (origen, réplica y destino de la restauración) y ningún acceso a `data/`.

Lo que estas pruebas demuestran es el PROCEDIMIENTO y la integridad de los bytes. No demuestran que el medio de la
réplica sea independiente del equipo: dos directorios temporales de un mismo disco no lo son (D11)."""
from __future__ import annotations

import ast
import builtins
import inspect
import json
import os
import re
import shutil
import sys
from pathlib import Path

import pytest

import scripts.replicate_artifacts as cli
from config.settings import PROJECT_ROOT
from src.storage import replica as rp
from src.storage.artifact_store import (
    ArtifactIntegrityError, ArtifactNotFoundError, ArtifactPublishError, StoreConfigurationError, compute_key,
)
from src.storage.local_filesystem_store import LocalFilesystemStore

LIMIT = 4096


@pytest.fixture(autouse=True)
def no_real_store_and_no_data_access(monkeypatch):
    """Ninguna prueba hereda raíces reales ni abre nada bajo `data/` del repositorio real."""
    monkeypatch.delenv(rp.PRIMARY_ROOT_ENV_VAR, raising=False)
    monkeypatch.delenv(rp.REPLICA_ROOT_ENV_VAR, raising=False)
    real_data = str(PROJECT_ROOT / "data")
    opened = []
    real_open = builtins.open

    def watched(path, *args, **kwargs):
        if isinstance(path, (str, bytes, os.PathLike)) and real_data in os.fsdecode(path):
            opened.append(os.fsdecode(path))
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", watched)
    yield
    assert opened == []


class Roots:
    def __init__(self, tmp: Path) -> None:
        self.tmp = tmp
        self.primary_root = self._make("principal")
        self.replica_root = self._make("replica")
        self.target_root = self._make("restaurado")
        self.primary = LocalFilesystemStore(self.primary_root, max_blob_bytes=LIMIT)
        self.replica = LocalFilesystemStore(self.replica_root, max_blob_bytes=LIMIT)
        self.target = LocalFilesystemStore(self.target_root, max_blob_bytes=LIMIT)

    def _make(self, name: str) -> Path:
        path = (self.tmp / name).resolve()
        path.mkdir()
        return path

    def blob_path(self, root: Path, key: str) -> Path:
        return root / "sha256" / key[:2] / key


def snapshot(root: Path):
    """Estado exacto de un árbol: (ruta relativa, bytes) de cada archivo y las carpetas."""
    state = {}
    for path in sorted(root.rglob("*")):
        relative = str(path.relative_to(root))
        state[relative] = path.read_bytes() if path.is_file() else None
    return state


def make_blobs(store, count: int = 5):
    blobs = {}
    for index in range(count):
        data = f"artefacto sintético {index} ".encode() * (index + 1)
        blobs[store.put(data)] = data
    blobs[store.put(b"")] = b""  # el vacío también se protege
    return blobs


@pytest.fixture
def roots(tmp_path) -> Roots:
    return Roots(tmp_path)


@pytest.fixture
def replicated(roots):
    blobs = make_blobs(roots.primary)
    result = rp.replicate(roots.primary.reader(), roots.replica, blobs)
    return roots, blobs, result


def corrupt(path: Path, mutate) -> None:
    os.chmod(path, 0o644)
    path.write_bytes(mutate(path.read_bytes()))


# --- guardar, dejar el almacén principal fuera de alcance, restaurar y comprobar --------------------------------------


def test_replicate_then_lose_the_primary_then_restore_gives_back_identical_bytes(replicated):
    roots, blobs, result = replicated
    assert result.entries == len(blobs) and result.newly_copied == len(blobs) and result.already_present == 0
    assert result.total_bytes == sum(len(d) for d in blobs.values())
    # el almacén principal queda fuera de alcance: se aparta su directorio (pérdida del disco simulada)
    shutil.move(str(roots.primary_root), str(roots.tmp / "perdido"))
    with pytest.raises(StoreConfigurationError):
        roots.primary.get(next(iter(blobs)))
    report = rp.audit(roots.replica.reader(), result.manifest_key)
    assert report.recoverable and report.manifest_status == rp.OK and all(e.replica == rp.OK for e in report.entries)
    restored = rp.restore(roots.replica.reader(), result.manifest_key, roots.target)
    assert restored.restored == len(blobs) and restored.total_bytes == result.total_bytes
    for key, data in blobs.items():
        assert roots.target.get(key) == data and compute_key(data) == key
        roots.target.verify(key)


def test_a_real_b1_artifact_survives_the_whole_cycle_and_still_loads(roots):
    from src.models.safe_artifact_format import artifact_sha256, canonical_bytes, load_artifact

    document = {
        "schema_version": 1, "model_type": "platt_logreg_1d_v1", "model_version": "platt_demo_v1",
        "parameters": {"coef": 0.5, "intercept": -0.25, "classes": [0, 1]},
    }
    data = canonical_bytes(document)
    key = roots.primary.put(data)
    result = rp.replicate(roots.primary.reader(), roots.replica, [key])
    rp.restore(roots.replica.reader(), result.manifest_key, roots.target)
    assert key == artifact_sha256(data)
    assert load_artifact(roots.target.get(key), expected_sha256=key, expected_model_version="platt_demo_v1") is not None


def test_replication_is_idempotent_and_the_manifest_key_is_deterministic(replicated):
    roots, blobs, first = replicated
    again = rp.replicate(roots.primary.reader(), roots.replica, list(blobs)[::-1])  # otro orden, mismo conjunto
    assert again.manifest_key == first.manifest_key
    assert again.newly_copied == 0 and again.already_present == len(blobs)


def test_audit_never_writes_to_either_store(replicated):
    roots, blobs, result = replicated
    before = (snapshot(roots.primary_root), snapshot(roots.replica_root))
    rp.audit(roots.replica.reader(), result.manifest_key, primary=roots.primary.reader())
    assert (snapshot(roots.primary_root), snapshot(roots.replica_root)) == before


def test_audit_compares_the_primary_when_it_is_given(replicated):
    roots, blobs, result = replicated
    victim = sorted(blobs)[0]
    os.chmod(roots.blob_path(roots.primary_root, victim), 0o644)
    roots.blob_path(roots.primary_root, victim).unlink()
    report = rp.audit(roots.replica.reader(), result.manifest_key, primary=roots.primary.reader())
    status = {e.key: e.primary for e in report.entries}
    assert status[victim] == rp.MISSING and report.recoverable  # la réplica basta, y el informe muestra el origen
    assert [k for k, s in status.items() if s != rp.OK] == [victim]


# --- un respaldo ausente, incompleto o corrupto no se declara recuperable ----------------------------------------------


def blob_failures():
    return {
        "ausente": lambda path: (os.chmod(path, 0o644), path.unlink()),
        "truncado": lambda path: corrupt(path, lambda b: b[: len(b) // 2] or b"x"),
        "bytes_cambiados": lambda path: corrupt(path, lambda b: b"x" + b[1:] if b else b"x"),
        "con_bytes_añadidos": lambda path: corrupt(path, lambda b: b + b"!"),
    }


@pytest.mark.parametrize("failure", sorted(blob_failures()))
def test_a_missing_incomplete_or_corrupt_replica_blob_is_not_recoverable_and_restore_writes_nothing(replicated, failure):
    roots, blobs, result = replicated
    victim = sorted(k for k, d in blobs.items() if d)[1]
    blob_failures()[failure](roots.blob_path(roots.replica_root, victim))
    report = rp.audit(roots.replica.reader(), result.manifest_key)
    assert not report.recoverable
    assert [e.key for e in report.problems()] == [victim]
    assert report.problems()[0].replica in (rp.MISSING, rp.CORRUPT)
    before = snapshot(roots.target_root)
    with pytest.raises(rp.ReplicaNotRecoverableError) as caught:
        rp.restore(roots.replica.reader(), result.manifest_key, roots.target)
    assert caught.value.report.recoverable is False
    assert snapshot(roots.target_root) == before and not (roots.target_root / "sha256").exists()


def test_a_blob_replaced_by_a_symlink_or_a_directory_is_not_recoverable(replicated):
    roots, blobs, result = replicated
    first, second = sorted(k for k, d in blobs.items() if d)[:2]
    path = roots.blob_path(roots.replica_root, first)
    os.chmod(path, 0o644)
    path.unlink()
    path.symlink_to(roots.blob_path(roots.primary_root, first))
    other = roots.blob_path(roots.replica_root, second)
    os.chmod(other, 0o644)
    other.unlink()
    other.mkdir()
    report = rp.audit(roots.replica.reader(), result.manifest_key)
    assert not report.recoverable
    assert {e.key for e in report.problems()} == {first, second}


def test_a_replica_with_every_blob_but_without_the_manifest_is_not_recoverable(replicated):
    roots, blobs, result = replicated
    path = roots.blob_path(roots.replica_root, result.manifest_key)
    os.chmod(path, 0o644)
    path.unlink()
    report = rp.audit(roots.replica.reader(), result.manifest_key)
    assert report.manifest_status == rp.MISSING and not report.recoverable and report.entries == ()
    with pytest.raises(rp.ReplicaNotRecoverableError):
        rp.restore(roots.replica.reader(), result.manifest_key, roots.target)
    assert not (roots.target_root / "sha256").exists()


def test_a_wrong_or_malformed_manifest_key_is_not_recoverable(replicated):
    roots, blobs, result = replicated
    for bad in ("0" * 64, "xyz", "", None, 7, result.manifest_key.upper()):
        report = rp.audit(roots.replica.reader(), bad)
        assert not report.recoverable and report.entries == ()


def test_a_corrupt_manifest_is_not_recoverable(replicated):
    roots, blobs, result = replicated
    corrupt(roots.blob_path(roots.replica_root, result.manifest_key), lambda b: b.replace(b"size", b"sizf", 1))
    report = rp.audit(roots.replica.reader(), result.manifest_key)
    assert report.manifest_status == rp.CORRUPT and not report.recoverable


def manifest_variants(good: dict):
    entries = good["entries"]
    def dumps(doc, **kw):
        return json.dumps(doc, **kw).encode()
    yield "no_canonico_con_espacios", json.dumps(good, sort_keys=True).encode()
    yield "campo_extra", dumps({**good, "extra": 1}, sort_keys=True, separators=(",", ":"))
    yield "version_distinta", dumps({**good, "schema_version": 2}, sort_keys=True, separators=(",", ":"))
    yield "tipo_distinto", dumps({**good, "document_type": "otro"}, sort_keys=True, separators=(",", ":"))
    yield "sin_entradas", dumps({**good, "entries": []}, sort_keys=True, separators=(",", ":"))
    yield "tamano_negativo", dumps({**good, "entries": [{"key": entries[0]["key"], "size": -1}]}, sort_keys=True, separators=(",", ":"))
    yield "tamano_booleano", dumps({**good, "entries": [{"key": entries[0]["key"], "size": True}]}, sort_keys=True, separators=(",", ":"))
    yield "clave_invalida", dumps({**good, "entries": [{"key": "ABC", "size": 1}]}, sort_keys=True, separators=(",", ":"))
    yield "repetida", dumps({**good, "entries": [entries[0], entries[0]]}, sort_keys=True, separators=(",", ":"))
    yield "desordenada", dumps({**good, "entries": list(reversed(entries))}, sort_keys=True, separators=(",", ":"))
    yield "no_json", b"{no es json"
    yield "no_ascii", "é".encode()
    yield "nan", b'{"document_type":"artifact_replica_manifest","entries":[],"schema_version":NaN}'
    yield "campo_duplicado", b'{"document_type":"artifact_replica_manifest","document_type":"x","entries":[],"schema_version":1}'


def test_a_manifest_that_is_valid_by_hash_but_not_by_schema_is_never_recoverable(replicated):
    roots, blobs, result = replicated
    good = json.loads(roots.replica.get(result.manifest_key))
    names = []
    for name, data in manifest_variants(good):
        key = roots.replica.put(data)  # el hash es correcto: solo el contenido es inválido
        report = rp.audit(roots.replica.reader(), key)
        assert report.manifest_status == rp.INVALID and not report.recoverable, name
        with pytest.raises(rp.ReplicaNotRecoverableError):
            rp.restore(roots.replica.reader(), key, roots.target)
        names.append(name)
    assert len(names) >= 14 and not (roots.target_root / "sha256").exists()


def test_a_size_that_disagrees_with_the_manifest_is_not_recoverable(replicated):
    roots, blobs, result = replicated
    entries = [(k, len(d) + (1 if i == 0 else 0)) for i, (k, d) in enumerate(sorted(blobs.items()))]
    key = roots.replica.put(rp.serialize_manifest(entries))
    report = rp.audit(roots.replica.reader(), key)
    assert not report.recoverable and report.problems()[0].replica == rp.CORRUPT


@pytest.mark.parametrize("how", ["ausente", "corrupto"])
def test_replicate_writes_nothing_when_the_primary_lacks_or_corrupts_a_key(roots, how):
    blobs = make_blobs(roots.primary)
    victim = sorted(k for k, d in blobs.items() if d)[0]
    path = roots.blob_path(roots.primary_root, victim)
    os.chmod(path, 0o644)
    if how == "ausente":
        path.unlink()
    else:
        path.write_bytes(b"otra cosa")
    with pytest.raises(rp.ReplicaRejected):
        rp.replicate(roots.primary.reader(), roots.replica, blobs)
    assert snapshot(roots.replica_root) == {}


def test_a_replication_interrupted_midway_publishes_no_manifest_so_it_is_not_recoverable(roots, monkeypatch):
    blobs = make_blobs(roots.primary)
    real_put = roots.replica.put
    calls = {"n": 0}

    def failing(data):
        calls["n"] += 1
        if calls["n"] == 3:
            raise ArtifactPublishError("disco lleno")
        return real_put(data)

    monkeypatch.setattr(roots.replica, "put", failing)
    with pytest.raises(rp.ReplicaIncompleteError) as caught:
        rp.replicate(roots.primary.reader(), roots.replica, blobs)
    assert len(caught.value.done) == 2 and len(caught.value.pending) == len(blobs) - 2
    # sin manifiesto no hay nada que auditar: la clave del manifiesto que habría salido no existe en la réplica
    manifest_key = compute_key(rp.serialize_manifest([(k, len(d)) for k, d in sorted(blobs.items())]))
    assert not rp.audit(roots.replica.reader(), manifest_key).recoverable


def test_an_interrupted_restore_reports_done_and_pending_and_leaves_only_valid_blobs(replicated, monkeypatch):
    roots, blobs, result = replicated
    real_put = roots.target.put
    calls = {"n": 0}

    def failing(data):
        calls["n"] += 1
        if calls["n"] == 4:
            raise ArtifactPublishError("disco lleno")
        return real_put(data)

    monkeypatch.setattr(roots.target, "put", failing)
    with pytest.raises(rp.ReplicaIncompleteError) as caught:
        rp.restore(roots.replica.reader(), result.manifest_key, roots.target)
    assert len(caught.value.done) == 3 and len(caught.value.done) + len(caught.value.pending) == len(blobs)
    for key in caught.value.done:
        roots.target.verify(key)
    for key in caught.value.pending:
        assert not roots.target.exists(key)


def test_a_conflicting_corrupt_blob_in_the_restore_target_is_reported_and_never_overwritten(replicated):
    roots, blobs, result = replicated
    victim = sorted(k for k, d in blobs.items() if d)[0]
    path = roots.blob_path(roots.target_root, victim)
    path.parent.mkdir(parents=True)
    os.chmod(path.parent, 0o700)
    path.write_bytes(b"contenido distinto bajo la misma clave")
    with pytest.raises(rp.ReplicaIncompleteError):
        rp.restore(roots.replica.reader(), result.manifest_key, roots.target)
    assert path.read_bytes() == b"contenido distinto bajo la misma clave"


def test_restoring_into_a_target_that_already_has_the_blobs_is_idempotent(replicated):
    roots, blobs, result = replicated
    rp.restore(roots.replica.reader(), result.manifest_key, roots.target)
    again = rp.restore(roots.replica.reader(), result.manifest_key, roots.target)
    assert again.restored == len(blobs)


# --- entradas inválidas -------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "keys",
    [[], "a" * 64, b"x", ["no_es_clave"], ["A" * 64], [None], ["a" * 64, "a" * 64]],
)
def test_invalid_key_lists_are_rejected_before_anything_is_written(roots, keys):
    make_blobs(roots.primary)
    with pytest.raises(rp.ReplicaRejected):
        rp.replicate(roots.primary.reader(), roots.replica, keys)
    assert snapshot(roots.replica_root) == {}


def test_more_keys_than_the_maximum_are_rejected(roots, monkeypatch):
    monkeypatch.setattr(rp, "MAX_KEYS", 3)
    with pytest.raises(rp.ReplicaRejected):
        rp.normalize_keys([f"{i:064x}" for i in range(4)])
    assert len(rp.normalize_keys([f"{i:064x}" for i in range(3)])) == 3


# --- raíces: iguales, anidadas, mismo dispositivo y archivo de claves -----------------------------------------------------


def test_roots_that_are_the_same_or_nested_are_rejected_by_physical_identity(roots):
    alias = roots.tmp / "alias"
    alias.symlink_to(roots.primary_root, target_is_directory=True)
    inner = roots.primary_root / "dentro"
    inner.mkdir()
    for first, second in (
        (roots.primary_root, roots.primary_root), (roots.primary_root, alias), (alias, roots.primary_root),
        (roots.primary_root, inner), (inner, roots.primary_root),
    ):
        with pytest.raises(rp.ReplicaRejected):
            rp.assert_disjoint_roots(first, second)
    rp.assert_disjoint_roots(roots.primary_root, roots.replica_root)  # distintas: se acepta
    with pytest.raises(rp.ReplicaRejected):
        rp.assert_disjoint_roots(roots.primary_root, roots.tmp / "no_existe")


def test_the_code_never_claims_the_medium_is_independent(replicated):
    roots, blobs, result = replicated
    assert rp.same_filesystem(roots.primary_root, roots.replica_root) is True  # dos carpetas del mismo disco
    assert rp.audit(roots.replica.reader(), result.manifest_key).independent_medium_verified is False


def test_a_replica_root_inside_the_repository_is_rejected_by_the_store_itself():
    with pytest.raises(StoreConfigurationError):
        rp.open_local_store(PROJECT_ROOT / "governance", max_blob_bytes=LIMIT)


def test_the_keys_file_is_strict(tmp_path):
    good = tmp_path / "claves.txt"
    good.write_text("a" * 64 + "\n" + "b" * 64 + "\n")
    assert rp.read_keys_file(good) == ["a" * 64, "b" * 64]
    for name, content in (("vacia_final", "a" * 64 + "\n\n"), ("espacio", " " + "a" * 64 + "\n")):
        path = tmp_path / name
        path.write_text(content)
        with pytest.raises(rp.ReplicaRejected):
            rp.normalize_keys(rp.read_keys_file(path))
    non_ascii = tmp_path / "no_ascii"
    non_ascii.write_bytes("é\n".encode())
    with pytest.raises(rp.ReplicaRejected):
        rp.read_keys_file(non_ascii)
    (tmp_path / "enlace").symlink_to(good)
    with pytest.raises(rp.ReplicaRejected):
        rp.read_keys_file(tmp_path / "enlace")
    with pytest.raises(rp.ReplicaRejected):
        rp.read_keys_file(tmp_path / "no_existe")


# --- la herramienta de línea de órdenes: ciclo completo con códigos de salida ------------------------------------------


def run_cli(roots: Roots, *argv: str, environ=None) -> int:
    return cli.main(list(argv), environ=environ if environ is not None else {})


def common(roots: Roots, *, primary: bool = True):
    args = ["--max-blob-bytes", str(LIMIT), "--replica-root", str(roots.replica_root)]
    if primary:
        args += ["--primary-root", str(roots.primary_root)]
    return args


def test_cli_full_cycle_replicate_audit_lose_primary_restore(roots, tmp_path, capsys):
    blobs = make_blobs(roots.primary)
    keys_file = tmp_path / "claves.txt"
    keys_file.write_text("".join(f"{k}\n" for k in sorted(blobs)))
    assert run_cli(roots, "replicate", "--keys-file", str(keys_file), *common(roots)) == 0
    out = capsys.readouterr()
    manifest_key = re.search(r"manifest_key=([0-9a-f]{64})", out.out).group(1)
    assert "NO se verificó que el medio" in out.out and "AVISO" in out.err  # mismo dispositivo: se avisa
    assert str(roots.primary_root) not in out.out + out.err and str(roots.replica_root) not in out.out + out.err
    assert run_cli(roots, "audit", "--manifest-key", manifest_key, *common(roots)) == 0
    assert "RECUPERABLE" in capsys.readouterr().out
    shutil.move(str(roots.primary_root), str(tmp_path / "perdido"))
    assert run_cli(roots, "restore", "--manifest-key", manifest_key, "--target-root", str(roots.target_root), *common(roots, primary=False)) == 0
    assert "RESTAURADO" in capsys.readouterr().out
    assert all(roots.target.get(k) == d for k, d in blobs.items())


def test_cli_audit_exits_2_and_restore_exits_2_for_a_damaged_replica(replicated, capsys):
    roots, blobs, result = replicated
    victim = sorted(k for k, d in blobs.items() if d)[0]
    corrupt(roots.blob_path(roots.replica_root, victim), lambda b: b"x" + b[1:])
    assert run_cli(roots, "audit", "--manifest-key", result.manifest_key, *common(roots, primary=False)) == 2
    assert "NO RECUPERABLE" in capsys.readouterr().out
    assert run_cli(
        roots, "restore", "--manifest-key", result.manifest_key, "--target-root", str(roots.target_root), *common(roots, primary=False)
    ) == 2
    assert "NO es recuperable" in capsys.readouterr().err and not (roots.target_root / "sha256").exists()


def test_cli_incomplete_restore_exits_4_and_lists_the_pending_keys(replicated, monkeypatch, capsys):
    roots, blobs, result = replicated
    real_put = LocalFilesystemStore.put
    calls = {"n": 0}

    def failing(self, data):
        calls["n"] += 1
        if calls["n"] == 3:
            raise ArtifactPublishError("disco lleno")
        return real_put(self, data)

    monkeypatch.setattr(LocalFilesystemStore, "put", failing)
    code = run_cli(
        roots, "restore", "--manifest-key", result.manifest_key, "--target-root", str(roots.target_root), *common(roots, primary=False)
    )
    err = capsys.readouterr().err
    assert code == 4 and "INCOMPLETO" in err and "pendiente" in err


def test_cli_rejects_missing_arguments_nested_roots_bad_keys_and_unset_environment(roots, tmp_path, capsys):
    keys_file = tmp_path / "claves.txt"
    keys_file.write_text("no es una clave\n")
    with pytest.raises(SystemExit) as info:
        run_cli(roots, "replicate", "--keys-file", str(keys_file))  # falta --max-blob-bytes
    assert info.value.code == 2
    assert run_cli(roots, "replicate", "--keys-file", str(keys_file), *common(roots)) == 2  # clave inválida
    assert run_cli(roots, "replicate", "--keys-file", str(keys_file), "--max-blob-bytes", str(LIMIT)) == 2  # sin raíces
    capsys.readouterr()
    same = ["--max-blob-bytes", str(LIMIT), "--replica-root", str(roots.primary_root), "--primary-root", str(roots.primary_root)]
    assert run_cli(roots, "replicate", "--keys-file", str(keys_file), *same) == 2
    assert run_cli(
        roots, "restore", "--manifest-key", "0" * 64, "--target-root", str(roots.replica_root), *common(roots, primary=False)
    ) == 2  # destino = réplica
    with pytest.raises(SystemExit):
        run_cli(roots, "restore", "--manifest-key", "0" * 64, *common(roots, primary=False))  # destino siempre explícito


def test_cli_reads_the_default_roots_from_the_environment_only_when_given(replicated, capsys):
    roots, blobs, result = replicated
    env = {rp.REPLICA_ROOT_ENV_VAR: str(roots.replica_root)}
    assert run_cli(roots, "audit", "--manifest-key", result.manifest_key, "--max-blob-bytes", str(LIMIT), environ=env) == 0
    assert run_cli(roots, "audit", "--manifest-key", result.manifest_key, "--max-blob-bytes", str(LIMIT), environ={}) == 2


# --- aislamiento: el módulo y el script no amplían el alcance ------------------------------------------------------------------


def _imports_of(path: Path):
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            found.add(node.module or "")
    return found


def test_the_replica_module_imports_nothing_that_deserializes_trains_or_reads_configuration():
    allowed = {
        "__future__", "json", "os", "stat", "dataclasses", "pathlib", "typing", "src.storage.artifact_store",
        "src.storage.local_filesystem_store",
    }
    imports = _imports_of(Path(inspect.getsourcefile(rp)))
    assert imports <= allowed, imports - allowed
    forbidden = ("joblib", "pickle", "numpy", "sklearn", "config", "src.models", "src.evaluation", "src.calibration",
                 "src.orchestration", "scripts", "subprocess", "sqlite3")
    assert not [name for name in imports if name.startswith(forbidden)]


def test_the_script_does_not_mention_the_store_modules_and_nothing_else_imports_the_replica_module():
    names = re.compile(r"artifact_store|local_filesystem_store|LocalFilesystemStore")
    assert names.search((PROJECT_ROOT / "scripts" / "replicate_artifacts.py").read_text(encoding="utf-8")) is None
    importers = []
    for top in ("src", "scripts", "config"):
        for path in (PROJECT_ROOT / top).rglob("*.py"):
            if path.name in ("replica.py", "replicate_artifacts.py"):
                continue
            if "storage.replica" in path.read_text(encoding="utf-8"):
                importers.append(str(path))
    assert importers == []  # ningún flujo de entrenamiento, evaluación ni carga la usa
