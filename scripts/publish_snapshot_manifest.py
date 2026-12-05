#!/usr/bin/env python3
"""Verifica una ejecución base gobernada y construye (y, con `--publish`, publica) el manifiesto de instantánea
(PR-6b; contrato en `ARTIFACT_STORAGE_DECISION.md` §8.2 y procedimiento en `governance/calibration/README.md`).

Por omisión es una SIMULACIÓN: verifica, construye e informa, sin escribir en el almacén. Solo `--publish` escribe,
en el almacén local que indique `PME_ARTIFACT_STORE_ROOT` (nunca en el repositorio). El manifiesto sale del recibo
base y de lo reconstruido desde la copia congelada: no admite por argumento hashes, listas, versiones ni fechas.
`--attempt-id` se usa únicamente en la carga propuesta de `SNAPSHOT_FROZEN`, que se ENTREGA pero NO se registra: este
script no escribe en el libro, no entrena y no desbloquea nada.

Exige el árbol de Git limpio, el libro (`--ledger`, exactamente `governance/calibration/ledger.jsonl`) y el documento
de preregistro comprometidos en el commit del recibo, y una copia congelada completa (PR-6a).

Códigos de salida: 0 completado; 2 rechazado (nada se publicó); 4 el manifiesto pudo quedar en el almacén y falló una
comprobación posterior (no registres `SNAPSHOT_FROZEN` hasta verificarlo).

Uso (manual, nunca desde un LaunchAgent):
    source .venv/bin/activate
    python scripts/publish_snapshot_manifest.py --db-path COPIA/frozen.db --freeze-record COPIA/freeze_record.json \\
        --attempt-dir /ruta/intento --ledger governance/calibration/ledger.jsonl --prereg-id ID --attempt-id ATTEMPT [--publish]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config.settings import DB_PATH, PROJECT_ROOT
from src.evaluation.snapshot_publisher import publish_snapshot_manifest


def main(
    argv: Optional[Sequence[str]] = None, repo_root: Path = PROJECT_ROOT, live_db_path: Path = DB_PATH,
    store_root: Optional[Path] = None,
) -> int:
    """`repo_root`, `live_db_path` y `store_root` solo los inyectan las pruebas: no son argumentos de línea de órdenes."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db-path", type=Path, required=True)
    parser.add_argument("--freeze-record", type=Path, required=True)
    parser.add_argument("--attempt-dir", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--prereg-id", required=True)
    parser.add_argument("--attempt-id", required=True)
    parser.add_argument("--publish", action="store_true", help="escribe en el almacén (por omisión, simulación)")
    args = parser.parse_args(argv)
    return publish_snapshot_manifest(
        repo_root=repo_root, live_db_path=live_db_path, db_path=args.db_path, freeze_record=args.freeze_record,
        ledger=args.ledger, attempt_dir=args.attempt_dir, prereg_id=args.prereg_id, attempt_id=args.attempt_id,
        publish=args.publish, store_root=store_root,
    )


if __name__ == "__main__":
    sys.exit(main())
