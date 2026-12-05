"""Fábricas de prueba de PR-6b (ejecución gobernada, recibo y publicador). No es un módulo de tests (sin `test_*`).

TODO es sintético y vive en `tmp_path`: base inventada, repositorio Git temporal (código y gobierno), libro, directorio
de candidatos, almacén y directorio de intento temporales. Ningún archivo del repositorio real ni de `data/` se toca,
y no se entrena con datos reales. Las fechas de las filas sintéticas son de 2025 para que no dependan del reloj."""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict

import pytest

from config.settings import PROJECT_ROOT
from src.evaluation import dataset_freeze as df
from src.evaluation import snapshot_publisher as sp
from src.evaluation import training_run_receipt as trr
from src.evaluation.calibration_governance import register_entry
from src.evaluation.snapshot_resolution import build_resolver
from src.storage.history_repository import HistoryRepository
from tests.unit.calibration_governance_factories import (
    candidate_document,
    git_accept,
    git_init,
    make_repo,
    sign_prereg,
    write_candidate_file,
)
from tests.unit.tennis_preevent_factories import add_preevent_sample

REAL_CONNECT = sqlite3.connect


@pytest.fixture(autouse=True)
def never_open_real_data(monkeypatch):
    """Ninguna prueba abre una base bajo `data/` del repositorio (se importa en cada módulo de pruebas)."""
    forbidden = str(PROJECT_ROOT / "data")

    def guarded(database, *args, **kwargs):
        assert forbidden not in str(database), f"conexión prohibida a datos reales: {database}"
        return REAL_CONNECT(database, *args, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", guarded)


START = datetime(2025, 1, 1, 12, 0, tzinfo=timezone.utc)
CUTOFF = "2025-12-31T00:00:00Z"
PREREG_ID = "prereg_001"
ATTEMPT_ID = "attempt_001"
EVENT_PREFIX = "espn_tennis_atp_"


def seed(hist: HistoryRepository, n: int = 160, noisy: bool = True, start: datetime = START) -> None:
    """`n` eventos pre-evento, un día entre sí (160 cumplen la política: ≥150 y particiones ≥30)."""
    for i in range(n):
        a_wins = i % 2 == 0
        if noisy and i % 7 == 0:
            a_wins = not a_wins
        add_preevent_sample(
            hist, f"{EVENT_PREFIX}{i:04d}", start + timedelta(days=i),
            "PARTICIPANT_A_WON" if a_wins else "PARTICIPANT_B_WON",
            rest_a=8.0 if i % 2 == 0 else 1.0, rest_b=1.0 if i % 2 == 0 else 8.0,
            round_context="Final" if i % 2 == 0 else "Qualifying 1st Round",
        )


@dataclass
class World:
    tmp: Path
    root: Path          # repositorio Git temporal: «el repositorio del código»
    ledger: Path
    source: Path        # base de origen sintética (mutable por las pruebas antes de congelar)
    freeze_dir: Path
    live_db: Path       # una base sintética distinta que hace de «base viva»
    attempt: Path
    store: Path
    prereg_id: str = PREREG_ID
    cutoff: str = CUTOFF

    @property
    def db(self) -> Path:
        return self.freeze_dir / df.DB_NAME

    @property
    def record(self) -> Path:
        return self.freeze_dir / df.RECORD_NAME

    @property
    def models(self) -> Path:
        return self.attempt / trr.MODELS_DIR_NAME

    @property
    def receipts(self) -> Path:
        return self.attempt / trr.RECEIPTS_DIR_NAME

    @property
    def invalid(self) -> Path:
        return self.attempt / trr.INVALID_DIR_NAME


def build_source(tmp: Path, n_events: int = 160, noisy: bool = True) -> Path:
    directory = tmp / "origen"
    directory.mkdir()
    path = directory / "source.db"
    seed(HistoryRepository(db_path=path), n_events, noisy)
    return path


def freeze_world(world: World) -> None:
    """Congela `world.source` en `world.freeze_dir` con la herramienta de PR-6a."""
    df.freeze(world.source, world.freeze_dir, repo_root=world.root)


def build_world(tmp_path: Path, *, n_events: int = 160, sign: bool = True, freeze: bool = True, commit: bool = True) -> World:
    tmp = tmp_path.resolve()
    root = make_repo(tmp)
    git_init(root)
    (root / "modulo.py").write_text("x = 1\n", encoding="utf-8")
    ledger = root / "governance" / "calibration" / "ledger.jsonl"
    if sign:
        sign_prereg(ledger, root, PREREG_ID)
    source = build_source(tmp, n_events)
    live = tmp / "viva"
    live.mkdir()
    live_db = live / "engine.db"
    HistoryRepository(db_path=live_db)  # esquema vacío: otro archivo
    attempt = tmp / "intento"
    attempt.mkdir()
    store = tmp / "almacen"
    store.mkdir(mode=0o700)
    world = World(tmp, root, ledger, source, tmp / "congelado", live_db, attempt, store)
    if commit:
        git_accept(root, "gobierno de la prueba")
    if freeze:
        freeze_world(world)
    return world


def base_kwargs(world: World, **overrides: Any) -> Dict[str, Any]:
    kwargs: Dict[str, Any] = dict(
        repo_root=world.root, live_db_path=world.live_db, db_path=world.db, freeze_record=world.record,
        cutoff_utc=world.cutoff, prereg_id=world.prereg_id, ledger=world.ledger, attempt_dir=world.attempt,
        min_samples=trr.MIN_EVENTS_FOR_RETRAIN, validation_fraction=trr.DEFAULT_VALIDATION_FRACTION,
    )
    kwargs.update(overrides)
    return kwargs


def run_base(world: World, **overrides: Any) -> int:
    return trr.run_governed_base(**base_kwargs(world, **overrides))


def calibrator_kwargs(world: World, candidate: Path, **overrides: Any) -> Dict[str, Any]:
    kwargs = base_kwargs(world, candidate_registry=candidate, cv_folds=5)
    kwargs.pop("min_samples"), kwargs.pop("validation_fraction")
    kwargs.update(overrides)
    return kwargs


def run_calibrator(world: World, candidate: Path, **overrides: Any) -> int:
    return trr.run_governed_calibrator(**calibrator_kwargs(world, candidate, **overrides))


def publisher_kwargs(world: World, **overrides: Any) -> Dict[str, Any]:
    kwargs: Dict[str, Any] = dict(
        repo_root=world.root, live_db_path=world.live_db, db_path=world.db, freeze_record=world.record,
        ledger=world.ledger, attempt_dir=world.attempt, prereg_id=world.prereg_id, attempt_id=ATTEMPT_ID,
        publish=False, store_root=world.store,
    )
    kwargs.update(overrides)
    return kwargs


def run_publisher(world: World, **overrides: Any):
    return sp.run_publisher(**publisher_kwargs(world, **overrides))


def base_receipt(world: World) -> Dict[str, Any]:
    return trr.read_receipt_file(world.receipts / trr.BASE_RECEIPT_NAME)[0]


def tree(directory: Path) -> Dict[str, Any]:
    """Estado completo y comparable de un árbol: nombre relativo -> (modo, tamaño, hash)."""
    state: Dict[str, Any] = {}
    if not directory.exists():
        return state
    for current, dirs, files in os.walk(directory):
        for name in sorted(dirs + files):
            path = Path(current) / name
            info = os.lstat(path)
            digest = None
            if path.is_file() and not path.is_symlink():
                digest = trr.sha256_file(path)
            state[str(path.relative_to(directory))] = (info.st_mode, info.st_size, digest)
    return state


def now_text(offset_seconds: int = 0) -> str:
    return (datetime.now(timezone.utc) + timedelta(seconds=offset_seconds)).strftime("%Y-%m-%dT%H:%M:%S+00:00")


def register_snapshot_and_base(world: World, payload: Dict[str, Any], base_receipt_data: Dict[str, Any]) -> Dict[str, Any]:
    """Pasos 5 y 6: `register_entry` con el almacén temporal como resolutor de manifiestos."""
    reader = _reader(world.store)
    resolver = build_resolver(world.root, reader)
    register_entry(world.ledger, "SNAPSHOT_FROZEN", payload, now_text(1), world.root, resolver=resolver)
    return register_entry(
        world.ledger, "BASE_TRAINED",
        {"attempt_id": payload["attempt_id"], "snapshot_id": payload["snapshot_id"], "prereg_id": payload["prereg_id"],
         "base_model_version": base_receipt_data["model_version"],
         "base_artifact_sha256": base_receipt_data["artifact_sha256"],
         "base_metadata_sha256": base_receipt_data["metadata_sha256"], "trained_at": base_receipt_data["trained_at"]},
        now_text(2), world.root, world.models, resolver,
    )


def _reader(store_root: Path):
    from src.storage.local_filesystem_store import LocalFilesystemStore

    return LocalFilesystemStore(store_root, max_blob_bytes=sp.MAX_SNAPSHOT_MANIFEST_BYTES).reader()


def write_candidate(world: World, payload: Dict[str, Any], receipt: Dict[str, Any], name: str = "candidate_001.json") -> Path:
    """Paso 7: registro candidato en el directorio de candidatos del repositorio temporal."""
    base = SimpleNamespace(model_version=receipt["model_version"], file_path=world.models / f"{receipt['model_version']}.joblib")
    manifest = {"prereg_id": payload["prereg_id"], "snapshot_id": payload["snapshot_id"]}
    directory = world.root / "governance" / "calibration" / "candidates"
    directory.mkdir(parents=True, exist_ok=True)
    return write_candidate_file(directory / name, candidate_document(manifest, base, attempt_id=payload["attempt_id"]))


def through_base_and_snapshot(world: World, *, publish: bool = True) -> Dict[str, Any]:
    """Pasos 1 a 6: base gobernada, publicador, SNAPSHOT_FROZEN y BASE_TRAINED, todo en recursos temporales."""
    assert run_base(world) == 0
    code, payload = run_publisher(world, publish=publish)
    assert code == 0 and payload is not None
    receipt = base_receipt(world)
    register_snapshot_and_base(world, payload, receipt)
    git_accept(world.root, "snapshot y modelo base registrados")
    return {"payload": payload, "receipt": receipt}


def corrupt_text(path: Path, mutate) -> None:
    path.write_text(mutate(path.read_text(encoding="utf-8")), encoding="utf-8")


def sqlite_rows(path: Path, sql: str):
    connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        return connection.execute(sql).fetchall()
    finally:
        connection.close()


def copy_world_db(world: World, destination: Path) -> Path:
    shutil.copyfile(world.source, destination)
    return destination


def load_json(path: Path) -> Dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def register_calibrator(world: World) -> Dict[str, Any]:
    """Paso 9: `CALIBRATOR_TRAINED` desde el recibo y el sidecar del calibrador (sin deserializar nada)."""
    receipt = trr.read_receipt_file(world.receipts / trr.CALIBRATOR_RECEIPT_NAME)[0]
    version = receipt["model_version"]
    meta = load_json(world.models / f"{version}.metadata.json")
    return register_entry(
        world.ledger, "CALIBRATOR_TRAINED",
        {"attempt_id": receipt["attempt_id"], "calibrator_version": version,
         "calibrator_artifact_sha256": receipt["artifact_sha256"], "calibrator_metadata_sha256": receipt["metadata_sha256"],
         "base_model_version": meta["base_model_version"], "trained_at": meta["trained_at"], "raw_ece": meta["raw_ece"],
         "raw_brier": meta["raw_brier"], "calibrated_ece_oof": meta["calibrated_ece_oof"],
         "calibrated_brier_oof": meta["calibrated_brier_oof"], "n_calibration_events": meta["n_calibration_events"]},
        now_text(5), world.root, world.models,
    )


def forge_base_receipt(world: World, **changes: Any) -> None:
    """SOLO PARA PRUEBAS: reescribe el recibo base con cambios (y lo vuelve a serializar de forma canónica) para
    ejercitar las comprobaciones del publicador frente a un recibo coherente pero distinto."""
    path = world.receipts / trr.BASE_RECEIPT_NAME
    receipt = trr.read_receipt_file(path)[0]
    receipt.update(changes)
    data = trr.serialize_receipt(receipt)
    os.chmod(path, 0o644)
    path.write_bytes(data)
