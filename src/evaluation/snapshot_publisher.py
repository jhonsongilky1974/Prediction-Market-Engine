"""Publicador del manifiesto de instantánea (PR-6b; contrato en `ARTIFACT_STORAGE_DECISION.md` §8.2).

Por omisión es una SIMULACIÓN: verifica, construye e informa, sin escribir en el almacén. Solo `publish=True` escribe.
El contenido del manifiesto sale del recibo base y de lo reconstruido desde la copia congelada: no admite por
argumento hashes, listas, versiones ni fechas. `attempt_id` se usa únicamente en la carga propuesta de
`SNAPSHOT_FROZEN`, que se ENTREGA pero NO se registra: el libro no se toca. Preparar la carga no garantiza que
`register_entry` (paso 5) la acepte.

Este módulo es el único de PR-6b que importa el almacén local (el resto de `src`, `scripts` y `config` no lo hace; la
prueba de aislamiento lo exime por ruta exacta). El almacén local no es duradero ni lo publica nadie más.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from src.evaluation.calibration_governance import (
    GovernanceError,
    build_snapshot_manifest,
    manifest_bytes,
    parse_utc,
    sha256_hex,
    verify_artifact_sidecar,
    verify_prereg_precedes_training,
)
from src.evaluation.committed_files import LEDGER_RELPATH
from src.evaluation.snapshot_resolution import MAX_SNAPSHOT_MANIFEST_BYTES, parse_snapshot_manifest_blob
from src.evaluation.training_run_receipt import (
    _EXPECTED,
    BASE_RECEIPT_NAME,
    EXIT_INCOMPLETE,
    EXIT_REJECTED,
    LOCK_NAME,
    CutoffViolation,
    RunRejected,
    _open_history,
    _prepare,
    _recheck_after_use,
    apply_cutoff,
    partition_summary,
    read_receipt_file,
    reconstruct,
)
from src.models.tennis_baseline import DEFAULT_TRAIN_FRACTION, DEFAULT_VALIDATION_FRACTION

_SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
_TIME_FORMAT = "%Y-%m-%dT%H:%M:%S.%fZ"
_ENVIRONMENT_FIELDS = ("python_version", "scikit_learn_version", "numpy_version", "joblib_version")


class PublicationIncomplete(GovernanceError):
    """El manifiesto ya se escribió en el almacén y una comprobación posterior falló. Código 4."""


def _instant(text: str) -> datetime:
    return datetime.strptime(text, _TIME_FORMAT).replace(tzinfo=timezone.utc)


def _open_store(store_root: Any):
    """Almacén de escritura: `store_root` si se inyecta (pruebas) o `PME_ARTIFACT_STORE_ROOT`."""
    from src.storage.artifact_store import StoreConfigurationError
    from src.storage.local_filesystem_store import LocalFilesystemStore

    try:
        if store_root is not None:
            return LocalFilesystemStore(store_root, max_blob_bytes=MAX_SNAPSHOT_MANIFEST_BYTES)
        return LocalFilesystemStore.from_environment(max_blob_bytes=MAX_SNAPSHOT_MANIFEST_BYTES)
    except StoreConfigurationError as exc:
        raise RunRejected(f"el almacén no está disponible o no es válido ({type(exc).__name__}: {exc})") from exc


def build_manifest_from_receipt(receipt: Dict[str, Any], receipt_sha256: str, partitions: Dict[str, Any]) -> Dict[str, Any]:
    """Manifiesto construido SOLO con el recibo base y lo reconstruido."""
    environment = {name: receipt[name] for name in _ENVIRONMENT_FIELDS}
    environment["run_receipt_sha256"] = receipt_sha256
    return build_snapshot_manifest(
        prereg_id=receipt["prereg_id"], db_sha256=receipt["db_sha256"], cutoff_utc=receipt["cutoff_utc"],
        train_event_ids=partitions["train"], validation_event_ids=partitions["validation"],
        test_event_ids=partitions["test"], base_model_version=receipt["model_version"],
        base_artifact_sha256=receipt["artifact_sha256"], base_metadata_sha256=receipt["metadata_sha256"],
        base_trained_at=receipt["trained_at"], environment=environment,
    )


def snapshot_frozen_payload(manifest: Dict[str, Any], attempt_id: str, manifest_sha256: str) -> Dict[str, Any]:
    """Carga propuesta de `SNAPSHOT_FROZEN`: `manifest_key` igual a `manifest_sha256`. NO se registra."""
    return {
        "attempt_id": attempt_id, "snapshot_id": manifest["snapshot_id"], "prereg_id": manifest["prereg_id"],
        "manifest_key": manifest_sha256, "manifest_sha256": manifest_sha256, "db_sha256": manifest["db_sha256"],
        "cutoff_utc": manifest["cutoff_utc"],
    }


def run_publisher(
    *, repo_root: Any, live_db_path: Any, db_path: Any, freeze_record: Any, ledger: Any, attempt_dir: Any,
    prereg_id: Any, attempt_id: Any, publish: bool = False, store_root: Any = None,
) -> Tuple[int, Optional[Dict[str, Any]]]:
    """Los doce pasos del contrato. Devuelve `(código, carga propuesta de SNAPSHOT_FROZEN)`: código 0, 2 (rechazado:
    nada se publicó) o 4 (el manifiesto pudo quedar en el almacén y falló una comprobación posterior); la carga solo
    existe con código 0."""
    try:
        if type(attempt_id) is not str or _SAFE_ID.fullmatch(attempt_id) is None:
            raise RunRejected("--attempt-id no es un identificador seguro")
        prepared = _prepare(  # pasos 1, 3 y 4 (parte): archivos comprometidos, copia y árbol limpio
            repo_root=repo_root, live_db_path=live_db_path, db_path=db_path, freeze_record=freeze_record,
            cutoff_utc=None, prereg_id=prereg_id, ledger=ledger, attempt_dir=attempt_dir,
        )
        if (prepared.attempt.path / LOCK_NAME).exists():
            raise RunRejected("el directorio de intento está bloqueado: hay una ejecución en curso")
        receipt, receipt_sha = read_receipt_file(prepared.attempt.receipts / BASE_RECEIPT_NAME)  # paso 2
        if receipt["role"] != "base":
            raise RunRejected("el recibo no es el de la ejecución base")
        for key, expected in (
            ("freeze_record_sha256", prepared.freeze_record_sha256), ("db_sha256", prepared.acta["db_sha256"]),
            ("prereg_id", prepared.prereg_id),
        ):
            if receipt[key] != expected:
                raise RunRejected(f"el recibo base discrepa de la copia o del preregistro en {key}")
        apply_cutoff(prepared, receipt["cutoff_utc"])
        if prepared.cutoff_text != receipt["cutoff_utc"]:
            raise RunRejected("cutoff_utc del recibo no está en forma canónica")
        # paso 4: el mismo C y los mismos archivos de gobierno que usó la ejecución
        if receipt["git_commit"] != prepared.commit:
            raise RunRejected("HEAD no es el git_commit del recibo base")
        if receipt["ledger_sha256"] != prepared.committed.sha256_of(LEDGER_RELPATH):
            raise RunRejected("el libro no es el del recibo base (ledger_sha256)")
        if receipt["prereg_sha256"] != prepared.prereg_sha256:
            raise RunRejected("el documento de preregistro no es el del recibo base (prereg_sha256)")
        # pasos 5 y 6: artefacto y sidecar por SHA-256 (sin deserializar) y coherencia con el recibo
        version = receipt["model_version"]
        sidecar = verify_artifact_sidecar(
            prepared.attempt.models, version, receipt["metadata_sha256"], receipt["artifact_sha256"]
        )
        if sidecar.get("model_version") != version:
            raise RunRejected("el sidecar declara otra model_version que el recibo")
        if sidecar.get("file_path") != str(prepared.attempt.models / f"{version}.joblib"):
            raise RunRejected("el file_path del sidecar no apunta al archivo de models/")
        if "trained_at" not in sidecar or parse_utc(sidecar["trained_at"], "trained_at") != _instant(receipt["trained_at"]):
            raise RunRejected("trained_at del sidecar y del recibo no son el mismo instante")
        if sidecar.get("validation_fraction") != receipt["validation_fraction"]:
            raise RunRejected("la fracción de validación del sidecar no coincide con el recibo")
        if receipt["train_fraction"] != DEFAULT_TRAIN_FRACTION or receipt["validation_fraction"] != DEFAULT_VALIDATION_FRACTION:
            raise RunRejected("el recibo declara fracciones no estándar")
        for key, name in (("train_event_ids", "train"), ("validation_event_ids", "validation"), ("test_event_ids", "test")):
            ids = sorted(sidecar.get(key) or [])
            if partition_summary({name: ids}, (name,))[name] != receipt["partitions"][name]:
                raise RunRejected(f"la partición {name} del sidecar no coincide con el recibo")
        # paso 7: reconstruir desde la copia, aplicar el corte (aborta, no filtra) y exigir los cuatro hashes
        history = _open_history(prepared)
        reconstruction = reconstruct(
            history, prepared.cutoff, train_fraction=DEFAULT_TRAIN_FRACTION, validation_fraction=DEFAULT_VALIDATION_FRACTION
        )
        if reconstruction.partitions is None or partition_summary(reconstruction.partitions) != receipt["partitions"]:
            raise RunRejected("las particiones reconstruidas no coinciden con los cuatro hashes del recibo")
        if dict(reconstruction.report.later_non_participating) != receipt["later_non_participating"]:
            raise RunRejected("los recuentos de filas posteriores no participantes difieren del recibo")
        # paso 8: preregistro contra el `trained_at` real, sin escribir en el libro
        verify_prereg_precedes_training(prepared.entries, prepared.prereg_id, receipt["trained_at"])
        # paso 9
        if not (
            _instant(prepared.acta["frozen_at_utc"]) <= _instant(receipt["started_at_utc"])
            <= _instant(receipt["trained_at"]) <= _instant(receipt["finished_at_utc"])
        ):
            raise RunRejected("se exige frozen_at_utc <= started_at_utc <= trained_at <= finished_at_utc")
        # paso 10
        manifest = build_manifest_from_receipt(receipt, receipt_sha, reconstruction.partitions)
        data = manifest_bytes(manifest)
        if len(data) > MAX_SNAPSHOT_MANIFEST_BYTES:
            raise RunRejected(f"manifiesto de {len(data)} bytes: supera el máximo de {MAX_SNAPSHOT_MANIFEST_BYTES}")
        manifest_sha = sha256_hex(data)
        parse_snapshot_manifest_blob(data, manifest_key=manifest_sha)
        # paso 11 (antes de escribir): copia y archivos comprometidos siguen iguales
        _recheck_after_use(prepared)
        store = _open_store(store_root) if publish else None
    except (RunRejected, CutoffViolation, *_EXPECTED) as exc:
        print(f"RECHAZADO (fail-closed; nada se publicó): {exc}", file=sys.stderr, flush=True)
        return EXIT_REJECTED, None

    payload = snapshot_frozen_payload(manifest, attempt_id, manifest_sha)
    if store is not None:
        try:
            key = store.put(data)
            if key != manifest_sha:
                raise PublicationIncomplete("la clave devuelta por el almacén no es el SHA-256 de los bytes")
            if store.reader().get(key) != data:
                raise PublicationIncomplete("la relectura del almacén no devuelve los bytes publicados")
        except Exception as exc:  # noqa: BLE001 -- tras `put`, cualquier fallo se informa como incompleto
            print(
                f"INCOMPLETO (código 4): el manifiesto pudo quedar en el almacén ({type(exc).__name__}: {exc}); "
                "no registres SNAPSHOT_FROZEN hasta verificarlo", file=sys.stderr, flush=True,
            )
            return EXIT_INCOMPLETE, None
        print(f"PUBLICADO en el almacén: manifest_key={key}", flush=True)
    else:
        print("SIMULACIÓN: se verificó y se construyó el manifiesto; no se escribió nada en el almacén.", flush=True)
    print(f"manifest_sha256={manifest_sha} bytes={len(data)} snapshot_id={manifest['snapshot_id']}", flush=True)
    print("Carga PROPUESTA de SNAPSHOT_FROZEN (NO registrada; el libro no se tocó):", flush=True)
    print(json.dumps(payload, indent=2, sort_keys=True), flush=True)
    print("Registrarla exige `register_entry` (paso 5), que puede rechazarla. Esto no autoriza entrenar ni operar.", flush=True)
    return 0, payload


def publish_snapshot_manifest(**kwargs: Any) -> int:
    """Como `run_publisher`, devolviendo solo el código de salida."""
    return run_publisher(**kwargs)[0]
