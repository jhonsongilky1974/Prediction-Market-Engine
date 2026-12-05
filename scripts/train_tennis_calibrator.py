#!/usr/bin/env python3
"""Ajusta (Platt scaling) y persiste un calibrador real para el modelo
base de tenis ya entrenado (calibración real, ver `CALIBRATION_SPEC.md`).
Mismo patrón exacto que `scripts/train_tennis_model.py` (Fase 4, Paso
4.3).

Invocación MANUAL únicamente -- no está conectado a ningún LaunchAgent.
Sin lock de instancia única: solo LEE `HistoryRepository` y
`data/models/`, y escribe un artefacto nuevo con nombre único
(`tennis_calibrator_platt_v1_<timestamp>`) -- dos corridas simultáneas no
colisionan en el mismo archivo.

Comportamiento honesto por diseño: si no hay modelo base entrenado, si
la validación no se puede verificar como libre de fuga respecto al
entrenamiento del modelo base, o si no hay suficientes eventos/clases
para la validación cruzada agrupada, el script termina con éxito
(exit 0) reportando el motivo -- nunca fabrica un calibrador.

Registro candidato (opcional, CONTINUITY.md §0.42): `--candidate-registry PATH`
permite calibrar un modelo base AÚN NO promovido, sin tocar
`config/model_registry.json`. El archivo debe vivir en
`governance/calibration/candidates/`, usar la clave `candidate_models` y declarar los
SHA-256 del modelo base, que se verifican contra los archivos y contra el libro
(`--ledger`). Cualquier discrepancia termina con código 2 (fail-closed). Sin la
opción, el script usa el registro real (hoy sin ningún modelo `ALLOWED`, por lo que
no ajusta nada). Este script NUNCA emite un veredicto ni promueve: el veredicto lo
emite `scripts/evaluate_tennis_calibrator.py`.

`--db-path RUTA` (PR-6b) abre la base indicada SOLO EN LECTURA (sin ejecutar el esquema ni crear nada). Sin
`--governed` no produce recibo y no habilita ningún entrenamiento real.

Modo gobernado (`--governed`, PR-6b; contrato en `ARTIFACT_STORAGE_DECISION.md` §8.2): exige `--db-path`
(`<copia>/frozen.db`), `--freeze-record`, `--cutoff-utc`, `--prereg-id`, `--ledger` (exactamente
`governance/calibration/ledger.jsonl`), `--attempt-dir` y `--candidate-registry` (directamente en
`governance/calibration/candidates/`); rechaza `--models-dir`. Exige el recibo base válido en `<attempt-dir>/receipts/`
y que `<attempt-dir>/models/` contenga exactamente los archivos del modelo base que ese recibo respalda. Publica
`calibrator_run_receipt.json` como último efecto. Un fallo del calibrador no toca el modelo base ni su recibo.
Códigos: 0 completado o sin ajustar (sin artefactos ni recibo), 2 precondición incumplida o fallo con limpieza
lograda, 4 no se pudieron mover todos los archivos a `invalid/`.

Uso:
    source .venv/bin/activate
    python scripts/train_tennis_calibrator.py [--cv-folds 5] [--models-dir data/models] \\
        [--candidate-registry governance/calibration/candidates/<id>.json] [--ledger governance/calibration/ledger.jsonl]
    python scripts/train_tennis_calibrator.py --governed --db-path COPIA/frozen.db --freeze-record COPIA/freeze_record.json \\
        --cutoff-utc 2026-01-31T00:00:00Z --prereg-id ID --ledger governance/calibration/ledger.jsonl \\
        --attempt-dir /ruta/intento --candidate-registry governance/calibration/candidates/<id>.json
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config.settings import DATA_MODELS_DIR, DB_PATH, PROJECT_ROOT
from src.calibration.tennis_calibrator_training import DEFAULT_CV_FOLDS, train_tennis_calibrator
from src.evaluation.calibration_governance import DEFAULT_LEDGER_PATH, GovernanceError
from src.evaluation.candidate_registry import load_candidate_registry
from src.evaluation.readonly_history import ReadOnlyHistoryError, ReadOnlyHistoryRepository
from src.evaluation.training_run_receipt import EXIT_REJECTED, run_governed_calibrator
from src.models.base import ModelStatus
from src.storage.history_repository import HistoryRepository


_GOVERNED_ONLY = ("freeze_record", "cutoff_utc", "prereg_id", "attempt_dir")
_GOVERNED_REQUIRED = ("db_path", *_GOVERNED_ONLY, "ledger", "candidate_registry")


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
    return None


def main(
    argv: Optional[Sequence[str]] = None, repo_root: Path = PROJECT_ROOT, live_db_path: Path = DB_PATH
) -> int:
    """`repo_root` y `live_db_path` solo los inyectan las pruebas: no son argumentos de línea de órdenes."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cv-folds", type=int, default=DEFAULT_CV_FOLDS)
    parser.add_argument("--models-dir", type=Path, default=None)
    parser.add_argument(
        "--candidate-registry", type=Path, default=None,
        help="registro candidato explícito (clave candidate_models); sin él se usa el registro real de producción",
    )
    parser.add_argument("--ledger", type=Path, default=None)
    parser.add_argument("--db-path", type=Path, default=None, help="base SQLite a abrir SOLO en lectura")
    parser.add_argument("--governed", action="store_true", help="modo gobernado con recibo (PR-6b)")
    parser.add_argument("--freeze-record", type=Path, default=None)
    parser.add_argument("--cutoff-utc", default=None)
    parser.add_argument("--prereg-id", default=None)
    parser.add_argument("--attempt-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    problem = _argument_problem(args)
    if problem is not None:
        print(f"RECHAZADO (fail-closed; no se escribió nada): {problem}", file=sys.stderr, flush=True)
        return EXIT_REJECTED
    if args.governed:
        return run_governed_calibrator(
            repo_root=repo_root, live_db_path=live_db_path, db_path=args.db_path, freeze_record=args.freeze_record,
            cutoff_utc=args.cutoff_utc, prereg_id=args.prereg_id, ledger=args.ledger, attempt_dir=args.attempt_dir,
            candidate_registry=args.candidate_registry, cv_folds=args.cv_folds,
            entrypoint="scripts/train_tennis_calibrator.py",
        )

    models_dir = args.models_dir if args.models_dir is not None else DATA_MODELS_DIR
    ledger = args.ledger if args.ledger is not None else DEFAULT_LEDGER_PATH

    registry = None
    if args.candidate_registry is not None:
        try:
            registry = load_candidate_registry(args.candidate_registry, models_dir=models_dir, ledger_path=ledger)
        except GovernanceError as exc:
            print(f"ERROR (fail-closed): registro candidato rechazado -- {exc}", file=sys.stderr)
            return 2
        print(f"Registro candidato verificado: {args.candidate_registry}")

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
    print(f"Ajustando calibrador Platt de tenis (cv_folds={args.cv_folds})...")

    status, artifact, warnings = train_tennis_calibrator(
        hist, models_dir=models_dir, cv_folds=args.cv_folds, registry=registry
    )

    print(f"\nstatus: {status.value}")
    for w in warnings:
        print(f"  aviso: {w}")

    if status != ModelStatus.TRAINED or artifact is None:
        print("\nNingún calibrador ajustado.")
        return 0

    print(f"\ncalibrator_version: {artifact.calibrator_version}")
    print(f"calibration_method: {artifact.calibration_method}")
    print(f"base_model_version: {artifact.base_model_version}")
    print(f"n_calibration_samples: {artifact.n_calibration_samples} / n_calibration_events: {artifact.n_calibration_events}")
    print(f"cv_folds: {artifact.cv_folds}")
    print(f"\n--- Comparación honesta (misma validación, GroupKFold out-of-fold) ---")
    print(f"raw_ece (modelo SIN calibrar):        {artifact.raw_ece}")
    print(f"calibrated_ece_oof (Platt, OOF):       {artifact.calibrated_ece_oof}")
    print(f"raw_brier (modelo SIN calibrar):      {artifact.raw_brier}")
    print(f"calibrated_brier_oof (Platt, OOF):      {artifact.calibrated_brier_oof}")

    print(
        "\nEste script NO declara cumplido ni incumplido el criterio de aceptación: el veredicto "
        "(ERROR/INCONCLUSO/RECHAZADO/ELEGIBLE_PRELIMINAR/ELEGIBLE, tau=1e-4, test como veto único) "
        "lo emite scripts/evaluate_tennis_calibrator.py según governance/calibration/README.md. "
        "El artefacto se persiste solo como evidencia; no queda promovido ni cableado."
    )

    print(f"\nartifact_sha256: {artifact.artifact_sha256}")
    print(f"artefacto: {artifact.file_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
