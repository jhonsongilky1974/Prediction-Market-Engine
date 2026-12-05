# Gobernanza de la evaluación del calibrador de tenis

Contrato versionado que fija, **antes de entrenar**, cómo se decide si un calibrador
puede proponerse para promoción. Implementación: `src/evaluation/calibration_verdict.py`,
`src/evaluation/calibration_governance.py`, `src/evaluation/candidate_registry.py` y
`scripts/evaluate_tennis_calibrator.py`. Este directorio **no** contiene artefactos ni blobs
(ni `.joblib`, ni copias de la base de datos): solo texto estructurado y hashes.

> Este mecanismo no entrena, no promueve y no cablea nada. No modifica
> `config/model_registry.json`. El Tramo 5A sigue BLOQUEADO.

> **Sustitución normativa.** Este contrato sustituye, para toda evaluación de calibradores de
> tenis posterior a su incorporación a `main`, el criterio de aceptación de
> `CALIBRATION_SPEC.md` §6 (`calibrated_ece_oof <= raw_ece_oof` o "diferencia marginal"), y amplía
> su §2: la partición de test del modelo base, que §2 no utilizaba, se consulta exactamente una
> vez, solo como veto y solo tras `ELEGIBLE_PRELIMINAR`. En caso de conflicto prevalece este
> documento. Diferencias respecto de §6: un empate, o una diferencia dentro de τ = 1e-4, es
> `INCONCLUSO` y no cumple; ni el ECE ni el Brier pueden empeorar más que τ; al menos una de las
> dos métricas debe mejorar más que τ; "marginal" queda definido como τ = 1e-4 y solo para el no
> deterioro. `scripts/run_e2e.py` (líneas 48-55) sigue sin cablear el calibrador: este documento
> no lo cablea ni lo autoriza.

## Cuatro estados que NO son lo mismo

| Estado | Significado |
|---|---|
| **Cumple el mínimo operativo** | Precondición de datos (`n ≥ 30`, métricas válidas). No es un veredicto ni evidencia de nada. |
| **ELEGIBLE** | El candidato PUEDE PROPONERSE para promoción: no deteriora ninguna métrica y mejora más que τ al menos una, y el test no lo veta. **No demuestra mejora estadística.** No autoriza ni ejecuta la promoción. |
| **Demuestra mejora estadística** | No está definido ni es alcanzable con el repositorio actual (no hay método, intervalos ni umbral). |
| **PROMOVIDO** | Solo por autorización humana explícita, plasmada como entradas `ALLOWED` con hashes en `config/model_registry.json` mediante un PR revisable. |

## Veredicto (τ = 1e-4, ECE y Brier; menor es mejor)

```
delta_ECE   = raw_ECE   - calibrated_ECE
delta_Brier = raw_Brier - calibrated_Brier
```

**Fase 1: partición de validación** (validación cruzada fuera de muestra, agrupada por evento)

| Resultado | Condición (en este orden) |
|---|---|
| `ERROR` | métricas ausentes, NaN, infinitas o fuera de [0, 1]; conteo inválido |
| `INCONCLUSO` | entrenamiento sin completar (`INSUFFICIENT_HISTORY`, `MODEL_NOT_TRAINED`), o `n_validation < 30` |
| `RECHAZADO` | cualquier `delta < -τ` (deterioro) |
| `INCONCLUSO` | ambos `|delta| ≤ τ` (efecto nulo) |
| `ELEGIBLE_PRELIMINAR` | ningún `delta < -τ` y al menos uno `> τ` |

**Fase 2: veto del test.** Solo para un `ELEGIBLE_PRELIMINAR`; en cualquier otro caso el test
**no se lee**. El test nunca rescata ni eleva: solo puede mantener o degradar.

| Resultado | Condición |
|---|---|
| `ERROR` | datos o métricas del test inválidos |
| `INCONCLUSO` | `n_test < 30` |
| `RECHAZADO` | cualquier `delta_test < -τ` |
| `ELEGIBLE` | en otro caso |

El modelo base ya consultó el test una vez (su `candidate_status`); el veto es la segunda y
última lectura. Ambas quedan registradas; el test no se usa para ajustar nada.

## Libro append-only (`ledger.jsonl`)

Una línea JSON canónica por entrada: `seq`, `prev_sha256`, `type`, `recorded_at` (UTC),
`payload`, `entry_sha256`. Cada línea encadena el hash de la anterior (génesis `0×64`). La cadena
detecta ediciones, borrados, reordenamientos y truncamientos a mitad de línea de entradas
anteriores, salvo que quien escriba el archivo recalcule todos los hashes posteriores. Por eso la
integridad del final del libro se ancla fuera de él (véase "Ancla del libro"); sin ese ancla, el
libro por sí solo no impide truncar sus últimas entradas. Tipos:
`PREREG_SIGNED`, `SNAPSHOT_FROZEN`, `BASE_TRAINED`, `CALIBRATOR_TRAINED`, `PHASE1_VERDICT`,
`TEST_READ`, `TEST_RESULT`, `FINAL_VERDICT` y `ATTEMPT_ABANDONED`. Los cuatro que van entre
`PHASE1_VERDICT` y `FINAL_VERDICT` solo los emite el evaluador. No hay API pública para añadir
entradas sin pasar por `register_entry` (que valida cada tipo) o por `evaluate_attempt`.

**Toda entrada del libro y todo preregistro firmado se incorpora mediante PR revisable; nunca
directamente a `main`.** Todos los intentos quedan publicados; un `ELEGIBLE` no borra un
`INCONCLUSO` o `RECHAZADO` anterior.

### Ancla del libro

La cadena de hashes **por sí sola no detecta** que se trunque el final del libro ni que se
reescriba la cadena completa con hashes nuevos y válidos. El ancla principal y obligatoria es
el **historial de Git en `main`/`origin/main`**: `verify-ledger` compara el libro propuesto con
el libro aceptado en la base. El contenido ya aceptado debe coincidir **byte a byte** con el
inicio del libro propuesto y solo pueden **añadirse** entradas; además se validan la cadena de
la base, la de la propuesta y la integridad de los preregistros y manifiestos registrados.
`evaluate` solo opera si el preregistro, el snapshot, el modelo base y el calibrador del
intento **ya están aceptados en `main`** (dentro del prefijo de la base) y `verify-ledger`
valida cadena y prefijo. Si no hay base verificable, referencia en `main` o preregistro
previamente aceptado, **falla cerrado**. Solo se aceptan `main` y `origin/main` como base.

Referencia secundaria: cada cierre en `CONTINUITY.md` registra el `seq` y el `entry_sha256` de
la última entrada aceptada. Es evidencia de cierre y de revisión; **no es un ancla
criptográfica independiente** y no protege frente a quien pueda reescribir `main`.

### Qué garantiza el código y qué depende de Git, branch protection y revisión

| Garantías técnicas (las impone el código y las comprueban las pruebas) | Garantías que dependen de Git, branch protection y revisión de PR |
|---|---|
| Cadena de hashes válida; archivos registrados (preregistro, manifiesto) sin alterar | Que `main` no se reescriba (force-push, historial) y que exija PR revisado |
| El libro propuesto extiende el aceptado byte a byte (si la base de `main` es auténtica) | Que quien revisa el PR compruebe que no se hizo otra lectura del test fuera del flujo |
| Un intento abierto debe cerrarse (`FINAL_VERDICT` o `ATTEMPT_ABANDONED`) antes de otro | Que ningún preregistro o entrada llegue a `main` sin revisión humana |
| El test se lee como máximo una vez y nunca eleva un veredicto | Que el firmante sea quien dice ser (firma Git verificada preferible) |
| SHA-256 de manifiesto, artefactos y sidecars coincide con lo registrado | Que no se sustituya el entorno de ejecución del evaluador |

El hash prueba **identidad de bytes**; el ancla prueba **prefijo aceptado**. Ninguno prueba
calidad estadística. Quien controle `main` puede reescribirlo todo: ese riesgo no lo elimina
este diseño.

### Intentos abandonados (`ATTEMPT_ABANDONED`)

Estado terminal explícito alternativo a `FINAL_VERDICT`: exige `reason`, `author`,
`abandoned_at` y el `attempt_id` del intento existente; **no lleva métricas** (cualquier otra
clave se rechaza) y **nunca puede convertirse en `ELEGIBLE`**: un intento abandonado no se
evalúa ni lee el test. Un intento abierto debe terminar en `FINAL_VERDICT` o `ATTEMPT_ABANDONED`
antes de registrar otro snapshot (de cualquier preregistro). Abandonar un intento ya cerrado se
rechaza.

## Preregistro

`preregistrations/<prereg_id>.md` (ver `preregistration_template.md`): parámetros, fórmula,
fecha, `git_commit_base` (40 caracteres), autor y SHA-256 del documento. Se firma **antes de
cualquier entrenamiento**: el libro rechaza un `BASE_TRAINED` cuyo `trained_at` no sea posterior
a la firma (el preregistro no tiene `trained_at`: la coherencia que se exige es de **orden**; el
mismo `trained_at` debe coincidir en el manifiesto, `BASE_TRAINED` y el sidecar del artefacto). SHA-256, commit base, autor y fecha son obligatorios; una firma Git verificada es
preferible; GPG no es obligatorio.

## Snapshot y eventos nuevos

`snapshots/<snapshot_id>.json`: `db_sha256` de la copia congelada, `cutoff_utc`, `event_id`
etiquetados y de train/validation/test (ordenados, sin duplicados, particiones disjuntas, con
su SHA-256), y el modelo base (versión, `base_trained_at` y SHA-256 del `.joblib` y del metadato).

Un intento posterior exige un snapshot genuinamente nuevo: corte posterior, copia distinta,
superconjunto de los eventos previos, **≥ 30 eventos nuevos en validación y ≥ 150 nuevos en
total**. "Nuevo" = no figuró en el conjunto etiquetado de ningún snapshot anterior, en ningún
papel; los eventos reutilizados no cuentan. Si no se cumple, no se permite repetir.

### Referencia al manifiesto: por ruta o por clave

Una entrada `SNAPSHOT_FROZEN` referencia su manifiesto con **exactamente uno** de `manifest_path`
(heredado: archivo del repositorio) o `manifest_key` (SHA-256 del blob en el almacén de artefactos).
Ambos o ninguno es un error. Una referencia por clave se resuelve **solo en el almacén** y una por
ruta **solo en el repositorio**: si falla, no se recurre al otro modo. En modo clave,
`manifest_sha256` es obligatorio y debe ser igual a `manifest_key`.

El blob se lee con `--store-from-environment` (almacén local de solo lectura de
`PME_ARTIFACT_STORE_ROOT`; no escribe en él) y se exige, por este orden: tamaño ≤ 262144 bytes
(inclusive), comprobado **antes** de analizar; que el SHA-256 de los bytes recibidos sea la clave;
ASCII; análisis estricto (sin claves JSON duplicadas, `NaN` ni `Infinity`); manifiesto válido; y que
los bytes coincidan byte por byte con `manifest_bytes()`. Estas exigencias solo rigen en modo clave.

Tres fallos distintos: **cadena rota** (`LedgerIntegrityError`, código 2); **blob ausente, corrupto
o inválido** en un almacén accesible (`ManifestError`, código 2); y **sin verificar** por falta de
acceso al almacén (`ManifestUnverifiedError`, código 3: lista las entradas por `seq`, `attempt_id` y
`manifest_key`, y solo afirma que la cadena y el prefijo con la base se verificaron si esas
comprobaciones se ejecutaron y pasaron). Un resultado «sin verificar» no es una verificación
completa ni se escribe nada en el libro.

Esto no desbloquea `ELEGIBLE` (sigue exigiendo una carga segura separada), no cambia las
comprobaciones de `BASE_TRAINED`/`CALIBRATOR_TRAINED` y su fusión no autoriza registrar ningún
`SNAPSHOT_FROZEN` real.

## Congelar y verificar una copia de la base (PR-6a)

Contrato: `ARTIFACT_STORAGE_DECISION.md` §8.2. Uso manual, nunca desde un LaunchAgent:

```bash
python scripts/freeze_training_db.py freeze --source ORIGEN --dest /ruta/absoluta/nueva
```

```bash
python scripts/freeze_training_db.py verify --dest /ruta/absoluta
```

- **Congelar datos reales exige una autorización aparte.** Esta herramienta no entrena, no publica en
  el almacén, no registra nada en el libro y no desbloquea `ELEGIBLE` ni el Tramo 5A.
- **El destino** no debe existir, su directorio padre sí, debe estar fuera del repositorio y es
  **privado y de uso exclusivo** mientras dura `freeze`. Queda con `frozen.db` (0444, un enlace) y
  `freeze_record.json`, y nada más: no lo abras con un explorador que cree archivos (`.DS_Store` hace
  fallar `verify`).
- **El origen** se abre solo en `mode=ro`. En WAL, SQLite puede crear o modificar su `-shm`. Un diario
  pendiente de recuperar o un WAL sin `-wal` hacen fallar la herramienta, que no los recupera.
- `--lock-wait-seconds` (60 por omisión) acota **solo la espera por bloqueos**. No hay límite total; en
  modo `delete` los escritores esperan mientras dura la copia.

| Código | `freeze` | `verify` |
|---|---|---|
| 0 | Congelado completo | Copia y acta coherentes |
| 2 | Rechazado, sin copia publicada | Cualquier incumplimiento |
| 4 | Fallo posterior a publicar la copia que `freeze` logra reportar | No aplica |

**Si no recibes un código 0 de `freeze`, no uses ese destino en el flujo gobernado, aunque `verify`
devuelva 0.** Da igual que devolviera 2 o 4, que se propagara una excepción o una interrupción, o que
no te llegara ningún código. Repite en un destino nuevo y usa la copia de una ejecución cuyo código 0
hayas recibido. `verify` no puede saber con qué código terminó la ejecución original.

El código 4 corresponde a los fallos posteriores a publicar la copia que `freeze` logra reportar. Una
interrupción antes de publicarla se propaga sin código garantizado; una que la herramienta ya no
capture, o una terminación no capturable (`SIGKILL`, `SIGTERM`, corte de energía), no garantiza
limpieza, estado final ni código, y puede dejar el acta presente.

La herramienta solo retira lo que ella creó: lo que no pueda confirmar como propio se conserva y se
informa. La excepción son `frozen.db-journal`, `-wal` y `-shm`, que crea SQLite: se retiran por nombre
solo dentro de su propio directorio temporal. Estas comprobaciones no son atómicas y no protegen
frente a otro proceso que escriba en el destino. No borra copias publicadas ni genera actas para una
copia huérfana. Retirar un destino es
una acción manual. **La copia es privada y local: no es almacenamiento duradero** (D1 parcial, D11
pendiente), y `fsync` no cambia eso.

## Entrenamiento gobernado, recibo y publicador del manifiesto (PR-6b)

Contrato: `ARTIFACT_STORAGE_DECISION.md` §8.2. Uso manual y sobre una copia verificada por PR-6a; nunca sobre
`data/engine.db` ni sus respaldos, y nunca desde un LaunchAgent. **Esto no autoriza entrenar con datos reales,
publicar en el almacén real ni registrar `SNAPSHOT_FROZEN`; `ELEGIBLE` y el Tramo 5A siguen bloqueados.**

Orden de los pasos (cada uno puede rechazarse; ninguno se salta):

1. `freeze_training_db.py freeze` (PR-6a) y `verify`, con código 0.
2. `train_tennis_model.py --governed ...` con la copia, el acta, `--cutoff-utc`, `--prereg-id`, el libro
   (`governance/calibration/ledger.jsonl`) y `--attempt-dir` (fuera del repositorio, existente). Escribe en
   `<attempt-dir>/models/` y publica `<attempt-dir>/receipts/base_run_receipt.json` como último efecto.
3. `publish_snapshot_manifest.py ...` (simulación por omisión; `--publish` escribe en el almacén de
   `PME_ARTIFACT_STORE_ROOT`). Construye el manifiesto solo desde el recibo y lo reconstruido, y **propone** la carga de
   `SNAPSHOT_FROZEN`; no la registra.
4. Registro de `SNAPSHOT_FROZEN` y `BASE_TRAINED` con `register_entry` (pasos 5 y 6, a mano).
5. `train_tennis_calibrator.py --governed ... --candidate-registry governance/calibration/candidates/<archivo>`
   y `CALIBRATOR_TRAINED` (pasos 8 y 9), antes de la evaluación (paso 10).

```bash
python scripts/train_tennis_model.py --governed --db-path COPIA/frozen.db --freeze-record COPIA/freeze_record.json \
    --cutoff-utc 2026-01-31T00:00:00Z --prereg-id ID --ledger governance/calibration/ledger.jsonl --attempt-dir /ruta/intento
```

```bash
python scripts/publish_snapshot_manifest.py --db-path COPIA/frozen.db --freeze-record COPIA/freeze_record.json \
    --attempt-dir /ruta/intento --ledger governance/calibration/ledger.jsonl --prereg-id ID --attempt-id ID_INTENTO
```

- **Sin `--governed`**, `--db-path` solo abre la base en lectura y no produce recibo; el publicador rechaza esa salida.
  Sin `--db-path` el comportamiento de los scripts no cambia.
- **Solo lectura**: `ReadOnlyHistoryRepository` abre con `mode=ro`, no ejecuta el esquema ni crea nada y rechaza WAL y
  archivos auxiliares antes de abrir. El SHA-256 de la copia se verifica antes de abrir y tras la última lectura.
- **Corte (`--cutoff-utc`)**: UTC explícito, sin fracciones, no posterior a `frozen_at_utc`. Cualquier fila candidata con
  una marca temporal ambigua o posterior al corte aborta la ejecución; no se filtra nada. **No certifica** el contenido de
  `features_json` ni de `normalized_record_json`.
- **Archivos comprometidos**: libro, preregistro y registro candidato deben estar en el commit `HEAD` fijado al empezar,
  con los mismos bytes en disco y sin coincidir con reglas de exclusión. Acredita un commit LOCAL; no que `main` lo
  aceptara. El `git_commit` de un recibo puede no estar en `main` aunque las cuatro entradas sí lo estén (límite conocido).
- **Recibo**: JSON canónico, sin rutas ni métricas, **sin firma**: no prueba por sí solo el entrenamiento.
- **El publicador exige el mismo commit `C`** que el recibo base (`HEAD == git_commit`): se ejecuta antes de comprometer
  entradas posteriores del libro, o tras volver a ese commit.
- **Fallos**: precondición incumplida → código 2 sin escribir; `INSUFFICIENT_HISTORY` → código 0 sin artefactos ni
  recibo; fallo tras escribir y antes del recibo → los archivos de esa ejecución pasan a `invalid/<run_id>/` (código 2);
  si no se pueden mover todos → código 4 con la lista; fallo tras `put` en el almacén → código 4 (verifica antes de
  registrar). **Sin código 0 no uses esa salida.**

## Test: una sola lectura

`read_held_out_once` es el único acceso: exige un `ELEGIBLE_PRELIMINAR`, rechaza una segunda
lectura del mismo modelo base, escribe `TEST_READ` en el libro **antes** de calcular y
`TEST_RESULT` después. Si el proceso se interrumpe, la lectura queda consumida (no se repite).
Límite honesto: nada impide calcular métricas de test con otro código fuera de este flujo; la
revisión del PR debe comprobar que no ocurrió.

## Manifiesto exacto, sidecar estructurado y `trained_at`

`evaluate_attempt` queda atado al **manifiesto exacto** registrado y aceptado en `main`: el
SHA-256 de sus bytes canónicos debe ser el `manifest_sha256` de `SNAPSHOT_FROZEN`. Para
registrar o verificar `BASE_TRAINED`/`CALIBRATOR_TRAINED` se exige un `models_dir` explícito
(`--models-dir`) y se comprueban el SHA-256 del artefacto y del sidecar `.metadata.json`, la
versión, las métricas del calibrador y que `trained_at` sea **el mismo instante** en el
manifiesto, el libro y el sidecar. No se usa el `mtime` del sistema de archivos. Cualquier
ausencia o discrepancia es `ERROR` o falla cerrado.

## Deserialización de joblib/pickle: no se hace

Un SHA-256 confirma que los bytes son idénticos; **no demuestra seguridad, procedencia,
calidad ni validez estadística**: deserializar un `.joblib`/pickle ejecuta código. El
evaluador **no deserializa** joblib/pickle y no se improvisó un deserializador restringido:
si la evaluación lo necesitara (el veto del test de un `ELEGIBLE_PRELIMINAR`), se detiene con
`SafeLoadRequiredError`, sin escribir nada en el libro. Hará falta un mecanismo de carga
segura **auditado y separado**, más almacenamiento duradero. El entrenamiento y la evaluación
reales siguen **BLOQUEADOS**.

**Deuda registrada, separada de este PR:** los cargadores de producción heredados de los PR #7
y PR #8 (`load_latest_tennis_artifact`, `load_latest_tennis_calibrator`) comparten esa misma
exposición (hash verificado contra el registro, pero se deserializa). No se modificaron aquí.

## Registro candidato aislado

Para calibrar un modelo base aún no promovido sin tocar `config/model_registry.json`:
`candidates/<id>.json` con clave **`candidate_models`** (no `models`) y estado
`CANDIDATE_EVALUATION`. Declara exactamente un modelo base con sus SHA-256, verificados contra
los archivos y contra el libro. Si se copiara a `config/`, el cargador de producción lo
rechazaría todo (falta `models`). Se pasa con `scripts/train_tennis_calibrator.py
--candidate-registry`; sin la opción, el script usa el registro real.

## Fuera de alcance

Almacenamiento duradero de blobs, promoción y cableado. El entrenamiento con datos reales permanece
BLOQUEADO hasta que exista almacenamiento duradero y verificable para datasets congelados,
modelos y demás blobs, y hasta una autorización aparte (PR-6b solo habilita el flujo gobernado
sobre copias; no lo ejecuta con datos reales).
