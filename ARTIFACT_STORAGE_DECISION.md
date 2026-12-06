# Decisión: gobernanza del almacenamiento de artefactos de modelo (PR-0)

**Estado: REGISTRO DE DECISIONES, SOLO DOCUMENTAL (2026-10-05).** Decidido por el propietario del
proyecto en el chat de la sesión. Este documento fija qué está decidido, qué se delega para su auditoría
en PR-1 y qué sigue pendiente. **No implementa nada**: no hay código, pruebas, configuración, scripts, datos
ni artefactos en este PR (ver §10).

Contexto vinculante: `CONTINUITY.md` §0.42 (gobernanza y ancla del libro), §0.43 (cierre del PR #10) y §0.44
(cierre del PR #11, formato JSON de solo datos). El formato y su verificación existen
(`SAFE_ARTIFACT_FORMAT_SPEC.md`) pero **no están cableados a producción**. El entrenamiento y el Tramo 5A
permanecen **BLOQUEADOS**.

---

## 1. Hechos comprobados

Verificados sobre `main` en `33044819f0a885a58964983aec36362084eb3415` el 2026-10-05. Los números de línea
son los de esa fecha y pueden desplazarse.

1. **No existe ningún modelo `ALLOWED`.** `config/model_registry.json` solo declara dos entradas `INVALID`
   (el modelo base de tenis con fuga temporal y su calibrador Platt). Sus cuatro archivos siguen en
   `data/models/` solo como evidencia. Qué hacer con estos dos artefactos `INVALID` y cómo se migra desde
   joblib/pickle sigue pendiente (D14).
2. **Escritura de artefactos sin atomicidad y con versión al segundo.** `joblib.dump` y `write_text` escriben
   directamente al destino final (`src/models/tennis_baseline.py:881-882`,
   `src/calibration/tennis_calibrator_training.py:228-229`, `src/models/mlb_baseline.py:426-427`). La versión
   usa el timestamp con resolución de un segundo (`{now:%Y%m%dT%H%M%SZ}`); dos entrenamientos en el mismo
   segundo escribirían sobre los mismos nombres.
3. **Los cargadores de tenis verifican el hash antes de deserializar joblib**
   (`tennis_baseline.py:644-646`, `tennis_calibrator_training.py:362-365`), pero deserializan joblib.
4. **El cargador de MLB no verifica nada.** `src/models/registry.py:77-79` hace
   `joblib.load(latest_data["file_path"])` con una ruta leída de un metadato, sin hash ni registro, y está
   conectado a producción mediante `SPORT_ADAPTERS[MLB]` (`scripts/run_e2e.py:58`). Hoy no hay ningún
   artefacto MLB en `data/models/`.
5. **`data/models/` está ignorado por git** (`.gitignore:9-10`) **y no tiene respaldo**:
   `scripts/data_maintenance.py` solo respalda `data/engine.db`, y esa copia es local.
6. **Los scripts de entrenamiento usan siempre la base viva**: `HistoryRepository()` sin argumentos
   (`scripts/train_tennis_model.py:54`, `scripts/train_tennis_calibrator.py:70`,
   `scripts/train_mlb_model.py:56`, `scripts/train_mlb_elo_model.py:49`). No existe `--db-path`.
7. **Existe el formato B1 y la gobernanza de evaluación**, sin cablear: el evaluador no deserializa y se
   detiene con `SafeLoadRequiredError` ante un candidato `ELEGIBLE_PRELIMINAR`.
8. **El repositorio es público** y **no hay CI configurado** (0 workflows de GitHub Actions).
9. **No existe `MODEL_CARD_TEMPLATE.md`** en el repositorio.
10. El almacén actual (`data/models/`) está en el mismo volumen que el repositorio y que `data/engine.db`.

---

## 2. Decisiones aceptadas

| ID | Decisión | Consecuencia normativa |
|---|---|---|
| D17 | PR-0 es exclusivamente documental y es el primer paso. | Ningún código ni configuración antes de que PR-0 se audite y se fusione. |
| D2 | Los blobs, los artefactos y los datasets son **privados**. Git solo puede contener hashes, metadatos no sensibles y referencias gobernadas. | Nunca se versionan en git parámetros de modelo, filas de datasets ni capturas de mercado. Qué metadatos cuentan como "no sensibles" lo fija D6 (ver §2). |
| D3 | Autorizado explícitamente: el almacén local está **fuera del repositorio**; su raíz se suministra **explícitamente** mediante configuración o variable de entorno; se **rechazan** raíces ubicadas dentro del repositorio. | Nada más está decidido aquí. Los detalles que no se decidieron al aceptar D3 quedan delegados a PR-1 (ver §3.1). |
| D1 (parcial) | La selección del backend remoto específico se aplaza. **El uso local inicial no autoriza tratar el disco local como almacenamiento duradero suficiente para producción.** | Ningún artefacto destinado a producción puede depender únicamente del almacén local. Cualquier afirmación de "almacenamiento duradero" exige antes decidir D1 y D11. |
| D6 | Decidida el 2026-11-21. Los cinco objetos del flujo de un modelo son distintos y se relacionan solo por referencia: (1) **artefacto**: bytes inmutables, identificados en el almacén por su clave; (2) **metadatos**: documento canónico y versionado (`model_artifact_metadata`), también un blob del almacén, que describe procedencia, código, datos, entrenamiento, límites y validación del artefacto; (3) **manifiesto de paquete** (`artifact_package_manifest`): documento canónico, también un blob del almacén, que enlaza la clave del artefacto con la de los metadatos, fija sus hashes y versiones de esquema y declara el formato del artefacto (`artifact.format = "safe_json_b1"`); no es el manifiesto de instantánea del libro (`governance/calibration/snapshots/`) ni el `PolicyManifest` de `config/policy/`; (4) **registro** (`config/model_registry.json`): referencia el manifiesto aprobado por su clave y conserva el estado gobernado: los estados actuales son `ALLOWED`, `INVALID` y `REJECTED_CANDIDATE`, y la existencia de `REJECTED_CANDIDATE` no resuelve D15, que sigue pendiente para decidir su tratamiento durante la publicación de PR-7; (5) **libro y evaluador**: registran o consumen la decisión de evaluación o promoción sin duplicar los bytes del artefacto, de los metadatos ni del manifiesto. **Clave y hash.** Una *clave del almacén* es la cadena de 64 hexadecimales en minúsculas que acepta `validate_key` y que identifica un blob; es el SHA-256 de sus bytes (D4). La ruta interna `sha256/<2 hex>/<64 hex>` es solo la disposición del backend local, no aparece en documentos ni en la API y `validate_key` la rechaza. Los campos llamados `key` o `*_key` (por ejemplo `package_manifest_key`) contienen una clave del almacén y se validan con `validate_key`; los campos llamados `*_sha256` contienen exactamente 64 hexadecimales en minúsculas, el SHA-256 de unos bytes cualesquiera que no tienen por qué ser un blob del almacén. La referencia de un calibrador a su modelo base (`base_model_ref`) contiene `model_version` y `package_manifest_key`, validada con `validate_key`. **Qué se permite en Git:** identificación y versiones de esquema; procedencia pública; uso previsto y limitaciones; conteos y rangos temporales; hashes y referencias; métricas agregadas de validación y de test, siempre identificando su partición. **Nunca** listas completas de `event_id` ni resultados por `event_id`. Los metadatos de entrenamiento pueden contener métricas agregadas de validación; **las métricas de test solo las registra el evaluador en el libro.** Las listas completas de `event_id` de train, validation y test permanecen protegidas, fuera de Git, en el manifiesto de instantánea, que pasa a ser un blob del almacén; los hashes de esas listas aportan integridad, no confidencialidad. **Rutas (confirma D12 para los metadatos nuevos).** Ningún documento nuevo contiene rutas absolutas ni campos de ubicación local como `file_path` o `artifact_path`. `provenance.entrypoint` es una ruta relativa al repositorio, sin `..`, sin `/` inicial y sin forma absoluta de Windows; D12 no la prohíbe. | PR-2 define y verifica los esquemas del documento de metadatos y del manifiesto de paquete (el esquema campo por campo pertenece a `ARTIFACT_PACKAGE_SPEC.md`), únicamente para los dos `model_type` seguros de B1; MLB queda fuera. PR-2 no decide elegibilidad y no migra entrenadores, cargadores, registro, libro ni evaluador. Hasta que PR-5 resuelva el manifiesto de instantánea desde el almacén, **no se registra ningún `SNAPSHOT_FROZEN` real**: la herramienta actual (`load_registered_manifest`, `validate_snapshot_manifest`) exige versionar ese manifiesto, con las listas completas, bajo `governance/calibration/snapshots/`. |
| D18 | La réplica y la auditoría periódica por re-hash no van dentro de PR-1: van en un PR propio, PR-1b. PR-1 solo verifica la integridad de cada blob al leerlo. Decidida por el propietario durante la planificación de PR-1 y documentada en `CONTINUITY.md` §0.46 («Decisiones aplicadas», punto 1). | PR-1b sigue dependiendo de D11, que permanece pendiente. PR-1 no incluye réplica ni auditoría periódica. |
| D11 | **Propuesta preparada el 2026-12-06 y aprobada por el propietario en esa fecha; se mantiene como propuesta y queda decidida únicamente cuando este cambio se fusione en `main`.** **Medio.** Se propone como medio independiente el SSD externo **SanDisk cifrado** con el volumen APFS **PME-Backup** (USB; cifrado de macOS/FileVault). **Uso.** Se guarda **desconectado entre usos**: se conecta para replicar o para verificar y se retira después. **Verificación.** Se repite la prueba de réplica, auditoría y restauración (`ARTIFACT_REPLICA_RUNBOOK.md`) **cada 90 días** y **tras cualquier cambio de disco o de procedimiento**; la primera fue el 2026-12-06, de modo que la siguiente vence el 2027-03-06. **Responsable.** El propietario es responsable de programar las verificaciones y de ejecutarlas o encargarlas; ni el código ni ningún proceso automático las programan ni las recuerdan. **Resultado de la prueba del 2026-12-06 (sintética).** Con 8 blobs inventados (1.602.505 bytes; incluye un binario aleatorio de 1,5 MB y un blob vacío) se replicó desde una carpeta nueva del SSD interno a una carpeta nueva del volumen; se auditó; se apartó el origen, se le quitaron los permisos y se auditó y restauró en un destino nuevo; se expulsó y volvió a conectar el SanDisk (mismo UUID de volumen) y se repitieron la auditoría y la restauración sin recopiar. Los 8 archivos restaurados coincidieron en hash, clave y tamaño con los calculados antes de replicar, y la carpeta de la réplica no cambió con `audit` ni con `restore`. Clave del manifiesto de la prueba: `793a66ff0ff5f5f94f9313374fdf590617056ac50efd6dc9198eeea1c45cf5b0`. El registro de la prueba se conserva fuera del repositorio y del SanDisk. **Medio distinto del origen:** el volumen es externo (USB, almacén físico distinto) y el origen era el SSD interno; la herramienta no avisó de dispositivo compartido. | **Límites que esta decisión no resuelve.** (1) La prueba fue **sintética**: no usó datos, artefactos ni almacén reales. (2) El **manifiesto no está firmado**: quien controle la réplica y la clave guardada puede sustituir ambas. (3) **La selección de claves sigue a cargo de quien ejecuta la réplica**: el almacén no tiene listado y la herramienta no calcula la clausura de un paquete de modelo ni examina blobs ausentes del manifiesto. (4) **La retención y la limpieza corresponden a D10**, que sigue pendiente. (5) Una sola copia en un solo volumen protege del fallo del disco o del equipo, no de un desastre que alcance al volumen; la prueba se hizo en la misma Mac que contiene el origen y no demuestra la recuperación desde otro equipo. (6) El cifrado es el del sistema operativo; la herramienta no lo comprueba ni puede demostrar que el medio sea independiente (`independent_medium_verified` sigue siendo `False`). **Alcance.** D11 se decide para el medio y la cadencia de verificación; **no** decide D1, D9, D23 ni la selección de un backend remoto, y **no hace duradero** el almacén de producción por sí sola (D1 parcial sigue vigente). **No desbloquea PR-7** (siguen D15, D1, la obligatoriedad del modo gobernado, la circularidad de hashes y los metadatos de inferencia, §4 y §9), **ni `ELEGIBLE`, ni el entrenamiento real, ni el Tramo 5A**, que siguen **BLOQUEADOS**. Las menciones de D11 como pendiente en filas anteriores (D1, D8, D13, D14, D16) eran ciertas en su fecha y no se reescriben. |
| D20 | Decidida el 2026-11-21. Se crea `governance/models/MODEL_CARD_TEMPLATE.md`. Es prerrequisito de PR-2, y PR-2 crea únicamente la plantilla: no crea ni aprueba ninguna model card de producción. La plantilla se limita a lo que D6 permite en Git y nunca admite listas de `event_id`. | Una model card real solo puede crearse al realizar una promoción real de un modelo (ver D8; PR-3 no promueve ningún modelo), mediante PR revisable. No sustituye al registro, al libro ni a los metadatos, que prevalecen. Dónde se guardan las model cards de producción sigue sin decidir. |
| D8 | Decidida el 2026-11-22, aprobada por el propietario para el alcance de PR-3. **Reversión.** Si una promoción se revierte porque el modelo no debe seguir activo, otro PR marca su entrada `INVALID`, registra el motivo en `reason` y enlaza la promoción citando en ese texto su PR o commit. La entrada se conserva y su `model_version` no se reutiliza para otro artefacto. **Reactivación.** Reactivar un modelo anterior exige un PR explícito; nunca hay retorno automático al modelo anterior. **Recuperación.** Git permite recuperar el estado del registro, no los archivos del modelo: estos solo se recuperan si el almacén lo permite (D1 y D11 siguen pendientes). **Estados.** Los tres existentes (D6): `ALLOWED`, `INVALID` y `REJECTED_CANDIDATE`; D8 no añade ninguno y D15 sigue pendiente. **Selección v2 (alcance actual de tenis).** Como máximo un modelo base `ALLOWED` en total y un calibrador `ALLOWED` por cada versión de modelo base. Dos o más candidatos `ALLOWED` bien formados en el grupo aplicable producen «sin modelo» solo para ese grupo, sin afectar a los demás: es un resultado de la selección, no un error de formato. Un error de validación rechaza toda la lista v2 (D16); una ambigüedad de selección afecta solo a un grupo. | PR-3 prueba la regla de selección v2 como lógica aislada, sin conectarla a ningún cargador; PR-4 la integra en los cargadores. PR-3 no cambia la selección heredada (`src/models/tennis_baseline.py` y `src/calibration/tennis_calibrator_training.py`, que hoy eligen en silencio entre varios `ALLOWED`). **Siguen pendientes, y esta aprobación no decide ninguno** (visibles en §4): cómo retirar un modelo sano antes de sustituirlo, cómo agrupar los modelos de otros deportes y qué requisitos debe cumplir la referencia del calibrador (si debe apuntar a una entrada v2 y en qué estado). D11 no bloquea este alcance de PR-3. Esta decisión no autoriza entrenamiento, promoción real ni el Tramo 5A, que siguen **BLOQUEADOS**. |
| D16 | Decidida el 2026-11-22, aprobada por el propietario para el alcance de PR-3. **Opción B.** El registro v2 vive en el mismo archivo, `config/model_registry.json`, como una lista opcional `package_models`, separada de `models`. **Entrada v2.** Lleva `model_version`, `status`, `reason`, `package_manifest_key` (una clave del almacén, D6) y `role`. `role` es obligatorio y sus únicos valores son `base` y `calibrator`. Una entrada `calibrator` exige `base_model_version`; una entrada `base` lo prohíbe. Un rol ausente o inválido, o una combinación incorrecta, es un error de validación v2: nunca se reclasifica la entrada como base. **Unicidad y estados.** Un `model_version` no puede aparecer dos veces, ni dentro de `package_models` ni entre `package_models` y `models`. Los estados son los tres existentes. **Rechazo de toda la lista v2.** Si `package_models` está presente pero no es una lista válida, o si alguna entrada incumple el esquema, los estados permitidos o la unicidad de `model_version`, el analizador rechaza toda la lista v2 con un error de validación. No descarta entradas individuales ni devuelve resultados parciales. Solo la ausencia de la clave se interpreta como lista vacía. El lector heredado sigue ignorando `package_models`. **Por qué no dentro de `models`.** El cargador heredado (`load_model_registry`) lee solo `models` e ignora las demás claves de nivel superior (comprobado el 2026-11-22 sobre `8b031d8`, aunque hoy ninguna prueba lo fija), pero rechaza todo el registro ante un `status` desconocido o un `model_version` repetido dentro de `models`. | PR-3 solo valida el registro v2: deja intacto el JSON de producción, no lee el almacén y no conecta el analizador a los cargadores. Añade una prueba que fija que el cargador heredado ignora `package_models`. PR-4 contrasta el rol declarado y, para un calibrador, su referencia al modelo base con el paquete verificado. D11 no bloquea este alcance de PR-3 (§4 la asocia a PR-1b y PR-7); lo ya decidido de D1 sigue vigente y nada de esto hace activable un modelo. El entrenamiento y el Tramo 5A siguen **BLOQUEADOS**. |
| D14 | Decidida el 2026-11-22, aprobada por el propietario (opción A, migración solo hacia adelante). **Sin conversión ni deserialización.** No se convierten ni se deserializan artefactos heredados como parte de la migración, y los cargadores seguros no recurren a ellos. Los dos existentes son `INVALID` y siguen solo como evidencia (§1, punto 1). **PR-4.** Añade cargadores seguros de tenis (modelo base y calibrador) desde el almacén, sin conectarlos a producción. Devuelven el modelo y los metadatos verificados, sin adaptar la interfaz de inferencia. **Cargadores heredados.** Quedan intactos en PR-4. Su retiro, el cableado de los cargadores nuevos y el tratamiento de MLB quedan para D22, que sigue pendiente. **Fallos esperados.** Los fallos esperados de configuración, selección, lectura, validación o concordancia con el registro devuelven «sin modelo» y dejan un motivo en el log, sin fallback entre formatos. No se capturan indiscriminadamente los errores inesperados de programación. | D14 no aprueba un esquema v2 de metadatos. La inferencia de tenis consume `feature_set_version` y `round_categories`, y los metadatos v1 no los representan (`ARTIFACT_PACKAGE_SPEC.md` §4, aplazados a `schema_version` 2): su representación sigue pendiente (§4, «Metadatos de inferencia») y debe definirse antes de que PR-7 publique modelos nuevos; PR-4 no los inventa ni los deduce. D22, D15, D11 y D1 siguen pendientes, y D11 no bloquea PR-4 (§4 la asocia a PR-1b y PR-7). Esta decisión no autoriza PR-4 ni ninguna promoción; el entrenamiento y el Tramo 5A siguen **BLOQUEADOS**. |
| D13 | Decidida el 2026-11-29, aprobada por el propietario para el alcance de PR-6. Copia completa y consistente de la base SQLite, fuera del repositorio y sin sobrescribir; local y no duradera. Modo gobernado explícito, que rechaza la base viva y verifica el SHA-256 antes y después (§8.2). | No hace obligatorio el modo gobernado, no autoriza congelar datos reales y no desbloquea el entrenamiento ni el Tramo 5A. |
| D19 | Decidida el 2026-11-29, aprobada por el propietario. Dos PR, solo tenis: PR-6a (copia y acta) y PR-6b (`--db-path`, modo gobernado, recibo y publicador). MLB queda fuera. | Cada PR requiere autorización explícita y auditoría previa de solo lectura. |

Ninguna de estas decisiones autoriza entrenamiento, evaluación real, promoción, `ELEGIBLE`, cableado
productivo ni el Tramo 5A.

---

## 3. Decisiones delegadas para su auditoría en PR-1

El propietario acepta estas recomendaciones **como decisiones de diseño para PR-1**, sujetas a auditoría
durante ese PR. Este documento no las implementa y PR-1 puede proponer ajustes justificados.

| ID | Diseño aceptado para PR-1 |
|---|---|
| D4 | Estructura de claves: la clave pública de un blob es una cadena de 64 caracteres hexadecimales en minúsculas (su SHA-256), sin extensión, y se valida con `validate_key`. `sha256/<2 caracteres hex>/<64 caracteres hex>` es solo la disposición interna del backend local, no una clave (`validate_key` la rechaza). Ningún consumidor entrega una ruta: quien llama entrega siempre una clave. |
| D5 | Inmutabilidad: escritura única. La versión es el hash de los bytes; el nombre legible es una etiqueta no autoritativa. `put` es idempotente: si el blob existe, verifica que sus bytes coincidan antes de aceptar. Una colisión de nombre con contenido distinto no sobrescribe nada; la unicidad de etiquetas se comprueba al promover (dependencia de D8; D6 y D8 están decididas, ver §2, con los pendientes de D8 en §4). |
| D7 | Publicación atómica: escritura en un directorio temporal del mismo sistema de archivos, `fsync` del archivo, enlace sin sobrescribir al destino, `fsync` del directorio y permisos de solo lectura. El registro solo referencia blobs completos. |
| D9 (local) | Escritor y lector separados: el código que carga modelos recibe una interfaz de solo lectura; solo el proceso de publicación puede escribir. Directorios `0700` y blobs `0444`. Las credenciales y principales de un backend remoto quedan aplazados. |
| D12 | Sin rutas absolutas en los artefactos y metadatos nuevos; la raíz del almacén viene de la configuración. Los `file_path` absolutos heredados y las rutas absolutas de los LaunchAgents no se tocan aquí (deuda aparte, ya documentada en §0.40). |

### 3.1 Detalles de D3 delegados a PR-1 (resueltos por PR-1)

Al aceptar D3 no se decidieron tres detalles, que PR-1 fijó y el propietario aceptó (`CONTINUITY.md` §0.46,
«Decisiones aplicadas»): (a) la raíz se lee de la variable de entorno `PME_ARTIFACT_STORE_ROOT`; (b) "dentro
del repositorio" se decide por ascendencia física (`st_dev`, `st_ino`) de la raíz y de sus ancestros, sin
examinar otros árboles de trabajo; (c) sin raíz suministrada, `LocalFilesystemStore.from_environment` lanza
`StoreConfigurationError`, y el constructor exige una raíz explícita.

---

## 4. Decisiones aplazadas

Siguen abiertas. Solo se documenta la pregunta, de qué dependen y qué PR bloquean; ninguna se da por
decidida.

| ID | Pregunta | Bloquea | Plazo |
|---|---|---|---|
| D1 | ¿Qué backend duradero específico usa producción? | PR-B; condiciona PR-7 y el desbloqueo del entrenamiento | Antes de PR-7 y de PR-B |
| D8 (pendientes) | D8 está decidida para el alcance de PR-3 (§2), pero siguen abiertas tres preguntas que esa aprobación no decide: (a) ¿cómo se retira un modelo sano antes de sustituirlo?; (b) ¿cómo se agrupan los modelos de otros deportes en la selección v2?; (c) ¿qué requisitos debe cumplir la referencia del calibrador (si debe apuntar a una entrada v2 y en qué estado)? | Sin asignar | Sin plazo fijado; (a) se necesita antes de la primera promoción real que sustituya a otro modelo |
| D9 (remoto) | ¿Quién escribe y quién lee en un backend remoto? | PR-B | Antes de PR-B |
| D10 | ¿Cuánto se retienen los blobs sin referencia y quién los limpia? | Ninguno de código por ahora | Antes de cualquier limpieza |
| D11 (pendientes) | D11 está decidida para el medio y la cadencia de verificación (§2, una vez fusionado ese cambio), pero siguen abiertas tres preguntas que esa decisión no resuelve: (a) ¿cómo se firma o se autentica el manifiesto de réplica?; (b) ¿quién selecciona y garantiza las claves a replicar (clausura de un paquete de modelo)?; (c) ¿cuántas copias y en qué otros lugares (segunda copia, B de D11)? Programar las verificaciones de 90 días es responsabilidad del propietario (§2); dónde se registra cada verificación no se define aquí. La retención y la limpieza siguen en D10. | Ninguno de código por ahora; PR-7 sigue bloqueado por D15, D1 y los demás puntos de §9 | Antes de PR-7 y antes de afirmar «almacenamiento duradero» |
| D15 | ¿Qué ocurre si el modelo base termina `REJECTED_CANDIDATE`? | PR-7: es el primer PR cuyos entrenadores publican artefactos y metadatos, y los entrenadores son quienes calculan `REJECTED_CANDIDATE`. Hasta entonces el registro y los cargadores de tenis ya lo tratan como no activable (fail-closed) | Antes de PR-7 |
| D21 | ¿Se autoriza un PR que haga alcanzable `ELEGIBLE`? | PR-8 | Después de PR-7 y con decisión explícita |
| D22 | ¿Cuándo se cablean los cargadores nuevos a producción, se retiran los de joblib de tenis y qué se hace con el cargador MLB sin guardián? | PR-9 | Después de que exista un modelo promovido |
| D23 | ¿Se implementa el backend remoto? | PR-B | Después de D1 |
| Metadatos de inferencia (esquema v2, sin ID) | ¿Cómo se representan `feature_set_version`, `round_categories` y los demás metadatos que requiere la inferencia? D14 (§2) no lo define ni aprueba un esquema v2. | PR-7 | Antes de que PR-7 publique modelos nuevos |
| Obligatoriedad del modo gobernado (sin ID) | ¿Cuándo pasa a ser obligatorio y se prohíbe entrenar sobre la base viva? | PR-7 | Antes de PR-7 |
| Circularidad de hashes (sin ID) | Los metadatos v1 exigen `dataset_manifest_ref` y el manifiesto contiene `base_metadata_sha256`, hoy el del sidecar heredado. Si pasara a ser el de los metadatos del paquete habría una dependencia circular. ¿Cómo se rompe? | PR-7 | Antes de PR-7 |
| Recibo y libro (sin ID) | ¿Deben `register_entry` o el evaluador exigir el recibo o comprobar el corte? PR-6 no lo hace. | Sin asignar | Antes del primer registro real |

---

## 5. Arquitectura objetivo provisional

**Provisional**: describe la dirección, no un diseño aprobado. Los elementos marcados dependen de decisiones
aplazadas y pueden cambiar.

| Componente | Estado |
|---|---|
| Almacén direccionado por contenido: la identidad de un blob es el SHA-256 de sus bytes canónicos | Delegado a PR-1 (D4, D5) |
| Interfaz de almacén independiente del backend (`put`, `get`, `exists`, `verify`) con un backend local inicial | Delegado a PR-1 |
| Raíz local fuera del repositorio, suministrada explícitamente | Aceptado (D3) |
| Escritura única, atómica, con verificación del hash en cada lectura | Delegado a PR-1 (D5, D7) |
| Artefacto B1 (JSON de solo datos) como formato seguro de referencia | Existente (§0.44); migración solo hacia adelante decidida en D14 (§2): PR-4 añade cargadores seguros sin cablear; su cableado y el retiro de los heredados están aplazados (D22, PR-9), y la publicación por entrenamiento también (PR-7) |
| Documento de metadatos canónico que reemplaza al sidecar | Definido por D6; esquema en PR-2 |
| Registro como la única vía de promoción, con referencias por hash | Relación definida por D6; forma del registro v2 (D16) y reversión y selección (D8) decididas para el alcance de PR-3, ver §2 (pendientes de D8 en §4); implementación en PR-3 |
| Réplica y auditoría independientes | Medio y cadencia propuestos en D11 (§2); herramienta en PR-1b (D18 resuelta, PR #26); límites en D11 y en §4 |
| Backend remoto privado | Aplazado (D1, D23) |

**Publicar no es promover.** Publicar un blob en el almacén no cambia ningún comportamiento ni activa ningún
modelo. Solo una entrada aprobada por PR en el registro puede hacer activable un modelo, como hoy.

**Qué vive dónde (provisional):** los bytes (artefactos, metadatos, datasets) en el almacén privado; los
hashes, las decisiones y la evidencia (registro, libro, manifiestos) en git.

**Fail-closed:** hash que no coincide, blob ausente, versión distinta de la esperada, configuración inválida o
selección ambigua devuelven "sin modelo" y nunca una probabilidad inventada.

---

## 6. Amenazas y propiedades de seguridad

### 6.1 Propiedades objetivo

| ID | Propiedad |
|---|---|
| P1 | Identidad por contenido: dos blobs son el mismo si y solo si tienen el mismo SHA-256. |
| P2 | Verificación en cada lectura: nunca se entregan bytes cuyo hash no coincide con la clave. |
| P3 | Inmutabilidad: un blob publicado no se sobrescribe. |
| P4 | Atomicidad: ningún lector ve un blob parcial. |
| P5 | Privacidad: ningún blob, artefacto ni dataset llega a git. |
| P6 | Fail-closed en cualquier incoherencia. |
| P7 | Separación entre publicación y promoción. |
| P8 | Sin confianza en rutas: las rutas nunca vienen del llamador ni de metadatos. |
| P9 | Sin deserialización de código en los artefactos nuevos (B1). |

### 6.2 Amenazas cubiertas por el diseño propuesto

| Amenaza | Propiedad | PR que la trata |
|---|---|---|
| Recorrido de rutas o enlaces simbólicos hacia fuera del almacén | P8 | PR-1 |
| Escritura parcial por caída del proceso | P4 | PR-1 |
| Sobrescritura de un artefacto o colisión de versión | P3 | PR-1, PR-7 |
| Sustitución de bytes bajo el mismo nombre | P1, P2 | PR-1 |
| Corrupción silenciosa de un blob | P2 | PR-1 |
| Lectura TOCTOU entre verificar y usar | P2 | PR-1 |
| Un almacén colocado dentro del repositorio y subido por error | P5 | PR-1 (rechazo de raíces internas) |
| Modelo cruzado o metadatos de otro modelo | P1, P6 | PR-2 |
| Ejecución de código al cargar un artefacto | P9 | Ya cubierta por B1 (§0.44) |
| Selección ambigua entre varios modelos activos | P6 | PR-3 (regla de selección v2, D8; no cambia la heredada), PR-4 (cargadores) |

### 6.3 Amenazas no cubiertas

- **Pérdida del disco o del equipo**: el almacén local no es durable (D1 parcial). D11 (§2) propone una réplica en un SSD externo cifrado, desconectado entre usos, que cubre el fallo del disco o del equipo pero no un desastre que alcance también al volumen; no sustituye a D1.
- **Procedencia, calidad y validez estadística**: un hash prueba identidad de bytes, nada más.
- **Compromiso de `main` o de quien lo controla**, y parámetros maliciosos pero válidos con un hash
  legítimamente registrado.
- **Un atacante con los mismos privilegios locales** que el proceso de publicación.
- **Compromiso de un respaldo o de un backend remoto**: se tratará cuando se decida D1.
- **Canales laterales** y metadatos que se filtren por referencias en git.

---

## 7. Límites y fuera de alcance

- El almacén local **no es** almacenamiento duradero suficiente para producción (D1 parcial).
- No se selecciona ni se implementa ningún backend remoto (D1, D23).
- No se decide la migración desde joblib/pickle (D14); no se modifican los cargadores heredados.
- No se decide qué se congela de la base de datos (D13) ni se añade `--db-path`.
- No se decide el comportamiento ante `REJECTED_CANDIDATE` (D15).
- No hay respaldo, réplica, retención ni limpieza definidos (D10, D11).
- No se toca `config/model_registry.json`, el libro, los manifiestos ni la gobernanza existente.
- No se cablea nada a producción ni se retiran cargadores.
- El formato B1 solo cubre las dos familias de modelo de tenis ya definidas; no se extiende a MLB.
- `CONTINUITY.md` **no** se modifica en este PR; su cierre documental seguirá, como en los PR anteriores, tras
  el merge.

---

## 8. Secuencia de PR propuesta

**Propuesta, no autorizada.** Cada PR requiere autorización explícita del propietario y una auditoría de solo
lectura previa; ninguno puede tocar `config/model_registry.json`, `data/`, `src/orchestration/`, los
cargadores heredados ni los scripts de entrenamiento salvo que su alcance lo diga expresamente.

| PR | Contenido |
|---|---|
| PR-0 (este) | Registro de decisiones y adenda a `DATA_RETENTION_POLICY.md`; solo documentación. |
| PR-1 | Interfaz `ArtifactStore` y backend de sistema de archivos local, direccionado por hash, con escritura única atómica y verificación en cada lectura; sin cablear. |
| PR-1b | Réplica verificada del almacén y auditoría por re-hash (depende de D11; D18 resuelta, ver §2). |
| PR-2 | Formato canónico del documento de metadatos y del manifiesto de paquete, verificación del paquete artefacto-metadatos y plantilla `governance/models/MODEL_CARD_TEMPLATE.md` (D6 y D20 resueltas, ver §2; D12 confirmada). |
| PR-3 | Registro v2 aditivo que permite entradas por hash y formato sin cambiar el comportamiento heredado (D8 y D16 decididas para este alcance, ver §2). Solo valida el registro v2: no toca el JSON de producción, no lee el almacén y no se conecta a los cargadores. |
| PR-4 | Cargadores seguros desde el almacén, sin cablear (D14 decidida, ver §2). No convierte ni deserializa artefactos heredados, no recurre a ellos y no modifica los cargadores heredados. |
| PR-5 | El libro y el evaluador resuelven los manifiestos de instantánea desde el almacén mediante una abstracción de resolución, conservando el comportamiento heredado por ruta (alcance en §8.1). |
| PR-6a | Congelado y verificación de una copia completa de la base, con acta (D13, D19; §8.2). |
| PR-6b | `--db-path` y modo gobernado en `scripts/train_tennis_model.py` y `scripts/train_tennis_calibrator.py`, recibo fuera de Git y publicador del manifiesto (§8.2). |
| PR-7 | Los entrenadores publican artefactos B1 y metadatos en el almacén, solo con pruebas sintéticas (depende de D11, D15). |
| PR-8 | Proveedor de métricas del test. Haría alcanzable `ELEGIBLE`; requiere decisión explícita (D21). |
| PR-9 | Cableado a producción y retiro de cargadores joblib de tenis, solo con un modelo ya promovido (D22). |
| PR-B | Backend remoto privado, solo tras D1 y D23. |

### 8.1 Alcance de PR-5

Este apartado delimita el contenido de PR-5. Como todo PR de §8, requiere autorización explícita y una auditoría de solo lectura previa: **este texto no las concede**.

**Qué hace PR-5.** El libro de calibración y el evaluador resuelven los manifiestos de instantánea desde el almacén, además de por ruta. El comportamiento heredado por ruta se conserva sin cambios.

**Reglas del alcance**

- **Una sola referencia.** `SNAPSHOT_FROZEN` admite exactamente uno de `manifest_path` o `manifest_key`. Una referencia por clave se resuelve solo en el almacén y una por ruta solo en el repositorio: si la resolución falla, no se recurre al otro modo. En el modo por clave, `manifest_sha256` es obligatorio e igual a `manifest_key`.
- **Blob por clave.** Los bytes del blob deben coincidir byte por byte con `manifest_bytes()` del manifiesto validado. El límite es de 262 144 bytes inclusive (un blob de exactamente 262 144 bytes se acepta y uno de 262 145 se rechaza) y se comprueba antes de analizar. La lectura rechaza claves JSON duplicadas, `NaN` e `Infinity`. Estas exigencias de lectura se aplican solo al modo por clave: la lectura por ruta no cambia.
- **Fallo de verificación por falta de acceso al almacén.** Si el libro contiene manifiestos referenciados por clave y no hay acceso al almacén, la verificación completa falla e identifica los manifiestos que quedaron sin verificar. Es un fallo distinto de una cadena de hashes rota y de un blob ausente, corrupto o inválido en un almacén accesible. El mensaje solo afirma que la cadena de hashes o el prefijo con la base se verificaron si esas comprobaciones se ejecutaron y pasaron.
- **Lo que se conserva.** El evaluador no importa `package_loaders`. `BASE_TRAINED`, `CALIBRATOR_TRAINED` y sus comprobaciones actuales (sidecar y artefacto heredados) no cambian. `ELEGIBLE` sigue sin ser alcanzable: el evaluador se detiene con `SafeLoadRequiredError`.

**Fuera de PR-5.** La validación de `dataset_manifest_ref` desde un paquete, la verificación de paquetes de base y calibrador por el libro, las métricas, `trained_at`, `git_commit` y el estado en el registro quedan aplazadas; `ARTIFACT_PACKAGE_SPEC.md` §8 explica la dependencia de cada una. La construcción y publicación del manifiesto de instantánea conserva su alcance en PR-6b.

**Registro real.** La fusión de PR-5 no autoriza registrar ningún `SNAPSHOT_FROZEN` real.

- *Reglas vigentes ya documentadas:* D6 impide registrar ninguno hasta que el manifiesto se resuelva desde el almacén; `governance/calibration/README.md` y `CONTINUITY.md` §0.42–§0.43 exigen preregistro firmado antes del entrenamiento, el intento anterior cerrado, un mínimo de eventos nuevos y el ancla en `main`; y D1 (parcial) establece que ningún artefacto destinado a producción puede depender únicamente del almacén local.
- *Requisitos propuestos, no aprobados:* que D13 y D19 estén decididas, que el manifiesto se publique en el almacén con una herramienta o un procedimiento documentado, y que el manifiesto no dependa únicamente del almacén local (aplicación propuesta de D1 al libro).

### 8.2 Alcance de PR-6a y PR-6b

Este apartado delimita PR-6a y PR-6b, que desarrollan D13 y D19 (decididas, ver §2). Solo tenis. Como todo PR de §8, cada uno requiere autorización explícita y una auditoría de solo lectura previa: **este texto no las concede**.

#### Decisiones que desarrolla

- **D13.** Se congela una copia completa y consistente de la base SQLite, no un extracto, en un destino nuevo fuera del repositorio y sin sobrescribir. La copia es privada (D2) y local: **no constituye almacenamiento duradero** (D1 parcial; D11 pendiente). El modo gobernado se activa solo de forma explícita, rechaza la base viva, también por enlace simbólico o físico, y exige una copia existente cuyo SHA-256 se verifica antes y después. Las herramientas de PR-6b no aceptan una salida sin recibo. D13 no hace obligatorio el modo gobernado (pendiente, §4).
- **D19.** Dos PR, solo para tenis. **PR-6a** congela y verifica la copia y emite el acta, sin tocar scripts de entrenamiento. **PR-6b** añade `--db-path` y el modo gobernado a `scripts/train_tennis_model.py` y `scripts/train_tennis_calibrator.py`, emite el recibo fuera de Git y construye y publica el manifiesto. MLB queda fuera. Cada PR requiere autorización explícita y una auditoría previa de solo lectura.

#### Esquema requerido (PR-6a y PR-6b)

El esquema requerido son los 12 objetos que define `HISTORY_SCHEMA_SQL` (`src/storage/history_repository.py`):

| Tabla | Índice | Triggers |
|---|---|---|
| `event_snapshots` | `idx_event_snapshots_event_captured` | `trg_event_snapshots_no_update`, `trg_event_snapshots_no_delete` |
| `feature_snapshots` | `idx_feature_snapshots_event` | `trg_feature_snapshots_no_update`, `trg_feature_snapshots_no_delete` |
| `event_results` | `idx_event_results_event` | `trg_event_results_no_update`, `trg_event_results_no_delete` |

- **La definición de cada uno de los 12 objetos debe ser la del código:** mismo tipo, nombre, tabla asociada y texto SQL que registra SQLite al ejecutar `HISTORY_SCHEMA_SQL` en una base en memoria. La constante es la única fuente; su módulo no se modifica.
- No basta con que exista el nombre: un trigger homónimo con otro cuerpo, o una tabla con otras columnas, se rechaza.
- Se admiten objetos adicionales.
- La comprobación se hace en solo lectura y nunca crea ni repara nada. PR-6a la aplica al congelar y al verificar; PR-6b, antes de usar la base. **Esto endurece el criterio R3, de PR-6b:** ya no basta con que haya tablas y triggers; se exigen los 12 objetos con su definición.

#### PR-6a: copia y acta

**Destino.** Es una ruta absoluta cuyo directorio padre existe. El destino no existe de ninguna forma, tampoco como enlace roto. Se resuelven los enlaces y `..`, y ni el destino ni un ancestro puede ser físicamente (dispositivo e inodo) la raíz del repositorio del código (criterio de D3). Se comprueba antes de crearlo y otra vez después; si no puede comprobarse, se rechaza. No se examinan otros árboles de trabajo. **Mientras dura `freeze`, el destino es privado y de uso exclusivo de esa ejecución:** ningún otro proceso debe crear, cambiar ni borrar nada en él.

**Creación, en este orden**

1. Obtiene el estado de Git (ver «Acta») y comprueba el destino. Crea el destino con permisos `0700` y, dentro, un directorio temporal privado `0700`. Si el destino ya existe, termina sin tocarlo.
2. Crea en el temporal `frozen.db` vacío y en exclusiva (ver «Identidad de la copia temporal») y prepara la copia sobre ese mismo archivo con la API de backup de SQLite, sin permitir que SQLite cree otro (`mode=rw`), según «Origen» y «Espera por bloqueos».
3. Sobre la copia temporal fija el modo de diario `delete` y comprueba en la cabecera que no es WAL. La cierra. Comprueba integridad y esquema requerido, y cuenta las filas, con una conexión `mode=ro`.
4. Deja la copia en `0444` y la sincroniza con `fsync`, ambas cosas por su descriptor.
5. La publica como `frozen.db` con un enlace que no sobrescribe, y retira del temporal lo que esta ejecución creó (la copia y sus auxiliares de SQLite) y el directorio: esos auxiliares no se publican. Sincroniza el destino y su padre, y comprueba que la copia tiene un solo enlace físico y que no existe `frozen.db-journal`, `frozen.db-wal` ni `frozen.db-shm`.
6. Escribe el acta en un temporal creado en exclusiva, la sincroniza, la publica como `freeze_record.json` con un enlace que no sobrescribe, retira su temporal y sincroniza el destino.

Nunca se publica renombrando. `fsync` no garantiza durabilidad física ni cambia que la copia local no sea duradera.

**Origen.** Se abre únicamente con una URI `file:` y `mode=ro`, sin `immutable` ni `nolock`. No se reintenta en modo escritura, no se ejecuta `journal_mode` ni `checkpoint` sobre él y no se recupera ni se retira un diario pendiente. Si SQLite no puede leerlo así (por ejemplo, una base en WAL sin su archivo `-wal`, o un diario pendiente de recuperar), la herramienta termina con código 2. La recuperación es una acción externa a la herramienta.

La herramienta no escribe el archivo principal del origen, su `-wal` ni su diario. **En un origen WAL, SQLite puede crear o modificar su `-shm`**, y ese efecto se admite. Otros procesos pueden cambiar cualquiera de esos archivos mientras tanto.

**Contenido de la copia.** Incluye las transacciones **confirmadas** antes del backup, también las que sigan solo en el WAL sin consolidar. **No incluye** transacciones sin confirmar.

**Espera por bloqueos.** Máximo de 60 s por omisión, ajustable con `--lock-wait-seconds` (número finito y positivo).

- El origen se abre sin espera propia (`timeout=0`) y se copia en un solo paso (`pages=-1`), con 0,1 s entre reintentos. Un backup por tramos puede reiniciarse indefinidamente ante escrituras concurrentes.
- Se mide con un reloj monótono desde justo antes de llamar a `backup`. En cada aviso de progreso, si el estado es ocupado (5) o bloqueado (6) y se ha alcanzado el máximo, se aborta. Un paso terminado nunca se aborta.
- Cualquier otro error falla de inmediato.
- Al vencer se cierran las conexiones; se retiran el temporal, sus auxiliares y el destino creado por esa ejecución si queda vacío; no se toca el origen ni nada preexistente; código 2. Si la limpieza falla, se informa lo que queda.
- **No se promete un límite total de ejecución.** Una copia en curso no se interrumpe por este plazo. En modo `delete`, los escritores esperan mientras dura.

**Acta.** `freeze_record.json` tiene exactamente estas claves:

| Clave | Regla |
|---|---|
| `schema_version` | entero `1` |
| `document_type` | `"sqlite_freeze_record"` |
| `method` | `"sqlite_backup_api"` |
| `sqlite_version` | texto `N.N.N` |
| `db_size_bytes` | entero positivo: bytes de `frozen.db` |
| `db_sha256` | 64 hexadecimales en minúsculas: SHA-256 de `frozen.db` |
| `integrity_check` | `"ok"`, solo si `PRAGMA integrity_check` devuelve esa única fila |
| `table_rows` | objeto de nombre de tabla a entero mayor o igual que 0, con todas las tablas cuyo nombre no empieza por `sqlite_`; incluye las tres del esquema requerido |
| `frozen_at_utc` | `AAAA-MM-DDTHH:MM:SS.ffffffZ`, leído justo después de que `backup` termine con éxito |
| `git_commit` | 40 hexadecimales en minúsculas: `HEAD` del repositorio del código |
| `git_tree_clean` | booleano |

- Se serializa con `canonical_json` de la gobernanza: claves ordenadas, sin espacios, ASCII, sin `NaN` ni infinitos y **sin salto de línea final**. Sin rutas.
- La lectura es estricta: rechaza claves duplicadas, números decimales y booleanos donde se exige un entero, y exige que los bytes sean idénticos a la forma canónica. Máximo de 65536 bytes inclusive, comprobado antes de analizar.
- Se cuentan todas las tablas, no solo las del flujo, porque D13 exige una copia completa. Las reservadas las gestiona SQLite. Los recuentos no prueban el contenido: eso lo hace el SHA-256.
- El estado de Git se obtiene antes de crear el destino, sin variables de entorno que redirijan el repositorio y sin bloqueos opcionales (`status --porcelain --untracked-files=all`). Un árbol sucio se registra como `false` y no se rechaza. Si Git no está disponible o falla una consulta, código 2. `git_tree_clean` es informativo: un archivo marcado `assume-unchanged` no aparece.

**Copia completa e incompleta.** La copia está completa solo si existe un acta válida que coincide en hash, tamaño y recuentos con `frozen.db`. Sin ella está incompleta: el modo gobernado y el publicador la rechazan. Una ejecución que termina con un código distinto de 0 no ha tenido éxito, aunque los archivos que deje parezcan completos.

| Situación | Efecto |
|---|---|
| Fallo previsto antes de enlazar `frozen.db` | Se retiran los temporales y el destino vacío creado por esa ejecución; código 2 |
| Excepción inesperada o interrupción capturable antes de enlazar `frozen.db` | Se intenta la misma limpieza, se informa lo que quede y la excepción se propaga; no se garantiza el código 2 |
| Fallo después de enlazar `frozen.db` y antes de enlazar el acta, sin colisión de nombre | La copia queda intacta; no se borra ni se modifica; no hay `freeze_record.json`; código 4 y aviso de copia incompleta |
| Falla el enlace del acta porque `freeze_record.json` ya está ocupado | La copia queda intacta; el archivo ajeno se conserva sin modificarlo ni retirarlo; código 4 y aviso de que esta ejecución no publicó su acta |
| Fallo después de enlazar el acta, con retirada del acta lograda | La copia queda intacta y sin `freeze_record.json`; código 4 y aviso de copia incompleta |
| Fallo después de enlazar el acta, sin poder retirarla | Código 4; se informa qué quedó (copia, acta y temporales); **no se declara éxito** |
| Terminación no capturable, en cualquier momento | Sin garantía de limpieza, de estado final ni de código de salida; pueden quedar el destino, temporales, la copia y el acta |
| Reintento sobre el mismo destino | Rechazado, código 2, sin cambiar nada |
| Reintento correcto | Con un destino nuevo, que genera copia y acta nuevas |

**Errores e interrupciones.** Son fallos previstos los de argumentos, destino, Git, entrada y salida, SQLite, comprobaciones y plazo; cualquier otra excepción es inesperada. **El código 4 aplica a los fallos posteriores a la publicación de `frozen.db` que `freeze` logra reportar**, también una excepción inesperada o una interrupción capturable: informa la causa y sigue la fila de la tabla que corresponda. Como la interrupción puede llegar justo después de un enlace, la fase se decide comprobando si el archivo presente en el destino es el que esta ejecución enlazó, no por una marca interna. Es capturable la interrupción que la herramienta recibe como excepción (por ejemplo, `KeyboardInterrupt`). `SIGKILL`, un corte de energía o una señal que no llegue como excepción (por omisión, `SIGTERM`) son terminaciones no capturables. Una interrupción que llegue cuando la herramienta ya no la captura (por ejemplo, entre que `freeze` termina y el proceso sale), o una nueva interrupción que impida completar la limpieza o devolver el código, tampoco ofrecen garantías: puede quedar el acta presente con otro código o sin ninguno. En todos esos casos rige la regla operativa.

**Solo se retira lo que la ejecución creó.** Un temporal se retira solo si consta, por dispositivo e inodo, que lo creó esa ejecución. Si su nombre ya estaba ocupado, la identidad no coincide o no puede confirmarse, o el directorio temporal contiene algo distinto de la copia y sus auxiliares de SQLite, eso se conserva y se informa: código 2 antes de publicar la copia y 4 después. Como en el acta, la comprobación y el borrado no son atómicos.

**Identidad de la copia temporal.** `frozen.db` se crea vacío y en exclusiva dentro del temporal, y su identidad (dispositivo e inodo) se toma con `fstat` del descriptor de creación, que se mantiene abierto hasta que termina la ejecución. Debe seguir coincidiendo antes de escribir en él, antes de calcular el acta, antes de publicar la copia y antes de retirarlo; la copia publicada debe tener esa misma identidad. Si la identidad falta o no coincide, el archivo se conserva, se informa y no se retira nada más de ese temporal: código 2 antes de publicar la copia y 4 después.

**Excepción: auxiliares de SQLite.** `frozen.db-journal`, `frozen.db-wal` y `frozen.db-shm` los crea SQLite y su identidad no puede confirmarse. Se retiran por nombre, solo esos tres y solo dentro del directorio temporal privado y exclusivo cuya identidad esté confirmada; si no puede confirmarse, no se retira nada de su contenido. Esta excepción descansa en el uso exclusivo.

**Sin protección atómica.** Cada comprobación de identidad y la operación que la sigue (escribir, leer, enlazar o borrar) son pasos separados: el diseño no protege frente a sustituciones concurrentes.

**Solo se puede retirar un acta que esta misma ejecución haya enlazado.** Justo antes de retirarla se comprueba que el dispositivo y el inodo de `freeze_record.json` son los del temporal que esta ejecución enlazó. Si la identidad no puede confirmarse, porque no coincide o porque no puede comprobarse, **el acta se conserva**, se informa qué quedó y el código es 4. Se mantiene la prohibición de sobrescribir o retirar un archivo ajeno. **Límite:** la comprobación y el borrado no son atómicos. El uso exclusivo del destino es la condición bajo la que se opera; si otro proceso la incumple y sustituye el archivo entre ambos, la herramienta podría retirar un archivo ajeno. El diseño no cierra esa ventana y la admite.

**Regla operativa.** Si el operador no recibe un **código 0** de `freeze` (porque devolvió 2 o 4, porque se propagó una excepción o una interrupción, o porque no le llegó ningún código), **no usa ese destino para el flujo gobernado, aunque `verify` devuelva 0**. Se repite `freeze` en un destino nuevo y se usa la copia de una ejecución cuyo código 0 haya recibido. `verify` comprueba los archivos presentes: **no puede inferir el código de salida de la ejecución original**. Esta regla obliga a quien opera; no añade ningún marcador ni ningún requisito de implementación a PR-6b.

La herramienta no genera un acta para una copia ya huérfana: no puede reconstruir el momento ni el origen del congelado. Retirar una copia incompleta es una acción manual del propietario. La herramienta no borra copias publicadas (D10) ni las declara duraderas (D1, D11).

**Permisos y contenido.** `0444` y un solo enlace físico se exigen a `frozen.db`; al acta no. El directorio final contiene exactamente dos archivos: `frozen.db` y `freeze_record.json`.

**Verificación.** No escribe, no repara y no convierte. Devuelve **0** solo si se cumple todo lo siguiente, en este orden:

1. El destino es un directorio real que contiene exactamente esos dos archivos, ambos regulares. Cualquier auxiliar, temporal o archivo ajeno lo incumple.
2. Antes de abrir SQLite: `frozen.db` está en `0444` con un solo enlace; el acta es válida; coinciden el tamaño y el SHA-256; y la cabecera no es WAL.
3. Con `mode=ro`: integridad, esquema requerido y recuentos. Cierra.
4. Los bytes, el listado del directorio y los metadatos de ambos archivos (tipo, permisos, dispositivo, inodo, número de enlaces, tamaño, `mtime` y `ctime`) son idénticos a los del inicio, tanto si la verificación pasa como si falla. **`atime` queda fuera de la comparación.** La memoria está acotada: la copia se lee por tramos, del acta se leen como máximo 65537 bytes y no se lee el contenido de ningún otro archivo.

Devuelve **2** ante cualquier incumplimiento, falta, archivo no legible o argumento inválido. Nunca devuelve 4. Los errores inesperados se propagan.

**`verify` comprueba consistencia, no el éxito ni la durabilidad de una publicación anterior.** Si una ejecución terminó con código 4 sin poder retirar el acta y en el destino quedan solo los dos archivos y son coherentes, `verify` puede devolver 0.

El permiso `0444` es una protección contra descuidos. Ni él ni el hash anterior y posterior demuestran que una conexión fuera de solo lectura: eso lo fija el modo de apertura.

#### PR-6b: `--db-path` y modo gobernado

- Sin `--db-path`, el comportamiento no cambia.
- `--db-path` exige un archivo existente con el esquema requerido; si no, termina sin crear ni modificar nada. **Fuera del modo gobernado no produce recibo y no habilita ningún entrenamiento real.**
- El modo gobernado se activa con `--governed` y exige `--db-path`, `--freeze-record`, `--cutoff-utc`, `--prereg-id`, `--ledger` y `--attempt-dir`; el calibrador exige además `--candidate-registry`.
- Rechaza: una copia incompleta; el mismo archivo que la base viva (dispositivo e inodo); enlaces simbólicos; más de un enlace físico; rutas dentro del repositorio; archivos auxiliares; y un SHA-256 distinto del acta. También `--models-dir`, fracciones no estándar y mínimos inferiores a la política.
- Exige el árbol de Git limpio, incluidos los archivos sin seguimiento. Es una condición sobre el **código**; los archivos de gobierno se comprueban aparte.
- El SHA-256 de la copia se verifica antes de abrirla y después de la última lectura.

#### Apertura de solo lectura (PR-6b)

- Siempre que se pase `--db-path`, gobernado o no, y en el publicador, la base se abre mediante un adaptador nuevo que hereda de `HistoryRepository` sin modificar su módulo.
- El adaptador **no llama a la inicialización del padre**: no ejecuta el esquema, no crea triggers ni migra. Cada conexión usa una URI `file:` con `mode=ro`, construida desde la ruta resuelta y escapada. No usa `immutable=1`, que haría ignorar bloqueos y diarios.
- `batch_write` falla en el adaptador, porque la versión heredada abre su propia conexión de escritura.
- Antes de usarlo se rechazan las copias en WAL y los archivos auxiliares, y se comprueba el esquema requerido en solo lectura.
- Depende del método privado `_connect`; una prueba fija que todos los métodos de escritura fallan.
- El hash anterior y posterior se mantiene como comprobación de que los bytes no cambiaron.

#### Archivos comprometidos en Git

En modo gobernado y en el publicador, el libro, el documento de preregistro y, para el calibrador, el registro candidato deben estar comprometidos. **El árbol limpio no lo demuestra:** esos archivos podrían estar fuera del repositorio o ignorados.

Para cada archivo:

1. Ruta canónica dentro del repositorio del código que se ejecuta: `governance/calibration/ledger.jsonl`, `governance/calibration/preregistrations/<prereg_id>.md` o un archivo directamente en `governance/calibration/candidates/`. `--ledger` debe ser exactamente la primera. La raíz del repositorio no es un argumento de línea de órdenes; solo las pruebas la inyectan.
2. Archivo regular, sin enlaces simbólicos en ningún componente de la ruta.
3. Se fija el commit `C` = `HEAD` al empezar. El árbol de `C` contiene esa ruta como archivo regular, no como enlace. Estar solo en el índice no basta.
4. La ruta no coincide con ninguna regla de exclusión (`check-ignore --no-index`), aunque se haya añadido a la fuerza.
5. Los bytes leídos del disco son idénticos al blob de esa ruta en `C`. No se confía en `git status`.
6. Git se invoca sin las variables de entorno que redirigen repositorio, árbol o índice, y sin objetos de reemplazo.
7. Tras el último uso, y antes del recibo o de publicar, `HEAD` sigue siendo `C` y los bytes siguen iguales.

**Estar en el `HEAD` local no significa estar aceptado en `main`.** El commit puede ser local o de una rama sin fusionar, y PR-6b no exige el ancla en `main`. La evaluación exige otra cosa y no cambia: que las entradas `PREREG_SIGNED`, `SNAPSHOT_FROZEN`, `BASE_TRAINED` y `CALIBRATOR_TRAINED` del intento estén dentro del libro aceptado en `main` u `origin/main`. No examina el commit con el que se entrenó.

#### Corte temporal

- `cutoff_utc` es explícito, en UTC (`Z` o `+00:00`), sin fracciones de segundo y no posterior a `frozen_at_utc`.
- Las marcas de la base se leen como ISO-8601 con desplazamiento cero. Se comparan como instantes, con precisión de microsegundos, sin reescribir la copia. **La igualdad se admite:** marca ≤ corte.
- **Evento candidato:** `event_id` de tenis con al menos una fila en `feature_snapshots` y otra en `event_results`. **Fila participante:** la fila de features elegida como muestra de una partición, junto con su fila de `event_snapshots`.

| Columna | Ausente | Valor posterior al corte |
|---|---|---|
| `event_results.recorded_at` | Aborta | Aborta en cualquier resultado de un evento candidato |
| `event_results.settled_at` | Se admite | Aborta en cualquier resultado de un evento candidato |
| `feature_snapshots.computed_at` | Aborta | Aborta si la fila participa; si no, se cuenta |
| `feature_snapshots.data_cutoff_timestamp` | Aborta | Aborta si participa; si no, se cuenta |
| `event_snapshots.captured_at` | Aborta | Aborta si participa; si no, se cuenta |
| `event_snapshots.event_start_time` | Aborta si participa; si no, rige la exclusión actual del constructor | Aborta si participa; si no, se cuenta |

- **Marcas ambiguas:** en cualquier fila de un evento candidato, participe o no, abortan los valores sin zona horaria, de solo fecha, con desplazamiento distinto de cero, ilegibles o que no sean texto.
- También abortan: dos resultados de un evento con el mismo instante y distinto valor, y un orden textual de `recorded_at` distinto del cronológico (el constructor elige por texto).
- Los resultados de un evento candidato abortan aunque el evento acabara excluido: un resultado posterior puede ser precisamente la causa de la exclusión.
- Al abortar se informan recuentos por columna. Nada se filtra ni se recorta.
- Las filas de features no participantes con valores posteriores se admiten, se cuentan en el recibo y no abortan. Los eventos no candidatos no se examinan.
- **Límite:** se comprueban solo las columnas enumeradas. No se certifica la procedencia temporal de los valores contenidos en `features_json` ni en `normalized_record_json`.

#### Directorio de intento y archivos provisionales

- `--attempt-dir` está fuera del repositorio y contiene `models/`, `receipts/`, `invalid/` y un archivo de bloqueo. Una sola ejecución a la vez; un bloqueo abandonado se retira manualmente.
- Los entrenadores escriben **directamente en su ubicación final**, `models/`, que se les pasa como ruta absoluta resuelta. Así el `file_path` del sidecar apunta desde el principio al archivo definitivo. Ningún sidecar apunta a un temporal ni se reescribe.
- Esos archivos son **provisionales mientras no exista su recibo**.
- El recibo se escribe en un temporal dentro de `receipts/` y se publica sin sobrescribir como `base_run_receipt.json` o `calibrator_run_receipt.json`. Esa publicación es el último efecto.
- El recibo es condición **necesaria** para que las herramientas de PR-6b acepten una salida; además verifican los hashes y las demás reglas.
- La ejecución base exige `models/` vacío. La del calibrador exige que contenga exactamente los archivos del modelo base respaldados por su recibo.

#### Fallos de ejecución

| Situación | Efecto |
|---|---|
| Precondición incumplida | No se escribe nada; código 2 |
| `INSUFFICIENT_HISTORY` | Código 0; sin artefactos ni recibo |
| Fallo tras escribir y antes del recibo (excepción del entrenador, verificación final, escritura del recibo) | Los archivos creados por esa ejecución se mueven a `invalid/<run_id>/`, sin borrar ni sobrescribir; código 2 |
| Excepción inesperada o interrupción capturable | Se intenta el mismo movimiento y la excepción se propaga |
| No se pueden mover todos | Los restantes se quedan donde están; no se borran; código 4 y lista de nombres movidos y no movidos |
| Muerte del proceso o corte de energía | Pueden quedar archivos sin recibo |

- Con cualquier fallo no se imprime un resumen de éxito.
- Un archivo sin recibo nunca es aceptado por PR-6b. La ejecución base y la del calibrador se niegan a continuar si `models/` contiene archivos no cubiertos. La herramienta no los limpia después: o actúa el propietario, o se usa un directorio de intento nuevo para la ejecución base.
- **Un fallo del calibrador no toca el modelo base:** solo mueve archivos que él creó. El recibo base y sus archivos quedan idénticos, y el publicador sigue pudiendo verificarlos aunque queden restos del calibrador.

#### Libro y orden: modelo base

| Paso | Requisitos en el libro | Quién lo exige | Escribe en el libro |
|---|---|---|---|
| 1. Firmar el preregistro y comprometer el libro y el documento | — | `register_entry` (vigente); el compromiso, PR-6b | `PREREG_SIGNED` |
| 2. Congelar la copia | Ninguno | PR-6a | No |
| 3. Ejecución base gobernada | `PREREG_SIGNED` de `--prereg-id`, documento con su hash, `signed_at` y `recorded_at` estrictamente anteriores al inicio; libro y documento comprometidos en `C` | **Nuevo, antes de entrenar** | No |
| 4. Publicador | Las mismas comprobaciones contra el `trained_at` real, con el mismo `C`. **No requiere `SNAPSHOT_FROZEN` ni `BASE_TRAINED`** | **Nuevo, al publicar** | No |
| 5. Registrar el snapshot | `PREREG_SIGNED`; intento sin snapshot; intentos anteriores cerrados; novedad; manifiestos resolubles | `register_entry` (vigente) | `SNAPSHOT_FROZEN` |
| 6. Registrar el modelo base | `SNAPSHOT_FROZEN` coincidente; sin base previa; preregistro anterior a `trained_at`; hashes del manifiesto, sidecar y artefacto | `register_entry` (vigente) | `BASE_TRAINED` |

- Comprobar el preregistro en el paso 3 impide entrenar sin él. Comprobarlo en el paso 4 impide publicar un manifiesto cuyo entrenamiento no lo respete. Ninguna sustituye a la del paso 6.
- El publicador no depende de entradas posteriores a su propio manifiesto.
- Preparar la carga de `SNAPSHOT_FROZEN` no garantiza que el paso 5 la acepte.

#### Libro y orden: calibrador

| Paso | Requisitos en el libro | Quién lo exige | Escribe en el libro |
|---|---|---|---|
| 7. Crear el registro candidato y comprometerlo junto con el libro | Pasos 5 y 6 | PR-6b (compromiso) | No |
| 8. Ejecución gobernada del calibrador | `BASE_TRAINED` coincidente con el registro candidato | `load_candidate_registry` (vigente) | No |
| 8 (además) | `PREREG_SIGNED`; `SNAPSHOT_FROZEN` del intento con `db_sha256` y `cutoff_utc` iguales a los de la ejecución; intento abierto; sin `CALIBRATOR_TRAINED`; libro, preregistro y candidato comprometidos | **Nuevo, antes de entrenar** | No |
| 9. Registrar el calibrador | `BASE_TRAINED`; misma versión base; sin calibrador previo; `trained_at` no anterior al base; sidecar y métricas | `register_entry` (vigente) | `CALIBRATOR_TRAINED` |
| 10. Evaluar | Las cuatro entradas del intento aceptadas en `main`; almacén accesible; misma copia; `models/` | Evaluador (vigente) | Veredicto |

- El calibrador exige además un recibo base válido y que la validación reconstruida sea exactamente la del sidecar base y la del recibo.
- Registra su propio `git_commit`, que será posterior al del modelo base.
- **El flujo completo se ejercita solo con datos sintéticos, y con libro, repositorio Git, directorio de candidatos, almacén y directorio de intento temporales.**

#### Recibo

JSON canónico, de lectura estricta, fuera de Git, sin rutas, listas de `event_id` ni métricas.

| Grupo | Campos |
|---|---|
| Identidad | `schema_version`, `document_type`, `run_id`, `role`, `started_at_utc`, `finished_at_utc` |
| Código | `git_commit` (`C`), `git_tree_clean` (verdadero), `entrypoint` relativo |
| Entorno | Versiones de Python, scikit-learn, NumPy y joblib |
| Datos | `freeze_record_sha256`, `db_sha256`, `db_sha256_before`, `db_sha256_after` (iguales), `cutoff_utc`, `prereg_id` |
| Gobierno | `ledger_sha256`, `prereg_sha256` y, en el calibrador, `candidate_registry_sha256` |
| Parámetros base | `train_fraction`, `validation_fraction`, `min_samples`, `min_partition_events`, `min_snapshot_lead_minutes`, `feature_set_version`, `training_dataset_spec_version` |
| Parámetros calibrador | `cv_folds`, `base_model_version`, `base_run_receipt_sha256`, `attempt_id`, `snapshot_id` |
| Particiones | Conteo e `ids_sha256` de `labeled`, `train`, `validation` y `test`; calibrador, solo `validation` |
| Artefactos | `model_version`, `artifact_sha256`, `metadata_sha256`, `trained_at` |
| Diagnóstico | Exclusiones y filas no participantes posteriores, por columna |

#### Publicador

Por defecto es una **simulación**: verifica, construye e informa, sin escribir en el almacén. Solo `--publish` escribe. El contenido del manifiesto sale del recibo base y de lo reconstruido; no admite por argumento hashes, listas, versiones ni fechas. `--attempt-id` se usa únicamente en la carga propuesta de `SNAPSHOT_FROZEN`.

1. Verifica que el libro y el documento de preregistro están comprometidos en `C`.
2. Lee de forma estricta el acta y el recibo base; el hash del acta coincide.
3. Verifica que la copia está completa, cumple las reglas del modo gobernado y coincide con los hashes del recibo; la abre en solo lectura.
4. Exige el árbol limpio y el `git_commit`, `ledger_sha256` y `prereg_sha256` del recibo.
5. Verifica artefacto y sidecar por SHA-256, sin deserializar.
6. Sidecar y recibo coinciden en versión, `trained_at`, fracción y particiones.
7. Reconstruye el dataset, aplica el corte, particiona con las fracciones por omisión y exige los cuatro hashes.
8. Comprueba el preregistro contra `trained_at`, sin escribir en el libro.
9. Exige `frozen_at_utc` ≤ `started_at_utc` ≤ `trained_at` ≤ `finished_at_utc`.
10. Construye con `build_snapshot_manifest`; serializa con `manifest_bytes()`; exige ≤ 262144 bytes inclusive y pasa `parse_snapshot_manifest_blob`. El entorno del manifiesto es el del recibo más `run_receipt_sha256`.
11. Vuelve a verificar la copia y los archivos comprometidos. Solo con `--publish`: `put`, clave igual al SHA-256 de los bytes y relectura.
12. Entrega la carga de `SNAPSHOT_FROZEN` con `manifest_key` igual a `manifest_sha256`. **No la registra.**

El formato canónico y el tope de PR-5 no cambian.

#### Entregas y archivos

| | PR-6a | PR-6b |
|---|---|---|
| Nuevos | `src/evaluation/dataset_freeze.py`, `scripts/freeze_training_db.py` y sus pruebas | `src/evaluation/training_run_receipt.py`, `src/evaluation/snapshot_publisher.py`, `src/evaluation/readonly_history.py`, `src/evaluation/committed_files.py`, `scripts/publish_snapshot_manifest.py` y sus pruebas |
| Modificados | `governance/calibration/README.md` | Los dos scripts de tenis y sus pruebas, `tests/unit/test_local_filesystem_store.py` (exención por ruta exacta) y `governance/calibration/README.md` |
| Escribe en el almacén | No | Solo con `--publish` |
| No toca | Scripts de entrenamiento, libro, almacén | `HistoryRepository`, módulos de modelos y calibración, evaluador, libro, registro, MLB, `data/` |

PR-6a no contiene código de publicación.

#### Criterios de aceptación

Todos con datos sintéticos y recursos temporales.

**Entrega que cubre cada criterio.** PR-6a: R8 a R17, A1, A2a, A2b, A3a, A4, A5, A6a y A7 a A17. PR-6b: C1 a C11, S1 a S9, L1 a L9, G1 a G15, R1 a R7, A3b y A6b.

**Corte temporal**

| ID | Caso | Resultado esperado |
|---|---|---|
| C1 | Cada columna exactamente igual al corte | Se admite |
| C2 | Cada columna un microsegundo posterior, en fila participante | Aborta sin artefactos; informa la columna |
| C3 | `recorded_at` o `settled_at` posterior en un candidato que acabaría excluido | Aborta |
| C4 | `settled_at` ausente | Se admite |
| C5 | Fila de features no participante posterior | Se admite; recuento correcto en el recibo; mismas particiones |
| C6 | Sin zona, solo fecha, `+02:00`, ilegible o no textual, en cada columna, participe o no | Aborta |
| C7 | `Z` y `+00:00` | Equivalentes; aborta si el orden textual contradice el cronológico |
| C8 | Empate de `recorded_at` con distinto resultado | Aborta |
| C9 | Corte con fracción, sin zona o posterior al congelado | Rechazado |
| C10 | Fecha posterior dentro de `features_json` | No se detecta; la prueba fija el límite |
| C11 | Fallo por corte | La copia queda byte a byte igual |

**Salidas**

| ID | Caso | Resultado esperado |
|---|---|---|
| S1 | Éxito | `file_path` apunta a `models/`; `verify_artifact_sidecar` lo acepta; recibo creado al final |
| S2 | Fallo entre artefacto y sidecar, tras el sidecar, en la verificación final y al publicar el recibo | Sin recibo; archivos nuevos en `invalid/<run_id>/`; código 2 |
| S3 | Archivo movido, verificado desde `invalid/` | `verify_artifact_sidecar` lo rechaza |
| S4 | Fallo al mover el primero o el segundo | Nada borrado; código 4; lista exacta |
| S5 | Proceso terminado sin limpieza | PR-6b rechaza los archivos y la reanudación |
| S6 | Cada fallo anterior durante el calibrador | Archivos y recibo base idénticos; el publicador aún los acepta |
| S7 | Recibo ya existente, `models/` no vacío o bloqueo tomado | Rechazo sin escribir |
| S8 | `--db-path` sin `--governed` | Sin recibo; el publicador rechaza el resultado |
| S9 | Sin `--db-path` | Las pruebas actuales pasan sin cambios |

**Libro y orden**

| ID | Caso | Resultado esperado |
|---|---|---|
| L1 | Base sin preregistro, documento alterado o firma no anterior al inicio | No se entrena ni se escribe |
| L2 | Publicador con un libro que solo tiene `PREREG_SIGNED` | Funciona |
| L3 | Publicador con `trained_at` no posterior a la firma | Nada se publica |
| L4 | Simulación | El almacén no cambia |
| L5 | `--publish` y luego los pasos 5 y 6 | Ambos registros aceptados |
| L6 | Paso 6 antes del 5 | Rechazado; libro intacto |
| L7 | Calibrador sin `BASE_TRAINED`, con otro `db_sha256` o corte, intento cerrado o calibrador ya registrado | No se entrena ni se escribe |
| L8 | Pasos 1 a 10 en un repositorio temporal | Resultado esperado del evaluador, o bloqueo por `SafeLoadRequiredError` |
| L9 | Tras todo el flujo | Libro, almacén y `data/` reales intactos |

**Archivos comprometidos** (con el árbol limpio salvo indicación; en G1 a G9 no se entrena ni se escribe nada)

| ID | Caso | Resultado esperado |
|---|---|---|
| G1 | Libro externo con los mismos bytes | Rechazado |
| G2 | Libro en la ruta canónica, ignorado y sin comprometer | Rechazado |
| G3 | Libro comprometido en otra ruta | Rechazado |
| G4 | Archivo ignorado, añadido a la fuerza y comprometido | Rechazado |
| G5 | Documento de preregistro externo, ignorado o sin rastrear | Rechazado |
| G6 | Registro candidato externo, ignorado o sin rastrear | Rechazado |
| G7 | Cada archivo modificado y marcado `assume-unchanged` o `skip-worktree` | Rechazado por diferencia de bytes |
| G8 | Archivo solo en el índice (árbol no limpio) | La comprobación de archivo lo rechaza por sí sola |
| G9 | Enlace simbólico en el archivo o en un directorio | Rechazado |
| G10 | Variables de Git que apuntan a otro repositorio, u objeto de reemplazo | No alteran el resultado de la comprobación |
| G11 | `HEAD` o los bytes cambian durante la ejecución | Sin recibo; salidas a `invalid/` |
| G12 | G1 a G9 en el publicador, también con `--publish` | El almacén no cambia |
| G13 | Libro y preregistro comprometidos solo en un commit local, sin fusionar | La ejecución base sintética los admite: PR-6b no exige `main` |
| G14 | Evaluación cuando alguna de las cuatro entradas del intento no está en el libro de `main` u `origin/main`, aunque esté comprometida localmente | La evaluación la rechaza |
| G15 | Las cuatro entradas aceptadas en la base y el `git_commit` del recibo sin fusionar | La evaluación no lo detecta; la prueba fija el límite |

**Solo lectura**

| ID | Caso | Resultado esperado |
|---|---|---|
| R1 | Apertura y reconstrucción con permisos `0444` y `0644` | Bytes y listado idénticos |
| R2 | Cada método de escritura, incluido `batch_write` | Falla; bytes iguales |
| R3 | Base a la que falta cualquiera de los 12 objetos del esquema requerido, o con alguno de definición distinta | Falla; no se crea ni se repara nada |
| R4 | Ruta inexistente | Falla; no se crea |
| R5 | Copia en WAL o con auxiliares | Rechazada antes de abrir SQLite; archivos intactos |
| R6 | Misma copia con el adaptador y con `HistoryRepository` | Mismo dataset |
| R7 | Ruta con espacios, `?` y `#` | Abre el archivo pedido |
| R8 | Verificación de PR-6a, correcta y fallida, también con `atime` distinto | Bytes, listado y metadatos comparados idénticos; `atime` no se compara |
| R9 | Origen en WAL con una transacción **confirmada** que sigue solo en el WAL | La copia la incluye, no es WAL y no tiene auxiliares |
| R10 | Origen en WAL y en `delete` con una transacción **sin confirmar** abierta, sin bloqueo exclusivo en `delete` | La copia incluye lo confirmado y excluye lo no confirmado |
| R11 | Origen en `delete` con un bloqueo exclusivo que dura más que la espera máxima, con reloj inyectado | Código 2 al vencer; limpieza; no queda destino; origen intacto |
| R12 | Origen que no se puede abrir en `mode=ro` | Falla sin publicar y sin abrirlo en escritura |
| R13 | Bloqueo liberado antes del máximo, y paso que termina cuando el reloj ya lo ha superado | La copia termina |
| R14 | Escenario controlado en `delete`: un escritor activo confirma cinco transacciones, una en cada uno de los cinco primeros avisos de ocupado, y readquiere el bloqueo exclusivo salvo tras la última; reloj por debajo del máximo | La copia termina e incluye las cinco. No promete terminar con cualquier carga |
| R15 | Origen con un diario pendiente de recuperar | Código 2; origen y diario intactos |
| R16 | Registro de todas las conexiones al origen | Solo URI con `mode=ro`; ningún reintento en escritura |
| R17 | Prueba controlada: origen en WAL con su `-wal`, exista o no el `-shm`, **sin escritor concurrente** | La herramienta no cambia el archivo principal ni el `-wal`; SQLite puede crear o modificar el `-shm` |

**Copia y acta**

| ID | Caso | Resultado esperado |
|---|---|---|
| A1 | Éxito | Exactamente dos archivos; copia en `0444` con un solo enlace físico; `verify` devuelve 0 |
| A2a | Fallo al escribir, sincronizar, enlazar o retirar temporales tras enlazar la copia, sin colisión de nombre y con limpieza lograda (incluida la retirada del acta si esta ejecución ya la había enlazado) | Copia intacta, sin `freeze_record.json`, código 4 |
| A2b | Fallo tras enlazar el acta y no se puede retirar | Código 4; se informa qué quedó; no se declara éxito |
| A3a | `verify` sobre la copia de A2a | Código 2 sin cambiar nada |
| A3b | Modo gobernado y publicador sobre la copia de A2a | La rechazan sin cambiarla |
| A4 | Reintento sobre el mismo destino | Código 2; mismos bytes e inodo; no aparece nada nuevo |
| A5 | Reintento con destino nuevo | Éxito; la copia incompleta no cambia |
| A6a | Proceso terminado entre la copia y el enlace del acta | `verify` devuelve 2; el reintento sobre ese destino, 2 |
| A6b | Modo gobernado y publicador en el estado de A6a | La rechazan sin cambiarla |
| A7 | Acta truncada, no canónica, con claves duplicadas, de más o de menos, de más de 65536 bytes, o que no coincide con la copia | `verify` devuelve 2 |
| A8 | Acta sin copia | `verify` devuelve 2; el reintento sobre ese destino, también |
| A9 | Fallo antes de enlazar la copia, con limpieza lograda | No queda destino; reintentar en él funciona |
| A10 | Destino dentro del repositorio, directo o a través de un enlace | Código 2; no se crea nada |
| A11 | Destino existente (directorio vacío, archivo, enlace o enlace roto) y colisión al enlazar un archivo | No se reemplaza nada. Si la colisión es al enlazar el acta, con `frozen.db` ya publicada: la copia y el archivo ajeno se conservan sin cambios; código 4 y aviso de que esta ejecución no publicó su acta |
| A12 | Archivo ajeno, auxiliar o temporal en el destino | `verify` devuelve 2 |
| A13 | `frozen.db` sin `0444`, con dos enlaces o sustituido por un enlace simbólico | `verify` devuelve 2 |
| A14 | Git no disponible o consulta fallida | Código 2; no se crea nada |
| A15 | Árbol sucio | Éxito con `git_tree_clean` falso |
| A16 | Falta un objeto del esquema requerido, o su definición es distinta, al congelar o al verificar | Código 2 |
| A17 | Base con tablas ajenas al flujo | Figuran en `table_rows` |

#### Requisitos sin respaldo en el código actual

| # | Requisito | Situación actual | Consecuencia |
|---|---|---|---|
| 1 | Que nadie acepte una salida sin recibo | `register_entry`, el evaluador y los cargadores no conocen recibos | Solo se garantiza en PR-6b |
| 2 | Saber qué archivos creó una ejecución | Los entrenadores no lo informan si fallan a medias | Comparar el listado antes y después, con bloqueo: código nuevo |
| 3 | Limpieza ante cualquier fallo | Escritura directa, sin atomicidad | Una muerte brusca deja restos |
| 4 | Preparar salidas en un temporal | Exigiría reescribir `file_path` o cambiar los módulos de modelos | Se escribe en la ubicación final |
| 5 | Comprobar el corte | No existe función; el constructor no expone todas las filas ni columnas | Verificador nuevo, acoplado a su regla de selección |
| 6 | Abrir en solo lectura | `HistoryRepository` ejecuta el esquema al abrir | Adaptador nuevo, dependiente de `_connect`; queda una ventana entre comprobar y abrir |
| 7 | Preregistro antes de entrenar | Los scripts no lo comprueban. Parece componible con `verify_registered_files` (solo entradas de preregistro) y `verify_prereg_precedes_training` | Deducido del código; no probado |
| 8 | Probar el orden real | `signed_at` y `recorded_at` los declara quien registra | PR-6b no lo demuestra ni exige el ancla en `main` antes de entrenar |
| 9 | Comparar un archivo con `C` | No hay función pública; la de Git de la gobernanza es privada | Código nuevo |
| 10 | «Fuera del repositorio» como en D3 | La función es privada del módulo del almacén | Duplicarla o exponerla amplía los archivos tocados |
| 11 | Rechazar la base viva | Solo se conoce `DB_PATH` de este árbol | No detecta copias manuales ni bases de otros árboles; exigir el acta lo mitiga |
| 12 | Validación exacta del calibrador | El entrenador filtra sin exigir todos los identificadores | La garantía existe solo a través del script gobernado |
| 13 | Copia desde un origen en WAL o bloqueado | En sondas sintéticas: la copia de un origen WAL queda en WAL; tras convertirla puede quedar un `-shm`; no se abrió en `mode=ro` una base en WAL sin su `-wal`; un backup por tramos no terminó con escrituras concurrentes; y `mode=ro` creó o modificó el `-shm` del origen | Convertir, publicar solo el archivo principal, copiar en un paso, limitar la espera por bloqueos sin prometer un límite total y admitir el efecto sobre `-shm` |
| 14 | Evaluar respetando el corte y el recibo | El evaluador no comprueba ninguno y abre la copia con `HistoryRepository` | Queda en el pendiente «Recibo y libro» |

#### Límites

- El recibo no está firmado y lo emite el proceso que describe. Muestra coherencia entre archivos; **no es una prueba independiente** de que se entrenara con esa copia.
- No sustituye la cadena del libro, el ancla en `main` ni la evaluación.
- La comprobación contra Git acredita que los bytes están en un commit local, no quién lo hizo, cuándo, ni que `main` lo haya aceptado.
- Las marcas del libro las declara quien registra; el reloj es local.
- Las funciones actuales vuelven a leer el libro y el registro candidato desde disco. Verificar antes y después no detecta un cambio revertido entre ambas lecturas, ni en esos archivos ni en la copia.
- La garantía de vínculo es de la herramienta, no del almacén: quien pueda escribir en él puede publicar otros bytes, y el lector de PR-5 solo valida su contenido.
- La copia y el almacén locales no son duraderos.
- `verify` acredita que la copia y el acta son coherentes en ese momento, no que la publicación terminara con éxito ni que sea duradera.
- Ni la aprobación de D13 y D19 ni la fusión de PR-6a o PR-6b autorizan congelar datos reales, publicar en el almacén real, registrar un `SNAPSHOT_FROZEN`, entrenar, hacer alcanzable `ELEGIBLE` ni iniciar el Tramo 5A.

---

## 9. Puntos de parada humana

- Tras cada PR: auditoría de solo lectura del PR, merge manual, sincronización de `main` y cierre documental
  en `CONTINUITY.md`.
- **Antes de PR-1:** auditoría de solo lectura del repositorio y confirmación del alcance y de las decisiones
  delegadas (§3).
- **Antes de cerrar PR-1:** D18, ya resuelta a favor de PR-1b (ver §2).
- **Antes de PR-1b:** decidir D11. PR-1b se implementó y se fusionó (PR #26) con pruebas sintéticas antes de esa decisión; la propuesta de D11 está en §2 y no la dio por decidida la fusión de PR-1b.
- **Antes de PR-2:** D6 y D20 resueltas (ver §2) y D12 confirmada para los metadatos nuevos.
- **Antes de PR-3:** D8 y D16 decididas para el alcance de PR-3 (ver §2). Los pendientes de D8 (§4: retirar un modelo sano, agrupar otros deportes y requisitos de la referencia del calibrador) no se deciden con esa aprobación y no forman parte del alcance de PR-3.
- **Antes de PR-4:** D14 decidida (ver §2). D22 sigue pendiente y no forma parte del alcance de PR-4.
- **Antes de PR-6a y PR-6b:** D13 y D19 decididas; autorización y auditoría para cada uno.
- **Antes de PR-7:** decidir D11 (propuesta en §2; decidida al fusionarse ese cambio, con los pendientes de §4), D15 y D1, la obligatoriedad del modo gobernado y la circularidad de hashes (§4).
- **Antes de que PR-7 publique modelos nuevos:** definir la representación de los metadatos de inferencia (ver §4). D14 no aprueba un esquema v2.
- **Antes de PR-8, PR-9 y PR-B:** autorización explícita y específica de cada uno (D21, D22, D23).
- **Siempre aparte:** el desbloqueo del entrenamiento y del Tramo 5A es una decisión humana explícita y
  separada; ningún PR de esta secuencia la implica.

---

## 10. Declaración explícita

**PR-0 no implementa almacenamiento, no publica artefactos, no cambia cargadores y no desbloquea el
entrenamiento ni el Tramo 5A.** Tampoco autoriza evaluación real, promoción, que `ELEGIBLE` sea alcanzable,
cableado productivo ni el uso del conjunto test. El entrenamiento y el Tramo 5A permanecen **BLOQUEADOS** por
las razones ya documentadas en `CONTINUITY.md` §0.38–§0.44.

---

## 11. Datos no verificados

- Qué medio de respaldo independiente existe (D11): el SanDisk cifrado PME-Backup, probado con datos
  sintéticos el 2026-12-06 (§2); no se verificó con datos reales ni la recuperación desde otro equipo. Si existe
  alguna infraestructura de nube: ningún documento la declara, pero no se ha podido comprobar.
- Qué LaunchAgents están cargados en este momento (solo se revisaron sus plantillas y archivos instalados).
- El esfuerzo de adaptar la construcción del dataset a un extracto (D13): no medido.
- Que el cargador MLB sin guardián sea explotable: deducido de leer el código, no probado.
- Que dos entrenamientos en el mismo segundo se sobrescriban: deducido del código, no observado.
- Las secciones históricas de `CONTINUITY.md` anteriores a §0.38 se revisaron solo por palabras clave.
