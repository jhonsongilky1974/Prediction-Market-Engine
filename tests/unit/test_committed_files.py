"""PR-6b: archivos de gobierno comprometidos en Git (`ARTIFACT_STORAGE_DECISION.md` §8.2, G1 a G10, G12 y G13)."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from src.evaluation import committed_files as cf
from src.evaluation import training_run_receipt as trr
from tests.unit.calibration_governance_factories import git, git_accept
from tests.unit.governed_run_factories import (  # noqa: F401
    PREREG_ID, World, build_world, freeze_world, never_open_real_data, run_base, run_publisher, tree,
)

LEDGER = "governance/calibration/ledger.jsonl"
PREREG = f"governance/calibration/preregistrations/{PREREG_ID}.md"


def fresh(tmp_path: Path) -> World:
    """Mundo con libro firmado, SIN comprometer ni congelar: cada escenario decide cómo comprometer."""
    return build_world(tmp_path, commit=False, freeze=False)


def finish(world: World) -> World:
    freeze_world(world)
    return world


def head(world: World) -> str:
    return git(world.root, "rev-parse", "HEAD")


def forbid_training(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("no se debe entrenar")

    monkeypatch.setattr(trr, "train_tennis_baseline_model", forbidden)


def ignore(world: World, *patterns: str) -> None:
    (world.root / ".gitignore").write_text("\n".join(patterns) + "\n", encoding="utf-8")


# Cada escenario deja el repositorio en un estado que debe ser rechazado, y devuelve (argumentos extra, mensaje esperado).


def g1(world, tmp_path):  # libro externo con los mismos bytes
    git_accept(world.root)
    external = tmp_path / "externo"
    external.mkdir()
    shutil.copyfile(world.ledger, external / "ledger.jsonl")
    return {"ledger": external / "ledger.jsonl"}, "ruta canónica"


def g2(world, tmp_path):  # libro en la ruta canónica, ignorado y sin comprometer
    ignore(world, LEDGER)
    git_accept(world.root)
    return {}, "no figura en el commit"


def g3(world, tmp_path):  # libro comprometido en otra ruta
    ignore(world, LEDGER)
    other = world.root / "governance" / "calibration" / "ledger_copia.jsonl"
    shutil.copyfile(world.ledger, other)
    git_accept(world.root)
    return {"ledger": other}, "ruta canónica"


def g4(world, tmp_path):  # ignorado, añadido a la fuerza y comprometido
    ignore(world, LEDGER)
    git(world.root, "add", "-A")
    git(world.root, "add", "-f", LEDGER)
    git(world.root, "commit", "-q", "-m", "a la fuerza")
    return {}, "regla de exclusión"


def g5_ignored(world, tmp_path):  # documento de preregistro ignorado y sin comprometer
    ignore(world, PREREG)
    git_accept(world.root)
    return {}, "no figura en el commit"


def g5_external(world, tmp_path):  # documento de preregistro externo (no está en el repositorio)
    external = tmp_path / "externo_doc"
    external.mkdir()
    shutil.move(str(world.root / PREREG), str(external / f"{PREREG_ID}.md"))
    git_accept(world.root)
    return {}, "ausente o ilegible"


def g5_untracked(world, tmp_path):  # documento sin rastrear: el árbol no está limpio
    git_accept(world.root)
    git(world.root, "rm", "-q", "--cached", PREREG)
    git(world.root, "commit", "-q", "-m", "documento fuera del índice")
    return {}, "no está limpio"


def g7(path: str, flag: str):
    def scenario(world, tmp_path):  # modificado y marcado como sin cambios: solo la comparación de bytes lo ve
        git_accept(world.root)
        git(world.root, "update-index", flag, path)
        target = world.root / path
        target.write_bytes(target.read_bytes() + b"\n")
        assert git(world.root, "status", "--porcelain", "--untracked-files=all") == ""  # el árbol parece limpio
        return {}, "bytes del disco no son los del commit"

    return scenario


def g8(world, tmp_path):  # solo en el índice
    git(world.root, "add", "-A")
    git(world.root, "reset", "-q", "--", LEDGER)
    git(world.root, "commit", "-q", "-m", "sin el libro")
    git(world.root, "add", LEDGER)
    return {}, "no está limpio"


def g9_file(world, tmp_path):  # el libro es un enlace simbólico comprometido
    git_accept(world.root)
    real = tmp_path / "libro_real.jsonl"
    shutil.move(str(world.ledger), real)
    world.ledger.symlink_to(real)
    git_accept(world.root, "enlace")
    return {}, "enlace simbólico"


def g9_directory(world, tmp_path):  # un directorio del camino es un enlace simbólico comprometido
    git_accept(world.root)
    directory = world.root / "governance" / "calibration" / "preregistrations"
    real = tmp_path / "preregistros_reales"
    shutil.move(str(directory), real)
    directory.symlink_to(real, target_is_directory=True)
    git_accept(world.root, "enlace de directorio")
    return {}, "enlace simbólico"


SCENARIOS = {
    "g1_libro_externo": g1, "g2_libro_ignorado": g2, "g3_libro_en_otra_ruta": g3, "g4_a_la_fuerza": g4,
    "g5_prereg_ignorado": g5_ignored, "g5_prereg_externo": g5_external, "g5_prereg_sin_rastrear": g5_untracked,
    "g7_libro_assume_unchanged": g7(LEDGER, "--assume-unchanged"), "g7_libro_skip_worktree": g7(LEDGER, "--skip-worktree"),
    "g7_prereg_assume_unchanged": g7(PREREG, "--assume-unchanged"), "g7_prereg_skip_worktree": g7(PREREG, "--skip-worktree"),
    "g8_solo_en_el_indice": g8, "g9_enlace_en_el_archivo": g9_file, "g9_enlace_en_un_directorio": g9_directory,
}


@pytest.mark.parametrize("name", sorted(SCENARIOS))
def test_g1_to_g9_the_governed_run_rejects_and_trains_and_writes_nothing(tmp_path, monkeypatch, capsys, name):
    world = fresh(tmp_path)
    extra, message = SCENARIOS[name](world, tmp_path)
    finish(world)
    forbid_training(monkeypatch)
    before = (tree(world.attempt), tree(world.freeze_dir))
    assert run_base(world, **extra) == 2
    assert message in capsys.readouterr().err
    assert (tree(world.attempt), tree(world.freeze_dir)) == before == ({}, tree(world.freeze_dir))


@pytest.mark.parametrize("name", sorted(SCENARIOS))
@pytest.mark.parametrize("publish", [False, True])
def test_g12_the_publisher_rejects_the_same_cases_and_the_store_does_not_change(tmp_path, capsys, name, publish):
    world = fresh(tmp_path)
    extra, message = SCENARIOS[name](world, tmp_path)
    finish(world)
    store_before = tree(world.store)
    code, payload = run_publisher(world, publish=publish, **extra)
    assert code == 2 and payload is None
    assert message in capsys.readouterr().err
    assert tree(world.store) == store_before == {}


def test_g8_a_file_only_in_the_index_is_rejected_by_the_file_check_on_its_own(tmp_path):
    world = fresh(tmp_path)
    git(world.root, "add", "-A")
    git(world.root, "reset", "-q", "--", LEDGER)
    git(world.root, "commit", "-q", "-m", "sin el libro")
    git(world.root, "add", LEDGER)
    with pytest.raises(cf.CommittedFileError, match="no figura en el commit"):
        cf.pin_committed_files(world.root, [LEDGER], commit=head(world))


def test_the_check_accepts_files_that_really_are_in_the_commit(tmp_path):
    world = fresh(tmp_path)
    git_accept(world.root)
    pinned = cf.pin_committed_files(world.root, [LEDGER, PREREG], commit=head(world))
    assert [item.relpath for item in pinned.files] == [LEDGER, PREREG]
    pinned.recheck()
    assert pinned.sha256_of(LEDGER) == trr.sha256_file(world.ledger)


def test_the_commit_must_be_the_current_head(tmp_path):
    world = fresh(tmp_path)
    git_accept(world.root)
    with pytest.raises(cf.CommittedFileError, match="HEAD no es el commit fijado"):
        cf.pin_committed_files(world.root, [LEDGER], commit="0" * 40)


def test_recheck_detects_a_new_head_and_changed_bytes(tmp_path):
    world = fresh(tmp_path)
    git_accept(world.root)
    pinned = cf.pin_committed_files(world.root, [LEDGER], commit=head(world))
    world.ledger.write_bytes(world.ledger.read_bytes() + b"x")
    with pytest.raises(cf.CommittedFileError, match="bytes cambiaron"):
        pinned.recheck()
    world.ledger.write_bytes(world.ledger.read_bytes()[:-1])
    pinned.recheck()
    git(world.root, "commit", "-q", "--allow-empty", "-m", "otro")
    with pytest.raises(cf.CommittedFileError, match="HEAD cambió"):
        pinned.recheck()


def test_g10_git_variables_pointing_elsewhere_and_replace_objects_do_not_change_the_result(tmp_path, monkeypatch):
    world = fresh(tmp_path)
    git_accept(world.root)
    commit = head(world)
    # otro repositorio al que apuntarían GIT_DIR, GIT_WORK_TREE y GIT_INDEX_FILE
    other = tmp_path / "otro_repo"
    other.mkdir()
    subprocess.run(["git", "-C", str(other), "init", "-q"], check=True, capture_output=True)
    (other / "x").write_text("otro")
    git_accept(other, "otro")
    for name, value in (("GIT_DIR", str(other / ".git")), ("GIT_WORK_TREE", str(other)),
                        ("GIT_INDEX_FILE", str(other / ".git" / "index")), ("GIT_OBJECT_DIRECTORY", str(other / ".git" / "objects"))):
        monkeypatch.setenv(name, value)
    pinned = cf.pin_committed_files(world.root, [LEDGER], commit=commit)
    assert pinned.sha256_of(LEDGER) == trr.sha256_file(world.ledger)
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY"):
        monkeypatch.delenv(name)
    # un objeto de reemplazo para el blob del libro
    blob = git(world.root, "rev-parse", f"{commit}:{LEDGER}")
    forged = subprocess.run(
        ["git", "-C", str(world.root), "hash-object", "-w", "--stdin"], input=b"falsificado\n", capture_output=True, check=True,
    ).stdout.decode().strip()
    git(world.root, "replace", blob, forged)
    plain = subprocess.run(["git", "-C", str(world.root), "cat-file", "blob", blob], capture_output=True, check=True).stdout
    assert plain == b"falsificado\n"  # sin protección, Git devolvería los bytes reemplazados
    pinned = cf.pin_committed_files(world.root, [LEDGER], commit=commit)  # la comprobación no se altera
    assert pinned.sha256_of(LEDGER) == trr.sha256_file(world.ledger)


def test_g13_a_ledger_and_prereg_committed_only_in_a_local_unmerged_commit_are_admitted(tmp_path):
    world = fresh(tmp_path)
    git(world.root, "commit", "-q", "--allow-empty", "-m", "inicio de main")
    git(world.root, "checkout", "-q", "-b", "rama_local")
    git_accept(world.root, "gobierno solo en la rama local")
    assert subprocess.run(["git", "-C", str(world.root), "cat-file", "-e", f"main:{LEDGER}"], capture_output=True).returncode != 0
    finish(world)
    assert run_base(world) == 0  # PR-6b no exige el ancla en main
    assert subprocess.run(
        ["git", "-C", str(world.root), "merge-base", "--is-ancestor", head(world), "main"], capture_output=True
    ).returncode != 0


def test_canonical_paths_are_exact(tmp_path):
    world = fresh(tmp_path)
    cf.require_canonical(world.root, world.ledger, cf.LEDGER_RELPATH, "--ledger")
    for bad in (world.root / "governance" / "ledger.jsonl", tmp_path / "ledger.jsonl", world.root / "governance" / "calibration" / "otro.jsonl"):
        with pytest.raises(cf.CommittedFileError):
            cf.require_canonical(world.root, bad, cf.LEDGER_RELPATH, "--ledger")
    assert cf.candidate_relpath(world.root, world.root / "governance" / "calibration" / "candidates" / "c.json") == "governance/calibration/candidates/c.json"
    for bad in (world.root / "governance" / "calibration" / "candidates" / "sub" / "c.json", world.root / "c.json", tmp_path / "c.json"):
        with pytest.raises(cf.CommittedFileError):
            cf.candidate_relpath(world.root, bad)
    for bad in ("../x", "a/b", "", ".oculto", "x" * 70, None):
        with pytest.raises(cf.CommittedFileError):
            cf.prereg_relpath(bad)
