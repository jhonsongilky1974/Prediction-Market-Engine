"""PR-5: resolución de manifiestos de instantánea por clave desde el almacén (`ARTIFACT_STORAGE_DECISION.md` §8.1).

Todo vive en `tmp_path` con datos sintéticos: almacenes temporales (o lectores falsos inyectados), libros y repositorios
git temporales y artefactos FALSOS. No toca el almacén ni el libro reales, no registra ningún `SNAPSHOT_FROZEN` real y no
entrena nada. La rama por ruta (comportamiento heredado) la cubren, sin modificarlos, los tests de gobernanza existentes."""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Dict, Optional

import pytest

import scripts.evaluate_tennis_calibrator as script
import tests.unit.calibration_governance_factories as factories
from src.evaluation import snapshot_resolution as sr
from src.evaluation.calibration_governance import (
    GovernanceError,
    LedgerIntegrityError,
    LedgerManifestResolver,
    ManifestError,
    ManifestUnverifiedError,
    SafeLoadRequiredError,
    build_snapshot_manifest,
    describe_unverified,
    load_registered_manifest,
    manifest_bytes,
    read_ledger,
    register_entry,
    sha256_hex,
    snapshot_reference,
    verify_against_base,
    verify_registered_files,
)
from src.evaluation.snapshot_resolution import (
    MAX_SNAPSHOT_MANIFEST_BYTES,
    StoreManifestResolver,
    build_resolver,
    open_manifest_reader_from_environment,
    parse_snapshot_manifest_blob,
)
from src.storage.artifact_store import (
    ArtifactIntegrityError,
    ArtifactNotFoundError,
    ArtifactReader,
    InvalidArtifactKeyError,
    StoreConfigurationError,
)
from src.storage.local_filesystem_store import ARTIFACT_STORE_ROOT_ENV_VAR, LocalFilesystemStore
from tests.unit.calibration_governance_factories import (
    T_RECORDED,
    T_SNAPSHOT,
    build_db_attempt,
    fake_base,
    git_accept,
    git_init,
    make_manifest,
    make_repo,
    sign_prereg,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
EVALUATED_AT = "2026-06-04T00:00:00+00:00"
# Mensaje exacto del rechazo de unos bytes cuyo SHA-256 no es la clave. Más específico que «SHA-256», que también
# aparece en el fallo posterior «el SHA-256 de la copia de la base no coincide con el manifiesto».
KEY_SHA256_MISMATCH = "el SHA-256 de los bytes recibidos no coincide con la clave solicitada"


# ---------------------------------------------------------------------
# Ayudantes
# ---------------------------------------------------------------------


class FakeReader(ArtifactReader):
    """Lector inyectado: devuelve bytes (o lanza) sin tocar ningún almacén. Registra cada clave pedida."""

    def __init__(self, blobs: Optional[Dict[str, object]] = None, default: Optional[BaseException] = None) -> None:
        self.blobs = dict(blobs or {})
        self.default = default
        self.requested = []

    def get(self, key: str) -> bytes:
        self.requested.append(key)
        if key in self.blobs:
            value = self.blobs[key]
            if isinstance(value, BaseException):
                raise value
            return value  # type: ignore[return-value]
        if self.default is not None:
            raise self.default
        raise ArtifactNotFoundError("no existe")

    def exists(self, key: str) -> bool:
        return key in self.blobs

    def verify(self, key: str) -> None:
        self.get(key)


class SequencedReader(ArtifactReader):
    """Lector inyectado que responde a la lectura n-ésima con `responses[n]` (la última se repite). Registra cada
    clave pedida, para comprobar cuántas veces y con qué clave se consultó el almacén."""

    def __init__(self, *responses: object) -> None:
        self.responses = list(responses)
        self.requested = []

    def get(self, key: str) -> bytes:
        self.requested.append(key)
        value = self.responses[min(len(self.requested), len(self.responses)) - 1]
        if isinstance(value, BaseException):
            raise value
        return value  # type: ignore[return-value]

    def exists(self, key: str) -> bool:
        return True

    def verify(self, key: str) -> None:
        self.get(key)


def manifest_of_size(target: int) -> dict:
    """Manifiesto VÁLIDO cuyo `manifest_bytes()` mide exactamente `target` bytes (ids alargados + sufijo del preregistro)."""

    def build(n: int, extra: int, prereg: str) -> dict:
        ids = [f"ev_{i:06d}" for i in range(n)]
        ids[-1] += "x" * extra
        a, b = int(n * 0.6), int(n * 0.8)
        return build_snapshot_manifest(
            prereg_id=prereg, db_sha256=factories.h("db"), cutoff_utc=factories.CUTOFF, train_event_ids=ids[:a],
            validation_event_ids=ids[a:b], test_event_ids=ids[b:], base_model_version="tennis_baseline_logreg_v1_x",
            base_artifact_sha256=factories.h("a"), base_metadata_sha256=factories.h("m"), base_trained_at=factories.T_TRAINED,
        )

    n = 1
    while len(manifest_bytes(build(n, 0, "prereg_001"))) < target - 200:
        n += 50
    n -= 50
    while len(manifest_bytes(build(n, 0, "prereg_001"))) < target:
        n += 1
    n -= 1
    diff = target - len(manifest_bytes(build(n, 0, "prereg_001")))
    manifest = build(n, diff // 2, "prereg_001" + ("x" if diff % 2 else ""))
    assert len(manifest_bytes(manifest)) == target
    return manifest


def blob_and_key(manifest: Optional[dict] = None):
    manifest = manifest or make_manifest()
    data = manifest_bytes(manifest)
    return manifest, data, sha256_hex(data)


def frozen_payload(manifest: dict, key: str, attempt_id: str = "attempt_001", **overrides) -> dict:
    payload = {
        "attempt_id": attempt_id, "snapshot_id": manifest["snapshot_id"], "prereg_id": manifest["prereg_id"],
        "manifest_key": key, "manifest_sha256": key, "db_sha256": manifest["db_sha256"], "cutoff_utc": manifest["cutoff_utc"],
    }
    payload.update(overrides)
    return payload


class KeyWorld:
    """Repositorio temporal con preregistro firmado y un manifiesto servido por un lector falso."""

    def __init__(self, tmp_path: Path) -> None:
        self.root = make_repo(tmp_path)
        self.ledger = self.root / "governance" / "calibration" / "ledger.jsonl"
        self.manifest, self.data, self.key = blob_and_key()
        self.reader = FakeReader({self.key: self.data})
        self.resolver = build_resolver(self.root, self.reader)
        sign_prereg(self.ledger, self.root)

    def freeze(self, resolver=None, **overrides):
        return register_entry(
            self.ledger, "SNAPSHOT_FROZEN", frozen_payload(self.manifest, self.key, **overrides), T_SNAPSHOT, self.root,
            resolver=self.resolver if resolver is None else resolver,
        )


@pytest.fixture
def kw(tmp_path) -> KeyWorld:
    return KeyWorld(tmp_path)


def real_store(tmp_path: Path, name: str = "store_root") -> LocalFilesystemStore:
    root = tmp_path / name
    root.mkdir()
    os.chmod(root, 0o700)
    return LocalFilesystemStore(root, max_blob_bytes=MAX_SNAPSHOT_MANIFEST_BYTES)


# ---------------------------------------------------------------------
# Lectura estricta del blob (modo clave)
# ---------------------------------------------------------------------


def test_a_valid_blob_is_parsed_and_returned():
    manifest, data, key = blob_and_key()
    assert parse_snapshot_manifest_blob(data, manifest_key=key) == manifest


def test_the_size_limit_is_inclusive_and_checked_before_parsing():
    assert MAX_SNAPSHOT_MANIFEST_BYTES == 262_144
    exact, data, key = blob_and_key(manifest_of_size(MAX_SNAPSHOT_MANIFEST_BYTES))
    assert len(data) == MAX_SNAPSHOT_MANIFEST_BYTES
    assert parse_snapshot_manifest_blob(data, manifest_key=key) == exact
    _, over, over_key = blob_and_key(manifest_of_size(MAX_SNAPSHOT_MANIFEST_BYTES + 1))
    assert len(over) == MAX_SNAPSHOT_MANIFEST_BYTES + 1
    with pytest.raises(ManifestError, match="supera el máximo"):
        parse_snapshot_manifest_blob(over, manifest_key=over_key)  # hash correcto y manifiesto válido: solo falla el tamaño


def test_an_oversized_blob_is_rejected_before_hashing_or_parsing():
    junk = b"x" * (MAX_SNAPSHOT_MANIFEST_BYTES + 1)
    with pytest.raises(ManifestError, match="supera el máximo"):  # no llega a comparar el hash (que tampoco coincide)
        parse_snapshot_manifest_blob(junk, manifest_key="0" * 64)
    with pytest.raises(ManifestError, match="SHA-256"):  # justo en el límite sí pasa el tamaño y falla después
        parse_snapshot_manifest_blob(b"x" * MAX_SNAPSHOT_MANIFEST_BYTES, manifest_key="0" * 64)


@pytest.mark.parametrize("wrap", [bytearray, memoryview, lambda b: b.decode("ascii"), lambda b: None, lambda b: [b]])
def test_only_exact_bytes_are_accepted_from_the_reader(wrap):
    _, data, key = blob_and_key()
    with pytest.raises(ManifestError, match="exactamente bytes"):
        parse_snapshot_manifest_blob(wrap(data), manifest_key=key)


def test_bytes_whose_sha256_is_not_the_requested_key_are_rejected():
    _, data, key = blob_and_key()
    with pytest.raises(ManifestError, match="SHA-256"):
        parse_snapshot_manifest_blob(data, manifest_key="f" * 64)
    with pytest.raises(ManifestError, match="SHA-256"):
        parse_snapshot_manifest_blob(data + b" ", manifest_key=key)


def test_a_valid_manifest_returned_by_the_reader_under_the_wrong_key_is_rejected():
    """Un lector (o un almacén) que devuelva OTRO manifiesto válido bajo la clave solicitada no engaña al resolutor."""
    wanted, _, wanted_key = blob_and_key(make_manifest(db_tag="wanted"))
    other, other_data, other_key = blob_and_key(make_manifest(db_tag="other"))
    assert wanted_key != other_key
    reader = FakeReader({wanted_key: other_data})  # blob válido y canónico, pero NO el que se pidió
    with pytest.raises(ManifestError, match="SHA-256"):
        StoreManifestResolver(reader).resolve_key(wanted_key)
    assert reader.requested == [wanted_key]


def test_non_ascii_bytes_are_rejected_even_with_a_matching_key():
    data = b'{"a": "\xc3\xa9"}\n'
    with pytest.raises(ManifestError, match="ASCII"):
        parse_snapshot_manifest_blob(data, manifest_key=sha256_hex(data))


@pytest.mark.parametrize("constant", ["NaN", "Infinity", "-Infinity"])
def test_nan_and_infinity_are_rejected_in_key_mode(constant):
    data = ('{"x": %s}\n' % constant).encode()
    with pytest.raises(ManifestError, match="constante JSON no admitida"):
        parse_snapshot_manifest_blob(data, manifest_key=sha256_hex(data))


def test_duplicate_json_keys_are_rejected_in_key_mode():
    manifest, _, _ = blob_and_key()
    data = manifest_bytes(manifest).replace(b'{\n', b'{\n  "snapshot_id": "otro",\n', 1)
    assert data.count(b'"snapshot_id"') == 2
    with pytest.raises(ManifestError, match="duplicada"):
        parse_snapshot_manifest_blob(data, manifest_key=sha256_hex(data))


@pytest.mark.parametrize(
    "data",
    [b"", b"   ", b"not json", b"[]", b"[1, 2]", b"null", b'"texto"', b"1", b"{", b"[" * 100_000 + b"]" * 100_000],
)
def test_unreadable_or_non_object_json_is_a_manifest_error(data):
    with pytest.raises(ManifestError):
        parse_snapshot_manifest_blob(data, manifest_key=sha256_hex(data))


def test_a_structurally_invalid_manifest_is_rejected():
    manifest = make_manifest()
    manifest["test_event_ids_sha256"] = "0" * 64  # hash interno alterado
    data = manifest_bytes(manifest)
    with pytest.raises(ManifestError):
        parse_snapshot_manifest_blob(data, manifest_key=sha256_hex(data))


@pytest.mark.parametrize(
    "encode",
    [
        lambda m: json.dumps(m, indent=4, sort_keys=True).encode() + b"\n",  # sangría distinta
        lambda m: json.dumps(m, sort_keys=True, separators=(",", ":")).encode() + b"\n",  # compacto
        lambda m: json.dumps(m, indent=2, sort_keys=True).encode(),  # sin salto de línea final
        lambda m: json.dumps(m, indent=2).encode() + b"\n",  # claves sin ordenar
        lambda m: manifest_bytes(m).replace(b"\n", b"\r\n"),
        lambda m: b" " + manifest_bytes(m),
    ],
)
def test_bytes_must_equal_manifest_bytes_of_the_validated_manifest(encode):
    manifest, canonical, _ = blob_and_key()
    data = encode(manifest)
    assert data != canonical
    with pytest.raises(ManifestError, match="byte por byte"):
        parse_snapshot_manifest_blob(data, manifest_key=sha256_hex(data))  # clave = hash de lo recibido: pasa el hash


# ---------------------------------------------------------------------
# StoreManifestResolver: tres fallos distintos
# ---------------------------------------------------------------------


def test_the_resolver_only_accepts_artifact_readers():
    with pytest.raises(TypeError):
        StoreManifestResolver(object())  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        StoreManifestResolver(None)  # type: ignore[arg-type]


def test_resolver_resolves_a_blob_from_a_real_temporary_store(tmp_path):
    manifest, data, key = blob_and_key()
    store = real_store(tmp_path)
    assert store.put(data) == key
    assert StoreManifestResolver(store.reader()).resolve_key(key) == manifest


def test_missing_and_corrupt_blobs_in_an_accessible_store_are_manifest_errors_not_unverified(tmp_path):
    _, data, key = blob_and_key()
    for exc in (ArtifactNotFoundError("falta"), ArtifactIntegrityError("hash distinto")):
        with pytest.raises(ManifestError) as info:
            StoreManifestResolver(FakeReader({key: exc})).resolve_key(key)
        assert not isinstance(info.value, ManifestUnverifiedError)
        assert key in str(info.value)
    store = real_store(tmp_path)
    store.put(data)
    blob = next(p for p in (tmp_path / "store_root").rglob("*") if p.is_file() and p.stat().st_size == len(data))
    os.chmod(blob, 0o644)
    blob.write_bytes(data[:-1] + b"X")  # corrupción real del blob
    with pytest.raises(ManifestError) as info:
        StoreManifestResolver(store.reader()).resolve_key(key)
    assert not isinstance(info.value, ManifestUnverifiedError)


def test_a_store_without_access_is_unverified_not_a_manifest_error():
    _, _, key = blob_and_key()
    reader = FakeReader({key: StoreConfigurationError("la raíz del almacén ya no está disponible")})
    with pytest.raises(ManifestUnverifiedError) as info:
        StoreManifestResolver(reader).resolve_key(key)
    assert not isinstance(info.value, ManifestError)
    assert "StoreConfigurationError" in info.value.reason


def test_unexpected_exceptions_from_the_reader_propagate_unchanged():
    _, _, key = blob_and_key()
    for exc in (RuntimeError("boom"), PermissionError("x"), InvalidArtifactKeyError("clave")):
        with pytest.raises(type(exc)):
            StoreManifestResolver(FakeReader({key: exc})).resolve_key(key)


def test_the_three_failures_are_distinct_exception_classes():
    assert not issubclass(ManifestUnverifiedError, ManifestError)
    assert not issubclass(ManifestUnverifiedError, LedgerIntegrityError)
    assert not issubclass(ManifestError, LedgerIntegrityError)
    assert issubclass(ManifestUnverifiedError, GovernanceError)


# ---------------------------------------------------------------------
# Referencia al manifiesto: exactamente uno de manifest_path / manifest_key
# ---------------------------------------------------------------------


def test_snapshot_reference_accepts_exactly_one_mode():
    assert snapshot_reference({"manifest_path": "governance/calibration/snapshots/x.json"}) == (
        "path", "governance/calibration/snapshots/x.json",
    )
    assert snapshot_reference({"manifest_key": "a" * 64}) == ("key", "a" * 64)
    with pytest.raises(ManifestError, match="ambos"):
        snapshot_reference({"manifest_path": "p", "manifest_key": "a" * 64})
    with pytest.raises(ManifestError, match="ninguno"):
        snapshot_reference({})


@pytest.mark.parametrize("bad", ["", "a" * 63, "a" * 65, "A" * 64, "g" * 64, " " + "a" * 63, 123, None, ["a" * 64]])
def test_a_malformed_manifest_key_is_rejected(bad):
    with pytest.raises(ManifestError):
        snapshot_reference({"manifest_key": bad})


def test_registration_rejects_both_or_neither_reference(kw):
    both = {**frozen_payload(kw.manifest, kw.key), "manifest_path": "governance/calibration/snapshots/x.json"}
    neither = {k: v for k, v in frozen_payload(kw.manifest, kw.key).items() if k != "manifest_key"}
    for payload in (both, neither):
        with pytest.raises(ManifestError):
            register_entry(kw.ledger, "SNAPSHOT_FROZEN", payload, T_SNAPSHOT, kw.root, resolver=kw.resolver)
    assert [e["type"] for e in read_ledger(kw.ledger)] == ["PREREG_SIGNED"]
    assert kw.reader.requested == []  # ni siquiera se consultó el almacén


def test_the_legacy_path_loader_refuses_key_entries_and_never_falls_back_to_a_path(kw):
    entry = {"payload": frozen_payload(kw.manifest, kw.key)}
    with pytest.raises(ManifestError, match="clave"):
        load_registered_manifest(kw.root, entry)


def test_key_mode_requires_manifest_sha256_equal_to_the_key(kw):
    for sha in (None, "0" * 64, kw.key.upper(), "x"):
        payload = frozen_payload(kw.manifest, kw.key)
        if sha is None:
            del payload["manifest_sha256"]
        else:
            payload["manifest_sha256"] = sha
        with pytest.raises(GovernanceError):
            register_entry(kw.ledger, "SNAPSHOT_FROZEN", payload, T_SNAPSHOT, kw.root, resolver=kw.resolver)
    assert len(read_ledger(kw.ledger)) == 1
    assert kw.reader.requested == []


# ---------------------------------------------------------------------
# Registro y verificación por clave en el libro
# ---------------------------------------------------------------------


def test_a_snapshot_frozen_by_key_registers_and_verifies(kw):
    entry = kw.freeze()
    assert entry["payload"]["manifest_key"] == kw.key and "manifest_path" not in entry["payload"]
    entries = read_ledger(kw.ledger)
    verify_registered_files(entries, kw.root, kw.resolver)
    assert kw.resolver.resolve(entries[-1]) == kw.manifest


def test_registration_by_key_without_store_access_is_unverified_and_writes_nothing(kw):
    before = kw.ledger.read_bytes()
    with pytest.raises(ManifestUnverifiedError) as info:
        kw.freeze(resolver=LedgerManifestResolver(kw.root))
    assert kw.ledger.read_bytes() == before
    assert info.value.unverified[0]["manifest_key"] == kw.key
    with pytest.raises(ManifestUnverifiedError):
        register_entry(kw.ledger, "SNAPSHOT_FROZEN", frozen_payload(kw.manifest, kw.key), T_SNAPSHOT, kw.root)  # sin resolutor
    assert kw.ledger.read_bytes() == before


def test_registration_with_a_missing_blob_is_a_manifest_error_and_writes_nothing(kw):
    before = kw.ledger.read_bytes()
    with pytest.raises(ManifestError) as info:
        kw.freeze(resolver=build_resolver(kw.root, FakeReader()))
    assert not isinstance(info.value, ManifestUnverifiedError)
    assert kw.ledger.read_bytes() == before


def test_registration_checks_the_entry_against_the_manifest_from_the_store(kw):
    for field, value in (("snapshot_id", "otro"), ("prereg_id", "prereg_999"), ("db_sha256", "0" * 64), ("cutoff_utc", "2026-01-01T00:00:00+00:00")):
        with pytest.raises(GovernanceError):
            kw.freeze(**{field: value})
    assert len(read_ledger(kw.ledger)) == 1


@pytest.mark.parametrize("case", ["wrong_bytes_under_the_key", "invalid_structure", "non_canonical_bytes"])
def test_registration_leaves_the_ledger_identical_when_the_blob_is_present_but_invalid(kw, case):
    """El blob existe y el almacén es accesible: cada caso llega al fallo de `parse_snapshot_manifest_blob` que cubre
    (SHA-256, validación del manifiesto, byte por byte), y el libro no cambia."""
    if case == "wrong_bytes_under_the_key":
        data, key = manifest_bytes(make_manifest(db_tag="otra")), kw.key
    elif case == "invalid_structure":
        bad = make_manifest()
        bad["test_event_ids_sha256"] = "0" * 64
        data = manifest_bytes(bad)
        key = sha256_hex(data)
    else:
        data = json.dumps(kw.manifest, indent=4, sort_keys=True).encode() + b"\n"
        key = sha256_hex(data)
    with pytest.raises(ManifestError) as direct:  # el fallo esperado, producido directamente por el análisis del blob
        parse_snapshot_manifest_blob(data, manifest_key=key)
    reader = FakeReader({key: data})
    before = kw.ledger.read_bytes()
    with pytest.raises(ManifestError) as info:
        register_entry(
            kw.ledger, "SNAPSHOT_FROZEN", frozen_payload(kw.manifest, key), T_SNAPSHOT, kw.root,
            resolver=build_resolver(kw.root, reader),
        )
    assert not isinstance(info.value, ManifestUnverifiedError)
    assert str(info.value) == str(direct.value)  # el mismo fallo, no otro anterior
    assert reader.requested == [key]  # se llegó al almacén
    assert kw.ledger.read_bytes() == before


def test_registration_leaves_the_ledger_identical_when_a_prior_manifest_is_inaccessible_in_the_novelty_check(kw):
    kw.freeze()  # attempt_001 por clave, con el almacén accesible
    register_entry(
        kw.ledger, "ATTEMPT_ABANDONED",
        {"attempt_id": "attempt_001", "reason": "prueba sintética", "author": "tester", "abandoned_at": "2026-02-02T00:00:00+00:00"},
        "2026-02-02T00:00:00+00:00", kw.root,
    )  # cierra el intento anterior: la comprobación de «intento abierto» no corta antes de llegar a los manifiestos previos
    second = make_manifest(400, cutoff="2026-02-15T00:00:00+00:00", db_tag="db2")  # superconjunto, corte y copia nuevos
    data2 = manifest_bytes(second)
    key2 = sha256_hex(data2)
    assert key2 != kw.key
    payload = frozen_payload(second, key2, attempt_id="attempt_002")
    recorded_at = "2026-02-03T00:00:00+00:00"
    prior_down = FakeReader({key2: data2, kw.key: StoreConfigurationError("la raíz del almacén ya no está disponible")})
    before = kw.ledger.read_bytes()
    with pytest.raises(ManifestUnverifiedError) as info:
        register_entry(
            kw.ledger, "SNAPSHOT_FROZEN", payload, recorded_at, kw.root, resolver=build_resolver(kw.root, prior_down)
        )
    # Primero el candidato (resuelto), después el manifiesto previo (inaccesible): se llegó al punto de fallo.
    assert prior_down.requested == [key2, kw.key]
    assert [(u["attempt_id"], u["manifest_key"]) for u in info.value.unverified] == [("attempt_001", kw.key)]
    assert kw.ledger.read_bytes() == before
    # Control: con el manifiesto previo accesible, el mismo registro prospera (el fallo era solo el acceso).
    healthy = FakeReader({key2: data2, kw.key: kw.data})
    entry = register_entry(kw.ledger, "SNAPSHOT_FROZEN", payload, recorded_at, kw.root, resolver=build_resolver(kw.root, healthy))
    assert healthy.requested == [key2, kw.key] and entry["payload"]["attempt_id"] == "attempt_002"


def test_registration_of_base_trained_leaves_the_ledger_identical_when_the_store_is_inaccessible(tmp_path):
    root = make_repo(tmp_path)
    ledger = root / "governance" / "calibration" / "ledger.jsonl"
    models_dir = tmp_path / "models"
    base = fake_base(models_dir)
    manifest = make_manifest(base=base)
    data = manifest_bytes(manifest)
    key = sha256_hex(data)
    sign_prereg(ledger, root)
    register_entry(
        ledger, "SNAPSHOT_FROZEN", frozen_payload(manifest, key), T_SNAPSHOT, root,
        resolver=build_resolver(root, FakeReader({key: data})),
    )
    payload = {
        "attempt_id": "attempt_001", "snapshot_id": manifest["snapshot_id"], "prereg_id": manifest["prereg_id"],
        "base_model_version": manifest["base_model_version"], "base_artifact_sha256": manifest["base_artifact_sha256"],
        "base_metadata_sha256": manifest["base_metadata_sha256"], "trained_at": manifest["base_trained_at"],
    }
    before = ledger.read_bytes()
    down = FakeReader({key: StoreConfigurationError("la raíz del almacén ya no está disponible")})
    for resolver in (build_resolver(root, down), None):  # almacén inaccesible, y sin acceso configurado
        with pytest.raises(ManifestUnverifiedError) as info:
            register_entry(ledger, "BASE_TRAINED", payload, T_RECORDED, root, models_dir, resolver=resolver)
        assert [u["manifest_key"] for u in info.value.unverified] == [key]
        assert ledger.read_bytes() == before
    assert down.requested == [key]  # el único acceso fue la resolución del SNAPSHOT_FROZEN dentro de BASE_TRAINED
    # Control: con el almacén accesible el mismo BASE_TRAINED se registra (artefactos, preregistro y fechas eran válidos).
    healthy = FakeReader({key: data})
    entry = register_entry(
        ledger, "BASE_TRAINED", payload, T_RECORDED, root, models_dir, resolver=build_resolver(root, healthy)
    )
    assert entry["type"] == "BASE_TRAINED" and healthy.requested == [key]


def test_there_is_no_fallback_between_modes(kw, tmp_path):
    # El mismo manifiesto existe como archivo del repositorio, pero la entrada por clave NO se resuelve por ruta.
    rel, sha = factories.write_manifest(kw.root, kw.manifest)
    assert sha == kw.key
    kw.freeze()
    entries = read_ledger(kw.ledger)
    with pytest.raises(ManifestUnverifiedError):
        verify_registered_files(entries, kw.root, LedgerManifestResolver(kw.root))
    # Y una entrada por ruta con el archivo ausente NO se resuelve en el almacén aunque el blob exista allí.
    missing = {"payload": {**frozen_payload(kw.manifest, kw.key), "manifest_path": "governance/calibration/snapshots/zzz.json"}}
    del missing["payload"]["manifest_key"]
    reader = FakeReader({kw.key: kw.data})
    with pytest.raises(ManifestError):
        build_resolver(kw.root, reader).resolve(missing)
    assert reader.requested == []


def test_unverified_entries_are_all_listed_and_a_path_failure_still_wins(kw):
    def entry(seq: int, attempt: str, key: str) -> dict:
        return {"seq": seq, "type": "SNAPSHOT_FROZEN", "payload": frozen_payload(kw.manifest, key, attempt_id=attempt)}

    other_key = "b" * 64
    entries = [entry(2, "attempt_001", kw.key), entry(5, "attempt_002", other_key)]
    with pytest.raises(ManifestUnverifiedError) as info:
        verify_registered_files(entries, kw.root, LedgerManifestResolver(kw.root))
    assert [(u["seq"], u["attempt_id"], u["manifest_key"]) for u in info.value.unverified] == [
        (2, "attempt_001", kw.key), (5, "attempt_002", other_key),
    ]
    assert info.value.ledger_verified is False
    assert "cadena" not in str(info.value)  # verify_registered_files no comprueba la cadena: no la afirma
    path_entry = {"seq": 9, "type": "SNAPSHOT_FROZEN", "payload": {
        **{k: v for k, v in frozen_payload(kw.manifest, kw.key).items() if k != "manifest_key"},
        "manifest_path": "governance/calibration/snapshots/missing.json",
    }}
    with pytest.raises(ManifestError) as info2:
        verify_registered_files(entries + [path_entry], kw.root, LedgerManifestResolver(kw.root))
    assert not isinstance(info2.value, ManifestUnverifiedError)


def test_describe_unverified_tolerates_malformed_entries():
    assert describe_unverified({}) == {"seq": None, "attempt_id": None, "manifest_key": None}
    assert describe_unverified({"seq": 3, "payload": "x"})["seq"] == 3


def test_unverified_error_message_only_claims_what_was_checked():
    base = ManifestUnverifiedError([{"seq": 4, "attempt_id": "a1", "manifest_key": "c" * 64}], reason="sin acceso")
    assert "seq=4 attempt_id=a1 manifest_key=" + "c" * 64 in str(base) and "SIN VERIFICAR" in str(base)
    assert "cadena" not in str(base) and base.ledger_verified is False
    checked = ManifestUnverifiedError(base.unverified, reason="sin acceso", ledger_verified=True)
    assert "cadena de hashes" in str(checked) and "prefijo" in str(checked)


# ---------------------------------------------------------------------
# verify_against_base: cadena y prefijo primero, luego manifiestos
# ---------------------------------------------------------------------


def accepted_key_world(tmp_path: Path) -> KeyWorld:
    world = KeyWorld(tmp_path)
    world.freeze()
    git_init(world.root)
    git_accept(world.root)
    return world


def test_verify_against_base_without_store_access_reports_unverified_after_verifying_chain_and_prefix(tmp_path):
    world = accepted_key_world(tmp_path)
    with pytest.raises(ManifestUnverifiedError) as info:
        verify_against_base(world.ledger, world.root, "main")
    assert info.value.ledger_verified is True
    assert "La cadena de hashes y el prefijo con la base sí se verificaron" in str(info.value)
    assert (info.value.unverified[0]["attempt_id"], info.value.unverified[0]["manifest_key"]) == ("attempt_001", world.key)
    result = verify_against_base(world.ledger, world.root, "main", resolver=world.resolver)
    assert result.total_entries == 2


def test_a_broken_chain_is_an_integrity_error_even_without_store_access(tmp_path):
    world = accepted_key_world(tmp_path)
    lines = world.ledger.read_text().splitlines()
    world.ledger.write_text(lines[0].replace("PREREG_SIGNED", "PREREG_SIGNEX") + "\n" + lines[1] + "\n")
    with pytest.raises(LedgerIntegrityError) as info:
        verify_against_base(world.ledger, world.root, "main")  # sin resolutor: no se llega a los manifiestos
    assert not isinstance(info.value, ManifestUnverifiedError)
    with pytest.raises(LedgerIntegrityError):
        verify_against_base(world.ledger, world.root, "main", resolver=world.resolver)


def test_a_different_prefix_is_an_integrity_error_even_without_store_access(tmp_path):
    world = accepted_key_world(tmp_path)
    world.ledger.write_bytes(world.ledger.read_bytes().splitlines(keepends=True)[0])  # trunca el libro propuesto
    with pytest.raises(LedgerIntegrityError):
        verify_against_base(world.ledger, world.root, "main")


def test_a_missing_blob_in_an_accessible_store_is_a_manifest_error_in_verify_against_base(tmp_path):
    world = accepted_key_world(tmp_path)
    with pytest.raises(ManifestError) as info:
        verify_against_base(world.ledger, world.root, "main", resolver=build_resolver(world.root, FakeReader()))
    assert not isinstance(info.value, ManifestUnverifiedError)


# ---------------------------------------------------------------------
# Lector desde el entorno
# ---------------------------------------------------------------------


def test_the_reader_from_the_environment_is_read_only_and_none_without_configuration(tmp_path, caplog):
    store = real_store(tmp_path)
    _, data, key = blob_and_key()
    store.put(data)
    reader = open_manifest_reader_from_environment({ARTIFACT_STORE_ROOT_ENV_VAR: str(tmp_path / "store_root")})
    assert isinstance(reader, ArtifactReader) and not hasattr(reader, "put")
    assert reader.get(key) == data
    with caplog.at_level(logging.WARNING):
        for environ in ({}, {ARTIFACT_STORE_ROOT_ENV_VAR: ""}, {ARTIFACT_STORE_ROOT_ENV_VAR: str(tmp_path / "no_existe")}):
            assert open_manifest_reader_from_environment(environ) is None
    assert str(tmp_path) not in caplog.text  # el log no revela rutas


def test_the_environment_reader_does_not_create_anything(tmp_path):
    before = sorted(p.name for p in tmp_path.iterdir())
    assert open_manifest_reader_from_environment({ARTIFACT_STORE_ROOT_ENV_VAR: str(tmp_path / "ausente")}) is None
    assert sorted(p.name for p in tmp_path.iterdir()) == before


def test_build_resolver_without_a_reader_leaves_key_entries_unverified(kw):
    kw.freeze()
    entry = read_ledger(kw.ledger)[-1]
    with pytest.raises(ManifestUnverifiedError):
        build_resolver(kw.root).resolve(entry)
    assert build_resolver(kw.root, kw.reader).resolve(entry) == kw.manifest


# ---------------------------------------------------------------------
# Script: --store-from-environment y código de salida 3
# ---------------------------------------------------------------------


def argv(cmd: str, world: KeyWorld, *extra: str):
    base = [cmd, "--ledger", str(world.ledger), "--repo-root", str(world.root)]
    if cmd in ("verify-ledger", "evaluate"):
        base += ["--base-ref", "main"]
    return base + list(extra)


def test_verify_ledger_exit_codes_by_failure_kind(tmp_path, monkeypatch, capsys):
    world = accepted_key_world(tmp_path)
    store = real_store(tmp_path)
    store.put(world.data)
    monkeypatch.setenv(ARTIFACT_STORE_ROOT_ENV_VAR, str(tmp_path / "store_root"))
    assert script.main(argv("verify-ledger", world, "--store-from-environment")) == 0
    assert "libro íntegro" in capsys.readouterr().out

    assert script.main(argv("verify-ledger", world)) == 3  # sin la opción: sin verificar, nunca por ruta
    err = capsys.readouterr().err
    assert "SIN VERIFICAR" in err and world.key in err and "attempt_001" in err and "sí se verificaron" in err

    monkeypatch.delenv(ARTIFACT_STORE_ROOT_ENV_VAR)
    assert script.main(argv("verify-ledger", world, "--store-from-environment")) == 3  # entorno sin configurar
    monkeypatch.setenv(ARTIFACT_STORE_ROOT_ENV_VAR, str(tmp_path / "no_existe"))
    assert script.main(argv("verify-ledger", world, "--store-from-environment")) == 3  # almacén inaccesible
    capsys.readouterr()

    empty = tmp_path / "empty_store"
    empty.mkdir()
    os.chmod(empty, 0o700)
    monkeypatch.setenv(ARTIFACT_STORE_ROOT_ENV_VAR, str(empty))
    assert script.main(argv("verify-ledger", world, "--store-from-environment")) == 2  # almacén accesible, blob ausente
    assert "SIN VERIFICAR" not in capsys.readouterr().err

    lines = world.ledger.read_text().splitlines()
    world.ledger.write_text(lines[0].replace("PREREG_SIGNED", "PREREG_SIGNEX") + "\n" + lines[1] + "\n")
    monkeypatch.setenv(ARTIFACT_STORE_ROOT_ENV_VAR, str(tmp_path / "store_root"))
    assert script.main(argv("verify-ledger", world, "--store-from-environment")) == 2  # cadena rota
    assert script.main(argv("verify-ledger", world)) == 2  # cadena rota gana aun sin acceso al almacén


def test_register_subcommand_by_key_uses_the_store_and_exit_code_3_writes_nothing(tmp_path, monkeypatch, capsys):
    world = KeyWorld(tmp_path)
    payload_file = tmp_path / "frozen.json"
    payload_file.write_text(json.dumps(frozen_payload(world.manifest, world.key)))
    before = world.ledger.read_bytes()
    common = ["register", "--ledger", str(world.ledger), "--repo-root", str(world.root), "--type", "SNAPSHOT_FROZEN",
              "--payload", str(payload_file), "--recorded-at", T_SNAPSHOT]
    assert script.main(common) == 3
    assert world.ledger.read_bytes() == before
    store = real_store(tmp_path)
    store.put(world.data)
    monkeypatch.setenv(ARTIFACT_STORE_ROOT_ENV_VAR, str(tmp_path / "store_root"))
    assert script.main(common + ["--store-from-environment"]) == 0
    assert read_ledger(world.ledger)[-1]["payload"]["manifest_key"] == world.key
    capsys.readouterr()


@pytest.fixture
def key_mode_attempts(monkeypatch):
    """Fábrica de intentos con el snapshot referenciado POR CLAVE (reutiliza `build_db_attempt` sin modificarla)."""
    state: dict = {}
    real_register = factories.register_entry

    def freeze_by_key(ledger, root, manifest, attempt_id="attempt_001", recorded_at=T_SNAPSHOT):
        data = manifest_bytes(manifest)
        state["data"], state["key"] = data, sha256_hex(data)
        state["reader"] = FakeReader({state["key"]: data})
        return real_register(
            ledger, "SNAPSHOT_FROZEN", frozen_payload(manifest, state["key"], attempt_id=attempt_id), recorded_at, root,
            resolver=build_resolver(root, state["reader"]),
        )

    def register_with_resolver(ledger, entry_type, payload, recorded_at, root, models_dir=None):
        return real_register(ledger, entry_type, payload, recorded_at, root, models_dir, resolver=build_resolver(root, state.get("reader")))

    monkeypatch.setattr(factories, "freeze_snapshot", freeze_by_key)
    monkeypatch.setattr(factories, "register_entry", register_with_resolver)
    return state


def evaluate_kwargs(w, **overrides):
    kwargs = dict(
        ledger=w.ledger, attempt_id="attempt_001", db_copy=w.db_copy, models_dir=w.models_dir,
        recorded_at=EVALUATED_AT, repo_root=w.root, base_ref="main",
    )
    kwargs.update(overrides)
    return kwargs


def test_evaluate_by_key_without_store_access_exits_3_and_writes_nothing(tmp_path, key_mode_attempts, capsys):
    w = build_db_attempt(tmp_path)
    before = w.ledger.read_bytes()
    assert script.run_evaluate(**evaluate_kwargs(w)) == 3
    assert w.ledger.read_bytes() == before
    assert "SIN VERIFICAR" in capsys.readouterr().err


def test_evaluate_by_key_with_store_access_reaches_a_verdict(tmp_path, key_mode_attempts):
    w = build_db_attempt(tmp_path)  # por defecto el calibrador deteriora: RECHAZADO
    resolver = build_resolver(w.root, key_mode_attempts["reader"])
    assert script.run_evaluate(**evaluate_kwargs(w, resolver=resolver)) == 0
    assert [e["type"] for e in read_ledger(w.ledger)][-2:] == ["PHASE1_VERDICT", "FINAL_VERDICT"]
    assert key_mode_attempts["key"] in {e["payload"].get("manifest_key") for e in read_ledger(w.ledger)}


def test_evaluate_by_key_fails_at_the_first_read_by_sha256_when_another_manifest_is_served_under_the_registered_key(
    tmp_path, key_mode_attempts, capsys
):
    """Otro manifiesto válido servido bajo la clave registrada falla en la PRIMERA lectura (la de `verify_against_base`)
    por SHA-256. No cubre la comparación con la copia de la base de datos: nunca se llega a ella."""
    w = build_db_attempt(tmp_path)
    key = key_mode_attempts["key"]
    reader = FakeReader({key: manifest_bytes(make_manifest(db_tag="otra"))})  # otro manifiesto bajo la clave registrada
    before = w.ledger.read_bytes()
    assert script.run_evaluate(**evaluate_kwargs(w, resolver=build_resolver(w.root, reader))) == 2
    assert w.ledger.read_bytes() == before
    assert reader.requested == [key]  # una sola lectura: no hubo segunda
    assert KEY_SHA256_MISMATCH in capsys.readouterr().err


def test_evaluate_by_key_rejects_a_second_read_that_returns_another_valid_manifest_under_the_same_key(
    tmp_path, key_mode_attempts, capsys
):
    """Primera lectura (verify_against_base): el blob correcto. Segunda (la de `run_evaluate`): otro manifiesto válido y
    canónico bajo la misma clave. La segunda lectura se verifica por su cuenta y se rechaza por SHA-256."""
    w = build_db_attempt(tmp_path)
    key, good = key_mode_attempts["key"], key_mode_attempts["data"]
    other = manifest_bytes(make_manifest(db_tag="otra"))
    assert other != good and sha256_hex(other) != key
    parse_snapshot_manifest_blob(other, manifest_key=sha256_hex(other))  # el segundo blob es válido por sí mismo
    reader = SequencedReader(good, other)
    before = w.ledger.read_bytes()
    assert script.run_evaluate(**evaluate_kwargs(w, resolver=build_resolver(w.root, reader))) == 2
    assert reader.requested == [key, key]  # la clave registrada se solicitó dos veces, y solo esa
    assert w.ledger.read_bytes() == before
    err = capsys.readouterr().err
    assert KEY_SHA256_MISMATCH in err and "SIN VERIFICAR" not in err  # el rechazo es el de la clave, no otro posterior


def test_eligible_stays_blocked_by_safe_load_required_in_key_mode(tmp_path, key_mode_attempts, capsys):
    w = build_db_attempt(tmp_path, raw_ece=0.08, calibrated_ece=0.05, raw_brier=0.20, calibrated_brier=0.19)
    resolver = build_resolver(w.root, key_mode_attempts["reader"])
    before = w.ledger.read_bytes()
    assert script.run_evaluate(**evaluate_kwargs(w, resolver=resolver)) == 2
    assert w.ledger.read_bytes() == before
    assert "deserializar" in capsys.readouterr().err
    assert issubclass(SafeLoadRequiredError, GovernanceError)


def test_path_mode_is_unchanged_without_a_resolver(tmp_path, capsys):
    w = build_db_attempt(tmp_path)  # referencia por ruta, sin resolutor ni almacén
    assert script.run_verify_ledger(w.ledger, w.root, "main") == 0
    assert script.run_evaluate(**evaluate_kwargs(w)) == 0
    assert script.main(["verify-ledger", "--ledger", str(w.ledger), "--repo-root", str(w.root), "--base-ref", "main"]) == 0
    capsys.readouterr()


# ---------------------------------------------------------------------
# Límites de importación
# ---------------------------------------------------------------------


def test_the_evaluator_modules_do_not_mention_package_loaders_or_the_package_format():
    for relative in (
        "scripts/evaluate_tennis_calibrator.py",
        "src/evaluation/calibration_governance.py",
        "src/evaluation/snapshot_resolution.py",
    ):
        text = (REPO_ROOT / relative).read_text(encoding="utf-8")
        for forbidden in ("package_loaders", "artifact_package", "safe_artifact", "model_registry_v2"):
            assert forbidden not in text, (relative, forbidden)


def test_only_the_resolution_module_touches_the_store_among_evaluator_sources():
    for relative in ("scripts/evaluate_tennis_calibrator.py", "src/evaluation/calibration_governance.py"):
        text = (REPO_ROOT / relative).read_text(encoding="utf-8")
        assert "artifact_store" not in text and "local_filesystem_store" not in text and "LocalFilesystemStore" not in text
    assert sr.__file__ and Path(sr.__file__).resolve() == (REPO_ROOT / "src" / "evaluation" / "snapshot_resolution.py").resolve()
