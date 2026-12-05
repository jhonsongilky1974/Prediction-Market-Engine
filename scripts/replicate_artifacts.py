"""Réplica verificada, auditoría y restauración de blobs (alcance PR-1b; lógica en `src/storage/replica.py`).

Uso manual. No lo ejecuta ningún LaunchAgent ni ningún flujo de entrenamiento, y no toca `data/`, el registro, el
libro ni los cargadores. **Una restauración correcta prueba el procedimiento y la integridad de los bytes; no
prueba que el medio de la réplica sea independiente del equipo (D11 sigue pendiente).**

    python scripts/replicate_artifacts.py replicate --keys-file CLAVES.txt --max-blob-bytes N \\
        [--primary-root RUTA] [--replica-root RUTA]
    python scripts/replicate_artifacts.py audit --manifest-key CLAVE --max-blob-bytes N \\
        [--replica-root RUTA] [--primary-root RUTA]
    python scripts/replicate_artifacts.py restore --manifest-key CLAVE --target-root RUTA --max-blob-bytes N \\
        [--replica-root RUTA]

Las raíces por omisión salen de `PME_ARTIFACT_STORE_ROOT` (origen) y `PME_ARTIFACT_REPLICA_ROOT` (réplica); el
destino de `restore` es siempre explícito. Las raíces deben existir (la herramienta no las crea), ser absolutas y
estar fuera del repositorio, y la réplica y el origen no pueden ser el mismo directorio ni estar anidados.
`--keys-file`: una clave de 64 hexadecimales por línea. **Guarda la clave del manifiesto fuera de la réplica** (por
ejemplo en Git): sin ella no se puede comprobar que la réplica esté completa.

Códigos de salida: 0 completado (`audit`: recuperable); 2 rechazado o NO recuperable, sin escribir lo que no se
indique; 4 interrumpido tras escribir parte de los blobs (la salida lista claves hechas y pendientes).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Mapping, Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.storage import replica as rp  # noqa: E402

EXIT_REJECTED = 2
EXIT_INCOMPLETE = 4

_NOT_INDEPENDENT = (
    "NO se verificó que el medio de la réplica sea independiente del equipo: esto no cierra D11."
)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("replicate", "audit", "restore"):
        command = sub.add_parser(name)
        command.add_argument("--max-blob-bytes", type=int, required=True)
        command.add_argument("--replica-root", type=Path, default=None)
        if name != "restore":
            command.add_argument("--primary-root", type=Path, default=None)
        if name == "replicate":
            command.add_argument("--keys-file", type=Path, required=True)
        else:
            command.add_argument("--manifest-key", required=True)
        if name == "restore":
            command.add_argument("--target-root", type=Path, required=True)
    return parser


def _root(given: Optional[Path], env_name: str, environ: Optional[Mapping[str, str]]) -> Path:
    return Path(given) if given is not None else Path(rp.resolve_root_from_environment(env_name, environ))


def _print_report(report: rp.AuditReport) -> None:
    print(f"manifiesto: {report.manifest_status}")
    for entry in report.entries:
        extra = "" if entry.primary is None else f" origen={entry.primary}"
        print(f"  {entry.key[:16]}… tamaño={entry.size} réplica={entry.replica}{extra}")
    print("RECUPERABLE desde la réplica" if report.recoverable else "NO RECUPERABLE desde la réplica")
    print(_NOT_INDEPENDENT)


def main(argv: Optional[Sequence[str]] = None, environ: Optional[Mapping[str, str]] = None) -> int:
    args = _parser().parse_args(argv)
    try:
        replica_root = _root(args.replica_root, rp.REPLICA_ROOT_ENV_VAR, environ)
        if args.command == "restore":
            target_root = Path(args.target_root)
            rp.assert_disjoint_roots(replica_root, target_root)
            reader = rp.open_local_store(replica_root, max_blob_bytes=args.max_blob_bytes).reader()
            target = rp.open_local_store(target_root, max_blob_bytes=args.max_blob_bytes)
            result = rp.restore(reader, args.manifest_key, target)
            print(f"RESTAURADO: {result.restored} blobs, {result.total_bytes} bytes; releídos y verificados en el destino.")
            print(_NOT_INDEPENDENT)
            return 0
        if args.command == "audit":
            primary = None
            if args.primary_root is not None:
                rp.assert_disjoint_roots(args.primary_root, replica_root)
                primary = rp.open_local_store(args.primary_root, max_blob_bytes=args.max_blob_bytes).reader()
            reader = rp.open_local_store(replica_root, max_blob_bytes=args.max_blob_bytes).reader()
            report = rp.audit(reader, args.manifest_key, primary=primary)
            _print_report(report)
            return 0 if report.recoverable else EXIT_REJECTED
        primary_root = _root(args.primary_root, rp.PRIMARY_ROOT_ENV_VAR, environ)
        rp.assert_disjoint_roots(primary_root, replica_root)
        keys = rp.read_keys_file(args.keys_file)
        primary = rp.open_local_store(primary_root, max_blob_bytes=args.max_blob_bytes).reader()
        replica = rp.open_local_store(replica_root, max_blob_bytes=args.max_blob_bytes)
        if rp.same_filesystem(primary_root, replica_root):
            print("AVISO: origen y réplica están en el mismo dispositivo: no son medios distintos.", file=sys.stderr)
        result = rp.replicate(primary, replica, keys)
    except rp.ReplicaIncompleteError as exc:
        print(f"INCOMPLETO (código 4): {exc}", file=sys.stderr)
        print(f"hechas: {len(exc.done)}; pendientes: {len(exc.pending)}", file=sys.stderr)
        for key in exc.pending:
            print(f"  pendiente {key}", file=sys.stderr)
        return EXIT_INCOMPLETE
    except rp.ReplicaNotRecoverableError as exc:
        print(f"RECHAZADO: {exc}", file=sys.stderr)
        _print_report(exc.report)
        return EXIT_REJECTED
    except rp.ArtifactStoreError as exc:
        print(f"RECHAZADO (fail-closed): {type(exc).__name__}: {exc}", file=sys.stderr)
        return EXIT_REJECTED
    print(
        f"REPLICADO: {result.entries} blobs ({result.newly_copied} nuevos, {result.already_present} ya presentes), "
        f"{result.total_bytes} bytes."
    )
    print(f"manifest_key={result.manifest_key}")
    print("Guarda esta clave FUERA de la réplica (por ejemplo en Git): sin ella no se detecta una réplica incompleta.")
    print(_NOT_INDEPENDENT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
