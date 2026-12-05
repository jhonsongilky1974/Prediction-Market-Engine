#!/usr/bin/env python3
"""Entrena (o intenta entrenar) el modelo baseline de tenis contra el
histórico real de `HistoryRepository` (Fase 4, Paso 4.3 -- primer
modelo real del proyecto, ver `MODEL_TRAINING_SPEC.md`). Mismo patrón
exacto que `scripts/train_mlb_model.py` (Fase 2, Paso 5b, Bloque 5).

Invocación MANUAL únicamente -- no está conectado a ningún LaunchAgent ni
automatización todavía (misma disciplina ya aplicada a
`scripts/run_e2e.py`/`scripts/sync_mlb_results.py`).

Sin lock de instancia única: este script solo LEE `HistoryRepository`
(nunca escribe en `data/engine.db`) y escribe artefactos nuevos con
`model_version` único (con timestamp) en `data/models/` -- dos corridas
simultáneas no colisionan en el mismo archivo.

Comportamiento honesto por diseño: si el histórico pre-evento no alcanza
`min_samples` EVENTOS independientes (política: 150) o alguna partición
temporal queda por debajo de 30 eventos, el script termina con éxito (exit
0) reportando `INSUFFICIENT_HISTORY` -- nunca fabrica un modelo.

El artefacto entrenado NO se activa por existir: solo es activable si
figura `ALLOWED` (con su SHA-256) en `config/model_registry.json`, y el
cargador rechaza además todo `REJECTED_CANDIDATE` (ver CONTINUITY.md §0.38).

`--db-path RUTA` (PR-6b) abre la base indicada SOLO EN LECTURA (adaptador `ReadOnlyHistoryRepository`: no ejecuta el
esquema, no crea ni repara nada) en vez de `data/engine.db`. Sin `--governed` no produce recibo y no habilita ningún
entrenamiento real: el publicador (`scripts/publish_snapshot_manifest.py`) rechaza esa salida.

Modo gobernado (`--governed`, PR-6b; contrato en `ARTIFACT_STORAGE_DECISION.md` §8.2): exige `--db-path`
(`<copia>/frozen.db`), `--freeze-record` (`<copia>/freeze_record.json`), `--cutoff-utc`, `--prereg-id`, `--ledger`
(exactamente `governance/calibration/ledger.jsonl`) y `--attempt-dir` (fuera del repositorio, existente). Rechaza
`--models-dir`, fracciones no estándar y `--min-samples` inferior a la política. Escribe en `<attempt-dir>/models/` y
publica `<attempt-dir>/receipts/base_run_receipt.json` como último efecto. Códigos: 0 completado o INSUFFICIENT_HISTORY
(sin artefactos ni recibo), 2 precondición incumplida o fallo con limpieza lograda, 4 no se pudieron mover todos los
archivos a `invalid/`.

Uso:
    source .venv/bin/activate
    python scripts/train_tennis_model.py [--min-samples 150] [--validation-fraction 0.2] [--models-dir data/models]
    python scripts/train_tennis_model.py --governed --db-path COPIA/frozen.db --freeze-record COPIA/freeze_record.json \\
        --cutoff-utc 2026-01-31T00:00:00Z --prereg-id ID --ledger governance/calibration/ledger.jsonl --attempt-dir /ruta/intento
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config.settings import DATA_MODELS_DIR, DB_PATH, PROJECT_ROOT
from src.evaluation.readonly_history import ReadOnlyHistoryError, ReadOnlyHistoryRepository
from src.evaluation.training_run_receipt import EXIT_REJECTED, run_governed_base
from src.models.base import ModelStatus
from src.models.tennis_baseline import (
    DEFAULT_VALIDATION_FRACTION,
    MIN_EVENTS_FOR_RETRAIN,
    train_tennis_baseline_model,
)
from src.storage.history_repository import HistoryRepository


_GOVERNED_ONLY = ("freeze_record", "cutoff_utc", "prereg_id", "ledger", "attempt_dir")
_GOVERNED_REQUIRED = ("db_path", *_GOVERNED_ONLY)


def _argument_problem(args: argparse.Namespace) -> Optional[str]:
    """Combinación de argumentos inválida (código 2, sin tocar nada), o `None`."""
    if not args.governed:
        extra = [name for name in _GOVERNED_ONLY if getattr(args, name) is not None]
        if extra:
            return "solo valen con --governed: " + ", ".join("--" + name.replace("_", "-") for name in extra)
        return None
    missing = [name for name in _GOVERNED_REQUIRED if getattr(args, name) is None]
    if missing:
        return "--governed exige: " + ", ".join("--" + name.replace("_", "-") for name in missing)
    if args.models_dir is not None:
        return "--governed rechaza --models-dir: la salida va a <attempt-dir>/models"
    if args.validation_fraction != DEFAULT_VALIDATION_FRACTION:
        return "--governed rechaza fracciones no estándar"
    if args.min_samples < MIN_EVENTS_FOR_RETRAIN:
        return f"--governed rechaza --min-samples inferior a la política ({MIN_EVENTS_FOR_RETRAIN})"
    return None


def main(
    argv: Optional[Sequence[str]] = None, repo_root: Path = PROJECT_ROOT, live_db_path: Path = DB_PATH
) -> int:
    """`repo_root` y `live_db_path` solo los inyectan las pruebas: no son argumentos de línea de órdenes."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--min-samples", type=int, default=MIN_EVENTS_FOR_RETRAIN)
    parser.add_argument("--validation-fraction", type=float, default=DEFAULT_VALIDATION_FRACTION)
    parser.add_argument("--models-dir", type=Path, default=None)
    parser.add_argument("--db-path", type=Path, default=None, help="base SQLite a abrir SOLO en lectura")
    parser.add_argument("--governed", action="store_true", help="modo gobernado con recibo (PR-6b)")
    parser.add_argument("--freeze-record", type=Path, default=None)
    parser.add_argument("--cutoff-utc", default=None)
    parser.add_argument("--prereg-id", default=None)
    parser.add_argument("--ledger", type=Path, default=None)
    parser.add_argument("--attempt-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    problem = _argument_problem(args)
    if problem is not None:
        print(f"RECHAZADO (fail-closed; no se escribió nada): {problem}", file=sys.stderr, flush=True)
        return EXIT_REJECTED
    if args.governed:
        return run_governed_base(
            repo_root=repo_root, live_db_path=live_db_path, db_path=args.db_path, freeze_record=args.freeze_record,
            cutoff_utc=args.cutoff_utc, prereg_id=args.prereg_id, ledger=args.ledger, attempt_dir=args.attempt_dir,
            min_samples=args.min_samples, validation_fraction=args.validation_fraction,
            entrypoint="scripts/train_tennis_model.py",
        )

    models_dir = args.models_dir if args.models_dir is not None else DATA_MODELS_DIR
    if args.db_path is not None:
        try:
            hist = ReadOnlyHistoryRepository(args.db_path)
        except ReadOnlyHistoryError as exc:
            print(f"RECHAZADO (fail-closed; no se creó ni modificó nada): {exc}", file=sys.stderr, flush=True)
            return EXIT_REJECTED
        print("SIN --governed: esta ejecución no produce recibo; PR-6b no aceptará su salida.")
    else:
        hist = HistoryRepository()
    print(f"History DB: {hist.db_path}")
    print(f"Entrenando baseline de tenis (min_samples={args.min_samples}, validation_fraction={args.validation_fraction})...")

    status, artifact, warnings = train_tennis_baseline_model(
        hist, models_dir=models_dir, min_samples=args.min_samples, validation_fraction=args.validation_fraction
    )

    print(f"\nmodel_status: {status.value}")
    for w in warnings:
        print(f"  aviso: {w}")

    if status != ModelStatus.TRAINED or artifact is None:
        print("\nNingún modelo entrenado -- histórico pre-evento insuficiente todavía.")
        return 0

    print(f"\nmodel_version: {artifact.model_version}")
    print(f"feature_set_version: {artifact.feature_set_version}")
    print(f"eventos independientes totales: {artifact.n_training_samples} (spec {artifact.training_dataset_spec_version})")
    print(f"  train: {artifact.n_train_events} eventos")
    print(f"  validation: {artifact.n_validation_events} eventos")
    print(f"  test temporal: {artifact.n_test_events} eventos")
    print(f"accuracy (validation): {artifact.accuracy}")
    print(f"precision (validation): {artifact.precision}")
    print(f"recall (validation): {artifact.recall}")
    print(f"f1 (validation): {artifact.f1}")
    print(f"log_loss (validation): {artifact.log_loss}")
    print(f"brier_score (validation): {artifact.brier_score}")
    print(f"ece (validation, modelo SIN calibrar): {artifact.ece}")
    print(f"reliability_diagram: {artifact.reliability_diagram}")
    print(f"TEST fuera de muestra: brier={artifact.test_brier} accuracy={artifact.test_accuracy} log_loss={artifact.test_log_loss}")
    print(f"baseline (tasa base de train) en test: brier={artifact.baseline_test_brier} log_loss={artifact.baseline_test_log_loss}")
    print(f"candidate_status: {artifact.candidate_status}  (NO activable hasta figurar ALLOWED en config/model_registry.json)")
    print(f"calibration_version: {artifact.calibration_version}  (None -- ningún Calibrator real existe todavía)")
    print(f"artifact_sha256: {artifact.artifact_sha256}")
    print(f"artefacto: {artifact.file_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
