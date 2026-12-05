"""PR-6b: ejecución gobernada, recibo y salidas (`ARTIFACT_STORAGE_DECISION.md` §8.2: S1 a S9, L1, L7, G11).
Todo sintético y temporal."""
from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path

import pytest

import src.models.tennis_baseline as tennis_baseline
from src.evaluation import training_run_receipt as trr
from src.evaluation.calibration_governance import GovernanceError, register_entry, sha256_file, verify_artifact_sidecar
from src.models.tennis_baseline import TRAINING_DATASET_SPEC_VERSION
from tests.unit.calibration_governance_factories import git, git_accept, sign_prereg
from tests.unit.governed_run_factories import (  # noqa: F401
    ATTEMPT_ID, World, base_receipt, build_world, freeze_world, never_open_real_data, now_text, run_base,
    run_calibrator, run_publisher, through_base_and_snapshot, tree, write_candidate,
)


@pytest.fixture(scope="module")
def trained(tmp_path_factory):
    world = build_world(tmp_path_factory.mktemp("trained"))
    assert run_base(world) == 0
    return world


def receipt_bytes(world: World, name: str = trr.BASE_RECEIPT_NAME) -> bytes:
    return (world.receipts / name).read_bytes()


def no_trainer(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("no se debe entrenar")

    monkeypatch.setattr(trr, "train_tennis_baseline_model", forbidden)


# --- S1 y recibo ----------------------------------------------------------------------------------------------


def test_s1_success_points_to_models_and_verify_artifact_sidecar_accepts_it(trained):
    receipt = base_receipt(trained)
    version = receipt["model_version"]
    assert sorted(p.name for p in trained.models.iterdir()) == [f"{version}.joblib", f"{version}.metadata.json"]
    sidecar = verify_artifact_sidecar(trained.models, version, receipt["metadata_sha256"], receipt["artifact_sha256"])
    assert sidecar["file_path"] == str(trained.models / f"{version}.joblib")
    assert sidecar["training_dataset_spec_version"] == TRAINING_DATASET_SPEC_VERSION
    assert sorted(p.name for p in trained.receipts.iterdir()) == [trr.BASE_RECEIPT_NAME]
    assert sorted(p.name for p in trained.attempt.iterdir()) == ["invalid", "models", "receipts"]  # sin bloqueo residual


def test_s1_the_receipt_is_created_last(tmp_path, monkeypatch):
    world = build_world(tmp_path)
    seen = {}
    real = trr._publish_receipt

    def spy(directory, name, data, run_id):
        seen["models"] = sorted(os.listdir(world.models))
        seen["receipts"] = sorted(os.listdir(world.receipts))
        return real(directory, name, data, run_id)

    monkeypatch.setattr(trr, "_publish_receipt", spy)
    assert run_base(world) == 0
    assert len(seen["models"]) == 2 and seen["receipts"] == []  # artefactos ya escritos, recibo aún no
    assert sorted(os.listdir(world.receipts)) == [trr.BASE_RECEIPT_NAME]


def test_receipt_is_canonical_strict_json_without_paths_id_lists_or_metrics(trained):
    data = receipt_bytes(trained)
    receipt = trr.parse_receipt(data)
    assert trr.serialize_receipt(receipt) == data and not data.endswith(b"\n")
    assert set(receipt) == trr.ROLE_KEYS["base"]
    text = data.decode("ascii")
    assert str(trained.tmp) not in text and "espn_tennis" not in text
    forbidden = {"accuracy", "brier", "log_loss", "ece", "precision", "recall", "f1", "event_ids", "file_path"}
    assert not [key for key in receipt if any(word in key for word in forbidden)]
    assert receipt["db_sha256"] == receipt["db_sha256_before"] == receipt["db_sha256_after"]
    assert receipt["git_commit"] == git(trained.root, "rev-parse", "HEAD") and receipt["git_tree_clean"] is True
    assert receipt["entrypoint"] == "scripts/train_tennis_model.py"
    assert set(receipt["partitions"]) == {"labeled", "train", "validation", "test"}
    assert receipt["partitions"]["labeled"]["count"] == 160 and receipt["train_fraction"] == 0.6
    assert receipt["min_samples"] == 150 and receipt["min_partition_events"] == 30
    assert receipt["training_dataset_spec_version"] == TRAINING_DATASET_SPEC_VERSION
    assert set(receipt["later_non_participating"]) == set(trr.LATER_COLUMNS)


def mutated(receipt: dict, **changes) -> bytes:
    changed = dict(receipt)
    changed.update(changes)
    return json.dumps(changed, sort_keys=True, separators=(",", ":")).encode("ascii")


def test_the_receipt_reader_is_strict(trained):
    data = receipt_bytes(trained)
    receipt = trr.parse_receipt(data)
    with pytest.raises(trr.RunRejected):  # clave de más
        trr.parse_receipt(mutated(receipt, extra=1))
    with pytest.raises(trr.RunRejected):  # clave de menos
        broken = dict(receipt)
        del broken["run_id"]
        trr.parse_receipt(json.dumps(broken, sort_keys=True, separators=(",", ":")).encode("ascii"))
    with pytest.raises(trr.RunRejected):  # no canónico
        trr.parse_receipt(json.dumps(receipt, indent=2).encode("ascii"))
    with pytest.raises(trr.RunRejected):  # clave duplicada
        trr.parse_receipt(data[:-1] + b',"run_id":"otro"}')
    with pytest.raises(trr.RunRejected):  # constante no finita
        trr.parse_receipt(data.replace(b'"train_fraction":0.6', b'"train_fraction":NaN'))
    with pytest.raises(trr.RunRejected):  # no ASCII
        trr.parse_receipt(data + "é".encode("utf-8"))
    with pytest.raises(trr.RunRejected):  # tope
        trr.parse_receipt(b" " * (trr.MAX_RECEIPT_BYTES + 1))
    for key, value in (
        ("git_tree_clean", False), ("db_sha256_after", "0" * 64), ("role", "otro"), ("min_samples", True),
        ("train_fraction", 1), ("cutoff_utc", "2025-12-31T00:00:00+00:00"), ("trained_at", "2020-01-01T00:00:00.000000Z"),
        ("schema_version", 2), ("document_type", "otro"), ("git_commit", "abc"), ("entrypoint", "/etc/passwd"),
    ):
        with pytest.raises(trr.RunRejected):
            trr.parse_receipt(mutated(receipt, **{key: value}))


def test_the_receipt_reader_rejects_non_regular_and_missing_files(tmp_path):
    with pytest.raises(trr.RunRejected):
        trr.read_receipt_file(tmp_path / "no_existe.json")
    (tmp_path / "enlace.json").symlink_to(tmp_path / "no_existe.json")
    with pytest.raises(trr.RunRejected):
        trr.read_receipt_file(tmp_path / "enlace.json")


# --- S2: cada fallo tras escribir deja el intento limpio y sin recibo ---------------------------------------------


def assert_clean_failure(world: World, capsys, expected_files: int):
    out = capsys.readouterr()
    assert list(world.models.iterdir()) == [] and list(world.receipts.iterdir()) == []
    moved = [p for run in world.invalid.iterdir() for p in run.iterdir()]
    assert len(moved) == expected_files and len(list(world.invalid.iterdir())) == 1
    assert "completo" not in out.out and "recibo:" not in out.out  # ningún resumen de éxito
    assert (world.attempt / trr.LOCK_NAME).exists() is False
    return out


def fail_after(monkeypatch, name: str, exception: BaseException):
    """Hace fallar `name` DESPUÉS de ejecutar la versión real (así hay archivos escritos)."""
    real = getattr(trr, name)

    def wrapper(*args, **kwargs):
        real(*args, **kwargs)
        raise exception

    monkeypatch.setattr(trr, name, wrapper)


def break_metadata_write(monkeypatch):
    def broken(artifact, models_dir):
        raise OSError("disco lleno al escribir el sidecar")

    monkeypatch.setattr(tennis_baseline, "_save_tennis_artifact_metadata", broken)


def fail_trainer_after_sidecar(monkeypatch):
    real = trr.train_tennis_baseline_model

    def wrapper(*args, **kwargs):
        real(*args, **kwargs)
        raise RuntimeError("fallo tras escribir el sidecar")

    monkeypatch.setattr(trr, "train_tennis_baseline_model", wrapper)


def fail_final_verification(monkeypatch):
    def broken(prepared):
        raise trr.RunRejected("verificación final fallida")

    monkeypatch.setattr(trr, "_final_verification", broken)


def fail_receipt_publication(monkeypatch):
    def broken(directory, name, data, run_id):
        raise OSError("no se pudo publicar el recibo")

    monkeypatch.setattr(trr, "_publish_receipt", broken)


FAILURES = {
    "entre_artefacto_y_sidecar": (break_metadata_write, 1),
    "tras_el_sidecar": (fail_trainer_after_sidecar, 2),
    "verificacion_final": (fail_final_verification, 2),
    "publicar_el_recibo": (fail_receipt_publication, 2),
}


@pytest.mark.parametrize("name", sorted(FAILURES))
def test_s2_a_failure_after_writing_and_before_the_receipt_moves_the_new_files_and_returns_2(tmp_path, monkeypatch, capsys, name):
    world = build_world(tmp_path)
    breaker, expected_files = FAILURES[name]
    breaker(monkeypatch)
    assert run_base(world) == 2
    assert_clean_failure(world, capsys, expected_files)


def test_s3_a_moved_file_verified_from_invalid_is_rejected_by_the_sidecar_check(tmp_path, monkeypatch, capsys):
    world = build_world(tmp_path)
    fail_receipt_publication(monkeypatch)
    assert run_base(world) == 2
    capsys.readouterr()
    (run_dir,) = list(world.invalid.iterdir())
    meta = next(run_dir.glob("*.metadata.json"))
    version = meta.name[: -len(".metadata.json")]
    artifact = run_dir / f"{version}.joblib"
    with pytest.raises(GovernanceError):
        verify_artifact_sidecar(run_dir, version, sha256_file(meta), sha256_file(artifact))


@pytest.mark.parametrize("failing_call", [1, 2])
def test_s4_a_failure_moving_the_first_or_the_second_file_deletes_nothing_and_exits_4(tmp_path, monkeypatch, capsys, failing_call):
    world = build_world(tmp_path)
    fail_receipt_publication(monkeypatch)
    calls = []
    real_move = trr._move_file

    def flaky(source, destination):
        calls.append(source.name)
        if len(calls) == failing_call:
            raise OSError("no se puede mover")
        return real_move(source, destination)

    monkeypatch.setattr(trr, "_move_file", flaky)
    assert run_base(world) == 4
    err = capsys.readouterr().err
    names = sorted(calls)
    assert len(names) == 2 and len(set(names)) == 2
    failed = calls[failing_call - 1]
    other = next(name for name in names if name != failed)
    in_models = sorted(p.name for p in world.models.iterdir())
    (run_dir,) = list(world.invalid.iterdir())
    in_invalid = sorted(p.name for p in run_dir.iterdir())
    assert in_models == [failed] and in_invalid == [other]  # nada borrado: cada archivo está en exactamente un sitio
    assert f"movidos a invalid/{run_dir.name}/: {other}" in err and f"NO movidos (siguen en models/, sin recibo, no son aceptables): {failed}" in err
    assert list(world.receipts.iterdir()) == []


def test_s5_a_killed_process_leaves_files_that_pr_6b_rejects_and_so_does_the_resumption(tmp_path, monkeypatch, capsys):
    class Killed(BaseException):
        pass

    world = build_world(tmp_path)
    monkeypatch.setattr(trr, "_move_created", lambda *a, **k: ([], []))  # el proceso muere sin limpiar
    monkeypatch.setattr(trr, "_publish_receipt", lambda *a, **k: (_ for _ in ()).throw(Killed()))
    with pytest.raises(Killed):
        run_base(world)
    monkeypatch.undo()
    capsys.readouterr()
    assert len(list(world.models.iterdir())) == 2 and list(world.receipts.iterdir()) == []
    leftovers = tree(world.attempt)
    # la reanudación sobre el mismo intento
    assert run_base(world) == 2
    assert run_publisher(world)[0] == 2 and run_publisher(world, publish=True)[0] == 2
    assert tree(world.attempt) == leftovers and tree(world.store) == {}


# --- S6: los mismos fallos durante el calibrador no tocan la base ---------------------------------------------------


@pytest.fixture
def at_calibrator(tmp_path):
    world = build_world(tmp_path)
    info = through_base_and_snapshot(world)
    candidate = write_candidate(world, info["payload"], info["receipt"])
    git_accept(world.root, "registro candidato")
    return world, candidate


def assert_publisher_still_accepts_the_base(world: World) -> None:
    """El publicador exige el MISMO `C` del recibo (HEAD, libro y preregistro): se comprueba en ese commit. Los
    archivos del calibrador que queden en `models/` no le afectan: solo verifica los del modelo base."""
    receipt = base_receipt(world)
    leftovers = sorted(p.name for p in world.models.iterdir())
    git(world.root, "checkout", "-q", receipt["git_commit"])
    code, payload = run_publisher(world)
    assert code == 0 and payload is not None
    assert sorted(p.name for p in world.models.iterdir()) == leftovers  # el publicador no limpia ni mueve nada


def calibrator_failures():
    real_holder = {}

    def entre_artefacto_y_sidecar(monkeypatch):
        import src.calibration.tennis_calibrator_training as ctr

        def broken(artifact, models_dir):
            raise OSError("disco lleno al escribir el sidecar")

        monkeypatch.setattr(ctr, "_save_tennis_calibrator_metadata", broken)

    def tras_el_sidecar(monkeypatch):
        from src.calibration import tennis_calibrator_training as ctr

        real = ctr.train_tennis_calibrator

        def wrapper(*args, **kwargs):
            real(*args, **kwargs)
            raise RuntimeError("fallo tras el sidecar")

        monkeypatch.setattr(ctr, "train_tennis_calibrator", wrapper)

    del real_holder
    return {
        "entre_artefacto_y_sidecar": (entre_artefacto_y_sidecar, 1),
        "tras_el_sidecar": (tras_el_sidecar, 2),
        "verificacion_final": (fail_final_verification, 2),
        "publicar_el_recibo": (fail_receipt_publication, 2),
    }


@pytest.mark.parametrize("name", sorted(calibrator_failures()))
def test_s6_a_calibrator_failure_never_touches_the_base_and_the_publisher_still_accepts_it(at_calibrator, monkeypatch, capsys, name):
    world, candidate = at_calibrator
    base_files = {p.name: sha256_file(p) for p in world.models.iterdir()}
    base_receipt_hash = sha256_file(world.receipts / trr.BASE_RECEIPT_NAME)
    breaker, expected_files = calibrator_failures()[name]
    breaker(monkeypatch)
    assert run_calibrator(world, candidate) == 2
    monkeypatch.undo()
    out = capsys.readouterr()
    assert {p.name: sha256_file(p) for p in world.models.iterdir()} == base_files
    assert sorted(p.name for p in world.receipts.iterdir()) == [trr.BASE_RECEIPT_NAME]
    assert sha256_file(world.receipts / trr.BASE_RECEIPT_NAME) == base_receipt_hash
    moved = [p for run in world.invalid.iterdir() for p in run.iterdir()]
    assert len(moved) == expected_files
    assert "recibo:" not in out.out
    assert_publisher_still_accepts_the_base(world)


def test_s6_a_calibrator_failure_that_cannot_move_everything_still_leaves_the_base_identical(at_calibrator, monkeypatch, capsys):
    world, candidate = at_calibrator
    base_files = {p.name: sha256_file(p) for p in world.models.iterdir()}
    fail_receipt_publication(monkeypatch)
    monkeypatch.setattr(trr, "_move_file", lambda *a, **k: (_ for _ in ()).throw(OSError("no se mueve")))
    assert run_calibrator(world, candidate) == 4
    monkeypatch.undo()
    leftovers = sorted(set(p.name for p in world.models.iterdir()) - set(base_files))
    assert len(leftovers) == 2  # restos del calibrador, sin recibo: no se aceptan
    assert {name: sha256_file(world.models / name) for name in base_files} == base_files
    assert run_calibrator(world, candidate) == 2  # la herramienta se niega a continuar sobre archivos no cubiertos
    assert_publisher_still_accepts_the_base(world)


# --- S7 ---------------------------------------------------------------------------------------------------------


def test_s7_an_existing_receipt_a_non_empty_models_dir_or_a_taken_lock_reject_without_writing(tmp_path, monkeypatch):
    world = build_world(tmp_path)
    no_trainer(monkeypatch)
    (world.attempt / "models").mkdir()
    (world.attempt / "receipts").mkdir()
    (world.receipts / trr.BASE_RECEIPT_NAME).write_bytes(b"{}")
    before = tree(world.attempt)
    assert run_base(world) == 2 and tree(world.attempt) == before
    (world.receipts / trr.BASE_RECEIPT_NAME).unlink()
    (world.models / "ajeno.joblib").write_bytes(b"x")
    before = tree(world.attempt)
    assert run_base(world) == 2 and tree(world.attempt) == before
    (world.models / "ajeno.joblib").unlink()
    (world.attempt / trr.LOCK_NAME).write_bytes(b"1")
    before = tree(world.attempt)
    assert run_base(world) == 2 and tree(world.attempt) == before


def test_s7_a_foreign_file_in_the_attempt_dir_is_rejected(tmp_path, monkeypatch):
    world = build_world(tmp_path)
    no_trainer(monkeypatch)
    (world.attempt / "notas.txt").write_text("x")
    before = tree(world.attempt)
    assert run_base(world) == 2 and tree(world.attempt) == before


def test_the_attempt_dir_must_exist_be_absolute_resolved_and_outside_the_repository(tmp_path, monkeypatch):
    world = build_world(tmp_path)
    no_trainer(monkeypatch)
    assert run_base(world, attempt_dir=world.tmp / "no_existe") == 2
    assert not (world.tmp / "no_existe").exists()
    assert run_base(world, attempt_dir="intento") == 2
    link = world.tmp / "enlace"
    link.symlink_to(world.attempt)
    assert run_base(world, attempt_dir=link) == 2
    inside = world.root / "intento_dentro"
    inside.mkdir()
    git_accept(world.root, "directorio dentro")  # el árbol sigue limpio; el rechazo es por estar DENTRO del repositorio
    assert run_base(world, attempt_dir=inside) == 2
    assert list(world.attempt.iterdir()) == [] and list(inside.iterdir()) == []


# --- INSUFFICIENT_HISTORY ---------------------------------------------------------------------------------------


def test_insufficient_history_exits_0_without_artifacts_or_receipt(tmp_path, capsys):
    world = build_world(tmp_path, n_events=40)
    assert run_base(world) == 0
    out = capsys.readouterr()
    assert "INSUFFICIENT_HISTORY" in out.out and "sin recibo" in out.out
    assert list(world.models.iterdir()) == [] and list(world.receipts.iterdir()) == [] and list(world.invalid.iterdir()) == []
    assert not (world.attempt / trr.LOCK_NAME).exists()


# --- política y argumentos --------------------------------------------------------------------------------------


def test_minimums_below_the_policy_and_non_standard_fractions_are_rejected_before_anything(tmp_path, monkeypatch):
    world = build_world(tmp_path)
    no_trainer(monkeypatch)
    assert run_base(world, min_samples=149) == 2
    assert run_base(world, validation_fraction=0.25) == 2
    assert tree(world.attempt) == {}


# --- L1: preregistro antes de entrenar --------------------------------------------------------------------------


def test_l1_a_base_run_without_prereg_a_tampered_document_or_a_signature_not_before_the_start_trains_and_writes_nothing(tmp_path, monkeypatch):
    no_trainer(monkeypatch)
    # (a) sin preregistro firmado
    world = build_world(tmp_path / "a", sign=False) if (tmp_path / "a").mkdir() is None else None
    assert run_base(world) == 2 and tree(world.attempt) == {}
    # (b) documento alterado tras la firma y comprometido
    world = build_world(tmp_path / "b") if (tmp_path / "b").mkdir() is None else None
    doc = world.root / "governance" / "calibration" / "preregistrations" / f"{world.prereg_id}.md"
    doc.write_text(doc.read_text(encoding="utf-8") + "alterado\n", encoding="utf-8")
    git_accept(world.root, "documento alterado")
    assert run_base(world) == 2 and tree(world.attempt) == {}
    # (c) firma y registro NO anteriores al inicio (fechados en el futuro)
    (tmp_path / "c").mkdir()
    world = build_world(tmp_path / "c", sign=False, commit=False, freeze=False)
    sign_prereg(world.ledger, world.root, world.prereg_id, recorded_at="2999-01-01T00:00:00+00:00", signed_at="2999-01-01T00:00:00+00:00")
    git_accept(world.root, "firma futura")
    freeze_world(world)
    assert run_base(world) == 2 and tree(world.attempt) == {}
    # (d) firma anterior pero registro no anterior
    (tmp_path / "d").mkdir()
    world = build_world(tmp_path / "d", sign=False, commit=False, freeze=False)
    sign_prereg(world.ledger, world.root, world.prereg_id, recorded_at="2999-01-01T00:00:00+00:00", signed_at="2025-01-01T00:00:00+00:00")
    git_accept(world.root, "registro futuro")
    freeze_world(world)
    assert run_base(world) == 2 and tree(world.attempt) == {}


# --- G11: HEAD o bytes cambian durante la ejecución ----------------------------------------------------------------


def change_during_training(monkeypatch, action):
    real = trr.train_tennis_baseline_model

    def wrapper(*args, **kwargs):
        result = real(*args, **kwargs)
        action()
        return result

    monkeypatch.setattr(trr, "train_tennis_baseline_model", wrapper)


@pytest.mark.parametrize("kind", ["head", "bytes_of_the_ledger", "bytes_of_the_copy"])
def test_g11_head_or_bytes_changing_during_the_run_leave_no_receipt_and_move_the_outputs(tmp_path, monkeypatch, capsys, kind):
    world = build_world(tmp_path)
    ledger_text = world.ledger.read_bytes()

    def action():
        if kind == "head":
            git(world.root, "commit", "-q", "--allow-empty", "-m", "otro commit durante la ejecución")
        elif kind == "bytes_of_the_ledger":
            world.ledger.write_bytes(ledger_text + b"\n")
        else:
            os.chmod(world.db, 0o644)
            with open(world.db, "r+b") as handle:
                handle.seek(-1, os.SEEK_END)
                last = handle.read(1)
                handle.seek(-1, os.SEEK_END)
                handle.write(bytes([last[0] ^ 1]))

    change_during_training(monkeypatch, action)
    assert run_base(world) == 2
    out = capsys.readouterr()
    assert list(world.receipts.iterdir()) == [] and list(world.models.iterdir()) == []
    assert len([p for run in world.invalid.iterdir() for p in run.iterdir()]) == 2
    assert "recibo:" not in out.out


def test_an_unexpected_exception_or_interrupt_moves_the_files_and_propagates(tmp_path, monkeypatch, capsys):
    world = build_world(tmp_path)
    monkeypatch.setattr(trr, "_final_verification", lambda prepared: (_ for _ in ()).throw(KeyboardInterrupt()))
    with pytest.raises(KeyboardInterrupt):
        run_base(world)
    assert list(world.models.iterdir()) == [] and list(world.receipts.iterdir()) == []
    assert len([p for run in world.invalid.iterdir() for p in run.iterdir()]) == 2
    assert not (world.attempt / trr.LOCK_NAME).exists()
    capsys.readouterr()


def test_an_unexpected_exception_type_in_the_verification_is_moved_then_propagated(tmp_path, monkeypatch, capsys):
    world = build_world(tmp_path)
    monkeypatch.setattr(trr, "_final_verification", lambda prepared: (_ for _ in ()).throw(ZeroDivisionError("inesperada")))
    with pytest.raises(ZeroDivisionError):
        run_base(world)
    assert list(world.models.iterdir()) == [] and len([p for run in world.invalid.iterdir() for p in run.iterdir()]) == 2
    capsys.readouterr()


# --- L7: el calibrador exige el libro y el orden ----------------------------------------------------------------


def test_l7_the_calibrator_refuses_without_base_trained_with_another_db_or_cutoff_closed_attempt_or_registered_calibrator(tmp_path, monkeypatch):
    world = build_world(tmp_path)
    assert run_base(world) == 0
    code, payload = run_publisher(world, publish=True)
    assert code == 0
    receipt = base_receipt(world)
    # sin BASE_TRAINED en el libro: ni siquiera se puede cargar el registro candidato
    from tests.unit.governed_run_factories import register_snapshot_and_base, _reader
    from src.evaluation.snapshot_resolution import build_resolver
    register_entry(world.ledger, "SNAPSHOT_FROZEN", payload, now_text(1), world.root, resolver=build_resolver(world.root, _reader(world.store)))
    candidate = write_candidate(world, payload, receipt)
    git_accept(world.root, "snapshot sin BASE_TRAINED")
    before = tree(world.attempt)
    assert run_calibrator(world, candidate) == 2 and tree(world.attempt) == before
    # con BASE_TRAINED: pasa las comprobaciones del libro pero no con otro corte ni otra copia
    register_entry(
        world.ledger, "BASE_TRAINED",
        {"attempt_id": ATTEMPT_ID, "snapshot_id": payload["snapshot_id"], "prereg_id": payload["prereg_id"],
         "base_model_version": receipt["model_version"], "base_artifact_sha256": receipt["artifact_sha256"],
         "base_metadata_sha256": receipt["metadata_sha256"], "trained_at": receipt["trained_at"]},
        now_text(2), world.root, world.models, build_resolver(world.root, _reader(world.store)),
    )
    git_accept(world.root, "BASE_TRAINED")
    assert run_calibrator(world, candidate, cutoff_utc="2025-12-30T00:00:00Z") == 2
    # intento cerrado
    register_entry(
        world.ledger, "ATTEMPT_ABANDONED",
        {"attempt_id": ATTEMPT_ID, "reason": "prueba", "author": "t", "abandoned_at": now_text(3)}, now_text(4), world.root,
    )
    git_accept(world.root, "intento abandonado")
    before = tree(world.attempt)
    assert run_calibrator(world, candidate) == 2 and tree(world.attempt) == before
