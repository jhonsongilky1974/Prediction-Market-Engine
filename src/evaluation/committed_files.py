"""Archivos de gobierno comprometidos en Git (PR-6b; contrato en `ARTIFACT_STORAGE_DECISION.md` §8.2).

Un árbol limpio NO demuestra que el libro, el preregistro o el registro candidato estén comprometidos: podrían estar
fuera del repositorio o ignorados. Para cada archivo se exige:

1. ruta canónica dentro del repositorio del código que se ejecuta (la raíz nunca es un argumento de línea de órdenes);
2. archivo regular, sin enlaces simbólicos en ningún componente de la ruta bajo la raíz;
3. el commit `C` = `HEAD` fijado al empezar contiene la ruta como archivo regular (estar solo en el índice no basta);
4. la ruta no coincide con ninguna regla de exclusión (`check-ignore --no-index`), aunque se añadiera a la fuerza;
5. los bytes del disco son idénticos al blob de esa ruta en `C` (no se confía en `git status`);
6. Git se invoca sin las variables de entorno que redirigen repositorio, árbol o índice y sin objetos de reemplazo;
7. `recheck()` repite la comprobación de `HEAD` y de los bytes tras el último uso, antes del recibo o de publicar.

Acredita que los bytes están en un commit LOCAL; no quién lo hizo, cuándo, ni que `main` lo haya aceptado.
"""
from __future__ import annotations

import os
import re
import stat
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Tuple

from src.evaluation.calibration_governance import GovernanceError, sha256_hex
from src.evaluation.dataset_freeze import FreezeRejected, _git_run

_SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
_HEX40 = re.compile(r"[0-9a-f]{40}")
_REGULAR_MODES = frozenset(("100644", "100755"))

LEDGER_RELPATH = "governance/calibration/ledger.jsonl"
PREREG_DIR_RELPATH = "governance/calibration/preregistrations"
CANDIDATES_DIR_RELPATH = "governance/calibration/candidates"


class CommittedFileError(GovernanceError):
    """Un archivo de gobierno no está comprometido en el commit fijado o no es el que se dice."""


def prereg_relpath(prereg_id: Any) -> str:
    if not isinstance(prereg_id, str) or _SAFE_ID.fullmatch(prereg_id) is None:
        raise CommittedFileError("prereg_id no es un identificador seguro")
    return f"{PREREG_DIR_RELPATH}/{prereg_id}.md"


def candidate_relpath(repo_root: Path, candidate: Any) -> str:
    """Un archivo DIRECTAMENTE en `governance/calibration/candidates/`."""
    expected_dir = os.path.join(os.path.abspath(repo_root), *CANDIDATES_DIR_RELPATH.split("/"))
    given = os.path.abspath(os.fspath(candidate))
    name = os.path.basename(given)
    if os.path.dirname(given) != expected_dir or name in ("", ".", ".."):
        raise CommittedFileError("el registro candidato debe estar directamente en governance/calibration/candidates/")
    return f"{CANDIDATES_DIR_RELPATH}/{name}"


def require_canonical(repo_root: Path, given: Any, relpath: str, what: str) -> None:
    """`given` es EXACTAMENTE la ruta canónica `repo_root/relpath` (sin resolver enlaces: eso se comprueba aparte)."""
    expected = os.path.join(os.path.abspath(repo_root), *relpath.split("/"))
    if os.path.abspath(os.fspath(given)) != expected:
        raise CommittedFileError(f"{what} debe ser exactamente la ruta canónica del repositorio: {relpath}")


def _git(repo_root: Path, *args: str, ok: Tuple[int, ...] = (0,)) -> bytes:
    try:
        result = _git_run(repo_root, *args)
    except OSError as exc:
        raise CommittedFileError(f"Git no está disponible ({type(exc).__name__})") from exc
    if result.returncode not in ok:
        raise CommittedFileError(f"falló la consulta de Git {args[0]!r} (código {result.returncode})")
    return result.stdout


def _head(repo_root: Path) -> str:
    commit = _git(repo_root, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii", "replace").strip()
    if _HEX40.fullmatch(commit) is None:
        raise CommittedFileError("Git no devolvió un commit de 40 caracteres hexadecimales")
    return commit


def _check_toplevel(repo_root: Path) -> None:
    top = _git(repo_root, "rev-parse", "--show-toplevel").decode("utf-8", "replace").strip()
    try:
        if not os.path.samefile(top, repo_root):
            raise CommittedFileError("la raíz del código no es la raíz de un repositorio Git")
    except OSError as exc:
        raise CommittedFileError("no se pudo comprobar la raíz del repositorio Git") from exc


def _read_regular_without_links(repo_root: Path, relpath: str) -> bytes:
    """Bytes de un archivo regular cuyos componentes (bajo la raíz) no son enlaces simbólicos."""
    current = Path(repo_root)
    parts = relpath.split("/")
    for index, part in enumerate(parts):
        current = current / part
        try:
            info = os.lstat(current)
        except OSError as exc:
            raise CommittedFileError(f"{relpath}: ausente o ilegible en el disco") from exc
        if stat.S_ISLNK(info.st_mode):
            raise CommittedFileError(f"{relpath}: un componente de la ruta es un enlace simbólico")
        last = index == len(parts) - 1
        if last and not stat.S_ISREG(info.st_mode):
            raise CommittedFileError(f"{relpath}: no es un archivo regular")
        if not last and not stat.S_ISDIR(info.st_mode):
            raise CommittedFileError(f"{relpath}: un componente de la ruta no es un directorio")
    try:
        with open(current, "rb") as handle:
            return handle.read()
    except OSError as exc:
        raise CommittedFileError(f"{relpath}: no se pudo leer") from exc


@dataclass(frozen=True)
class CommittedFile:
    relpath: str
    sha256: str


@dataclass(frozen=True)
class CommittedSet:
    """Archivos verificados contra el commit `C`. `recheck()` repite la comprobación de `HEAD` y de los bytes."""

    repo_root: Path
    commit: str
    files: Tuple[CommittedFile, ...] = field(default_factory=tuple)

    def sha256_of(self, relpath: str) -> str:
        for item in self.files:
            if item.relpath == relpath:
                return item.sha256
        raise CommittedFileError(f"{relpath}: no figura entre los archivos verificados")

    def recheck(self) -> None:
        if _head(self.repo_root) != self.commit:
            raise CommittedFileError("HEAD cambió durante la ejecución")
        for item in self.files:
            if sha256_of_bytes(_read_regular_without_links(self.repo_root, item.relpath)) != item.sha256:
                raise CommittedFileError(f"{item.relpath}: los bytes cambiaron durante la ejecución")


def sha256_of_bytes(data: bytes) -> str:
    return sha256_hex(data)


def current_head(repo_root: Path) -> str:
    return _head(repo_root)


def pin_committed_files(repo_root: Path, relpaths: Iterable[str], *, commit: str) -> CommittedSet:
    """Comprueba cada ruta contra `commit` (el `HEAD` fijado al empezar) y devuelve el conjunto verificado."""
    root = Path(repo_root)
    _check_toplevel(root)
    if _head(root) != commit:
        raise CommittedFileError("HEAD no es el commit fijado")
    verified = []
    for relpath in relpaths:
        disk = _read_regular_without_links(root, relpath)
        listing = _git(root, "ls-tree", "-z", commit, "--", relpath)
        entries = [item for item in listing.split(b"\0") if item]
        if len(entries) != 1:
            raise CommittedFileError(f"{relpath}: no figura en el commit {commit[:12]}")
        meta, _, name = entries[0].partition(b"\t")
        fields = meta.decode("ascii", "replace").split(" ")
        if len(fields) != 3 or name.decode("utf-8", "replace") != relpath:
            raise CommittedFileError(f"{relpath}: entrada de árbol inesperada")
        mode, kind, blob = fields
        if kind != "blob" or mode not in _REGULAR_MODES:
            raise CommittedFileError(f"{relpath}: en el commit no es un archivo regular (modo {mode})")
        if _is_ignored(root, relpath):
            raise CommittedFileError(f"{relpath}: coincide con una regla de exclusión")
        committed = _git(root, "cat-file", "blob", blob)
        if committed != disk:
            raise CommittedFileError(f"{relpath}: los bytes del disco no son los del commit {commit[:12]}")
        verified.append(CommittedFile(relpath, sha256_of_bytes(disk)))
    return CommittedSet(root, commit, tuple(verified))


def _is_ignored(root: Path, relpath: str) -> bool:
    try:
        result = _git_run(root, "check-ignore", "--no-index", "-q", "--", relpath)
    except OSError as exc:
        raise CommittedFileError(f"Git no está disponible ({type(exc).__name__})") from exc
    if result.returncode == 0:
        return True
    if result.returncode == 1:
        return False
    raise CommittedFileError(f"falló la consulta de Git 'check-ignore' (código {result.returncode})")


def read_clean_head(repo_root: Path) -> Tuple[str, bool]:
    """`(HEAD, árbol limpio incluidos los archivos sin seguimiento)` o `CommittedFileError`."""
    from src.evaluation.dataset_freeze import read_git_state

    try:
        return read_git_state(Path(repo_root))
    except FreezeRejected as exc:
        raise CommittedFileError(str(exc)) from exc
