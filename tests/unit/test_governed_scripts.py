"""PR-6b: los dos scripts de entrenamiento de tenis y el publicador, por su línea de órdenes (S8, S9 y validación de
argumentos). Todo con recursos temporales; `main` recibe la raíz del repositorio y la base viva por inyección."""
from __future__ import annotations

import re

import pytest

import scripts.train_tennis_calibrator as calibrator_script
import scripts.train_tennis_model as base_script
from config.settings import PROJECT_ROOT
from src.evaluation import training_run_receipt as trr
from tests.unit.governed_run_factories import (  # noqa: F401
    World, build_world, never_open_real_data, run_base, run_publisher, tree, write_candidate, through_base_and_snapshot,
)
from tests.unit.calibration_governance_factories import git_accept


@pytest.fixture
def world(tmp_path) -> World:
    return build_world(tmp_path)


def base_argv(world: World, *extra: str) -> list:
    return [
        "--governed", "--db-path", str(world.db), "--freeze-record", str(world.record), "--cutoff-utc", world.cutoff,
        "--prereg-id", world.prereg_id, "--ledger", str(world.ledger), "--attempt-dir", str(world.attempt), *extra,
    ]


def run_base_script(world: World, argv: list) -> int:
    return base_script.main(argv, repo_root=world.root, live_db_path=world.live_db)


# --- S8: --db-path sin --governed ----------------------------------------------------------------------------------


def test_s8_db_path_without_governed_trains_from_the_copy_but_produces_no_receipt_and_the_publisher_rejects_it(world, capsys, tmp_path):
    models = tmp_path / "salida"
    models.mkdir()
    code = run_base_script(world, ["--db-path", str(world.db), "--models-dir", str(models)])
    out = capsys.readouterr().out
    assert code == 0 and "SIN --governed" in out and "no produce recibo" in out
    assert any(models.iterdir())  # entrenó desde la copia, escribiendo solo en la carpeta indicada
    assert tree(world.attempt) == {}  # ni recibo ni carpeta de intento
    code, payload = run_publisher(world, publish=True)  # el publicador no acepta esta salida
    assert code == 2 and payload is None


def test_s8_the_copy_is_never_modified_by_the_ungoverned_read_only_run(world, tmp_path):
    before = tree(world.freeze_dir)
    models = tmp_path / "salida"
    models.mkdir()
    assert run_base_script(world, ["--db-path", str(world.db), "--models-dir", str(models)]) == 0
    assert tree(world.freeze_dir) == before


def test_a_nonexistent_db_path_creates_nothing_and_exits_2(world, tmp_path, capsys):
    missing = tmp_path / "no_existe.db"
    code = run_base_script(world, ["--db-path", str(missing), "--models-dir", str(tmp_path / "m")])
    assert code == 2 and not missing.exists() and not (tmp_path / "m").exists()
    assert "RECHAZADO" in capsys.readouterr().err


# --- S9: sin --db-path nada cambia -----------------------------------------------------------------------------------


def test_s9_without_db_path_the_read_only_adapter_is_never_built_and_the_default_repository_is_used(monkeypatch, tmp_path):
    from src.storage.history_repository import HistoryRepository

    hist = HistoryRepository(db_path=tmp_path / "hist.db")
    monkeypatch.setattr(base_script, "HistoryRepository", lambda: hist)
    monkeypatch.setattr(
        base_script, "ReadOnlyHistoryRepository",
        lambda *a, **k: (_ for _ in ()).throw(AssertionError("no debe construirse sin --db-path")),
    )
    assert base_script.main(["--min-samples", "30", "--models-dir", str(tmp_path / "models")]) == 0


# --- validación de argumentos (código 2 y nada escrito) -----------------------------------------------------------------


@pytest.mark.parametrize(
    "extra,message",
    [
        (["--freeze-record", "x"], "solo valen con --governed"),
        (["--cutoff-utc", "2025-12-31T00:00:00Z"], "solo valen con --governed"),
        (["--prereg-id", "p"], "solo valen con --governed"),
        (["--ledger", "l"], "solo valen con --governed"),
        (["--attempt-dir", "a"], "solo valen con --governed"),
    ],
)
def test_governed_only_arguments_without_governed_are_rejected(world, capsys, extra, message):
    assert run_base_script(world, extra) == 2
    assert message in capsys.readouterr().err and tree(world.attempt) == {}


@pytest.mark.parametrize("missing", ["--freeze-record", "--cutoff-utc", "--prereg-id", "--ledger", "--attempt-dir", "--db-path"])
def test_governed_requires_every_argument(world, capsys, missing):
    argv = base_argv(world)
    index = argv.index(missing)
    del argv[index:index + 2]
    assert run_base_script(world, argv) == 2
    assert "--governed exige" in capsys.readouterr().err and tree(world.attempt) == {}


@pytest.mark.parametrize(
    "extra,message",
    [
        (["--models-dir", "x"], "rechaza --models-dir"),
        (["--validation-fraction", "0.3"], "fracciones no estándar"),
        (["--min-samples", "149"], "inferior a la política"),
    ],
)
def test_governed_rejects_models_dir_non_standard_fractions_and_low_minimums(world, capsys, extra, message):
    assert run_base_script(world, base_argv(world, *extra)) == 2
    assert message in capsys.readouterr().err and tree(world.attempt) == {}


def test_governed_run_through_the_script_trains_and_publishes_the_receipt_last(world, capsys):
    assert run_base_script(world, base_argv(world)) == 0
    assert (world.receipts / trr.BASE_RECEIPT_NAME).is_file()
    assert "entrenamiento base gobernado completo" in capsys.readouterr().out


def test_calibrator_script_validates_its_arguments_too(world, capsys):
    run = lambda argv: calibrator_script.main(argv, repo_root=world.root, live_db_path=world.live_db)  # noqa: E731
    assert run(["--freeze-record", "x"]) == 2
    assert "solo valen con --governed" in capsys.readouterr().err
    assert run(["--governed"]) == 2
    assert "--governed exige" in capsys.readouterr().err
    full = [
        "--governed", "--db-path", str(world.db), "--freeze-record", str(world.record), "--cutoff-utc", world.cutoff,
        "--prereg-id", world.prereg_id, "--ledger", str(world.ledger), "--attempt-dir", str(world.attempt),
        "--candidate-registry", str(world.root / "governance/calibration/candidates/c.json"),
    ]
    assert run([*full, "--models-dir", "x"]) == 2
    assert "rechaza --models-dir" in capsys.readouterr().err
    assert tree(world.attempt) == {}


def test_the_calibrator_script_runs_governed_end_to_end(world, capsys):
    info = through_base_and_snapshot(world)
    candidate = write_candidate(world, info["payload"], info["receipt"])
    git_accept(world.root, "candidato")
    argv = [
        "--governed", "--db-path", str(world.db), "--freeze-record", str(world.record), "--cutoff-utc", world.cutoff,
        "--prereg-id", world.prereg_id, "--ledger", str(world.ledger), "--attempt-dir", str(world.attempt),
        "--candidate-registry", str(candidate),
    ]
    capsys.readouterr()
    assert calibrator_script.main(argv, repo_root=world.root, live_db_path=world.live_db) == 0
    assert (world.receipts / trr.CALIBRATOR_RECEIPT_NAME).is_file()


# --- el publicador y el aislamiento del almacén ----------------------------------------------------------------------


def test_the_scripts_never_mention_the_store_modules():
    names = re.compile(r"artifact_store|local_filesystem_store|LocalFilesystemStore")
    for relative in ("scripts/train_tennis_model.py", "scripts/train_tennis_calibrator.py", "scripts/publish_snapshot_manifest.py"):
        assert names.search((PROJECT_ROOT / relative).read_text(encoding="utf-8")) is None, relative
