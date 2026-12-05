# Réplica verificada, auditoría y restauración de blobs — manual y límites

**Alcance:** lo que `ARTIFACT_STORAGE_DECISION.md` §8 llama **PR-1b** («Réplica verificada del almacén y auditoría
por re-hash», D18). Se entregó bajo la petición «PR-7»: el contrato asigna a PR-7 otra cosa (que los entrenadores
publiquen artefactos y metadatos), y PR-7 sigue detenido por los puntos de §9 (D11, D15, D1, obligatoriedad del modo
gobernado, circularidad de hashes y metadatos de inferencia). Este documento no modifica el contrato.

> **Una restauración correcta prueba el PROCEDIMIENTO y la integridad de los bytes. No prueba que el medio de la
> réplica sea independiente del equipo y, por sí sola, no cierra D11.** El código no puede demostrarlo.

## Qué hay

| Pieza | Función |
|---|---|
| `src/storage/replica.py` | `replicate`, `audit`, `restore` sobre las interfaces `ArtifactReader` y `ArtifactStore` (sin rutas, sin deserializar). |
| `scripts/replicate_artifacts.py` | Línea de órdenes manual: `replicate`, `audit`, `restore`. Nada la invoca automáticamente. |
| `tests/unit/test_artifact_replica.py` | 40 pruebas sintéticas con tres raíces temporales. |

Reutiliza `LocalFilesystemStore` (PR-1) para el origen, la réplica y el destino: escritura única atómica, sin
sobrescribir, hash verificado en cada lectura y raíz fuera del repositorio. No toca `data/`, el registro, el libro,
los cargadores, los entrenadores ni umbrales.

## Cómo funciona

1. **`replicate`** relee y verifica en el origen cada clave pedida; si alguna falta o está corrupta, **no escribe
   nada**. Copia cada blob (la réplica vuelve a verificarlo) y publica **al final** un *manifiesto de réplica*: JSON
   canónico con claves y tamaños, sin fechas (el mismo conjunto da la misma clave). Imprime `manifest_key`.
2. **Guarda `manifest_key` fuera de la réplica** (por ejemplo en Git). Es lo único que permite detectar que falta
   algo, incluido el propio manifiesto.
3. **`audit`** (solo lectura) relee el manifiesto y cada blob: `OK`, `MISSING`, `CORRUPT` o `UNAVAILABLE`. Solo es
   *recuperable* si el manifiesto es válido y **todas** las claves están y verifican. Con `--primary-root` compara
   además el origen.
4. **`restore`** exige una auditoría recuperable; si no, **no escribe nada** en el destino. Copia, relee del destino
   y compara los bytes. Una interrupción deja solo blobs válidos y sale con código 4, listando hechos y pendientes.

Códigos de salida: `0` completado (`audit`: recuperable); `2` rechazado o no recuperable; `4` interrumpido tras escribir
parte de los blobs.

## Repetir la prueba sintética

Pruebas automáticas (sin datos reales; el fixture comprueba que nada abre `data/`):

```bash
.venv/bin/python -m pytest tests/unit/test_artifact_replica.py -q
```

Demostración manual con carpetas temporales y blobs inventados:

```bash
D=$(mktemp -d) && mkdir $D/principal $D/replica $D/restaurado
.venv/bin/python - "$D" <<'PY'
import sys
from src.storage.local_filesystem_store import LocalFilesystemStore
d = sys.argv[1]
s = LocalFilesystemStore(d + "/principal", max_blob_bytes=4096)
open(d + "/claves.txt", "w").write("".join(s.put(f"artefacto {i}".encode()) + "\n" for i in range(3)))
PY
.venv/bin/python scripts/replicate_artifacts.py replicate --keys-file $D/claves.txt --max-blob-bytes 4096 \
    --primary-root $D/principal --replica-root $D/replica          # imprime manifest_key=...
mv $D/principal $D/perdido                                          # el almacén principal queda fuera de alcance
.venv/bin/python scripts/replicate_artifacts.py restore --manifest-key CLAVE --target-root $D/restaurado \
    --max-blob-bytes 4096 --replica-root $D/replica
```

Para ver el rechazo, cambia un byte de cualquier archivo bajo `$D/replica/sha256/` y ejecuta `audit`: sale con 2 y
marca la clave como `CORRUPT`.

## Qué quedó demostrado y qué no

| Demostrado en pruebas sintéticas | Depende de verificar un medio realmente independiente |
|---|---|
| Guardar, perder el almacén principal, restaurar y obtener los mismos bytes (incluido un artefacto B1 que sigue cargando). | Que la réplica sobreviva a la pérdida del equipo, del disco, de la cuenta o de un desastre local. |
| Una réplica con un blob ausente, truncado, alterado, con bytes añadidos, sustituido por un enlace o un directorio **no** se declara recuperable, y `restore` no escribe en el destino. | Que la réplica esté en un dispositivo y un lugar distintos del origen (la herramienta solo **avisa** si comparten dispositivo). |
| Manifiesto ausente, corrupto, con hash correcto pero esquema inválido (14 variantes), con un tamaño distinto o con clave equivocada: no recuperable. | Que quien guarda la réplica no sea quien puede alterarla (§6.3: compromiso de un respaldo). |
| Origen ausente o corrupto al replicar: no se escribe nada. Interrupciones a mitad: sin manifiesto o con código 4. | Rotación, retención y limpieza (D10) y la frecuencia con que se replica. |
| Raíces iguales, alias o anidadas rechazadas por identidad física; el código nunca declara el medio independiente. | **Qué claves proteger**: el almacén no tiene listado y la clausura de un paquete de modelo no se calcula aquí. |

## Decisión pendiente: D11 (qué medio independiente)

No se eligió ningún medio, proveedor ni credencial. Dos opciones concretas:

- **Opción A — volumen externo cifrado en un dispositivo físico distinto**, propiedad del titular, montado solo al
  replicar y guardado fuera del equipo. No requiere proveedor ni credenciales, el código ya lo soporta (la raíz de la
  réplica es el punto de montaje) y separa D11 de D1/D23. Límite: protege del fallo del disco o del equipo, no de un
  desastre que alcance también al volumen.
- **Opción B — almacenamiento remoto privado de un tercero.** Mayor independencia física, pero es el backend remoto de
  D1/D23: exige elegir proveedor, cuenta y credenciales, y su implementación (PR-B) aún no está autorizada.

**Recomendación: A ahora**, y B más adelante como segunda copia cuando se decidan D1 y D23.

### Cómo se cerraría D11 con la opción A (lo hace el propietario, no el código)

1. Replicar al volumen con `replicate` y guardar `manifest_key` en Git.
2. Desmontar el volumen, reiniciar o apartar el almacén principal, volver a montar y ejecutar `audit` y `restore` en un
   destino nuevo, con `--primary-root` apartado.
3. Comprobar que el dispositivo del volumen es distinto del del origen (`replicate` no avisa) y repetirlo
   periódicamente. Solo entonces se puede afirmar que existe un respaldo verificado; D11 se decide por escrito en
   `ARTIFACT_STORAGE_DECISION.md`.

## Límites

- El manifiesto no está firmado: quien controle la réplica y la clave guardada puede sustituir ambas.
- No se examinan blobs de la réplica que no figuren en el manifiesto.
- Solo POSIX (hereda la restricción del almacén local); verificado en macOS con APFS y Python 3.9.
- Esto no desbloquea `ELEGIBLE`, el entrenamiento real ni el Tramo 5A, ni publica artefactos reales.
