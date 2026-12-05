"""PR-6b: publicador del manifiesto y flujo completo con recursos temporales (`ARTIFACT_STORAGE_DECISION.md` §8.2:
L2 a L6, L8, L9, G6, G12, G14, G15, A3b y A6b). Todo sintético: libro, repositorio Git, candidatos, almacén y
directorio de intento temporales."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

import scripts.publish_snapshot_manifest as publish_script
from config.settings import PROJECT_ROOT
from src.evaluation import snapshot_publisher as sp
from src.evaluation import dataset_freeze as df
from src.evaluation import training_run_receipt as trr
from src.evaluation.calibration_governance import (
    GovernanceError, SafeLoadRequiredError, entries_of, evaluate_attempt, read_ledger, register_entry,
    require_attempt_accepted_in_base, sha256_file, verify_against_base, verify_attempt_artifacts,
)
from src.evaluation.calibration_verdict import SplitMetrics, VerdictResult
from src.evaluation.snapshot_resolution import build_resolver, parse_snapshot_manifest_blob
from tests.unit.calibration_governance_factories import git, git_accept
from tests.unit.governed_run_factories import (  # noqa: F401
    ATTEMPT_ID, World, _reader, base_receipt, build_source, build_world, forge_base_receipt, freeze_world, load_json,
    never_open_real_data, now_text, register_calibrator, register_snapshot_and_base, run_base, run_calibrator,
    run_publisher, tree, through_base_and_snapshot, write_candidate,
)

LEDGER = "governance/calibration/ledger.jsonl"


@pytest.fixture
def world(tmp_path) -> World:
    return build_world(tmp_path)


@pytest.fixture
def based(world) -> World:
    assert run_base(world) == 0
    return world


def stored_blobs(world: World):
    return sorted(
        path for path in (world.store / "sha256").rglob("*") if path.is_file()
    ) if (world.store / "sha256").exists() else []


# --- L2, L4: el publicador y la simulación ------------------------------------------------------------------------


def test_l2_the_publisher_works_with_a_ledger_that_only_has_prereg_signed(based, capsys):
    assert [e["type"] for e in read_ledger(based.ledger)] == ["PREREG_SIGNED"]
    code, payload = run_publisher(based)
    assert code == 0 and payload["attempt_id"] == ATTEMPT_ID
    assert payload["manifest_key"] == payload["manifest_sha256"] and len(payload["manifest_key"]) == 64
    out = capsys.readouterr().out
    assert "SIMULACIÓN" in out and "NO registrada" in out


def test_l4_the_simulation_changes_nothing_the_store_the_ledger_the_attempt_or_the_copy(based):
    before = (tree(based.store), based.ledger.read_bytes(), tree(based.attempt), tree(based.freeze_dir), tree(based.root / "governance"))
    code, payload = run_publisher(based)  # por omisión: simulación
    assert code == 0 and payload is not None
    assert (tree(based.store), based.ledger.read_bytes(), tree(based.attempt), tree(based.freeze_dir), tree(based.root / "governance")) == before
    assert stored_blobs(based) == []


def test_publish_writes_one_blob_keyed_by_the_sha256_of_the_manifest_bytes_built_from_the_receipt(based):
    code, payload = run_publisher(based, publish=True)
    assert code == 0
    (blob,) = stored_blobs(based)
    data = blob.read_bytes()
    assert hashlib.sha256(data).hexdigest() == blob.name == payload["manifest_key"] == payload["manifest_sha256"]
    manifest = parse_snapshot_manifest_blob(data, manifest_key=payload["manifest_key"])
    receipt = base_receipt(based)
    sidecar = load_json(based.models / f"{receipt['model_version']}.metadata.json")
    assert manifest["train_event_ids"] == sorted(sidecar["train_event_ids"])
    assert manifest["validation_event_ids"] == sorted(sidecar["validation_event_ids"])
    assert manifest["test_event_ids"] == sorted(sidecar["test_event_ids"])
    assert manifest["base_model_version"] == receipt["model_version"] and manifest["base_trained_at"] == receipt["trained_at"]
    assert manifest["db_sha256"] == receipt["db_sha256"] and manifest["cutoff_utc"] == receipt["cutoff_utc"]
    env = manifest["environment"]
    assert env["run_receipt_sha256"] == sha256_file(based.receipts / trr.BASE_RECEIPT_NAME)
    assert {k: env[k] for k in trr.ROLE_KEYS["base"] & set(env)} == {k: receipt[k] for k in trr.ROLE_KEYS["base"] & set(env)}
    assert env["python_version"] == receipt["python_version"] and env["scikit_learn_version"] == receipt["scikit_learn_version"]
    assert code == run_publisher(based, publish=True)[0] == 0 and len(stored_blobs(based)) == 1  # idempotente
    assert payload["snapshot_id"] == manifest["snapshot_id"] and payload["db_sha256"] == manifest["db_sha256"]


# --- L3 y las demás comprobaciones del publicador ---------------------------------------------------------------


def forge_times_before_the_prereg(world: World, capsys) -> None:
    receipt = base_receipt(world)
    version = receipt["model_version"]
    meta_path = world.models / f"{version}.metadata.json"
    meta = load_json(meta_path)
    early = "2025-12-31T00:00:00.000000Z"
    meta["trained_at"] = "2025-12-31T00:00:00+00:00"
    os.chmod(meta_path, 0o644)
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    forge_base_receipt(
        world, metadata_sha256=sha256_file(meta_path), trained_at=early, started_at_utc=early, finished_at_utc=early,
    )
    capsys.readouterr()


def test_l3_a_trained_at_not_after_the_signature_publishes_nothing(based, capsys):
    forge_times_before_the_prereg(based, capsys)
    for publish in (False, True):
        code, payload = run_publisher(based, publish=publish)
        assert code == 2 and payload is None
        assert "no fue firmado antes del entrenamiento" in capsys.readouterr().err
    assert stored_blobs(based) == []


def rejected(world: World, capsys, message: str, **overrides) -> None:
    for publish in (False, True):
        code, payload = run_publisher(world, publish=publish, **overrides)
        assert code == 2 and payload is None
        assert message in capsys.readouterr().err
    assert stored_blobs(world) == []


def test_the_publisher_rejects_a_missing_or_foreign_receipt(world, capsys):
    rejected(world, capsys, "recibo ausente")  # copia congelada pero sin ejecución base


def test_the_publisher_rejects_a_tampered_artifact_or_sidecar_by_sha256_without_deserializing(based, capsys, monkeypatch):
    import joblib

    monkeypatch.setattr(joblib, "load", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no se deserializa")))
    version = base_receipt(based)["model_version"]
    artifact = based.models / f"{version}.joblib"
    os.chmod(artifact, 0o644)
    artifact.write_bytes(artifact.read_bytes() + b"x")
    rejected(based, capsys, "SHA-256 del artefacto")


def test_the_publisher_rejects_a_sidecar_that_disagrees_with_the_receipt(based, capsys):
    version = base_receipt(based)["model_version"]
    meta_path = based.models / f"{version}.metadata.json"
    meta = load_json(meta_path)
    meta["validation_event_ids"] = meta["validation_event_ids"][:-1]
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    rejected(based, capsys, "SHA-256 del sidecar")  # el hash del sidecar ya no es el del recibo
    forge_base_receipt(based, metadata_sha256=sha256_file(meta_path))
    rejected(based, capsys, "no coincide con el recibo")  # coherente en hash, pero no en la partición


def test_the_publisher_rejects_reconstructed_partitions_that_differ_from_the_receipts_four_hashes(based, capsys):
    receipt = base_receipt(based)
    partitions = {name: dict(item) for name, item in receipt["partitions"].items()}
    partitions["labeled"]["ids_sha256"] = "0" * 64
    forge_base_receipt(based, partitions=partitions)
    rejected(based, capsys, "cuatro hashes")


def test_the_publisher_requires_frozen_at_started_trained_finished_in_order(based, capsys):
    forge_base_receipt(based, started_at_utc="2000-01-01T00:00:00.000000Z")
    rejected(based, capsys, "frozen_at_utc <= started_at_utc <= trained_at <= finished_at_utc")


def test_the_publisher_rejects_a_receipt_from_another_copy_or_another_code_commit(based, capsys):
    forge_base_receipt(based, freeze_record_sha256="1" * 64)
    rejected(based, capsys, "discrepa de la copia")
    forge_base_receipt(based, freeze_record_sha256=trr.sha256_file(based.record), git_commit="2" * 40)
    rejected(based, capsys, "HEAD no es el git_commit del recibo base")
    forge_base_receipt(based, git_commit=git(based.root, "rev-parse", "HEAD"), ledger_sha256="3" * 64)
    rejected(based, capsys, "ledger_sha256")
    forge_base_receipt(based, ledger_sha256=trr.sha256_file(based.ledger), prereg_sha256="4" * 64)
    rejected(based, capsys, "prereg_sha256")


def test_the_publisher_requires_a_clean_tree_and_no_lock(based, capsys):
    (based.attempt / trr.LOCK_NAME).write_text("1")
    rejected(based, capsys, "bloqueado")
    (based.attempt / trr.LOCK_NAME).unlink()
    (based.root / "sin_seguimiento.txt").write_text("x")
    rejected(based, capsys, "no está limpio")


def test_the_manifest_limit_is_inclusive(based, capsys, monkeypatch):
    code, payload = run_publisher(based)
    size = len(json.dumps({}).encode())  # marcador: el tamaño real se mide a continuación
    del size
    manifest_data = None
    real = sp.manifest_bytes

    def spy(manifest):
        nonlocal manifest_data
        manifest_data = real(manifest)
        return manifest_data

    monkeypatch.setattr(sp, "manifest_bytes", spy)
    assert run_publisher(based)[0] == 0
    length = len(manifest_data)
    monkeypatch.setattr(sp, "MAX_SNAPSHOT_MANIFEST_BYTES", length)  # exactamente el tope: se acepta
    assert run_publisher(based, publish=True)[0] == 0
    monkeypatch.setattr(sp, "MAX_SNAPSHOT_MANIFEST_BYTES", length - 1)  # un byte más: se rechaza
    for blob in stored_blobs(based):
        os.chmod(blob, 0o644)
    shutil.rmtree(based.store / "sha256")
    capsys.readouterr()
    assert run_publisher(based, publish=True)[0] == 2
    assert "supera el máximo" in capsys.readouterr().err and stored_blobs(based) == []


def test_the_attempt_id_is_used_only_in_the_proposed_payload(based):
    first = run_publisher(based, attempt_id="attempt_001")[1]
    second = run_publisher(based, attempt_id="attempt_zzz")[1]
    assert {k: v for k, v in first.items() if k != "attempt_id"} == {k: v for k, v in second.items() if k != "attempt_id"}
    for bad in ("", "../x", "a b", None, "x" * 70):
        assert run_publisher(based, attempt_id=bad)[0] == 2


class FakeStore:
    def __init__(self, key=None, readback=None, fail=None):
        self.key, self.readback, self.fail = key, readback, fail
        self.puts = []

    def put(self, data):
        if self.fail:
            raise self.fail
        self.puts.append(data)
        return self.key or hashlib.sha256(data).hexdigest()

    def reader(self):
        outer = self
        return type("R", (), {"get": lambda self, key: outer.readback if outer.readback is not None else outer.puts[-1]})()


@pytest.mark.parametrize("fake", [FakeStore(key="0" * 64), FakeStore(readback=b"otros bytes"), FakeStore(fail=OSError("disco"))])
def test_a_failure_after_the_write_is_reported_as_incomplete_with_code_4(based, monkeypatch, capsys, fake):
    monkeypatch.setattr(sp, "_open_store", lambda root: fake)
    code, payload = run_publisher(based, publish=True)
    assert code == 4 and payload is None
    assert "no registres SNAPSHOT_FROZEN" in capsys.readouterr().err


def test_a_missing_or_invalid_store_rejects_before_anything_is_published(based, capsys):
    code, payload = run_publisher(based, publish=True, store_root=based.tmp / "no_existe")
    assert code == 2 and payload is None and "almacén" in capsys.readouterr().err
    assert not (based.tmp / "no_existe").exists()
    code, _ = run_publisher(based, publish=True, store_root=PROJECT_ROOT / "governance")  # dentro del repositorio real
    assert code == 2 and "almacén" in capsys.readouterr().err
    assert stored_blobs(based) == []


def test_the_publisher_never_reads_the_environment_store_unless_it_is_injected_or_set(based, monkeypatch, capsys):
    monkeypatch.delenv("PME_ARTIFACT_STORE_ROOT", raising=False)
    code, _ = run_publisher(based, publish=True, store_root=None)
    assert code == 2 and "almacén" in capsys.readouterr().err
    assert run_publisher(based, store_root=None)[0] == 0  # la simulación no necesita almacén


# --- A3b y A6b: copias incompletas ------------------------------------------------------------------------------


def make_incomplete(world: World, variant: str) -> None:
    if variant == "sin_acta":  # estado de A2a y de A6a: copia publicada, sin acta
        os.unlink(world.record)
    elif variant == "con_auxiliar":
        (world.freeze_dir / "frozen.db-journal").write_bytes(b"")
    elif variant == "copia_modificada":
        os.chmod(world.db, 0o644)
        with open(world.db, "r+b") as handle:
            handle.seek(-1, os.SEEK_END)
            handle.write(b"\x01")
        os.chmod(world.db, 0o444)


@pytest.mark.parametrize("variant", ["sin_acta", "con_auxiliar", "copia_modificada"])
def test_a3b_a6b_governed_mode_and_publisher_reject_an_incomplete_copy_without_changing_it(tmp_path, monkeypatch, capsys, variant):
    world = build_world(tmp_path)
    make_incomplete(world, variant)

    def forbidden(*args, **kwargs):
        raise AssertionError("no se debe entrenar")

    monkeypatch.setattr(trr, "train_tennis_baseline_model", forbidden)
    before = tree(world.freeze_dir)
    assert run_base(world) == 2
    assert run_publisher(world)[0] == 2 and run_publisher(world, publish=True)[0] == 2
    assert tree(world.freeze_dir) == before and tree(world.attempt) == {} and stored_blobs(world) == []
    assert df.RECORD_NAME not in "".join(sorted(os.listdir(world.freeze_dir))) or variant != "sin_acta"
    capsys.readouterr()


def test_the_governed_run_rejects_the_live_database_paths_inside_the_repo_and_symlinks(tmp_path, monkeypatch):
    world = build_world(tmp_path)

    def forbidden(*args, **kwargs):
        raise AssertionError("no se debe entrenar")

    monkeypatch.setattr(trr, "train_tennis_baseline_model", forbidden)
    # la copia ES la base viva (mismo dispositivo e inodo)
    assert run_base(world, live_db_path=world.db) == 2
    # copia dentro del repositorio
    inside = world.root / "copia_dentro"
    shutil.copytree(world.freeze_dir, inside)
    assert run_base(world, db_path=inside / df.DB_NAME, freeze_record=inside / df.RECORD_NAME) == 2
    # enlace simbólico a la copia
    link = world.tmp / "enlace_copia"
    link.symlink_to(world.freeze_dir, target_is_directory=True)
    assert run_base(world, db_path=link / df.DB_NAME, freeze_record=link / df.RECORD_NAME) == 2
    # más de un enlace físico
    os.link(world.db, world.tmp / "otro_nombre.db")
    assert run_base(world) == 2
    # rutas relativas o nombres incorrectos
    assert run_base(world, db_path="frozen.db") == 2
    assert run_base(world, freeze_record=world.freeze_dir / "otro.json") == 2
    assert tree(world.attempt) == {}


def test_the_governed_run_rejects_a_dirty_tree_even_with_an_untracked_file(tmp_path, monkeypatch, capsys):
    world = build_world(tmp_path)
    monkeypatch.setattr(trr, "train_tennis_baseline_model", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no")))
    (world.root / "sin_seguimiento.txt").write_text("x")
    assert run_base(world) == 2 and "no está limpio" in capsys.readouterr().err
    assert tree(world.attempt) == {}


# --- L5 y L6: los pasos 5 y 6 --------------------------------------------------------------------------------------


def test_l5_after_publish_steps_5_and_6_are_both_accepted(world):
    info = through_base_and_snapshot(world)  # base, publicador con --publish, SNAPSHOT_FROZEN y BASE_TRAINED
    types = [e["type"] for e in read_ledger(world.ledger)]
    assert types == ["PREREG_SIGNED", "SNAPSHOT_FROZEN", "BASE_TRAINED"]
    frozen = entries_of(read_ledger(world.ledger), "SNAPSHOT_FROZEN")[0]["payload"]
    assert frozen["manifest_key"] == frozen["manifest_sha256"] == info["payload"]["manifest_key"]


def test_l6_step_6_before_step_5_is_rejected_and_the_ledger_is_untouched(based):
    code, payload = run_publisher(based, publish=True)
    receipt = base_receipt(based)
    before = based.ledger.read_bytes()
    with pytest.raises(GovernanceError, match="SNAPSHOT_FROZEN"):
        register_entry(
            based.ledger, "BASE_TRAINED",
            {"attempt_id": ATTEMPT_ID, "snapshot_id": payload["snapshot_id"], "prereg_id": payload["prereg_id"],
             "base_model_version": receipt["model_version"], "base_artifact_sha256": receipt["artifact_sha256"],
             "base_metadata_sha256": receipt["metadata_sha256"], "trained_at": receipt["trained_at"]},
            now_text(2), based.root, based.models,
        )
    assert based.ledger.read_bytes() == before


# --- L7 (resto), G6, L8, L9, G14, G15: del calibrador a la evaluación -------------------------------------------------


@pytest.fixture
def at_candidate(world):
    info = through_base_and_snapshot(world)
    candidate = write_candidate(world, info["payload"], info["receipt"])
    return world, candidate, info


def forbid_calibrator_training(monkeypatch):
    from src.calibration import tennis_calibrator_training as ctr

    monkeypatch.setattr(ctr, "train_tennis_calibrator", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no se debe entrenar")))


def candidates_dir(world: World) -> Path:
    return world.root / "governance" / "calibration" / "candidates"


def test_g6_an_external_ignored_or_untracked_candidate_registry_is_rejected(at_candidate, monkeypatch, capsys):
    world, candidate, _ = at_candidate
    forbid_calibrator_training(monkeypatch)
    before = tree(world.attempt)
    # externo
    outside = world.tmp / "externo"
    outside.mkdir()
    shutil.copyfile(candidate, outside / candidate.name)
    git_accept(world.root, "candidato comprometido")
    assert run_calibrator(world, outside / candidate.name) == 2
    assert "directamente en governance/calibration/candidates" in capsys.readouterr().err
    # sin rastrear: el árbol no está limpio
    untracked = candidates_dir(world) / "sin_rastrear.json"
    shutil.copyfile(candidate, untracked)
    assert run_calibrator(world, untracked) == 2
    assert "no está limpio" in capsys.readouterr().err
    # ignorado y sin comprometer
    (world.root / ".gitignore").write_text("governance/calibration/candidates/sin_rastrear.json\n")
    git_accept(world.root, "ignorado")
    assert run_calibrator(world, untracked) == 2
    assert "no figura en el commit" in capsys.readouterr().err
    assert tree(world.attempt) == before


@pytest.mark.parametrize("flag", ["--assume-unchanged", "--skip-worktree"])
def test_g7_a_modified_candidate_marked_as_unchanged_is_rejected_by_the_byte_comparison(at_candidate, monkeypatch, capsys, flag):
    world, candidate, _ = at_candidate
    forbid_calibrator_training(monkeypatch)
    git_accept(world.root, "candidato")
    relpath = candidate.relative_to(world.root).as_posix()
    git(world.root, "update-index", flag, relpath)
    candidate.write_bytes(candidate.read_bytes() + b"\n")
    assert git(world.root, "status", "--porcelain", "--untracked-files=all") == ""
    assert run_calibrator(world, candidate) == 2
    assert "bytes del disco no son los del commit" in capsys.readouterr().err


def test_g9_a_symlinked_candidate_registry_is_rejected(at_candidate, monkeypatch, capsys):
    world, candidate, _ = at_candidate
    forbid_calibrator_training(monkeypatch)
    real = world.tmp / "candidato_real.json"
    shutil.move(str(candidate), real)
    candidate.symlink_to(real)
    git_accept(world.root, "enlace")
    assert run_calibrator(world, candidate) == 2
    assert "enlace simbólico" in capsys.readouterr().err


def test_l7_a_calibrator_for_another_copy_or_with_an_already_registered_calibrator_is_refused(at_candidate, monkeypatch, capsys):
    world, candidate, _ = at_candidate
    git_accept(world.root, "candidato")
    # otra copia (otra base): otro db_sha256
    other_source = world.tmp / "otro_origen"
    other_source.mkdir()
    from src.storage.history_repository import HistoryRepository
    from tests.unit.governed_run_factories import seed

    seed(HistoryRepository(db_path=other_source / "s.db"), 161)
    other_dir = world.tmp / "otra_copia"
    df.freeze(other_source / "s.db", other_dir, repo_root=world.root)
    before = tree(world.attempt)
    assert run_calibrator(world, candidate, db_path=other_dir / df.DB_NAME, freeze_record=other_dir / df.RECORD_NAME) == 2
    assert "discrepa de esta ejecución" in capsys.readouterr().err
    # ejecución correcta, registro del calibrador, y reintento
    assert run_calibrator(world, candidate) == 0
    register_calibrator(world)
    git_accept(world.root, "calibrador registrado")
    cal_receipt = trr.read_receipt_file(world.receipts / trr.CALIBRATOR_RECEIPT_NAME)[0]
    apart = world.tmp / "apartado"
    apart.mkdir()
    for name in (f"{cal_receipt['model_version']}.joblib", f"{cal_receipt['model_version']}.metadata.json"):
        shutil.move(str(world.models / name), apart / name)
    shutil.move(str(world.receipts / trr.CALIBRATOR_RECEIPT_NAME), apart / trr.CALIBRATOR_RECEIPT_NAME)
    forbid_calibrator_training(monkeypatch)
    before = tree(world.attempt)
    assert run_calibrator(world, candidate) == 2
    assert "ya tiene un calibrador registrado" in capsys.readouterr().err
    assert tree(world.attempt) == before


def metrics_from(entries) -> SplitMetrics:
    cal = entries_of(entries, "CALIBRATOR_TRAINED")[0]["payload"]
    return SplitMetrics(
        raw_ece=cal["raw_ece"], calibrated_ece=cal["calibrated_ece_oof"], raw_brier=cal["raw_brier"],
        calibrated_brier=cal["calibrated_brier_oof"], n_events=cal["n_calibration_events"],
    )


def full_flow(world: World, candidate: Path) -> None:
    assert run_calibrator(world, candidate) == 0  # paso 8
    register_calibrator(world)  # paso 9


def test_l8_steps_1_to_10_in_a_temporary_repository_end_in_the_evaluators_verdict_or_the_safe_load_block(at_candidate):
    world, candidate, info = at_candidate
    git_accept(world.root, "candidato")
    full_flow(world, candidate)
    git_accept(world.root, "calibrador registrado: todo aceptado en main")
    resolver = build_resolver(world.root, _reader(world.store))
    verification = verify_against_base(world.ledger, world.root, base_ref="main", resolver=resolver)
    accepted = require_attempt_accepted_in_base(verification, ATTEMPT_ID)  # las cuatro entradas están en main
    assert set(accepted) == {"prereg", "snapshot", "base", "calibrator"}
    entries = list(verification.entries)
    manifest = resolver.resolve(accepted["snapshot"])
    verify_attempt_artifacts(entries, manifest, world.models, ATTEMPT_ID)  # hashes, versiones, trained_at y métricas
    try:
        result = evaluate_attempt(
            world.ledger, ATTEMPT_ID, manifest, metrics_from(entries), None, now_text(10), allow_test_read=False
        )
        assert isinstance(result, VerdictResult)  # resultado esperado del evaluador
    except SafeLoadRequiredError:
        pass  # o bloqueo por carga segura: nada se escribió en el libro
    sidecar = entries_of(entries, "CALIBRATOR_TRAINED")[0]["payload"]
    assert sidecar["n_calibration_events"] == len(manifest["validation_event_ids"])
    receipt = trr.read_receipt_file(world.receipts / trr.CALIBRATOR_RECEIPT_NAME)[0]
    assert receipt["role"] == "calibrator" and receipt["attempt_id"] == ATTEMPT_ID
    assert receipt["base_run_receipt_sha256"] == sha256_file(world.receipts / trr.BASE_RECEIPT_NAME)
    assert receipt["partitions"] == {"validation": trr.partition_summary({"validation": manifest["validation_event_ids"]}, ("validation",))["validation"]}
    assert receipt["git_commit"] != info["receipt"]["git_commit"]  # el calibrador registra su propio commit, posterior


def test_l9_after_the_whole_flow_the_real_ledger_registry_store_and_data_are_untouched(world, monkeypatch):
    real_files = [
        PROJECT_ROOT / "governance" / "calibration" / "ledger.jsonl",
        PROJECT_ROOT / "config" / "model_registry.json",
        PROJECT_ROOT / "governance" / "calibration" / "README.md",
    ]
    fingerprints = {path: (path.read_bytes() if path.exists() else None) for path in real_files}
    monkeypatch.delenv("PME_ARTIFACT_STORE_ROOT", raising=False)
    real_data = str(PROJECT_ROOT / "data")
    opened = []
    import builtins

    real_open = builtins.open

    def watched(path, *args, **kwargs):
        if isinstance(path, (str, bytes, os.PathLike)) and real_data in os.fsdecode(path):
            opened.append(os.fsdecode(path))
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", watched)
    info = through_base_and_snapshot(world)
    candidate = write_candidate(world, info["payload"], info["receipt"])
    git_accept(world.root, "candidato")
    full_flow(world, candidate)
    assert opened == []  # ni una apertura de archivos bajo data/ del repositorio real
    assert {path: (path.read_bytes() if path.exists() else None) for path in real_files} == fingerprints
    assert not (PROJECT_ROOT / "governance" / "calibration" / "snapshots" / f"{info['payload']['snapshot_id']}.json").exists()
    assert world.root != PROJECT_ROOT and str(world.tmp) in str(world.store)


def test_g14_an_entry_committed_locally_but_not_in_main_is_rejected_by_the_evaluation(world):
    git(world.root, "commit", "-q", "--allow-empty", "-m", "main sin el libro")
    git_accept(world.root, "main con el PREREG_SIGNED")  # main acepta solo la firma
    git(world.root, "checkout", "-q", "-b", "rama_local")
    info = through_base_and_snapshot(world)
    write_candidate(world, info["payload"], info["receipt"])
    git_accept(world.root, "candidato")
    full_flow(world, world.root / "governance" / "calibration" / "candidates" / "candidate_001.json")
    git_accept(world.root, "calibrador registrado, solo en la rama local")
    resolver = build_resolver(world.root, _reader(world.store))
    verification = verify_against_base(world.ledger, world.root, base_ref="main", resolver=resolver)  # extiende main: pasa
    with pytest.raises(GovernanceError, match="no está aceptado en main"):
        require_attempt_accepted_in_base(verification, ATTEMPT_ID)  # aunque esté comprometido localmente


def test_g15_all_four_entries_accepted_in_main_with_the_receipts_commit_unmerged_is_not_detected(world):
    git(world.root, "checkout", "-q", "-b", "rama_codigo")
    empty_tree = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"  # árbol vacío conocido de Git
    root_of_main = git(world.root, "commit-tree", empty_tree, "-m", "inicio de main, sin el commit del código")
    git(world.root, "branch", "-f", "main", root_of_main)  # main no contiene el commit con el que se entrenará
    info = through_base_and_snapshot(world)
    candidate = write_candidate(world, info["payload"], info["receipt"])
    git_accept(world.root, "candidato")
    full_flow(world, candidate)
    git_accept(world.root, "calibrador registrado")
    base_commit = info["receipt"]["git_commit"]
    # main acepta SOLO los archivos de gobierno (por PR), no el commit con el que se entrenó
    git(world.root, "checkout", "-q", "main")
    git(world.root, "checkout", "rama_codigo", "--", "governance")
    git(world.root, "commit", "-q", "-m", "gobierno aceptado en main")
    assert subprocess.run(
        ["git", "-C", str(world.root), "merge-base", "--is-ancestor", base_commit, "main"], capture_output=True
    ).returncode != 0  # el git_commit del recibo NO está en main
    resolver = build_resolver(world.root, _reader(world.store))
    verification = verify_against_base(world.ledger, world.root, base_ref="main", resolver=resolver)
    accepted = require_attempt_accepted_in_base(verification, ATTEMPT_ID)  # la evaluación no lo detecta (límite)
    assert set(accepted) == {"prereg", "snapshot", "base", "calibrator"}


# --- La herramienta de línea de órdenes -------------------------------------------------------------------------


def cli(world: World, *extra: str, **kwargs) -> int:
    args = [
        "--db-path", str(world.db), "--freeze-record", str(world.record), "--attempt-dir", str(world.attempt),
        "--ledger", str(world.ledger), "--prereg-id", world.prereg_id, "--attempt-id", ATTEMPT_ID, *extra,
    ]
    return publish_script.main(args, repo_root=world.root, live_db_path=world.live_db, store_root=world.store, **kwargs)


def test_the_cli_simulates_by_default_and_publishes_only_with_the_flag(based, capsys):
    assert cli(based) == 0 and stored_blobs(based) == []
    out = capsys.readouterr().out
    assert "SIMULACIÓN" in out and '"manifest_key"' in out
    assert cli(based, "--publish") == 0 and len(stored_blobs(based)) == 1
    assert "PUBLICADO" in capsys.readouterr().out


@pytest.mark.parametrize("forbidden", ["--manifest-sha256", "--train-event-ids", "--model-version", "--trained-at", "--db-sha256", "--cutoff-utc"])
def test_the_cli_accepts_no_hashes_lists_versions_or_dates(based, forbidden):
    with pytest.raises(SystemExit) as info:
        cli(based, forbidden, "x")
    assert info.value.code == 2 and stored_blobs(based) == []


def test_the_cli_does_not_take_the_repository_root_as_an_argument(based):
    with pytest.raises(SystemExit):
        cli(based, "--repo-root", str(based.root))
