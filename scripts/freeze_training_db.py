#!/usr/bin/env python3
"""Congela y verifica una copia completa de una base SQLite (PR-6a; contrato en `ARTIFACT_STORAGE_DECISION.md`
§8.2 y procedimiento en `governance/calibration/README.md`). NO entrena, no publica en el almacén, no escribe en el
libro y no desbloquea nada.

La copia es privada y local: NO es almacenamiento duradero. El destino debe ser nuevo, estar fuera del repositorio y
ser de uso exclusivo de esta ejecución mientras dura `freeze`.

Códigos de salida:
    freeze   0 congelado completo; 2 rechazado, sin copia publicada; 4 fallo posterior a publicar la copia que la
             herramienta logra reportar
    verify   0 copia y acta coherentes; 2 cualquier incumplimiento o argumento inválido (comprueba consistencia, no el
             éxito ni la durabilidad de la ejecución original)
Una excepción inesperada o una interrupción antes de publicar la copia se propaga (sin código garantizado). Una
interrupción que la herramienta ya no capture, o una terminación no capturable (SIGKILL, SIGTERM, corte de energía),
no garantiza limpieza, estado final ni código.

REGLA: si no recibes un código 0 de `freeze`, NO uses ese destino en el flujo gobernado, aunque `verify` devuelva 0;
repite en un destino nuevo.

`--lock-wait-seconds` acota SOLO la espera por bloqueos del origen. No hay límite total de ejecución.

Uso (manual, nunca desde un LaunchAgent):
    source .venv/bin/activate
    python scripts/freeze_training_db.py freeze --source ORIGEN --dest /ruta/absoluta/nueva [--lock-wait-seconds 60]
    python scripts/freeze_training_db.py verify --dest /ruta/absoluta
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config.settings import PROJECT_ROOT
from src.evaluation.dataset_freeze import (
    DEFAULT_LOCK_WAIT_SECONDS,
    FreezeIncomplete,
    FreezeRejected,
    FreezeResult,
    freeze,
    verify,
)

EXIT_REJECTED = 2
EXIT_INCOMPLETE = 4


def _announce(result: FreezeResult) -> None:
    record = result.record
    print(f"congelado completo: {result.destination}", flush=True)
    print(f"db_sha256={record['db_sha256']} db_size_bytes={record['db_size_bytes']}", flush=True)
    print(f"frozen_at_utc={record['frozen_at_utc']} git_commit={record['git_commit']} "
          f"git_tree_clean={str(record['git_tree_clean']).lower()}", flush=True)
    print("La copia es local y no duradera. Esto no autoriza publicar, registrar ni entrenar.", flush=True)


def run_freeze(source: str, dest: str, lock_wait_seconds: float, repo_root: Path = PROJECT_ROOT) -> int:
    try:
        freeze(source, dest, lock_wait_seconds=lock_wait_seconds, repo_root=repo_root, announce=_announce)
    except FreezeIncomplete as exc:
        print(f"INCOMPLETO (código 4): {exc}", file=sys.stderr, flush=True)
        return EXIT_INCOMPLETE
    except FreezeRejected as exc:
        print(f"RECHAZADO (fail-closed; no se publicó ninguna copia): {exc}", file=sys.stderr, flush=True)
        return EXIT_REJECTED
    return 0


def run_verify(dest: str) -> int:
    try:
        record = verify(dest)
    except FreezeRejected as exc:
        print(f"NO VERIFICADO: {exc}", file=sys.stderr, flush=True)
        return EXIT_REJECTED
    print(f"copia y acta coherentes: db_sha256={record['db_sha256']} frozen_at_utc={record['frozen_at_utc']}")
    print("Comprueba consistencia: no acredita el éxito ni la durabilidad de la ejecución que las creó.")
    return 0


def main(argv: Optional[list] = None, repo_root: Path = PROJECT_ROOT) -> int:
    """`repo_root` solo lo inyectan las pruebas: no es un argumento de línea de órdenes."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    freeze_parser = sub.add_parser("freeze", help="congela una copia en un destino nuevo")
    freeze_parser.add_argument("--source", required=True, help="base SQLite de origen (se abre solo en mode=ro)")
    freeze_parser.add_argument("--dest", required=True, help="ruta absoluta de un directorio que no existe")
    freeze_parser.add_argument(
        "--lock-wait-seconds", type=float, default=DEFAULT_LOCK_WAIT_SECONDS,
        help="espera máxima por bloqueos del origen (por omisión %(default)s); NO es un límite total",
    )
    verify_parser = sub.add_parser("verify", help="verifica un destino sin escribir en él")
    verify_parser.add_argument("--dest", required=True, help="ruta absoluta del destino")
    args = parser.parse_args(argv)
    if args.command == "freeze":
        return run_freeze(args.source, args.dest, args.lock_wait_seconds, repo_root)
    return run_verify(args.dest)


if __name__ == "__main__":
    sys.exit(main())
