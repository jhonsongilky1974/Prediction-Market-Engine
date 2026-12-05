# DOCUMENTO MAESTRO DE CONTINUIDAD — Prediction-Market-Engine (Fase 2)

Generado: 2026-07-23. Actualizado: 2026-07-24 (cierre de la subfase de
automatización 0c/0d y del Paso 5a). Actualizado: 2026-07-26 (cierre del
Paso 5b, Bloques 1-5). Actualizado: 2026-07-26 (cierre del Paso 7 —
Quality Score / Incertidumbre). Actualizado: 2026-07-26 (cierre del
Paso 6 — Elo simple MLB / Baseline 2). Actualizado: 2026-07-26 (cierre del
Paso 8 — EDGE_YES/EDGE_NO + Expected Value). Actualizado: 2026-07-26
(cierre del Paso 9 — Backtesting: dataset + walk-forward splitter +
metrics). Actualizado: 2026-07-26 (cierre del Paso 10 — Comparación de
baselines: Baseline 0 vs 1 vs 2). Actualizado: 2026-07-26 (cierre del
Paso 11 — Baseline de tenis: features + infraestructura de modelo +
sincronización de resultados). Actualizado: 2026-07-26 (cierre del
Paso 12 — Esquema de señal: SignalInputs + SignalType/Side, sin lógica de
umbral). Actualizado: 2026-07-26 — CIERRE FORMAL DE FASE 2. **Actualizado
de nuevo: 2026-07-26 — Validación Institucional post-cierre y corrección
de un defecto de aislamiento de tests (ver §0.1).** **Actualizado de
nuevo: 2026-07-30 — Auditoría contractual y arquitectónica completa del
Plan Maestro de Fase 3, documental, sin implementación (ver §0.2).**
**Actualizado de nuevo: 2026-07-30 — Aprobado FASE3_EXECUTION_PLAN.md e
implementado el Paso 3.0 de Fase 3 (andamiaje de contratos), primer
código real de Fase 3 (ver §0.3).** **Actualizado de nuevo: 2026-07-30 —
Rectificado un contrato del Paso 3.0 (§0.3.1) e implementado el Paso 3.1
(Calibration Layer, sin entrenar) (ver §0.4).** **Actualizado de nuevo:
2026-07-30 — Implementado el Paso 3.2 de Fase 3 (Payoff Model) (ver
§0.5).** **Actualizado de nuevo: 2026-07-30 — Implementado el Paso 3.3
de Fase 3 (Evidence Engine) (ver §0.6).** **Actualizado de nuevo:
2026-07-30 — Implementado el Paso 3.4.1 de Fase 3 (Policy Engine —
Eligibility) (ver §0.7).** **Actualizado de nuevo: 2026-07-30 —
Implementado el Paso 3.4.2 de Fase 3 (Policy Engine — Hard Block Rules)
(ver §0.8).** **Actualizado de nuevo: 2026-07-30 — Implementado el Paso
3.4.3 de Fase 3 (Policy Engine — Hard Hold Rules) (ver §0.9).**
**Actualizado de nuevo: 2026-07-30 — Implementado el Paso 3.4.4 de Fase 3
(Policy Engine — Soft Score) (ver §0.10).** **Actualizado de nuevo:
2026-07-31 — Implementado el Paso 3.4.5 de Fase 3 (Policy Engine —
Decision + Manifest + Validation), CIERRA EL PASO 3.4 COMPLETO (ver
§0.11).** **Actualizado de nuevo: 2026-07-31 — Implementado el Paso 3.5
de Fase 3 (Opportunity Lifecycle + persistencia) (ver §0.12).**
**Actualizado de nuevo: 2026-07-31 — Implementado el Paso 3.6 de Fase 3
(Explainability Engine), con una adición contractual correctiva
(`ExplanationOutput`) (ver §0.13).** **Actualizado de nuevo: 2026-07-31
— Implementado el Paso 3.7 de Fase 3 (Analysis Health), con una
rectificación al invariante del Principio 5 en `CONTRACTS_FASE3.md` §5
(ver §0.14).** **Actualizado de nuevo: 2026-07-31 — Implementado el Paso
3.8 de Fase 3 (Evaluation & Learning Framework, andamiaje con fixtures
sintéticos) (ver §0.15).** **Actualizado de nuevo: 2026-07-31 — Paso 3.9
declarado innecesario por hallazgo arquitectónico; CIERRE DEL ROADMAP
REQUIRED FOR PHASE 3 (ver §0.16).** **Actualizado de nuevo: 2026-07-31 —
RESUELTA LA DECISIÓN PENDIENTE D-2 (mapeo participante↔YES de Kalshi):
primera modificación de código de Fase 1/2 en todo el proceso de Fase 3,
autorizada explícitamente (ver §0.17).** **Actualizado de nuevo:
2026-07-31 — INVESTIGADA Y REENCUADRADA (no resuelta) la DECISIÓN
PENDIENTE D-3 (fórmula de fees reales de Kalshi): infraestructura
preparada, `net_ev_status` permanece `UNKNOWN` a la espera de
verificación contra la fuente primaria (ver §0.18).** **Actualizado de
nuevo: 2026-08-01 — Investigado D-1: contradicción operacional
encontrada y corregida (el LaunchAgent estaba cargado en `launchd`,
contradiciendo la documentación); diseñada e implementada la Política de
Retención de Datos (`DATA_RETENTION_POLICY.md`) con su mecanismo
(`scripts/data_maintenance.py` + LaunchAgent propio); RESUELTA LA
DECISIÓN PENDIENTE D-1: ambos LaunchAgents (captura histórica +
mantenimiento) reactivados y confirmados en ejecución permanente (ver
§0.19). **Cierra la última decisión pendiente de Fase 3 — D-1/D-2
resueltas, D-3 reencuadrada y documentada como dependencia externa.**
**Actualizado de nuevo: 2026-08-01 — CIERRE FORMAL DE FASE 3, aprobado
por el usuario (ver §0.20 y [`FASE3_CIERRE_FINAL.md`](FASE3_CIERRE_FINAL.md)).**
**Actualizado de nuevo: 2026-08-01 — Auditoría de Fase 4 y
[`FASE4_EXECUTION_PLAN.md`](FASE4_EXECUTION_PLAN.md) (borrador, Revisión
2 con Coverage Gate + auditoría de calidad de labels). Aprobados D-4A,
D-4B y el alcance de §4/§5; implementado el Paso 4.0A (backfill puntual
de `event_results`, D-4A resuelta) — ver §0.21.** **Actualizado de
nuevo: 2026-08-01 — Implementado el Paso 4.0B (sincronización continua
de `event_results` vía nuevo `scripts/sync_results.py` + LaunchAgent
`local.prediction-market-engine.sync-results`, D-4B resuelta) — ver
§0.22.** **Actualizado de nuevo: 2026-08-01 — Implementado el Paso 4.1
(orquestador captura → Policy Engine → `OpportunityRepository`, nuevo
paquete `src/orchestration/`, wiring en `run_e2e.py`) — ver §0.23.
`opportunities`/`opportunity_evaluations` con filas reales
por primera vez en `data/engine.db`, verificado por SQL, `ENTER` nunca
aparece (esperado, D-3 sin resolver).** **Actualizado de nuevo:
2026-08-01 — Implementado el Paso 4.2 (GATE-0 + Coverage Gate,
`src/evaluation/gate_report.py` + `scripts/check_training_gates.py`) —
ver §0.24. Primera evaluación real: MLB Elo y clasificador de tenis ya
cumplen GATE-0 de volumen bruto (no autoriza entrenar); clasificador
MLB (N=300) sigue lejos.** **Actualizado de nuevo: 2026-08-01 —
Implementado el Paso 4.2.1 (auditoría de calidad de labels,
`src/evaluation/label_quality_audit.py`, extiende
`scripts/check_training_gates.py`) — ver §0.25. Sin anomalías reales
encontradas en producción hoy (0 conflictos, 0 duplicados, 0 mismatches
de sport).** **Actualizado de nuevo: 2026-08-01 — Implementado el Paso
4.3: PRIMER MODELO REAL DEL PROYECTO entrenado y en producción
(`tennis_baseline_logreg_v1_20260801T184245Z`, `data/models/` ya no
vacío) — ver §0.26. Autoauditoría previa encontró y corrigió una fuga
de datos real en `split_dataset_temporally` (120/120 eventos de tenis
se solapaban entre train/validation antes del fix, verificado contra
producción) y un falso positivo en `GATE-0[mlb_elo]` del Paso 4.2.
Orquestador confirmado usando `p_model_yes` real por primera vez
(verificado por SQL); `ENTER` sigue sin aparecer (D-3). Sin avanzar a
ningún paso posterior, a la espera de aprobación explícita.**
**Actualizado de nuevo: 2026-08-01 — Diseñada e implementada la
calibración real (Platt scaling) del modelo de tenis — ver §0.27.
Resultado real (`GroupKFold` out-of-fold, 120 muestras/24 eventos):
calibrar EMPEORA el modelo (`ece` 0.137 vs. 0.068 crudo) — criterio de
aceptación no cumplido, el cableado de producción se revirtió antes de
que el LaunchAgent horario lo recogiera. Infraestructura lista pero
inactiva. Corregido de paso un hueco real (`build_signal_inputs` nunca
consumía `CalibrationOutput`) y un hueco de carga (`load_latest_tennis_artifact`
no leía 9 campos ya persistidos desde el Paso 4.3). D-3/MLB siguen
bloqueados por factores externos, sin fecha. Suite en 1002. Sin avanzar
a la Fase 5, a la espera de aprobación explícita del informe.**
**Actualizado de nuevo: 2026-08-01 — Cierre formal de Fase 4
(`FASE4_CIERRE_FINAL.md`) e implementada la Fase 5: servicio HTTP
FastAPI (`src/api/`, endpoint `GET /analyze/{ticker}`) — ver §0.28.
Reutiliza `run_mlb_pipeline`/`run_tennis_pipeline`/`run_decision_pipeline`
(Fase 1-4) sin modificarlos, verificado por `git diff --stat` que
ningún archivo fuera de `src/api/`/tests/docs se tocó. Robinhood no
está integrado (solo Kalshi); `P_consensus_no_vig` siempre `null`
(capa nunca construida, Fase 2). Dos bugs reales corregidos en pruebas
contra APIs en vivo (`staleness_seconds`/`data_freshness_seconds`
negativos por capturar `now`/`analysis_timestamp` demasiado temprano).
Hallazgo de latencia real (tenis >5min con SofaScore activado)
reportado y resuelto con aprobación explícita del usuario
(`enrich_sofascore=False` solo en la vía en vivo). Suite en 1024.**
**Actualizado de nuevo: 2026-08-03 — Mapeador Robinhood → Kalshi
(`src/api/robinhood_mapper.py`, módulo interno, sin endpoint HTTP en
ese paso) — ver §0.29. (Esta línea se añadió retroactivamente en el
Paso 0.30 -- se omitió en el commit original de §0.29, un gap real de
la Regla 5, dejado constatado en vez de ocultado.)**
**Actualizado de nuevo: 2026-08-03 — Implementado `POST /map/robinhood`
(`src/api/main.py`/`schemas.py`) — expone el mapeador vía HTTP sin
duplicar su lógica, ver §0.30. Suite en 1057.**
**Actualizado de nuevo: 2026-08-03 — Fix de causa raíz: `/analyze`
devolvía 404 tras un mapeo Robinhood exitoso (`occurrence_datetime` de
Kalshi no es start_time pre-evento) — ver §0.31. Suite en 1076.**
**Actualizado de nuevo: 2026-08-03 — Auditoría completa del flujo
Robinhood→Kalshi→`/analyze`: 3 fixes reales de bajo riesgo (tolerancia
de tenis en el mapeador, consistencia de mapas serie→deporte,
constante duplicada) + hallazgo mayor de tenis documentado sin
corregir (evidencia insuficiente, requiere sesión dedicada) — ver
§0.32. Suite en 1077.**
**Actualizado de nuevo: 2026-08-03 — Revisión arquitectónica final
(sin cambios de código) y CIERRE FORMAL DE FASE 5 — ver §0.33 y
`FASE5_CIERRE_FINAL.md`. Riesgo nuevo documentado (R1: el fix de
§0.31 no contempla partidos pospuestos, sin evidencia de impacto
real). Veredicto: flujo MLB listo para la siguiente fase, tenis no.**
**Actualizado de nuevo: 2026-08-10 — Cerrado el blocker de tenis
documentado como hallazgo real de fallo en §0.32/§0.33 (R2/H4):
tolerancia de matching específica por ronda (330min en Cuartos de
Final/Semifinal/Final/Clasificatorias, 240min sin cambios en Round Of
128/64/32/16) + corrección de orientación de lado del mercado para
ambos participantes de un mismo evento — ver §0.34. Validado E2E real
contra ambos lados de Merida vs Tien y Jodar vs Fils. Suite en 1108.
MLB sin cambios. Commit publicado: `5352c0586537ba9b976519031a2e0eb56263c646`.**
**Actualizado de nuevo: 2026-08-15 — CIERRE FORMAL DEL TRAMO 1 (resolver
estructural de pares para tenis, Qualifying + Group Stage): investigado
y resuelto el caso real Faria vs Wu (12 ago) dejado abierto por §0.34,
implementado `src/matching/tennis_pair_matcher.py`, validado E2E real
vía Robinhood → extensión → backend (Halys vs de Minaur), auditoría
empírica de Tramo 2 (1237 casos reales, 0 desempates justificados) y de
cobertura NOT_FOUND (99.65% cobertura parcial de Kalshi, 0% defecto de
matching) — ver §0.35. Suite en 1151. MLB sin cambios. Commit publicado
e integrado en `origin/main`: `734e081a5d4c0e14c636c34621ce431b39dc6a57`.**
**Actualizado de nuevo: 2026-08-22 — CIERRE FORMAL DE FASE 6 (Tramos
1-4): Position Management semi-automática, estrictamente advisory/
human-in-the-loop, cero ejecución real contra Robinhood — ver §0.36.
Núcleo de dominio + persistencia SQLite (Tramo 1), API FastAPI advisory
(Tramo 2), integración visual con browser-extension (Tramo 3), y dos
fixes reales encontrados en validación E2E real: batch transaction de
persistencia de tenis (~62s → <200ms) y fix del listener async de
`background.js` ("message port closed") (Tramo 4). Auditado en 10
puntos (scope de commits/archivos, ausencia de instrumentación
residual, cero capacidad de ejecución/credenciales, neutralidad
funcional del batch fix, no regresión) con veredicto GO antes de
autorizar merge. PR #4 fusionado en GitHub por el usuario
(`feat/phase6-position-management-core` → `main`, merge commit
`d0141f8214e173fc453c76ccb297e19549bc6bab`), `main` local actualizado
por fast-forward y verificado idéntico a `origin/main`, rama local y
rama remota ya fusionadas eliminadas. Suite completa: 1369 passed, 0
failed. MLB y matching sin cambios. Tramo 5 NO autorizado.**
**Actualizado de nuevo: 2026-10-02 — CIERRE FORMAL DEL TRAMO 5B
(Position Management Advisory): capa nueva `src/advisory/` stateless y
de solo lectura sobre Position Management (Tramo 1-4, sin cambios),
auditada en 3 rondas (implementación, corrección post-auditoría,
verificación final de PR) y fusionada vía PR #6 — ver §0.37. Tramo 5A
(probabilidad conservadora / `ev_net_strength`) sigue bloqueado, sin
datos de calibración suficientes.**
Propósito: única fuente de verdad para continuar este proyecto en una
conversación nueva, sin acceso al historial de chat.

## 0.2 Auditoría del Plan Maestro de Fase 3 (2026-07-30, documental, sin implementación)

El usuario pidió una auditoría contractual y arquitectónica completa de
21 principios + 9 correcciones (A-I) propuestos para Fase 3 (Policy
Engine, Model Pipeline con calibración, Evidence/Explainability Engine,
Opportunity Lifecycle, Evaluation & Learning Framework, Shadow Mode),
corregirlos, consolidarlos y dejarlos listos para implementación
institucional — **sin implementar Fase 3 todavía, sin tocar `src/`, sin
entrenar modelos, sin mover `v2.0-baseline`**.

Verificación previa: `HEAD` de `phase-2-dev` coincide exactamente con
`v2.0-baseline` (`git diff --stat v2.0-baseline HEAD` vacío), 498 tests
en verde, `data/models/` con únicamente `.gitkeep`. No existía ningún
documento previo de Fase 3 en el repositorio — el "Plan Maestro"
auditado es el conjunto de principios entregado en la propia tarea de
auditoría, no un documento preexistente.

**Documentos generados** (todos nuevos, ninguno reemplaza documentación
de Fase 2):

- [`PLAN_MASTER_FASE3.md`](PLAN_MASTER_FASE3.md) — 21 principios y 9
  correcciones consolidados, matriz REUTILIZAR/EXTENDER/CREAR/DEPRECAR/
  FUERA DE ALCANCE, 3 decisiones pendientes (D-1/D-2/D-3).
- [`ARCHITECTURE_FASE3.md`](ARCHITECTURE_FASE3.md) — árbol modular
  propuesto, flujo de datos, reglas de dependencia entre módulos nuevos.
- [`CONTRACTS_FASE3.md`](CONTRACTS_FASE3.md) — los 16 contratos de datos
  pedidos, campos, invariantes, versionado.
- [`POLICY_ENGINE_SPEC.md`](POLICY_ENGINE_SPEC.md) — Hard Block/Hold
  Rules, Soft Score sin compensación de mínimos críticos, Policy
  Validation.
- [`MODEL_PIPELINE_SPEC.md`](MODEL_PIPELINE_SPEC.md) — arquitectura
  jerárquica de P_model, Calibration Layer.
- [`EVIDENCE_EXPLAINABILITY_SPEC.md`](EVIDENCE_EXPLAINABILITY_SPEC.md) —
  Evidence Engine y Explainability Engine, separados.
- [`EVALUATION_LEARNING_SPEC.md`](EVALUATION_LEARNING_SPEC.md) —
  framework de evaluación de 5 dimensiones.
- [`TEMPORAL_REPRODUCIBILITY_SPEC.md`](TEMPORAL_REPRODUCIBILITY_SPEC.md)
  — integridad temporal, reproducibilidad, tests de fuga.
- [`SHADOW_MODE_AND_PROMOTION_GATES.md`](SHADOW_MODE_AND_PROMOTION_GATES.md)
  — release path de 5 etapas, gates cuantificables, GATE-0 de datos.
- [`IMPLEMENTATION_ROADMAP_FASE3.md`](IMPLEMENTATION_ROADMAP_FASE3.md) —
  10 pasos reversibles (F3-0 a F3-9), clasificados REQUIRED/RECOMMENDED
  LATER/REJECTED AS PREMATURE.
- [`FASE3_AUDIT_REPORT.md`](FASE3_AUDIT_REPORT.md) — informe de auditoría
  de 15 secciones, conclusión **CONDITIONAL GO**.

**Hallazgo principal de la auditoría**: `FASE2_CIERRE_FINAL.md §7` ya
documentaba un orden de dependencia (reactivar captura histórica →
resolver mapeo participante↔YES → configurar `ODDS_API_KEY` → recién
entonces diseñar clasificación ENTER/WATCH/PASS) que los 21 principios de
Fase 3, tal como fueron propuestos, no hacían explícito como bloqueante.
La auditoría formaliza esto como **GATE-0**
(`SHADOW_MODE_AND_PROMOTION_GATES.md` §2) y como 3 **decisiones
pendientes** (D-1: reactivar LaunchAgent; D-2: resolver mapeo
participante↔YES; D-3: fórmula de costos reales en el Payoff Model) que
bloquean estructuralmente cualquier `ENTER` real — ninguna se resuelve en
esta auditoría, todas quedan explícitas en
`PLAN_MASTER_FASE3.md` §8 y `FASE3_AUDIT_REPORT.md` §13.

3 huecos de contrato reales encontrados y resueltos sin romper Fase 2
(detalle en `FASE3_AUDIT_REPORT.md` §6): colisión de nombre `ModelOutput`
(ya existe una clase vacía con ese nombre en `src/models/schemas.py`,
resuelto por composición `PModelOutput`+`CalibrationOutput`, sin tocar
`schemas.py`); categoría de Hard Rule faltante para la Ambigüedad #2 de
Fase 2 (`unresolved_side_mapping`, añadida a `HARD_HOLD_WATCH`);
definición de `selection_id` (Kalshi no expone uno, se define
determinísticamente como `f"{market_id}:{side.value}"`).

**Conclusión**: CONDITIONAL GO — la especificación completa (contratos,
arquitectura, Policy Engine, Payoff Model, Calibration Layer sin
entrenar, Evidence/Explainability, Opportunity Lifecycle, andamiaje de
Evaluation Framework) está lista para implementarse con fixtures/tests,
sin histórico real. La puesta en producción de cualquier etapa que
requiera calibración real, backtesting real o shadow mode real permanece
bloqueada por D-1/D-2/D-3, sin resolver.

**Cero cambios en `src/`, cero modelos entrenados, `v2.0-baseline` sin
mover.** Verificación final (498 tests, `data/models/` limpio, `git diff
--stat`/`git status`) documentada en el commit de esta auditoría — ver
`git log` para el hash exacto.

## 0.3 Fase 3 — Paso 3.0: Andamiaje de contratos (2026-07-30, primer código real de Fase 3)

Tras aprobar la auditoría (§0.2, CONDITIONAL GO) y congelar la
arquitectura, el usuario aprobó
[`FASE3_EXECUTION_PLAN.md`](FASE3_EXECUTION_PLAN.md) (roadmap aprobado
convertido en 14 pasos ejecutables, `Paso 3.0`-`Paso 3.9`, con el Policy
Engine subdividido en `3.4.1`-`3.4.5`) y autorizó el inicio del Paso 3.0,
con dos criterios de aceptación añadidos: round-trip de serialización
(`model_dump`/`model_validate`/`model_dump_json`/`model_validate_json`)
y una factory de ejemplo mínimo válido por contrato.

**Corrección aplicada antes de implementar** (detectada al preparar el
paso, documentada en `FASE3_EXECUTION_PLAN.md` antes de escribir código,
no una desviación arquitectónica): la tabla de contratos del Paso 3.0 ya
listaba `EvaluationRecord` pero no declaraba dónde viviría su
`schemas.py`. Resuelto creando `src/evaluation/schemas.py` (archivo
nuevo dentro del paquete `evaluation/` ya existente de Fase 2, sin tocar
`reports.py`), siguiendo el mismo patrón `schemas.py` separado de lógica
que todos los demás paquetes nuevos. `ConfidenceProfile` se ubicó en
`src/policy/schemas.py` (`PLAN_MASTER_FASE3.md` §4 dejaba la ubicación
abierta entre `policy/`/`opportunity/`).

**Implementado** — 14 contratos, 13 archivos nuevos en `src/`, cero
archivos de Fase 1/2 modificados (`git diff --stat HEAD -- src/models
src/signals src/pricing src/uncertainty src/storage src/backtesting
src/evaluation src/matching src/quality src/connectors
src/normalization` vacío, confirmado directamente):

- `src/calibration/schemas.py` — `CalibrationOutput`.
- `src/payoff/schemas.py` — `PayoffEstimate`, `NetEvStatus`.
- `src/evidence/schemas.py` — `EvidenceItem`, `EvidenceDirection`.
- `src/health/schemas.py` — `AnalysisHealth`.
- `src/policy/schemas.py` — `ConfidenceProfile`, `EligibilityResult`,
  `HardRuleResult`+`HardRuleCategory`, `SoftScoreComponent`,
  `SignalReason`+`SignalReasonCode`, `PolicyDecision`+
  `AbstentionDisposition`, `PolicyManifest` (7 contratos).
- `src/opportunity/schemas.py` — `Opportunity`, `OpportunityEvaluation`
  (`frozen=True`, inmutable — Principio 10), más
  `compute_selection_id`/`compute_opportunity_id` (identidad
  determinística, Hallazgo de Contrato #3).
- `src/evaluation/schemas.py` — `EvaluationRecord`, y `EvaluationScope`
  (enum nuevo, formaliza como vocabulario cerrado las 5 dimensiones del
  Principio 15 — mejora menor no solicitada explícitamente pero
  consistente con el patrón ya usado en todo el proyecto para
  vocabularios cerrados; documentada, no oculta).

Todos los 14 contratos reutilizan `StrictModel` (`src/models/schemas.py`,
Fase 2, `extra="forbid"`) y, donde aplica, `Sport`/`Side`/`SignalType`/
`SignalInputs` (Fase 1/2, sin cambios) — ningún tipo se duplicó.
`OpportunityEvaluation` embebe `SignalInputs` (dataclass estándar de
Fase 2, no un `BaseModel`) directamente como campo tipado; se confirmó
con test dedicado que pydantic v2 lo serializa/reconstruye
correctamente en round-trip dict y JSON (caso de composición más
delicado del paso).

**Tests**: `tests/unit/fase3_factories.py` (factories de ejemplo mínimo
válido para los 14 contratos + helper `assert_round_trip`, mismo patrón
`_kwargs(**overrides)` de `test_signal_schema.py`) + 7 archivos de test
(`test_calibration_schemas.py`, `test_payoff_schemas.py`,
`test_evidence_schemas.py`, `test_health_schemas.py`,
`test_policy_schemas.py`, `test_opportunity_schemas.py`,
`test_evaluation_record_schema.py`) — **106 tests nuevos**, cubriendo
cada invariante de `CONTRACTS_FASE3.md`, `extra="forbid"`, timestamps
naive, y el round-trip de serialización de los 4 métodos pedido por el
usuario.

**Suite completa**: 498 (Fase 2, sin modificar ningún test existente) +
106 (Fase 3, Paso 3.0) = **604 passed, 0 failed**, verificado
directamente. `data/models/` con únicamente `.gitkeep` (ningún test de
este paso hace I/O — son contratos puros, sin persistencia todavía; la
persistencia real llega en el Paso 3.5, contra `tmp_path` exclusivamente
según `FASE3_EXECUTION_PLAN.md`).

**Definición de "Done" del Paso 3.0** (`FASE3_EXECUTION_PLAN.md` §0.3 +
sección del Paso 3.0): cumplida en su totalidad — archivos exactamente
los declarados, Fase 1/2 sin tocar, tests nuevos y suite completa en
verde, sin I/O de producción, este cierre documentado en `CONTINUITY.md`
antes del commit.

**Pendiente**: Paso 3.1 (Calibration Layer, sin entrenar) — no iniciado,
requiere nueva autorización explícita del usuario por paso, según la
metodología acordada.

### 0.3.1 Rectificación de contrato encontrada al preparar el Paso 3.1 (2026-07-30)

Al preparar la implementación de `calibration_layer.py`, se detectó una
contradicción real entre el contrato ya comiteado en el Paso 3.0
(`CalibrationOutput.model_version: str`, obligatorio) y el comportamiento
verificado de Fase 2: `PModelOutput.model_version` (`src/models/base.py`)
es `Optional[str]`, y `mlb_baseline.py:449`/`tennis_baseline.py:479`
construyen `PModelOutput(model_version=None, model_status=
MODEL_NOT_TRAINED, ...)` en producción — el estado más común, no un caso
extremo. El contrato de Fase 3, tal como se había comiteado, habría hecho
fallar `CalibrationOutput` exactamente en ese caso, que el propio Paso
3.1 exige manejar como criterio de aceptación.

Siguiendo la instrucción explícita del usuario ("cualquier contradicción
arquitectónica debe detener la implementación y reportarse antes de
continuar"), la implementación se detuvo, se reportaron la causa (error
de transcripción del Paso 3.0, no una decisión de diseño), el impacto y
3 alternativas; el usuario autorizó la Alternativa 1.

**Corrección aplicada** (no es un cambio arquitectónico — es la
rectificación de un contrato ya comiteado para que refleje exactamente
su fuente en Fase 2):

- `src/calibration/schemas.py`: `model_version: str` → `Optional[str] = None`.
- `CONTRACTS_FASE3.md` §2: actualizado con la nota de rectificación.
- `tests/unit/test_calibration_schemas.py`: nuevo test
  `test_model_not_trained_case_has_none_model_version` (cubre
  explícitamente `p_model_raw=None` + `model_version=None`
  simultáneamente, el caso real de `MODEL_NOT_TRAINED`) + caso adicional
  de round-trip de serialización con `model_version=None`.

Suite completa re-ejecutada tras la corrección: sin regresiones (ver
hash de commit de esta rectificación en `git log`). Ningún otro archivo
tocado — la corrección quedó limitada exactamente al campo señalado.

## 0.4 Fase 3 — Paso 3.1: Calibration Layer, sin entrenar (2026-07-30)

El usuario autorizó el Paso 3.1 con la misma disciplina del Paso 3.0
(alcance limitado, sin desviaciones arquitectónicas, sin entrenar
modelos, pruebas + suite completa + auditoría antes del commit), y
pidió explícitamente detener la implementación ante cualquier
contradicción con Fase 2 — lo que ocurrió antes de escribir código de
este paso (§0.3.1).

**Implementado**: `src/calibration/calibration_layer.py` —
`calibrate(model_output: PModelOutput, calibrator: Optional[Calibrator] = None,
now: Optional[datetime] = None) -> CalibrationOutput`, función 100% pura
(mismo estándar que `edge.py`/`expected_value.py`, Fase 2). `Calibrator`
es un `Protocol` mínimo, sin implementación concreta en el repositorio
— hoy todo llamador real pasa `calibrator=None` (ningún calibrador
entrenado existe, depende de D-1), por lo que el resultado observable en
producción es siempre `p_model_calibrated=None`/`calibration_version=None`.
La función sí aplica un `calibrator` sintético cuando se le pasa uno
(contract test con un doble de test, `_FakeCalibrator`, **no** un
calibrador entrenado real) — satisface literalmente
`MODEL_PIPELINE_SPEC.md` §3: "se construye y se prueba con fixtures
sintéticos, pero no se entrena ningún calibrador real en el alcance de
Fase 3".

**Invariantes verificados por test**: `p_model_raw` es copia exacta de
`model_output.p_model_yes`, nunca recalculado ni redondeado;
`calibrator=None` o `p_model_yes=None` (individualmente o juntos) ⟹
`p_model_calibrated`/`calibration_version`/`calibrated_at` en `None`
simultáneamente — incluido el caso explícito "calibrador presente pero
modelo no entrenado" (invariante que el propio plan pedía cubrir
mirando al futuro); `model_version`/`prediction_timestamp`/
`data_cutoff_timestamp` se propagan literalmente desde `PModelOutput`;
pureza confirmada (misma entrada, con y sin calibrador, dos llamadas →
resultado idéntico); `now` naive rechazado.

**Archivos**: exactamente los dos declarados en `FASE3_EXECUTION_PLAN.md`
para el Paso 3.1 — `src/calibration/calibration_layer.py` y
`tests/unit/test_calibration_layer.py`. Cero archivos de Fase 1/2
tocados (`git diff --stat` sobre los paquetes de Fase 1/2 vacío,
confirmado directamente).

**Tests**: 10 nuevos en `tests/unit/test_calibration_layer.py`. Suite
completa: 605 (Fase 2 + Paso 3.0 + rectificación) + 10 = **615 passed,
0 failed**. `data/models/` con únicamente `.gitkeep` (esta función no
hace I/O).

**Definición de "Done" del Paso 3.1**: cumplida — función pura, invariantes
cubiertos uno a uno, sin tocar Fase 1/2, este cierre documentado en
`CONTINUITY.md` antes del commit.

**Pendiente**: Paso 3.2 (Payoff Model) — no iniciado, requiere nueva
autorización explícita del usuario.

## 0.5 Fase 3 — Paso 3.2: Payoff Model (2026-07-30)

El usuario autorizó el Paso 3.2 con la misma disciplina de los pasos
anteriores. No apareció ninguna contradicción arquitectónica durante la
implementación — sí una decisión de alcance que se resolvió sin detener
el paso, documentada abajo, porque ya estaba prevista explícitamente por
DECISIÓN PENDIENTE D-3 (`PLAN_MASTER_FASE3.md` §8), no era nueva.

**Implementado**: `src/payoff/payoff_model.py` —
`estimate_payoff(record, side, opportunity_id, platform="KALSHI", now=None)
-> PayoffEstimate`, función 100% pura. `entry_price` reutiliza
literalmente `market_price_yes`/`market_price_no` (Fase 2,
`src/pricing/market_pricing.py`, sin cambios). `entry_fee`/`spread` se
propagan desde `NormalizedRecord.market` cuando existen (siempre `None`
en los datos reales de Kalshi observados hasta ahora). `payout=1.0` y
`breakeven_probability=entry_price` solo para `platform="KALSHI"` (hecho
estructural de la plataforma, no un dato inventado por evento) —
cualquier otra plataforma queda sin asumir.

**Decisión de alcance confirmada durante la implementación (no
detención, ya prevista por D-3)**: `net_ev_status` es **siempre**
`NetEvStatus.UNKNOWN`, incluso en el caso hipotético de que
`exchange_fee` estuviera poblado — verificado con un test explícito
(`test_net_ev_status_is_unknown_even_when_exchange_fee_is_populated`).
La razón: no existe una fórmula aprobada para combinar costos en un EV
neto real (`PLAN_MASTER_FASE3.md` §8, D-3), así que esta función no
recibe ninguna probabilidad de modelo como parámetro y no puede ni debe
intentar calcular `ev_to_settlement` — hacerlo habría exigido inventar
la fórmula que D-3 deja explícitamente pendiente. `max_acceptable_entry_price`
permanece `None` por el mismo motivo (requeriría una probabilidad que
esta función no recibe).

**Archivos**: exactamente los dos declarados en `FASE3_EXECUTION_PLAN.md`
para el Paso 3.2 — `src/payoff/payoff_model.py` y
`tests/unit/test_payoff_model.py`. Cero archivos de Fase 1/2 tocados.

**Tests**: 22 nuevos en `tests/unit/test_payoff_model.py`, incluida una
parametrización que recorre variantes de los 6 escenarios obligatorios
de `tests/unit/test_market_pricing.py` (Fase 2) confirmando
`net_ev_status=UNKNOWN` en todos. Suite completa: 615 + 22 = **637
passed, 0 failed**. `data/models/` con únicamente `.gitkeep`.

**Definición de "Done" del Paso 3.2**: cumplida — función pura, alcance
de D-3 respetado explícitamente (nunca se produce `COMPUTED`), sin tocar
Fase 1/2, este cierre documentado antes del commit.

**Pendiente**: Paso 3.3 (Evidence Engine) — no iniciado, requiere nueva
autorización explícita del usuario.

## 0.6 Fase 3 — Paso 3.3: Evidence Engine (2026-07-30)

El usuario autorizó el Paso 3.3. No apareció ninguna contradicción
arquitectónica que exigiera detener la implementación (ninguna colisión
con Fase 2, ninguna decisión de fórmula sin aprobar). Sí se encontró y
corrigió, sin detener el paso, un desajuste menor de documentación:
`ARCHITECTURE_FASE3.md` §4 no listaba `policy/schemas.py`
(`ConfidenceProfile`) ni `calibration/schemas.py` (`CalibrationOutput`)
como dependencias de `evidence/`, aunque la firma de `collect_evidence()`
ya definida en `EVIDENCE_EXPLAINABILITY_SPEC.md` §1 siempre los exigió
como parámetros. Se corrigió la línea de dependencia en
`ARCHITECTURE_FASE3.md` (mismo patrón ya usado por `opportunity/`, que
también depende de `policy/schemas.py` solo para tipos de datos, nunca
para lógica) — no es una decisión nueva, es sincronizar el diagrama con
una decisión ya tomada en el Paso 3.0 (dónde vive `ConfidenceProfile`).

**Implementado**: `src/evidence/evidence_engine.py` —
`collect_evidence(opportunity_id, record, calibration_output,
confidence_profile, now=None) -> List[EvidenceItem]`, función 100%
pura, sin ningún conocimiento de `PolicyDecision` ni de
`src/policy/hard_rules.py`/`soft_score.py`/`decision.py`/`manifest.py`/
`validation.py` ni de `src/explainability/` (verificado con test de
arquitectura por inspección del código fuente). 4 plantillas
(`EVIDENCE_EXPLAINABILITY_SPEC.md` §1.1): pitcher probable confirmado
(FOR), confianza de emparejamiento marginal (AGAINST), modelo con
historial de performance evaluado (FOR), divergencia significativa
modelo/consenso (AGAINST) — cada una se genera únicamente cuando su
campo fuente no es `None`, nunca como relleno.

**Adaptación menor respecto al texto de diseño original**: la plantilla
3 mencionaba "(n muestras)", pero `ConfidenceProfile` (contrato ya
comiteado) no expone un conteo de muestras — se usa el score
`model_reliability` en su lugar, documentado en el docstring del módulo,
para no fabricar un número que la función no recibe.

**Umbrales nuevos, PROVISIONAL** (sin respaldo empírico, mismo espíritu
que constantes ya existentes en Fase 2): banda de confianza de
emparejamiento marginal (+0.10 sobre el mínimo), umbral de
`model_reliability` para FOR (50.0/100), umbral de divergencia
modelo/consenso para AGAINST (0.10, mismo valor que
`_DISPERSION_ZERO_AT` de `quality_score.py`, Fase 2, reutilizado por
consistencia de escala).

**Archivos**: `src/evidence/evidence_engine.py`,
`tests/unit/test_evidence_engine.py` (los 2 declarados) +
`ARCHITECTURE_FASE3.md` (corrección de documentación, no código). Cero
archivos de Fase 1/2 tocados.

**Tests**: 35 nuevos en `tests/unit/test_evidence_engine.py`, incluida
una combinatoria completa de 16 casos (2⁴, supera el mínimo de 8 pedido)
que confirma la regla de no-fabricación sobre el producto cruzado de las
4 plantillas. Suite completa: 637 + 35 = **672 passed, 0 failed**.
`data/models/` con únicamente `.gitkeep`.

**Definición de "Done" del Paso 3.3**: cumplida — función pura, las 4
plantillas cubiertas una a una más la combinatoria completa, regla de
dependencia verificada por test, sin tocar Fase 1/2, este cierre
documentado antes del commit.

**Pendiente**: Paso 3.4.1 (Policy Engine — Eligibility) — no iniciado,
requiere nueva autorización explícita del usuario.

## 0.7 Fase 3 — Paso 3.4.1: Policy Engine — Eligibility (2026-07-30)

Primer sub-bloque del Paso 3.4 (Policy Engine), el más grande del
roadmap, subdividido en 5 commits independientes según lo acordado. El
usuario confirmó el protocolo exacto por subpaso: autoriza → se
implementa → tests del subpaso → suite completa → resumen → el usuario
audita antes de autorizar el siguiente.

No apareció ninguna contradicción arquitectónica. Sí se corrigió, antes
de ejecutar la suite completa, un falso positivo en el propio test de
arquitectura nuevo de este subpaso: `test_does_not_import_hard_rules_or_soft_score_or_decision`
comparaba el texto completo del archivo (incluido el docstring, que
menciona en prosa "hard_rules.py" al explicar qué NO hace este módulo)
contra una lista de tokens prohibidos — el docstring disparaba un falso
"import" detectado. Corregido para inspeccionar únicamente los nodos
`Import`/`ImportFrom` del AST, no el texto crudo del archivo. No afecta
`src/policy/eligibility.py` en sí (nunca importó nada prohibido) — era
un defecto del test, detectado y corregido antes del commit, no una
contradicción de diseño.

**Implementado**: `src/policy/eligibility.py` —
`check_eligibility(opportunity_id, event_id, sport, side, generated_at,
now=None) -> EligibilityResult`, función 100% pura, primer gate del
Policy Engine (`POLICY_ENGINE_SPEC.md` §1.1, etapa [1]). Los 4 campos se
reciben como `Optional` deliberadamente -- `SignalInputs` (Fase 2) ya
los exige no-nulos por tipo, así que este gate existe para decidir,
ANTES de intentar construir un `SignalInputs`, si los datos de origen
alcanzan para evaluarlo en absoluto. No conoce Hard Rules ni Soft Score
(verificado por test de arquitectura vía AST).

**Archivos**: exactamente los 2 declarados —
`src/policy/eligibility.py`, `tests/unit/test_policy_eligibility.py`.
Cero archivos de Fase 1/2 tocados.

**Tests**: 10 nuevos (un caso por cada uno de los 4 campos obligatorios
ausente, `event_id` vacío/blank, todos ausentes a la vez, caso feliz,
regla de dependencia, pureza, `now` naive). Suite completa: 672 + 10 =
**682 passed, 0 failed**. `data/models/` con únicamente `.gitkeep`.

**Definición de "Done" del Paso 3.4.1**: cumplida.

**Pendiente**: Paso 3.4.2 (Policy Engine — Hard Block Rules) — no
iniciado, requiere nueva autorización explícita del usuario.

## 0.8 Fase 3 — Paso 3.4.2: Policy Engine — Hard Block Rules (2026-07-30)

Ninguna contradicción arquitectónica. Dos huecos deliberados, documentados
explícitamente en vez de inventar una decisión no aprobada:

- `invalid_event`: `POLICY_ENGINE_SPEC.md` §2.1 describe el disparador
  como "`EventStatus in (CANCELLED,)` o inconsistencia de horario
  irrecuperable" -- solo se implementó la primera mitad
  (`status == CANCELLED`); "inconsistencia de horario irrecuperable" no
  tiene una definición concreta en ningún documento aprobado, así que no
  se evaluó. Queda como hueco explícito para una futura decisión, no
  oculto en el código.
- `incompatible_contract`: `NormalizedRecord.market` (Fase 1/2) solo
  modela contratos binarios YES/NO -- no existe ningún campo que
  represente un contrato multi-outcome. La regla existe (satisface el
  catálogo cerrado de 7) pero `triggered=False` siempre contra el
  esquema actual, documentado explícitamente como tal, verificado por
  test dedicado (`test_incompatible_contract_never_triggers_today`).

**Implementado**: `src/policy/hard_rules.py` — 6 funciones puras
(`check_unsafe_matching`, `check_invalid_event`,
`check_invalid_or_closed_market`, `check_incompatible_contract`,
`check_corrupted_critical_data`, `check_known_result`) más
`evaluate_hard_block_rules()` que las agrega. La séptima regla
(`check_non_recoverable_inconsistency`) queda deliberadamente fuera del
evaluador -- su fuente de evidencia es "interno" (una excepción real
capturada por el orquestador, Paso 3.4.5, no un campo de
`NormalizedRecord`), así que vive como función independiente que ese
futuro orquestador invocará dentro de su propio `try/except`.

`check_known_result` reutiliza `HistoryRepository.get_results_for_event`
(Fase 2, sin cambios) y respeta el filtro temporal: un resultado
registrado ANTES de `data_cutoff_timestamp` dispara el bloqueo (era
conocimiento público en ese instante); uno registrado DESPUÉS se ignora
correctamente (usarlo sí sería la fuga) — cubierto por
`test_known_result_triggers_when_recorded_before_cutoff` y
`test_known_result_does_not_trigger_when_recorded_after_cutoff`.
`check_corrupted_critical_data` compara `validation_errors` (texto libre,
Fase 1/2) contra los nombres "bare" de `CORE_FIELDS` -- heurística
PROVISIONAL documentada como tal (sin campo estructurado en Fase 1/2
que vincule un error a un nombre de campo exacto).

**Archivos**: exactamente los 2 declarados —
`src/policy/hard_rules.py`, `tests/unit/test_hard_block_rules.py`. Cero
archivos de Fase 1/2 tocados.

**Tests**: 24 nuevos, incluidos los dos casos de fuga temporal de
`known_result` (con `db_path=tmp_path`, nunca la ruta de producción) y
el catálogo cerrado de 7 `rule_id`. Suite completa: 682 + 24 = **706
passed, 0 failed**. `data/models/` con únicamente `.gitkeep`.

**Definición de "Done" del Paso 3.4.2**: cumplida — las 7 reglas
existen (6 en el evaluador + 1 independiente), cada una trazable a un
campo real o a la evidencia "interno" que le corresponde, sin tocar
Fase 1/2.

**Pendiente**: Paso 3.4.3 (Policy Engine — Hard Hold Rules) — no
iniciado, requiere nueva autorización explícita del usuario.

## 0.9 Fase 3 — Paso 3.4.3: Policy Engine — Hard Hold Rules (2026-07-30)

Antes de escribir código se reportaron 2 hallazgos, siguiendo el
protocolo acordado:

1. **Corrección menor, sin decisión pendiente**: el docstring del Paso
   3.4.2 anotaba que el bloque HOLD viviría en un archivo separado
   (`hard_hold_rules.py`), pero `FASE3_EXECUTION_PLAN.md` dice
   explícitamente que se añade al mismo `hard_rules.py`. Se siguió el
   plan aprobado (autoridad del documento) y se corrigió el comentario
   desactualizado -- sin impacto en el código del Paso 3.4.2.
2. **Gap real entre documentos aprobados, con decisión del usuario**:
   `POLICY_ENGINE_SPEC.md` §2.2 prometía que el umbral de horas de
   `pending_lineup` sería "configurable en `PolicyManifest`", pero el
   contrato `PolicyManifest` (Paso 3.0) no tiene ningún campo para
   parámetros numéricos por regla Hard Rule. El usuario aprobó diferir
   esa decisión al Paso 3.4.5 (cuando `PolicyManifest` se cargue por
   primera vez) e implementar por ahora con un parámetro de función
   PROVISIONAL, sin modificar el contrato ya comiteado.

**Implementado**: 6 reglas HARD_HOLD_WATCH añadidas a
`src/policy/hard_rules.py` (mismo archivo del Paso 3.4.2, según el
plan): `check_pending_lineup` (time-gated, `hours_threshold` PROVISIONAL
= 3.0h), `check_unconfirmed_pitcher` (específico MLB, NO time-gated --
distinción deliberada de `pending_lineup`), `check_temporarily_stale_data`
(reutiliza el umbral de 3600s ya establecido en Fase 2, no uno nuevo),
`check_temporarily_insufficient_liquidity` (piso PROVISIONAL = 1000.0,
deliberadamente distinto del objetivo de normalización 50000.0 de
`quality_score.py`), `check_recoverable_missing_information`
(`missing_fields` menos `CORE_FIELDS`, complemento literal de
`corrupted_critical_data`, nunca duplicado), y
`check_unresolved_side_mapping` (**siempre** `triggered=True` -- D-2 sin
resolver, probado con un test que cita explícitamente
`PLAN_MASTER_FASE3.md` §5 Hallazgo #2 para que no se "arregle" por
accidente).

`evaluate_hard_hold_rules()` agrega las 6 -- a diferencia del evaluador
BLOCK, ninguna regla HOLD se excluye (todas son evaluables directamente
desde datos).

**Corrección de documentación** (no de código): `ARCHITECTURE_FASE3.md`
§4 no listaba `health/schemas.py` (`AnalysisHealth`) como dependencia de
`policy/`, aunque `check_temporarily_stale_data` la necesita
(`POLICY_ENGINE_SPEC.md` §2.2) -- corregido, mismo patrón que la
corrección análoga del Paso 3.3. Solo el contrato de datos;
`health/analysis_health.py` (la lógica, Paso 3.7) sigue sin
implementar.

**Bug propio corregido antes de la suite completa**: el helper local
`_record(**overrides)` del nuevo archivo de test hardcodeaba `sport=
Sport.MLB` como kwarg posicional, chocando con `overrides` cuando un
test necesitaba `sport=Sport.TENNIS` (`TypeError: multiple values for
keyword argument`). Corregido al patrón `dict(...).update(overrides)`
ya usado en los demás archivos de test de Fase 3 -- no afectó ningún
archivo de `src/`.

**Archivos**: `src/policy/hard_rules.py` (modificado, aditivo),
`tests/unit/test_hard_hold_rules.py` (nuevo) + `ARCHITECTURE_FASE3.md`
(corrección de documentación). Cero archivos de Fase 1/2 tocados.

**Tests**: 27 nuevos en `tests/unit/test_hard_hold_rules.py`, incluido
el catálogo cerrado de 6 `rule_id` y 4 verificaciones independientes de
que `unresolved_side_mapping` es constante. Suite completa: 706 + 27 =
**733 passed, 0 failed**. `data/models/` con únicamente `.gitkeep`.

**Definición de "Done" del Paso 3.4.3**: cumplida — 6 reglas HOLD
implementadas, `unresolved_side_mapping` verificablemente constante y
documentado por qué, decisión de `PolicyManifest` diferida
explícitamente (no oculta), sin tocar Fase 1/2.

**Pendiente**: Paso 3.4.4 (Policy Engine — Soft Score) — no iniciado,
requiere nueva autorización explícita del usuario.

## 0.10 Fase 3 — Paso 3.4.4: Policy Engine — Soft Score (2026-07-30)

Sin contradicciones arquitectónicas ni de contrato. A diferencia del
Paso 3.4.3, aquí no hubo ningún gap que reportar: `PolicyManifest`
(Paso 3.0) ya tenía `soft_score_weights`/`critical_minimums` como
campos `Dict[str, float]`, exactamente lo que este módulo necesita —
confirmado antes de escribir código. `weights`/`minimums` se reciben
como parámetros PROVISIONAL con defaults documentados; el Paso 3.4.5
los pasará desde el manifiesto real sin ningún cambio de contrato.

**Implementado**: `src/policy/soft_score.py` — `compute_soft_score_components()`
(los 5 componentes: `edge_strength` no crítico; `ev_neto_strength`,
`confidence_aggregate`, `data_quality_floor`, `operational_safety_floor`
críticos, fijo por Principio 9, no configurable), `compute_aggregate_soft_score()`
(suma ponderada sobre pesos ya redistribuidos, mismo patrón que
`compute_quality_score`, Fase 2), y `check_enter_eligible_by_soft_score()`
(implementación literal de la regla de no compensación,
`POLICY_ENGINE_SPEC.md` §3.1).

`edge_strength`/`ev_neto_strength` se normalizan a `[0,100]` reutilizando
el mismo rango `[-0.30, 0.30]` que `segment_by_edge`
(`src/evaluation/reports.py`, Fase 2, Paso 10) -- no un rango nuevo
inventado. `confidence_aggregate` promedia las 4 dimensiones de
`ConfidenceProfile` disponibles, redistribuyendo si falta alguna (mismo
espíritu que Fase 2). Todo componente crítico declara `minimum_required`
siempre, incluso cuando `value` es `None` (exigido por el propio
contrato `SoftScoreComponent`, Paso 3.0).

**Verificado en código el hallazgo central de la auditoría**: con
`PayoffEstimate` por defecto (`net_ev_status=UNKNOWN`, estado real y
universal del proyecto hoy -- Paso 3.2), `ev_neto_strength.value` y
`.passed_minimum` son `None`, lo que bloquea `ENTER` aunque
`edge_strength`/`confidence_aggregate`/`data_quality_floor`/
`operational_safety_floor` sean perfectos y `aggregate_soft_score` supere
el umbral (`test_ev_neto_strength_unknown_blocks_enter_even_with_everything_else_perfect`).
Se probó lo mismo, uno a la vez, para los otros 3 componentes críticos
(`test_single_critical_minimum_failure_blocks_enter_despite_high_aggregate`,
parametrizado) -- en los 4 casos, un score global alto NUNCA compensa un
mínimo crítico incumplido.

Dos bugs propios (no de `src/`) corregidos antes de la suite completa:
un caso de test violaba el invariante ya existente
`operational_safety + operational_risk == 100` (Corrección B, Paso 3.0)
al no declarar `operational_risk`; y una estimación manual de
`aggregate_soft_score` en el test parametrizado no coincidía con el
cálculo real (58.0 vs. una aserción de >=60.0) -- corregido ajustando el
umbral de la aserción a 50.0, que sigue demostrando el punto (score
global por encima del umbral, ENTER igualmente bloqueado) sin alterar
`src/policy/soft_score.py`.

**Archivos**: exactamente los 2 declarados —
`src/policy/soft_score.py`, `tests/unit/test_soft_score.py`. Cero
archivos de Fase 1/2 tocados.

**Tests**: 27 nuevos. Suite completa: 733 + 27 = **760 passed, 0
failed**. `data/models/` con únicamente `.gitkeep` (funciones sin I/O).

**Definición de "Done" del Paso 3.4.4**: cumplida — la no-compensación
está probada explícitamente para cada uno de los 4 componentes
críticos, uno a la vez, sin tocar Fase 1/2.

**Pendiente**: Paso 3.4.5 (Policy Engine — Decision + Manifest +
Validation) — no iniciado, requiere nueva autorización explícita del
usuario. Cierra el Paso 3.4 completo (5 sub-bloques).

## 0.11 Fase 3 — Paso 3.4.5: Policy Engine — Decision + Manifest + Validation (2026-07-31)

**CIERRA EL PASO 3.4 COMPLETO** (5 sub-bloques: 3.4.1 Eligibility, 3.4.2
Hard Block, 3.4.3 Hard Hold, 3.4.4 Soft Score, 3.4.5 Decision+Manifest+
Validation — mismo nivel de detalle que Fase 2 documentó el Paso 5b con
sus 5 bloques internos).

### Decisión pendiente resuelta (autorizada explícitamente antes de tocar código)

Al preparar `decide()`, resolver el diferimiento del Paso 3.4.3
(`pending_lineup` "configurable en `PolicyManifest`", sin campo para
ello) requería modificar el contrato `PolicyManifest` ya comiteado
(Paso 3.0). Siguiendo la instrucción explícita del usuario de detenerse
antes de tocar un contrato existente, se reportaron 3 alternativas; el
usuario aprobó la Alternativa 1.

**Rectificación aditiva aplicada**: `PolicyManifest.hard_rule_parameters:
Dict[str, float] = Field(default_factory=dict)` (`src/policy/schemas.py`)
-- simétrico a `critical_minimums`, retrocompatible (default `{}`, ningún
consumidor existente afectado). Catálogo cerrado de claves válidas
(`KNOWN_HARD_RULE_PARAMETER_KEYS`, aditivo en `hard_rules.py`):
`pending_lineup_hours_threshold`, `temporarily_stale_data_threshold_seconds`,
`temporarily_insufficient_liquidity_minimum`. `decide()` usa el valor del
manifiesto cuando la clave existe, y cae al default PROVISIONAL ya
declarado en `hard_rules.py` cuando no -- exactamente el diseño que el
usuario aprobó. `CONTRACTS_FASE3.md` §15, `tests/unit/fase3_factories.py`
y `tests/unit/test_policy_schemas.py` actualizados en consecuencia (2
tests nuevos: default vacío retrocompatible, round-trip con el campo
poblado).

### Bug real encontrado y corregido (no un contrato, código propio no comiteado)

Al probar la ruta ENTER, `PolicyDecision` (Paso 3.0) rechazó la
construcción: su propio invariante ("ningún `signal_type=ENTER` puede
coexistir con un `HardRuleResult` `BLOCK` `triggered=True` en su
lista") no distingue reglas activas de inactivas -- `decide()` estaba
pasando el catálogo COMPLETO evaluado (incluida una regla
`triggered=True` pero no activada en el manifiesto) al campo
`hard_rule_results` del `PolicyDecision` final, autorrechazándose el
propio `ENTER` legítimo. Corregido enteramente dentro de `decision.py`
(código nuevo, no comiteado todavía): `hard_rule_results` en el
resultado final ahora contiene únicamente las reglas ACTIVAS según el
manifiesto (evaluadas igual, pero filtradas antes de persistir) -- una
regla que no forma parte de la política no debe aparecer en la
auditoría de la decisión que esa política produjo. Ningún contrato
tocado; el fix vive enteramente en la orquestación.

**Implementado**:
- `src/policy/validation.py` -- `validate_policy_manifest()`: las 3
  validaciones determinísticas de Corrección H (cross-field consistency
  contra los catálogos cerrados de `hard_rules.py`/`soft_score.py`;
  range validation de valores de `critical_minimums`/`soft_score_weights`/
  `hard_rule_parameters`). Las 3 restantes (regression/histórico/
  promoción) dependen de histórico real o de un manifiesto previo --
  fuera de alcance, documentado explícitamente, no implementado a
  medias.
- `src/policy/manifest.py` -- `load_policy_manifest()`/
  `save_policy_manifest()`: I/O de archivo JSON únicamente, validando
  siempre antes de aceptar. `config/policy/` creado, vacío (el primer
  manifiesto real se publica en un paso posterior).
- `src/policy/decision.py` -- `decide()`: orquesta las 4 etapas
  (Eligibility -> Hard Block -> Hard Hold -> Soft Score), deteniéndose
  en la primera que produce una decisión. Fail-safe: cualquier excepción
  no controlada (incluida una re-validación defensiva del manifiesto, o
  `policy_manifest.sport != record.sport`) se traduce a
  `PolicyDecision(PASS, INVALID_ANALYSIS)`, nunca se propaga.

**Verificado en código, a nivel de orquestación completa, el hallazgo
central de la auditoría**: con el catálogo REALISTA completo activo
(las 7 reglas BLOCK + las 6 HOLD, incluida `unresolved_side_mapping`),
ningún `ENTER` es posible hoy aunque todo lo demás sea perfecto --
`unresolved_side_mapping` fuerza `WATCH` antes de llegar siquiera a
Soft Score (`test_watch_forced_by_unresolved_side_mapping_even_when_everything_else_perfect`).

**Archivos**: `src/policy/decision.py`, `src/policy/manifest.py`,
`src/policy/validation.py`, `config/policy/.gitkeep` (los declarados) +
`src/policy/schemas.py`, `CONTRACTS_FASE3.md`,
`tests/unit/fase3_factories.py`, `tests/unit/test_policy_schemas.py`
(rectificación aprobada) + `src/policy/hard_rules.py` (aditivo,
`KNOWN_HARD_RULE_PARAMETER_KEYS`). Cero archivos de Fase 1/2 tocados.

**Tests**: 21 (`test_policy_decision.py`, incluido el fuzz test
parametrizado de no-ENTER-con-bloqueo activo) + 16
(`test_policy_manifest_validation.py`) + 7 (`test_policy_fail_safe.py`)
+ 2 (`test_policy_schemas.py`, el campo nuevo) = 46 nuevos. Suite
completa: 760 + 46 = **806 passed, 0 failed**. `data/models/` con
únicamente `.gitkeep`.

**Definición de "Done" del Paso 3.4 completo**: cumplida -- el Policy
Engine completo recibe inputs sintéticos y produce una `PolicyDecision`
determinista y trazable; el fuzz test de no-ENTER-con-bloqueo pasa sobre
el espacio de combinaciones probado; este cierre documentado antes del
commit.

**Pendiente**: Paso 3.5 (Opportunity Lifecycle + persistencia) — no
iniciado, requiere nueva autorización explícita del usuario. Primer
paso que tocará `data/engine.db` (solo vía `tmp_path` en tests, según lo
ya acordado).

## 0.12 Fase 3 — Paso 3.5: Opportunity Lifecycle + persistencia (2026-07-31)

Sin contradicciones arquitectónicas ni de contrato. Ninguna decisión
requirió pausar la implementación.

**Implementado**: `src/opportunity/opportunity_repository.py` --
`OpportunityRepository`, mismo patrón exacto que `HistoryRepository`
(Fase 2, Paso 0 — `CREATE TABLE IF NOT EXISTS`, triggers `RAISE(ABORT,
...)` que rechazan `UPDATE`/`DELETE` incluso con SQL crudo,
`PRAGMA foreign_keys = ON` por conexión). Dos tablas nuevas, aditivas,
en el mismo `data/engine.db`: `opportunities` (una fila por CADA
`state_version` de una `Opportunity` -- confirmado en
`ARCHITECTURE_FASE3.md` §3, "solo `state_version` nuevo es INSERT,
nunca UPDATE") y `opportunity_evaluations` (una fila por
`OpportunityEvaluation`, ya `frozen=True` a nivel de contrato).

Sin FK dura entre ambas tablas -- mismo motivo que `event_snapshots`/
`event_results` en Fase 2 (el enlace es lógico por `opportunity_id`, no
de fila; `opportunities` no tiene una fila "canónica" única por
`opportunity_id`, tiene una por `state_version`).

**Validación de secuencia añadida** (no exigida por ningún contrato de
Paso 3.0, decisión de implementación dentro del alcance de este paso,
consistente con "rechazar antes de persistir" ya usado en
`validate_policy_manifest`, Paso 3.4.5): `save_opportunity()`/
`save_opportunity_evaluation()` exigen `state_version == último + 1`
(o `1` si es la primera fila) -- rechazan saltos y duplicados.
`save_opportunity()` también exige `previous_signal_id=None` únicamente
en `state_version==1`, no vacío en cualquier versión posterior --
validación de presencia, no de igualdad exacta contra un
`evaluation_id` concreto (esa correlación exacta depende de un futuro
orquestador de punta a punta que todavía no existe en ningún paso del
roadmap; inventar esa regla exacta aquí habría sido una decisión de
diseño no pedida por este paso, documentada explícitamente en vez de
improvisada).

**Archivos**: exactamente los 2 declarados —
`src/opportunity/opportunity_repository.py`,
`tests/unit/test_opportunity_repository.py`. Cero archivos de Fase 1/2
tocados (incluidos `src/storage/repository.py`/`history_repository.py`,
verificado también por test de arquitectura vía AST).

**Tests**: 17 nuevos, TODOS contra `db_path=tmp_path / "test.db"` --
nunca `data/engine.db` de producción (confirmado: `data/engine.db` está
en `.gitignore`, sin diff registrable, y su MD5 se verificó sin cambios
antes/después de correr la suite). Cubren: inserción simple + round-trip
completo, determinismo de `opportunity_id`, encadenamiento de
`state_version`/`previous_signal_id` (2 versiones consecutivas, primera
fila nunca sobrescrita), rechazo de salto/duplicado de `state_version`,
rechazo de `previous_signal_id` ausente tras la primera versión, rechazo
de `UPDATE`/`DELETE` crudo sobre ambas tablas, `PRAGMA foreign_keys=ON`
confirmado. Suite completa: 806 + 17 = **823 passed, 0 failed**.
`data/models/` con únicamente `.gitkeep`.

**Definición de "Done" del Paso 3.5**: cumplida -- repositorio completo,
probado exclusivamente contra bases de datos temporales, sin ninguna
ejecución contra `data/engine.db` de producción todavía (esa primera
ejecución real queda para cuando exista un orquestador de punta a punta
que efectivamente llame a este repositorio con datos reales -- ningún
paso del roadmap actual lo hace todavía).

**Pendiente**: Paso 3.6 (Explainability Engine) — no iniciado, requiere
nueva autorización explícita del usuario.

## 0.13 Fase 3 — Paso 3.6: Explainability Engine (2026-07-31)

### Adición contractual correctiva (autorizada explícitamente antes de tocar código)

Al preparar `explain()`, se encontró que `ExplanationOutput`
(esbozado en `EVIDENCE_EXPLAINABILITY_SPEC.md` §2 durante la auditoría
original) nunca se incluyó en la lista cerrada de 16 contratos de
`CONTRACTS_FASE3.md`, ni se scaffoldeó `src/explainability/` en el Paso
3.0 — `FASE3_EXECUTION_PLAN.md`, Paso 3.6, solo declaraba
`explainability_engine.py` como archivo nuevo, asumiendo implícitamente
un contrato que no existía. Siguiendo la instrucción explícita del
usuario de detenerse antes de introducir comportamiento nuevo o tocar
contratos, se reportaron 3 alternativas; el usuario aprobó la
Alternativa 1.

**Aplicado**: `src/explainability/schemas.py` (nuevo) — `ExplanationOutput`
como `StrictModel`, mismo patrón que los 16 contratos originales
(invariantes: `headline`/`reasons_explained` no vacíos, `generated_at`
tz-aware). Documentado como §17 de `CONTRACTS_FASE3.md` (adición
correctiva, no un contrato "menos válido" que los 16 originales — misma
exigencia de tests: invariantes, `extra="forbid"`, round-trip completo,
factory en `fase3_factories.py`). `PLAN_MASTER_FASE3.md` actualizado
para reflejar 17 contratos totales.

### Implementado

`src/explainability/explainability_engine.py` — `explain(policy_decision,
evidence_items, evaluation_id, calibration_version=None,
net_ev_status_is_unknown=False, now=None) -> ExplanationOutput`, función
100% pura. Consume únicamente `PolicyDecision`/`EvidenceItem[]` ya
calculados — nunca re-deriva desde `NormalizedRecord` ni desde
`QualityScoreOutput` (Principio 6, verificado por test de arquitectura
vía AST: solo puede importar `policy.schemas`/`evidence.schemas`/
`explainability.schemas`). `calibration_version`/`net_ev_status_is_unknown`
se reciben como primitivos (`Optional[str]`/`bool`), no como
`CalibrationOutput`/`NetEvStatus` completos -- decisión de diseño (no
una contradicción: el propio criterio de aceptación de este paso ya
exigía que la función tuviera acceso a esa información de algún modo)
que evita ampliar la regla de dependencia de `ARCHITECTURE_FASE3.md` §4
para incluir `calibration/`/`payoff/`.

`headline` se construye enteramente desde campos de `PolicyDecision`
(`signal_type`/`disposition`/`aggregate_soft_score`) -- nunca desde
datos externos a ese contrato. `disclaimers` obligatorio no vacío
cuando `calibration_version is None` o `net_ev_status_is_unknown=True`,
verificado con los 4 casos (ninguno, uno, otro, ambos).

**Archivos**: `src/explainability/__init__.py`,
`src/explainability/schemas.py` (adición aprobada),
`src/explainability/explainability_engine.py` (declarado en el plan) +
`tests/unit/fase3_factories.py` (aditivo, `make_explanation_output`).
Cero archivos de Fase 1/2 tocados.

**Tests**: 7 (`test_explainability_schemas.py`, mismo rigor que los 16
contratos originales) + 14 (`test_explainability_engine.py`, incluido
el test de arquitectura de imports). Suite completa: 823 + 21 = **844
passed, 0 failed**. `data/models/` con únicamente `.gitkeep`.

**Definición de "Done" del Paso 3.6**: cumplida — toda razón mostrada en
`ExplanationOutput` es trazable a un `SignalReason` o `EvidenceItem`
real, verificado por test.

**Pendiente**: Paso 3.7 (Analysis Health) — no iniciado, requiere nueva
autorización explícita del usuario.

## 0.14 Fase 3 — Paso 3.7: Analysis Health (2026-07-31)

### Contradicción encontrada y rectificada (autorizada explícitamente antes de tocar código)

Al preparar `analysis_health.py`, releer el invariante literal de
`CONTRACTS_FASE3.md` §5 ("ningún campo de `AnalysisHealth` puede
aparecer como término de `SoftScoreComponent` **ni de `HardRuleResult`**")
reveló una contradicción real con código YA COMITEADO: `POLICY_ENGINE_SPEC.md`
§2.2 diseñó explícitamente la regla Hard Hold `temporarily_stale_data`
para usar `AnalysisHealth.staleness_seconds`, y así se implementó en el
Paso 3.4.3 (`check_temporarily_stale_data`, ya en 3 commits: 3.4.3,
3.4.4 sin afectar, 3.4.5). El propio `FASE3_EXECUTION_PLAN.md`, Paso
3.7, ya formulaba el criterio real de forma más estrecha ("nunca como
input de `soft_score.py`"), coincidiendo con lo implementado -- solo el
texto de `CONTRACTS_FASE3.md` §5 quedó redactado más amplio de lo
realmente aprobado.

Siguiendo la instrucción explícita del usuario, se detuvo la
implementación, se reportaron 3 alternativas con el análisis completo;
el usuario aprobó la Alternativa 1 (corregir el texto del invariante,
sin tocar código ya comiteado).

**Rectificación aplicada**: `CONTRACTS_FASE3.md` §5 corregido -- el
Principio 5 ("sin doble ponderación dentro del Policy Engine") prohíbe
específicamente que `AnalysisHealth` sea input de `soft_score.py` (ahí
sí habría doble conteo real, porque `ConfidenceProfile` ya agrega
señales de calidad equivalentes en el score ponderado). Una Hard Rule
específica y ya catalogada (`temporarily_stale_data`) SÍ puede leer un
campo de `AnalysisHealth` como su fuente de evidencia -- una compuerta
binaria de catálogo cerrado no es "ponderación". Ningún código de
`src/` se modificó por esta rectificación.

### Implementado

`src/health/analysis_health.py` -- `compute_analysis_health(opportunity_id,
record, quality_score_output, evidence_items, now=None) -> AnalysisHealth`,
función 100% pura. `completeness_signal`/`consistency_signal` derivan de
`QualityScoreOutput.components["data_completeness"]`/["bookmaker_dispersion"]`
(Fase 2, escalados de [0,1] a [0,100], nunca recalculados).
`evidence_density` es el conteo simple de `EvidenceItem`.
`staleness_seconds` se calcula en segundos crudos desde el timestamp de
fuente más viejo en `NormalizedRecord.data_quality.source_timestamps`
(mismo patrón que `_component_freshness`/`validate_staleness`, Fase 2 --
`QualityScoreOutput` solo expone la versión ya normalizada a [0,1], no
los segundos reales).

**Verificado por 3 tests de arquitectura, no solo documentado**:
`soft_score.py` nunca importa `src.health.analysis_health` ni
`src.health.schemas` (regla rectificada); `hard_rules.py` importa
`src.health.schemas` (el contrato, ya usado por
`temporarily_stale_data` desde el Paso 3.4.3) pero nunca
`src.health.analysis_health` (la lógica de cómputo); `decision.py`
tampoco importa la lógica de cómputo, solo recibe un `AnalysisHealth`
ya calculado como parámetro.

**Archivos**: exactamente los 2 declarados —
`src/health/analysis_health.py`, `tests/unit/test_analysis_health.py` +
la rectificación aprobada en `CONTRACTS_FASE3.md` §5. Cero archivos de
Fase 1/2 tocados.

**Tests**: 14 nuevos, incluidos los 3 de arquitectura. Suite completa:
844 + 14 = **858 passed, 0 failed**. `data/models/` con únicamente
`.gitkeep`.

**Definición de "Done" del Paso 3.7**: cumplida -- el test de
arquitectura que impide el uso de `AnalysisHealth` en `soft_score.py`
está en verde y se re-ejecuta como parte de la suite completa desde
este punto en adelante.

**Pendiente**: Paso 3.8 (Evaluation & Learning Framework, estructura) —
no iniciado, requiere nueva autorización explícita del usuario.

## 0.15 Fase 3 — Paso 3.8: Evaluation & Learning Framework (2026-07-31)

Sin contradicciones arquitectónicas ni de contrato. Ninguna decisión
requirió pausar la implementación.

**Implementado**:
- `src/backtesting/metrics.py` (extendido, aditivo) — `ece()` (reutiliza
  `calibration_curve()` tal cual, promedio ponderado de
  `|mean_predicted - mean_actual|`), `clv()` (Closing Line Value de una
  observación, `closing_price - entry_price`, `None` si algún precio
  está fuera de `[0,1]` -- nunca se clampa, mismo principio de
  `market_pricing.py` Fase 2), `roi_teorico()`, `drawdown()` (caída
  peak-to-trough ABSOLUTA, no porcentual -- decisión explícita para no
  asumir una normalización no pedida), `profit_factor()`. Las 4
  funciones originales de Fase 2 no se tocaron (mismo archivo de test
  extendido, sus tests siguen intactos).
- `src/evaluation/learning.py` (nuevo) — `build_evaluation_record()`:
  ensambla un `EvaluationRecord` (Paso 3.0) a partir de un
  `metric_value` ya calculado por el llamador, validando que
  `metric_name` pertenezca al catálogo cerrado de su `EvaluationScope`
  (`EVALUATION_LEARNING_SPEC.md` §1) antes de construir el registro.
  `record_id` determinístico (`compute_evaluation_record_id`, mismo
  espíritu que `compute_opportunity_id`, Paso 3.0). El invariante
  `sample_size=0 ⟹ metric_value=None` ya estaba en el contrato
  `EvaluationRecord` desde el Paso 3.0 -- este módulo no necesitó
  reimplementarlo, solo lo hereda al construir.

**Advertencia de alcance reafirmada** (GATE-0, `PLAN_MASTER_FASE3.md`
§0, `FASE3_AUDIT_REPORT.md` §15): todo `EvaluationRecord` producido en
este paso usa fixtures sintéticos pequeños (4 muestras en el caso de
integración de `brier_score`, por ejemplo) -- ninguno pretende
representar performance real del sistema. Sigue bloqueado por DECISIÓN
PENDIENTE D-1 (histórico real: `feature_snapshots`/`event_results` en 0
filas).

**Archivos**: `src/backtesting/metrics.py` (modificado, aditivo),
`src/evaluation/learning.py` (nuevo) + sus tests. Cero archivos de Fase
1/2 tocados fuera de la extensión aditiva ya declarada — confirmado que
ninguna de las 4 funciones/tests originales de `metrics.py` cambió.

**Tests**: 19 nuevos en `tests/unit/test_backtesting_metrics.py`
(extendido, mismo archivo que las 14 pruebas de Fase 2, todas intactas)
+ 18 nuevos en `tests/unit/test_evaluation_learning.py` (incluido un
caso por cada una de las 5 dimensiones y 3 casos de integración de
punta a punta con `metrics.py`). Suite completa: 858 + 19 + 18 = **895
passed, 0 failed**. `data/models/` con únicamente `.gitkeep`.

**Definición de "Done" del Paso 3.8**: cumplida -- framework de 5
dimensiones ensamblable con fixtures; ningún `EvaluationRecord`
producido pretende representar performance real, documentado
explícitamente aquí.

**Pendiente**: Paso 3.9 (registro genérico de modelos) — no iniciado,
requiere nueva autorización explícita del usuario. Último paso del
roadmap aprobado.

## 0.16 Paso 3.9 declarado innecesario + CIERRE DEL ROADMAP REQUIRED FOR PHASE 3 (2026-07-31)

### Paso 3.9: hallazgo arquitectónico, autorizado sin implementar código

Al preparar la implementación, verificar directamente el código reveló
que la premisa del Paso 3.9 ("`registry.py` hoy solo indexa MLB, hay que
generalizarlo") es falsa: `src/models/tennis_baseline.py` (Fase 2, Paso
11) ya tiene su propio `TennisTrainedArtifact` y su propia
`load_latest_tennis_artifact()` -- persistencia completa e
independiente, mismo patrón de archivos hermanos que usa `registry.py`
para MLB. No es un descuido: el docstring de `tennis_baseline.py`
documenta una **decisión explícita y ya aprobada del Design Proposal de
Fase 2** (Ambigüedad C/D): *"`registry.py` está acoplado a
`MlbTrainedArtifact` específicamente"*, cada deporte con persistencia
propia, deliberadamente desacoplada. `TennisTrainedArtifact` tampoco es
un superset de `MlbTrainedArtifact` (tiene `round_categories: List[str]`
propio) -- no son unificables bajo un tipo genérico sin inventar algo
no pedido.

Siguiendo la instrucción explícita del usuario, se detuvo la
implementación antes de escribir cualquier código, se reportaron 3
alternativas; el usuario aprobó la Alternativa 1: declarar el Paso 3.9
innecesario, sin implementar ningún código, sin romper el
desacoplamiento entre deportes que Fase 2 ya estableció
deliberadamente. `FASE3_EXECUTION_PLAN.md` actualizado con el hallazgo
completo, texto original del paso conservado como registro histórico
(mismo criterio que todo este documento: no se reescribe retroactivamente
lo ya aprobado, se documenta la desviación explícitamente).

**Cero archivos de `src/` tocados por este hallazgo** -- es
exclusivamente documental.

### CIERRE DEL ROADMAP REQUIRED FOR PHASE 3 -- auditoría final

Verificación de punta a punta ejecutada al cerrar este documento (no una
recopilación de los cierres individuales, sino comandos re-ejecutados
ahora mismo contra el estado real del repositorio):

- **16 commits** desde `v2.0-baseline` (`4f602cf` a `66875f0`, más este
  cierre): 1 auditoría documental, 1 plan de ejecución, 14 pasos de
  implementación (3.0, la rectificación de 3.0, 3.1, 3.2, 3.3, 3.4.1-
  3.4.5, 3.5, 3.6, 3.7, 3.8) + este cierre.
- **`git diff --stat v2.0-baseline HEAD` sobre los paquetes de Fase 1/2**
  (`src/models`, `src/signals`, `src/pricing`, `src/uncertainty`,
  `src/storage`, `src/backtesting`, `src/evaluation`, `src/matching`,
  `src/quality`, `src/connectors`, `src/normalization`): únicamente 3
  archivos, los 3 ya aprobados explícitamente -- `src/backtesting/metrics.py`
  (aditivo, Paso 3.8), `src/evaluation/learning.py` y
  `src/evaluation/schemas.py` (archivos NUEVOS dentro del paquete
  `evaluation/` ya existente, Pasos 3.0/3.8). `src/evaluation/reports.py`
  (Fase 2) confirmado sin ningún cambio. Ningún otro archivo de Fase 1/2
  tocado en ningún momento de todo el proceso.
- **Suite completa**: `pytest -q` → **895 passed, 0 failed** (498 de
  Fase 2 + 397 nuevos de Fase 3, acumulados sin ninguna regresión en
  ningún punto del proceso).
- **`data/models/`**: únicamente `.gitkeep`.
- **`data/engine.db`**: MD5 `663480bdd2526d88351e19dcb84c0bfa`, sin
  cambios desde antes del Paso 3.5 (primer y único paso que construyó
  código capaz de tocarlo, y solo lo hizo contra `tmp_path` en tests).
- **`v2.0-baseline`**: sin mover ni recrear en ningún momento.

### Qué se construyó (resumen)

Los 16 contratos originales + `ExplanationOutput` (adición correctiva
del Paso 3.6, ahora 17) como código validado (`pydantic`,
`extra="forbid"`); Calibration Layer (sin calibrador real entrenado);
Payoff Model (siempre `net_ev_status=UNKNOWN`, D-3 pendiente); Evidence
Engine (4 plantillas, no-fabricación verificada); Policy Engine completo
(Eligibility, 7 Hard Block Rules, 6 Hard Hold Rules incluida
`unresolved_side_mapping` siempre activa, Soft Score con no-compensación
verificada, `decide()` orquestando las 4 etapas con fail-safe);
`PolicyManifest` con validación de Corrección H (schema/rango/
consistencia); Opportunity Lifecycle con persistencia append-only
(probada solo contra `tmp_path`); Explainability Engine; Analysis
Health (con su regla de no-uso en Soft Score verificada por test);
Evaluation & Learning Framework (andamiaje de 5 dimensiones con
fixtures sintéticos).

### Qué queda estructuralmente bloqueado (reafirmado, no resuelto aquí)

Exactamente lo que `FASE3_AUDIT_REPORT.md` §15 y `PLAN_MASTER_FASE3.md`
§8 ya concluían, ahora confirmado en código real y probado en cada capa
(Paso 3.2, 3.4.3, 3.4.4, 3.4.5): mientras D-1 (histórico real), D-2
(mapeo participante↔YES de Kalshi) y D-3 (fórmula de costos reales) no
se resuelvan con una decisión explícita del usuario, el sistema **no
puede producir un `ENTER` real** -- `unresolved_side_mapping` fuerza
`WATCH` incondicionalmente, y `ev_neto_strength` (mínimo crítico) nunca
puede pasar su umbral mientras `net_ev_status` sea `UNKNOWN` de forma
universal. Esto es el comportamiento correcto y deliberado, no una
limitación de esta implementación.

### Conclusión

**Todo el roadmap REQUIRED FOR PHASE 3 de `IMPLEMENTATION_ROADMAP_FASE3.md`
está completo.** Las columnas RECOMMENDED LATER y REJECTED AS PREMATURE
permanecen exactamente donde `FASE3_AUDIT_REPORT.md` las dejó -- ninguna
se promovió a REQUIRED sin pasar por una decisión explícita del usuario
en el camino. La conclusión CONDITIONAL GO de `FASE3_AUDIT_REPORT.md`
§15 se mantiene sin cambios: la especificación y ahora también la
implementación completa de la arquitectura (contratos, Policy Engine,
Payoff Model, Evidence/Explainability, Opportunity Lifecycle, Evaluation
Framework) están listas y probadas con fixtures; la puesta en producción
de cualquier etapa que dependa de histórico real, del mapeo de Kalshi, o
de costos reales, sigue bloqueada por D-1/D-2/D-3, sin resolver.

## 0.17 Resolución de D-2: mapeo participante↔YES (2026-07-31)

### Contexto y autorización

Tras el cierre del roadmap REQUIRED FOR PHASE 3 (§0.16), el usuario
autorizó explícitamente abordar DECISIÓN PENDIENTE D-2 ("resolver el
mapeo participante↔YES de un contrato Kalshi concreto"), con la misma
disciplina de todo el proceso: detenerse ante cualquier contradicción
arquitectónica/contractual/de diseño, reportarla con alternativas antes
de decidir, y no ampliar el alcance sin aprobación.

### Investigación (antes de proponer nada)

Se inspeccionó directamente el código y datos reales capturados
(`data/raw/kalshi/*.json`) antes de diseñar cualquier solución. Hallazgo
central: **D-2 estaba, en gran parte, ya resuelto desde Fase 1**
(commit baseline `c5eb9e7`, anterior a Fase 2). Cada evento de Kalshi
publica 2 mercados (uno por participante), cada uno con un
`yes_sub_title` que nombra explícitamente a qué participante se refiere
ese YES (verificado contra 2 eventos reales, MLB y ATP:
`"yes_sub_title": "Atlanta"` / `"Terence Atmane"`, con el `title` del
mercado literalmente fraseado como "¿Ganará X?"). `src/matching/market_matcher.py::_select_market`
ya selecciona, de esos 2 mercados, el que tiene mayor similitud de
nombre (`name_similarity`) entre `yes_sub_title` y `participant_a` --
es decir, el `market_id` que llega a `NormalizedRecord` ya es, por
construcción, el contrato cuyo YES corresponde a `participant_a`. Esto
es exactamente la "capa de integración participante→YES" que 4 archivos
de Fase 1/2 (`src/models/base.py`, `mlb_baseline.py`,
`tennis_baseline.py`, `src/signals/edge.py`) documentaban reiteradamente
como inexistente -- una afirmación desactualizada desde Fase 1, nunca
corregida en Fase 2, heredada sin verificar en toda la documentación de
Fase 3 (incluida la propia auditoría original, por mí).

**El hueco real, no cosmético**: `_select_market` es heurístico (fuzzy
name matching) y su confianza (`best_score`) se calculaba pero se
descartaba -- solo se convertía en una advertencia de texto libre
(`match_warnings`) cuando caía por debajo de `0.72`, y se perdía en
silencio cuando era alta. No existía ningún campo estructurado y
consultable con el que el Policy Engine pudiera saber "qué tan seguro
estoy de que este `market_id` es el lado de `participant_a`".

### Decisión (reportada, con alternativas, autorizada explícitamente)

Se detuvo la implementación antes de escribir código, se presentaron 3
alternativas (exponer la confianza como campo nuevo en `DataQuality`;
resolver solo documentalmente sin tocar Fase 1/2; reconstruir la señal
parseando texto de `match_warnings`). El usuario autorizó la
Alternativa 1 explícitamente, incluyendo tocar código de Fase 1/2 --
**la primera vez en las 17 commits previas de todo el proceso de Fase 3
que se modifica un archivo de Fase 1/2**.

### Implementado

**Fase 1 (autorizado explícitamente, cambios estrictamente aditivos)**:
- `src/models/schemas.py` -- `DataQuality.side_selection_confidence: Optional[float] = None`
  (campo nuevo, default `None`, retrocompatible -- `StrictModel` con
  `extra="forbid"`, ninguna construcción existente de `DataQuality` en
  ~15 archivos de test se ve afectada).
- `src/matching/market_matcher.py` -- `_select_market()` ahora devuelve
  también el `best_score` ya calculado (antes descartado) como tercer
  elemento de la tupla; `KalshiEventMatch` gana el campo
  `market_selection_confidence: Optional[float] = None`;
  `find_best_kalshi_event()` lo propaga; `apply_kalshi_match()` lo
  persiste en `record.data_quality.side_selection_confidence`
  únicamente cuando efectivamente se adjuntan datos de mercado (mismo
  gate ya existente para `MARKET_DEPENDENT_FIELDS`). Ningún
  comportamiento de selección/matching existente cambia -- se sigue
  eligiendo exactamente el mismo mercado que antes, con los mismos
  criterios; lo único nuevo es que el número ya calculado ahora se
  guarda en vez de descartarse.

**Fase 3 (dentro del alcance ya establecido de este proceso)**:
- `src/policy/hard_rules.py::check_unresolved_side_mapping` -- ya NO es
  una constante `triggered=True`. Ahora recibe `record` y dispara
  únicamente cuando `side_selection_confidence` es `None` o está por
  debajo de `EVENT_NAME_MATCH_MIN_CONFIDENCE` (Fase 1,
  `config/settings.py` -- mismo umbral que `_select_market` ya usa,
  ninguno nuevo inventado). `evaluate_hard_hold_rules()` actualizado
  para pasarle `record`.

### Contratos afectados

| Contrato | Cambio | Tipo |
|---|---|---|
| `DataQuality` (Fase 1, `src/models/schemas.py`) | Campo nuevo `side_selection_confidence: Optional[float] = None` | Aditivo, retrocompatible |
| `KalshiEventMatch` (Fase 1, dataclass interno de `market_matcher.py`, no un contrato Pydantic público) | Campo nuevo `market_selection_confidence: Optional[float] = None` | Aditivo, retrocompatible |
| `HardRuleResult` (Fase 3, Paso 3.0) | Sin cambios de schema -- solo cambia la LÓGICA que produce el `rule_id="unresolved_side_mapping"` | N/A (comportamiento, no contrato) |

Ningún contrato perdió campos, cambió tipos, ni rompió `extra="forbid"`.

### Documentación actualizada

`PLAN_MASTER_FASE3.md` §8, `POLICY_ENGINE_SPEC.md` §2.2,
`FASE3_AUDIT_REPORT.md` §7/§13/§15, `MODEL_PIPELINE_SPEC.md` §2,
`IMPLEMENTATION_ROADMAP_FASE3.md` -- todos marcan D-2 como resuelta,
conservando el texto original tachado/anotado (no reescrito
retroactivamente, mismo criterio de todo este proyecto) con un puntero
a esta sección.

### Auditoría final de este cambio

- **Tests nuevos**: 4 en `tests/unit/test_market_matcher.py` (Fase 1,
  extendido) + 4 en `tests/unit/test_hard_hold_rules.py` (Fase 3,
  reemplazando 2 tests que protegían la constante `True` -- incluido un
  test que confirma el mismo umbral que `_select_market` ya usa).
- **Regresión de Fase 1/2**: los 7 tests originales de
  `test_market_matcher.py` pasan SIN modificación. Todos los demás
  archivos de Fase 1/2 que construyen `DataQuality(...)` (≈15 archivos)
  siguen pasando sin tocar una sola línea -- el campo nuevo tiene
  default `None`.
- **Regresión de Fase 3**: `test_policy_decision.py`/`test_policy_fail_safe.py`
  (Paso 3.4.5, escenario "catálogo completo activo") confirmados sin
  cambios -- sus fixtures no fijan `side_selection_confidence`
  explícitamente, así que siguen recibiendo `None` por defecto y
  `unresolved_side_mapping` sigue disparando exactamente igual que
  antes en esos escenarios "sin evidencia".
- **Suite completa**: `pytest -q` → **899 passed, 0 failed** (895 tras
  el cierre del roadmap + 8 nuevos, 4 de Fase 1 + 4 de Fase 3, neto 0
  por el reemplazo en `test_hard_hold_rules.py`).
- **`data/models/`**: únicamente `.gitkeep`.
- **`v2.0-baseline`**: sin mover.

### Impacto arquitectónico (resumen)

D-2 pasa de "decisión pendiente, bloqueo incondicional" a "resuelta,
bloqueo condicionado a evidencia real por registro". `unresolved_side_mapping`
ya no es un techo estructural absoluto sobre `ENTER` -- ahora se
comporta como el resto del catálogo Hard Hold, activo por registro según
datos reales. **Esto NO habilita `ENTER` real por sí solo**: D-3
(fórmula de costos reales, `net_ev_status` siempre `UNKNOWN`) sigue
bloqueando `ev_neto_strength` como mínimo crítico del Soft Score,
independientemente de D-2. D-1 (histórico real) sigue bloqueando toda
evaluación con significancia estadística real. La conclusión
CONDITIONAL GO de `FASE3_AUDIT_REPORT.md` §15 se mantiene: 2 decisiones
pendientes en vez de 3, ninguna resuelta por asunción.

## 0.18 Investigación y reencuadre de D-3: fees reales de Kalshi (2026-07-31, NO RESUELTA)

### Contexto y autorización

Tras resolver D-2, el usuario pidió priorizar D-3 (fórmula de costos
reales) antes de abrir D-1 (histórico), "porque completa el modelo
económico del motor antes de comenzar la integración con datos
históricos" -- misma disciplina: detenerse ante cualquier contradicción,
reportar con alternativas, esperar aprobación.

### Investigación (mismo rigor que D-2, con un resultado distinto)

Verificación directa contra datos y código propios: ningún payload de
Kalshi jamás capturado (`data/raw/kalshi/*.json`, ~2000+ mercados en 8
capturas) contiene un campo de fee/comisión; `src/connectors/kalshi.py`
solo llama a `/events`/`/markets`, nunca un endpoint de fees -- coincide
exactamente con la premisa original de D-3.

**Pero D-3 estaba mal encuadrada**: no es "esperar a que Kalshi exponga
un campo" -- Kalshi cobra vía una **fórmula pública basada en precio**
(`kalshi.com/docs/kalshi-fee-schedule.pdf`, "Fee Schedule for July
2026 - 7.7.26 Update" según los resultados de búsqueda), no un campo por
mercado. Se intentó `WebFetch` a la fuente primaria **3 veces**; las 3
devolvieron HTTP 429 (límite de tasa del servidor). Dos fuentes
secundarias (búsqueda web sintetizada + `pm.wiki`, que dice citar el fee
schedule oficial) convergen en la estructura: `taker_fee ≈ 0.07 × precio
× (1-precio)` por contrato (simétrica, máximo en precio=0.50,
`maker_fee ≈ 25%` del taker) -- pero DIFIEREN en la regla de redondeo
exacta, y ninguna es la fuente primaria verificada.

### Decisión (reportada, autorizada explícitamente: NO implementar)

El usuario aprobó explícitamente **no** codificar la fórmula con esta
evidencia -- "prefiero mantener `net_ev_status=UNKNOWN` antes que
introducir un cálculo financiero basado únicamente en fuentes
secundarias" -- mismo estándar de evidencia que D-2 (verificación
directa, nunca de memoria ni de fuentes no primarias), aplicado aquí en
sentido contrario: en D-2 la evidencia directa SÍ alcanzaba; en D-3 no
alcanza, y el sistema se queda como estaba en vez de forzar una
resolución. El usuario pidió explícitamente dejar la infraestructura
preparada para incorporar la fórmula "inmediatamente después de validar
la fuente primaria".

### Implementado (Fase 3 únicamente -- cero cambios de Fase 1/2 en este paso)

`src/payoff/payoff_model.py` -- nueva función
`_estimate_kalshi_taker_fee(price) -> Optional[float]`: **siempre
devuelve `None`**, con un docstring extenso que documenta la
verificación pendiente, cita la fuente primaria exacta, y advierte
explícitamente contra rellenarla con la fórmula de fuentes secundarias
sin repetir la verificación. `estimate_payoff()` ahora calcula
`entry_fee` probando primero el campo real del registro
(`record.market.exchange_fee`, sigue siendo siempre `None` en la
práctica -- Kalshi no lo expone) y, si falta, consulta el punto de
enganche (`platform == "KALSHI"` únicamente) -- que hoy también devuelve
siempre `None`. **Cero cambio de comportamiento observable**:
`entry_fee` sigue siendo `None` en todos los escenarios reales,
`net_ev_status` sigue siendo `NetEvStatus.UNKNOWN` siempre, exactamente
como antes de este paso.

### Contratos afectados

Ninguno. `PayoffEstimate` (Paso 3.0) no cambia -- `entry_fee` ya era
`Optional[float]`, la nueva lógica solo decide de dónde intenta leerlo,
nunca cambia su tipo ni sus invariantes.

### Auditoría de este cambio

- **Tests nuevos**: 3 en `tests/unit/test_payoff_model.py` -- confirman
  que el punto de enganche devuelve `None` para 6 precios distintos
  (incluido `None`), que `entry_fee` sigue `None` vía el punto de
  enganche cuando `platform=KALSHI`, y que plataformas distintas de
  KALSHI no lo consultan en absoluto. Documentación ejecutable: si
  alguien rellena `_estimate_kalshi_taker_fee()` sin pasar por esta
  misma verificación, el primer test falla.
- **Regresión**: los 22 tests originales de `test_payoff_model.py`
  (incluidos los que ya confirmaban `net_ev_status=UNKNOWN` universal,
  Paso 3.2) pasan SIN modificación.
- **Suite completa**: `pytest -q` → **902 passed, 0 failed** (899 tras
  la resolución de D-2 + 3 nuevos).
- **`data/models/`**: únicamente `.gitkeep`. **`v2.0-baseline`**: sin
  mover. **Fase 1/2**: cero archivos tocados en este paso (a diferencia
  de D-2).

### Documentación actualizada

`PLAN_MASTER_FASE3.md` §8, `FASE3_AUDIT_REPORT.md` §13/§15 -- D-3
marcada como "REENCUADRADA", no como "resuelta" -- distinción
deliberada: D-2 se resolvió con evidencia verificada; D-3 se investigó,
se entendió mejor, y se dejó preparada, pero sigue abierta.

### Estado para continuar

**D-3 sigue sin resolver.** Próximo paso si se retoma: reintentar
`WebFetch` a `https://kalshi.com/docs/kalshi-fee-schedule.pdf` (el 429
puede ser temporal, no un bloqueo permanente), o que el usuario
proporcione el contenido verificado del fee schedule oficial. Cuando
eso ocurra, el único cambio necesario es rellenar el cuerpo de
`_estimate_kalshi_taker_fee()` con la fórmula confirmada y actualizar
`net_ev_status`/`ev_neto_strength` en consecuencia -- ningún otro
archivo debería necesitar cambios, ese es el propósito del punto de
enganche. **D-1 (histórico real) permanece como la única decisión
restante no abordada todavía.**

**Reintento (2026-08-01, tras el cierre formal de Fase 3, D-1 ya
resuelta):** el usuario pidió reintentar la verificación de la fuente
primaria. Dos `WebFetch` contra el dominio oficial:
`https://kalshi.com/docs/kalshi-fee-schedule.pdf` (mismo PDF de siempre)
y `https://kalshi.com/docs/fees` (ruta alternativa dentro del mismo
dominio) -- **ambas devolvieron HTTP 429** de nuevo. Sin verificación
inequívoca, D-3 sigue sin resolver, sin ningún cambio de código.
`_estimate_kalshi_taker_fee()` sigue devolviendo siempre `None`, sin
tocar.

## 0.19 Resolución de D-1: contradicción operacional, Política de Retención, reactivación permanente (2026-08-01, RESUELTA)

### Contexto y autorización

Tras el reencuadre de D-3 (§0.18), el usuario autorizó abrir D-1
(captura histórica) "siguiendo el mismo proceso de auditoría: si
detectas cualquier contradicción arquitectónica, contractual o de
diseño, detente, repórtala y espera aprobación".

### Contradicción operacional encontrada (no de código)

Investigación directa de `launchctl print
gui/501/local.prediction-market-engine.run-e2e-historical` mostró un
registro activo (`runs = 3`, `last exit code = 0`), no el error
`"Could not find service"` que la documentación describía. Evidencia
cruzada:

- `logs/run_e2e.stdout.log` (552 KB) registraba **7 ejecuciones reales**
  entre 2026-07-29 y 2026-07-31, con llamadas reales a MLB Stats API,
  ESPN Tennis, SofaScore y Kalshi.
- `data/engine.db` mostraba escrituras reales recientes en
  `event_snapshots` (660+ filas nuevas).
- `scripts/run_e2e.py` no fija sus propios paths de log -- las rutas
  solo coinciden con las de `StandardOutPath`/`StandardErrorPath` del
  plist si `launchd` lo invocó, descartando una ejecución manual.

Esto contradecía directamente `CONTINUITY.md` (esta misma sección, texto
histórico): *"El LaunchAgent sigue DESCARGADO... Debe permanecer
descargado hasta finalizar la Fase 2 completa"* -- en algún momento
posterior al cierre de Fase 2, el LaunchAgent fue cargado
(`launchctl bootstrap`) fuera de cualquier sesión de este proyecto
documentada, sin autorización de Fase 3. Reportado de inmediato, sin
tomar ninguna acción, siguiendo la disciplina estándar de "detente y
reporta".

**Resolución (Alternativa 1, aprobada):** `launchctl bootout` sobre el
job activo, restableciendo el estado documentado. Verificado:
`launchctl print` volvió a devolver `"Could not find service"`,
`launchctl list` dejó de mostrarlo. Revisión de
`scripts/run_e2e.py`/`scripts/pipeline_lock.py` confirmó que
`--mode historical` no tiene comportamiento oculto ni guardas de
confirmación -- coincide exactamente con lo documentado en el commit
`f931822`. Ninguna otra contradicción arquitectónica o contractual
encontrada.

### Política de Retención de Datos (prerrequisito exigido antes de reactivar)

El usuario pidió cerrar la política de retención/purgado (recomendación
#1 y #7 de `FASE2_CIERRE_FINAL.md` §7) antes de reactivar D-1 de forma
permanente. Investigación previa a diseñar encontró una segunda
contradicción real: la recomendación original pedía "purgado de
`event_snapshots`/`feature_snapshots`", pero esas tablas son
**append-only a nivel de base de datos** (`src/storage/history_repository.py`,
triggers `RAISE(ABORT, ...)` en `UPDATE`/`DELETE`) y su inmutabilidad es
un contrato explícito de `TEMPORAL_REPRODUCIBILITY_SPEC.md` §3
(reproducibilidad determinística). Reportado, con 3 alternativas; el
usuario aprobó la Alternativa 1: **retención indefinida, sin purga, para
las tablas históricas del motor** -- rotación/compresión/purga
únicamente para `data/raw/*.json` y `logs/*.log`, más respaldo periódico
de `data/engine.db` completo. Archivado en frío de las tablas del motor
queda explícitamente diferido.

Documento resultante: [`DATA_RETENTION_POLICY.md`](DATA_RETENTION_POLICY.md)
(propuesta completa, basada en tasas de crecimiento reales medidas:
~2 MB/día en `engine.db`, ~9 MB/corrida en `data/raw`, 129 GiB libres).

### Implementado (mecanismo de la política, Fase 3 únicamente)

- `scripts/data_maintenance.py`: funciones puras e inyectables
  (`classify_raw_file`, `classify_rotated_log`, `file_age_days`,
  `process_raw_files`, `rotate_log_if_needed`, `purge_old_logs`,
  `backup_database`, `prune_old_backups`, `run_maintenance`) -- mismo
  patrón de pureza que `estimate_payoff`/`calibrate` (`now` inyectable,
  sin I/O oculto). Backup de `engine.db` vía la API de backup en
  caliente de `sqlite3` (segura en concurrencia con `run_e2e.py`, no
  ejecuta SQL sobre las tablas del motor). Lock de instancia única
  propio (`data/.maintenance.lock`, reutiliza
  `scripts/pipeline_lock.py`), independiente del lock de
  `run_e2e.py`. Nunca actúa sobre archivos con menos de 1 día de
  antigüedad.
- `scripts/launchd/local.prediction-market-engine.data-maintenance.plist`:
  segundo LaunchAgent, diario a las 03:00, mismo protocolo que el
  histórico (`RunAtLoad=false`, versionado en el repo, copia instalada
  en `~/Library/LaunchAgents/`).
- `config/settings.py`: nueva constante `DATA_BACKUPS_DIR` (`data/backups/`),
  mismo patrón que los directorios existentes.
- `.gitignore`: `data/backups/*` (excepto `.gitkeep`), `data/.maintenance.lock`.

### Contratos afectados

Ninguno. Este paso es puramente operacional (`scripts/`, `config/settings.py`,
documentación) -- cero cambios en `src/`.

### Auditoría de este cambio

- **Tests nuevos**: 25 en `tests/unit/test_data_maintenance.py` --
  umbrales exactos de clasificación (7/90/14 días), guarda de antigüedad
  mínima, rotación por tamaño y por cambio de día, backup+restauración
  verificada byte-a-byte, poda de backups, idempotencia end-to-end, y un
  test AST (no substring, mismo patrón que Paso 3.4.1) que falla si
  `data_maintenance.py` alguna vez importa `history_repository`.
- **Suite completa**: `pytest -q` → **927 passed, 0 failed** (902 previos
  + 25 nuevos).
- **`data/models/`**: únicamente `.gitkeep`. **`v2.0-baseline`**: sin
  mover (verificado explícitamente: `2d7e29329fef6c7bfe6ed2e6e31dcc9f26ca30df`,
  intacto). **Fase 1/2 (`src/`)**: cero archivos tocados.
- Dry-run manual contra `data/raw/` real de producción confirmó que
  ningún archivo actual (todos <3 días) sería tocado -- comportamiento
  esperado, sin pérdida de datos recientes.

### Reactivación (D-1 RESUELTA)

Con el mecanismo implementado, probado y auditado, ambos LaunchAgents
fueron cargados de forma permanente:
`local.prediction-market-engine.run-e2e-historical` (captura horaria,
D-1) y `local.prediction-market-engine.data-maintenance` (mantenimiento
diario 03:00) -- ambos vía `launchctl bootstrap` desde sus copias en
`~/Library/LaunchAgents/`, verificados con `launchctl list`/`launchctl print`
tras la carga. `RunAtLoad=false` en ambos: cargar no dispara una corrida
inmediata, solo arma el próximo ciclo.

### Documentación actualizada

`DATA_RETENTION_POLICY.md` (nuevo), `FASE2_CIERRE_FINAL.md` §7 punto 1
(D-1) y punto 7 (purgado) marcados resueltos, `PLAN_MASTER_FASE3.md` §8
(D-1 marcada RESUELTA).

### Estado para continuar

**Las 3 decisiones pendientes de Fase 3 quedan cerradas**: D-1 resuelta
(captura histórica activa de forma permanente, con mantenimiento
automatizado), D-2 resuelta (§0.17), D-3 reencuadrada y documentada como
dependencia externa verificable (§0.18, sin resolver por diseño --
requiere fuente primaria). No hay ningún trabajo de Fase 3 adicional
autorizado en este momento. El histórico real (`event_snapshots`/
`feature_snapshots`) empezará a acumular volumen suficiente para
calibración/backtesting con datos reales de forma orgánica a partir de
ahora -- ningún paso de código adicional es necesario para eso, solo
tiempo de captura.

## 0.20 CIERRE FORMAL DE FASE 3 (2026-08-01)

**Fase 3 queda declarada oficialmente cerrada.** Todo el alcance REQUIRED
FOR PHASE 3 (`IMPLEMENTATION_ROADMAP_FASE3.md`) está implementado,
testeado (927 tests, 0 regresiones) y committeado. Las 3 decisiones
pendientes de la auditoría original (`FASE3_AUDIT_REPORT.md` §13) están
cerradas: D-1 resuelta (§0.19), D-2 resuelta (§0.17), D-3 reencuadrada y
documentada como dependencia externa verificable, no resuelta por diseño
(§0.18). Informe completo: [`FASE3_CIERRE_FINAL.md`](FASE3_CIERRE_FINAL.md).

El usuario aprobó el cierre explícitamente, reconociendo la disciplina
de detenerse ante cada contradicción arquitectónica/contractual/operacional
encontrada durante todo el proceso (rectificación de `CalibrationOutput.model_version`
§0.3.1, invariante de `AnalysisHealth` §0.14, contradicción operacional
del LaunchAgent y de la política de purgado §0.19, entre otras).

**Estado para la siguiente fase**: ver `FASE3_CIERRE_FINAL.md` §5 para la
propuesta de alto nivel (no un plan aprobado) — orden de dependencia:
acumulación orgánica de histórico real → calibrador entrenado →
verificación de D-3 → backtesting/Shadow Mode reales → recalibración de
heurísticas → solo entonces, lógica de clasificación ENTER/WATCH/PASS.
Ningún trabajo de Fase 4 está autorizado todavía — requiere su propia
auditoría contractual/arquitectónica antes de un plan de ejecución,
siguiendo el mismo proceso institucional usado en Fase 2 y Fase 3.

## 0.21 Fase 4 — Paso 4.0A: Resolución de D-4A, backfill puntual de `event_results` (2026-08-01)

### Contexto y autorización

Tras la Revisión 2 de `FASE4_EXECUTION_PLAN.md` (D-4 separada en D-4A/D-4B,
Coverage Gate y auditoría de calidad de labels incorporados al roadmap —
ver el propio documento y su historial de commits), el usuario aprobó
explícitamente D-4A, D-4B y el alcance de §4/§5, y autorizó comenzar
**exclusivamente** con el Paso 4.0A, con instrucción explícita de no
avanzar a 4.0B ni a 4.1 sin nueva aprobación tras presentar este informe.

### Alcance ejecutado (exactamente el declarado en el plan, §6 Paso 4.0A)

Backfill puntual, manual, de `event_results` para todo lo ya capturado
desde el 2026-07-25. **Cero cambios de código** — se ejecutaron
`scripts/sync_mlb_results.py`/`scripts/sync_tennis_results.py` tal como
existen desde Fase 2, sin modificar ninguna línea. Único diseño
aplicado: calcular `--lookback-days` suficiente para cubrir el rango real
observado (`2026-08-01` menos `2026-07-25` = 7 días atrás → `--lookback-days 8`,
inclusive de hoy) y confirmar, antes de ejecutar, que la captura de tenis
en producción usa siempre `--tour atp` (default de `run_e2e.py`, sin
`--tour` en el `.plist` del LaunchAgent) — verificado contra el prefijo
real `espn_tennis_atp_*` en `event_snapshots`, así que no se sincronizó
WTA (nunca se capturó).

Comandos ejecutados (uno por deporte, ambos vía `.venv`, ninguno con
efectos fuera de `event_results`):

```
python scripts/sync_mlb_results.py --lookback-days 8
python scripts/sync_tennis_results.py --tour atp --lookback-days 8
```

### Evidencia verificada (antes/después, medida directamente en `data/engine.db`, no solo el resumen impreso por los scripts)

| Métrica | Antes | Después |
|---|---|---|
| `event_results` (total) | 0 | **295** |
| `event_results` MLB | 0 | 97 |
| `event_results` TENNIS (ATP) | 0 | 198 |

Resumen impreso por los scripts: MLB — 97 nuevos, 2 ya registrados
(colisión dentro de la misma corrida, no histórico previo — la tabla
estaba en 0 antes de ejecutar), 15 aún no decididos, 0 postergados/
cancelados, 0 ambiguos. Tenis (ATP) — 198 nuevos, 879 ya registrados
(alto solapamiento esperado: el scoreboard de ESPN devuelve partidos ya
vistos en consultas de días adyacentes dentro de la misma corrida — el
propio chequeo de idempotencia de `sync_tennis_event_results` es lo que
produce este número, no un error), 278 aún no decididos, 0 ambiguos.

Verificaciones independientes, no basadas en el resumen de los scripts:

- **Sin duplicados reales**: `SELECT event_id, COUNT(*) FROM event_results
  GROUP BY event_id HAVING COUNT(*) > 1` → conjunto vacío. Cero filas en
  conflicto.
- **Distribución de resultados sin sesgo evidente**: MLB
  46×`PARTICIPANT_A_WON`/51×`PARTICIPANT_B_WON`; Tenis (ATP)
  114×`PARTICIPANT_A_WON`/84×`PARTICIPANT_B_WON` — sin ceros ni
  concentración sospechosa en un solo valor.
- **Sin fuga temporal** (muestra verificada directamente, no solo
  confiando en la lógica ya probada de `mlb_baseline.py`/
  `tennis_baseline.py`): para pares `feature_snapshots`↔`event_results`
  del mismo `event_id`, `computed_at < recorded_at` en el 100% de la
  muestra inspeccionada.
- **`source`** puebla correctamente `mlb_results_sync`/`tennis_results_sync`
  en el 100% de las filas nuevas — trazabilidad de origen intacta.
- **`git status`/`git diff --stat`**: árbol de trabajo limpio tras la
  ejecución — `data/engine.db` está en `.gitignore`, así que esta
  operación no produce ningún cambio en archivos versionados por sí
  misma.
- **Suite completa re-ejecutada**: **927 passed, 0 failed** — sin
  regresión, esperado dado que no se tocó ningún archivo de `src/`.

`event_snapshots`/`feature_snapshots` siguieron creciendo en paralelo
durante esta ventana (el LaunchAgent horario nunca se detuvo): 815→1179 /
722→1086 respectivamente, sin relación con este paso — se registra aquí
solo para que los números de la auditoría original de
`FASE4_EXECUTION_PLAN.md` §1.4 no se lean como desactualizados sin
explicación.

### Auditoría final

- Ningún archivo de `src/`, `scripts/`, ni ningún contrato tocado —
  confirmado por `git status`/`git diff --stat` vacíos.
- `event_results.count() > 0` (criterio de aceptación del Paso 4.0A,
  `FASE4_EXECUTION_PLAN.md` §6) — **cumplido**, 295 filas, ambos
  deportes representados.
- D-4A queda **resuelta**. D-4B, GATE-0, Coverage Gate y la auditoría de
  calidad de labels **siguen sin resolver/sin ejecutar** — este paso no
  los toca, por diseño explícito del alcance aprobado.
- Ningún umbral de entrenamiento (300 MLB / 50 Elo MLB / 30 tenis,
  `FASE4_EXECUTION_PLAN.md` §2) se evalúa todavía contra estos números —
  eso es explícitamente el Paso 4.2, no este paso. 97 resultados MLB
  siguen por debajo de los tres umbrales aplicables; 198 de tenis ya
  superan el umbral de 30, pero sin Coverage Gate ni auditoría de
  calidad de labels ejecutados, esa cifra no autoriza avanzar a
  entrenamiento — se deja constancia para el próximo paso, no se actúa
  sobre ella aquí.

### Estado para continuar

**Paso 4.0A cerrado y verificado.** Por instrucción explícita del
usuario, **no se avanza a Paso 4.0B ni a Paso 4.1** sin nueva
aprobación — este informe se presenta primero, a la espera de esa
aprobación.

## 0.22 Fase 4 — Paso 4.0B: Resolución de D-4B, sincronización continua de `event_results` (2026-08-01)

### Contexto y autorización

El usuario aprobó el informe final del Paso 4.0A y autorizó comenzar el
Paso 4.0B con la misma disciplina (diseño → implementación → tests →
auditoría final → evidencia verificable), instrucción explícita de no
avanzar a Paso 4.1 sin nueva aprobación.

### Diseño

Nuevo script `scripts/sync_results.py`, combinando
`sync_mlb_event_results`/`sync_tennis_event_results`
(`src/pipelines/mlb_results_sync.py`/`tennis_results_sync.py`, Fase 2,
**cero cambios**) en una sola invocación diaria — mismo patrón que
`scripts/data_maintenance.py`: función de orquestación inyectable
(`run_results_sync(hist, mlb, espn, today=None, ...)`, mismo estilo que
`run_maintenance()`) envuelta por un `main()` fino con lock de instancia
única propio (`data/.sync-results.lock`, vía `scripts/pipeline_lock.py`
ya existente, sin modificar). `--lookback-days=3` por defecto para ambos
deportes — el mismo umbral ya usado y testeado en
`sync_mlb_results.py`/`sync_tennis_results.py` desde Fase 2, no uno
nuevo inventado para este paso. Tenis solo sincroniza ATP (confirmado en
Paso 4.0A: `run_e2e.py --tour` default `atp`, sin flag en el `.plist` de
captura — WTA nunca se captura, sincronizarla no tendría ningún
`feature_snapshot` con el que emparejarse).

Nuevo LaunchAgent `local.prediction-market-engine.sync-results`
(`scripts/launchd/*.plist`, versionado): `StartCalendarInterval` diaria
03:30 local (30 min después de `data-maintenance`, separación operativa
limpia — no estrictamente necesaria para la concurrencia, ya garantizada
por locks independientes y el `timeout=30.0` de
`HistoryRepository._connect`, pero evita que dos jobs diarios toquen
`data/engine.db` en el mismo instante exacto). `RunAtLoad=false`, mismo
motivo que los otros dos LaunchAgents.

### Implementación

- `scripts/sync_results.py` (nuevo).
- `tests/unit/test_sync_results.py` (nuevo, 5 tests) — mismo patrón de
  `monkeypatch`/`tmp_path` que `test_mlb_results_sync.py`/
  `test_tennis_results_sync.py`, sin re-testear la lógica de mapeo de
  resultados (ya cubierta ahí): combinación de ambos deportes en un solo
  resumen, tour por defecto ATP, idempotencia en una segunda llamada,
  un error de fetch de un deporte no bloquea al otro,
  `lookback_days` independiente por deporte.
- `scripts/launchd/local.prediction-market-engine.sync-results.plist`
  (nuevo, validado con `plutil -lint` → OK).
- `.gitignore`: añadida `data/.sync-results.lock` (mismo patrón que las
  otras dos entradas de lock ya existentes).

Cero archivos de Fase 1/2/3 modificados.

### Pruebas

5 tests nuevos, todos en verde. Suite completa: 927 + 5 = **932 passed,
0 failed** (re-ejecutada dos veces, antes y después de cargar el
LaunchAgent, sin regresión en ningún momento).

### Evidencia verificable (más allá de los tests unitarios)

- **Dry-run manual** (`python scripts/sync_results.py`, sin `launchctl`)
  contra `data/engine.db` real: idempotente (0 registros nuevos —
  `event_results` se mantuvo en 295, todo ya sincronizado por el Paso
  4.0A), exit 0.
- **Contención de lock real, no solo mockeada**: proceso en segundo
  plano sosteniendo `data/.sync-results.lock` durante 5s, corrida
  concurrente de `sync_results.py` → `LockAcquisitionError` capturado
  correctamente, **exit code 75** (`EXIT_ALREADY_RUNNING`, mismo
  convenio que `run_e2e.py`/`data_maintenance.py`).
- **`git status`/`git diff --stat`**: limpios salvo los 4 archivos
  declarados (`sync_results.py`, `test_sync_results.py`, el `.plist`,
  `.gitignore`) — nada fuera de alcance.

### Carga del LaunchAgent (D-4B, confirmación explícita separada obtenida antes de ejecutar, Regla 6)

Antes de tocar `launchctl`, se reportó explícitamente que cargar un
LaunchAgent nuevo es una acción operativa de otra clase de riesgo que
implementar código, aunque D-4B ya estuviera aprobada en términos
generales — se pidió confirmación específica, el usuario respondió "Sí,
cargar y probar ahora".

- `.plist` copiado a `~/Library/LaunchAgents/`, `plutil -lint` → OK.
- `launchctl bootstrap gui/501 ...` → exit 0. `launchctl list` mostró
  `LastExitStatus=0` **antes** de cualquier ejecución real —
  verificado explícitamente que era solo el valor por defecto:
  `logs/sync_results.std{out,err}.log` no existían todavía en ese
  momento (`RunAtLoad=false`, diseño deliberado, ningún efecto
  secundario solo por cargar).
- `launchctl kickstart -k gui/501/local.prediction-market-engine.sync-results`
  → exit 0, forzó una ejecución real inmediata (sin esperar al
  calendario de las 03:30). Verificado tras la corrida:
  `logs/sync_results.stdout.log` con el resumen esperado (0 nuevos, 25
  MLB / 360 tenis ya registrados — coincide exactamente con lo esperado
  dado el estado ya sincronizado), `stderr.log` solo con el warning
  benigno ya conocido de `urllib3`/LibreSSL, `launchctl list` con
  `LastExitStatus=0` correspondiente a esta ejecución real (timestamp
  del log coincide con el momento del `kickstart`, no con el dry-run
  manual anterior), `event_results` sin cambios (295, idempotente).

### Auditoría final

- Ningún archivo de `src/` tocado — confirmado por `git diff --stat`.
- Criterio de aceptación del Paso 4.0B (`FASE4_EXECUTION_PLAN.md` §6):
  **cumplido** — LaunchAgent cargado, `LastExitStatus=0` tras al menos
  una ejecución real verificada, sin coincidir en horario con
  `run-e2e-historical` (lock independiente, cadencia diaria vs. horaria).
- D-4B queda **resuelta**. GATE-0, Coverage Gate y la auditoría de
  calidad de labels **siguen sin ejecutar** — este paso no los toca, por
  diseño explícito del alcance aprobado.
- Tres LaunchAgents activos de forma permanente en la máquina:
  `run-e2e-historical` (horaria), `data-maintenance` (diaria 03:00),
  `sync-results` (diaria 03:30, nuevo).

### Estado para continuar

**Paso 4.0B cerrado y verificado. D-4A y D-4B quedan ambas resueltas.**
Por instrucción explícita del usuario, **no se avanza a Paso 4.1** sin
nueva aprobación — este informe se presenta primero, a la espera de esa
aprobación. Próximo paso pendiente de autorización: Paso 4.1
(orquestador captura → Policy Engine → `OpportunityRepository`), con su
pregunta de diseño abierta ya señalada en `FASE4_EXECUTION_PLAN.md`
(dónde vive el orquestador).

## 0.23 Fase 4 — Paso 4.1: Orquestador (captura → Policy Engine → OpportunityRepository) (2026-08-01)

### Contexto y autorización

El usuario aprobó `ORCHESTRATOR_SPEC.md` en su totalidad (Alternativa 2
de §9.1, mapeo `PROVISIONAL_V1` de §9.2, evaluar ambos lados YES/NO de
§9.3, arquitectura §2, flujo §4, manejo de errores §5, enmiendas §8),
añadiendo un requisito arquitectónico nuevo: extensibilidad — deportes
futuros deben incorporarse sin modificar el núcleo del orquestador. Se
documentó como §2.3 (`SportAdapter`) antes de escribir código, comiteado
por separado (`39203c2`). Autorizó implementación completa
(implementación, tests unitarios, tests de integración, auditoría
final, evidencia verificable), instrucción explícita de no avanzar al
Paso 4.2 sin nueva aprobación.

### Correcciones encontradas durante la implementación (reportadas, no ocultas)

1. **`enter_global_threshold=101.0` (aprobado en §9.1) viola el propio
   contrato**: `PolicyManifest._validate_invariants` exige
   `_require_percent_range` (`[0,100]`) también sobre
   `enter_global_threshold`, no solo sobre `watch_global_threshold` —
   `101.0` habría lanzado `ValidationError` en el primer intento de
   construir el manifiesto. Corregido a `100.0` (el techo real del
   contrato) — sigue satisfaciendo el espíritu de la Alternativa 2
   (límite, no una estimación): `100.0` exige un `aggregate_soft_score`
   perfecto, y `ENTER` permanece bloqueado de forma independiente
   porque `ev_neto_strength` es siempre `None` (no compensable). No
   requirió nueva aprobación del usuario — es una corrección técnica
   para lograr el mismo valor aprobado en concepto, no un cambio de
   decisión. `ORCHESTRATOR_SPEC.md` §9.1/§10/§13 actualizados con la
   corrección documentada explícitamente.
2. **Orden de construcción corregido**: el flujo original de §4.2
   calculaba `confidence_profile` como paso 4 (compartido entre ambos
   lados), pero `ConfidenceProfile.opportunity_id` es obligatorio y
   `opportunity_id` solo se conoce dentro del bucle por lado (pasos
   5-6) — `confidence_profile` se mueve a calcularse una vez por lado,
   no una vez por registro (costo despreciable, función pura sin I/O).
3. **`previous_signal_id` mal entendido inicialmente**: la primera
   implementación lo llenaba con `previous_opportunity.opportunity_id`
   (identidad estable, no cambia entre versiones). `CONTRACTS_FASE3.md`
   §12 y `tests/unit/test_opportunity_repository.py` confirman que debe
   encadenar al `evaluation_id` de la `OpportunityEvaluation` anterior
   — corregido antes de ejecutar ningún test, detectado por lectura
   directa del contrato.
4. **`feature_schema_version` bug propio**: la primera versión de
   `evaluate_opportunity` escribía `policy_manifest.policy_version` en
   ambos campos (`policy_version` y `feature_schema_version`) —
   corregido para usar `CURRENT_FEATURE_SET_VERSION`
   (`src/features/registry.py`, `"phase2_registry_v1"`) en
   `feature_schema_version`, detectado por lectura de código antes de
   ejecutar, no por un test que fallara.

Ninguna de las 4 requirió reabrir la aprobación del usuario — son
correcciones técnicas para lograr exactamente lo ya aprobado, detectadas
por lectura de contrato/código durante la implementación, no
desviaciones de diseño.

### Implementado

**Enmiendas aditivas a código ya cerrado** (§8 de `ORCHESTRATOR_SPEC.md`,
señaladas explícitamente antes de tocarlas):
- `src/pipelines/mlb_pipeline.py`/`tennis_pipeline.py`:
  `MlbPipelineResult`/`TennisPipelineResult` ganan
  `feature_inputs_list`/`feature_cutoffs` (aditivo, cero cálculo nuevo
  — ya se computaban internamente y se descartaban al retornar).
- `src/opportunity/schemas.py`: `OpportunityEvaluation.model_version`
  rectificado de `str` a `Optional[str] = None` — mismo error de
  transcripción ya corregido una vez en `CalibrationOutput.model_version`
  (Paso 3.1, §0.3.1), esta vez en `OpportunityEvaluation` (Paso 3.5),
  nunca detectado porque ningún test construía ese contrato desde un
  `PModelOutput` real.

**Código nuevo** (paquete `src/orchestration/`, ninguna regla de
negocio nueva — pura composición de Fase 2/3 ya cerrada):
- `sport_adapter.py` — `SportAdapter` (extensibilidad, §2.3).
- `signal_builder.py` — `build_signal_inputs()`, primer compositor real
  de `SignalInputs` del proyecto; captura explícitamente (no silencia)
  el caso `exchange_fee` poblado + `NotImplementedError` de
  `compute_ev_*_neto` (D-3).
- `confidence_profile_builder.py` — `build_confidence_profile()`,
  mapeo `PROVISIONAL_V1` aprobado (§9.2), reescala `[0,1]->[0,100]`
  explícitamente (`ConfidenceProfile` exige `_require_percent_range`).
- `decision_pipeline.py` — `evaluate_opportunity()` (una `Opportunity`+
  `OpportunityEvaluation` por `(record, side)`) y `run_decision_pipeline()`
  (batch, aislamiento de fallos por registro y por lado — el
  orquestador NO hereda la fragilidad ya documentada de
  `mlb_pipeline.py`/`tennis_pipeline.py`, que sí abortan el lote ante
  una excepción no capturada).

**Config nuevo**: `config/policy/mlb_v1.json`/`tennis_v1.json` —
generados programáticamente reutilizando únicamente constantes ya
aprobadas (`HARD_BLOCK_RULE_IDS`/`HARD_HOLD_RULE_IDS` completos,
`DEFAULT_SOFT_SCORE_WEIGHTS`, `DEFAULT_CRITICAL_MINIMUMS`,
`DEFAULT_PENDING_LINEUP_HOURS_THRESHOLD`, etc.), tenis excluye
`unconfirmed_pitcher` (específica de MLB). `enter_global_threshold=100.0`/
`watch_global_threshold=0.0` (Alternativa 2 corregida, ver arriba).
Ambos validados con `validate_policy_manifest()` antes de escribirse
(`save_policy_manifest`, sin cambios).

**Wiring**: `scripts/run_e2e.py::_run()` gana un tercer bloque, después
de los bloques MLB/tenis existentes — opera sobre
`mlb_result.records`/`tennis_result.records` ya en memoria, sin volver
a leer la base de datos. `SPORT_ADAPTERS: Dict[Sport, SportAdapter]` a
nivel de módulo — incorporar un deporte nuevo requiere solo añadir su
entrada ahí, cero cambios en `src/orchestration/`.

### Pruebas

- `tests/unit/test_signal_builder.py` (6), `test_confidence_profile_builder.py`
  (10), `test_decision_pipeline.py` (8, incluida la garantía central de
  aislamiento de fallos por registro Y por lado, probada con
  `monkeypatch` inyectando un fallo real; test de arquitectura AST
  confirmando que ningún paquete de Fase 3 importa
  `src/orchestration/`; regresión fijando que `ENTER` nunca aparece
  con el manifiesto real aprobado).
- `tests/unit/test_opportunity_schemas.py`: 2 nuevos, espejo exacto de
  la rectificación ya aplicada a `CalibrationOutput` en el Paso 3.1.
- `tests/integration/test_e2e_real.py`: 1 nuevo
  (`test_orchestrator_end_to_end_real`) — mismo patrón ya establecido
  del archivo (API real, `tmp_path` exclusivamente, nunca
  `data/engine.db`): captura real de MLB → orquestador completo →
  `OpportunityRepository`, con el manifiesto real aprobado, confirma
  `MODEL_NOT_TRAINED` en cascada y `ENTER` ausente contra datos reales.
- Suite completa: 934 (tras §0.21/§0.22 + 2 de la rectificación) + 6 +
  10 + 8 + 1 = **959 passed, 0 failed**.

### Evidencia verificable (corrida real contra `data/engine.db` de producción)

`python scripts/run_e2e.py --mode sample` ejecutado manualmente (1
juego MLB + 5 partidos de tenis):

- Tablas `opportunities`/`opportunity_evaluations` **creadas por primera
  vez** en `data/engine.db` (`CREATE TABLE IF NOT EXISTS` de
  `OpportunityRepository`, nunca antes instanciado contra la base real
  — confirma el hallazgo §1.6 de `ORCHESTRATOR_SPEC.md`).
- MLB: 1 registro evaluado, sin `market_id` (matching de Kalshi no
  resuelto para ese evento) → 0 oportunidades, correctamente omitido
  (§4.2), no fabricado.
- Tenis: 5 registros evaluados, 3 con `market_id` → **6 oportunidades
  creadas** (3 eventos × 2 lados), **6 evaluaciones**, 0 errores.
- Verificado directamente por SQL (no solo el resumen impreso):
  `SELECT signal_type, COUNT(*) FROM opportunity_evaluations` →
  `WATCH: 6` — **cero `ENTER`**, tal como predice §1.7.
  `model_version IS NULL` en las 6 filas (honesto, `MODEL_NOT_TRAINED`).
  Inspección completa de una fila (`evaluation_json`): `p_model=null`,
  `edge=null`, `ev_neto=null` en cascada, `market_price=0.42` (de
  `yes_ask` real), `confidence=0.8259...` (de `quality_score` real) —
  nada fabricado, todo trazable a una fuente real o `None`.
- `git status`/`git diff --stat` limpios salvo los 13 archivos
  declarados (7 modificados, 6 nuevos) — nada fuera de alcance.
- `data/models/` intacto, solo `.gitkeep`.

### Auditoría final

- Ningún cambio de comportamiento en `src/policy/`, `src/opportunity/`
  (salvo la rectificación de contrato §8.2, aditiva/ampliadora, no
  restrictiva) — confirmado por `git diff --stat`.
- Criterio de aceptación del Paso 4.1 (`ORCHESTRATOR_SPEC.md` §12):
  **cumplido** — filas reales verificadas por SQL, `ENTER` nunca
  aparece (documentado, no investigado como anomalía), aislamiento de
  fallos probado por test, enmiendas exactamente las declaradas,
  manifiestos validados, suite en verde, `CONTINUITY.md` actualizado
  antes del commit.
- Extensibilidad (requisito añadido por el usuario): verificada por el
  test de arquitectura AST (§11) — ningún paquete de Fase 1/2/3 importa
  `src/orchestration/`, y `decision_pipeline.py` nunca importa
  `mlb_baseline`/`tennis_baseline`/`registry` directamente.

### Estado para continuar

**Paso 4.1 cerrado y verificado.** Por instrucción explícita del
usuario, **no se avanza a Paso 4.2** sin nueva aprobación — este
informe se presenta primero. Próximo paso pendiente de autorización:
Paso 4.2 (Verificación de GATE-0 y Coverage Gate como chequeo
repetible) y Paso 4.2.1 (auditoría de calidad de labels).

## 0.24 Fase 4 — Paso 4.2: GATE-0 + Coverage Gate como chequeo repetible (2026-08-01)

### Contexto y autorización

El usuario aprobó el informe final del Paso 4.1 y autorizó el Paso 4.2
con la misma disciplina (implementación incremental, tests unitarios,
tests de integración, auditoría final, evidencia verificable), sin
avanzar al Paso 4.2.1 (auditoría de calidad de labels, un paso distinto
en el roadmap) sin nueva aprobación.

### Implementado

**Enmienda aditiva a código ya cerrado de Fase 2** (señalada
explícitamente, mismo patrón que las de Paso 4.1): `MlbTrainingDataset`/
`TennisTrainingDataset` (`src/models/mlb_baseline.py`/`tennis_baseline.py`)
ganan un campo `exclusions: Dict[str, int]` — los 5 contadores
(`wrong_sport`/`wrong_version`/`no_result`/`leakage`/`non_binary_result`)
que `build_mlb_training_dataset`/`build_tennis_training_dataset` ya
calculaban internamente, hasta ahora solo expuestos como texto libre
dentro de `warnings`. Cero cálculo nuevo, cero cambio de comportamiento
en `samples`/`size`/`warnings`.

**Código nuevo**:
- `src/evaluation/gate_report.py` — `build_sport_gate_report()`, función
  de solo lectura (sin efectos secundarios; "pura" en el sentido usado
  en todo el proyecto, no en el sentido de "sin I/O"). Combina, por
  deporte: GATE-0 (`feature_snapshots.count()`/`event_results.count()`
  crudos contra N_min) y el Coverage Gate (`dataset.size` — filas
  etiquetadas y utilizables, ya filtradas por el dataset builder real —
  sobre el total de `feature_snapshots`). Reutiliza LITERALMENTE
  `build_mlb_training_dataset`/`build_tennis_training_dataset` (Fase 2,
  sin tocar su lógica) vía inyección (`build_dataset_fn`), mismo
  principio de extensibilidad que `SportAdapter` (Paso 4.1) — este
  módulo no importa ni decide qué deportes existen.
- `scripts/check_training_gates.py` — CLI de invocación manual, sin
  lock (de solo lectura, seguro en paralelo con cualquier otro script),
  imprime el reporte de ambos deportes.

**Sin umbral fijado para el Coverage Gate** — decisión explícita ya
tomada en `FASE4_EXECUTION_PLAN.md` §6 Paso 4.2 ("se decide con
evidencia real cuando GATE-0 esté cerca de cumplirse"), respetada aquí:
el reporte expone el ratio, nunca lo compara contra un número inventado.

### Pruebas

- `tests/unit/test_gate_report.py` (8 nuevos): conteos filtrados
  correctamente por prefijo/versión/deporte, GATE-0 cumplido solo
  cuando ambos conteos superan el umbral, `coverage_labeled_count`
  coincide exactamente con `build_mlb_training_dataset(hist).size` real
  (no un mock), `coverage_ratio=None` cuando no hay `feature_snapshots`,
  `exclusions`/`warnings` idénticos a los del dataset builder real,
  prefijo de tenis, y una prueba explícita de que el reporte no
  modifica `HistoryRepository` (antes/después idénticos).
- `tests/unit/test_mlb_baseline.py`/`test_tennis_baseline.py`: cada uno
  de los 5 tests ya existentes de exclusión (uno por categoría) ganó
  una aserción sobre `dataset.exclusions[...]`, en vez de duplicar
  cobertura en un archivo nuevo.
- `tests/integration/test_e2e_real.py`: 1 nuevo
  (`test_gate_report_builds_honestly_on_real_mlb_pipeline_output_without_results`),
  mismo patrón ya establecido (API real, `tmp_path` exclusivamente):
  confirma que, sin `event_results` sincronizados en ese entorno
  aislado, GATE-0 reporta honestamente "no cumplido" y el Coverage Gate
  0 etiquetados — nunca fabricado.
- Suite completa: 959 (cierre de §0.23) + 8 + 1 = **968 passed, 0
  failed**.

### Evidencia verificable (corrida real contra `data/engine.db` de producción, de solo lectura)

`python scripts/check_training_gates.py`:

| | MLB | TENNIS |
|---|---|---|
| `feature_snapshots` (versión actual) | 118 | 1338 |
| `event_results` | 97 | 198 |
| GATE-0 `mlb_classifier` (N=300) | no cumplido | — |
| GATE-0 `mlb_elo` (N=50) | **CUMPLIDO** | — |
| GATE-0 `tennis_classifier` (N=30) | — | **CUMPLIDO** |
| Coverage (etiquetados/total) | 87/118 = 73.73% | 600/1338 = 44.84% |

Consistencia cruzada verificada: el `wrong_sport=1338` que reporta el
desglose de exclusiones de MLB coincide exactamente con el total de
`feature_snapshots` que reporta TENNIS — confirma que ambos reportes
escanean la misma tabla real, sin doble conteo ni omisión.

**Primera vez que GATE-0 se evalúa contra números reales**: el baseline
Elo de MLB y el clasificador de tenis ya cumplen su umbral de volumen
bruto — esto **no autoriza entrenar nada todavía** (ni siquiera lo
pretende: es exactamente el chequeo informativo que este paso debía
producir, nada más) — el clasificador principal de MLB (N=300) sigue
lejos, y el Coverage Gate (sin umbral fijado, por diseño) muestra que
una fracción significativa de lo capturado en tenis (55%) todavía no
tiene etiqueta utilizable, mayormente por `no_result`/`leakage`
temporal, no por partidos irrelevantes.

`git status`/`git diff --stat` limpios salvo los 8 archivos declarados
(5 modificados, 3 nuevos). `data/models/` intacto, solo `.gitkeep`.

### Auditoría final

- Cero cambio de comportamiento en `build_mlb_training_dataset`/
  `build_tennis_training_dataset` más allá de exponer `exclusions`
  (aditivo) — confirmado por los 44 tests ya existentes de ambos
  archivos, sin modificar ninguno, solo extendidos con una aserción.
- Criterio de aceptación del Paso 4.2 (`FASE4_EXECUTION_PLAN.md` §6):
  **cumplido** — reporte reproducible, sin efectos secundarios, `now`
  no aplica aquí (el reporte no tiene componente temporal propio más
  allá de lo que ya encapsula el dataset builder), cero duplicación de
  la lógica de exclusión (verificado por test: `report.exclusions ==
  real_dataset.exclusions` literalmente).
- El script es invocable manualmente en cualquier momento, sin lock,
  sin escribir nada — no desbloquea ni activa nada por sí solo.

### Estado para continuar

**Paso 4.2 cerrado y verificado.** Por instrucción explícita del
usuario, **no se avanza al Paso 4.2.1** (auditoría de calidad de
labels) sin nueva aprobación — este informe se presenta primero.

## 0.25 Fase 4 — Paso 4.2.1: Auditoría de calidad de labels (2026-08-01)

### Contexto y autorización

El usuario aprobó el informe final del Paso 4.2 y autorizó continuar
con el Paso 4.2.1 (auditoría de calidad de labels) con la misma
disciplina (implementación incremental, tests unitarios, tests de
integración, evidencia verificable, auditoría final), sin avanzar al
Paso 4.3 sin nueva aprobación. A diferencia del Paso 4.1, el usuario no
pidió un documento de diseño separado antes de implementar — el alcance
ya estaba suficientemente detallado en `FASE4_EXECUTION_PLAN.md` §6
Paso 4.2.1 (4 chequeos concretos + una categoría abierta para hallazgos
nuevos "en su momento"), sin ningún umbral/número que inventar.

### Investigación previa (antes de diseñar, contra datos reales)

Antes de implementar se verificó directamente en `data/engine.db` de
producción si las anomalías que el plan anticipaba ya existían:

- Resultados en conflicto por `event_id`: **0** encontrados (295 filas
  de `event_results` en ese momento).
- Duplicados exactos: **0** encontrados.
- Distribución de `result`: 100% binario (`PARTICIPANT_A_WON`/
  `PARTICIPANT_B_WON`) — ningún `CANCELLED`/`POSTPONED` sincronizado
  todavía.
- `sport` inconsistente entre `event_snapshots`/`event_results` para el
  mismo `event_id`: **0** encontrados.

Ninguna anomalía real existe hoy — la auditoría se implementa como
infraestructura preventiva (el propio hallazgo de `ORCHESTRATOR_SPEC.md`
§1.8: `event_results` no tiene `UNIQUE` sobre `event_id`, así que un
conflicto/duplicado es estructuralmente posible aunque no haya ocurrido
todavía), no porque se haya encontrado un problema activo. Se decidió
incluir el chequeo de `sport` inconsistente (mencionado en el plan solo
como ejemplo de "otra anomalía") porque la investigación confirmó que es
barato (ambas tablas ya tienen columna `sport`) y ya estaba señalado
como candidato explícito — no una fabricación de alcance nuevo.

### Implementado

**Código nuevo**:
- `src/evaluation/label_quality_audit.py` — `build_label_quality_report()`,
  función de solo lectura. Detecta y reporta (nunca corrige
  automáticamente, Regla 3): resultados en conflicto por `event_id`,
  duplicados exactos, distribución de resultados no binarios
  (`CANCELLED`/`POSTPONED`/otros — informativo, no una anomalía por sí
  solo, son estados esperados del dominio), `event_id` con `sport`
  inconsistente entre `event_snapshots`/`event_results`. Reutiliza
  literalmente `gate_report.exclusions["no_result"]` (Paso 4.2, vía un
  `SportGateReport` ya construido e inyectado) para `unresolved_count`
  — nunca lo recalcula por separado, exactamente como especificaba el
  plan.
- `scripts/check_training_gates.py` extendido (no un script nuevo — un
  solo comando para "¿hay suficiente histórico, Y es confiable?"):
  imprime la auditoría de labels justo después del reporte de GATE-0/
  Coverage Gate de cada deporte, reutilizando el mismo `SportGateReport`
  ya calculado en esa misma corrida.

**Bug propio corregido antes de la suite completa** (no un hallazgo de
diseño, un error de implementación detectado por el primer test que lo
ejercitó): la primera versión del chequeo de `sport` inconsistente
filtraba `event_results` por `sport == este_deporte` ANTES de comparar
contra `event_snapshots` — exactamente el filtro que excluiría el caso
real a detectar (un `event_result` que reclama el `sport` INCORRECTO
nunca pasaría ese filtro). Corregido: se parte de los `event_id` que
`event_snapshots` ya identifica como este deporte, y se compara contra
el `sport` real (sin filtrar) de sus `event_results`.

### Pruebas

- `tests/unit/test_label_quality_audit.py` (9 nuevos): sin anomalías
  con datos limpios; conflicto detectado y distinguido correctamente de
  un duplicado exacto (mismo valor repetido); distribución de
  `CANCELLED`/`POSTPONED` sin marcarse como anomalía; `unresolved_count`
  verificado literalmente igual a `gate_report.exclusions["no_result"]`
  (con un `SportGateReport` real, no mockeado); mismatch de `sport`
  detectado; un `event_result` huérfano (sin `event_snapshot`
  correspondiente) NO se marca como mismatch (sin evidencia con qué
  comparar, no se fabrica una anomalía); `ValueError` si el
  `SportGateReport` inyectado es de otro deporte; sin efectos
  secundarios sobre `HistoryRepository`.
- `tests/integration/test_e2e_real.py`: 1 nuevo
  (`test_label_quality_audit_builds_honestly_on_real_mlb_pipeline_output_without_results`),
  mismo patrón ya establecido (API real, `tmp_path` exclusivamente):
  confirma cero anomalías fabricadas sin `event_results` reales en ese
  entorno aislado, y que `unresolved_count` coincide exactamente con el
  `SportGateReport` real de esa misma corrida.
- Suite completa: 968 (cierre de §0.24) + 9 + 1 = **978 passed, 0
  failed**.

### Evidencia verificable (corrida real contra `data/engine.db` de producción, de solo lectura)

`python scripts/check_training_gates.py` (extendido):

| | MLB | TENNIS |
|---|---|---|
| `event_results` totales | 97 | 198 |
| Sin resolución (= Coverage Gate `no_result`) | 31 | 498 |
| Conflictos por `event_id` | 0 | 0 |
| Duplicados exactos | 0 | 0 |
| No binarios (`CANCELLED`/`POSTPONED`) | 0 | 0 |
| `sport` inconsistente | 0 | 0 |
| **Veredicto** | **sin anomalías** | **sin anomalías** |

Coincide exactamente con la investigación previa por SQL directo — el
código de producción y la verificación manual dan el mismo resultado.
`unresolved_count` (31/498) verificado idéntico a
`gate_report.exclusions["no_result"]` de la misma corrida, confirmando
la reutilización literal, no solo en tests sintéticos sino contra datos
reales.

`git status`/`git diff --stat` limpios salvo los 4 archivos declarados
(2 modificados, 2 nuevos). `data/models/` intacto, solo `.gitkeep`.

### Auditoría final

- Cero cambio de comportamiento en `src/evaluation/gate_report.py`
  (Paso 4.2, ya cerrado) — solo consumido, nunca modificado.
- Criterio de aceptación del Paso 4.2.1 (`FASE4_EXECUTION_PLAN.md` §6):
  **cumplido** — reporte reproducible, `unresolved_count` reutilizado
  literalmente (verificado por test e integración real), ninguna
  corrección automática de datos implementada (solo detección/reporte).
  Estado actual: **sin anomalías reales que resolver** — no bloquea
  nada hacia adelante hoy, pero la infraestructura queda lista para la
  próxima vez que se evalúe antes de entrenar.
- Script sigue siendo de solo lectura, sin lock, invocable en cualquier
  momento.

### Estado para continuar

**Paso 4.2.1 cerrado y verificado. Los 3 pasos que `ORCHESTRATOR_SPEC.md`
§9.2/`FASE4_EXECUTION_PLAN.md` habían dejado pendientes de la Revisión 2
(Coverage Gate, auditoría de labels) quedan ambos implementados.** Por
instrucción explícita del usuario, **no se avanza al Paso 4.3**
(entrenamiento de calibrador real) sin nueva aprobación — este informe
se presenta primero. Recordatorio del propio hallazgo de este paso: GATE-0
ya se cumple hoy para el baseline Elo de MLB y el clasificador de tenis,
pero eso por sí solo no autoriza entrenar — el Paso 4.3 requeriría su
propio diseño y aprobación explícita, evaluando también si conviene
esperar a que el clasificador principal de MLB (N=300) se acerque más.

## 0.26 Fase 4 — Paso 4.3: primer modelo real entrenado (tenis) + corrección de fuga de datos (2026-08-01)

### Contexto y autorización

El usuario aprobó el diseño del Paso 4.3 (`MODEL_TRAINING_SPEC.md`) y
pidió una autoauditoría adicional antes de implementar, contra 4
requisitos explícitos (partición sin data leakage, artefacto
versionado con campos mínimos, estructura preparada para calibración
futura, métricas suficientes para comparar versiones) — ver
`MODEL_TRAINING_SPEC.md` §0.5 y el commit `f2d87ad` para el detalle
completo de la autoauditoría. Autorizó implementación completa con la
misma disciplina de siempre, y confirmó explícitamente (pregunta
separada, Regla 6) ejecutar el entrenamiento real contra
`data/engine.db` de producción como parte de este mismo paso.

### Hallazgo real de la autoauditoría — fuga de datos en `split_dataset_temporally`

**Verificado contra producción, no hipotético**: `split_dataset_temporally`
(`mlb_baseline.py`/`tennis_baseline.py`, código duplicado idéntico)
particionaba por MUESTRA individual, no por `event_id` — un mismo
evento con varias `feature_snapshots` (captura horaria real) podía
tener muestras en `train` Y en `validation` simultáneamente. Antes de
la corrección: **120 de 120 `event_id` distintos del dataset real de
tenis aparecían en ambas particiones** — la validación reportada nunca
midió generalización a eventos nuevos. Ningún test lo detectó porque
los 2 únicos tests que ejercitan la función usan 1 muestra por evento
(partición por muestra y por evento son indistinguibles en ese caso).

**Corregido** en ambos archivos (MLB también, aunque no se entrena en
este paso, por consistencia): partición por `event_id` agrupado (cada
evento representado por su `data_cutoff_timestamp` mínimo). Verificado
tras la corrección, contra los mismos datos reales: **0 de 96/24
eventos train/validation se solapan**. Comportamiento preservado
exactamente para 1 muestra/evento — los 44 tests ya existentes de
ambos archivos pasaron sin modificar ninguna aserción.

### Implementado

- **`split_dataset_temporally`** (ambos archivos) — corrección de
  comportamiento, no aditiva pura (única de las enmiendas de este paso
  que cambia el resultado para datos con >1 muestra/evento).
- **`TennisTrainedArtifact`** — 9 campos nuevos:
  `artifact_sha256` (hash real del `.joblib`, mismo principio que
  `PolicyManifest.manifest_hash`), `calibration_version`/
  `calibration_method` (permanecen `None` — ningún `Calibrator` real
  existe), `ece`/`reliability_diagram` (poblados, reutilizan
  literalmente `src.backtesting.metrics.ece`/`calibration_curve`, Fase
  3 Paso 3.8), `precision`/`recall`/`f1` (poblados, `sklearn`),
  `n_train_events`/`n_validation_events` (transparencia del split
  corregido).
- **`scripts/train_tennis_model.py`** (nuevo) — mismo patrón exacto que
  `scripts/train_mlb_model.py` (Fase 2), primer script de entrenamiento
  de tenis del proyecto.
- **`src/evaluation/gate_report.py`** — parámetro opcional
  `eligible_count_fn` por umbral, corrige el falso positivo de
  `GATE-0[mlb_elo]` (ver siguiente sección).

### Hallazgo adicional — `GATE-0[mlb_elo]` del Paso 4.2 era un falso positivo

Verificado en vivo antes de tocar código: `build_mlb_elo_game_sequence(hist).size
== 41`, no ≥50 — pero `check_training_gates.py` (Paso 4.2) reportaba
`CUMPLIDO` porque comparaba conteos crudos de `feature_snapshots`/
`event_results` (ambos ≥50 individualmente), no la elegibilidad real de
Elo (que no usa `feature_snapshots` en absoluto). Corregido con
`eligible_count_fn={"mlb_elo": lambda h: build_mlb_elo_game_sequence(h).size}`
— retrocompatible, `mlb_classifier`/`tennis_classifier` sin cambios
(verificado por test explícito de no-ruptura). Confirmado tras la
corrección, corrida real: `GATE-0[mlb_elo]: no cumplido` (antes decía
`CUMPLIDO` incorrectamente).

### Pruebas

- Regresión de fuga de datos (ambos archivos): dataset sintético con
  múltiples muestras por evento, confirma 0 solapamiento tras el fix.
- 9 campos nuevos del artefacto: valores dentro de rango, coinciden
  exactamente con llamar `sklearn`/`src.backtesting.metrics`
  directamente sobre la misma validación (no una reimplementación),
  `calibration_version`/`calibration_method` siempre `None`,
  `artifact_sha256` coincide con el hash real del archivo.
- `eligible_count_fn`: override correcto por umbral nombrado, omitir el
  parámetro preserva el comportamiento exacto anterior.
- `scripts/train_tennis_model.py`: mismo patrón de test que
  `train_mlb_model.py` (`INSUFFICIENT_HISTORY` honesto, entrenamiento
  real aislado en `tmp_path`).
- `tests/integration/test_e2e_real.py`: 1 nuevo, mismo patrón ya
  establecido (API real, `tmp_path` exclusivamente) — confirma
  `train_tennis_baseline_model` honesto (`INSUFFICIENT_HISTORY`) contra
  volumen real de un solo partido capturado en el test.
- Suite completa: 978 (cierre de §0.25) + 3 + 2 + 2 + 1 = **986 passed,
  0 failed**.

### Evidencia verificable (entrenamiento real ejecutado contra `data/engine.db` de producción)

`python scripts/train_tennis_model.py`:
- **Primer modelo real del proyecto**: `model_status=TRAINED`,
  `model_version=tennis_baseline_logreg_v1_20260801T184245Z`, 600
  muestras (480 train / 96 eventos, 120 validation / 24 eventos).
- Métricas de validación: `accuracy=0.867`, `precision=0.789`,
  `recall=1.0`, `f1=0.882`, `log_loss=0.334`, `brier_score=0.103`,
  `ece=0.068` (modelo crudo ya razonablemente calibrado, sin necesidad
  aparente urgente de calibración — evidencia real para la decisión
  futura de §10 del diseño). `calibration_version`/`calibration_method`
  confirmados `null` en el JSON de metadata. `artifact_sha256` presente
  (64 caracteres hex).
- **Aviso honesto, no oculto**: `sklearn` emitió `RuntimeWarning`
  (`divide by zero`/`overflow`/`invalid value encountered in matmul`)
  durante el ajuste de `LogisticRegression` — comportamiento ya
  existente del algoritmo de Fase 2 (no introducido por este paso,
  `class_weight="balanced"` sobre un dataset pequeño con posible
  cuasi-separación perfecta en alguna categoría de ronda). No bloquea
  `TRAINED` ni invalida las métricas, pero se registra aquí para que
  quede visible, no silenciado.
- `python scripts/check_training_gates.py` re-ejecutado:
  `GATE-0[mlb_elo]: no cumplido` (corregido), `mlb_classifier`/
  `tennis_classifier` sin cambios respecto a §0.25/§0.24.
- **Orquestador confirmado recogiendo el modelo real**, verificado por
  SQL directo tras una corrida manual (`run_e2e.py --mode sample`):
  6 nuevas `opportunity_evaluations` con
  `model_version=tennis_baseline_logreg_v1_20260801T184245Z`,
  `calibration_version` todavía `NULL` (honesto), `signal_inputs.model_status=TRAINED`,
  `p_model` con valores reales (`0.263`, `0.002`, ...) por primera vez
  en el proyecto -- `edge` también real, `signal_type=WATCH` en el
  100%, **`ENTER` sigue sin aparecer nunca** (D-3 sigue bloqueando
  independientemente, confirmado, no solo asumido).
- `git status`/`git diff --stat` limpios salvo los 10 archivos
  declarados (8 modificados, 2 nuevos) — `data/models/*.joblib`/
  `*.metadata.json` gitignored, no aparecen en el diff (mismo patrón ya
  establecido que `data/engine.db`).

### Auditoría final

- Ningún cambio de comportamiento fuera de lo declarado — la única
  enmienda no puramente aditiva (`split_dataset_temporally`) está
  señalada explícitamente y verificada retrocompatible para el caso ya
  cubierto por tests.
- Criterio de aceptación del Paso 4.3 (`MODEL_TRAINING_SPEC.md` §12):
  **cumplido** en su totalidad — script existe, split corregido y
  verificado sin solapamiento, 9 campos nuevos calculados y
  persistidos correctamente, `GATE-0[mlb_elo]` corregido, entrenamiento
  real ejecutado con confirmación explícita separada, artefacto
  inspeccionado, recogida real por el orquestador verificada por SQL,
  `ENTER` sigue ausente, suite en verde.
- `data/models/` ya no está vacío por primera vez en el proyecto —
  contiene el primer artefacto real, gitignored (no versionado, mismo
  tratamiento que `data/engine.db`).

### Estado para continuar

**Paso 4.3 cerrado y verificado.** Por instrucción explícita del
usuario, **no se avanza a ningún paso posterior** sin nueva aprobación
— este informe se presenta primero. Próximo paso futuro, explícitamente
sin diseñar todavía (`MODEL_TRAINING_SPEC.md` §10): calibración real
(Platt/isotónica) de este modelo, una vez se decida sobre qué partición
ajustarla y con qué umbral mínimo — ninguno definido hoy en ningún
documento aprobado. MLB (clasificador y Elo) siguen sin alcanzar sus
umbrales — este paso no adelantó ningún trabajo de MLB sin datos reales
suficientes.

## 0.27 Calibración real (Platt) del modelo de tenis — resultado negativo, no desplegada (2026-08-01)

### Contexto y autorización

El usuario pidió retomar la Fase 4 (que en realidad seguía abierta —
ver contradicción resuelta abajo) en vez de avanzar directo a la Fase
5 (servicio HTTP) que había pedido inicialmente. Investigado antes de
proponer nada (Regla 1): `e7f74d5` (cierre real del Paso 4.3) dice
literalmente "awaiting approval to proceed to any further step — do
not auto-advance", y no existe `FASE4_CIERRE_FINAL.md`. Contradicción
reportada explícitamente al usuario (Regla 2) contra su afirmación de
que la Fase 4 ya estaba "completada, auditada y aprobada". El usuario
eligió resolver los pendientes antes de la Fase 5. Investigados los 3
puntos abiertos contra datos reales: D-3 (fees Kalshi) sigue en 429 al
reintentar (tercera vez); MLB sigue sin alcanzar sus umbrales
(`mlb_classifier` 87/300, `mlb_elo` 41/50, verificado vía
`check_training_gates.py`); calibración real era el único punto
accionable. El usuario aprobó diseñar E implementar la calibración en
un solo mensaje ("primero un diseño formal... recomienda el método...
Implementa, prueba, audita y presenta evidencia verificable"),
delegando explícitamente la elección de método (Platt vs. isotónica) y
pre-autorizando avanzar de diseño a implementación sin una ronda de
aprobación intermedia — a diferencia de `ORCHESTRATOR_SPEC.md` (Paso
4.1). Mantener D-3/MLB como deuda documentada, sin fecha. **No avanzar
a la Fase 5 hasta que el usuario apruebe este informe.**

### Diseño (`CALIBRATION_SPEC.md`, commit `21b5391`)

Investigación real encontró un hueco previamente no detectado:
`build_signal_inputs` (el compositor de `SignalInputs`, input directo
del Policy Engine) nunca consultaba `CalibrationOutput` — usaba
siempre `model_output.p_model_yes` (el crudo), contradiciendo el
propio invariante ya declarado en `CONTRACTS_FASE3.md` §2 ("en cuanto
exista `calibration_version`, el consumidor debe usar
`p_model_calibrated`"). `decision_pipeline.py` además hardcodeaba
`calibrator=None`. Ambos corregidos como parte de este paso.

Método recomendado: **Platt scaling**, no isotónica — justificado por
el tamaño de muestra real disponible para calibrar (120 muestras/24
eventos, la propia validación ya usada para evaluar el modelo base),
muy por debajo del régimen donde isotónica (no paramétrica) es
confiable según literatura estándar (Niculescu-Mizil & Caruana, 2005).
`CONTRACTS_FASE3.md` §2 ya preveía `"PLATT_V1"`/`"ISOTONIC_V1"` como
valores válidos — nombres no inventados.

Estrategia de ajuste: usa la validación ya verificada libre de fuga
respecto al entrenamiento del modelo base (conteos recomputados hoy
coinciden exactamente con el `metadata.json` del artefacto:
train=480/96 eventos, validation=120/24 eventos). Evaluación honesta
vía `GroupKFold` (n_splits=5, agrupado por `event_id`, mismo default
que usa `sklearn` internamente) sobre la misma validación — sin
encoger más el dataset con un tercer split. Calibrador final
desplegable se ajusta sobre las 120 muestras completas. Criterio de
aceptación explícito (§6): el cableado de producción solo se activa si
`calibrated_ece_oof <= raw_ece` — si la evidencia real dice lo
contrario, detenerse y reportar, nunca desplegar en contra de ella.

### Hallazgo adicional durante la implementación — `load_latest_tennis_artifact` nunca cargaba 9 campos ya persistidos

`_save_tennis_artifact_metadata` (Paso 4.3) escribe `n_train_events`/
`n_validation_events`/`precision`/`recall`/`f1`/`ece`/
`reliability_diagram`/`calibration_version`/`calibration_method`/
`artifact_sha256` en el `metadata.json`, pero `load_latest_tennis_artifact`
nunca los volvía a leer (quedaban en sus defaults `0`/`None`/`""` al
cargar el artefacto) — hueco real, detectado porque el propio test de
este paso (`artifact.raw_ece == base_artifact.ece`) falló al
comparar contra un artefacto CARGADO, no el objeto en memoria recién
entrenado. Corregido.

### Implementado

- **`src/calibration/platt_calibrator.py`** (nuevo) — `PlattCalibrator`
  satisface el `Calibrator` Protocol existente (`calibration_layer.py`,
  sin tocar); `fit_platt_calibrator` ajusta `LogisticRegression` de 1
  feature sobre `p_raw` (Platt scaling clásico).
- **`src/calibration/tennis_calibrator_training.py`** (nuevo) —
  `TennisCalibratorArtifact` (persistencia independiente, prefijo
  `tennis_calibrator_platt_v1_*`, emparejada 1:1 a `base_model_version`
  — nunca aplica un calibrador desalineado), `train_tennis_calibrator`
  (verifica la validación libre de fuga antes de ajustar, GroupKFold
  OOF, nunca fabrica un calibrador si faltan eventos/clases),
  `load_latest_tennis_calibrator`.
- **`scripts/train_tennis_calibrator.py`** (nuevo) — mismo patrón que
  `train_tennis_model.py`, imprime el criterio de aceptación evaluado.
- **`build_signal_inputs`** (`signal_builder.py`) — parámetro opcional
  `calibration_output`; usa `p_model_calibrated` cuando existe (para
  `signal_inputs.p_model`, edge, EV bruto/neto) vía
  `dataclasses.replace` sobre una copia de `model_output`, preserva el
  comportamiento exacto anterior cuando es `None`.
- **`SportAdapter`** — campo aditivo `load_calibrator_fn` (opcional,
  default `None`). **`decision_pipeline._build_record_context`** lo
  invoca con el `model_version` real cuando existe.
- **`validation_event_ids`** — campo aditivo en `TennisTrainedArtifact`/
  `MlbTrainedArtifact` (MLB por consistencia, sin reentrenar nada),
  persiste los `event_id` exactos del split de validación para que una
  futura calibración/reentrenamiento no dependa de recomputar el split
  contra una base de datos que puede haber crecido. `load_latest_tennis_artifact`/
  `load_latest_mlb_artifact` corregidos para cargarlo (y, en el caso de
  tenis, los 9 campos del hallazgo anterior).

### Pruebas

- `tests/unit/test_platt_calibrator.py` (4 tests, nuevo): contrato del
  Protocol, salida siempre en `[0,1]`, monotonía, determinismo.
- `tests/unit/test_tennis_calibrator_training.py` (6 tests, nuevo):
  sin modelo base → `MODEL_NOT_TRAINED` honesto; ajuste real contra un
  modelo base real entrenado en el mismo test; emparejamiento exacto
  por `base_model_version` en `load_latest_tennis_calibrator`;
  `INSUFFICIENT_HISTORY` honesto cuando la validación tiene menos
  eventos que `cv_folds`; usa `validation_event_ids` persistido cuando
  existe.
- `tests/unit/test_signal_builder.py` (+4 tests): probabilidad
  calibrada sustituye a la cruda (edge/EV distintos); sin
  `calibration_output` el resultado es idéntico al de antes (regresión
  cero); `p_model_calibrated=None` preserva el crudo;
  `MODEL_NOT_TRAINED` sigue siendo `None`.
- `tests/unit/test_decision_pipeline.py` (+2 tests): `load_calibrator_fn`
  invocado con el `model_version` real y aplicado end-to-end (verificado
  en la `OpportunityEvaluation` persistida); sin `load_calibrator_fn`
  (MLB hoy), comportamiento idéntico al anterior. Corregido además un
  test ya existente (`test_failure_in_one_side_does_not_block_the_other_side`)
  cuyo doble de `build_signal_inputs` tenía una firma de 5 argumentos —
  actualizado a 6 (el nuevo parámetro opcional), sin cambiar su
  intención.
- Suite completa: 986 (cierre de §0.26) + 16 = **1002 passed, 0
  failed** (`tests/unit` + `tests/integration`).

### Evidencia verificable (entrenamiento real ejecutado contra `data/engine.db` de producción)

`python scripts/train_tennis_calibrator.py`:
- `calibrator_version=tennis_calibrator_platt_v1_20260801T202949Z`,
  `base_model_version=tennis_baseline_logreg_v1_20260801T184245Z`
  (coincide exactamente con el modelo base real del Paso 4.3),
  120 muestras / 24 eventos, `cv_folds=5`.
- **Resultado real, out-of-fold (GroupKFold), misma validación en
  ambos lados de la comparación**:
  - `raw_ece=0.068` vs. `calibrated_ece_oof=0.137` (**empeora**).
  - `raw_brier=0.103` vs. `calibrated_brier_oof=0.118` (**empeora**).
- **Criterio de aceptación de `CALIBRATION_SPEC.md` §6: NO CUMPLIDO.**
  Con el volumen actual (120 muestras), Platt scaling añade varianza
  de estimación sin corregir una miscalibración real — el modelo crudo
  ya estaba razonablemente calibrado (`ece=0.068`, dato ya conocido
  desde el Paso 4.3), consistente con la propia justificación del
  diseño (§1: Platt necesita "decenas a cientos" de muestras, y 120
  está en el extremo bajo de ese rango).
- Artefacto persistido en `data/models/` como evidencia (`.joblib` +
  `.metadata.json`, gitignored, mismo tratamiento que el modelo base) —
  **no se descarta**, es evidencia real de un resultado honesto.
- Acción tomada, verificada por el propio código (no solo declarada):
  se revirtió el cableado de `scripts/run_e2e.py`
  (`SPORT_ADAPTERS[Sport.TENNIS]` vuelve a construirse sin
  `load_calibrator_fn`) **antes** de que la próxima corrida horaria del
  LaunchAgent pudiera recogerlo automáticamente. Confirmado en vivo:
  `SPORT_ADAPTERS[Sport.MLB].load_calibrator_fn is None` y
  `SPORT_ADAPTERS[Sport.TENNIS].load_calibrator_fn is None`, ambos
  idénticos al estado previo a este paso.
- `git status`/`git diff --stat` limpios salvo los archivos declarados
  en cada uno de los 3 commits de este paso — `data/models/*.joblib`/
  `*.metadata.json` gitignored, no aparecen en ningún diff.

### Auditoría final

- Ningún cambio de comportamiento fuera de lo declarado en
  producción: la infraestructura de calibración existe y está
  probada, pero **no se activó** — verificado en vivo, no solo
  argumentado.
- Criterio de aceptación de `CALIBRATION_SPEC.md` §12 (implícito en
  §6): **cumplido en el sentido correcto** — el diseño exigía
  detenerse si la evidencia contradice el despliegue, y eso es
  exactamente lo que ocurrió. No es un paso fallido: es un paso que
  produjo una respuesta honesta ("calibrar no ayuda hoy") en vez de
  una fabricada.
- Hueco real corregido en código ya cerrado de Fase 3/4
  (`build_signal_inputs` no consumía `CalibrationOutput`,
  `load_latest_tennis_artifact` no cargaba 9 campos ya persistidos) —
  ambos señalados explícitamente, ninguno oculto en el diff.
- D-3 y MLB permanecen exactamente como estaban (deuda documentada,
  sin fecha, bloqueados por factores externos) — ningún intento nuevo
  de resolverlos más allá de la verificación de estado de hoy.
- 3 commits: `21b5391` (diseño), `cc55986` (implementación + tests),
  `8a41685` (entrenamiento real + reversión del cableado tras evidencia
  negativa).

### Estado para continuar

**Este paso está cerrado y verificado. Por instrucción explícita del
usuario, no se avanza a la Fase 5 hasta que apruebe este informe.**
Calibración real de tenis queda como infraestructura lista pero
inactiva — reconsiderar solo si el volumen de validación de tenis
crece sustancialmente (sin umbral numérico fijado, evitando inventar
uno sin evidencia). D-3 (fees Kalshi) y entrenamiento de MLB
permanecen bloqueados por factores externos, sin fecha, exactamente
como en el cierre del Paso 4.3.

## 0.28 Fase 5 — servicio HTTP local `/analyze` (FastAPI) (2026-08-01)

### Contexto y autorización

Tras aprobar el informe de calibración (§0.27), el usuario pidió cerrar
formalmente la Fase 4 (documentando D-3/MLB/calibración como deuda
técnica, sin resolver ninguna) e iniciar la Fase 5: convertir el motor
en un servicio HTTP local con FastAPI, endpoint `/analyze` que reciba
"el identificador de un evento de Robinhood/Kalshi" y devuelva
P_model/P_market/P_consensus_no_vig/EDGE/EV bruto y neto/incertidumbre
desglosada/recomendación ENTER-WATCH-PASS/variables más influyentes,
reutilizando el motor existente sin duplicar lógica ni modificar la
predicción, con documentación, pruebas, comando `uvicorn`, ejemplos de
uso, y auditoría técnica final corrigiendo cualquier deficiencia.
`FASE4_CIERRE_FINAL.md` se escribió primero (mirroring
`FASE2_CIERRE_FINAL.md`/`FASE3_CIERRE_FINAL.md`).

Investigación previa (Regla 1) encontró dos puntos reales, reportados
antes de diseñar: **Robinhood no está integrado en el proyecto**
(único rastro: `MarketData.robinhood_price_observed`, vestigial, nunca
poblado) -- confirmado con el usuario, el endpoint sirve solo Kalshi.
**`P_consensus_no_vig` no es utilizable con datos reales hoy**
(`src/pricing/odds_consensus.py` requiere odds ya etiquetadas YES/NO,
capa nunca construida, diferida en Fase 2) -- el usuario ya lo había
anticipado ("si está disponible"). El usuario resolvió los dos puntos
de arquitectura genuinamente suyos vía `AskUserQuestion`: frescura de
datos = **reejecutar el pipeline en vivo por request** (no leer el
último snapshot cacheado), con metadatos de frescura obligatorios en
la respuesta (`analysis_timestamp`/`market_timestamp`/
`data_freshness_seconds`); identificador = ticker real de Kalshi
(implícito en su pedido original). Diseño completo en
`HTTP_SERVICE_SPEC.md` (commit `2a36be1`).

### Implementado

Nuevo paquete `src/api/` (capa de presentación pura, cero lógica de
predicción/policy/edge/EV nueva):
- **`event_resolver.py`**: `resolve_ticker(ticker)` -- deriva sport/tour
  del prefijo de serie (`KXMLBGAME`/`KXATPMATCH`/`KXWTAMATCH`), pide en
  vivo TODOS los eventos abiertos de esa serie (`KalshiConnector.get_all_events_for_sport`,
  ya existente, ningún endpoint nuevo de Kalshi), localiza el ticker de
  MERCADO exacto (rechaza `event_ticker` explícitamente, con la lista
  de mercados válidos), deriva la fecha del propio `occurrence_datetime`
  ya en vivo, y llama `run_mlb_pipeline`/`run_tennis_pipeline` (Fase
  1/2, sin modificar) para esa fecha -- filtra el registro cuyo
  `market_id` coincide exactamente. Sin match confidente (el matcher
  existente de Fase 1 no llegó al umbral) -> `404` honesto, nunca se
  fuerza un resultado.
- **`analysis_service.py`**: `analyze_ticker(ticker)` -- llama
  `run_decision_pipeline` (Fase 4, sin modificar) con `SPORT_ADAPTERS`/
  `CONFIG_POLICY_DIR` importados LITERALMENTE de `scripts/run_e2e.py`
  (cero redeclaración de esa construcción), recupera la
  `OpportunityEvaluation` real del lado YES (`compute_opportunity_id`/
  `compute_selection_id`, ya existentes) y compone la respuesta.
- **`schemas.py`**: `AnalyzeResponse` (pydantic, capa de presentación).
- **`main.py`**: app FastAPI, `GET /analyze/{ticker}`, traduce
  `ResolverError`/excepciones a 400/404/502 -- nunca un 200 fabricado.
- `requirements.txt`: `fastapi`, `uvicorn`, `httpx` (para
  `TestClient`) -- primera dependencia externa de Fase 5.

### Dos bugs reales encontrados y corregidos durante pruebas manuales contra APIs reales (no hipotéticos)

1. **`staleness_seconds` negativo, rechazado por `AnalysisHealth`**:
   `now` para `run_decision_pipeline` se capturaba al INICIO del
   request, pero `compute_analysis_health` lo compara contra
   `record.data_quality.source_timestamps`, que el pipeline en vivo
   estampa DURANTE el fetch (que tarda decenas de segundos a varios
   minutos) -- esos timestamps quedaban en el futuro respecto a `now`,
   dando `staleness_seconds` negativo. Corregido: `now` para el
   orquestador se captura DESPUÉS de `resolve_ticker()`, nunca antes.
2. **`data_freshness_seconds` negativo** por el mismo motivo:
   `analysis_timestamp` se capturaba al inicio, antes de que
   `market_capture_ts` (dentro de `resolve_ticker`) existiera.
   Corregido: `analysis_timestamp` se captura al FINAL del
   procesamiento (justo antes de responder), garantizando por
   construcción `analysis_timestamp >= market_capture_ts`.

### Hallazgo de rendimiento real (reportado y resuelto con el usuario, no decidido en silencio)

Medido contra APIs reales: pipeline MLB completo (15 juegos/día)
~34s; pipeline de tenis ATP completo (349 partidos/día) **>5 minutos**
con enriquecimiento SofaScore activado -- muy por encima de lo
estimado ("~segundos") al pedir la aprobación del usuario para el
diseño de pipeline-en-vivo. Reportado explícitamente (no absorbido en
silencio) vía `AskUserQuestion`. **Aprobado**: `enrich_sofascore=False`
(parámetro YA EXISTENTE de `run_tennis_pipeline`, ninguna lógica
nueva) SOLO en la vía en vivo de `/analyze` -- la captura programada
(LaunchAgent horario) sigue enriqueciendo completo, sin cambios.
Latencia de tenis bajó a ~30-40s. Añadidos, también aprobados
explícitamente: `enrichment_mode` (`"full"`/`"reduced"`) y
`processing_time_ms` en la respuesta, para monitoreo.

### Pruebas

- `tests/unit/test_event_resolver.py` (14 tests): helpers puros
  (`_sport_and_tour_for_ticker`/`_find_market`/`_date_from_market`) +
  `resolve_ticker` con `KalshiConnector`/`run_mlb_pipeline`/
  `run_tennis_pipeline` monkeypatcheados (ya probados en sus propios
  archivos, no se vuelven a probar aquí) -- happy path, Kalshi caído
  (502), sin match confidente (404), `enrich_sofascore=False` en tenis.
- `tests/unit/test_analysis_service.py` (3 tests): `run_decision_pipeline`
  real (sin mockear) contra `tmp_path`, `resolve_ticker` mockeado --
  composición de la respuesta, orden de `most_influential_variables`,
  efecto secundario de persistencia real verificado por SQL.
- `tests/unit/test_api_main.py` (4 tests): `TestClient`, traducción de
  códigos HTTP, `analyze_ticker` mockeado.
- `tests/integration/test_analyze_real.py` (1 test, `pytest.mark.integration`):
  APIs reales (Kalshi + MLB Stats API), descubre un ticker MLB
  actualmente abierto en vivo, `tmp_path` exclusivamente -- nunca
  `data/engine.db`. Acepta 400/404 como resultado honesto válido (el
  matcher de Fase 1 puede no confirmar el match ese día).
- Suite completa: 1002 (cierre de §0.27) + 22 = **1024 passed, 0
  failed** (`tests/unit` + `tests/integration`, incluyendo red real).

### Evidencia verificable (contra APIs reales en vivo)

`GET /analyze/KXATPMATCH-26AUG01NAKFRI-NAK` (real, capturado durante
este paso): `200 OK`, `p_model=0.00228` (modelo real de tenis del Paso
4.3), `p_market=0.38`, `edge=-0.378`, `recommendation=WATCH`,
`model_version=tennis_baseline_logreg_v1_20260801T184245Z`,
`p_consensus_no_vig=null` (con razón explícita),
`net_ev_status=UNKNOWN` (D-3), `enrichment_mode=reduced`,
`processing_time_ms≈40383`, `freshness.data_freshness_seconds≈40.4`
(positivo, confirmando el fix del bug #2). `GET /analyze/{ticker
inválido}` -> `400` con mensaje real. Confirmado en vivo que un ticker
de Kalshi real y actualmente abierto pero sin match confidente contra
los datos de MLB/tenis de esa fecha produce `404` honesto (caso real
observado con `KXMLBGAME-26AUG011507STLTOR-STL`, discrepancia de 180min
entre MLB Stats API y `occurrence_datetime` de Kalshi -- comportamiento
correcto del matcher de Fase 1, no un bug de este paso).

### Auditoría final

- `git diff --stat` de todo el paso: **ningún archivo fuera de
  `src/api/`/`tests/`/`requirements.txt`/documentación tocado** --
  verificado explícitamente, cero cambios a la lógica de predicción/
  policy/edge/EV de Fases 1-4, tal como exigió el usuario.
- Los 9 campos pedidos por el usuario están presentes en la respuesta;
  `P_consensus_no_vig` honestamente `null` con razón explícita (el
  propio usuario anticipó esta posibilidad).
- Dos bugs reales encontrados en el propio código de este paso
  (staleness/freshness negativos) corregidos antes de dar el paso por
  cerrado, no dejados para después.
- Hallazgo de rendimiento real reportado y resuelto con aprobación
  explícita del usuario, no absorbido ni decidido en silencio.
- `v2.0-baseline` intacto, `data/models/` sin cambios adicionales.
- Cinco commits: `2a36be1` (diseño), `b3dd039` (implementación +
  tests), `12459fa` (documentación), más los dos de cierre de Fase 4
  (`e795ba3`) y este informe.

### Estado para continuar

**Fase 5 (`/analyze`) implementada, probada contra APIs reales, y
documentada.** Explícitamente fuera de alcance (sin cambios): ningún
endpoint adicional, ninguna ejecución de trades (`src/risk/`,
Principio 21), Robinhood, `P_consensus_no_vig` real. D-3 y
entrenamiento de MLB permanecen como deuda técnica documentada, sin
fecha (§ `FASE4_CIERRE_FINAL.md`).

## 0.29 Mapeador Robinhood → Kalshi — investigación + módulo interno (2026-08-03)

### Contexto y autorización

El usuario pidió el siguiente paso natural tras Fase 5: que una futura
extensión de Chrome pueda traducir el evento que el usuario ve en
Robinhood al ticker de Kalshi, para alimentar `/analyze`. Investigación
previa (Regla 1) confirmó dos veces, con evidencia distinta: **la
extensión de Chrome no existe en este repositorio, ni existió nunca**
(búsqueda por archivo/carpeta y `git log --all --full-history` en todas
las ramas, cero resultados) y **Robinhood no tenía ningún rastro de
integración real** (§0.28, `HTTP_SERVICE_SPEC.md`).

Dos preguntas de arquitectura genuinamente del usuario se dejaron
pendientes vía `AskUserQuestion` (formato de entrada del lado Robinhood;
dónde vive el código de la extensión) — ambas descartadas sin responder
en su momento. En vez de asumir, el usuario decidió resolver la primera
inspeccionando él mismo Robinhood en DevTools. Un intento de capturar
esa evidencia como archivo HAR exportado falló repetidamente (el export
nunca se guardó físicamente en disco pese a varios reintentos guiados
paso a paso, incluyendo verificación de `chrome://downloads` y ajuste de
la ubicación de descarga de Chrome) — documentado en el historial de la
sesión, no oculto. El usuario cambió de estrategia: inspección en vivo
directa contra la sesión real de Robinhood del usuario (ya autenticada)
usando la herramienta `claude-in-chrome` (Chrome real del usuario, sin
que Claude manejara credenciales en ningún momento) — método que sí
produjo evidencia verificable.

### Evidencia real obtenida (dos deportes, en vivo, 2026-08-03)

Tres endpoints de `api.robinhood.com` identificados y documentados con
payloads reales en `ROBINHOOD_KALSHI_MAPPER_SPEC.md` §1:
`prediction-markets/v1/event_state` (estructura del evento),
`marketdata/event/contract/quotes/v1` (precios en vivo por contrato,
incluye el campo clave `symbol`), `marketdata/event/contract/fundamentals/v1`
(volumen/open interest, sin utilidad para el mapeo).

**Hallazgo que cambió el diseño** (reportado al usuario antes de escribir
código, con evidencia, no una suposición): el campo `symbol` de
`quotes/v1` es, para tenis, **idéntico byte a byte** al ticker real de
Kalshi (`KXWTAMATCH-26AUG02PEGEAL-PEG`); para MLB, el mismo formato pero
**sin el prefijo `KX`** y sin el segmento de hora que Kalshi a veces
inserta para desambiguar doubleheaders (`MLBGAME-26AUG03WSHPHI-WSH` vs.
un ticker real ya documentado en §0.28 con hora,
`KXMLBGAME-26AUG011507STLTOR-STL`). Ningún endpoint de Robinhood expone
nombres completos de equipos/jugadores — solo abreviaturas de 3 letras.

### Decisión de arquitectura (resuelta explícitamente por el usuario)

Ante el hallazgo, el usuario decidió la estrategia de resolución en tres
niveles, en este orden estricto: **EXACT** (candidato = symbol con `KX`
al frente si falta) → si falla, **SUBSTRING** (determinista, sin
matching difuso, tolera el segmento de hora opcional de Kalshi) → si
también falla, **EVENT_MATCHER** (`market_matcher.find_best_kalshi_event`,
Fase 1, sin modificar, último recurso) — con el requisito explícito de
que cada estrategia usada quede registrada en el log para auditabilidad
completa.

### Implementado

`src/api/robinhood_mapper.py` (módulo Python interno — **sin endpoint
HTTP todavía**, decisión deliberada de alcance mínimo: exponerlo vía
HTTP y construir la extensión requieren decisiones de contrato/alcance
que el usuario no había resuelto en este paso, ver
`ROBINHOOD_KALSHI_MAPPER_SPEC.md` §5): `map_robinhood_symbol_to_kalshi_ticker()`
implementa las tres estrategias sobre `KalshiConnector.get_all_events_for_sport`
(Fase 1, sin endpoints nuevos de Kalshi) y `find_best_kalshi_event`
(Fase 1, sin modificar) — cero lógica de matching nueva más allá de la
construcción/verificación del candidato. `MappingError` honesto
(400/404/409/502) si ninguna estrategia produce un match confidente —
nunca se fabrica un ticker. Cada intento (éxito o fallo, por estrategia)
se registra vía `logging`.

### Pruebas

`tests/unit/test_robinhood_mapper.py` (25 tests, sin red real —
`KalshiConnector` sustituido por un stub): helpers puros, las tres
estrategias por separado (incluyendo el caso ambiguo de substring →
409, y la limitación documentada de que event_matcher rinde peor contra
códigos de 3 letras que contra nombres completos), fallo total (404),
fallo de Kalshi (502), serie no soportada (400 sin llamar a Kalshi).
Suite completa: **1025 passed, 0 failed** — sin regresiones.

### Auditoría de alcance

`git diff --stat` de todo el paso: únicamente `src/api/robinhood_mapper.py`
(nuevo), `tests/unit/test_robinhood_mapper.py` (nuevo),
`ROBINHOOD_KALSHI_MAPPER_SPEC.md` (nuevo) y esta actualización de
`CONTINUITY.md` — ningún archivo de Fase 1-5 modificado.

### Estado para continuar

**Mapeador Robinhood → Kalshi implementado como módulo interno,
verificado con evidencia real, sin endpoint HTTP ni extensión de
navegador todavía.** Siguiente decisión pendiente, explícitamente sin
autorizar en este paso: contrato del endpoint que expondría este
mapeador (`POST /map/robinhood` o equivalente — qué payload exacto
envía la extensión) y dónde vive el código de la extensión (este
repositorio vs. uno aparte) — ver `ROBINHOOD_KALSHI_MAPPER_SPEC.md` §5.

**Nota de auditoría (encontrada en el Paso 0.30, no corregida
retroactivamente):** esta sección afirma "Suite completa: 1025 passed,
0 failed". Verificado en el Paso 0.30 que la suite real en este mismo
commit (`6162ebb`, confirmado con `git stash`) es **1049 passed**, no
1025 — `/analyze` (Paso 0.28) cerró en 1024, este paso documentó "25
tests" nuevos (1024+25=1049, consistente), pero el número final escrito
aquí arriba fue un error de transcripción. Se deja constancia en vez de
reescribir el historial de un paso ya cerrado.

## 0.30 Fase 5 — endpoint HTTP `POST /map/robinhood` (2026-08-03)

### Contexto y autorización

Continuación directa del Paso 0.29: el usuario pidió auditar la
arquitectura y proponer el contrato de `POST /map/robinhood` **antes**
de escribir código ("No implementes todavía"). Propuesta presentada en
el chat (auditoría de capas existentes, contrato Request/Response,
tabla de errores HTTP, boceto del endpoint, estrategia de pruebas, un
punto abierto real — dónde viven los dos Pydantic models nuevos).
Usuario aprobó con 9 decisiones explícitas: opción A (extender
`schemas.py`, no crear `robinhood_schemas.py`), endpoint sin lógica de
mapeo propia, reutilización literal de
`map_robinhood_symbol_to_kalshi_ticker()`, traducción de `MappingError`
igual que `/analyze` con `ResolverError`, separación de
responsabilidades (dos llamadas HTTP independientes, `/analyze` sin
tocar), contrato HTTP tal como se propuso, observabilidad explícita
(symbol/candidato/estrategia/ticker en el log), cero duplicación de
lógica del mapeador, suite completa, auditoría final, y solo entonces
commit.

### Implementado

- `src/api/schemas.py`: `RobinhoodMapRequest` (`symbol: str` obligatorio,
  `game_start: Optional[datetime]`) y `RobinhoodMapResponse`
  (`kalshi_ticker`/`strategy`/`candidate`/`sport`/`sport_key`, todos
  lectura literal de `MappingResult` — cero campos calculados). Docstring
  del módulo ampliado ("Contratos HTTP de la API" en vez de "de
  `/analyze`").
- `src/api/main.py`: nuevo `POST /map/robinhood` — llama a
  `map_robinhood_symbol_to_kalshi_ticker(request.symbol,
  robinhood_start_time=request.game_start)`, traduce `MappingError` →
  `HTTPException(status_code, detail)` (mismo patrón exacto que
  `ResolverError` en `analyze()`), `except Exception` genérico → 502
  (mismo principio "nunca un 200 fabricado"). Descripción de la app
  (`FastAPI(description=...)`) corregida — ya no dice "Robinhood no está
  integrado en el proyecto" sin matiz, ahora aclara que Robinhood sigue
  sin ser fuente de datos del motor, solo el símbolo se traduce.
- `src/api/robinhood_mapper.py`: **cero cambios** (verificado con `git
  diff --stat -- src/api/robinhood_mapper.py`, sin salida) — cumple el
  requisito explícito de no duplicar ni modificar su lógica.

### Observabilidad (decisión #5 del usuario)

El mapeador ya registra, en cada intento por estrategia (éxito o
fallo): `symbol` original, `candidato` construido, `estrategia`
(`exact`/`substring`/`event_matcher`) y `ticker` Kalshi finalmente
seleccionado (`src/api/robinhood_mapper.py`, sin cambios en este paso —
ver Paso 0.29). Investigado antes de escribir código nuevo (Regla 1):
añadir ese mismo logging en `src/api/main.py` habría sido una
duplicación literal de responsabilidad, violando explícitamente la
decisión #6 del usuario ("no dupliques ninguna lógica del mapper"). El
endpoint HTTP solo añade su propio `logger.exception` para el caso de
excepción verdaderamente inesperada (no `MappingError`) — mismo patrón
ya usado por `analyze()`.

### Pruebas

`tests/unit/test_api_main.py` extendido (mismo archivo, mismo patrón
que los tests de `/analyze` — `map_robinhood_symbol_to_kalshi_ticker`
monkeypatcheado, las 3 estrategias no se vuelven a probar aquí, ya
cubiertas en `test_robinhood_mapper.py`): happy path (200 + forma de
respuesta), `game_start` opcional (ausente y presente, verifica
forwarding correcto a `robinhood_start_time`), traducción
`MappingError`→código HTTP parametrizada (400/404/409/502), excepción
inesperada→502, `symbol` ausente→422 (validación automática de
Pydantic). **8 tests nuevos.**

### Auditoría final

- **Sin regresiones**: suite completa `.venv/bin/python -m pytest
  tests/ -q` → **1057 passed, 0 failed** (baseline real 1049, verificado
  con `git stash` contra el mismo commit `6162ebb` antes de estos
  cambios — no el "1025" incorrecto documentado en el Paso 0.29, ver
  nota de auditoría arriba). 1049 + 8 tests nuevos = 1057, exacto.
- **Separación de capas**: `git diff --stat` de todo el paso —
  `src/api/main.py`, `src/api/schemas.py`,
  `tests/unit/test_api_main.py` modificados; `src/api/robinhood_mapper.py`
  **sin cambios**. `main.py` no contiene ninguna de las 3 estrategias de
  matching — solo un `try/except` que traduce `MappingError`, idéntico
  en forma al ya existente para `ResolverError`.
  `/analyze`/`analysis_service.py`/`event_resolver.py` sin tocar.
- **Consistencia arquitectónica**: `POST /map/robinhood` sigue
  literalmente el mismo esqueleto que `GET /analyze/{ticker}` (capa de
  transporte pura, excepción tipada → `HTTPException`, Pydantic para
  request/response). Las dos rutas son independientes -- el mapeo nunca
  invoca `analyze_ticker`/`run_decision_pipeline`.
- **Documentación actualizada**: `API_USAGE.md` (nueva sección `POST
  /map/robinhood` completa — request/response/errores/observabilidad/
  pruebas, más corrección de la nota "Robinhood no está integrado"),
  `ROBINHOOD_KALSHI_MAPPER_SPEC.md` §5 (addendum: el endpoint ya existe,
  referencia a `API_USAGE.md`), este documento.

### Estado para continuar

**`POST /map/robinhood` implementado, probado (1057 tests) y
documentado.** Flujo completo Robinhood→Kalshi→análisis ya disponible
vía dos llamadas HTTP independientes (`POST /map/robinhood` →
`GET /analyze/{kalshi_ticker}`). Pendiente, sin autorizar: la extensión
de Chrome en sí (dónde vive su código) — ver
`ROBINHOOD_KALSHI_MAPPER_SPEC.md` §5. D-3 (fees Kalshi) y entrenamiento
MLB siguen como deuda técnica documentada, sin fecha, sin cambios en
este paso.

## 0.31 Fix: `/analyze` devolvía 404 para un ticker recién resuelto por `/map/robinhood` (2026-08-03)

### Contexto y autorización

El usuario reportó, con evidencia real de su extensión de Chrome ya
funcionando (§0.30 validado end-to-end del lado Robinhood→mapeo): el
mapeador resolvía el ticker Kalshi correctamente (200), pero
`GET /analyze/{kalshi_ticker}` con ESE MISMO ticker devolvía 404 --
instrucción explícita de investigar la causa raíz real, sin bypasses ni
soluciones temporales, corregir en la arquitectura correcta, probar,
levantar el servidor y validar el flujo completo de nuevo.

### Investigación (Regla 1 -- reproducido contra APIs reales, no simulado)

Reproducido en vivo con un ticker MLB real (Washington @ Philadelphia,
2026-08-03): `resolve_ticker("KXMLBGAME-26AUG031840WSHPHI-WSH")` ->
404 "el motor no encontró un match confidente". Investigación por capas:

1. `run_mlb_pipeline` (fecha derivada del ticket) sí encontraba el
   candidato Kalshi correcto por NOMBRE (`Washington Nationals` ~
   `Washington`), pero `match_event` lo rechazaba: "diferencia temporal
   180min excede tolerancia de 90min" -- `MatchMethod.NEEDS_REVIEW`,
   `market_id` nunca se adjuntaba.
2. Cross-validación de las 3 fuentes de tiempo disponibles para ESE
   mismo partido: MLB Stats API `start_time`=`2026-08-03T22:40:00Z`;
   texto `rules_primary` del propio mercado de Kalshi ("originally
   scheduled for Aug 3, 2026 at **6:40 PM EDT**" = 22:40 UTC, coincide
   exacto); campo `occurrence_datetime` del mismo mercado =
   `2026-08-04T01:40:00Z` -- **+180min, no coincide con ninguna de las
   otras dos fuentes, ambas de acuerdo entre sí**.
3. Verificado en los 8/8 partidos MLB reales abiertos ese día: la
   misma diferencia de **exactamente** 180min en el 100% de los casos
   (no ruido/varianza real de partido a partido) -- y
   `occurrence_datetime` idéntico byte a byte a `expected_expiration_time`
   en cada uno.
4. Consultada la documentación oficial de Kalshi
   (`docs.kalshi.com/api-reference/market/get-market.md`, vía WebFetch,
   Regla 3 -- nunca se fabrica una interpretación de un campo externo sin
   verificar la fuente primaria): `occurrence_datetime` = "The recorded
   datetime when the underlying event occurred, **if available**";
   `expected_expiration_time` = "Time when this market is expected to
   expire". Ningún campo estructurado de `GET /events`/`GET /markets/{ticker}`
   documenta la hora de inicio programada.

**Causa raíz confirmada, no especulada**: `occurrence_datetime` de un
mercado de Kalshi que TODAVÍA no ocurrió (cualquier mercado abierto que
`/analyze` fuera a analizar en vivo, el 100% de los casos reales) no
está poblado con la hora de inicio -- Kalshi lo deja igual a
`expected_expiration_time` (una liquidación esperada, `inicio real +
duración típica asumida`) como placeholder hasta que el evento ocurra
de verdad. `src/matching/market_matcher.py::_kalshi_event_start_time`
(Fase 1, usado por `find_best_kalshi_event` en AMBOS pipelines,
MLB y tenis) y `src/api/event_resolver.py::_date_from_market` (Fase 5)
asumían -- sin haberlo verificado nunca contra la documentación real --
que `occurrence_datetime` era la hora de inicio. Bug preexistente a
Fase 5 y a este paso, no introducido por el mapeador Robinhood -- solo
salió a la luz ahora porque es la primera vez que se prueba
`/analyze` con un ticker recién resuelto en vivo por una fuente externa.
**Afectaba (afectaría) al 100% de los tickers MLB reales, no solo a los
resueltos vía Robinhood** -- cualquier llamada directa a `/analyze` con
un ticker MLB real habría fallado igual.

Doble impacto del mismo campo mal interpretado: (a) `_kalshi_event_start_time`
usaba ese valor para el chequeo de tolerancia temporal del matcher
(bloqueaba la confirmación pese a nombre exacto); (b)
`_date_from_market` lo usaba para decidir QUÉ DÍA consultarle a MLB
Stats API -- con el offset cruzando medianoche UTC, pedía el día
siguiente, donde el partido correcto ni siquiera aparecía como
candidato.

### Solución implementada (arquitectura correcta, no un bypass)

**No se ensanchó la tolerancia de 90min** (habría sido el bypass más
obvio y el que el usuario pidió explícitamente evitar) -- eso solo
habría enmascarado el problema y arriesgado fusionar partidos
genuinamente distintos (doubleheaders). En su lugar: el propio *ticker*
de Kalshi embebe la hora local real del partido (mismo formato ya
investigado y documentado para el mapeador Robinhood,
`ROBINHOOD_KALSHI_MAPPER_SPEC.md`) -- verificado exacto contra
MLB Stats API en los 8/8 casos reales. Nueva fuente PRIMARIA de verdad,
con fallback al comportamiento anterior cuando el ticker no trae
segmento de hora (tenis, hoy):

- `src/matching/market_matcher.py`: nuevas `_start_time_from_ticker`
  (fecha+hora -> `datetime` UTC, vía `zoneinfo("America/New_York")` --
  resuelve EDT/EST automáticamente según la fecha real, no un offset
  fijo hardcodeado) y `local_date_from_kalshi_ticker` (pública, solo
  fecha, no requiere segmento de hora). `_kalshi_event_start_time`
  ahora intenta el ticker primero, cae a `occurrence_datetime` solo si
  el ticker no tiene hora parseable -- mismo comportamiento exacto que
  antes para esos casos (tenis).
- `src/api/event_resolver.py::_date_from_market`: mismo patrón,
  reutiliza `local_date_from_kalshi_ticker` en vez de duplicar el
  parseo -- prioriza el ticker, cae a `occurrence_datetime` sin
  cambios cuando no aplica.
- Meses en inglés mapeados explícitamente (`_TICKER_MONTH_ABBR`), no
  `strptime("%b")` (dependiente del locale del sistema).

### Pruebas (regresión, sin tests existentes modificados)

19 tests nuevos, todos verificados contra los valores reales
encontrados en la investigación (mismo ticker/partido/offset real, no
inventados): `tests/unit/test_market_matcher.py` (16 -- `_start_time_from_ticker`/
`local_date_from_kalshi_ticker` unitarios, `_kalshi_event_start_time`
prefiere ticker sobre `occurrence_datetime` engañoso,
`find_best_kalshi_event` end-to-end confirma `EXACT_NAME_TIME` en el
caso real que antes daba `NEEDS_REVIEW`); `tests/unit/test_event_resolver.py`
(3 -- `_date_from_market` prefiere ticker, MLB y tenis;
`resolve_ticker` end-to-end pide la fecha correcta, no la de
`occurrence_datetime`). Suite completa: **1076 passed, 0 failed**
(1057 + 19, sin regresiones -- ningún test preexistente modificado).

### Validación real (servidor levantado, flujo completo repetido)

Encontrado durante la validación: un proceso `uvicorn` **obsoleto** (del
Python del sistema, no de `.venv`) seguía escuchando en el puerto 8000
desde una sesión anterior -- las primeras pruebas post-fix seguían
dando 404 porque golpeaban ESE proceso viejo, no el código corregido.
Detenido y reemplazado por uno nuevo desde `.venv` antes de repetir la
validación (documentado, no silenciado). Con el servidor correcto:

```
POST /map/robinhood {"symbol":"MLBGAME-26AUG03WSHPHI-WSH"}
-> 200 {"kalshi_ticker":"KXMLBGAME-26AUG031840WSHPHI-WSH","strategy":"substring",...}

GET /analyze/KXMLBGAME-26AUG031840WSHPHI-WSH
-> 200 {"event_id":"mlb_823431","participant_a":"Washington Nationals",
        "participant_b":"Philadelphia Phillies","p_market":0.42,
        "recommendation":"WATCH", ...}
```

Flujo completo Robinhood símbolo -> ticker Kalshi -> análisis real,
confirmado con datos en vivo, extremo a extremo.

### Auditoría final

- Sin regresiones: 1076/1076 tests, ningún test preexistente tocado.
- `git diff --stat`: `src/matching/market_matcher.py`,
  `src/api/event_resolver.py` (fix), `tests/unit/test_market_matcher.py`,
  `tests/unit/test_event_resolver.py` (regresión), este documento --
  ningún otro archivo de Fase 1-5 tocado. `robinhood_mapper.py`,
  `analysis_service.py`, `main.py` sin cambios (el bug y el fix viven
  enteramente en la capa de matching/resolución, no en el mapeador ni
  en el endpoint HTTP -- consistente con el reporte del usuario de que
  el mapeador ya funcionaba bien).
- Separación de capas intacta: el fix vive en Fase 1 (`market_matcher.py`,
  compartido por MLB y tenis) y Fase 5 (`event_resolver.py`) -- ninguna
  lógica de mapeo Robinhood se tocó ni se duplicó.

### Estado para continuar

**Flujo Robinhood -> `/map/robinhood` -> `/analyze` validado
extremo a extremo con datos reales, en vivo.** Deuda relacionada,
NO resuelta en este paso (fuera del reporte original del usuario,
requiere su propia decisión): el mismo problema de fondo
(`occurrence_datetime` no confiable pre-evento) probablemente afecta
también a tenis (ATP/WTA) -- verificado que ~94-97% de los mercados
de tenis abiertos hoy también tienen `occurrence_datetime` ==
`expected_expiration_time`, pero los tickers de tenis reales
observados no embeben segmento de hora (a diferencia de MLB hoy), por
lo que el fallback de este paso no lo corrige -- sigue exactamente
igual que antes. D-3 (fees Kalshi) y entrenamiento MLB siguen como
deuda técnica documentada, sin fecha, sin cambios en este paso.
Servidor de prueba (`uvicorn`, PID reportado al usuario en el chat)
queda corriendo para que el usuario siga probando la extensión.

## 0.32 Auditoría completa del flujo extremo a extremo (Robinhood → mapeador → Kalshi → `/analyze`) (2026-08-03)

### Contexto y autorización

El usuario, con el bug de §0.31 ya resuelto/documentado/committeado,
pidió una auditoría completa del flujo: puntos frágiles, dependencias
implícitas, duplicación de lógica, deuda técnica, condiciones de
carrera, oportunidades de simplificación, fallos latentes con otros
deportes/formatos, y manejo de errores (ticker no encontrado, mercado
cerrado, timeout, red, respuesta incompleta, cambios de formato de
Robinhood). Instrucción explícita: corregir solo lo que tenga causa
raíz clara y evidencia real (mismo criterio que §0.31), sin bypasses;
documentar el resto como deuda técnica priorizada; no tocar tenis sin
evidencia equivalente a la de MLB.

### Metodología

Lectura completa de las 7 capas del flujo (`robinhood_mapper.py` →
`event_resolver.py` → `market_matcher.py`/`event_matcher.py` →
`mlb_pipeline.py`/`tennis_pipeline.py` → `kalshi.py`/`base_client.py` →
`main.py`/`schemas.py`), más verificación en vivo contra las APIs
reales (Kalshi, MLB Stats API, ESPN Tennis) donde una duda no se podía
resolver solo leyendo código -- mismo principio de la Regla 1 aplicado
sistemáticamente, no solo al bug puntual de §0.31.

### Hallazgos -- corregidos en este paso (evidencia real, riesgo bajo)

**H1. `robinhood_mapper.py` (estrategia 3, event_matcher) usaba la
tolerancia temporal GENÉRICA de MLB (90min) para CUALQUIER deporte,
incluido tenis.** La llamada a `find_best_kalshi_event` en esa
estrategia omitía `tolerance_minutes` -- a diferencia de
`mlb_pipeline.py`/`tennis_pipeline.py`, que sí pasan explícitamente
`EVENT_TIME_MATCH_TOLERANCE_MINUTES_BY_SPORT[sport]`. Real, no
hipotético: un desfase de 150min entre `robinhood_start_time` y
`occurrence_datetime` -- perfectamente normal en tenis ("orden de
salida a pista", el propio comentario de `config/settings.py` lo
documenta) -- habría dado `NEEDS_REVIEW` y terminado en 404 pese a
nombre exacto, exactamente la misma clase de síntoma que §0.31, en la
ÚLTIMA estrategia de mapeo Robinhood. Fix: pasar
`EVENT_TIME_MATCH_TOLERANCE_MINUTES_BY_SPORT[sport.value]` (constante
YA existente y ya usada correctamente en ambos pipelines -- no se
introduce ningún valor nuevo, solo se corrige un sitio que no la
usaba). 1 test de regresión nuevo (desfase de 150min, falla con 90min,
resuelve con 240min).

**H2. Tres mapas independientes "serie Kalshi -> deporte", solo uno
con verificación de consistencia.** `KALSHI_SPORT_SERIES`
(`config/settings.py`), `_SERIES_TO_SPORT` (`event_resolver.py`, con
`assert` contra el anterior) y `_SERIES_TO_SPORT_KEY`
(`robinhood_mapper.py`, SIN ningún `assert`) codifican el mismo
conocimiento tres veces. Si Kalshi añade una serie nueva y se
actualizan los dos primeros pero se olvida el mapeador Robinhood (o
viceversa), nada lo detecta -- desincronización silenciosa (produciría
un 400 honesto para esa serie vía Robinhood, no un dato incorrecto,
pero sigue siendo deuda real). Fix: `assert set(_SERIES_TO_SPORT_KEY)
== set(KALSHI_SPORT_SERIES.values())` en `robinhood_mapper.py`, mismo
patrón ya usado en `event_resolver.py`. Verificado en vivo: pasa hoy
(las tres series coinciden).

**H3. Constante `_DATE_SEGMENT_LENGTH = 7` duplicada literalmente**
entre `robinhood_mapper.py` y la `_TICKER_DATE_SEGMENT_LENGTH` que
introdujo el fix de §0.31 en `market_matcher.py` -- mismo valor, mismo
significado (`YYMMMDD`), dos definiciones independientes. Fix:
`robinhood_mapper.py` ahora importa la constante de `market_matcher.py`
en vez de redefinirla.

Suite completa tras H1-H3: **1077 passed, 0 failed** (1076 + 1, sin
regresiones -- ningún test existente modificado). Validado de nuevo el
flujo real completo con servidor levantado (`POST /map/robinhood` ->
`GET /analyze/{ticker}`, mismo ticker WSH-PHI de §0.31): 200/200 sin
cambios de comportamiento para MLB.

### Hallazgo mayor -- NO corregido, deuda técnica de alta prioridad (evidencia real, sin fix seguro todavía)

**H4. Tenis (ATP al menos) tiene un problema de matching de la MISMA
FAMILIA que el de §0.31, confirmado con datos reales en vivo, pero SIN
una vía de corrección tan limpia como la de MLB.** Corrida real de
`run_tennis_pipeline("atp", <fecha real>)` contra la API en vivo:
**0 de 310 registros con `market_id` confidente** (todos
`NEEDS_REVIEW`). Investigado más a fondo para no quedarse en el número
crudo (muchos de esos 310 son partidos `TBD` sin rival todavía, o
partidos de ESPN sin mercado Kalshi correspondiente -- eso es
esperado, no un bug): filtrando por **similitud de nombre perfecta
(1.0)** contra un evento real de Kalshi, quedan **31 casos** de
partido genuino con nombre exacto pero rechazado por tiempo -- ej.
`Zheng vs Kecmanovic` (nombre exacto, evento Kalshi real
`KXATPMATCH-26AUG02ZHEKEC` existente): ESPN da inicio real
`2026-08-03T22:00:00Z`, pero `occurrence_datetime` del mercado Kalshi
= `2026-08-02T18:00:00Z` (**-1680min**, más de un día antes, no
minutos). A diferencia de MLB: (a) `occurrence_datetime` y
`expected_expiration_time` de este mercado **NO son idénticos**
(`2026-08-02T18:00` vs `2026-08-03T21:05` -- distintos, contradice la
hipótesis simple de "siempre placeholder de liquidación" verificada
para MLB); (b) el ticker de este mercado (`KXATPMATCH-26AUG02ZHEKEC-ZHE`)
**no embebe segmento de hora** -- verificado que los tickers de tenis
reales observados hoy nunca lo traen (a diferencia de MLB, 44/44 con
hora), así que el fix de §0.31 no tiene nada de qué tirar para tenis;
(c) no existe (verificado contra la documentación oficial de Kalshi,
mismo WebFetch de §0.31) ningún campo estructurado de "hora de inicio
programada", y el texto libre `rules_primary` de tenis NO menciona
hora ("... after a ball has been played", sin fecha/hora) -- a
diferencia de MLB, donde sí la traía literal.

**Hipótesis de trabajo, NO verificada, NO implementada** (por eso
queda como deuda, no como fix): el `occurrence_datetime` de un mercado
de tenis podría representar el inicio de la SESIÓN/orden de salida a
pista del día, no el partido individual -- consistente con que el
tenis no tiene horarios fijos por partido (razón por la que
`EVENT_TIME_MATCH_TOLERANCE_MINUTES_BY_SPORT["TENNIS"]` ya es 240min,
el cuádruple de MLB). Verificar esto requeriría evidencia equivalente
a la de MLB (múltiples partidos reales cruzados contra una fuente de
verdad estructurada) que esta auditoría no pudo reunir en el tiempo
disponible -- **instrucción explícita del usuario: no implementar
ningún cambio de tenis sin esa evidencia**. También relevante:
`GATE-0`/entrenamiento de tenis (Fase 4, §0.26) SÍ logró un
`p_market` real al menos una vez (Nakashima/Fritz, 2026-08-01,
§0.28) -- el problema no es "tenis nunca matchea", es intermitente/
dependiente del contexto, coherente con que la causa no es un offset
constante como en MLB.

**Recomendación**: próxima sesión dedicada, con su propio Design
Proposal (mismo patrón institucional que D-3), reuniendo evidencia
real de varios partidos de tenis con hora conocida por una fuente
independiente (ESPN ya sirve como esa fuente) antes de proponer
ninguna corrección.

### Otros hallazgos -- documentados, sin corregir (fuera de alcance de "no nueva funcionalidad" o riesgo/beneficio desfavorable)

**H5. Doble fetch de Kalshi por cada request de `/analyze`.**
`resolve_ticker()` llama a `get_all_events_for_sport` UNA VEZ para
localizar el mercado/fecha: pero `run_mlb_pipeline`/`run_tennis_pipeline`
(llamados justo después) hacen su PROPIO fetch independiente de Kalshi
para el matching de evento -- dos llamadas HTTP reales a Kalshi por
cada `/analyze`, con un desfase de segundos-a-minutos entre ambas
capturas (el pipeline intermedio hace fetches reales a MLB Stats
API/ESPN que tardan). No es incorrecto hoy (ambas piden `status="open"`,
`_find_market` usa la primera captura solo para decidir fecha/existencia)
pero es: (a) ineficiente (2x llamadas a una API externa por request);
(b) un riesgo de consistencia latente -- si el estado "abierto" de
Kalshi cambia entre ambas capturas, el resto del pipeline usa una
snapshot distinta a la que `resolve_ticker` validó. **No corregido**:
arreglarlo bien requeriría que `run_mlb_pipeline`/`run_tennis_pipeline`
aceptaran los `kalshi_events` ya obtenidos en vez de re-buscarlos --
cambio de firma en código de Fase 1 compartido con el LaunchAgent
horario de producción, fuera del alcance de "no implementar
funcionalidad nueva" de este paso y con radio de impacto mayor al de
un fix puntual. Recomendado como oportunidad de simplificación
priorizada para una fase futura.

**H6. Condición de carrera inherente al diseño de dos llamadas HTTP
independientes (aprobado explícitamente, §0.30).** Entre `POST
/map/robinhood` y el `GET /analyze/{ticker}` subsiguiente (dos
requests HTTP separados desde la extensión, sin estado compartido)
puede pasar tiempo arbitrario -- si el mercado cierra/liquida en ese
intervalo, `/analyze` responde honestamente 404 ("puede haber cerrado,
liquidado, o no existir"). No es un bug: es la consecuencia esperada
de la arquitectura ya aprobada (cada llamada re-consulta Kalshi en
vivo, nunca hay caché/estado compartido entre ambos endpoints).
Documentado como riesgo aceptado, no como defecto.

**H7. Caso límite de zona horaria (DST) en `_start_time_from_ticker`
(§0.31).** `naive_local.replace(tzinfo=America/New_York)` sobre una
hora local ambigua (retroceso de horario, la 1am ocurre dos veces) o
inexistente (adelanto, la 2:30am no existe) resolvería silenciosamente
a un offset -- potencialmente 1h de error. Ventana real: ~2 días al
año, de madrugada (2-3am hora local), horario en el que MLB
prácticamente nunca programa partidos. Sin evidencia de que haya
ocurrido nunca. Documentado, no corregido -- no se fabrica una
protección para un caso sin evidencia de impacto real (mismo criterio
"no fabricar" que bloqueó D-3).

**H8. Acoplamiento total del mapeador al formato NO documentado y NO
versionado del `symbol` de Robinhood.** `_parse_symbol` exige
literalmente 3 segmentos separados por `-`; un cambio de formato del
lado de Robinhood (fuera de nuestro control, sin documentación
pública, sin versión de API) rompería con un 400 honesto (no un dato
incorrecto) pero sin ninguna alerta automática -- solo se notaría
cuando un usuario reportara fallos. Riesgo operacional inherente a
depender de una API no oficial, no un defecto de este código.
Documentado como gap de observabilidad/monitoreo, no de lógica.

### Fortalezas confirmadas por esta auditoría

- **Manejo de errores de red/timeout ya robusto en la capa compartida**
  (`base_client.py`, Fase 1): timeout corto, reintentos limitados con
  backoff exponencial + jitter, nunca lanza excepción al pipeline
  (`FetchResult.ok=False` siempre) -- se propaga honesto como 502 en
  las 3 capas (mapeador, resolver, endpoint), sin bypass en ningún
  punto verificado.
- **Ningún candidato Kalshi malformado tumba el lote completo** --
  `find_best_kalshi_event` ya tenía `try/except` puntual por candidato
  (verificado, no nuevo).
- **Cero tickers/datos fabricados en ningún punto del flujo**,
  verificado leyendo las 7 capas: cada fallo de match/red/formato
  termina en una excepción tipada con detalle honesto, nunca en un
  200 con datos inventados.
- **Separación de capas intacta** tras H1-H3: el mapeador sigue sin
  duplicar lógica de matching (la reutiliza), el endpoint HTTP sigue
  sin lógica de negocio.

### Auditoría final de esta etapa

- Sin regresiones: 1077/1077, ningún test preexistente modificado.
- `git diff --stat` (pendiente de commit): `src/api/robinhood_mapper.py`
  (H1+H2+H3), `tests/unit/test_robinhood_mapper.py` (regresión H1),
  este documento -- ningún otro archivo tocado. Tenis (occurrence_datetime,
  H4) explícitamente NO tocado, por instrucción directa del usuario.
- Validado en vivo de nuevo, servidor real, mismo ticker MLB de §0.31:
  200/200 sin cambios de comportamiento.

### Estado para continuar

**Flujo Robinhood -> Kalshi -> `/analyze` auditado de punta a punta.**
Tres correcciones reales aplicadas (H1-H3, bajo riesgo, evidencia
sólida). Un hallazgo mayor documentado pero explícitamente NO corregido
(H4, tenis -- requiere su propia sesión de evidencia antes de proponer
fix). Cuatro puntos de deuda/riesgo documentados sin cambios de código
(H5-H8, priorizados en el informe de auditoría entregado al usuario en
el chat). **Veredicto de esta auditoría: el flujo MLB (incluida la vía
Robinhood) está listo para la siguiente fase; tenis NO** -- cualquier
trabajo futuro que dependa de análisis de tenis en vivo debe tratar
H4 como bloqueante, no como deuda de fondo.

## 0.33 Revisión arquitectónica final (perspectiva de arquitecto, sin cambios de código) -- cierre de Fase 5 (2026-08-03)

### Contexto y autorización

El usuario pidió, antes de cerrar la fase formalmente, una última
revisión puramente arquitectónica del flujo completo -- explícitamente
sin implementar nada, sin escribir código, sin commits en ese momento.
Alcance: riesgos importantes remanentes, supuestos sin evidencia
suficiente, cuellos de botella al crecer, problemas de mantenibilidad,
y una recomendación imprescindible (o no) antes de la siguiente fase.
Entregada como análisis en el chat; se registra aquí para que quede en
el historial permanente del proyecto, no solo en la conversación.

### R1 -- Hallazgo nuevo de esta revisión (no cubierto en §0.31/§0.32): el propio fix de §0.31 no contempla partidos pospuestos/reprogramados

El texto `rules_secondary` de un mercado Kalshi real (evidencia ya
capturada en §0.31) dice literalmente: *"If this game is postponed or
delayed, the market will remain open and close after the rescheduled
game has finished (within two days)."* Kalshi documenta que esto
ocurre. El fix de §0.31 hizo que el ticker (string estático, fijado en
el momento en que Kalshi creó el mercado) sea la fuente PRIMARIA de
fecha/hora del partido. Si el partido se pospone, el ticker
probablemente no cambia, mientras que el estado real del partido sí.
Antes del fix, un partido pospuesto fallaba igual que uno normal (mal,
pero de forma pareja, siempre honesto). Con el fix: probablemente
sigue fallando honesto (buen caso), pero en el peor caso, si existe
por coincidencia otro partido real en el slot temporal original,
podría producir un match a un evento equivocado en vez de un 404
honesto. Sin evidencia de que haya ocurrido -- tampoco de que no
pueda. No implementado ningún cambio (instrucción explícita del
usuario en este paso): queda como riesgo documentado, candidato a
verificación con evidencia real (un partido pospuesto real) antes de
confiar en el fix para ese caso específico.

### Riesgos importantes remanentes (además de R1)

- **R2 (= H4, §0.32)**: tenis con evidencia real de fallo (0/310
  confidentes en corrida real), causa raíz no verificada lo suficiente
  para corregir.
- **R3**: cada `/analyze` escribe en `data/engine.db` de producción
  (SQLite, escritor único) -- el LaunchAgent horario y un request en
  vivo de la extensión pueden coincidir en el tiempo; contención de
  locks real, no hipotética, sin monitoreo hoy.
- **R4**: sin ningún control de concurrencia/rate-limiting en el
  servidor local -- nada impide que la extensión (retries, varias
  pestañas) dispare varios `/analyze` simultáneos, cada uno
  re-consultando las 3 APIs externas por su cuenta.

### Supuestos sin evidencia suficiente

Formato de ticker de Kalshi estable en el tiempo (nunca verificado
contra documentación oficial del formato en sí, solo evidencia
empírica de un día); `EVENT_TIME_MATCH_TOLERANCE_MINUTES_BY_SPORT["TENNIS"]=240`
nunca calibrado estadísticamente (y la propia investigación de H4
encontró desfases de miles de minutos, no cientos -- sugiere que el
problema real de tenis no es "240 insuficiente" sino que
`occurrence_datetime` mide algo distinto al inicio del partido);
formato del `symbol` de Robinhood estable (API no oficial, sin
contrato); todo mercado es binario YES/NO de 2 lados (nunca probado
contra un mercado de más de 2 resultados).

### Cuellos de botella al crecer

Costo por análisis fijo y alto, no baja con volumen (cada `/analyze`
re-ejecuta el pipeline completo del DÍA, no solo del ticket pedido);
cero caché entre requests; doble fetch de Kalshi por request (H5)
duplica la carga hacia una API externa innecesariamente.

### Problemas de mantenibilidad

Conocimiento real sobre semántica de campos de Kalshi vive como
comentarios extensos en código, no en un documento de referencia
centralizado -- ya causó una regresión real una vez (§0.31); tres
mapas independientes "serie Kalshi -> deporte" (con `assert` de
consistencia ahora, pero siguen siendo tres lugares a tocar); ningún
mecanismo proactivo de detección de cambios de schema en las 3 APIs
externas no oficiales que consume el sistema (solo defensas
reactivas).

### Recomendación imprescindible

**No tratar tenis como producción-ready en la siguiente fase** -- es
el único hallazgo con evidencia real de fallo, no un riesgo teórico.
Segunda prioridad, no bloqueante: verificar R1 (un caso real de
partido pospuesto) antes de confiar sin reservas en el fix de MLB
fuera de los escenarios ya probados.

### Veredicto formal

**La arquitectura del flujo MLB (incluida la vía Robinhood) es
suficientemente sólida para continuar** -- todo fallo posible
identificado en dos auditorías termina en un error honesto y tipado,
nunca un dato fabricado; separación de capas limpia; manejo de
red/timeout robusto por diseño desde Fase 1; el único hallazgo con
evidencia real de fallo (tenis) está delimitado, no contamina el resto
del sistema. **No es sólida de forma incondicional**: R1/R3/R4 son
reales aunque no urgentes a la escala actual (un usuario, uso local) y
deben revisarse antes de exponer el sistema más allá de ese contexto o
escalar volumen.

### Estado para continuar

Sin cambios de código en este paso (instrucción explícita). Cierre
formal de Fase 5 -- ver `FASE5_CIERRE_FINAL.md`.

## 0.34 Cierre del blocker de tenis: tolerancia por ronda + orientación de lado del mercado (2026-08-10)

### Contexto

Cierra el hallazgo real de fallo en tenis que §0.32/§0.33 dejó
documentado sin corregir ("R2/H4"), investigado y resuelto en esta
sesión con evidencia real, sin ningún ticker ni nombre de jugador
hardcodeado en la lógica de producción.

### Hechos verificados

- **Tolerancia de tiempo específica por ronda, solo tenis.** Nueva
  constante `TENNIS_LATE_ROUND_TOLERANCE_MINUTES = 330`
  (`config/settings.py`), aplicada únicamente en Cuartos de
  Final/Semifinal/Final/Clasificatorias — leída del campo
  ESTRUCTURADO de ESPN (`match["round"]["id"]`/`displayName`), nunca
  de texto libre de Kalshi. Round Of 128/64/32/16 se quedan en 240min
  sin cambios. `EVENT_TIME_MATCH_TOLERANCE_MINUTES_BY_SPORT["MLB"]`
  (90) intacto.
- **Corrección de orientación de lado del mercado, ambos
  participantes.** `src/api/event_resolver.py`: nueva función
  `_resolve_other_side_tennis()`, gateada por `sport == Sport.TENNIS`,
  reutiliza `apply_kalshi_match()` tal cual para que `p_model` y
  `p_market` queden siempre del mismo jugador tras el swap de
  perspectiva (participant_a/b, contexto de espn_ids, ranking_a/b,
  `prior_match_start_times`). `match_event()` sin cambios de firma ni
  de algoritmo.
- **Validación E2E real** contra el backend real, mismo camino
  `/map/robinhood` → `/analyze` que usa la extensión: los 4 lados
  (Merida vs Tien, Jodar vs Fils) devuelven HTTP 200, con
  `participant_a`/`p_model`/`p_market` consistentemente orientados al
  mismo jugador en cada lado.
- **Suite completa: 1108 passed, 0 failed, 0 skipped** (30 tests
  nuevos entre `tests/unit/test_tennis_round_tolerance.py` y
  `tests/unit/test_tennis_side_swap.py`).
- **MLB permanece sin cambios** — verificado con test dedicado
  (`_resolve_other_side_tennis` nunca se invoca desde el camino MLB) y
  con un partido real: el lado ya resuelto sigue en 200, el lado no
  adjunto sigue en 404, igual que antes de este commit.
- **Commit publicado**: `5352c0586537ba9b976519031a2e0eb56263c646`
  (`main` local y `origin/main` sincronizados, verificado con
  `git rev-parse`).
- Working tree limpio antes de esta actualización de
  `CONTINUITY.md` (único archivo tocado en este paso).

## 0.35 Cierre formal del Tramo 1: resolver estructural de pares para tenis (2026-08-15)

### Contexto

Cierra el hallazgo real dejado abierto por §0.34: el caso Faria vs Wu
(12 ago 2026, detectado vía la extensión Robinhood) seguía fallando pese
al fix de tolerancia por ronda — reconstrucción real (12 ago,
re-verificada en vivo el 15 ago contra las APIs reales de ESPN/Kalshi
porque la captura histórica local no tenía snapshots de esos días)
determinó que la identidad del par era perfecta
(`participants_similarity=1.0`) y el único motivo del fallo era que el
delta real (390min) excedía por 60min la tolerancia de Qualifying
(330min, ya fijada en §0.34) — no era un problema de candidatos
múltiples ni de identidad de participantes.

### Estado del Tramo 1

- **Implementado e integrado directamente en `origin/main`** (sin PR —
  ya integrado). Commit: `734e081a5d4c0e14c636c34621ce431b39dc6a57`.
- Resolver estructural **tennis-only**, nuevo módulo
  `src/matching/tennis_pair_matcher.py::resolve_tennis_pair_by_structure()`
  — nunca importado por `mlb_pipeline.py`/`market_matcher.py`.
- Gate determinístico, solo Qualifying (`"qualif"` en `round.displayName`)
  y Group Stage (`round.id="15"` o `displayName="Group Stage"` — verificado
  en vivo contra dos torneos reales, Nitto ATP Finals y WTA Finals; "Round
  Robin" nunca aparece como valor real de ESPN). Cuartos/Semifinal/Final y
  Round Of 128/64/32/16 quedan exactamente en su camino existente, sin
  cambios.
- Identificación obligatoria mediante **par completo A+B** dentro del
  mismo candidato Kalshi (nunca combina nombres de eventos distintos);
  permite inversión A-B/B-A por nombre, nunca por posición.
- Contrato de resultado: **0 candidatos → `NOT_FOUND`**; **1 candidato
  inequívoco → `MatchMethod.TENNIS_STRUCTURAL_PAIR_UNIQUE`**; **2+
  candidatos → `NEEDS_REVIEW`**. Sin ningún desempate secundario.
- `MatchMethod.TENNIS_STRUCTURAL_PAIR_UNIQUE` nuevo, incluido en
  `_CONFIDENT_METHODS` (event_matcher.py) y en el filtro de siblings de
  `_resolve_other_side_tennis` (event_resolver.py) — cierra el mismo bug
  de orientación de lado de §0.34 también para estas rondas.
- **MLB permanece completamente aislado** — verificado estructural (grep
  sobre `mlb_pipeline.py`/`market_matcher.py`) y funcionalmente (test
  dedicado ejecutando `run_mlb_pipeline` real).

### Validaciones

- **1151 tests passed, 0 failed** (1108 previos + 43 nuevos/ajustados).
- Faria vs Wu resuelto correctamente vía `TENNIS_STRUCTURAL_PAIR_UNIQUE`.
- Ambos sides (`-FAR`/`-YIB`) validados: mismo encuentro, participante/side
  correctos.
- Ausencia de doble swap confirmada con un test dedicado que combina las
  dos únicas fuentes posibles de inversión del sistema (orden Kalshi
  invertido + `_resolve_other_side_tennis`).
- Regresiones de tenis existentes (tolerancia por ronda, QF/SF/Final)
  intactas, sin tocar.
- Aislamiento MLB confirmado.
- **E2E real validado**: Robinhood → extensión → `POST /map/robinhood` →
  `GET /analyze/{ticker}` → panel flotante, ambos lados, caso real Halys
  vs de Minaur, sin 404 ni errores de obtención.

### Auditoría empírica de Tramo 2 (desempate multi-candidato)

Muestra real de **1237 casos** de Qualifying/Group Stage (ATP+WTA, varios
meses, decenas de torneos), ejecutando la función ya commiteada contra el
pool real de candidatos Kalshi modelado con su ventana temporal real
(`open_time`/`close_time`/`settlement_ts`). **0 casos genuinos de 2+
candidatos tras el pair-match** — el ciclo de liquidación de Kalshi
(un ticket se liquida antes de que se cree el siguiente, incluso en el
caso más ajustado real encontrado: Aksu vs Costoulas, revancha al día
siguiente, Prague Open) previene estructuralmente la ambigüedad antes de
que llegue al resolver. `product_metadata.competition` (Kalshi) confirmado
no apto como señal excluyente (colisión léxica real en 3/4 torneos
verificados, ej. "ATP Montreal" vs "National Bank Open presented by
Rogers").

**Decisión**: no implementar Tramo 2. Política vigente:
- Mantener `NEEDS_REVIEW` para 2+ candidatos.
- No implementar desempate hasta que aparezca evidencia real que lo
  justifique.
- Ninguna señal secundaria puede compensar una coincidencia insuficiente
  del par de participantes — principio a conservar si Tramo 2 se retoma
  en el futuro.

### Auditoría de cobertura NOT_FOUND

Clasificación de los 573 casos `NOT_FOUND` de la muestra anterior:

| Categoría | Casos | % |
|---|---|---|
| A — Kalshi no ofrecía el partido | 571 | 99.65% |
| B — mercado existente pero fuera de ventana/pool | 2 | 0.35% |
| C — mercado presente pero matching falló | 0 | 0.0% |

**Conclusión**: los `NOT_FOUND` observados corresponden abrumadoramente a
cobertura parcial de Kalshi (no cubre la mayoría de los partidos reales
de Qualifying, incluso dentro de torneos parcialmente cubiertos), no a un
defecto demostrado del resolver — 0 casos de categoría C en toda la
muestra. Los 2 casos de categoría B quedan como observación futura, sin
justificar cambios de arquitectura.

### Deudas conocidas, no bloqueantes

- `TENNIS_PAIR_MATCH_MIN_CONFIDENCE=0.97` no calibrado específicamente
  para esta estrategia (heredado de `EXACT_NAME_TIME` por consistencia).
- Docstrings cosméticos en `tennis_pair_matcher.py` (líneas 3 y 29)
  todavía dicen "Round Robin" en vez de "Group Stage" — inconsistencia de
  nomenclatura en comentarios, sin efecto en comportamiento.
- `product_metadata.competition` no se usa como señal decisiva (evidencia
  real en contra, ver arriba).
- Cobertura parcial de mercados Kalshi (ver auditoría NOT_FOUND) — no es
  un defecto del resolver, pero limita cuántos partidos reales de
  Qualifying/Group Stage llegan a resolverse en absoluto.
- Tramo 2 queda deferido hasta que exista evidencia real que lo
  justifique.

## 0.36 CIERRE FORMAL DE FASE 6 (Tramos 1-4): Position Management semi-automática (2026-08-22)

### Contexto

Diseño previo aprobado en Design Proposal dedicado (sin código): gestión
semi-automática de posiciones sobre Robinhood — capital invertido/
recuperado/remanente, fees KNOWN/ESTIMATED/UNKNOWN sin tolerancia,
captura manual de fills, target price siempre separado del observed
price, multi-tranche. Implementado en 4 tramos, cada uno con su propio
ciclo de auditoría (invariantes, sobre-ingeniería, seguridad/scope)
antes de commitear, y un commit atómico por tramo.

### Estado por tramo

- **Tramo 1 — núcleo** (`a561aaa`): dominio + matemática pura +
  persistencia SQLite. `Position`/`Order`/`OrderFill`/`PositionPlan`/
  `PositionEvent` como `StrictModel` Pydantic con invariantes explícitos;
  `capital_recovery.py` (cantidad mínima de contratos a vender, sin
  tolerancia); optimistic locking (`version` + `BEGIN IMMEDIATE`);
  idempotencia (`intent_id`/`fill_id` UNIQUE); triggers append-only
  sobre `order_fills`/`position_events`/`position_plans`. Sin API, sin
  browser-extension, sin ejecución de órdenes reales.
  `CLOSED`/`SETTLED_WIN`/`SETTLED_LOSS` quedan reservados, inalcanzables
  en estos 4 tramos. Sin realized P&L (fuera de alcance, requeriría
  FIFO/average cost). 140 tests nuevos, suite 1267 passed.
- **Tramo 2 — API** (`f7c706b`): capa FastAPI read/register/prepare/
  reconcile sobre el núcleo ya auditado — `browser-extension → API →
  service/repository → SQLite`, nunca al revés. Crear una `Order`
  siempre produce `PLANNED` ("prepared"), nunca `SUBMITTED` automático.
  Precios por contrato como `int` centavos; montos con fee como
  `string` decimal exacto; nunca `float`. Correcciones auditadas al
  núcleo: guard SELL-vs-`open_contracts` en `create_order` (antes solo
  `apply_fill` lo rechazaba), `total_buy_qty`/`total_sell_qty` en
  `CapitalMetrics`. 183 tests Phase 6 (37 nuevos), suite 1310 passed.
- **Tramo 3 — extensión** (`c547476`): integración visual del
  browser-extension con la API, estrictamente human-in-the-loop.
  `position_logic.js` (lógica pura, sin `chrome.*`/DOM) para asociación
  Position↔ticker fail-closed (0/1/2+, nunca mezcla YES/NO). Sección
  "Position Management" en el panel: Create Position, Register Fill
  (disclaimer "does not place an order"), Calculate Recovery Plan,
  Prepare Exit Order (siempre "Prepared locally — not submitted to
  Robinhood"), reconciliación manual excluyendo `FILLED`/
  `PARTIALLY_FILLED` del dropdown. `background.js` con whitelist
  cerrado de 8 acciones bajo `/positions`, nunca passthrough de URL/
  método arbitrario. Correcciones auditadas: `update_order_status` ya
  no permite asignar `FILLED`/`PARTIALLY_FILLED` sin un `OrderFill`
  real detrás; `POST /positions` gana idempotencia real server-side
  (`Position.create_intent_id`, UNIQUE), verificada con concurrencia
  real (threads). 209 tests Phase 6 backend, suite 1336 passed.
- **Tramo 4 — validación E2E real + 2 fixes** (`fb21d72`): validación
  en vivo (Uvicorn real + extensión real contra eventos reales de
  tenis en Robinhood) encontró y corrigió dos defectos reales, cada
  uno con evidencia real antes de implementar el fix (sin "fix por
  inferencia"):
  1. **Batch transaction de persistencia de tenis**: `persist_records`
     hacía ~903 transacciones SQLite individuales (una conexión+commit
     +cierre por fila) para 301 records — causa raíz de un pico real de
     ~62s (~68.5s en `/analyze`), agravado por contención de lock con
     escritores concurrentes (LaunchAgents + la extensión). Fix:
     `batch_write()` en `Repository`/`HistoryRepository` (una sola
     transacción por lote); `save_normalized_record`/
     `save_event_snapshot`/`save_feature_snapshot` ganan un `conn`
     opcional que reutiliza la conexión del lote sin cambiar el SQL/
     parámetros (verificado byte-idéntico), preservando el
     comportamiento exacto anterior en cualquier llamador que no pase
     `conn`. Segundo defecto encontrado al implementar el fix:
     `Repository`/`HistoryRepository` comparten el mismo archivo SQLite
     en producción — dos conexiones batch separadas al mismo archivo se
     autobloqueaban; ahora comparten una única conexión cuando
     `db_path` coincide (preservando `PRAGMA foreign_keys=ON`).
     Verificado 524ms → 187.8ms sobre copia real de `data/engine.db`,
     ambos sides de un partido real, secuencial y concurrente, sin
     errores de lock. MLB (`mlb_pipeline.py`) sin tocar.
  2. **Fix del listener async de `background.js`**: el listener de
     `pme-position-request` usaba `sendResponse(...)` + `return true`
     (patrón fragil MV3) — cualquier excepción síncrona antes de la
     línea `return true` abortaba el listener sin esa señal, y Chrome
     cerraba el canal ("message port closed before a response was
     received"). Reproducido real en E2E (Nakashima vs Tiafoe) tras un
     primer fix que pareció no resolverlo — investigación con
     instrumentación temporal (TRACE/BUILD_MARKER) determinó que la
     causa de esa persistencia aparente era caché de "Load unpacked" de
     Chrome ejecutando un content script viejo, no un defecto del fix.
     Fix real (confirmado tras remove+reinstall completo de la
     extensión): el listener devuelve la Promise directamente (patrón
     soportado desde Chrome MV3 ≥99), con `try/catch` síncrono adicional
     — nunca depende de `return true`. Toda la instrumentación temporal
     fue removida antes del commit (ver Auditoría de scope). El listener
     preexistente de `pme-analyze` (Fase 5) permanece sin tocar; ambos
     listeners son mutuamente excluyentes por `message.type`, sin riesgo
     de doble respuesta.

  1345 tests, suite completa. Commit publicado e integrado en
  `origin/main` como parte del PR #4 (ver abajo).

### Auditoría pre-merge del PR #4 (2026-08-22)

Antes de autorizar el merge, auditoría de 10 puntos sobre
`main...feat/phase6-position-management-core` (34 archivos, +8167/-105,
4 commits) — sin cambios de código, solo lectura/verificación:

1. Los 4 commits corresponden exactamente a Tramos 1-4, sin mezcla de
   alcance entre ellos.
2. Los 34 archivos caen todos dentro de `src/positions/`, `src/api/
   positions_*`, `browser-extension/*`, infraestructura de persistencia
   de tenis y sus tests — ningún archivo de MLB/matching/config fuera de
   alcance.
3. Cero `TRACE`/`BUILD_MARKER`/archivos temporales en el diff ni en el
   árbol.
4. Cero `.click(`/`dispatchEvent(` en toda la extensión.
5. Único uso de `"robinhood.com"` es `host_permissions` de
   `manifest.json` (declarativo, necesario, patrón preexistente de Fase
   5) y asserts de test que lo prohíben como destino de `fetch()`; cero
   `document.cookie`/`chrome.cookies`/`password`/`credential`/`token`
   reales.
6. Position Management confirmado advisory/local: disclaimers
   explícitos en el panel, `create_order` produce siempre `PLANNED`.
7. Batch transaction de tenis confirmado funcionalmente neutro (SQL/
   parámetros idénticos antes/después); `mlb_pipeline.py` y matching sin
   tocar.
8. Fix del listener de `background.js` confirmado sin doble respuesta
   (dos listeners mutuamente excluyentes por `message.type`) y sin
   dependencia de `return true`.
9. `main` no modificado (`git merge-base` == HEAD de `main` == `f5e7cfb`
   antes del merge).
10. Suite completa reconfirmada: 1369 passed, 0 failed (1345 + 24
    previamente deselected en el conteo del commit de Tramo 4), árbol
    limpio.

**Veredicto: GO.** Sin hallazgos Critical/High/Medium. Un único Low
(los tests JS de la extensión no tienen gate automatizado en este
entorno por ausencia de `node`; verificados solo vía motor JS del
navegador en vivo) y dos riesgos residuales no bloqueantes ya
documentados (caché de "Load unpacked" de Chrome como riesgo
operativo de testing manual; misma brecha de cobertura de CI para JS).

### Cierre Git post-merge

Usuario fusionó el PR #4 en GitHub. Cierre post-merge verificado en
este repositorio: `git checkout main` → `git fetch origin` → `git merge
--ff-only origin/main` (fast-forward limpio `f5e7cfb..d0141f8`, diff
idéntico al auditado pre-merge) → verificado `main` local == `origin/
main` == `d0141f8214e173fc453c76ccb297e19549bc6bab` (merge commit del
PR #4, padres `f5e7cfb`/`fb21d72`), working tree clean, los 4 commits
de Phase 6 confirmados como ancestros de `main` (`git merge-base
--is-ancestor`). Rama local `feat/phase6-position-management-core`
eliminada con `git branch -d` (solo permite borrar ramas ya
completamente fusionadas). Rama remota eliminada después, por
instrucción explícita separada del usuario
(`git push origin --delete feat/phase6-position-management-core`),
confirmada ausente tanto local como remotamente.

### Deudas conocidas, no bloqueantes

- `CLOSED`/`SETTLED_WIN`/`SETTLED_LOSS` siguen reservados, sin ningún
  camino de transición implementado — decisión de diseño explícita del
  Design Proposal, no una omisión.
- Sin realized P&L (requeriría FIFO/average cost) — fuera de alcance
  declarado desde el Tramo 1.
- Tests JS de la extensión (`position_logic.test.js`,
  `background_position_listener.test.js`) sin gate automatizado de CI
  en este entorno (`node` no disponible) — verificados solo vía motor
  JS del navegador en vivo y estáticamente vía
  `test_browser_extension_scope.py`.
- Caché de "Load unpacked" de Chrome (reload no siempre re-inyecta
  content scripts frescos en pestañas ya abiertas) queda como riesgo
  operativo conocido para cualquiera que pruebe la extensión — no es un
  defecto de código, documentado en el README de la extensión.
- D-3 (fees reales de Kalshi) y el bloqueo de MLB de tenis (Fase 4)
  siguen sin resolver, sin relación con Phase 6 — vigentes desde antes.

### Qué NO se autorizó en este cierre

- **Tramo 5 no existe y no fue autorizado.** Cualquier trabajo posterior
  de Position Management (ejecución real de órdenes, automatización de
  reconciliación, integración de broker) requiere una nueva propuesta y
  aprobación explícita, siguiendo el mismo proceso institucional que
  todas las fases anteriores.
- Cero ejecución real de órdenes contra Robinhood en ningún punto de
  Fase 6 — confirmado por auditoría de scope dedicada
  (`test_browser_extension_scope.py`, 14 tests) y por la auditoría
  pre-merge del PR #4.

## 0.37 CIERRE FORMAL DEL TRAMO 5B: Position Management Advisory (2026-10-02)

### Contexto

Tras el diagnóstico de cobertura de calibración (Tramo 5A): `ev_net_strength`
es siempre `None` en producción (D-3, fee real de Kalshi no verificado) y no
existe ningún límite inferior/probabilidad conservadora calibrada en Market
Analysis — confirmado empíricamente contra `data/engine.db` (0 de 2377
`opportunity_evaluations` con `signal_type=ENTER`). Por eso Tramo 5 se dividió:
5A (Market Analysis Contract Readiness, bloqueado, pendiente de más datos
etiquetados) y 5B (Position Management Advisory, autorizado ahora, sin
depender de calibración alguna).

### Alcance implementado

Paquete nuevo `src/advisory/` (10 módulos) + capa HTTP `src/api/advisory_*.py`
+ `rate_limiter.py`, aditivo sobre `src/positions/` (Tramo 1-4) sin modificar
su comportamiento — un único método de lectura nuevo
(`PositionsRepository.list_positions_for_tickers`). Stateless: sin tabla
nueva, sin persistencia de su propio resultado. Dos endpoints de solo
lectura: `POST /advisory/positions/evaluate`, `GET /positions/exposure`.

- Exposición agregada gross/conservadora: `base_capital_at_risk =
  max(0, capital_invested_cents - capital_recovered_cents)`; solo una Order
  BUY no-terminal reserva capital nuevo (la porción pendiente); una SELL
  no-terminal nunca aumenta capital comprometido, solo reserva contratos.
- TP1 reutiliza literalmente `src.positions.capital_recovery.compute_recovery_plan`
  — ninguna matemática de recuperación duplicada. Sin `target_exit_price_cents`,
  TP1 es `UNAVAILABLE` explícito, nunca una recomendación fabricada.
- Tres runners distintos, nunca confundidos: `capital_recovery_runner_contracts`
  (semántica exacta de `compute_recovery_plan`), `strategic_runner_contracts_projected`
  (por defecto igual al remanente tras TP1, `None` si TP1 es `UNAVAILABLE`),
  `strategic_runner_contracts_confirmed` (fijo en `None` en Tramo 5B).
- Stop informativo (`avg_entry_price_cents - max_adverse_move_cents`,
  clamped a `[1,99]`) e invalidación mediante códigos estructurados
  (`condition_code`/`subject`/`operator`/`evidence_id`) — nunca texto libre
  ejecutable, nunca ejecutado.
- Identidad de evento fail-closed: `event_id` + ticker + sport + market_profile
  validados cruzados contra cada `Position` real; una contradicción produce
  `EventIdentityMismatchError` (409), nunca descarta la posición en silencio.
- Rate limit (2/s, burst 5) con clave primaria por IP observada por el
  servidor — un header secundario nunca evade el bucket (corregido durante
  la propia auditoría de implementación).
- Staleness de `prices_timestamp` (máx. 15s) verificada al inicio Y al final
  del cálculo (corregido durante la auditoría post-implementación).
- Ningún `ENTER`/`WATCH`/`PASS` en ningún JSON visible — verificado por
  serialización real.

### Auditorías (3 rondas, sin cambios de alcance)

1. **Auditoría de implementación**: encontrado y corregido un bug real de
   orden de rutas (`GET /positions/exposure` habría sido interceptada por
   `GET /positions/{position_id}`) y un diseño de rate limit evadible
   rotando el header `X-Advisory-Client-Id` — ambos corregidos antes del
   primer commit.
2. **Auditoría post-corrección del runner**: la regla aprobada para
   `strategic_runner_contracts_projected` ya se cumplía (verificado por
   ejecución directa); se añadieron 15 tests que antes faltaban (equivalencia
   paramétrica con `compute_recovery_plan`, invariante nueva de
   `PositionExposureLine`, staleness-al-final, rutas explícitas) y se
   documentó la limitación de memoria-por-proceso del rate limiter.
3. **Auditoría final pre-merge del PR #6**: HEAD local/remoto/PR idénticos
   (`2d49afa`), 1 commit, 26 archivos (24 nuevos + 2 modificados, +3526/-0),
   `mergeable_state: clean`. Veredicto: **APROBADO, seguro para merge.**

### Cierre Git post-merge

Usuario fusionó el PR #6 manualmente en GitHub (merge commit real de 2
padres, sin squash/rebase). Verificado en este repositorio:
`git fetch origin` → confirmado `435dc1d2e4af562853fa0b174ea954892ad3f2d2`
como HEAD de `origin/main`, padres `6a70fe1` (tip anterior de `main`) +
`2d49afafcac8b25e96ca9d6338a95fcde1712de6` (commit único de Tramo 5B),
coincide exactamente con `merge_commit_sha` de la API de GitHub para el
PR #6 (`merged: true`). `git checkout main && git merge --ff-only origin/main`
— fast-forward limpio `6a70fe1..435dc1d`, sin conflicto posible (`main`
local era ancestro estricto). Rama `feat/phase6-tramo5b-position-management-advisory`
[pendiente de borrado — todavía NO eliminada, local ni remota, a la espera
de instrucción explícita separada].

### Validación

1493 tests (suite completa del repositorio, `tests/unit` + `tests/integration`
sin selectores): 1493 passed, 0 failed, 0 skipped, 0 xfailed/xpassed. 320
tests focalizados de Advisory/Position Management. Único warning preexistente
de `urllib3`. `git diff --check` limpio en cada ronda.

### Deudas conocidas, no bloqueantes

- Validación completa de participantes/`scheduled_start_time` requiere
  datos que `Position` todavía no persiste (requeriría ampliar su esquema,
  fuera de alcance de Tramo 5B).
- Lectura de orders/fills por posición es N+1 acotado al volumen actual
  (sin método bulk).
- Rate limiter en memoria por proceso — apropiado solo para el despliegue
  local actual (un único worker, un único usuario).
- Tramo 5B no determina precios de entrada ni nuevas oportunidades —
  deliberado, fuera de su alcance.

### Qué NO se autorizó en este cierre

- **Tramo 5A sigue bloqueado.** `ev_net_strength`/probabilidad conservadora
  por bucket requieren más datos de calibración reales (modelo MLB entrenado
  inexistente hoy; `tennis_results_sync` detenido desde 2026-08-18) — sin
  fecha, deuda documentada explícitamente, no una omisión.
- Sin `entry_pricing.py`/`sizing.py`/`reentry.py`/`symmetry.py`/
  `policy_gate_adapter.py`/`OpportunityDecision` — selección de nuevas
  oportunidades queda fuera de Tramo 5B por diseño.
- Cero ejecución real contra Robinhood, cero cambios en `browser-extension/`,
  cero relajación de policy gates — confirmado por auditoría dedicada en
  cada ronda.

## 0.38 FIX: fuga temporal del baseline de tenis + corrección YES/NO + contención fail-closed (2026-10-04, rama `fix/tennis-temporal-leakage-yesno`)

**Estado Git al escribir esta sección:** Commit 1 (código, configuración y pruebas) creado ÚNICAMENTE en local, hash exacto `a2677e47242e19a3d62f4582e0a486829f307e71`. **Sin push, sin PR y sin merge** (no se hizo push; ninguna referencia remota local contiene el commit y `main` no lo incluye). No se entrenó ni activó ningún modelo.

**Nota sobre las cifras:** las cifras de muestras, eventos y métricas de esta sección (600/120, 517, 336, 83/28, ≈372/364/285, Brier 0.2907/0.3384) son una **fotografía histórica** tomada durante la validación GO/NO-GO y los diagnósticos previos a este cambio, sobre una `data/engine.db` que los jobs programados siguen modificando. **No son conteos actuales ni permanentes y no fueron re-verificadas al escribir esta sección.** Se conservan como evidencia de por qué se hizo el cambio. Los valores de configuración (150, 60, 30, 60/20/20) sí son constantes del código del Commit 1.

### Hallazgo

*(Cifras de esta subsección: fotografía histórica de la validación GO/NO-GO, no conteos actuales.)*

Validación GO/NO-GO (solo lectura) del modelo `tennis_baseline_logreg_v1_20260801T184245Z`: **NO-GO** para usarlo en calibración. Entrenado con 600 snapshots / 120 eventos, de los cuales **517 eran posteriores al inicio del partido** (506 `FINAL`, 9 `LIVE`, 2 `SCHEDULED` pasada la hora nominal) y 336 con `rest_days` negativo; solo 83 muestras / 28 eventos eran limpias. Causa raíz:

- El dataset solo exigía `computed_at < event_result.recorded_at` (cuándo el sistema se enteró), no que el snapshot fuera anterior al inicio. Los resultados se cargaron en bloque (backfill), así que pasaron snapshots posteriores al partido.
- `compute_rest_days` aceptaba como "partido previo" cualquier `t < data_cutoff`; con un corte posterior al partido, el SIGUIENTE partido del ganador contaba como previo → `rest_days` negativo, proxy directo de la etiqueta.
- Fuera de muestra el modelo rinde peor que la tasa base; sus métricas publicadas (accuracy, Brier, ECE) están contaminadas.

Defecto metodológico YES/NO (propio de los diagnósticos ad hoc del Tramo 5A, no del código de producción): `signal_inputs.p_model` guarda `p_model_yes` TAL CUAL en las oportunidades YES y NO del evento. Emparejarlo sin invertir con `y` del lado NO (complementario) produce frecuencias observadas artificiales de 0.5 y duplica `n`. Invalida las cifras de Brier 0.2907/0.3384 y los `n` por bucket del diagnóstico 5A previo.

### Contención (opción B: lista de permitidos, fail-closed)

- `config/model_registry.json` + `src/models/model_registry_policy.py`. Un artefacto solo es activable con `status=ALLOWED` y `artifact_sha256` igual al SHA-256 real del `.joblib`. Modelo desconocido, `INVALID`, `REJECTED_CANDIDATE`, SHA ausente/distinto, registro ausente o corrupto → rechazado (el cargador devuelve `None` ≡ `MODEL_NOT_TRAINED`, `p_model=None`; nunca se fabrica una probabilidad).
- El modelo defectuoso y el calibrador Platt derivado (`tennis_calibrator_platt_v1_20260801T202949Z`) figuran `INVALID` con motivo y SHA verificado. Los archivos NO se movieron, sobrescribieron ni borraron (conservados para auditoría).
- `load_latest_tennis_artifact` (cableado en `scripts/run_e2e.py` → job horario y `/analyze`) aplica la política en cada carga. Hoy **no hay ningún modelo `ALLOWED`**: tenis queda en `MODEL_NOT_TRAINED` hasta una promoción explícita (editar el registro a mano tras revisión).
- `train_tennis_calibrator` rechaza un modelo base que no sea `ALLOWED` o cuya `training_dataset_spec_version` ≠ `v2_preevent_one_per_event`.
- No cubierto aquí (PR separado): cargadores MLB (`mlb_baseline.py:197` y `src/backtesting/dataset.py:107` tienen el mismo filtro solo-`recorded_at`).

### Política de dataset v2 (`v2_preevent_one_per_event`)

Por snapshot: `event_start_time` presente; `status=SCHEDULED`; `data_cutoff`, `computed_at`, `captured_at` estrictamente < `event_start_time`; anticipación ≥ 60 min; `rest_days` ≥ 0. Exactamente **un** snapshot por evento (el de mayor `computed_at`, desempate por id, regla fijada antes de ver resultados). Unidad de muestra = EVENTO. Reglas en `src/models/preevent_snapshots.py` (puro, reutilizado por dataset, features e inferencia).

- Mínimo **150 eventos independientes** para reentrenar (`MIN_EVENTS_FOR_RETRAIN`); split ESTRICTAMENTE temporal 60/20/20 por `event_start_time` (`split_events_temporally`), particiones disjuntas por evento, cada una ≥ 30 eventos (`MIN_PARTITION_EVENTS`). Las categorías de ronda se descubren solo de train.
- Test temporal evaluado UNA vez, contra baseline simple (tasa base de train): `PROMOTION_ELIGIBLE` solo si supera en Brier Y log-loss y se entrenó con mínimos ≥ política; si no, `REJECTED_CANDIDATE` (nunca activable, nunca se ajusta con el test). `PROMOTION_ELIGIBLE` NO activa nada: la activación exige entrada `ALLOWED`.
- Umbral n ≥ 30 por bucket de calibración: intacto. `src/evaluation/calibration_pairs.py` cuenta eventos por bucket (vacíos = insuficientes) y expone `fully_covered`; no se afirma calibración si algún bucket no llega a 30.
- `compute_tennis_features`: solo lo necesario — con status ≠ `SCHEDULED`, sin `start_time` o con corte ≥ inicio, `rest_days` queda `None` con warning "contexto no pre-evento"; `compute_rest_days` ignora partidos previos que no empezaron antes del partido a predecir. `predict_tennis_baseline` devuelve `MODEL_NOT_TRAINED` en esos contextos.

### Corrección YES/NO (contrato semántico)

`p_model_yes` = P(participante A gana) = P(YES del `market_id`) (D-2, §0.17). Lado YES: `(p, y)`; lado NO: `(1-p, 1-y)` — espejo exacto, mismo Brier, NO muestra independiente. Un par por `event_id`; `build_event_pairs` lanza `DuplicateEventPairError` ante duplicados. `signal_builder` sigue guardando `p_model_yes` en ambas oportunidades (sin cambio de comportamiento, documentado en su docstring); el único consumidor productivo (`analysis_service`) usa el lado YES.

### Limitaciones restantes

- Fotografía histórica (diagnóstico previo a este cambio, no verificada al escribir esta sección): universo limpio ≈372 eventos con resultado (364 con anticipación ≥ 60 min); **285 de 372 con `event_start_time` placeholder 04:00:00Z** (solo fecha, ~77%) → el orden temporal y la anticipación son aproximados para esa fracción de eventos. El conteo real debe recalcularse antes de cualquier reentrenamiento.
- Con 2 features (descanso, ronda) es previsible que el modelo limpio no supere la tasa base: en ese caso queda registrado como candidato rechazado y se recomienda una fase separada de acumulación de datos y nuevas features (no se ajusta con el test).
- Probabilidades concentradas en pocos buckets → 10 buckets × n ≥ 30 no es alcanzable en la práctica; no se baja el umbral.
- `gate_report`/coverage: la semántica de `coverage_ratio` pasa de filas-snapshot a eventos.
- `_resolve_validation_samples` mantiene el split de 2 vías como fallback (inalcanzable para artefactos v2, que persisten `validation_event_ids`).
- Fuera de alcance (PRs separados): MLB y la infraestructura general de backtesting con el mismo filtro solo-`recorded_at`.
- NO se entrenó ningún modelo, NO se modificó la base de datos, NO se activó ningún modelo, NO se reiniciaron servicios/LaunchAgents en este cambio.

### Tramo 5A (Market Analysis Contract Readiness): CONTINÚA BLOQUEADO

Este cambio **no desbloquea el Tramo 5A**: corrige un defecto de datos/metodología y contiene el modelo defectuoso, pero no aporta ninguna evidencia de calibración nueva. Bloqueadores todavía vigentes:

- **D-3**: la fórmula de fee de Kalshi sigue sin verificar → `net_ev_status` queda `UNKNOWN` y `ENTER` sigue inalcanzable (sin cambios; ver §0.37).
- **Sin modelo validado/activable**: el único modelo de tenis es el defectuoso, `INVALID`; no hay ningún modelo `ALLOWED` y ningún modelo limpio ha sido entrenado todavía. Sin `p_model` válido no hay calibración posible. MLB queda fuera de este cambio (PR separado).
- **Sin evidencia de calibración**: los diagnósticos previos de 5A quedan invalidados por el defecto YES/NO; no existe todavía una medición válida (por evento, orientada correctamente) ni un límite inferior/probabilidad conservadora calibrada.
- **Datos etiquetados insuficientes**: el umbral n ≥ 30 por bucket se mantiene **intacto** (sin reducir, sin reinterpretar, sin combinar deportes ni agregar límites) y no hay garantía de que los datos lo alcancen.

Desbloqueo (fuera de esta rama): modelo limpio entrenado bajo la política v2 que supere la baseline fuera de muestra y sea promovido explícitamente, más evidencia de calibración por evento que cumpla los umbrales vigentes, más resolución de D-3. Requiere nueva decisión explícita.

### Validación

Verificada en la auditoría final previa al Commit 1 (`.venv/bin/python -m pytest -ra`):

- Suite completa sin selectores: **1583 passed**, 0 failed, 0 skipped, 0 xfailed/xpassed (único warning: `NotOpenSSLWarning` de urllib3/LibreSSL, de entorno).
- Pruebas focalizadas (registro, snapshots pre-evento, pares de calibración, baseline de tenis, calibrador, features, wiring del pipeline, script de entrenamiento): **141 passed**.
- `git diff --check`: limpio (rastreados y archivos nuevos).
- Commit 1: 19 archivos, +2002 −362.

## 0.39 CIERRE FORMAL DEL PR #7: fuga temporal de tenis, política fail-closed de modelos y corrección YES/NO (2026-10-04)

Registra el cierre Git y de validación de lo descrito en §0.38. **Sustituye la línea "Estado Git al escribir esta sección" de §0.38** (que decía "solo en local, sin push, sin PR y sin merge"): esa línea era correcta cuando se escribió y se conserva sin modificar como historial; el estado vigente es el de esta sección.

### PR y merge

- **PR #7**, título según lo informado por el usuario: "Fix tennis temporal leakage and enforce fail-closed model policy" (el título no pudo verificarse desde este repositorio; solo se verificó el merge en Git).
- **Fusionado en `main`** mediante merge commit real de 2 padres, sin squash ni rebase: `6141a5a755c59f649f80ea22400559605311648b` ("Merge pull request #7 from jhonsongilky1974/fix/tennis-temporal-leakage-yesno"). Padres: `28040f53ef2115a0bc7419da5498a13d11c8567c` (tip anterior de `main`) y `8c2bf4d7a6abd08f97f08c1974f784693207f5bf`.
- **Commits incluidos** (ambos verificados como ancestros de `main`):
  - `a2677e47242e19a3d62f4582e0a486829f307e71` — Fix tennis temporal leakage: fail-closed model registry, pre-event dataset v2 and YES/NO event pairs (19 archivos de código, configuración y pruebas, +2002 −362).
  - `8c2bf4d7a6abd08f97f08c1974f784693207f5bf` — Docs: add CONTINUITY section 0.38 (`CONTINUITY.md`, +69).

### Cierre Git local

- Working tree limpio antes de empezar la limpieza (`git status --short` vacío).
- `git fetch --prune`: la rama remota `fix/tennis-temporal-leakage-yesno` ya no existía en `origin` (la referencia local `origin/fix/tennis-temporal-leakage-yesno` fue eliminada por el prune).
- `main` local estaba 3 commits atrás de `origin/main`; actualizado únicamente con `git pull --ff-only origin main` (avance rápido).
- Rama local `fix/tennis-temporal-leakage-yesno` eliminada con `git branch -d` (estaba en `8c2bf4d`, completamente fusionada). **La rama quedó eliminada local y remotamente.** No se borró ninguna otra rama.
- `main` y `origin/main` idénticos en `6141a5a755c59f649f80ea22400559605311648b` (0 commits de diferencia en ambos sentidos); working tree limpio.

### Validación realizada antes del merge

Ejecutada sobre la rama `fix/tennis-temporal-leakage-yesno` en la auditoría final previa al Commit 1 (ver §0.38): **1583 pruebas de la suite completa aprobadas** (0 failed, 0 skipped, 0 xfailed/xpassed) y **141 pruebas focalizadas aprobadas**; `git diff --check` limpio. La suite no se volvió a ejecutar sobre `main` tras el merge; el merge commit no añade contenido propio más allá de unir ambas líneas.

### Modelos y producción

- **No se entrenó ni se activó ningún modelo** en este PR. Hoy no hay ningún modelo `ALLOWED` en `config/model_registry.json`; el modelo defectuoso `tennis_baseline_logreg_v1_20260801T184245Z` y su calibrador figuran `INVALID` y sus archivos se conservan sin tocar.
- **No se modificó la base de datos** (sin cambios de esquema, datos ni backfill) ni los LaunchAgents/servicios en este cambio.
- Efecto operativo a tener presente: como el checkout de `main` es el código que ejecutan el job horario y `/analyze`, la contención ya rige en producción; tenis permanece en `MODEL_NOT_TRAINED` (`p_model=None`) hasta una promoción explícita. Esto es el comportamiento previsto del cambio, no una modificación de datos.

### Tramo 5A: CONTINÚA BLOQUEADO

El PR #7 corrige la metodología (dataset pre-evento, política fail-closed, orientación YES/NO), pero **por sí solo no satisface los criterios de reapertura del Tramo 5A**. Siguen vigentes los bloqueadores de §0.38: D-3 (fee de Kalshi sin verificar, `ENTER` inalcanzable), ningún modelo limpio entrenado ni `ALLOWED`, ninguna medición de calibración válida por evento, y datos etiquetados insuficientes contra el umbral n ≥ 30 por bucket (intacto, sin reducir ni reinterpretar). El desbloqueo requiere una nueva decisión explícita (ver §0.38).

### Deuda y siguientes pasos (sin cambios respecto a §0.38)

Protección por registro de `load_latest_tennis_calibrator` antes de cablearlo; uso de `build_event_pairs`/`compute_calibration_coverage` en diagnósticos reales; PRs separados para MLB y backtesting general (filtro solo-`recorded_at` en `mlb_baseline.py:197` y `src/backtesting/dataset.py:107`).

## 0.40 CIERRE FORMAL DEL PR #8 (PR-1): guardián fail-closed del calibrador de tenis conectado al registro de modelos (2026-10-04)

Registra la implementación y el cierre Git del PR-1 del plan posterior al PR #7 (§0.38/§0.39, que se conservan sin modificar). Cierra la brecha señalada en la auditoría final del PR #7: el calibrador Platt defectuoso figuraba `INVALID` en `config/model_registry.json`, pero `load_latest_tennis_calibrator` no consultaba el registro. **Este PR no desbloquea el Tramo 5A** (ver más abajo).

### PR y merge

- **PR #8**: "Enforce fail-closed calibrator registry guard" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/8
- **Rama**: `fix/calibrator-registry-guard`. Al redactar esta sección §0.40, la rama todavía existe localmente y en `origin`.
- **Commit de implementación** (único, "Fix: enforce fail-closed calibrator registry guard"): `951e67e933347d1c22269a4a868de3b91fb28c63`. 7 archivos, +1326 −36 (6 modificados y 1 nuevo).
- **Merge commit** (merge real de 2 padres, sin squash ni rebase): `31a24a12393c9c9b9f5d1dbbe588f482d7c01b85` ("Merge pull request #8 from jhonsongilky1974/fix/calibrator-registry-guard"). Padres: `2b884a2dae66387406749585c113632420b8300b` (tip anterior de `main`) y `951e67e933347d1c22269a4a868de3b91fb28c63`.
- **Fecha del merge**: 2026-10-04T17:59:29Z (2026-10-04 13:59:29 -0400). Fusionado manualmente en GitHub; la API reporta `merged: true`, `state: closed`.
- **Cierre local verificado**: `git fetch --prune`, `git pull --ff-only origin main`; `main` y `origin/main` idénticos en `31a24a1…`; working tree limpio.
- El PR no tenía checks automáticos (0 check-runs, sin GitHub Actions configurado).

### Guardián fail-closed implementado

`load_latest_tennis_calibrator(base_model_version, models_dir, registry=None)` devuelve `None`, deja el motivo en el log y nunca lanza ni hace fallback hacia otro calibrador, salvo que se cumpla TODO lo siguiente:

- **Modelo base y calibrador `ALLOWED`** en el registro, con **SHA-256 válido** calculado sobre los bytes leídos (también se rechaza un modelo base `REJECTED_CANDIDATE` en su metadata).
- **Vínculo calibrador-modelo verificable**: la entrada del calibrador en el registro declara `base_model_version` y `metadata_sha256` (campos opcionales nuevos del esquema; solo código, `config/model_registry.json` no se modificó). `metadata_sha256` es obligatorio y debe igualar el SHA-256 del metadato; `base_model_version` debe coincidir en tres sitios: entrada del registro, metadato y modelo base solicitado. El metadato además debe ser coherente (`calibrator_version`, `artifact_sha256`, `trained_at`, `file_path`).
- **`file_path` validada dentro de `models_dir`**: se preserva el contrato previo (el artefacto se localiza por `metadata.file_path`, absoluta como la escribe el entrenamiento, o relativa) y se valida con `resolve_declared_path`/`resolve_in_dir`: solo un archivo regular directamente dentro de `models_dir`. Se rechazan vacío o no texto, NUL, componentes `..`, otro directorio, separadores inválidos, symlinks (incluidos los internos), directorios e inexistentes.
- **Lectura única y mismos bytes**: cada artefacto se lee una vez (`read_bytes_once`), el SHA-256 se calcula sobre esos bytes y se deserializa con `joblib.load(io.BytesIO(bytes))`, sin reabrir el archivo (sin ventana TOCTOU). Aplica al calibrador y también al cargador del modelo base (`load_latest_tennis_artifact`), que ahora usa los mismos helpers públicos de `model_registry_policy.py` (`sha256_hex`, `read_bytes_once`, `resolve_in_dir`, `resolve_declared_path`, `check_bytes`, `allowed_calibrators_for_base`) sin importar funciones privadas.
- **Solo artefactos declarados en el registro**: los candidatos salen del registro (entradas `ALLOWED` atadas al modelo base), sin recorrer el directorio; archivos no registrados, antiguos, ajenos o corruptos no bloquean a un candidato válido. Entre varios, se elige el de mayor `calibrator_version` (texto). Si el candidato seleccionado falla cualquier validación, `None`: no se retrocede a otro calibrador.
- **Decisión de endurecimiento añadida durante el PR-1** (no fue una condición original): el propio calibrador también debe estar `ALLOWED` en el registro, coherente con que el registro ya marcaba el calibrador defectuoso `INVALID` y con la regla de no usar artefactos no registrados.

### Protección comprobada en la ruta real de `run_e2e`

Las pruebas de integración usan el `SportAdapter` real de tenis (`SPORT_ADAPTERS[Sport.TENNIS]`, `scripts/run_e2e.py`) mediante `decision_pipeline._build_record_context`: con el par válido se aplica calibración; en 8 modos de fallo (calibrador no registrado, `INVALID`, SHA incorrecto, archivo alterado, metadato alterado, `metadata_sha256` ausente, vínculo con el base incorrecto, modelo base `INVALID`) `p_model_calibrated`, `calibration_version`, `calibration_method` y `calibrated_at` quedan en `None` y la probabilidad cruda se conserva.

**Producción todavía no cablea el calibrador**: `SPORT_ADAPTERS[Sport.TENNIS].load_calibrator_fn` es `None` (fijado por una prueba) y `scripts/run_e2e.py` no se modificó. Este PR protege la ruta de calibración **cuando se cablee**; no activa calibración. El cableado en producción y el diseño de la caché (con invalidación segura) quedan para el **PR-2**.

### Validación

Ejecutada sobre la rama antes del merge (`pytest -ra -p no:cacheprovider`), en todas con 0 failed, 0 skipped y 0 xfailed/xpassed; único warning `NotOpenSSLWarning` de urllib3/LibreSSL (de entorno):

- Pruebas focalizadas (registro, cargador base, calibrador, guardián, `decision_pipeline`): **228 passed**.
- Guardián del calibrador (`test_tennis_calibrator_registry_guard.py`): **112 passed**.
- Ruta real de `run_e2e` (`-k "e2e or production_adapter"`): **11 passed**.
- Suite completa: **1720 passed**.
- `git diff --check`: limpio.
- Pruebas por mutación: al quitar cada defensa por separado (comprobaciones de registro y de `metadata_sha256`, vínculo triple, symlinks, componentes `..`, directorio declarado, archivo regular, reapertura por ruta en ambos cargadores, confianza ciega en `file_path`) fallaron pruebas en cada caso.

La suite no se volvió a ejecutar sobre `main` tras el merge; el merge commit no añade contenido propio más allá de unir ambas líneas. La suite de integración conserva su comportamiento previo de escribir archivos en `data/raw/` (gitignored).

### Modelos, datos y producción

- **No se entrenó ni activó ningún modelo.** El registro real no declara ningún modelo ni calibrador `ALLOWED` (una prueba lo fija), por lo que hoy ningún calibrador es cargable.
- No se modificaron datos, base de datos, artefactos de `data/models/`, `config/model_registry.json`, logs, LaunchAgents ni servicios. No se cambiaron umbrales ni criterios de reapertura.
- El PR #8 no modificó CONTINUITY.md; esta sección §0.40 constituye el cierre documental posterior al merge.

### Limitaciones conocidas

- Un calibrador recién entrenado no queda habilitado: requiere una entrada manual en el registro con `artifact_sha256`, `metadata_sha256` y `base_model_version` (no hay script que la genere).
- Las `file_path` absolutas que escribe el entrenamiento fallan cerrado si el repositorio se mueve de ubicación, hasta regenerar el metadato.
- La selección entre calibradores `ALLOWED` usa `calibrator_version` como texto (el nombre lleva el timestamp de entrenamiento).
- El metadato del modelo base no tiene hash (solo se usa para restringir, p. ej. `REJECTED_CANDIDATE`).
- Una entrada más reciente marcada `INVALID` se ignora y puede cargarse otro calibrador más antiguo que siga `ALLOWED` (estado explícito del registro, probado).
- Costo de lectura por evaluación (4 archivos y el registro por registro procesado) si se cablea: sin caché; diseño en el PR-2.
- Pendientes ya documentados en §0.38/§0.39 y fuera de este PR: protección por registro de los cargadores MLB, filtro solo-`recorded_at` en `mlb_baseline.py:197` y `src/backtesting/dataset.py:107`.

### Tramo 5A: PERMANECE BLOQUEADO

Este PR **no desbloquea el Tramo 5A**: endurece la seguridad de la carga del calibrador, pero no aporta evidencia de calibración ni cambia ningún criterio. Bloqueadores todavía vigentes:

- **D-3**: la fórmula de fee de Kalshi sigue sin verificar → `net_ev_status` queda `UNKNOWN` y `ENTER` sigue inalcanzable.
- **Sin modelo limpio entrenado y `ALLOWED`**: el único modelo de tenis es el defectuoso (`INVALID`); no hay ningún modelo o calibrador habilitado, y el modelo MLB tampoco existe.
- **Sin medición de calibración válida**: no hay evidencia por evento, orientada correctamente, ni límite inferior/probabilidad conservadora calibrada.
- **Datos etiquetados insuficientes**: el umbral n ≥ 30 por bucket se mantiene intacto (sin reducir, sin reinterpretar, sin combinar deportes ni agregar límites) y no hay garantía de que los datos lo alcancen.
- **Fugas pendientes fuera de tenis**: MLB y el backtesting general conservan el filtro solo-`recorded_at` (PRs separados).

El desbloqueo requiere una nueva decisión explícita (ver §0.38).

### Siguiente paso previsto (sin iniciar)

PR-2: cablear el calibrador en producción con caché e invalidación seguras, y/o un informe de preparación de calibración de solo lectura. No empezado; requiere autorización.

## 0.41 CIERRE FORMAL DEL PR #9: memoización del calibrador por corrida en `run_decision_pipeline` (2026-10-04)

Registra la implementación y el cierre Git del PR #9 (el segundo paso del plan posterior al PR #7, tras el guardián del calibrador de §0.40; §0.38, §0.39 y §0.40 se conservan sin modificar). Es un cambio de rendimiento y coherencia **sin efecto en producción hoy**; **no desbloquea el Tramo 5A** (ver más abajo).

### PR y merge

- **PR #9**: "Perf: memoize calibrator loads per pipeline run" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/9
- **Rama**: `perf/calibrator-per-run-memo`. Dato histórico: al redactar este cierre, la rama existía todavía tanto localmente como en `origin`. Su eliminación operativa queda pendiente para después del commit documental. Eliminarla no cambia el merge ni la evidencia conservada: el head original `dfd30404…` y el merge commit `a85d1aba…` permanecen en el historial de `main`.
- **Head original** (commit de implementación, único, "Perf: memoize calibrator loads per pipeline run"): `dfd30404b975ca4f6058799b9f9e3e630db40ed9`. 2 archivos, +348 −4: `src/orchestration/decision_pipeline.py` (+26 −4) y `tests/unit/test_decision_pipeline_calibrator_memo.py` (nuevo, 322 líneas, 11 pruebas).
- **Merge commit** (merge real de 2 padres, sin squash ni rebase): `a85d1aba5fa2cc33a1909c8798fd235c1808b388` ("Merge pull request #9 from jhonsongilky1974/perf/calibrator-per-run-memo"). Padres: `a2fa0847f395681fdf609da058913d05b4c4d841` (tip anterior de `main`) y `dfd30404b975ca4f6058799b9f9e3e630db40ed9`.
- **Fecha del merge**: 2026-10-04T18:45:58Z (2026-10-04 14:45:58 -0400). Fusionado manualmente en GitHub; la API reporta `merged: true`, `state: closed`, `merge_commit_sha` igual al merge commit.
- **Cierre local verificado**: `git fetch --prune`, `git pull --ff-only origin main`; `main`, `origin/main` y el remoto real idénticos en `a85d1ab…`; working tree limpio. El PR quedó integrado exactamente una vez (1 merge "pull request #9", `dfd3040` aparece 1 vez en el historial, un solo commit introduce `calibrator_memo`).
- El PR no tenía checks automáticos (0 check-runs, 0 reviews; sin GitHub Actions configurado).

### Qué hace

`run_decision_pipeline` llamaba a `load_calibrator_fn` una vez por registro (`decision_pipeline.py`, `_build_record_context`). Ahora:

- **Memo local únicamente por invocación**: `calibrator_memo` es una variable local creada dentro de cada invocación de `run_decision_pipeline` (tras `load_artifact_fn`) y pasada a `_build_record_context`. No es global ni de módulo, no persiste ni se comparte entre corridas, entre solicitudes ni entre procesos, y no hay argumento mutable por defecto (el parámetro es opcional con valor `None`; sin memo, las llamadas directas se comportan como antes). Una prueba fija que `decision_pipeline` no tiene dict/lista/set a nivel de módulo.
- **Resultados válidos y `None` almacenados por `model_version`**: para cada `model_version` base, `load_calibrator_fn` se invoca como máximo una vez por corrida y su resultado, sea un calibrador válido o `None` (rechazo fail-closed del guardián), se reutiliza. Se distingue clave ausente de clave presente con `None` (`in`, no `.get`).
- **Versiones distintas separadas**: cada `model_version` se resuelve de forma independiente; el resultado de una no contamina a otra.
- **`model_version` ausente o vacío no invoca el cargador**: `None` (comportamiento previo) y `""` (tratada como ausente desde este PR) no invocan el cargador ni crean entrada en el memo. Cambio deliberado de un caso límite: antes `""` sí invocaba al cargador; ningún `predict_fn` real la produce y el guardián la rechazaría.
- **Excepciones no almacenadas**: si `load_calibrator_fn` lanza, no se guarda nada; la excepción se propaga igual que antes (el registro se omite en `summary.skipped_errors`) y el siguiente registro vuelve a intentar. Un éxito posterior sí se memoiza.
- **Guardián fail-closed preservado**: el memo envuelve la llamada al cargador y no evita ninguna comprobación (`ALLOWED`, SHA-256, `metadata_sha256`, vínculo de `base_model_version`, `file_path` de §0.40), que corren íntegras la primera vez por `model_version`. Sin fallback silencioso: un rechazo se reutiliza como `None`, nunca se sustituye por otro calibrador. No cambia selección, validación ni hashes: solo cuántas veces se invoca el cargador.

### Decisión de diseño documentada del PR #9: sin caché entre corridas

Decisión tomada en este PR y documentada aquí: la memoización es **solo por invocación**; no se añadió ni se prevé una caché con TTL, global, entre corridas, entre solicitudes ni entre procesos. Fundamentos:

- La auditoría previa al PR midió que el costo de CPU de una llamada completa al guardián, con los artefactos reales de entonces, es despreciable frente al resto del pipeline por registro. Esa medición fue una fotografía del momento de la auditoría; **no se conserva aquí como cifra permanente**.
- Los beneficios reales del memo son la coherencia dentro de una corrida (todos los registros de una corrida usan el mismo resultado) y evitar el ruido de log de un rechazo repetido por registro, no el rendimiento de CPU.
- `run_e2e` es un proceso nuevo en cada ejecución del job horario, y `/analyze` vuelve a leer el registro y los artefactos en cada solicitud, de modo que una promoción manual rige sin reiniciar. Una caché entre corridas, solicitudes o procesos no aportaría beneficio y arriesgaría usar artefactos alterados o estado antiguo.

### Validación

Ejecutada sobre la rama antes del merge (`pytest -ra -p no:cacheprovider`), en todas con **0 failed, 0 skipped y 0 xfailed/xpassed**; único warning `NotOpenSSLWarning` de urllib3/LibreSSL (de entorno):

- Memo + `decision_pipeline`: **21 passed**.
- Pruebas pertinentes (memo, `decision_pipeline`, guardián del calibrador, registro, calibrador, baseline de tenis): **239 passed**.
- Suite completa: **1731 passed**.
- `git diff --check`: limpio.
- **Evidencia de mutación** (código restaurado tras cada una): retirar el memo (no guardar) hace fallar **7 de 11** pruebas nuevas; volver a `is not None` (la cadena vacía invoca el cargador) hace fallar 1; no memoizar `None`, 3; clave que ignora `model_version`, 1; tragar la excepción y memoizar `None`, 2; memo global de módulo, 6 u 8.

La suite no se volvió a ejecutar sobre `main` tras el merge; el merge commit no añade contenido propio más allá de unir ambas líneas. La suite de integración conserva su comportamiento previo de escribir archivos en `data/raw/` (gitignored, no aparecen en Git).

### Producción, modelos y datos

- **Producción todavía no cablea el calibrador**: `SPORT_ADAPTERS[Sport.MLB]` y `SPORT_ADAPTERS[Sport.TENNIS]` siguen con `load_calibrator_fn = None` y `scripts/run_e2e.py` no se modificó. El cambio es inerte hoy: el cargador solo se invoca cuando hay `model_version`, y no existe ningún modelo ni calibrador `ALLOWED`.
- **El cableado queda para el GitHub PR #10** (no empezado): requiere un calibrador candidato que cumpla `CALIBRATION_SPEC.md` §6 y autorización explícita, y revertir la decisión documentada en `scripts/run_e2e.py`. Cambiará decisiones una vez exista un calibrador `ALLOWED`, porque `signal_builder` sustituye `p_model` por el calibrado.
- **No se entrenó ni activó ningún modelo.** No se modificaron datos, base de datos, artefactos, `config/model_registry.json`, logs, LaunchAgents ni servicios. No se cambiaron umbrales ni criterios de reapertura. MLB, backtesting y fees sin cambios.
- El PR #9 no modificó CONTINUITY.md; esta sección §0.41 constituye el cierre documental posterior al merge.

### Riesgos y limitaciones conocidas

- **Un rechazo (`None`) persiste durante la corrida**: si el registro cambia a mitad de una corrida, esa corrida conserva el resultado memoizado; la siguiente relee.
- **Inconsistencia residual**: el modelo base (`load_artifact_fn`, al inicio de la corrida) y el calibrador (en el primer registro con `model_version`) leen el registro en momentos distintos. Un cambio del registro o del archivo del modelo base entre ambas lecturas es posible pero improbable y exige acceso de escritura; el guardián verifica lo que hay en disco en ese momento, no el modelo ya cargado en memoria. El memo congela el estado tras el primer registro.
- La clave `model_version` basta mientras el cargador sea función de esa clave (`models_dir` y registro fijos por adaptador); un cargador con estado mutable quedaría congelado durante la corrida.
- Sin CI configurado: ningún check automático respaldó el merge.
- Rollback: `git revert` del merge; no hay estado persistente.
- Pendientes ya documentados en §0.38, §0.39 y §0.40 y fuera de este PR: calibrador entrenado sin entrada de registro automática (promoción manual con hashes), `file_path` absolutas sensibles al traslado del repositorio, selección textual de versión, protección por registro de los cargadores MLB, filtro solo-`recorded_at` en `mlb_baseline.py:197` y `src/backtesting/dataset.py:107`, y uso de `build_event_pairs`/`compute_calibration_coverage` en diagnósticos reales.

### Tramo 5A: PERMANECE BLOQUEADO

Este PR **no desbloquea el Tramo 5A**: es un cambio de rendimiento y coherencia que no aporta evidencia de calibración ni cambia ningún criterio. Bloqueadores todavía vigentes:

- **D-3**: la fórmula de fee de Kalshi sigue sin verificar → `net_ev_status` queda `UNKNOWN` y `ENTER` sigue inalcanzable.
- **Sin modelo limpio entrenado y `ALLOWED`**: el único modelo de tenis es el defectuoso (`INVALID`); no hay ningún modelo o calibrador habilitado, y el modelo MLB tampoco existe.
- **Sin medición de calibración válida**: no hay evidencia por evento, orientada correctamente, ni límite inferior/probabilidad conservadora calibrada.
- **Datos etiquetados insuficientes**: el umbral n ≥ 30 por bucket se mantiene intacto (sin reducir, sin reinterpretar, sin combinar deportes ni agregar límites) y no hay garantía de que los datos lo alcancen.
- **Fugas pendientes fuera de tenis**: MLB y el backtesting general conservan el filtro solo-`recorded_at` (PRs separados).

El desbloqueo requiere una nueva decisión explícita (ver §0.38).

### Siguiente paso previsto (sin iniciar)

GitHub PR #10: cableado de `load_latest_tennis_calibrator` en `SPORT_ADAPTERS[Sport.TENNIS]`, sujeto a que exista un calibrador candidato que cumpla `CALIBRATION_SPEC.md` §6 y a autorización explícita. No empezado.

## 0.42 Gobernanza de la evaluación del calibrador de tenis: procedimiento de cierre y ancla del libro (2026-10-04)

Define el **procedimiento** de cierre y de ancla del libro append-only introducido por el PR de gobernanza/evaluación del calibrador (rama `feat/calibration-governance`; el número de PR lo asigna GitHub y no se reserva aquí). Este texto **no registra ninguna entrada real del libro, ningún preregistro, ningún intento ni ningún cierre de intento**: no existe ninguno. §0.38–§0.41 se conservan sin modificar. El contrato normativo vive en `governance/calibration/README.md`.

### Ancla principal (obligatoria): historial de Git en `main`

- `scripts/evaluate_tennis_calibrator.py verify-ledger` compara el libro propuesto con el aceptado en `main`/`origin/main`: lo ya aceptado debe coincidir **byte a byte** y solo pueden añadirse entradas; valida la cadena de hashes de ambos y la integridad de los preregistros y manifiestos registrados.
- `evaluate` solo opera si el preregistro, el snapshot, el modelo base y el calibrador del intento ya están aceptados en `main` y `verify-ledger` valida cadena y prefijo. Sin base verificable, sin referencia en `main` o sin preregistro previamente aceptado, **falla cerrado**.
- Toda entrada del libro y todo preregistro firmado entra por PR revisable; nunca directamente a `main`.

### Referencia secundaria en cada cierre (este documento)

Al cerrar cada PR que añada entradas al libro, esta sección de continuidad (o la que corresponda) registrará **`seq` y `entry_sha256` de la última entrada aceptada** y el commit de `main` correspondiente, tal como los imprime `verify-ledger` ("cabecera aceptada"). Es **evidencia de cierre y de revisión**: **no es un ancla criptográfica independiente** y no protege frente a quien pueda reescribir `main` (el propio CONTINUITY.md vive en el mismo repositorio). Su utilidad es dar una referencia legible y fechada para detectar divergencias en una revisión posterior.

### Cierre de un intento

Todo intento abierto termina en `FINAL_VERDICT` o en `ATTEMPT_ABANDONED` (motivo, autor, fecha; sin métricas; nunca puede volverse `ELEGIBLE`) antes de que pueda abrirse otro snapshot. Un cierre solo se documenta aquí una vez que exista realmente y haya sido aceptado en `main`.

### Seguridad y deuda

- El evaluador **no deserializa joblib/pickle**; si una evaluación lo requiriera (veto del test de un `ELEGIBLE_PRELIMINAR`) se detiene con error explícito sin escribir en el libro. SHA-256 confirma identidad de bytes, no seguridad, procedencia, calidad ni validez estadística.
- **Deuda separada**: los cargadores de producción heredados de los PR #7 y PR #8 (`load_latest_tennis_artifact`, `load_latest_tennis_calibrator`) comparten esa exposición; no se modifican en este PR. Requiere un mecanismo de carga segura auditado y almacenamiento duradero.

### Tramo 5A: PERMANECE BLOQUEADO

Sin cambios: D-3 (fee de Kalshi sin verificar), sin modelo limpio `ALLOWED`, sin medición de calibración válida, datos etiquetados insuficientes (umbral n ≥ 30 por bucket intacto), y MLB/backtesting con fuga pendiente. Este PR no entrena, no evalúa candidatos reales, no genera artefactos ni modifica `config/model_registry.json`.

---

## 0.43 CIERRE FORMAL DEL PR #10: gobernanza fail-closed de la evaluación del calibrador de tenis (2026-10-04)

Registra la implementación y el cierre Git del PR #10. §0.42 (procedimiento de cierre y ancla del libro) y §0.38–§0.41 se conservan sin modificar. Este PR añade **gobernanza y evaluación**; **no entrena, no evalúa candidatos reales, no promueve, no cablea y no desbloquea el Tramo 5A** (ver más abajo).

### PR y merge

- **PR #10**: "Feat: add fail-closed calibration governance" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/10
- **Rama**: `feat/calibration-governance`. Dato histórico: al redactar este cierre, la rama existía todavía tanto localmente como en `origin` (ambas en el head `dd12f3c…`). Su eliminación operativa queda pendiente para después del commit documental. Eliminarla no cambia el merge ni la evidencia conservada: el head `dd12f3c…` y el merge commit `799b0ff…` permanecen en el historial de `main`.
- **Head original** (commit único, "Feat: add fail-closed calibration governance"): `dd12f3c9564783d00d0856202c597f1b1f49861a`. **1 commit y 16 archivos: 13 nuevos y 3 modificados** (+4415 −11).
- **Merge commit** (merge real de 2 padres, sin squash ni rebase): `799b0ff49a61215d56e8948982dd323ab1f2dc40` ("Merge pull request #10 from jhonsongilky1974/feat/calibration-governance"). Padres: **primer padre** `9a2e2e1fbe9005621f9f916c7715a4ddde81f7d3` (tip anterior de `main`) y **segundo padre/head** `dd12f3c9564783d00d0856202c597f1b1f49861a`.
- **Fecha del merge**: 2026-10-04T22:01:42Z (2026-10-04 18:01:42 -0400; el commit del merge lleva 18:01:41 -0400). Fusionado manualmente en GitHub por `jhonsongilky1974`; la API reporta `merged: true`, `state: closed`, `merge_commit_sha` igual al merge commit.
- **Cierre local verificado**: `git fetch --prune`, `git pull --ff-only origin main`; `main`, `origin/main` y el remoto real idénticos en `799b0ff…`; working tree limpio. El head `dd12f3c…` aparece exactamente una vez en `main` y hay un solo merge "pull request #10". Los 16 blobs de `main` coinciden con los del head (el árbol de `main` es idéntico al del head).
- Antes de fusionar, el PR figuraba `mergeable: true` y `mergeable_state: clean`, con 0 reviews, 0 comentarios y 0 check-runs. **El repositorio no tiene CI configurado**: ningún check automático respaldó el merge.

### Archivos

- **Nuevos (13)**: `governance/calibration/README.md`, `governance/calibration/preregistration_template.md`, `scripts/evaluate_tennis_calibrator.py`, `src/evaluation/calibration_governance.py`, `src/evaluation/calibration_verdict.py`, `src/evaluation/candidate_registry.py`, `tests/unit/calibration_governance_factories.py`, `tests/unit/test_calibration_governance.py`, `tests/unit/test_calibration_governance_regressions.py`, `tests/unit/test_calibration_verdict.py`, `tests/unit/test_candidate_registry.py`, `tests/unit/test_evaluate_tennis_calibrator_script.py`, `tests/unit/test_train_tennis_calibrator_script.py`.
- **Modificados (3)**: `CALIBRATION_SPEC.md` (enmienda normativa de §6 y §2), `CONTINUITY.md` (solo §0.42, +29 líneas) y `scripts/train_tennis_calibrator.py` (+37 −11; opción `--candidate-registry`).

### Alcance fusionado

- **Veredicto determinista con ECE y Brier**, `tau = 1e-4` (`delta = crudo − calibrado`; menor es mejor), con comparaciones en `Decimal` exacto sobre la representación más corta de cada `float` para eliminar el ruido de coma flotante en los bordes de τ. Escalares NumPy admitidos de forma explícita (`numpy.floating`, `numpy.integer`); se rechazan `bool_`, `Decimal`, `Fraction`, texto, NaN e infinitos.
- **Estados `ERROR`, `INCONCLUSO`, `RECHAZADO`, `ELEGIBLE_PRELIMINAR`, `ELEGIBLE` y `ATTEMPT_ABANDONED`** (este último, terminal del libro: exige motivo, autor, fecha e intento existente; sin métricas; nunca puede volverse `ELEGIBLE`). `n_validation < 30` o `n_test < 30` produce `INCONCLUSO`; `ERROR` queda reservado para datos inválidos o inconsistencias.
- **El test se usa una sola vez como veto y nunca para elevar**: solo se lee tras `ELEGIBLE_PRELIMINAR`, con `TEST_READ` escrito antes de calcular y `TEST_RESULT` después; la lectura interrumpida queda consumida. `evaluate_test_veto` solo acepta un preliminar originado en `evaluate_validation`.
- **Libro append-only verificable contra el prefijo aceptado en `main`** (`verify-ledger`): cadena de hashes más comparación byte a byte con el libro de `main`/`origin/main`; solo se pueden añadir entradas. `evaluate` solo opera con preregistro, snapshot, modelo base y calibrador del intento ya aceptados en `main`; sin base verificable falla cerrado. Un intento abierto debe cerrarse (`FINAL_VERDICT` o `ATTEMPT_ABANDONED`) antes de abrir otro; mínimo ≥ 30 eventos nuevos en validación y ≥ 150 en total entre intentos.
- **Manifiesto, sidecars y `trained_at`**: `evaluate_attempt` queda atado al SHA-256 exacto del manifiesto registrado; `models_dir` explícito obligatorio; SHA-256 de artefacto y sidecar `.metadata.json` verificados sin `mtime`; `trained_at` debe ser el mismo instante en manifiesto, libro y sidecar (el preregistro solo debe preceder al entrenamiento).
- **Registro candidato aislado bajo `candidate_models`** (estado `CANDIDATE_EVALUATION`), separado de `config/model_registry.json`; rechaza la clave `models`, el registro de producción y los symlinks.
- **Detención antes de deserializar joblib/pickle**: el evaluador no importa ni invoca ningún deserializador; si una evaluación lo requiriera (veto del test de un `ELEGIBLE_PRELIMINAR`) lanza `SafeLoadRequiredError` sin escribir nada en el libro. Por eso **`ELEGIBLE` no es alcanzable hoy**: exige primero carga segura auditada y almacenamiento duradero verificable.
- API pública sin atajos: `append_entry` pasó a interno (`_append_entry`); el bloqueo de archivo `fcntl` queda encapsulado y en plataformas no POSIX falla de forma clara sin escribir.
- **Enmienda normativa**: el README de gobernanza sustituye, para toda evaluación posterior, el criterio de aceptación de `CALIBRATION_SPEC.md` §6 y amplía su §2; en caso de conflicto prevalece el README. Distinciones obligatorias: "cumple el mínimo operativo" ≠ `ELEGIBLE` ≠ "demuestra mejora estadística" (no definido ni alcanzable hoy) ≠ `PROMOVIDO` (solo por autorización humana vía PR sobre `config/model_registry.json`).

### Validación

Ejecutada sobre la rama antes del merge (`pytest -ra -p no:cacheprovider`); único warning `NotOpenSSLWarning` de urllib3/LibreSSL (de entorno):

- **Pruebas focalizadas**: **287 passed**, 0 failed (governance 48, regresiones F1–F9 62, veredicto 115, registro candidato 33, script de evaluación 20, script de entrenamiento 9).
- **Suite completa (`tests/unit`)**: **1994 passed, 0 failed, 0 skipped, 0 xfailed, 0 xpassed**. No se ejecutó `tests/integration` (escribe en `data/raw/`). La suite no se volvió a ejecutar sobre `main` tras el merge; el árbol de `main` es idéntico al del head probado.
- **Evidencia de mutación (21 mutantes)**: **19 detectados, 1 equivalente y 1 que reveló un hueco posteriormente cubierto**. El equivalente es "sin comprobar menos entradas" (si el prefijo coincide byte a byte ya hay al menos tantas entradas). El hueco fue la comprobación de `trained_at` del sidecar al registrar `BASE_TRAINED`: se añadió una prueba y la mutación pasó a ser detectada. Código restaurado tras cada mutación.
- **Harnesses adversariales previos**: `adv1` (veredicto) y `adv3` (registro candidato) reejecutados con código de salida 0; `adv2` solo corre hasta su escenario L3 y `adv4` usa la API retirada `append_entry`, por lo que sus escenarios restantes quedan cubiertos por las pruebas de regresión y las mutaciones, no por una repetición literal.
- **`git diff --check`**: limpio.

### Producción, modelos y datos

- **`config/model_registry.json` y `data/raw` no fueron modificados** (el blob del registro es idéntico en el primer padre y en `main`; el único archivo rastreado bajo `data/raw` es `.gitkeep`, sin cambios). Tampoco se modificó código de producción heredado: ningún archivo de `src/models`, `src/calibration`, `src/orchestration`, `src/pipelines`, `src/api` ni `config`; el único script preexistente modificado es `scripts/train_tennis_calibrator.py`, solo para añadir `--candidate-registry` (sin cableado de producción).
- **No se entrenó, no se promovió, no se cableó y no se produjeron artefactos, blobs, preregistros ficticios ni entradas reales del ledger**: no existe ningún `.joblib`, `.pkl`, `.db` ni `ledger.jsonl`; `governance/calibration/` contiene solo el README y la plantilla. `SPORT_ADAPTERS[...].load_calibrator_fn` sigue siendo `None` y `scripts/run_e2e.py` no se modificó.
- La referencia secundaria de §0.42 (`seq` y `entry_sha256` de la última entrada aceptada) **no se registra aquí porque todavía no existe ninguna entrada del libro**. Este cierre no crea ningún cierre de intento.

### Limitaciones conocidas

- **SHA-256 demuestra identidad de bytes, no seguridad, procedencia, calidad ni validez estadística.**
- **Los cargadores heredados `load_latest_tennis_artifact` y `load_latest_tennis_calibrator` todavía deserializan joblib** (hash verificado contra el registro, pero se deserializa). Es deuda separada heredada de los PR #7 y PR #8; este PR no los modificó.
- **El ancla depende de la protección de `main` y de la revisión del PR**: quien pueda reescribir `main` puede reescribirlo todo; la referencia en este documento es evidencia de cierre, no un ancla criptográfica independiente.
- **Todavía podrían calcularse métricas del test fuera del flujo gobernado**; la revisión del PR debe comprobar que no ocurrió.
- **No existe CI**: ningún check automático respaldó el merge.
- Sin pruebas de integración ni ejecución real: ningún calibrador real fue entrenado ni evaluado.
- Pendientes ya documentados en §0.38–§0.41 y fuera de este PR: calibrador entrenado sin entrada de registro automática, `file_path` absolutas sensibles al traslado del repositorio, selección textual de versión, protección por registro de los cargadores MLB, filtro solo-`recorded_at` en `mlb_baseline.py:197` y `src/backtesting/dataset.py:107`.

### Corrección de referencia sobre el "PR #10" previsto en §0.41

§0.41 (sin modificar) anticipaba como "GitHub PR #10" el cableado de `load_latest_tennis_calibrator` en `SPORT_ADAPTERS[Sport.TENNIS]`. El número #10 lo asignó GitHub a **este** PR de gobernanza, no al cableado. El cableado **no se ha iniciado**, sigue sin autorizarse y requeriría un calibrador `ELEGIBLE` (hoy inalcanzable) y autorización explícita.

### Entrenamiento y Tramo 5A: PERMANECEN BLOQUEADOS

El **entrenamiento permanece BLOQUEADO** hasta que exista almacenamiento duradero y verificable para datasets congelados, modelos y demás blobs, y un mecanismo separado y auditado de carga segura. El **Tramo 5A permanece BLOQUEADO**; este PR no aporta evidencia de calibración ni cambia ningún criterio. Bloqueadores todavía vigentes:

- **D-3**: la fórmula de fee de Kalshi sigue sin verificar → `net_ev_status` queda `UNKNOWN` y `ENTER` sigue inalcanzable.
- **Sin modelo limpio entrenado y `ALLOWED`**: el único modelo de tenis es el defectuoso (`INVALID`); no hay ningún modelo o calibrador habilitado, y el modelo MLB tampoco existe.
- **Sin medición de calibración válida**: no hay evidencia por evento, orientada correctamente, ni límite inferior/probabilidad conservadora calibrada.
- **Datos etiquetados insuficientes**: el umbral n ≥ 30 por bucket se mantiene intacto (sin reducir, sin reinterpretar, sin combinar deportes ni agregar límites) y no hay garantía de que los datos lo alcancen.
- **Fugas pendientes fuera de tenis**: MLB y el backtesting general conservan el filtro solo-`recorded_at` (PRs separados).

El desbloqueo requiere una nueva decisión explícita (ver §0.38).

### Siguiente paso previsto (sin iniciar)

Ninguno autorizado. Cualquier entrenamiento, evaluación real o cableado exige primero resolver el almacenamiento duradero y la carga segura auditada, y una decisión explícita separada.

---

## 0.44 CIERRE FORMAL DEL PR #11: formato JSON de solo datos para artefactos de modelo (B1) (2026-10-04)

Registra la implementación y el cierre Git del PR #11, el formato de artefactos de modelo en JSON estrictamente de datos (B1). §0.38–§0.43 se conservan sin modificar. Este PR añade **un formato y su verificación**; **no entrena, no evalúa candidatos reales, no promueve, no cablea, no hace alcanzable `ELEGIBLE` y no desbloquea el entrenamiento ni el Tramo 5A** (ver más abajo).

### PR y merge

- **PR #11**: "Feat: add safe JSON model artifact format" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/11
- **Estado según la API**: `state: closed`, `merged: true`, fusionado manualmente en GitHub por `jhonsongilky1974`. Creado el 2026-10-04T23:10:53Z. Antes de fusionar: `mergeable: true`, `mergeable_state: clean`, 0 reviews, 0 comentarios y 0 check-runs.
- **Rama**: `feat/safe-json-artifact-format`. Dato histórico: al redactar este cierre, la rama existía todavía tanto localmente como en `origin` (ambas en el head `1bd0d9c…`). Su eliminación operativa queda pendiente para después del commit documental. Eliminarla no cambia el merge ni la evidencia conservada: el head y el merge commit permanecen en el historial de `main`.
- **Head original** (commit único, "Feat: add safe JSON model artifact format"): `1bd0d9ca5a30424c6646aed9ad66ed84029da907`. **1 commit y 5 archivos nuevos: +1997 −0**.
- **Merge commit** (merge real de 2 padres, **sin squash ni rebase**): `605589e55f681f991af43367c37718aa0cd927d0` ("Merge pull request #11 from jhonsongilky1974/feat/safe-json-artifact-format"). Padres: **primer padre** `8cdfb61a97555405317dd542010b41ab5589af7a` (tip anterior de `main`, cierre documental del PR #10) y **segundo padre/head** `1bd0d9ca5a30424c6646aed9ad66ed84029da907`. El hash abreviado correcto es `605589e`; durante la sincronización se mencionó por error `6058896`, y rige el valor de la API.
- **Fecha del merge**: `merged_at` de la API = 2026-10-04T23:23:12Z (2026-10-04 19:23:12 -0400); el commit del merge lleva 19:23:11 -0400 (un segundo menos que el registro de la API).
- **Cierre local verificado**: `git fetch --prune`, `git pull --ff-only origin main` (fast-forward de 2 commits); `main`, `origin/main` y el remoto real idénticos en `605589e55f681f991af43367c37718aa0cd927d0`; working tree limpio. El head `1bd0d9c…` aparece exactamente una vez en `main` y hay un solo merge "pull request #11". El merge introduce 2 commits (el head y el propio merge).
- **Descripción del PR**: se publicó con un enlace de pie distinto del autorizado (error de transcripción) y se corrigió manualmente a `https://claude.com/claude-code` antes de fusionar; la comparación con el texto autorizado, normalizando solo CRLF a LF y el salto final, resultó idéntica. Ningún otro campo, commit, archivo, hash, base o head cambió con esa corrección.

### Archivos fusionados

Cinco archivos nuevos (+1997 −0), sin ningún archivo preexistente modificado:

- `SAFE_ARTIFACT_FORMAT_SPEC.md` (+108)
- `src/models/safe_artifact_export.py` (+161)
- `src/models/safe_artifact_format.py` (+393)
- `tests/unit/test_safe_artifact_format.py` (+959)
- `tests/unit/test_safe_artifact_parity.py` (+376)

El árbol de `main` es idéntico al del head aprobado (`9a4dea4ae74ac9833b9e3f569bdaf15722de5119`). Los cinco archivos coinciden con el head por blob y por SHA-256 (primeros 16 caracteres: `1e51a5e1ab0ecd1f`, `ccc7ba3e09572244`, `baedb8c356cad1bb`, `06b0527510a932d4`, `7d9014184f126b78`, en el orden de la lista) y con el árbol de trabajo tras la sincronización. Frente al primer padre, el merge cambia exactamente esos cinco archivos.

### Funcionalidad

- **Formato JSON estrictamente de solo datos** para dos objetos ya ajustados: `imputed_standardized_logreg_v1` (`Pipeline(SimpleImputer(median) -> StandardScaler -> LogisticRegression)` binario, el baseline de tenis) y `platt_logreg_1d_v1` (`LogisticRegression` de una variable, calibrador Platt).
- **Esquema cerrado**: claves exactas por nivel, `model_type` en lista cerrada, tipos exactos (se rechazan enteros donde van flotantes, `bool`, `null` y texto numérico), `classes` exactamente `[0, 1]`, dimensiones coherentes, columnas descartadas por el imputer representadas con `null`.
- **Bytes canónicos y SHA-256 estable**: serialización con claves ordenadas, sin espacios, ASCII, flotantes en su representación más corta con ida y vuelta exacta, sin `NaN`/`Infinity` y con un único salto de línea final; el cargador exige que los bytes de entrada sean idénticos a esa serialización, de modo que cada artefacto tiene una única forma válida. El hash es el SHA-256 de los bytes completos y es el `artifact_sha256` con la semántica actual del registro y del libro, que este PR no conecta.
- **Carga, validación y predicción sin ejecutar código**: `load_artifact(data, *, expected_sha256, expected_model_version)` comprueba, en este orden, tipo y tamaño de los bytes, el SHA-256 **antes de analizar nada**, UTF-8 estricto, análisis JSON con controles (claves duplicadas, constantes no finitas, enteros de más de 20 dígitos), validación estructural completa, igualdad con la forma canónica y `expected_model_version`; solo entonces construye un objeto inmutable. Límites: 262 144 bytes, hasta 256 columnas, |valor| ≤ 1e6. La predicción es una fórmula cerrada en Python puro. Los enteros de Python mayores que cualquier flotante se convierten en `ArtifactInputError` (no escapa `OverflowError`).
- **Exportador aislado** (`export_imputed_logreg_pipeline`, `export_platt_logreg`) para objetos de scikit-learn **ya ajustados en memoria**: importación perezosa de scikit-learn y numpy dentro de las funciones, no lee archivos ni usa joblib/pickle, acepta solo tipos exactos (no subclases) y configuraciones cerradas, y comprueba que el cargador acepta los bytes antes de devolverlos.
- **Sin sklearn, joblib ni pickle en el cargador seguro**: lo comprueban una prueba de AST (solo importa `hashlib`, `hmac`, `json`, `math`, `re`, `dataclasses` y `typing`; únicas llamadas de (de)serialización `json.loads` y `json.dumps`) y una prueba en un intérprete nuevo, con los módulos prohibidos bloqueados, que procesa todos los casos hostiles y comprueba `sys.modules` completo (con un canario que demuestra que el detector funciona).
- **Ningún flujo existente invoca automáticamente el exportador**: ningún archivo de `src/`, `scripts/` ni `config/` importa los módulos nuevos, `src/models/__init__.py` está vacío y una prueba lo comprueba.

### Validación

Cifras de la ejecución más reciente, repetida sobre `main` tras el merge (el árbol es idéntico al del head aprobado); único warning `NotOpenSSLWarning` de urllib3/LibreSSL (de entorno):

- **Pruebas focalizadas de B1**: **265 passed**, 0 failed, 0 skipped (formato 204, paridad 61).
- **Suite completa (`tests/unit`)**: **2259 passed**, 0 failed, 0 skipped, 0 xfailed, 0 xpassed (1994 previas + 265 de B1). No se ejecutó `tests/integration` (escribe en `data/raw/`).
- **Paridad numérica con scikit-learn 1.6.1** (Python 3.9.6): las pruebas exigen diferencia absoluta máxima ≤ 1e-12 y pasan. Medición fresca sobre `main` en 24 escenarios de pipeline (8 configuraciones por 3 semillas, con columnas siempre vacías, columnas constantes, una sola columna y hasta 256 columnas): diferencia máxima 3.830e-15; en Platt, sobre 1506 puntos incluidos 0.0 y 1.0: 1.110e-16.
- **Mutaciones sobre los dos módulos nuevos** (ejecución fresca sobre `main` tras el merge, en una copia fuera del repositorio cuyos dos módulos son byte a byte idénticos a los de `main`, comprobado por SHA-256; el repositorio no se modificó): 35 definidos; **35 aplicados**; **0 patrones no aplicados**; **34 detectados** (al menos una prueba falla con el mutante aplicado); **1 no detectado, clasificado como equivalente por análisis**: la autoverificación del exportador (`load_artifact` tras serializar), redundante con `canonical_bytes`; **0 sobrevivientes reales**; 0 errores o timeouts. La copia quedó restaurada (265 passed). En rondas previas dos patrones no se aplicaron (el del tope de tamaño, por coincidencia ambigua, y el del BOM, por una secuencia de escape mal escrita en el patrón); se corrigieron y no se cuentan como sobrevivientes. Esas rondas dejaron además sobrevivientes que eran defensas redundantes entre capas (claves duplicadas, constantes no finitas, CR, BOM y `add_indicator`), y la auditoría encontró un defecto real (`OverflowError` con enteros gigantes); todo se corrigió reforzando pruebas y código antes del commit.
- **Estilo y diff** (antes del commit, sobre los mismos archivos): `pyflakes` sin avisos (también repetido sobre `main`); `git diff --check` limpio y comprobación equivalente sin índice con 0 bytes de avisos para los cinco archivos; escaneo de BOM, CR, NUL y caracteres invisibles limpio, con el caso BOM de prueba en representación explícita.
- **No existe CI configurado**: `check-runs` 0, estado combinado del commit `pending` con 0 estados, 0 workflows de GitHub Actions y sin carpeta `.github` en `main`. **"0 checks" significa que no hay CI, no que haya checks aprobados**: ningún check automático respaldó el merge.

### Límites y fuera de alcance

- **No se entrenó ni se evaluó ningún candidato real, no se usó el conjunto test y no se generaron artefactos reales.** Las pruebas de paridad ajustan modelos de scikit-learn sobre datos sintéticos en memoria y una prueba entrena con la política del proyecto sobre eventos sintéticos en `tmp_path`.
- **No se modificaron** los cargadores heredados, `scripts/train_tennis_model.py`, `scripts/train_tennis_calibrator.py`, `config/`, `data/`, `src/orchestration/` ni el registro de producción (`config/model_registry.json`, hash `a1662c88…`, sin cambios).
- **Siguen sin decidir**: almacenamiento duradero, migración de entrenamiento y cargadores a este formato, promoción y `REJECTED_CANDIDATE`. Siguen sin existir `--db-path` en los scripts de entrenamiento, el congelado de copias, el CLI del manifiesto y el proveedor de métricas del test.
- **B1 no hace alcanzable `ELEGIBLE`**: el evaluador no cambió y sigue deteniéndose antes de deserializar.
- **Float32**: el exportador exige atributos ajustados `float64`; un modelo ajustado con `float32` se rechaza (falla cerrado).
- **Parámetros**: |valor| ≤ 1e6 (`scaler_scale` en (0, 1e6]), hasta 256 columnas, archivos de hasta 262 144 bytes, solo clasificación binaria con clases `[0, 1]` y solo las dos familias de modelo descritas; cualquier otra configuración se rechaza.
- **Versiones de scikit-learn**: el rango declarado en `requirements.txt` es `>=1.3,<1.7`, pero la paridad solo se verifica con la versión instalada (1.6.1); un cambio semántico en otra versión solo se detectaría al ejecutar las pruebas de paridad con ella.
- **Procedencia y validez estadística**: el formato y el SHA-256 prueban estructura e identidad de bytes, no procedencia, calidad ni validez estadística. La raíz de confianza del hash esperado (registro o libro) depende de Git, branch protection y revisión del PR; unos parámetros maliciosos pero válidos con un hash legítimamente registrado no se detectan.
- **Deuda heredada**: los cargadores `load_latest_tennis_artifact` y `load_latest_tennis_calibrator` todavía deserializan joblib (§0.43); B1 no los migra.

### Estado operativo

- `main` local, `origin/main` y el remoto real sincronizados en el merge commit `605589e55f681f991af43367c37718aa0cd927d0`; working tree limpio.
- Las ramas local y remota `feat/safe-json-artifact-format` siguen presentes (ambas en `1bd0d9ca5a30424c6646aed9ad66ed84029da907`); su eliminación queda pendiente y no se ha realizado.
- **El entrenamiento y el Tramo 5A permanecen BLOQUEADOS.** El entrenamiento sigue bloqueado hasta que exista almacenamiento duradero y verificable, un mecanismo auditado de carga segura integrado en los flujos y una decisión explícita separada. El Tramo 5A sigue bloqueado por los motivos de §0.38–§0.43: D-3 (fee de Kalshi sin verificar), sin modelo limpio `ALLOWED`, sin medición de calibración válida, datos etiquetados insuficientes (umbral n ≥ 30 por bucket intacto) y fugas pendientes en MLB y backtesting.
- **No se autoriza iniciar el siguiente tramo.**

---

## 0.45 CIERRE FORMAL DEL PR #12: gobernanza del almacenamiento de artefactos (PR-0) (2026-10-05)

Registra el cierre Git del PR #12 (PR-0), un PR **exclusivamente documental** que deja por escrito qué decisiones humanas sobre el almacenamiento de artefactos de modelo están aceptadas, cuáles se delegan para su auditoría en PR-1 y cuáles siguen aplazadas. §0.38–§0.44 se conservan sin modificar. Este PR **no implementa almacenamiento, no publica artefactos, no modifica cargadores, no entrena, no evalúa, no promueve, no cablea, no hace alcanzable `ELEGIBLE` y no desbloquea el entrenamiento ni el Tramo 5A** (ver más abajo).

### PR y merge

- **PR #12**: "Docs: define artifact storage governance (PR-0)" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/12
- **Estado según la API**: `state: closed`, `merged: true`, `merged_by`: `jhonsongilky1974`. Creado el 2026-10-06T00:16:29Z. Antes de fusionar: `mergeable: true`, `mergeable_state: clean`, 0 reviews, 0 comentarios y 0 check-runs.
- **Rama**: `docs/artifact-storage-governance`. Dato histórico: al redactar este cierre, la rama existía todavía tanto localmente como en `origin` (ambas en el head `28b7f0b…`). Su eliminación operativa requiere una autorización separada y no se ha realizado. Eliminarla no cambia el merge ni la evidencia conservada: el head y el merge commit permanecen en el historial de `main`.
- **Head original** (commit único, "docs: record artifact storage governance decisions", 2026-10-05 20:05:20 -0400): `28b7f0bb5a10e060a96493f46ed953dcc4096387`. **1 commit y 2 archivos: +270 −0**.
- **Merge commit** (merge real de 2 padres, **sin squash ni rebase**): `1cbdc2ddfe29853ab8049cabbd4cf84657c8f08a` ("Merge pull request #12 from jhonsongilky1974/docs/artifact-storage-governance"). Padres: **primer padre** `33044819f0a885a58964983aec36362084eb3415` (tip anterior de `main`, cierre documental del PR #11) y **segundo padre/head** `28b7f0bb5a10e060a96493f46ed953dcc4096387`. Hashes abreviados: `1cbdc2d` y `28b7f0b`.
- **Fecha del merge**: `merged_at` de la API = 2026-10-06T00:23:53Z (2026-10-05 20:23:53 -0400); el commit del merge lleva 20:23:52 -0400 (un segundo menos que el registro de la API).
- **Cierre local verificado**: `git fetch --prune`, `git pull --ff-only origin main` (fast-forward `3304481..1cbdc2d`); `main`, `origin/main` y el remoto real idénticos en `1cbdc2ddfe29853ab8049cabbd4cf84657c8f08a`; working tree limpio y sin stashes. El head `28b7f0b…` aparece exactamente una vez en `main` y hay un solo merge "pull request #12". El merge introduce 2 commits (el head y el propio merge).

### Archivos fusionados

Un archivo nuevo y uno modificado (+270 −0), sin ningún otro archivo tocado:

- `ARTIFACT_STORAGE_DECISION.md` (nuevo, +257)
- `DATA_RETENTION_POLICY.md` (modificado, +13 −0): adenda fechada 2026-10-05 al final del documento. Declara que la política cubre solo los recursos de su §2, que `data/models/` no tiene retención, rotación ni respaldo definidos, que `scripts/data_maintenance.py` respalda únicamente `data/engine.db`, y que el almacenamiento, la retención y el respaldo de artefactos los gobierna `ARTIFACT_STORAGE_DECISION.md`, con D10 y D11 pendientes. El inventario histórico del §1 (por ejemplo, los 6.1 MB de `engine.db`) no se corrigió.

El árbol de `main` es idéntico al del head aprobado (`d49a4bf6bd913308b70b17d2fc69d56f7d2fd491`). Los dos archivos coinciden con el head por blob (`2e8139a186cb…` y `349401538f05…`) y por SHA-256 (primeros 16 caracteres: `f1a7dc01e1be4b2a` y `def54aaea07cd218`, en el orden de la lista). Frente al primer padre, el merge cambia exactamente esos dos archivos.

### Decisiones registradas

Estado por decisión tal como lo consigna `ARTIFACT_STORAGE_DECISION.md`, sin reinterpretarlas ni convertir pendientes en decisiones:

- **ACEPTADAS (4)**:
  - **D17**: PR-0 es exclusivamente documental y es el primer paso.
  - **D2**: los blobs, los artefactos y los datasets son privados; Git solo puede contener hashes, metadatos no sensibles y referencias gobernadas.
  - **D3**: autorizado explícitamente que el almacén local esté fuera del repositorio, que su raíz se suministre explícitamente mediante configuración o variable de entorno y que se rechacen las raíces ubicadas dentro del repositorio. Nada más está decidido.
  - **D1 (parcial)**: se aplaza la selección del backend remoto; el uso local inicial no autoriza tratar el disco local como almacenamiento duradero suficiente para producción.
- **DELEGADAS A PR-1 (5)**, aceptadas como decisiones de diseño sujetas a la auditoría de ese PR: **D4** (estructura de claves), **D5** (inmutabilidad y escritura única), **D7** (publicación atómica), **D9 (local)** (escritor y lector separados) y **D12** (sin rutas absolutas en artefactos y metadatos nuevos). Además, el §3.1 delega a PR-1, **sin decidirlos**, tres detalles de D3: el nombre de la variable de entorno o clave de configuración, el criterio exacto de "dentro del repositorio" y el comportamiento cuando no se suministra la raíz.
- **APLAZADAS (16)**: **D1** (selección del backend duradero), **D6**, **D8**, **D9 (remoto)**, **D10**, **D11**, **D13**, **D14**, **D15**, **D16**, **D18**, **D19**, **D20**, **D21**, **D22** y **D23**. Solo se documenta la pregunta, de qué depende y qué PR bloquea; ninguna se da por decidida.
- **D14, D21, D22 y D23 permanecen aplazadas**: D14 (cómo se migra desde joblib/pickle), D21 (si se autoriza un PR que haga alcanzable `ELEGIBLE`), D22 (cuándo se cablean los cargadores nuevos a producción, se retiran los de joblib de tenis y qué se hace con el cargador MLB sin guardián) y D23 (si se implementa el backend remoto).
- El documento incluye además una arquitectura objetivo provisional, el análisis de amenazas, los límites, una secuencia de PR **propuesta** (PR-1 en adelante, **no autorizada**) y los puntos de parada humana. Ninguna decisión registrada autoriza entrenamiento, evaluación real, promoción, `ELEGIBLE`, cableado productivo ni el Tramo 5A.

### Validación

- **Es un PR documental: no hay código que probar.** No se ejecutaron pruebas nuevas, ni mutaciones, ni la suite completa para este cierre. La verificación fue de identidad y alcance: dos archivos, +270 −0, `git diff --check` limpio, rama basada directamente en `main`, un único commit documental, árbol idéntico al del head, blobs idénticos, registro de producción con el mismo hash.
- **No existe CI configurado**: `check-runs` 0, 0 workflows de GitHub Actions y sin carpeta `.github` en `main`. **"0 checks" significa que no hay CI, no que haya checks aprobados**: ningún check automático respaldó el merge.

### Límites y fuera de alcance

- **No se modificaron** código, pruebas, configuración, scripts, datos, registros de producción ni modelos. El registro de producción (`config/model_registry.json`, hash `a1662c88…`) no cambió. El PR tampoco modificó `CONTINUITY.md`.
- **Las correcciones opcionales C6–C10 no se aplicaron.** Siguen pendientes y requieren autorización separada.
- **No se implementó ningún almacén**, ni se publicó ningún blob o artefacto, ni se tocaron los cargadores heredados: siguen vigentes sus deudas descritas en §0.43 y §0.44 (cargadores de tenis con joblib; cargador MLB que deserializa sin hash ni registro).
- Almacenamiento duradero, respaldo y retención siguen sin decidir (D1, D10, D11).

### Estado operativo

- `main` local, `origin/main` y el remoto real sincronizados en el merge commit `1cbdc2ddfe29853ab8049cabbd4cf84657c8f08a`; working tree limpio.
- Las ramas local y remota `docs/artifact-storage-governance` siguen presentes (ambas en `28b7f0bb5a10e060a96493f46ed953dcc4096387`); su eliminación queda pendiente de una autorización separada y no se ha realizado.
- **PR-1 no se ha iniciado.** Requiere autorización explícita y una auditoría previa de solo lectura.
- **El entrenamiento y el Tramo 5A permanecen BLOQUEADOS, y PR-0 no cambia esa condición.** El entrenamiento sigue bloqueado hasta que exista almacenamiento duradero y verificable, un mecanismo auditado de carga segura integrado en los flujos y una decisión explícita separada. El Tramo 5A sigue bloqueado por los motivos de §0.38–§0.44: D-3 (fee de Kalshi sin verificar), sin modelo limpio `ALLOWED`, sin medición de calibración válida, datos etiquetados insuficientes (umbral n ≥ 30 por bucket intacto) y fugas pendientes en MLB y backtesting.
- **No se autoriza iniciar el siguiente tramo.**

---

## 0.46 CIERRE FORMAL DEL PR #13: almacén de artefactos local direccionado por contenido (PR-1) (2026-10-06)

Registra la implementación y el cierre Git del PR #13 (PR-1): el contrato `ArtifactStore` y un backend local direccionado por SHA-256, la primera pieza de código de la secuencia de `ARTIFACT_STORAGE_DECISION.md` (§8). §0.38–§0.45 se conservan sin modificar. Este PR añade **un contrato y un backend, sin conectarlos a nada**; **no entrena, no evalúa, no publica artefactos reales, no modifica cargadores, no promueve, no cablea, no hace alcanzable `ELEGIBLE` y no desbloquea el entrenamiento ni el Tramo 5A** (ver más abajo).

### PR y merge

- **PR #13**: "feat: add local content-addressed artifact store (PR-1)" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/13
- **Estado según la API**: `state: closed`, `merged: true`, `merged_by`: `jhonsongilky1974`. Creado el 2026-10-06T04:08:03Z. Antes de fusionar: `mergeable: true`, `mergeable_state: clean`, `rebaseable: true`, 0 reviews, 0 comentarios (de conversación y de código) y 0 check-runs.
- **Rama**: `feat/local-artifact-store`. Dato histórico: al redactar este cierre, la rama existía todavía tanto localmente como en `origin` (ambas en el head `a70fa9b…`). Su eliminación operativa requiere una autorización separada y no se ha realizado. Eliminarla no cambia el merge ni la evidencia conservada: el head y el merge commit permanecen en el historial de `main`.
- **Commit implementado** (commit único, "feat: add local content-addressed artifact store (PR-1)", autor `jhonson Gil`, 2026-10-05 23:35:05 -0400): `a70fa9bd7218f1f32ca2e495adf54abafde3b733`. **1 commit y 4 archivos nuevos: +2044 −0**.
- **Merge commit** (merge real de 2 padres, **sin squash ni rebase**): `16e5b5b13c83af724af191a9c09f6d0cb2667b7a` ("Merge pull request #13 from jhonsongilky1974/feat/local-artifact-store"). Padres: **primer padre** `07334b3b250e87dac9860576b5d5fdfec1d10006` (tip anterior de `main`, cierre documental del PR #12) y **segundo padre/head** `a70fa9bd7218f1f32ca2e495adf54abafde3b733`.
- **Fecha del merge**: `merged_at` de la API = 2026-10-06T04:15:20Z (2026-10-06 00:15:20 -0400); el commit del merge lleva 00:15:19 -0400 (un segundo menos que el registro de la API).
- **Cierre local verificado**: `git fetch --prune`, `git pull --ff-only origin main` (fast-forward `07334b3..16e5b5b`); `main`, `origin/main` y el remoto real idénticos en `16e5b5b13c83af724af191a9c09f6d0cb2667b7a`; working tree limpio y sin stashes (verificación posterior al merge y anterior a preparar este cierre documental). El head `a70fa9b…` aparece exactamente una vez en `main` y hay un solo merge "pull request #13". El merge introduce 2 commits (el head y el propio merge). El merge de prueba que GitHub mostró antes de fusionar (`82b4fff…`) tenía el mismo árbol que el head.

### Archivos fusionados

Cuatro archivos nuevos (+2044 −0), sin ningún archivo preexistente modificado:

- `src/storage/artifact_store.py` (+121)
- `src/storage/local_filesystem_store.py` (+462)
- `tests/unit/test_artifact_store.py` (+195)
- `tests/unit/test_local_filesystem_store.py` (+1266)

El árbol de `main` (`19c8a32360bd431ec8d1b1cd678b5f0108f3ddfe`) es idéntico al del head auditado. Los cuatro archivos coinciden con el head por blob (`fae6ed01ab…`, `165a126178…`, `0204458099…` y `4eaae65540…`, en el orden de la lista) y por SHA-256 (primeros 16 caracteres: `16e8957585f714b7`, `8b5880575512a262`, `10d62080b59f8564` y `b850dee3c2d309df`). Frente al primer padre, el merge cambia exactamente esos cuatro archivos. No cambia `config/`, `data/`, `scripts/`, `src/models/`, `src/evaluation/`, `src/orchestration/`, `.gitignore` ni ningún `.md`.

### Funcionalidad

- **Contrato** (`artifact_store.py`, solo `hashlib`, `re` y `abc`; no toca el sistema de archivos): `ArtifactReader` (`get`, `exists`, `verify`), `ArtifactStore` (añade `put`), `compute_key`, `validate_key` y los errores tipados bajo `ArtifactStoreError`: `ArtifactNotFoundError`, `ArtifactIntegrityError`, `InvalidArtifactKeyError`, `StoreConfigurationError` y `ArtifactPublishError`. **`put(data: bytes) -> str`**: devuelve la clave; no existe `PutResult` ni `created`.
- **Backend** (`local_filesystem_store.py`): `LocalFilesystemStore(root, *, max_blob_bytes)`, `LocalFilesystemStore.from_environment`, `resolve_store_root_from_environment` y `reader()`. Claves `sha256/<2 hex>/<64 hex>` en minúsculas y sin extensión (D4).
- **Publicación** (D5, D7): temporal en `tmp/` (mismo sistema de archivos, comprobado), escritura completa, sincronización, `link` sin sobrescribir y `fsync` del directorio. Es idempotente: publicar bytes ya presentes los verifica y devuelve la misma clave. Un blob existente corrupto o distinto se rechaza sin repararlo ni sobrescribirlo. Nunca se usa `rename` ni `replace`.
- **Lecturas verificadas**: `get` hashea exactamente los bytes que devuelve y los compara con la clave; también se comprueban tamaño y tipo de entrada. `verify` re-calcula el hash completo; `exists` solo informa de la presencia de un archivo regular.
- **Raíz y límite**: raíz absoluta, preexistente y directorio; el almacén no la crea. `max_blob_bytes` es obligatorio, entero positivo y sin valor por defecto; se aplica al escribir y al leer. El límite de B1 (`MAX_ARTIFACT_BYTES`) no se reutiliza.
- **Variable de entorno** `PME_ARTIFACT_STORE_ROOT`, leída en cada llamada y sin valor por defecto; ausente o vacía lanza `StoreConfigurationError`.
- **Lector de solo lectura** (D9, local): `reader()` entrega una vista con `get`, `exists` y `verify`, sin `put`. Directorios internos `0700` y blobs `0444`.
- **Sin rutas absolutas** en los errores ni accesor de ruta (D12). El módulo no importa `config.settings`, `model_registry_policy`, `src.models`, joblib, pickle ni sklearn, y no lee configuración al importarse. Ningún archivo de `src/`, `scripts/` ni `config/` lo importa; `src/storage/__init__.py` sigue vacío.

### Decisiones aplicadas

- **Las cinco decisiones confirmadas para planificar PR-1**:
  1. **D18**: la réplica y la auditoría periódica por re-hash quedan para PR-1b; PR-1 solo verifica la integridad de cada blob al leerlo.
  2. **Límite de tamaño**: `max_blob_bytes` explícito, obligatorio y positivo, sin valor global implícito; las pruebas usan límites pequeños; el límite de B1 sigue siendo exclusivo de B1.
  3. **"Dentro del repositorio"**: tras resolver la ruta real, se rechaza una raíz igual a la raíz del repositorio actual o dentro de ella, sin eludir la regla con symlinks; PR-1 no descubre ni examina otros worktrees.
  4. **Variable de entorno**: `PME_ARTIFACT_STORE_ROOT`.
  5. **Sin `ARTIFACT_STORE_SPEC.md`**: la autoridad son `ARTIFACT_STORAGE_DECISION.md` y `DATA_RETENTION_POLICY.md`, complementadas con tipos, docstrings y pruebas.
- **N1–N6 tal como quedaron aprobadas**:
  - **N1 (aceptada)**: exclusión por ascendencia física `(st_dev, st_ino)` de la raíz y de sus ancestros, en lugar de comparar el texto de la ruta; una raíz o un ancestro inaccesible se rechaza de forma cerrada. La comparación por texto es eludible en este equipo (otra capitalización y firmlink de macOS no se normalizan con `realpath`).
  - **N2 (aceptada con corrección)**: `F_FULLFSYNC`, cuando está disponible, **solo en el archivo temporal regular**; si no está disponible o devuelve EINVAL, ENOTSUP o EOPNOTSUPP, `os.fsync`; **los descriptores de directorio usan `os.fsync` directamente**; los demás errores producen `ArtifactPublishError`; cada rama se prueba sin depender de que el anfitrión sea macOS.
  - **N3 (rechazada)**: `put(data: bytes) -> str`, sin `PutResult` ni `created` en la API pública; la concurrencia se comprueba con claves idénticas, blob íntegro, sin temporales y sin sobrescrituras (el único ganador se verifica internamente con un espía de `os.link`, sin convertirlo en contrato).
  - **N4 (aceptada)**: errores tipados bajo `ArtifactStoreError`; `exists` devuelve `bool` para una clave válida y rechaza las inválidas.
  - **N5 (aceptada)**: raíz absoluta, explícita, preexistente y directorio; no se expande `~` ni se aceptan rutas relativas; el constructor no crea la raíz; los directorios internos se crean de forma perezosa con `0700` sin alterar silenciosamente los permisos de los preexistentes.
  - **N6 (aceptada con condición)**: cada operación abre la raíz, comprueba con `fstat` que conserva la identidad registrada y mantiene ese descriptor como ancla; el acceso a descendientes es relativo al descriptor verificado (`dir_fd`, `O_NOFOLLOW`); tras verificarla no se vuelve a usar la ruta textual.
- **T33b** se incluyó como prueba de regresión portátil de la exclusión por identidad física (repo falso y symlink en `tmp_path`, con un resolvedor que no colapsa el alias). T33 (rutas reales por capitalización y firmlink) se ejecutó en sus dos variantes; se omite, con motivo, si el sistema no ofrece la ruta alternativa.
- **Correcciones de la revisión previa al commit** (aplicadas por autorización expresa, solo en los cuatro archivos): `intercept()` de las pruebas identifica exclusivamente el archivo exacto del backend (antes comparaba un sufijo que también cumplía el propio archivo de pruebas) y se añadió una prueba con un módulo ajeno de nombre parecido; `StoreConfigurationError` se documentó en el contrato con sus causas (raíz cambiada o no disponible; directorios internos preexistentes con permisos para grupo u otros, que **se rechazan sin modificar sus permisos**, rechazo aceptado expresamente por el propietario).
- **Interpretaciones señaladas en el plan corregido antes de autorizar su implementación**: los rechazos de tamaño o tipo en `put` son `ArtifactPublishError` y un blob en disco que excede el límite es `ArtifactIntegrityError`; `exists` devuelve `False` ante una entrada anómala del blob pero un problema de configuración sigue lanzando `StoreConfigurationError`; `resolve_store_root_from_environment` devuelve `str` sin transformarlo. Además, el informe de la implementación (no el plan) señaló que `compute_key`, un auxiliar público fuera de las operaciones del almacén, lanza `TypeError` ante algo que no sea exactamente `bytes`, de modo que queda fuera de los cinco errores tipados.
- **Decisiones de PR-0 delegadas y ya implementadas**: D4 (estructura de claves), D5 (escritura única e idempotente), D7 (publicación atómica), D9 local (escritor y lector separados, `0700` y `0444`) y D12 (sin rutas absolutas en los errores). Los tres detalles que §3.1 delegaba a PR-1 quedaron así: (a) el nombre es `PME_ARTIFACT_STORE_ROOT`; (b) el criterio de "dentro del repositorio" es la ascendencia física descrita en N1, sin examinar otros worktrees; (c) sin raíz suministrada, `from_environment` lanza `StoreConfigurationError` y el constructor exige una raíz explícita.

### Validación

Cifras de la ejecución más reciente, repetida sobre `main` tras el merge (el árbol es idéntico al del head aprobado); único warning `NotOpenSSLWarning` de urllib3/LibreSSL (de entorno):

- **Pruebas focalizadas**: **189 passed**, 0 failed, 0 skipped (38 del contrato y 151 del backend).
- **Suite completa (`tests/unit`)**: **2448 passed**, 0 failed, 0 skipped (2259 previas + 189 nuevas). No se ejecutó `tests/integration` (escribe en `data/raw/`).
- **Estilo y diff**: `pyflakes` sin avisos en los cuatro archivos (también repetido sobre `main`); `git diff --cached --check` limpio antes del commit y comprobación equivalente sin índice limpia; escaneo de BOM, CR, NUL, tabulaciones, espacios finales y caracteres invisibles limpio.
- **Mutaciones sobre los dos módulos** (en una copia fuera del repositorio, restaurada y verificada por SHA-256; el repositorio no se modificó): 51 definidas; **51 aplicadas**; 0 patrones no aplicados; **50 detectadas**; **1 no detectada, clasificada como equivalente por análisis** (`existing != data`, redundante porque `_read_blob` ya garantiza que el hash del contenido existente es la clave); 0 sobrevivientes reales. En una ronda previa dos supervivientes revelaron defensas sin prueba específica; se reforzaron las pruebas antes del commit. El mutante que sustituye la ascendencia física por una comparación de texto lo detecta T33b por sí sola.
- **Repeticiones y caídas simuladas**: 20 repeticiones seguidas de las pruebas de concurrencia, anclaje, FIFO, descriptores, `fsync` y T33 sin fallos. Caídas simuladas del proceso en tres puntos (escritura a medias, antes del `link` y tras el `link`): nunca queda un blob parcial visible; tras el `link` el blob es íntegro y su temporal huérfano comparte inodo con él (`nlink=2`); en los tres casos un reintento de `put` termina bien.
- **Todo lo anterior son pruebas locales. No existe CI configurado**: para el head `a70fa9b…` GitHub muestra 0 check-runs, estado combinado `pending` con 0 estados, 0 workflows de Actions y 0 ejecuciones, y no existe carpeta `.github`. **"0 checks" significa que no hay CI, no que haya checks aprobados**: ningún check automático respaldó el merge. La protección de rama de `main` no se pudo consultar sin autenticación (HTTP 401).

### Límites y fuera de alcance

- **No se conectó ningún flujo.** No se tocaron cargadores (los de tenis siguen con joblib y el de MLB sigue sin guardián), entrenadores, `scripts/`, registro de producción (`config/model_registry.json`, hash `a1662c88…`, sin cambios), libro, evaluador ni `src/orchestration/`. Publicar un blob no promueve ningún modelo (P7). No se publicó ningún artefacto real; las pruebas usan bytes sintéticos y directorios temporales.
- **Plataforma**: solo POSIX (el constructor falla cerrado en otras). Verificado únicamente en macOS con APFS y Python 3.9.6. El comportamiento en otros sistemas de archivos y la estabilidad de `st_ino` en montajes de red no están verificados.
- **Durabilidad**: el almacén local no es almacenamiento duradero suficiente para producción (D1 parcial). La durabilidad ante un corte de energía no es verificable en pruebas, y `F_FULLFSYNC` solo se comprobó sobre archivos regulares en APFS. No hay respaldo, réplica, retención ni limpieza (D10 y D11 aplazadas).
- **Temporales tras una caída**: pueden quedar archivos `.part` huérfanos en `tmp/`; no se limpian. Si el proceso muere entre el enlace y el borrado del temporal, este comparte inodo con el blob publicado (el blob sigue íntegro).
- **Permisos y dueño**: `0444` y `0700` evitan errores, no frenan al dueño del proceso; la mutación la detecta el re-hash de cada lectura. Un atacante con los mismos privilegios que mueva el directorio raíz dejando en un ancestro un symlink que conduzca al mismo directorio no se detecta, porque la identidad coincide (§6.3 de la decisión); en cambio, la identidad comprobada en cada operación sí detecta que la raíz pase a ser otro directorio.
- **Errores de configuración**: cualquier operación, incluida `exists`, puede lanzar `StoreConfigurationError` (raíz cambiada o no disponible; directorio interno preexistente con permisos abiertos).
- **Alcance de diseño**: el blob se lee y se hashea completo en memoria (acotado por `max_blob_bytes`; sin lectura en flujo), y un `put` repetido vuelve a leer y verificar el blob existente (coste no medido). No hay operaciones de listado, borrado ni limpieza.
- **Pruebas**: usan los ganchos privados `_REPO_ROOT`, `_resolve_root` y `_fcntl`, que no son contrato público, y `sys._getframe` (propio de CPython). No hay verificación de tipos (no existe mypy en el repositorio).
- **Siguen sin decidir** (aplazadas en `ARTIFACT_STORAGE_DECISION.md`): D1 (selección del backend duradero), D6, D8, D9 remoto, D10, D11, D13, D14, D15, D16, D19, D20, D21, D22 y D23. **D18 queda aplazada a PR-1b**: la réplica y la auditoría periódica por re-hash no están en PR-1, y PR-1b además depende de D11.

### Referencias históricas desactualizadas

`ARTIFACT_STORAGE_DECISION.md` **no se modificó** (su único commit es `28b7f0b`, el del PR #12) y varias de sus frases son ahora históricas: §3.1 (línea 75), "Detalles de D3 que quedan delegados a PR-1 (no decididos)", sigue diciendo que el nombre de la variable, el criterio de "dentro del repositorio" y el comportamiento sin raíz no están decididos, cuando PR-1 los fijó (ver "Decisiones aplicadas"); la fila de D18 en §4 (línea 102) y el punto de §9 "Antes de cerrar PR-1: decidir D18" (línea 227) siguen presentándola como pendiente antes de cerrar PR-1, cuando el propietario la resolvió durante la planificación a favor de PR-1b. Actualizar ese documento requeriría un PR documental aparte, no autorizado; mientras tanto, este cierre es la referencia vigente de esos puntos.

### Estado operativo

- `main` local, `origin/main` y el remoto real sincronizados en el merge commit `16e5b5b13c83af724af191a9c09f6d0cb2667b7a`; working tree limpio en la verificación posterior al merge y anterior a preparar este cierre documental.
- Las ramas local y remota `feat/local-artifact-store` siguen presentes (ambas en `a70fa9bd7218f1f32ca2e495adf54abafde3b733`); su eliminación queda pendiente de una autorización separada y no se ha realizado.
- **PR-1b y PR-2 no se han iniciado.** Cada uno requiere autorización explícita y una auditoría previa de solo lectura, y PR-2 exige antes decidir D6 y D20.
- **El entrenamiento y el Tramo 5A permanecen BLOQUEADOS, y PR-1 no cambia esa condición.** El entrenamiento sigue bloqueado hasta que exista almacenamiento duradero y verificable (D1 y D11 pendientes), un mecanismo auditado de carga segura integrado en los flujos y una decisión explícita separada; PR-1 solo aporta un almacén local sin cablear. El Tramo 5A sigue bloqueado por los motivos de §0.38–§0.45: D-3 (fee de Kalshi sin verificar), sin modelo limpio `ALLOWED`, sin medición de calibración válida, datos etiquetados insuficientes (umbral n ≥ 30 por bucket intacto) y fugas pendientes en MLB y backtesting.
- **No se autoriza iniciar el siguiente tramo.**

---

## 0.47 CIERRE FORMAL DEL PR #14: decisiones D6, D18 y D20 del paquete de metadatos de artefactos (2026-11-21)

Registra el cierre Git del PR #14, un cambio **solo documental** sobre `ARTIFACT_STORAGE_DECISION.md`. §0.38–§0.46 se conservan sin modificar. Este PR **no añade código, pruebas, configuración ni artefactos, no inicia PR-1b ni PR-2, no entrena, no promueve y no desbloquea el entrenamiento ni el Tramo 5A**.

### PR y merge

- **PR #14**: "docs: decide artifact package metadata governance (D6, D18, D20)" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/14
- **Estado según la API**: `state: closed`, `merged: true`, `merged_by`: `jhonsongilky1974`. Creado el 2026-11-22T01:59:23Z (2026-11-21 20:59:23 -0500) y fusionado el 2026-11-22T02:05:17Z (2026-11-21 21:05:17 -0500). 2 commits, 1 archivo cambiado, +20 −20, 0 comentarios de conversación y de código y 0 check-runs.
- **Merge commit** (merge real de 2 padres, **sin squash ni rebase**): `ae260bc4b8766e93eb5ff80b82edf61fec44c089` ("Merge pull request #14 from jhonsongilky1974/docs/artifact-package-decisions", 2026-11-21 21:05:16 -0500, un segundo menos que el `merged_at` de la API). **Primer padre** `e72b407b45c09a03b4b709e2d4f6b2a131031e34` (tip anterior de `main`, cierre §0.46) y **segundo padre/head** `3465a64c0b32d461b789ac5d088a8a65d2ad6214`.
- **Commits integrados** (ambos son ancestros de `main`):
  - `4724692b60c838158ea28df2f4c7e8fc669050e5`, "docs: decide artifact package metadata governance" (2026-11-21 20:22:43 -0500).
  - `3465a64c0b32d461b789ac5d088a8a65d2ad6214`, "docs: clarify governed model statuses" (2026-11-21 20:36:24 -0500).
- **Alcance del merge**: frente a su primer padre cambia únicamente `ARTIFACT_STORAGE_DECISION.md` (**+20 −20**). Su árbol (`901ba9ff7e1b6348e7f85257a40da49512bfac96`) es idéntico al del head de la rama: el merge no añade cambios propios. Frente a `e72b407`, `CONTINUITY.md`, `src/`, `tests/`, `config/`, `data/`, `scripts/`, `governance/` y `browser-extension/` no cambian.
- **Cierre local verificado**: `git fetch --prune` y `git merge --ff-only origin/main` (fast-forward `e72b407..ae260bc`); `main`, `origin/main` y el remoto real idénticos en `ae260bc4b8766e93eb5ff80b82edf61fec44c089`; ahead/behind 0/0; working tree limpio y sin stashes (verificación posterior al merge y anterior a preparar este cierre documental).
- **No existe CI configurado**: para el head `3465a64…` GitHub muestra 0 check-runs y 0 estados. **"0 checks" significa que no hay CI, no que haya checks aprobados**: ningún check automático respaldó el merge.

### Decisiones registradas

- **D6 y D20, resueltas el 2026-11-21**, ahora filas de §2 de `ARTIFACT_STORAGE_DECISION.md` (y fuera de §4). D6 fija la relación entre artefacto, metadatos, manifiesto de paquete (`artifact_package_manifest`), registro y libro; distingue la *clave del almacén* del *hash SHA-256*; y establece qué puede contener Git (identificación, esquemas, procedencia pública, uso previsto, limitaciones, conteos, rangos, hashes, referencias y métricas agregadas con su partición; **nunca** listas completas ni resultados por `event_id`; las métricas de test solo las escribe el evaluador en el libro). D20 establece que `governance/models/MODEL_CARD_TEMPLATE.md` es prerrequisito de PR-2 y que PR-2 crea únicamente la plantilla, no una model card de producción.
- **Consecuencia de D6 que sigue vigente**: hasta que PR-5 resuelva el manifiesto de instantánea desde el almacén, **no se registra ningún `SNAPSHOT_FROZEN` real**, porque la herramienta actual exige ese manifiesto, con las listas completas, bajo `governance/calibration/snapshots/`.
- **D18, asignada a PR-1b** (decisión histórica de la planificación de PR-1, §0.46, «Decisiones aplicadas», punto 1); ahora fila de §2. **PR-1b sigue dependiendo de D11.**
- **D8, D11 y D15 siguen pendientes.** **D15 se necesita antes de PR-7**, el primer PR cuyos entrenadores publican artefactos y metadatos (§8 y §9 de la decisión). `REJECTED_CANDIDATE` es un estado actual del registro (`ALLOWED`, `INVALID` y `REJECTED_CANDIDATE`), que el registro y los cargadores de tenis ya tratan como no activable; la existencia del estado no resuelve D15.
- **Reconciliaciones aplicadas** en el mismo documento: D2, D3/§3.1 (detalles que PR-1 fijó), D4, D5, §5, §8 y §9. Con ello quedan corregidas las tres referencias que §0.46 señalaba como desactualizadas: §3.1 (detalles de D3), la fila de D18 en §4 y el punto de §9 sobre D18.

### Aclaración sobre las claves (§0.46)

- **La clave pública de un blob son 64 caracteres hexadecimales en minúsculas**, validada con `validate_key` (que acepta ese formato y rechaza `sha256/<2 hex>/<64 hex>`). **`sha256/<2 hex>/<64 hex>` es solo la disposición interna del backend local**: ningún consumidor entrega una ruta.
- §0.46 (sección «Funcionalidad», viñeta del backend) escribe «Claves `sha256/<2 hex>/<64 hex>`»; debe leerse con esta aclaración. §0.46 se conserva sin modificar.
- **La redacción histórica de PR-0 sigue en `ARTIFACT_STORAGE_DECISION.md`**: la cabecera («Estado: REGISTRO DE DECISIONES, SOLO DOCUMENTAL (2026-10-05)»), las frases «en este PR» de la introducción y de §7 y la fila «PR-0 (este)» de §8 (líneas 3, 6, 193 y 206 de la versión fusionada) no se modificaron: describen PR-0 y no deben leerse como referidas al PR #14.

### Estado operativo

- **El registro de producción conserva su hash**: `config/model_registry.json`, SHA-256 `a1662c882a81a94cf4d5189a71d71a86e50d6d2fce2919ad6367a47484f46ec9` (prefijo `a1662c88`), sin cambios.
- **La rama `docs/artifact-package-decisions` aún existe en local y en `origin`** (ambas en `3465a64c0b32d461b789ac5d088a8a65d2ad6214`), totalmente integrada; su eliminación requiere una autorización separada y no se ha realizado.
- **PR-1b y PR-2 no se han iniciado.** `ARTIFACT_PACKAGE_SPEC.md` y `governance/models/MODEL_CARD_TEMPLATE.md` **no existen todavía**: PR-2 los crearía. Cada PR requiere autorización explícita y una auditoría previa de solo lectura.
- **El entrenamiento y el Tramo 5A permanecen BLOQUEADOS, y el PR #14 no cambia esa condición.** El entrenamiento sigue bloqueado hasta que exista almacenamiento duradero y verificable (D1 y D11 pendientes), un mecanismo auditado de carga segura integrado en los flujos y una decisión explícita separada. El Tramo 5A sigue bloqueado por los motivos de §0.38–§0.46: D-3 (fee de Kalshi sin verificar), sin modelo limpio `ALLOWED`, sin medición de calibración válida, datos etiquetados insuficientes (umbral n ≥ 30 por bucket intacto) y fugas pendientes en MLB y backtesting.
- **No se autoriza iniciar el siguiente tramo.**

---

## 0.48 CIERRE FORMAL DEL PR #15: formato canónico y verificación del paquete de artefacto (PR-2) (2026-11-22)

Registra el cierre Git del PR #15 (PR-2 de la serie de almacenamiento de artefactos). §0.38–§0.47 se conservan sin modificar. Este PR añade un formato canónico y un verificador **que no está conectado a producción**; **no entrena, no promueve, no modifica el registro de modelos y no desbloquea el entrenamiento ni el Tramo 5A**. **Verificar un paquete no aprueba ni activa el modelo.**

### PR y merge

- **PR #15**: "feat: add canonical model artifact package verification" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/15
- **Estado según la API**: `state: closed`, `merged: true`, `merged_by`: `jhonsongilky1974`. Creado el 2026-11-22T11:59:01Z (2026-11-22 06:59:01 -0500) y fusionado el 2026-11-22T12:10:01Z (2026-11-22 07:10:01 -0500). 1 commit, 6 archivos cambiados, +2142 −4, 0 comentarios de conversación y de código y 0 check-runs.
- **Merge commit** (merge real de 2 padres, **sin squash ni rebase**): `34e41697e1b11bbdcbb09a85cdb97338ded0e1b0` ("Merge pull request #15 from jhonsongilky1974/feat/artifact-package-format", 2026-11-22 07:10:01 -0500). **Primer padre** `178fdc321f86074d0065d20cb3161a15e238b5b8` (tip anterior de `main`, cierre §0.47) y **segundo padre/head** `4d822535e3b95c17c9472aaef2bf214e27918748`.
- **Commit revisado** (ancestro de `main`): `4d822535e3b95c17c9472aaef2bf214e27918748`, "feat: add canonical model artifact package verification" (2026-11-22 06:50:08 -0500).
- **Alcance del merge**: frente a su primer padre cambian únicamente los seis archivos del commit revisado (+2142 −4). Su árbol (`5f8d4138aab92b5e104d3dced943bad40bbcf917`) es idéntico al del commit revisado: el merge no añade cambios propios.
- **Cierre local verificado**: `git fetch` y fast-forward de `main` local a `34e4169`; `main`, `origin/main` y el remoto real idénticos en `34e41697e1b11bbdcbb09a85cdb97338ded0e1b0`; ahead/behind 0/0; working tree limpio y sin stashes (verificación posterior al merge y anterior a preparar este cierre documental).
- **GitHub no registró check-runs ni estados automáticos para el commit revisado** `4d82253…` (0 check-runs y 0 estados). **"0 checks" no equivale a checks aprobados**: ningún check automático registrado respaldó el merge.

### Alcance

- **Formato canónico de metadatos y de manifiesto de paquete**: `src/models/artifact_package.py` define los documentos `model_artifact_metadata` y `artifact_package_manifest` (versión de esquema 1) como JSON canónico (claves ordenadas, sin espacios, `ensure_ascii`, sin `NaN`/infinitos, un único `\n` final), con límites de tamaño (metadatos 65 536 bytes, manifiesto 4 096 bytes), tipos y rangos estrictos, sin números de coma flotante en v1, reglas por rol (`platt` exige `base_model_ref` y prohíbe `training`; `imputed` al revés) y rechazo de claves prohibidas por D6/D12 (listas de `event_id`, rutas absolutas o de ubicación, métricas de test y estados de gobernanza). La especificación está en `ARTIFACT_PACKAGE_SPEC.md`.
- **Verificación de los tres componentes**: `verify_package(reader, manifest_key, *, expected_model_version)` lee del almacén, **en este orden: manifiesto → artefacto → metadatos** (el hash se comprueba antes de analizar; el artefacto se carga con `safe_json_b1`), y exige coherencia entre los tres y con la versión esperada; los fallos son cerrados (excepciones tipadas, sin resultados parciales). **Se rechaza la autorreferencia del calibrador por dos vías**: por `model_version`, cuando `base_model_ref.model_version` coincide con el `model_version` del propio calibrador (al cargar los metadatos, `PackageSchemaError`), y por clave, cuando `base_model_ref.package_manifest_key` es la clave de su propio manifiesto (en `verify_package`, `PackageConsistencyError`).
- **Plantilla de ficha de modelo**: `governance/models/MODEL_CARD_TEMPLATE.md`, solo plantilla (D20): **no es una model card de producción**.
- **Archivos del PR** (6): `src/models/artifact_package.py`, `tests/unit/test_artifact_package.py`, `ARTIFACT_PACKAGE_SPEC.md`, `governance/models/MODEL_CARD_TEMPLATE.md` y dos guardas existentes (`tests/unit/test_local_filesystem_store.py`, `tests/unit/test_safe_artifact_format.py`), que ahora admiten la ruta exacta de `artifact_package.py` como único módulo adicional autorizado a mencionar B1 y el almacén.

### Límites y fuera de alcance

- **El verificador no está conectado a producción**: ningún módulo de `src/`, `scripts/` ni `config/` lo importa ni lo menciona. Solo lo ejercitan sus pruebas.
- **Verificar un paquete no aprueba ni activa el modelo**: un paquete verificado **no** es `ALLOWED`. El registro de modelos y su gobernanza no intervienen.
- **No resuelve `base_model_ref` ni `dataset_manifest_ref`**: PR-2 valida el formato de las referencias (`base_model_ref` solo en un calibrador; `dataset_manifest_ref` con `key` y `schema_version`) **sin resolverlas**: no comprueba que el manifiesto base ni el blob del manifiesto de datos existan, ni los lee.
- No se introducen entrenadores (PR-7), registro v2 (PR-3; D8/D16), cargadores (PR-4; D14), libro/evaluador sobre el almacén ni manifiesto de instantánea como blob (PR-5), ni `--db-path`/congelación (PR-6). Hasta PR-5 sigue sin registrarse ningún `SNAPSHOT_FROZEN` real (§0.47).

### Validación

- **2957 pruebas aprobadas antes de la fusión**: suite completa ejecutada sobre el árbol de la rama revisada, cuyo árbol (`5f8d4138…`) es idéntico al de `main` tras la fusión.
- **864 pruebas aprobadas sobre `main` después de la fusión**: subconjunto enfocado de tres archivos (`tests/unit/test_artifact_package.py`, `tests/unit/test_safe_artifact_format.py`, `tests/unit/test_local_filesystem_store.py`), ejecutado sobre `34e4169`. **La suite completa no se volvió a ejecutar sobre `main`**; las dos cifras no son comparables ni acumulables.
- GitHub no registró check-runs ni estados automáticos para el commit revisado: ninguna de estas ejecuciones la respaldó un check automático registrado.

### Referencias históricas desactualizadas

§0.47 se conserva sin modificar y tres de sus frases quedan históricas: «PR-1b y PR-2 no se han iniciado» (PR-2 está fusionado; PR-1b sigue sin iniciar); «`ARTIFACT_PACKAGE_SPEC.md` y `governance/models/MODEL_CARD_TEMPLATE.md` no existen todavía» (existen desde el PR #15); y «La rama `docs/artifact-package-decisions` aún existe en local y en `origin`» (ya fue eliminada en ambos lados). Este cierre es la referencia vigente de esos puntos.

### Estado operativo

- **El registro de producción no cambió**: `config/model_registry.json`, SHA-256 `a1662c882a81a94cf4d5189a71d71a86e50d6d2fce2919ad6367a47484f46ec9` (prefijo `a1662c88`), idéntico al de §0.47; 0 modelos `ALLOWED`.
- **La rama `feat/artifact-package-format` aún existe en local y en `origin`** (ambas en `4d822535e3b95c17c9472aaef2bf214e27918748`), totalmente integrada; su eliminación requiere una autorización separada y no se ha realizado.
- **PR-1b y PR-3 en adelante no se han iniciado.** PR-1b sigue dependiendo de D11. Decisiones pendientes: D1, D8, D9 (remoto), D10, D11, D13, D14, D15 (necesaria antes de PR-7), D16, D19, D21, D22 y D23. Cada PR requiere autorización explícita y una auditoría previa de solo lectura.
- **El entrenamiento y el Tramo 5A permanecen BLOQUEADOS, y el PR #15 no cambia esa condición.** El entrenamiento sigue bloqueado hasta que exista almacenamiento duradero y verificable (D1 y D11 pendientes), un mecanismo auditado de carga segura integrado en los flujos y una decisión explícita separada. El Tramo 5A sigue bloqueado por los motivos de §0.38–§0.47: D-3 (fee de Kalshi sin verificar), sin modelo limpio `ALLOWED`, sin medición de calibración válida, datos etiquetados insuficientes (umbral n ≥ 30 por bucket intacto) y fugas pendientes en MLB y backtesting.
- **No se autoriza iniciar el siguiente tramo.**

---

## 0.49 CIERRE FORMAL DEL PR #16: decisiones D8 y D16 del registro v2 para el alcance de PR-3 (2026-11-22)

Registra el cierre Git del PR #16, un cambio **solo documental** sobre `ARTIFACT_STORAGE_DECISION.md`. §0.38–§0.48 se conservan sin modificar. Este PR **no añade código, pruebas, configuración ni artefactos, no inicia PR-3, no modifica el registro de producción, no entrena, no promueve y no desbloquea el entrenamiento ni el Tramo 5A**.

### PR y merge

- **PR #16**: "docs: decide registry v2 format and rollback policy" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/16
- **Estado según la API**: `state: closed`, `merged: true`, `merged_by`: `jhonsongilky1974`. Creado el 2026-11-22T18:40:45Z (2026-11-22 13:40:45 -0500) y fusionado el 2026-11-22T18:44:49Z (2026-11-22 13:44:49 -0500). 1 commit, 1 archivo cambiado, +9 −8, 0 comentarios de conversación y de código y 0 check-runs.
- **Merge commit** (merge real de 2 padres, **sin squash ni rebase**): `0a300c8733bd59883dea092cd8aef00f7aee4c09` ("Merge pull request #16 from jhonsongilky1974/docs/registry-v2-decisions", 2026-11-22 13:44:48 -0500). **Primer padre** `8b031d88158d434513521727190f371bc7db2d0d` (tip anterior de `main`, cierre §0.48) y **segundo padre/head** `dacc7433b3ccf934de45152bb363e4e9796c5150`.
- **Commit revisado** (ancestro de `main`): `dacc7433b3ccf934de45152bb363e4e9796c5150`, "docs: decide registry v2 format and rollback policy" (2026-11-22 13:29:11 -0500).
- **Alcance del merge**: frente a su primer padre cambia únicamente `ARTIFACT_STORAGE_DECISION.md` (**+9 −8**). Su árbol (`c25d4fdb11617f7dded21b135e2a125fff07175b`) y el blob del documento (`2da2f4313f90c27fe4508a73ab4be252660d88f2`) son idénticos a los del commit revisado: el merge no añade cambios propios. `CONTINUITY.md`, `src/`, `tests/`, `config/`, `data/`, `scripts/` y `governance/` no cambian.
- **Cierre local verificado**: `git fetch origin` y `git merge --ff-only origin/main` (fast-forward `8b031d8..0a300c8`); `main`, `origin/main` y el remoto real idénticos en `0a300c8733bd59883dea092cd8aef00f7aee4c09`; ahead/behind 0/0; working tree limpio y sin stashes (verificación posterior al merge y anterior a preparar este cierre documental).
- **GitHub no registró check-runs ni estados automáticos para el commit revisado** `dacc7433…` (0 check-runs y 0 estados). **"0 checks" no equivale a checks aprobados**: ningún check automático registrado respaldó el merge.

### Decisiones registradas (aprobadas por el propietario para el alcance de PR-3)

D8 y D16 pasan a la tabla de §2 de `ARTIFACT_STORAGE_DECISION.md` con fecha 2026-11-22 y salen de la tabla de §4 (que conserva una fila «D8 (pendientes)»).

- **D8, reversión y recuperación.** Si una promoción se revierte porque el modelo no debe seguir activo, otro PR marca su entrada `INVALID`, registra el motivo en `reason` y enlaza la promoción citando en ese texto su PR o commit. La entrada se conserva y su `model_version` no se reutiliza para otro artefacto. Reactivar un modelo anterior exige un PR explícito; nunca hay retorno automático. Git permite recuperar el estado del registro, no los archivos del modelo. Los estados siguen siendo los tres existentes (`ALLOWED`, `INVALID` y `REJECTED_CANDIDATE`); D15 sigue pendiente.
- **D8, selección v2 (alcance actual de tenis).** Como máximo un modelo base `ALLOWED` en total y un calibrador `ALLOWED` por cada versión de modelo base. Dos o más candidatos `ALLOWED` bien formados en el grupo aplicable producen «sin modelo» solo para ese grupo: es un resultado de la selección, no un error de formato. PR-3 prueba esta regla como lógica aislada; PR-4 la integra en los cargadores. PR-3 no cambia la selección heredada.
- **D16, forma del registro v2 (opción B).** Una lista opcional `package_models` en el mismo archivo `config/model_registry.json`, separada de `models`. Cada entrada lleva `model_version`, `status`, `reason`, `package_manifest_key` y `role` (obligatorio; valores exactos `base` y `calibrator`). Una entrada `calibrator` exige `base_model_version`; una `base` lo prohíbe. Un rol ausente o inválido, o una combinación incorrecta, es un error de validación y nunca se reclasifica la entrada como base. `model_version` es único dentro de `package_models` y entre ambas listas.
- **D16, rechazo de toda la lista.** Si `package_models` está presente pero no es una lista válida, o si alguna entrada incumple el esquema, los estados permitidos o la unicidad, el analizador rechaza toda la lista v2 con un error de validación, sin descartar entradas sueltas ni devolver resultados parciales. Solo la ausencia de la clave se interpreta como lista vacía. El lector heredado sigue ignorando `package_models` (comprobado sobre `8b031d8`; aún sin prueba que lo fije: PR-3 debe añadirla).
- **Alcance de PR-3 aprobado**: solo valida el registro v2; deja intacto el JSON de producción, no lee el almacén y no conecta el analizador a los cargadores. PR-4 contrastará el rol declarado y, para un calibrador, su referencia al modelo base con el paquete verificado. **D11 no bloquea este alcance de PR-3.**

### Pendientes de D8 (no se deciden con esta aprobación)

- **Retiro de un modelo sano**: cómo retirar un modelo no defectuoso antes de sustituirlo. Se necesita antes de la primera promoción real que sustituya a otro modelo.
- **Agrupación de otros deportes**: a qué grupo pertenecen los modelos de otros deportes en la selección v2 (la regla aprobada se limita a tenis).
- **Requisitos de la referencia del calibrador**: si `base_model_version` debe apuntar a una entrada v2 del propio registro y en qué estado.

Siguen visibles en la fila «D8 (pendientes)» de §4 y en §9 de `ARTIFACT_STORAGE_DECISION.md`. Sin plazo fijado.

### Límites y fuera de alcance

- **No se modificó ningún código ni prueba**: no existe ninguna mención de `package_models` en `src/`, `tests/`, `scripts/` ni `config/`. El analizador v2 y su prueba de compatibilidad con el lector heredado son trabajo de PR-3, que no se ha iniciado.
- **No se modificó `config/model_registry.json`** ni ningún cargador, entrenador, libro o evaluador. Aprobar D8 y D16 no promueve, no activa ni hace activable ningún modelo.
- **D20 se ajustó solo en una referencia**: una model card real exige una promoción real (ver D8) y PR-3 no promueve ningún modelo; la decisión de D20 no cambia.
- No se ejecutaron pruebas para este PR: es solo documental y ninguna prueba lee `ARTIFACT_STORAGE_DECISION.md`.

### Referencias históricas desactualizadas

§0.48 se conserva sin modificar y algunas de sus frases quedan históricas: «Decisiones pendientes: D1, D8, D9 (remoto), D10, D11, D13, D14, D15…, D16, D19, D21, D22 y D23» (D16 está decidida y D8 solo conserva los tres pendientes anteriores); su mención de que «PR-1b y PR-3 en adelante no se han iniciado» sigue siendo cierta, pero PR-3 ya cuenta con D8 y D16 aprobadas; y «La rama `feat/artifact-package-format` aún existe en local y en `origin`» (ya fue eliminada en ambos lados tras ese cierre). Este cierre es la referencia vigente de esos puntos.

### Estado operativo

- **El registro de producción no cambió**: `config/model_registry.json`, SHA-256 `a1662c882a81a94cf4d5189a71d71a86e50d6d2fce2919ad6367a47484f46ec9` (prefijo `a1662c88`), idéntico al de §0.47 y §0.48; 0 modelos `ALLOWED`.
- **La rama `docs/registry-v2-decisions` aún existe en local y en `origin`** (ambas en `dacc7433b3ccf934de45152bb363e4e9796c5150`), totalmente integrada; su eliminación requiere una autorización separada y no se ha realizado.
- **PR-3 aún no se ha iniciado**; tampoco PR-1b (sigue dependiendo de D11) ni PR-4 en adelante. Decisiones pendientes: D1 (parcial), los tres pendientes de D8, D9 (remoto), D10, D11, D13, D14, D15 (necesaria antes de PR-7), D19, D21, D22 y D23. Cada PR requiere autorización explícita y una auditoría previa de solo lectura.
- **El entrenamiento y el Tramo 5A permanecen BLOQUEADOS, y el PR #16 no cambia esa condición.** El entrenamiento sigue bloqueado hasta que exista almacenamiento duradero y verificable (D1 y D11 pendientes), un mecanismo auditado de carga segura integrado en los flujos y una decisión explícita separada. El Tramo 5A sigue bloqueado por los motivos de §0.38–§0.48: D-3 (fee de Kalshi sin verificar), sin modelo limpio `ALLOWED`, sin medición de calibración válida, datos etiquetados insuficientes (umbral n ≥ 30 por bucket intacto) y fugas pendientes en MLB y backtesting.
- **No se autoriza iniciar el siguiente tramo.**

---

## 0.50 CIERRE FORMAL DEL PR #17: validador del registro v2 `package_models` (PR-3) (2026-11-22)

Registra el cierre Git del PR #17 (PR-3 de la serie de almacenamiento de artefactos). §0.38–§0.49 se conservan sin modificar. Este PR añade un validador y una selección aislados **que no están conectados a producción**; **no modifica el registro de producción, el lector heredado ni los cargadores, no promueve, no entrena y no desbloquea el entrenamiento ni el Tramo 5A**. Un `ALLOWED` v2 bien formado no activa ningún modelo.

### PR y merge

- **PR #17**: "feat: add registry v2 package_models validation" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/17
- **Estado según la API**: `state: closed`, `merged: true`, `merged_by`: `jhonsongilky1974`. Creado el 2026-11-22T21:01:04Z (2026-11-22 16:01:04 -0500) y fusionado el 2026-11-22T21:03:57Z (2026-11-22 16:03:57 -0500). 1 commit, 2 archivos cambiados, +836 −0, 0 comentarios de conversación y de código y 0 check-runs.
- **Merge commit** (merge real de 2 padres, **sin squash ni rebase**): `9b27d7871abf9f1f1c0ee41c07aa1c6d37256274` ("Merge pull request #17 from jhonsongilky1974/feat/registry-v2-validation", 2026-11-22 16:03:56 -0500). **Primer padre** `d1c2f2949475ca076c1eb26eea11d6fb64b031f5` (tip anterior de `main`, cierre §0.49) y **segundo padre/head** `75b9b672ff385d41be0c1acd53d903f83720879c`.
- **Commit revisado** (ancestro de `main`): `75b9b672ff385d41be0c1acd53d903f83720879c`, "feat: add registry v2 package_models validation" (2026-11-22 15:52:41 -0500).
- **Alcance del merge**: frente a su primer padre **solo añade** `src/models/model_registry_v2.py` (230 líneas) y `tests/unit/test_model_registry_v2.py` (606 líneas): **+836 −0**, ambos archivos nuevos. Su árbol (`67ef11ececf44ce0770f584794b842f5a1d1071c`) es idéntico al del commit revisado: el merge no añade cambios propios. `config/`, `src/` (salvo el módulo nuevo), `tests/` (salvo la prueba nueva), `scripts/`, `data/` y `governance/` no cambian.
- **Cierre local verificado**: `git fetch origin` y `git merge --ff-only origin/main` (fast-forward `d1c2f29..9b27d78`); `main`, `origin/main` y el remoto real idénticos en `9b27d7871abf9f1f1c0ee41c07aa1c6d37256274`; ahead/behind 0/0; working tree limpio y sin stashes (verificación posterior al merge y anterior a preparar este cierre documental).
- **GitHub no registró check-runs ni estados automáticos para el commit revisado** `75b9b672…` (0 check-runs y 0 estados). **"0 checks" no equivale a checks aprobados**: ningún check automático registrado respaldó el merge.

### Alcance

- **Analizador** (`parse_package_registry`): analiza la lista opcional `package_models` del objeto JSON de nivel superior ya decodificado, sin E/S. Clave ausente o lista vacía: registro v2 vacío. Cada entrada lleva exactamente `model_version`, `status`, `reason`, `package_manifest_key` y `role` (`base` o `calibrator`); `base_model_version` es obligatorio en un calibrador y está prohibido en un modelo base. `status` solo admite `ALLOWED`, `INVALID` y `REJECTED_CANDIDATE`, enumerados explícitamente (sin recorrer el enum heredado). `reason` es texto no vacío ni solo espacios, de hasta 500 caracteres y sin caracteres de control. `model_version` es único dentro de la lista y frente a `models`; un calibrador no puede referenciarse a sí mismo. No resuelve ni comprueba la existencia o el estado del modelo base, y no rechaza dos versiones por compartir `package_manifest_key`.
- **Selección** (`select_base`, `select_calibrator`): como máximo un modelo base `ALLOWED` en total y un calibrador `ALLOWED` por versión de modelo base (alcance actual de tenis). El resultado distingue `SELECTED`, `NO_CANDIDATE` y `AMBIGUOUS`; los dos últimos devuelven `entry=None`.
- **Dos reglas separadas.** (1) **Una entrada inválida rechaza toda la lista `package_models`** con `PackageRegistryError`, sin descartar entradas sueltas ni devolver resultados parciales. (2) **Varios candidatos `ALLOWED` bien formados dejan sin modelo solo al grupo afectado**: es un resultado de la selección, no un error de formato, y no altera a los demás grupos.
- **Intactos**: `config/model_registry.json`, el lector heredado (`load_model_registry`, que sigue ignorando `package_models`, ahora con pruebas que lo fijan), los cargadores de tenis y MLB, las guardas existentes y los entrenadores.
- **No conectado**: ningún módulo de `src/`, `scripts/` ni `config/` importa o menciona `model_registry_v2`. El módulo no lee archivos ni el almacén y no importa el verificador de paquetes.

### Validación (anterior a la fusión)

- **279 pruebas de PR-3 aprobadas** (`tests/unit/test_model_registry_v2.py`), ejecutadas sobre los dos archivos tal como quedaron en el commit revisado.
- **Suite completa: 3246 aprobadas y 14 omitidas**, también antes de la fusión, sobre el árbol de la rama. La base previa sobre `main` (`d1c2f29`) era 2967 aprobadas y 14 omitidas: la diferencia son las 279 pruebas nuevas, sin fallos ni omisiones nuevas.
- **El árbol fusionado es idéntico al revisado** (`67ef11ec…`), así que esas ejecuciones corresponden al contenido que hay hoy en `main`. **La suite no se repitió sobre `main` después de la fusión.**
- Control de calidad previo: 18 de 19 mutaciones del módulo fueron detectadas por las pruebas; la restante (quitar `re.ASCII` de la expresión de versión) es equivalente, porque el patrón usa rangos ASCII explícitos.

### Pendientes de D8 (no se deciden con este PR)

- **Retiro de un modelo sano**: cómo retirar un modelo no defectuoso antes de sustituirlo (se necesita antes de la primera promoción real que sustituya a otro).
- **Agrupación de otros deportes**: a qué grupo pertenecen los modelos de otros deportes en la selección v2 (la regla implementada se limita a tenis).
- **Requisitos de la referencia del calibrador**: si `base_model_version` debe apuntar a una entrada v2 del propio registro y en qué estado. El validador no lo comprueba.

Siguen visibles en la fila «D8 (pendientes)» de §4 de `ARTIFACT_STORAGE_DECISION.md`.

### Referencias históricas desactualizadas

§0.49 se conserva sin modificar y algunas de sus frases quedan históricas: «PR-3 aún no se ha iniciado» y «El analizador v2 y su prueba de compatibilidad con el lector heredado son trabajo de PR-3, que no se ha iniciado» (PR-3 está fusionado); «no existe ninguna mención de `package_models` en `src/`, `tests/`, `scripts/` ni `config/`» (existe en el módulo y en la prueba nuevos); «aún sin prueba que lo fije: PR-3 debe añadirla» (la prueba existe); y «La rama `docs/registry-v2-decisions` aún existe en local y en `origin`» (ya fue eliminada en ambos lados). Este cierre es la referencia vigente de esos puntos.

### Estado operativo

- **El registro de producción no cambió**: `config/model_registry.json`, SHA-256 `a1662c882a81a94cf4d5189a71d71a86e50d6d2fce2919ad6367a47484f46ec9` (prefijo `a1662c88`), idéntico al de §0.47, §0.48 y §0.49; sin `package_models`.
- **La rama `feat/registry-v2-validation` aún existe en local y en `origin`** (ambas en `75b9b672ff385d41be0c1acd53d903f83720879c`), totalmente integrada; su eliminación requiere una autorización separada y no se ha realizado.
- **PR-4 aún no se ha iniciado**, ni PR-1b (sigue dependiendo de D11) ni PR-5 en adelante. Decisiones pendientes: D1 (parcial), los tres pendientes de D8, D9 (remoto), D10, D11, D13, D14 (necesaria antes de PR-4), D15 (necesaria antes de PR-7), D19, D21, D22 y D23. Cada PR requiere autorización explícita y una auditoría previa de solo lectura.
- **El entrenamiento y el Tramo 5A permanecen BLOQUEADOS, y el PR #17 no cambia esa condición.** El entrenamiento sigue bloqueado hasta que exista almacenamiento duradero y verificable (D1 y D11 pendientes), un mecanismo auditado de carga segura integrado en los flujos y una decisión explícita separada. El Tramo 5A sigue bloqueado por los motivos de §0.38–§0.49: D-3 (fee de Kalshi sin verificar), sin modelo limpio `ALLOWED`, sin medición de calibración válida, datos etiquetados insuficientes (umbral n ≥ 30 por bucket intacto) y fugas pendientes en MLB y backtesting.
- **No se autoriza iniciar el siguiente tramo.**

---

## 0.51 CIERRE FORMAL DEL PR #18: decisión D14, migración de artefactos solo hacia adelante (2026-11-22)

Registra el cierre Git del PR #18, un cambio **solo documental** sobre `ARTIFACT_STORAGE_DECISION.md`. §0.38–§0.50 se conservan sin modificar. Este PR **no añade código, pruebas, configuración ni artefactos, no inicia PR-4, no modifica el registro de producción, no entrena, no promueve y no desbloquea el entrenamiento ni el Tramo 5A**.

### PR y merge

- **PR #18**: "docs: decide forward-only model artifact migration" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/18
- **Estado según la API**: `state: closed`, `merged: true`, `merged_by`: `jhonsongilky1974`. Creado el 2026-11-22T21:34:31Z (2026-11-22 16:34:31 -0500) y fusionado el 2026-11-22T21:35:25Z (2026-11-22 16:35:25 -0500). 1 commit, 1 archivo cambiado, +6 −4, 0 comentarios de conversación y de código y 0 check-runs.
- **Merge commit** (merge real de 2 padres, **sin squash ni rebase**): `0f596b9abf7bb27cfe3d6d70f32c9c31f96e9527` ("Merge pull request #18 from jhonsongilky1974/docs/d14-migration-decision", 2026-11-22 16:35:25 -0500). **Primer padre** `a4e8e2c86a1de2b023cc665c1ea101951bbfda0e` (tip anterior de `main`, cierre §0.50) y **segundo padre/head** `e3af95d51a7cafa2cbcb39a8659ebe11bd186a57`.
- **Commit revisado** (ancestro de `main`): `e3af95d51a7cafa2cbcb39a8659ebe11bd186a57`, "docs: decide forward-only model artifact migration" (2026-11-22 16:28:34 -0500).
- **Alcance del merge**: frente a su primer padre cambia únicamente `ARTIFACT_STORAGE_DECISION.md` (**+6 −4**). Su árbol (`e88a3162c911edd7912053cce1ac1b28b7a91ccc`) y el blob del documento (`9cbb9c5252f5fdb778a6fd110ba1eb20ca28eaed`) son idénticos a los del commit revisado: el merge no añade cambios propios. `CONTINUITY.md`, `src/`, `tests/`, `config/`, `data/`, `scripts/` y `governance/` no cambian.
- **Cierre local verificado**: `git fetch origin` y `git merge --ff-only origin/main` (fast-forward `a4e8e2c..0f596b9`); `main`, `origin/main` y el remoto real idénticos en `0f596b9abf7bb27cfe3d6d70f32c9c31f96e9527`; ahead/behind 0/0; working tree limpio y sin stashes (verificación posterior al merge y anterior a preparar este cierre documental).
- **GitHub no registró check-runs ni estados automáticos para el commit revisado** `e3af95d…` (0 check-runs y 0 estados). **"0 checks" no equivale a checks aprobados**: ningún check automático registrado respaldó el merge.

### Decisión registrada (aprobada por el propietario)

D14 pasa a la tabla de §2 de `ARTIFACT_STORAGE_DECISION.md` con fecha 2026-11-22 (opción A, migración solo hacia adelante) y sale de la tabla de §4.

- **Sin conversión ni deserialización.** No se convierten ni se deserializan artefactos heredados como parte de la migración, y los cargadores seguros no recurren a ellos. Los dos artefactos existentes son `INVALID` y siguen solo como evidencia.
- **PR-4.** Añade cargadores seguros de tenis (modelo base y calibrador) desde el almacén, **sin conectarlos a producción**. Devuelven el modelo y los metadatos verificados, sin adaptar la interfaz de inferencia.
- **Cargadores heredados.** Quedan intactos en PR-4. Su retiro, el cableado de los cargadores nuevos y el tratamiento de MLB quedan para D22.
- **Fallos esperados.** Los fallos esperados de configuración, selección, lectura, validación o concordancia con el registro devuelven «sin modelo» y dejan un motivo en el log, **sin recurrir al formato heredado** (sin fallback entre formatos). No se capturan indiscriminadamente los errores inesperados de programación.

### Pendientes que D14 no decide

- **D22 sigue pendiente**: cuándo se cablean los cargadores nuevos a producción, cuándo se retiran los heredados de tenis y qué se hace con el cargador MLB sin guardián.
- **Metadatos de inferencia (esquema v2, sin ID)**: la inferencia de tenis consume `feature_set_version` y `round_categories`, y los metadatos v1 no los representan (`ARTIFACT_PACKAGE_SPEC.md` §4, aplazados a `schema_version` 2). **Su representación debe definirse antes de que PR-7 publique modelos nuevos**; PR-4 no los inventa ni los deduce. **D14 no aprueba un esquema v2.** Sigue como fila propia en §4 y como requisito aparte en §9 de `ARTIFACT_STORAGE_DECISION.md`.
- **Requisitos previos de PR-7 ya existentes**: decidir D11, D15 y D1 (sin cambios). D11 no bloquea PR-4.
- Siguen también los tres pendientes de D8 (§0.50).

### Límites y fuera de alcance

- **No se modificó ningún código ni prueba**: no se tocaron los cargadores, los entrenadores, el registro ni el formato seguro. Los cargadores nuevos son trabajo de PR-4, que no se ha iniciado.
- **No se modificó `config/model_registry.json`**. Aprobar D14 no promueve, no activa ni hace activable ningún modelo.
- No se ejecutaron pruebas para este PR: es solo documental y ninguna prueba abre `ARTIFACT_STORAGE_DECISION.md` (una prueba lo menciona solo en un docstring).

### Referencias históricas desactualizadas

§0.50 se conserva sin modificar y algunas de sus frases quedan históricas: la lista de decisiones pendientes que incluye «D14 (necesaria antes de PR-4)» (D14 está decidida); y «La rama `feat/registry-v2-validation` aún existe en local y en `origin`» (ya fue eliminada en ambos lados tras ese cierre). Su afirmación de que PR-4 no se ha iniciado sigue siendo cierta. Este cierre es la referencia vigente de esos puntos.

### Estado operativo

- **El registro de producción no cambió**: `config/model_registry.json`, SHA-256 `a1662c882a81a94cf4d5189a71d71a86e50d6d2fce2919ad6367a47484f46ec9` (prefijo `a1662c88`), idéntico al de §0.47 a §0.50; sin `package_models`.
- **La rama `docs/d14-migration-decision` aún existe en local y en `origin`** (ambas en `e3af95d51a7cafa2cbcb39a8659ebe11bd186a57`), totalmente integrada; su eliminación requiere una autorización separada y no se ha realizado.
- **PR-4 aún no se ha iniciado**, ni PR-1b (sigue dependiendo de D11) ni PR-5 en adelante. Decisiones pendientes: D1 (parcial), los tres pendientes de D8, D9 (remoto), D10, D11, D13, D15 (necesaria antes de PR-7), D19, D21, D22 y D23, además de la definición de los metadatos de inferencia. Cada PR requiere autorización explícita y una auditoría previa de solo lectura.
- **El entrenamiento y el Tramo 5A permanecen BLOQUEADOS, y el PR #18 no cambia esa condición.** El entrenamiento sigue bloqueado hasta que exista almacenamiento duradero y verificable (D1 y D11 pendientes), un mecanismo auditado de carga segura integrado en los flujos y una decisión explícita separada. El Tramo 5A sigue bloqueado por los motivos de §0.38–§0.50: D-3 (fee de Kalshi sin verificar), sin modelo limpio `ALLOWED`, sin medición de calibración válida, datos etiquetados insuficientes (umbral n ≥ 30 por bucket intacto) y fugas pendientes en MLB y backtesting.
- **No se autoriza iniciar el siguiente tramo.**

---

## 0.52 CIERRE FORMAL DEL PR #19: cargadores seguros de tenis desde el almacén de paquetes (PR-4) (2026-11-22)

Registra el cierre Git del PR #19 (PR-4 de la serie de almacenamiento de artefactos). §0.38–§0.51 se conservan sin modificar. Este PR añade cargadores seguros **que no están conectados a producción**; **no modifica el registro de producción ni los cargadores heredados, no adapta la inferencia, no promueve, no entrena y no desbloquea el entrenamiento ni el Tramo 5A**.

### PR y merge

- **PR #19**: "feat: add safe tennis model package loaders" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/19
- **Estado según la API**: `state: closed`, `merged: true`, `merged_by`: `jhonsongilky1974`. Creado el 2026-11-22T23:00:22Z (2026-11-22 18:00:22 -0500) y fusionado el 2026-11-22T23:01:52Z (**22 de noviembre de 2026, 18:01:52 ET**, -0500). 1 commit, 7 archivos cambiados, +919 −3, 0 comentarios de conversación y de código y 0 check-runs.
- **Merge commit** (merge real de 2 padres, **sin squash ni rebase**): `375d42bb0ed5dc22319dfb847120cb5f5ee2ffae` ("Merge pull request #19 from jhonsongilky1974/feat/tennis-safe-package-loaders", 2026-11-22 18:01:52 -0500). **Primer padre** `0186a7270f68f808ea39177f457cdc745d99c9f8` (tip anterior de `main`, cierre §0.51) y **segundo padre/head** `2d190f5bf078fe94f5bf170c4acef28e00b19bf3`.
- **Commit revisado** (ancestro de `main`): `2d190f5bf078fe94f5bf170c4acef28e00b19bf3`, "feat: add safe tennis model package loaders" (2026-11-22 17:55:14 -0500).
- **Alcance del merge**: frente a su primer padre incorpora **7 archivos (+919 −3)**: tres nuevos (`src/models/package_loaders.py`, 160 líneas; `tests/unit/package_loader_factories.py`, 111; `tests/unit/test_package_loaders.py`, 640) y cuatro guardas existentes (`tests/unit/test_artifact_package.py`, `tests/unit/test_local_filesystem_store.py`, `tests/unit/test_model_registry_v2.py` y `tests/unit/test_safe_artifact_format.py`), modificadas solo para exceptuar la ruta exacta del módulo nuevo. Su árbol (`13b5d343b24b24ccbd7fabd25141996dd0c45a90`) **coincide con el del commit revisado**: el merge no añade cambios propios. `config/`, `scripts/`, `data/`, `governance/`, los cargadores heredados y el resto de `src/` no cambian.
- **Cierre local verificado**: `git fetch origin` y `git merge --ff-only origin/main` (fast-forward `0186a72..375d42b`); `main`, `origin/main` y el remoto real idénticos en `375d42bb0ed5dc22319dfb847120cb5f5ee2ffae`; ahead/behind 0/0; working tree limpio y sin stashes (verificación posterior al merge y anterior a preparar este cierre documental).
- **GitHub no registró check-runs ni estados automáticos para el commit revisado** `2d190f5…` (0 check-runs y 0 estados). **"0 checks" no equivale a checks aprobados**: ningún check automático registrado respaldó el merge.

### Alcance

- **Cargadores** (`load_base`, `load_calibrator`): reciben el registro v2 **ya analizado** (`PackageRegistry`) y un lector **ya construido**, y devuelven el `VerifiedPackage` de la verificación de paquetes (modelo y metadatos verificados, tal cual: sin adaptar la interfaz de inferencia ni añadir campos) o `None` («sin modelo»). El modelo base se elige con `select_base`; el calibrador, con `select_calibrator` por la versión de la base que recibe.
- **El calibrador debe corresponder a la base.** Recibe un paquete base previamente verificado y exige que `base_model_ref` de sus metadatos coincida con él **en versión y en clave del manifiesto**. Un paquete base con la misma versión pero distinta clave se rechaza. **No se exige que la base figure en el registro v2 ni se le atribuye un estado**: ese punto de D8 sigue pendiente.
- **Fallos esperados → «sin modelo».** Selección vacía o ambigua, configuración, lectura, validación y discordancia de rol, versión o referencia con el registro devuelven `None` y dejan **un solo motivo** en el log, sin rutas ni contenido del paquete. Solo se captura una **lista cerrada** de excepciones (`ArtifactNotFoundError`, `ArtifactIntegrityError`, `StoreConfigurationError`, `ArtifactPackageError`); los errores inesperados y de uso se propagan. **No hay fallback al formato heredado.**
- **Ayudante explícito** (`open_store_reader_from_environment`): único punto que consulta `PME_ARTIFACT_STORE_ROOT`; devuelve una vista de solo lectura o `None` con motivo. Importar el módulo y llamar a los cargadores con un lector inyectado no consulta el entorno ni abre otro almacén.
- **Intactos**: `config/model_registry.json`, los cargadores heredados (tenis y MLB), el registro v2 (`model_registry_v2.py`), el verificador de paquetes y el almacén. Ningún otro archivo de `src/`, `scripts/` ni `config/` importa o menciona `package_loaders`.

### Validación (anterior a la fusión)

- **65 pruebas nuevas** (`tests/unit/test_package_loaders.py`), con paquetes sintéticos en un almacén temporal.
- **Suite completa: 3311 aprobadas y 14 omitidas**, antes del commit, sobre los archivos tal como quedaron en el commit revisado. La base previa sobre `main` (`0186a72`) era 3246 aprobadas y 14 omitidas: la diferencia son las 65 pruebas nuevas, sin fallos ni omisiones nuevas.
- **El árbol fusionado es idéntico al revisado** (`13b5d343…`), así que esas ejecuciones corresponden al contenido que hay hoy en `main`. **La suite no se repitió sobre `main` después de la fusión.**
- Control de calidad previo: en la primera pasada se probaron 22 mutaciones y 4 sobrevivieron. Se simplificó una comprobación redundante y se reforzaron tres pruebas. Las cuatro guardas siguen detectando a cualquier otro archivo que mencione los módulos vetados.

### Fuera de este PR

- **D22 sigue pendiente**: cuándo se cablean los cargadores nuevos a producción, cuándo se retiran los heredados de tenis y qué se hace con el cargador MLB sin guardián. **MLB queda fuera.**
- **Los tres pendientes de D8** (retiro de un modelo sano, agrupación de otros deportes y requisitos de la referencia del calibrador) siguen sin decidir; el cargador no comprueba que la base sea una entrada v2 ni su estado.
- **Esquema v2 de metadatos**: la representación de los metadatos de inferencia (`feature_set_version`, `round_categories` y los demás) sigue pendiente y debe definirse antes de que PR-7 publique modelos nuevos; PR-4 no los inventa ni los deduce.

### Referencias históricas desactualizadas

§0.51 se conserva sin modificar y algunas de sus frases quedan históricas: «PR-4 aún no se ha iniciado» y «Los cargadores nuevos son trabajo de PR-4, que no se ha iniciado» (PR-4 está fusionado; PR-1b y PR-5 en adelante siguen sin iniciar); y «La rama `docs/d14-migration-decision` aún existe en local y en `origin`» (ya fue eliminada en ambos lados). Este cierre es la referencia vigente de esos puntos.

### Estado operativo

- **El registro de producción no cambió**: `config/model_registry.json`, SHA-256 `a1662c882a81a94cf4d5189a71d71a86e50d6d2fce2919ad6367a47484f46ec9` (prefijo `a1662c88`), idéntico al de §0.47 a §0.51; sin `package_models`.
- **La rama `feat/tennis-safe-package-loaders` aún existe en local y en `origin`** (ambas en `2d190f5bf078fe94f5bf170c4acef28e00b19bf3`), totalmente integrada; su eliminación requiere una autorización separada y no se ha realizado.
- **PR-1b (sigue dependiendo de D11) y PR-5 en adelante no se han iniciado.** Decisiones pendientes: D1 (parcial), los tres pendientes de D8, D9 (remoto), D10, D11, D13, D15 (necesaria antes de PR-7), D19, D21, D22 y D23, además de la definición de los metadatos de inferencia. Cada PR requiere autorización explícita y una auditoría previa de solo lectura.
- **El entrenamiento y el Tramo 5A permanecen BLOQUEADOS, y el PR #19 no cambia esa condición.** El entrenamiento sigue bloqueado hasta que exista almacenamiento duradero y verificable (D1 y D11 pendientes), un mecanismo auditado de carga segura integrado en los flujos y una decisión explícita separada. El Tramo 5A sigue bloqueado por los motivos de §0.38–§0.51: D-3 (fee de Kalshi sin verificar), sin modelo limpio `ALLOWED`, sin medición de calibración válida, datos etiquetados insuficientes (umbral n ≥ 30 por bucket intacto) y fugas pendientes en MLB y backtesting.
- **No se autoriza iniciar el siguiente tramo.**

---

## 0.53 CIERRE FORMAL DEL PR #20: alcance documental de PR-5, resolución de manifiestos de instantánea desde el almacén (2026-11-24)

Registra el cierre Git del PR #20, un cambio **solo documental** sobre `ARTIFACT_PACKAGE_SPEC.md` y `ARTIFACT_STORAGE_DECISION.md`. §0.38–§0.52 se conservan sin modificar. Este PR **fija por escrito el alcance de PR-5; no añade código, pruebas, configuración ni artefactos, no inicia la implementación de PR-5, no autoriza registrar ningún `SNAPSHOT_FROZEN` real, no modifica el registro de producción, no entrena y no desbloquea el entrenamiento ni el Tramo 5A**.

### PR y merge

- **PR #20**: "docs: clarify PR-5 snapshot manifest scope" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/20
- **Estado según la API**: `state: closed`, `merged: true`, `merged_by`: `jhonsongilky1974`. Creado el 2026-11-25T02:31:21Z (2026-11-24 21:31:21 -0500) y fusionado el 2026-11-25T02:34:31Z (**24 de noviembre de 2026, 21:34:31 ET**, -0500; 25 de noviembre, 02:34:31 UTC). 1 commit, 2 archivos cambiados, +44 −4, 0 comentarios de conversación y de código y 0 check-runs.
- **Merge commit** (merge real de 2 padres, **sin squash ni rebase**): `95432e42f6430feff5bd0eb54d7c18079eefe494` ("Merge pull request #20 from jhonsongilky1974/docs/pr-5-snapshot-scope", 2026-11-24 21:34:31 -0500). **Primer padre** `5cf889743a801377aa2131e9acd0bf747aba8b5c` (tip anterior de `main`, cierre §0.52) y **segundo padre/head** `be7a5c32c7625906c34fb91b3b530aa3e074b688`.
- **Commit revisado** (ancestro de `main`): `be7a5c32c7625906c34fb91b3b530aa3e074b688`, "docs: clarify PR-5 snapshot manifest scope" (2026-11-24 21:26:46 -0500).
- **Alcance del merge**: frente a su primer padre cambia **únicamente** `ARTIFACT_PACKAGE_SPEC.md` y `ARTIFACT_STORAGE_DECISION.md` (**+44 −4**). Su árbol (`3ff721ebec67faf7ad3e1d76f564b4c1f875a0ee`) **coincide con el del commit revisado**: el merge no añade cambios propios. **La fila de PR-6 y el registro de producción quedaron intactos**; `CONTINUITY.md`, `src/`, `tests/`, `scripts/`, `config/`, `data/` y `governance/` no cambian.
- **Cierre local verificado**: `git fetch origin` y `git merge --ff-only origin/main` (fast-forward `5cf8897..95432e4`); `main`, `origin/main` y el remoto real idénticos en `95432e42f6430feff5bd0eb54d7c18079eefe494`; ahead/behind 0/0; working tree limpio y sin stashes (verificación posterior al merge y anterior a preparar este cierre documental).
- **GitHub no registró check-runs ni estados automáticos para el commit revisado** `be7a5c3…` (0 check-runs y 0 estados). **"0 checks" no equivale a checks aprobados**: ningún check automático registrado respaldó el merge.

### Alcance documentado de PR-5

Queda escrito en `ARTIFACT_STORAGE_DECISION.md` §8 (fila de PR-5) y §8.1, y en `ARTIFACT_PACKAGE_SPEC.md` §8.

- **PR-5 queda limitado a resolver manifiestos de instantánea desde el almacén**, en el libro de calibración y en el evaluador, mediante una abstracción de resolución y **conservando el comportamiento heredado por ruta**.
- **Una sola referencia.** `SNAPSHOT_FROZEN` admite exactamente uno de `manifest_path` o `manifest_key`, sin recurrir al otro modo si la resolución falla. En el modo por clave, `manifest_sha256` es obligatorio e igual a `manifest_key`.
- **Blob por clave.** Los bytes deben coincidir byte por byte con `manifest_bytes()` del manifiesto validado; límite de 262 144 bytes inclusive, comprobado antes de analizar; se rechazan claves JSON duplicadas, `NaN` e `Infinity`, solo en ese modo.
- **Fallo por falta de acceso al almacén.** Si el libro contiene manifiestos referenciados por clave y no hay acceso al almacén, la verificación completa falla e identifica los manifiestos sin verificar. Es un fallo distinto de una cadena de hashes rota y de un blob ausente, corrupto o inválido; solo afirma que la cadena o el prefijo se verificaron si esas comprobaciones se ejecutaron y pasaron.
- **Se conserva** que el evaluador no importa `package_loaders`, `BASE_TRAINED` y `CALIBRATOR_TRAINED` con sus comprobaciones actuales (sidecar y artefacto heredados), y que `ELEGIBLE` sigue bloqueado por `SafeLoadRequiredError`.

### Comprobaciones aplazadas

La validación de `dataset_manifest_ref` desde un paquete y las demás comprobaciones enumeradas en `ARTIFACT_PACKAGE_SPEC.md` §8 **siguen aplazadas**, sin trabajo concreto asignado ni fecha: paquetes de base y calibrador por el libro, métricas, `trained_at`, `git_commit` y estado en el registro. PR-5 sí valida el contenido del manifiesto al resolverlo desde el libro; lo aplazado es comprobarlo a partir del `dataset_manifest_ref` de un paquete. La spec explica la dependencia de cada una por separado, y **solo la de métricas requiere el esquema v2 de metadatos**. La construcción y publicación del manifiesto conserva su alcance en PR-6.

### Límites y fuera de alcance

- **Esta fusión solo fija el alcance documental.** No inicia la implementación de PR-5, que sigue requiriendo autorización explícita y una auditoría previa de solo lectura.
- **No autoriza registrar ningún `SNAPSHOT_FROZEN` real.** Las reglas vigentes y los requisitos propuestos para un registro real (no aprobados) figuran en `ARTIFACT_STORAGE_DECISION.md` §8.1.
- **No se ejecutó la suite para este cambio documental:** no toca código, pruebas ni configuración. La última ejecución completa de referencia es la de §0.52 (3311 aprobadas y 14 omitidas), sobre un código idéntico al actual.

### Referencias históricas desactualizadas

§0.52 se conserva sin modificar y una de sus frases queda histórica: «La rama `feat/tennis-safe-package-loaders` aún existe en local y en `origin`» (ya fue eliminada en ambos lados tras ese cierre). Su afirmación de que PR-5 no se ha iniciado sigue siendo cierta. Este cierre es la referencia vigente de ese punto.

### Estado operativo

- **El registro de producción no cambió**: `config/model_registry.json`, SHA-256 `a1662c882a81a94cf4d5189a71d71a86e50d6d2fce2919ad6367a47484f46ec9` (prefijo `a1662c88`), idéntico al de §0.47 a §0.52; sin `package_models`.
- **La rama `docs/pr-5-snapshot-scope` aún existe en local y en `origin`** (ambas en `be7a5c32c7625906c34fb91b3b530aa3e074b688`), totalmente integrada; su eliminación requiere una autorización separada y no se ha realizado.
- **PR-5 (implementación), PR-1b (sigue dependiendo de D11) y PR-6 en adelante no se han iniciado.** Decisiones pendientes: D1 (parcial), los tres pendientes de D8, D9 (remoto), D10, D11, D13, D15 (necesaria antes de PR-7), D19, D21, D22 y D23, además de la definición de los metadatos de inferencia. Cada PR requiere autorización explícita y una auditoría previa de solo lectura.
- **El entrenamiento y el Tramo 5A permanecen BLOQUEADOS, y el PR #20 no cambia esa condición.** El entrenamiento sigue bloqueado hasta que exista almacenamiento duradero y verificable (D1 y D11 pendientes), un mecanismo auditado de carga segura integrado en los flujos y una decisión explícita separada. El Tramo 5A sigue bloqueado por los motivos de §0.38–§0.52: D-3 (fee de Kalshi sin verificar), sin modelo limpio `ALLOWED`, sin medición de calibración válida, datos etiquetados insuficientes (umbral n ≥ 30 por bucket intacto) y fugas pendientes en MLB y backtesting.
- **No se autoriza iniciar el siguiente tramo.**

---

## 0.54 CIERRE FORMAL DEL PR #21: resolución de manifiestos de instantánea por clave desde el almacén (PR-5) (2026-11-29)

Registra el cierre Git del PR #21, la implementación de PR-5. §0.38–§0.53 se conservan sin modificar.

### PR y merge

- **PR #21**: "feat: resolve calibration snapshot manifests from storage" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/21
- **Fusionado en `main` el 29 de noviembre de 2026 a las 13:09:31 UTC según GitHub.**
- **Merge commit**: `3cb417ca1dc5bb7045475e7f2a3d05184836cb6a`. **Primer padre** `d0914ce8efdf6d64e24fe2df312a1a6d4bea2fdf` y **segundo padre** `e31d88d0fb8aba63b1eae6aad82f46d37d3f211a`.
- **Alcance del merge**: frente a su primer padre cambian **únicamente** los seis archivos revisados (**+1205 −27**): `governance/calibration/README.md`, `scripts/evaluate_tennis_calibrator.py`, `src/evaluation/calibration_governance.py`, `src/evaluation/snapshot_resolution.py`, `tests/unit/test_local_filesystem_store.py` y `tests/unit/test_snapshot_resolution.py`. El árbol de la fusión **coincide con el del segundo padre**.
- **Cierre local verificado**: `main` local avanzó por fast-forward hasta el merge commit y quedó en 0/0 frente a `origin/main`.

### Qué permite PR-5

- **Resolver manifiestos de instantánea por clave desde el almacén**, conservando la lectura por ruta.
- **El modo por clave comprueba el tamaño, el SHA-256 y el formato canónico** del manifiesto.
- **Si falta acceso al almacén**, informa que el manifiesto quedó **sin verificar** y devuelve el **código 3**.
- **`register` no escribe en el libro si falla la resolución.**
- **`evaluate` rechaza un manifiesto distinto devuelto bajo la misma clave en la segunda lectura.**

### Validación

Son dos ejecuciones distintas, sobre estados distintos de las pruebas:

- **Archivo final `tests/unit/test_snapshot_resolution.py`: 81 pruebas aprobadas.**
- **Suite completa, anterior al último ajuste de pruebas: 3380 aprobadas y 20 omitidas.** **No se repitió** tras ese ajuste ni durante la sincronización de `main`.

### Referencias históricas desactualizadas

§0.53 se conserva intacta, pero sus afirmaciones de que **PR-5 no se había iniciado** y de que **`docs/pr-5-snapshot-scope` aún existía** quedaron desactualizadas: PR-5 se fusionó mediante el PR #21 y la rama documental se eliminó en local y en `origin`.

### Estado operativo

- **`governance/calibration/ledger.jsonl` sigue sin existir** y el registro de producción conserva el prefijo `a1662c88`.
- **La fusión no autoriza registrar un `SNAPSHOT_FROZEN` real.**
- **`ELEGIBLE`, el entrenamiento y el Tramo 5A siguen BLOQUEADOS.**
- **La rama `feat/pr-5-snapshot-resolution` aún existe en local y en `origin`.**

---

## 0.55 CIERRE FORMAL DEL PR #22: decisiones D13 y D19 para PR-6 (2026-11-29)

Registra el cierre Git del PR #22, un cambio **exclusivamente documental**. §0.38–§0.54 se conservan sin modificar.

### PR y merge

- **PR #22**: "docs: record D13 and D19 decisions for PR-6" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/22
- **Fusionado en `main` el 29 de noviembre de 2026 a las 16:42:19 UTC.**
- **Commit de fusión**: `b77164e8033f925b526afbd3e42c835b5a094d6a`. **Commit revisado**: `5643c82f7157924a818ca369ad9ebc95b1fa14fa`.
- **Alcance del merge**: exclusivamente documental, `ARTIFACT_PACKAGE_SPEC.md` (**+1 −1**) y `ARTIFACT_STORAGE_DECISION.md` (**+340 −6**). El árbol de la fusión **coincide con el del commit revisado**.

### Qué queda documentado

- **D13 y D19 quedaron documentadas.**
- **PR-6a** cubre congelar y verificar una copia consistente de SQLite y su acta.
- **PR-6b** cubre el flujo gobernado de tenis y la publicación del manifiesto.

### Validación

- **`tests/unit/test_artifact_package.py`: 509 pruebas aprobadas antes del commit documental.**
- **No se ejecutaron pruebas al sincronizar `main`.**

### Referencias históricas desactualizadas

§0.54 se conserva intacta, pero la rama `feat/pr-5-snapshot-resolution`, que allí figura como existente, **ya fue eliminada en local y en `origin`**.

### Estado operativo

- **La fusión no autoriza implementar PR-6a ni PR-6b.**
- **Tampoco autoriza registrar un `SNAPSHOT_FROZEN` real ni iniciar entrenamiento.**
- **`ELEGIBLE` y el Tramo 5A siguen BLOQUEADOS.**

---

## 0.56 CIERRE FORMAL DEL PR #23: contrato de congelado y verificación de PR-6a (2026-11-29)

Registra el cierre Git del PR #23, un cambio **exclusivamente documental**. §0.38–§0.55 se conservan sin modificar.

### PR y merge

- **PR #23**: "docs: clarify PR-6a freeze and verification contract" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/23
- **Fusionado en `main` el 29 de noviembre de 2026 a las 18:21:08 UTC.**
- **Commit de fusión**: `840372370f2a46247f11db56764a2a044a90f531`. **Commit revisado**: `ac1be4b9c2ce3a776b5a63ba911f6ab0a844939a`.
- **Alcance del merge**: exclusivamente documental, limitado a §8.2 de `ARTIFACT_STORAGE_DECISION.md` (**+113 −31**). El árbol de la fusión **coincide con el del commit revisado**.
- **Cierre local verificado**: `main` local avanzó por fast-forward y quedó en 0/0 frente a `origin/main`.

### Qué precisa el contrato

- **El esquema requerido son 12 objetos.**
- **El origen se lee en solo lectura**, con el efecto permitido sobre `-shm` en WAL.
- **La espera por bloqueos es de 60 segundos por defecto**, sin límite total.
- **El acta** y la **publicación sin sobrescritura** quedan precisadas.
- **Si `freeze` devuelve 4, ese destino no se usa en el flujo gobernado, aunque `verify` devuelva 0.** Se repite en un destino nuevo.

### Validación

- **El diff se revisó y `git diff --check` salió limpio.**
- **No se ejecutaron pruebas del proyecto** para el PR documental ni al sincronizar `main`.

### Estado operativo

- **La fusión no autoriza implementar PR-6a ni PR-6b.**
- **Tampoco autoriza usar datos reales, registrar un `SNAPSHOT_FROZEN` real ni iniciar entrenamiento.**
- **`ELEGIBLE` y el Tramo 5A siguen BLOQUEADOS.**

## 0.57 CIERRE FORMAL DEL PR #24: congelado y verificación de instantáneas SQLite (PR-6a) (2026-11-29)

Registra el cierre Git del PR #24, la implementación de PR-6a. §0.38–§0.56 se conservan sin modificar.

### PR y merge

- **PR #24**: "feat: freeze and verify SQLite training snapshots" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/24
- **Fusionado en `main` el 29 de noviembre de 2026 a las 19:49:39 UTC según GitHub.**
- **Merge commit**: `fa09ba1dccfcfabd5bc667e5a69d1b3b31259864`. **Primer padre** `102084b7082966097b99275b6fcdd8999b1a90a4` y **segundo padre** `3b9da7b43c20b7ff7b276fb284836a94ac0218b9`.
- **Alcance del merge**: frente a su primer padre cambian **únicamente** los cinco archivos revisados (**+3124 −9**): `ARTIFACT_STORAGE_DECISION.md`, `governance/calibration/README.md`, `scripts/freeze_training_db.py`, `src/evaluation/dataset_freeze.py` y `tests/unit/test_dataset_freeze.py`. El árbol de la fusión **coincide con el del segundo padre**.
- **Cierre local verificado**: `main` local avanzó por fast-forward hasta el merge commit y quedó en 0/0 frente a `origin/main`.

### Alcance de PR-6a

- **`scripts/freeze_training_db.py`** ofrece `freeze` y `verify`, con la lógica en `src/evaluation/dataset_freeze.py`, según `ARTIFACT_STORAGE_DECISION.md` §8.2.
- **`freeze` crea una copia completa de una base SQLite** en un destino nuevo fuera del repositorio. Abre el origen en `mode=ro`, comprueba integridad y esquema, y publica la copia y su acta sin sobrescribir.
- **`verify` comprueba la coherencia entre copia y acta** sin escribir en el destino.
- **Códigos de salida**: `freeze` 0, 2 o 4; `verify` 0 o 2.
- **Sin un código 0 de `freeze`, ese destino no se usa en el flujo gobernado, aunque `verify` devuelva 0.**
- **La copia es local y no duradera.**

### Validación

- **Suite completa local sobre `3b9da7b43c20b7ff7b276fb284836a94ac0218b9`**, cuyo árbol es el de la fusión: **3660 aprobadas, 0 fallidas y 20 omitidas**, todas las omitidas de `tests/integration/`.
- **Base real bloqueada, incluidos los subprocesos**: `sandbox-exec` denegando lectura de contenido y escritura en `data/engine.db*` y `data/backups/`, más una guardia sobre `sqlite3.connect` para `data/`.
- **No hubo intentos sobre la base ni sobre un archivo de respaldo.** Hubo dos denegaciones de `git status` al listar el directorio `data/backups/`.
- **Sin checks de CI**: el repositorio no tiene workflows y el commit revisado no mostraba ningún check ni estado.
- **No se repitieron pruebas** al sincronizar `main` ni para este cierre.

### Fuera del alcance

- **PR-6b queda fuera**: no se inició y la fusión no lo autoriza.
- **No se usaron datos reales.** Congelarlos exige una autorización aparte.
- **No se registró ningún `SNAPSHOT_FROZEN` real.**
- **No se inició entrenamiento.** `ELEGIBLE`, el entrenamiento real y el Tramo 5A **siguen BLOQUEADOS**.


## 0.58 CIERRE FORMAL DEL PR #25: entrenamiento gobernado, recibo y publicador del manifiesto (PR-6b) (2026-12-05)

Registra el cierre Git del PR #25, la implementación de PR-6b. §0.38–§0.57 se conservan sin modificar.

### PR y merge

- **PR #25**: "feat: entrenamiento gobernado de tenis, recibo de ejecución y publicador del manifiesto (PR-6b)" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/25
- **Fusionado en `main` el 5 de diciembre de 2026 a las 20:26:13 UTC** (fecha del commit de fusión creado por GitHub).
- **Merge commit**: `6deed8a6ca23297259a1ad5a509928abb84cc3d7`. **Primer padre** `3811274fb92ce28bdf775114b900b2dd1c127087` y **segundo padre** `7deefaab4ffcbba21be38fe74ac6ebe8d8e2d86e`.
- **Alcance del merge**: frente a su primer padre cambian **únicamente** los 16 archivos revisados (**+4373 −19**): 12 nuevos (`scripts/publish_snapshot_manifest.py`; `src/evaluation/{committed_files,readonly_history,snapshot_publisher,training_run_receipt}.py`; `tests/unit/{governed_run_factories,test_committed_files,test_cutoff_verifier,test_governed_scripts,test_readonly_history,test_snapshot_publisher,test_training_run_receipt}.py`) y 4 modificados (`governance/calibration/README.md`, `scripts/train_tennis_calibrator.py`, `scripts/train_tennis_model.py`, `tests/unit/test_local_filesystem_store.py`). El árbol de la fusión (`1d25469583c282c6608de944a005f9ae263f2fa7`) **coincide con el del segundo padre**.
- **Cierre local verificado**: `main` local avanzó por fast-forward hasta el merge commit y `origin/main` apunta a él.

### Alcance de PR-6b

- **`ARTIFACT_STORAGE_DECISION.md` §8.2** es la fuente de verdad; no se modificó.
- **`--db-path`** abre la base solo en lectura (`ReadOnlyHistoryRepository`, `mode=ro`, sin ejecutar el esquema, WAL y auxiliares rechazados). Sin `--db-path` los scripts se comportan como antes; con `--db-path` sin `--governed` no hay recibo y el publicador rechaza esa salida.
- **Modo gobernado** (`--governed`) en `train_tennis_model.py` y `train_tennis_calibrator.py`: verificador de corte (UTC explícito, sin filtrar filas), archivos de gobierno comprometidos en el commit `C` fijado al empezar, directorio de intento con bloqueo, tabla de fallos (códigos 0, 2 y 4; `invalid/<run_id>/`) y **recibo JSON canónico publicado como último efecto**.
- **`scripts/publish_snapshot_manifest.py`**: simulación por omisión; `--publish` escribe en el almacén. Construye el manifiesto solo desde el recibo base y lo reconstruido, y **propone** la carga de `SNAPSHOT_FROZEN` sin registrarla.
- **Límites declarados**: el recibo no está firmado; el corte no certifica `features_json` ni `normalized_record_json`; los archivos comprometidos acreditan un commit local, no su aceptación en `main`; el `git_commit` del recibo puede no estar en `main` aunque las cuatro entradas del intento sí lo estén.

### Orden verificado en C

- **El publicador exige el mismo `C` que el recibo base** (`HEAD == git_commit`) y no requiere `SNAPSHOT_FROZEN` ni `BASE_TRAINED`. El orden es: firmar y comprometer el libro (C) → ejecución base → publicador con `HEAD` aún en C → registrar `SNAPSHOT_FROZEN` y `BASE_TRAINED` y comprometer.
- **Pruebas** (`tests/unit/test_snapshot_publisher.py`): L2 (libro con solo `PREREG_SIGNED`), L4 (la simulación no cambia nada), L5 (`--publish` y luego los pasos 5 y 6 aceptados), L8 (pasos 1 a 10 en un repositorio temporal) y L9 (libro, almacén y `data/` reales intactos).
- **Tras comprometer las entradas 5 y 6**, el publicador rechaza el `HEAD` nuevo; repetirlo exige `git checkout <git_commit del recibo>` en estado detached, que no mueve ramas. Lo ejercita `assert_publisher_still_accepts_the_base` (`tests/unit/test_training_run_receipt.py`). **Ninguna prueba afirma explícitamente** que `main` y el libro de la rama no cambian en ese checkout; se sostiene por construcción.

### Validación

- **Suite completa local sobre `7deefaab4ffcbba21be38fe74ac6ebe8d8e2d86e`**, cuyo árbol es el de la fusión: **3939 aprobadas, 0 fallidas y 20 omitidas**.
- **Base real bloqueada, incluidos los subprocesos**: `sandbox-exec` denegando lectura de contenido, metadatos de archivos y escritura en `data/engine.db*` y `data/backups/` (se permite solo el `stat` del directorio `data/backups`, que `config/settings.py` hace al importar), verificado antes con un señuelo; más la guardia sobre `sqlite3.connect` para `data/`. `git diff --check` limpio.
- **Ninguna denegación sobre `engine.db` ni sobre un archivo de respaldo.** Solo `git` listó `data/backups/` (benigno); las denegaciones de Python correspondieron a un primer intento fallido de recolección con un perfil más estricto.
- **Sin checks de CI**: el repositorio no tiene workflows y el PR mostraba 0 checks. La evidencia es la suite local.
- **No se repitieron pruebas** al sincronizar `main` ni para este cierre.

### Pendiente y fuera del alcance

- **§11 del contrato** es una lista de datos no verificados y no bloquea el PR. Sigue sin observarse que dos entrenamientos en el mismo segundo se sobrescriban (el modo gobernado lo evita por construcción; el no gobernado con `--models-dir` conserva ese riesgo), y D13 no se ha medido con datos reales.
- **Requiere código**: firma o prueba independiente del recibo; comprobar que el `git_commit` del recibo está en `main`; almacenamiento durable (D1 parcial, D11); evaluador que respete corte y recibo (límite 14); deuda D-3 y MLB.
- **Requiere validación o autorización**: congelar la base real, entrenar con datos reales, publicar en el almacén real, firmar el preregistro real y registrar el `SNAPSHOT_FROZEN` real, medir D13.
- **`ELEGIBLE` sigue exigiendo una carga segura aparte.** El entrenamiento real y el Tramo 5A **siguen BLOQUEADOS**; la fusión no los autoriza. **PR-7 no se inició.**
- **No se usaron datos reales**, no se publicó en el almacén real y no se registró ningún `SNAPSHOT_FROZEN` real.

## 0.59 CIERRE FORMAL DEL PR #26: réplica verificada, auditoría por re-hash y restauración del almacén (PR-1b) (2026-12-05)

Registra el cierre Git del PR #26, que implementa el alcance de **PR-1b** del contrato. §0.38–§0.58 se conservan sin modificar.

### PR y merge

- **PR #26**: "feat: réplica verificada, auditoría por re-hash y restauración del almacén (PR-1b)" — https://github.com/jhonsongilky1974/Prediction-Market-Engine/pull/26
- **Fusionado en `main` el 5 de diciembre de 2026 a las 22:17:50 UTC** (fecha del commit de fusión creado por GitHub; GitHub lo muestra como fusionado, base `main`).
- **Merge commit**: `00cac0aeed5ad77bd400e93dba128773104884ab`. **Primer padre** `1ecb21cbd715b0387f446a4eb834c319a956e92d` y **segundo padre** `d55909e776d901cc359b3d16b76c51369089b987`.
- **Alcance del merge**: frente a su primer padre cambian **únicamente** los 5 archivos revisados (**+1168 −0**): 4 nuevos (`ARTIFACT_REPLICA_RUNBOOK.md`, `scripts/replicate_artifacts.py`, `src/storage/replica.py`, `tests/unit/test_artifact_replica.py`) y 1 modificado (`tests/unit/test_local_filesystem_store.py`, una línea que exime `src/storage/replica.py` de la prueba de aislamiento). El árbol de la fusión (`73f03e101dc995d773195bda3c6f0e89c9754128`) **coincide con el del segundo padre**.
- **Cierre local verificado**: `main` local avanzó por fast-forward hasta el merge commit y `origin/main` apunta a él.

### Alcance de PR-1b

- **`ARTIFACT_STORAGE_DECISION.md` §8** es la fuente de verdad (PR-1b: «Réplica verificada del almacén y auditoría por re-hash»; depende de D11, con D18 resuelta); el contrato no se modificó. **PR-7** (entrenadores que publican artefactos B1 y metadatos) **no se implementó**: depende de D11 y D15 y de los puntos de parada de §9.
- **`src/storage/replica.py`**: `replicate` verifica en el origen cada clave antes de escribir y publica **al final** un manifiesto canónico (claves y tamaños, sin marcas de tiempo); `audit` es de solo lectura y devuelve OK, MISSING, CORRUPT, UNAVAILABLE o INVALID por clave; `restore` exige una auditoría recuperable, copia, relee el destino y compara los bytes. Ningún blob existente se sobrescribe (publicación con `os.link`, escritura única).
- **`scripts/replicate_artifacts.py`** (`replicate|audit|restore`, uso manual, `--max-blob-bytes` obligatorio, `restore` con destino explícito; códigos 0, 2 y 4) y **`ARTIFACT_REPLICA_RUNBOOK.md`** (cómo repetir la prueba sintética, opciones A y B para D11).
- **Límites declarados**: `independent_medium_verified` es siempre `False`; el almacén no tiene listado, así que las claves a proteger las aporta quien llama y la **clave del manifiesto debe guardarse fuera de la réplica** (por ejemplo, en Git); `restore` no copia el propio manifiesto al destino; una restauración parcial deja blobs válidos y se informa como incompleta.

### Restauración sintética verificada

- Con almacenes sintéticos en directorios temporales (nunca `data/`): replicar, retirar el origen, auditar y restaurar en un almacén nuevo devuelve los mismos bytes; el ciclo es idempotente y la clave del manifiesto es determinista.
- **Réplica ausente, incompleta o corrupta no es recuperable y no escribe nada**: blob ausente, truncado, con un bit cambiado o con bytes añadidos; manifiesto ausente, corrupto o inválido; blob sustituido por un symlink; sin directorio de blobs; raíz inexistente. El destino queda idéntico, sin archivos ni directorios.
- **Un blob que cambia entre la auditoría y la restauración** (borrado, un bit cambiado, truncado o sustituido por otro blob válido) termina como `ReplicaIncompleteError` (salida 4): la víctima no llega al destino y los blobs escritos coinciden con su clave. Lo garantiza la verificación de hash en cada lectura. Esta comprobación se hizo en la revisión con una sonda sintética; **no hay una prueba comprometida específica** para este caso.
- **Nunca se sobrescribe**: un blob distinto bajo la misma clave en el destino se informa como incompleto y conserva sus bytes e inode; con el blob válido ya presente no se reescribe.

### Validación

- **Suite completa local sobre `d55909e776d901cc359b3d16b76c51369089b987`**, cuyo árbol es el de la fusión: **3979 aprobadas, 0 fallidas y 20 omitidas** (40 pruebas nuevas en `tests/unit/test_artifact_replica.py`), con la base real y `data/backups/` bloqueados, incluidos los subprocesos (mismo procedimiento que en §0.58).
- **Sin checks de CI**: el repositorio no tiene workflows y el PR no mostraba checks. La evidencia es la suite local y la revisión de solo lectura con sondas sintéticas.
- **No se repitieron pruebas** al sincronizar `main` ni para este cierre.

### Pendiente y fuera del alcance

- **D11 sigue abierto**: una restauración sintética prueba el procedimiento y la integridad de los bytes, pero no que el medio de la réplica sea físicamente independiente del equipo. Se cierra solo al verificar una recuperación desde un medio independiente (opción A, volumen externo cifrado en un dispositivo distinto, o B, almacenamiento remoto privado de terceros ligado a D1/D23); la elección del medio es del propietario y no se tomó.
- **PR-7 sigue pendiente** de las decisiones de §9 (D11, D15, D1, obligatoriedad del modo gobernado, circularidad del hash, metadatos de inferencia v2).
- **Requiere código**: prueba comprometida del cambio de un blob entre auditoría y restauración; cálculo de la clausura de claves de un paquete de modelo; retención (D10); deuda D-3 y MLB.
- **`ELEGIBLE` sigue exigiendo una carga segura aparte.** El entrenamiento real y el Tramo 5A **siguen BLOQUEADOS**; la fusión no los autoriza.
- **No se usaron datos reales**, no se publicó en el almacén real y no se tocaron `data/engine.db` ni los respaldos.

---

## 0. CIERRE FORMAL DE FASE 2 (2026-07-26)

**Fase 2 queda declarada oficialmente cerrada.** Los 13 pasos de
`PLAN_PHASE2.md` §12 están completos, testeados (498 tests, 0
regresiones) y committeados. El objetivo definido en `PLAN_PHASE2.md` se
considera cumplido. Documentos formales del cierre:

- `PLAN_PHASE2.md` §18 ("Estado final de implementación — Cierre formal
  de Fase 2") — mapeo paso→commit, verificación de los 13 criterios de
  aceptación de §14 contra el código real, y la excepción documentada al
  criterio 12 (tres archivos de Fase 1 con extensiones aditivas
  autorizadas: `repository.py`, `connectors/mlb.py`,
  `normalization/tennis_normalizer.py`).
- [`FASE2_CIERRE_FINAL.md`](FASE2_CIERRE_FINAL.md) — Informe Final de
  Cierre: objetivos alcanzados, arquitectura final, componentes,
  cobertura de pruebas, riesgos conocidos, alcance explícitamente
  excluido, y recomendaciones para una futura Fase 3.

**No existe ningún "Paso 13" en el plan.** Cualquier trabajo posterior
(lógica de clasificación de umbrales ENTER/WATCH/PASS, o cualquier otro
punto de las recomendaciones de Fase 3 en `FASE2_CIERRE_FINAL.md` §7)
requiere una nueva propuesta y aprobación explícita del usuario antes de
iniciarse — no está autorizado por el cierre de Fase 2 en sí.

## 0.1 Validación Institucional post-cierre + fix de aislamiento de tests (2026-07-26)

Tras el cierre formal, el usuario pidió una Validación Institucional:
correr el motor extremo a extremo sobre mercados reales (MLB + tenis
ATP) usando exclusivamente código ya existente. Reporte completo:
[`FASE2_VALIDACION_INSTITUCIONAL.md`](FASE2_VALIDACION_INSTITUCIONAL.md).
Resultado: las 10 etapas (ingesta, normalización, matching, quality
score, mercado, consenso no-vig, modelo, confidence, edge/EV, señal)
corrieron sin ninguna excepción sobre 4 registros reales, con propagación
honesta de `None` en cada punto sin dato real disponible — incluido un
caso con mercado Kalshi real emparejado (tenis, `P_market_YES=0.99`) que
ejercitó la cadena completa por primera vez sobre un precio vivo.

**Hallazgo real encontrado y corregido** (commit `eff754e`): el registro
de modelos MLB de producción (`data/models/`, ignorado por git, nunca
comprometido en ningún commit) se contaminaba con artefactos sintéticos
en **cada corrida de `pytest`** — `tests/unit/test_train_mlb_model_script.py`
aislaba correctamente `HistoryRepository`, pero `scripts/train_mlb_model.py`
nunca exponía forma de redirigir dónde se escribe el artefacto entrenado,
cayendo siempre a la ruta de producción por defecto. Corrección aplicada,
estrictamente limitada al aislamiento del test/script (flag
`--models-dir` opcional en el script, pasado explícitamente a `tmp_path`
en los tests) — **cero cambios en `src/`**, ninguna lógica de predicción/
pipeline/modelo/EDGE/EV/clasificación tocada. Verificado con 3 corridas
independientes tras el fix (dos de la batería completa, una del archivo
antes ofensivo en aislamiento): `data/models/` queda con únicamente
`.gitkeep` cada vez, reproducible. `data/engine.db` real sin cambios en
todo el proceso (`event_snapshots=93`, `feature_snapshots=0`,
`event_results=0`, `normalized_records=94`).

**Repositorio verificado limpio y listo para Fase 3** al cierre de esta
actualización: `git status --short` vacío, 498 tests en verde,
`data/models/` sin artefactos sintéticos y sin regenerarlos en corridas
futuras de `pytest`.

Todo lo aquí escrito fue verificado contra el estado real del repositorio
en el momento de cada actualización (comandos git, lectura de archivos,
ejecución de tests, inspección directa de `data/engine.db`) — no
reconstruido de memoria.

---

## 1. Estado actual del repositorio

Working tree limpio (`git status --short` → sin salida), verificado
inmediatamente antes de esta actualización.

## 2. Rama activa

`phase-2-dev` — creada desde el commit baseline de Fase 1
(`c5eb9e77d51eeebb2c6c114ebce1810074b7372b`). `main` permanece exactamente
en ese mismo commit, sin cambios. Ningún merge, ningún commit directo
sobre `main`.

## 3. Último commit completo de código (hash)

```
eff754ef8054adbd9aacc65d7ba825aea1bbe674
```
Mensaje: `Fix test-isolation defect: scripts/train_mlb_model.py leaked synthetic artifacts into production data/models/`

Post-cierre de Fase 2 (§0/§0.1): único cambio de código autorizado desde
el cierre formal, estrictamente de aislamiento de test/script (flag
`--models-dir` en `scripts/train_mlb_model.py`, uso explícito de
`tmp_path` en `tests/unit/test_train_mlb_model_script.py`). Cero cambios
en cualquier otro archivo de `src/` (`git diff --name-only -- src/`
vacío, verificado). El commit de código de Fase 2 propiamente dicha
(Paso 12) sigue siendo `08daf260` — ver §5 para la línea de tiempo
completa incluyendo los commits documentales del cierre.

Este mismo archivo `CONTINUITY.md` se commitea por separado tras esta
actualización (mismo patrón ya usado en los cierres anteriores).

## 4. Último paso completamente terminado

**Paso 12 (`src/signals/signal_schema.py`) — COMPLETO, AUDITADO Y
COMMITTEADO.** Implementa el esquema de señal pedido literalmente por
`PLAN_PHASE2.md` §12 ("solo tipos ENTER/WATCH/PASS y sus inputs, sin
lógica de umbral"): `Side` (YES/NO), `SignalType` (ENTER/WATCH/PASS) y
`SignalInputs` (`dataclass(frozen=True)`, por lado, nunca por evento).
Precedido de una revisión contractual completa, cuatro ambigüedades (A-D)
resueltas una por una con la metodología de 6 puntos pedida
explícitamente por el usuario (descripción/ventajas/desventajas/impacto
en arquitectura/impacto en escalabilidad futura/recomendación final), y
una auditoría arquitectónica final de 6 propiedades (aditividad total,
ausencia de ciclo de dependencias, ausencia de acoplamiento nuevo,
reutilizable por futuros motores de clasificación, `SignalInputs` = solo
datos nunca comportamiento, lógica de clasificación fuera del archivo) —
las seis verificadas contra el código real (`grep`/`git diff`) antes de
escribir una sola línea. Decisiones aprobadas: **A1** (un `SignalInputs`
por lado, nunca ambos lados en un objeto — mismo invariante "nunca
cruzados" del Paso 8, ahora reforzado a nivel de tipo); **B2**
(`SignalType` vive separado de `SignalInputs`, sin ningún campo
`signal_type` en el contenedor de datos — mismo patrón ya usado
`PModelOutput`→`QualityScoreOutput`, tipo nuevo en vez de mutar uno
existente); **C2** (`dataclass(frozen=True)`, no pydantic — refuerza la
pureza ya declarada en `edge.py`/`expected_value.py`); **D3** (acoplamiento
mínimo: reutiliza solo `ModelStatus`/`Sport`, dos enums estables sin
lógica ya usados por `edge.py`/`expected_value.py`/`evaluation/reports.py`
— nunca embebe `PModelOutput`/`QualityScoreOutput`/`NormalizedRecord`
completos). Ningún módulo existente modificado — dos archivos nuevos
únicamente, verificado con `git diff --name-only HEAD` (vacío) antes del
commit.

Con este cierre: **Pasos 0, 1, 2, 3, 4, 5a, 5b, 6, 7, 8, 9, 10, 11 y 12
están todos completos.** El plan oficial (`PLAN_PHASE2.md` §12) no
enumera pasos posteriores al 12 con nombre de archivo — el siguiente
trabajo pendiente es la lógica de clasificación de umbrales
(ENTER/WATCH/PASS real) sobre `SignalInputs`, explícitamente diferida y
no autorizada todavía (§16 sigue prohibiendo "umbrales ENTER/WATCH/PASS
calibrados" sin nueva decisión explícita).

## 5. Todos los commits (orden cronológico, `git log --reverse`)

| # | Hash completo | Fecha | Mensaje | Rama |
|---|---|---|---|---|
| 1 | `c5eb9e77d51eeebb2c6c114ebce1810074b7372b` | 2026-07-21 | Phase 1 baseline: audited data infrastructure and safe matching | main (= inicio de phase-2-dev) |
| 2 | `92af29db5564053000219f21076198766e625c61` | 2026-07-22 | Phase 2 Step 0: append-only historical storage | phase-2-dev |
| 3 | `a471668c2086a2054b06c7493af37a63151f0be9` | 2026-07-22 | Phase 2 Step 1: Feature Registry | phase-2-dev |
| 4 | `7756319a6169b1ddecb6ffb1b8a34fbcb7f4d531` | 2026-07-23 | Phase 2 Step 2: MLB feature computation | phase-2-dev |
| 5 | `32677d66ef33e9595ba0c1e0e3edace2375c156c` | 2026-07-23 | Phase 2 Step 3: side-aware market pricing (P_market_YES/P_market_NO) | phase-2-dev |
| 6 | `b97092d166cf7a0bfc7f65f9bb8754ccdf65b12c` | 2026-07-23 | Phase 2 Step 4: no-vig consensus in two steps + event matching gate | phase-2-dev |
| 7 | `b261f80d1bef58b105fad4da0c302c156f00b78f` | 2026-07-24 | Complete HistoryRepository pipeline and entry-point wiring for Step 0c/0d | phase-2-dev |
| 8 | `7175b788d539cbd375728ca4628e2a3adc516d2c` | 2026-07-24 | Prepare Step 0d for automation: single-instance lock, historical capture mode, SQLite busy_timeout | phase-2-dev |
| 9 | `f9318227a40336136fcff1120ea536b80d377dfd` | 2026-07-24 | Add LaunchAgent for hourly historical capture (Step 0d automation) | phase-2-dev |
| 10 | `328e69c0acd392b2f67c2e3e09c83ff8ce7384ce` | 2026-07-24 | Phase 2 Step 5a: MLB model infrastructure (dataset builder, training pipeline, inference contract) | phase-2-dev |
| 11 | `8a155776b2a1bb9e4811f97886987b0c889b2269` | 2026-07-26 | Phase 2 Step 5b, Blocks 1-5: feature_snapshots/event_results wiring + real training pipeline | phase-2-dev |
| 12 | `dce1e464357b912ec23ecda66ac2c057a2fb47c2` | 2026-07-26 | Update CONTINUITY.md: close out Phase 2 Step 5b (Blocks 1-5) | phase-2-dev |
| 13 | `822d4dc9b69652842e3c83dbb3b2b44e38f8cd78` | 2026-07-26 | Phase 2 Step 7: uncertainty/confidence quality score (HEURISTIC_V1) | phase-2-dev |
| 14 | `215f62b7e4f6d20ea4faaa51129ec50870fa4bc8` | 2026-07-26 | Update CONTINUITY.md: close out Phase 2 Step 7 (Quality Score / Uncertainty) | phase-2-dev |
| 15 | `03f21c0fc0af6c4e363e3ff84287edba5715b2fd` | 2026-07-26 | Phase 2 Step 6: simple MLB Elo baseline (Baseline 2) | phase-2-dev |
| 16 | `7ac93e1cf12c53769fcc0eb0df294ac4099ac417` | 2026-07-26 | Update CONTINUITY.md: close out Phase 2 Step 6 (MLB Elo baseline) | phase-2-dev |
| 17 | `038bff0fae343d230cef778b263b4b2f4e794b14` | 2026-07-26 | Phase 2 Step 8: EDGE_YES/EDGE_NO + Expected Value (bruto) | phase-2-dev |
| 18 | `945170bec1bfb4747bad0268a1015dfcbf10a350` | 2026-07-26 | Update CONTINUITY.md: close out Phase 2 Step 8 (EDGE/EV) | phase-2-dev |
| 19 | `f15fc592860d3d047a361958b2044a32c7c80b69` | 2026-07-26 | Phase 2 Step 9: backtesting infrastructure (dataset + walk-forward splitter + metrics) | phase-2-dev |
| 20 | `72e5f19ddb717b8689bf3fa51ae3d5c033d8567a` | 2026-07-26 | Update CONTINUITY.md: close out Phase 2 Step 9 (backtesting infrastructure) | phase-2-dev |
| 21 | `cfb8dc09562f198c36cd0c6528be440b79cb15e8` | 2026-07-26 | Phase 2 Step 10: baseline comparison reports (Baseline 0 vs 1 vs 2) | phase-2-dev |
| 22 | `99e902968b3ec194fb698a170686a6386495ea1e` | 2026-07-26 | Update CONTINUITY.md: close out Phase 2 Step 10 (baseline comparison reports) | phase-2-dev |
| 23 | `d6fc559a28f3244d7f4ca1b97d66275dc1d70c60` | 2026-07-26 | Phase 2 Step 11: tennis baseline (features + model infra + results sync) | phase-2-dev |
| 24 | `7e7d94536cc2d7360efee282850cf246c9a0d671` | 2026-07-26 | Update CONTINUITY.md: close out Phase 2 Step 11 (tennis baseline) | phase-2-dev |
| 25 | `08daf2603bf25ec542f44a526f551c94118a423e` | 2026-07-26 | Phase 2 Step 12: signal schema (SignalInputs + SignalType/Side, no threshold logic) | phase-2-dev |
| 26 | `05e6d9bcb6d694fae73fff8a693f22c69956b1d9` | 2026-07-26 | Update CONTINUITY.md: close out Phase 2 Step 12 (signal schema) | phase-2-dev |
| 27 | `57768b4445353e3b1bfb7be236f268f738a66e69` | 2026-07-26 | Formalize Phase 2 closure in PLAN_PHASE2.md | phase-2-dev |
| 28 | `016975f` (hash corto; commit self-referencial, ver `git log` para el completo) | 2026-07-26 | Update CONTINUITY.md + add FASE2_CIERRE_FINAL.md: formal closure of Phase 2 | phase-2-dev |
| 29 | `0ad6da11807f376230326eaf774168f2a87837ad` | 2026-07-26 | CONTINUITY.md: record actual hash of the previous self-referential closure commit | phase-2-dev |
| 30 | `ff7372801a01655047616d435d64e14de6d89c57` | 2026-07-26 | Add institutional end-to-end validation report for Phase 2 | phase-2-dev |
| 31 | `eff754ef8054adbd9aacc65d7ba825aea1bbe674` | 2026-07-26 | Fix test-isolation defect: scripts/train_mlb_model.py leaked synthetic artifacts into production data/models/ | phase-2-dev |
| 32 | (este commit, ver `git log` tras cerrar) | 2026-07-26 | Update CONTINUITY.md + FASE2_VALIDACION_INSTITUCIONAL.md: post-closure validation and test-isolation fix | phase-2-dev (HEAD tras este cierre) |

## 6. Arquitectura actual (real, no solo planeada)

```
src/features/mlb_features.py                            [Fase 2]  Sin cambios desde el Paso 5b
src/features/tennis_features.py                        [Fase 2 -- Paso 11 COMPLETO]
  compute_rest_days           start_time del partido menos start_time del último
                              partido ANTERIOR conocido del mismo jugador (emparejado
                              por espn_id), corte de leakage = data_cutoff_timestamp
  compute_tournament_round_context   directo -- competition.round.displayName
                              (verificado real contra la API de ESPN, nunca heurística
                              de texto, prohibida por PLAN_PHASE2.md §16)
  TennisFeatureInputs/compute_tennis_features/persist_tennis_feature_snapshot
                              mismo patrón que mlb_features.py (Paso 2/5b)

src/models/mlb_baseline.py, mlb_elo.py, registry.py     [Fase 2 -- 5a/5b/6/9 COMPLETOS]  Sin cambios en esta actualización
src/models/tennis_baseline.py                           [Fase 2 -- Paso 11 COMPLETO]
  build_tennis_training_dataset / split_dataset_temporally / train_tennis_baseline_model
                              mismo patrón que mlb_baseline.py, DUPLICADO (no importado)
                              para no acoplar tennis_baseline.py a un módulo cerrado
  TennisTrainedArtifact + persistencia INDEPENDIENTE (JSON+joblib propios,
                              prefijo de archivo "tennis_baseline_*" -- convive sin
                              colisión con "mlb_baseline_*" en el mismo DATA_MODELS_DIR,
                              nunca importa/modifica registry.py)
  DEFAULT_MIN_TRAINING_SAMPLES_TENNIS=30  heurística de ingeniería PROVISIONAL
                              (10-20 obs/dimensión aplicado a 2 features de tenis,
                              no las ~26 de MLB), revisable con evidencia
  predict_tennis_baseline / predict_tennis_baseline_from_features  núcleo de
                              inferencia único compartido, mismo patrón que MLB (Paso 9)
  Vectorización: rest_days.participant_{a,b} escalares directos;
                              tournament_round_context codificado como bandera 0/1 por
                              categoría DESCUBIERTA en el split de TRAIN (nunca una lista
                              fija inventada, nunca de validación)

src/pricing/                                            [Fase 2]  Sin cambios
src/uncertainty/                                        [Fase 2 -- Paso 7 COMPLETO]  Sin cambios

src/signals/                                            [Fase 2 -- Pasos 8 y 12 COMPLETOS]
  edge.py                    compute_edge_yes/compute_edge_no -- sin cambios en esta actualización
  expected_value.py          compute_ev_yes_bruto/compute_ev_no_bruto,
                             compute_ev_yes_neto/compute_ev_no_neto (siempre None hoy)
                             -- sin cambios en esta actualización
  signal_schema.py           [NUEVO -- Paso 12 COMPLETO]
    Side(YES/NO)             vocabulario nuevo, autocontenido
    SignalType(ENTER/WATCH/PASS)  vocabulario puro, ninguna función lo calcula todavía
    SignalInputs             dataclass(frozen=True), por lado (nunca por evento):
                             event_id/sport/side/model_status/p_model/market_price/
                             edge/ev_bruto/ev_neto/confidence/confidence_method/
                             generated_at. __post_init__ solo valida (tz-aware,
                             rangos [0,1]) -- nunca calcula ni decide.
                             Importa únicamente ModelStatus (models.base) y
                             Sport (models.schemas) -- mismos dos enums que ya
                             usan edge.py/expected_value.py/evaluation/reports.py.
                             Ninguna función de clasificación en este archivo.

src/storage/                                            [Fase 1 + Fase 2]  Sin cambios desde el Paso 6
src/pipelines/mlb_pipeline.py, mlb_results_sync.py      Sin cambios desde el Paso 5b
src/pipelines/tennis_pipeline.py                        [Fase 2 -- extensión aditiva del Paso 11]
  fetch_features=True (default) + _fetch_tennis_feature_inputs  -- wiring de
                              feature_snapshots, mismo patrón que el Bloque 2 del
                              Paso 5b para MLB. Consulta SOLO event_snapshots ya
                              persistidos (nunca red), empareja por espn_id.
src/pipelines/tennis_results_sync.py                    [Fase 2 -- Paso 11 NUEVO]
  sync_tennis_event_results   mismo patrón que mlb_results_sync.py; reutiliza
                              EspnTennisConnector.get_scoreboard ya existente
                              (competitors[].winner, verificado real). NO distingue
                              POSTPONED/CANCELLED (sin verificar cómo ESPN Tennis los
                              representa) -- se cuentan honestamente como
                              not_yet_decided, nunca fabricados.
src/normalization/tennis_normalizer.py                  [Fase 2 -- extensión aditiva del Paso 11]
  model_inputs.context gana participant_{a,b}_espn_id + tournament_round (mismo
                              rol que away_team_id/home_team_id en MLB)
src/connectors/mlb.py                                   Sin cambios desde el Paso 5b (Bloque 1)
src/connectors/espn_tennis.py                           Sin cambios -- extract_matches ya preservaba
                              competitor.id/round vía dict(competition), sin saberlo
                              hasta que Paso 11 lo aprovechó

src/backtesting/                                        [Fase 2 -- Paso 9 COMPLETO]  Sin cambios en esta actualización
  __init__.py / dataset.py / splitter.py / metrics.py    build_backtest_dataset,
                              walk_forward_splits (HistoryRepository TEMPORAL por
                              fold), brier_score/log_loss_metric/accuracy_metric/
                              calibration_curve (n_bins=10)

src/models/mlb_baseline.py                              [Fase 2 -- extensión aditiva del Paso 9]  Sin cambios en esta actualización
  predict_mlb_baseline_from_features  wrapper delgado sobre el mismo núcleo de
                              inferencia que predict_mlb_baseline
                              (_predict_proba_from_vectorized_features)

src/evaluation/                                         [Fase 2 -- Paso 10 COMPLETO]
  __init__.py                CONSTRUIDO
  reports.py                  CONSTRUIDO -- compare_baselines(history_repository,
                              dataset, fit_fn_1, predict_fn_1, fit_fn_2,
                              predict_fn_2, min_train_size=300, test_block_size=30)
                              -> BaselineComparisonReport. Un único recorrido de
                              walk_forward_splits (Paso 9) alimenta Baseline 0
                              (mercado, directo de BacktestRow.p_market_yes),
                              Baseline 1 (logreg) y Baseline 2 (Elo) sobre el
                              MISMO universo de test_rows. segment_by_edge (solo
                              baseline_1/baseline_2, reutiliza compute_edge_yes de
                              Paso 8 vía un PModelOutput mínimo) / segment_by_confidence
                              / segment_by_liquidity (ancho fijo, mismo esquema que
                              calibration_curve). Agnóstico al modelo -- no importa
                              mlb_baseline.py ni mlb_elo.py. Solo en memoria, sin
                              persistencia ni dependencias de visualización.

scripts/sync_tennis_results.py                          [Fase 2 -- Paso 11 NUEVO]  CLI manual, mismo patrón que sync_mlb_results.py
scripts/ (resto)                                        Sin cambios desde el Paso 6
```

Módulos ya cerrados **sin ningún cambio** en esta actualización,
verificado explícitamente antes del commit (`git diff --name-only HEAD`
vacío para todos): `src/models/base.py`, `src/models/schemas.py`,
`src/models/mlb_baseline.py`, `src/models/mlb_elo.py`,
`src/models/tennis_baseline.py`, `src/models/registry.py`,
`src/pricing/*`, `src/uncertainty/quality_score.py`, `src/backtesting/*`,
`src/evaluation/reports.py`, `src/signals/edge.py`,
`src/signals/expected_value.py`, `src/pipelines/*`, `src/features/*`,
`src/connectors/*`, `src/normalization/*`, y todos los módulos de Fase 1.
El Paso 12 **no modificó ningún archivo existente** — dos archivos nuevos
únicamente (`src/signals/signal_schema.py`,
`tests/unit/test_signal_schema.py`), confirmado con
`git status --porcelain` (solo `??`, cero `M`).

## 7. Árbol de directorios (delta desde la última actualización)

Nuevo en esta actualización:
```
src/signals/signal_schema.py             [NUEVO]
tests/unit/test_signal_schema.py         [NUEVO]
```
Ningún archivo existente modificado.

## 8. Responsabilidad de `src/features/tennis_features.py` + `src/models/tennis_baseline.py`

**`tennis_features.py`** — `compute_rest_days(match_start_time, prior_match_start_times, data_cutoff_timestamp)`: resta el `start_time` del último partido ANTERIOR conocido (filtrado por `< data_cutoff_timestamp`, nunca por el `start_time` del propio partido) del `start_time` del partido a predecir. `compute_tournament_round_context(tournament_round)`: passthrough directo de `competition.round.displayName` (ESPN), verificado real, nunca heurística de texto (prohibida por §16). Ambas son los dos únicos `compute_function_name` FULLY_SPECIFIED de tenis ya anclados en el registry desde el Paso 1 — verificado por test cruzado (`test_every_computable_tennis_feature_has_a_matching_function_in_this_module`). `TennisFeatureInputs`/`compute_tennis_features`/`persist_tennis_feature_snapshot`: mismo patrón exacto que `mlb_features.py` (Paso 2/5b) — nunca hace red ni consulta `HistoryRepository` directamente, recibe los datos ya obtenidos por el llamador.

**`tennis_baseline.py`** — mismo patrón estructural que `mlb_baseline.py` (dataset builder -> vectorización -> training -> inferencia), con dos diferencias deliberadas: **persistencia independiente** (`TennisTrainedArtifact`, JSON+joblib propios con prefijo `tennis_baseline_*`, nunca importa/modifica `registry.py`, que está acoplado a `MlbTrainedArtifact`) y **umbral propio** (`DEFAULT_MIN_TRAINING_SAMPLES_TENNIS=30`, heurística "10-20 obs/dimensión" aplicada a 2 features de tenis en vez de las ~26 de MLB, PROVISIONAL). `tournament_round_context` (vocabulario abierto) se codifica como bandera 0/1 por categoría **descubierta únicamente en el split de TRAIN** (nunca de validación, nunca una lista fija inventada) — una categoría no vista en entrenamiento produce una fila en ceros, nunca fabricada. `predict_tennis_baseline`/`predict_tennis_baseline_from_features` comparten un único núcleo de inferencia (mismo patrón que Paso 9), disponible desde ya por si un futuro paso reutiliza `src/backtesting/`/`src/evaluation/reports.py` sobre tenis (explícitamente diferido, Ambigüedad F).

**`tennis_results_sync.py`** — mismo patrón que `mlb_results_sync.py`; reutiliza `EspnTennisConnector.get_scoreboard`/`extract_matches` ya existentes (`competitors[].winner`, verificado real). A diferencia de MLB, no distingue POSTPONED/CANCELLED (sin verificar cómo ESPN Tennis los representa) — se cuentan honestamente como `not_yet_decided`.

**Extensión en `tennis_normalizer.py`/`tennis_pipeline.py`** — captura `competitor.id` (identidad estable, verificada real: el mismo jugador conserva el mismo id entre partidos distintos) y `competition.round.displayName` en `model_inputs.context`; wiring de `feature_snapshots` mediante `_fetch_tennis_feature_inputs`, que consulta `event_snapshots` ya persistidos (emparejando por `espn_id`, nunca por nombre de texto) — sin ninguna llamada de red adicional.

**Hallazgos empíricos clave** (verificados contra la API real de ESPN ANTES de diseñar, no asumidos): `competition.round.displayName` existe y es estable ("Qualifying 1st Round", "Qualifying Final", etc.); `competitor.id` es un identificador numérico estable entre partidos del mismo jugador; `competitors[].winner` está presente y correcto para partidos finalizados.

## 8b. Responsabilidad de `src/signals/signal_schema.py` (Paso 12)

Módulo de puros tipos, sin ninguna función. `Side(YES/NO)`: vocabulario nuevo y autocontenido. `SignalType(ENTER/WATCH/PASS)`: el vocabulario pedido literalmente por §12, sin ninguna función en todo el proyecto que lo calcule todavía. `SignalInputs`: `dataclass(frozen=True)`, representa los inputs de **un lado de un evento** (nunca ambos lados en el mismo objeto — mismo invariante "nunca cruzados" del Paso 8, aquí reforzado a nivel de tipo: `Side.YES` y `Side.NO` del mismo `event_id` son dos instancias independientes). Campos: `event_id`, `sport` (`Sport`, reutilizado de `models.schemas`), `side`, `model_status` (`ModelStatus`, reutilizado de `models.base`), `p_model`, `market_price`, `edge`, `ev_bruto`, `ev_neto`, `confidence`, `confidence_method` (todos `Optional`, nunca fabricados), `generated_at` (tz-aware obligatorio). `__post_init__` solo valida (tz-aware, rangos `[0,1]`) — la misma disciplina ya usada en `PModelOutput.__post_init__`, nunca una decisión de negocio. Ninguna función de clasificación vive en este archivo ni en ningún otro todavía — verificado por test dedicado (`test_module_defines_no_classification_function`).

**Acoplamiento deliberadamente mínimo** (Ambigüedad D, decisión D3): únicos dos imports externos, `ModelStatus` (`src.models.base`) y `Sport` (`src.models.schemas`) — los mismos dos enums estables sin lógica que ya reutilizan `edge.py`/`expected_value.py`/`evaluation/reports.py`. Nunca embebe `PModelOutput`/`QualityScoreOutput`/`NormalizedRecord` completos como campos — todos los valores derivados viajan como primitivos ya extraídos por el llamador, igual que ya hace `QualityScoreOutput` con sus propios campos.

## 9. Invariantes del sistema — se mantienen todos los de la versión anterior, más:

- **`rest_days` nunca usa datos posteriores a `data_cutoff_timestamp`** — verificado por test dedicado (`test_compute_rest_days_excludes_matches_not_yet_knowable_before_cutoff`), corte por instante de conocimiento, no por el `start_time` del propio partido.
- **Identidad de jugador por `espn_id`, nunca por nombre de texto** — en `rest_days`, en el wiring del pipeline, y en la sincronización de resultados.
- **`tournament_round_context` (categórico abierto) se descubre solo del split de TRAIN** — nunca de validación, nunca una lista fija inventada; una categoría desconocida en inferencia produce ceros, nunca se fabrica.
- **Persistencia de tenis totalmente independiente de `registry.py`** — verificado por test de coexistencia sin colisión en el mismo `DATA_MODELS_DIR`.
- `predict_tennis_baseline_from_features`/`predict_tennis_baseline` comparten una única implementación de inferencia — mismo principio que MLB (Paso 9).
- **`SignalInputs` es por lado, nunca por evento** — un `Side.YES` y un `Side.NO` del mismo `event_id` son siempre dos objetos independientes, nunca uno solo con ambos lados embebidos (Paso 12).
- **`SignalInputs` es inmutable (`frozen=True`) y no contiene ningún campo `signal_type`** — el vocabulario `SignalType` (ENTER/WATCH/PASS) vive separado; ninguna función de este proyecto lo calcula todavía (Paso 12).

## 10. Reglas que nunca deben romperse

Sin cambios respecto a la versión anterior. Confirmado de nuevo: ninguna dependencia nueva añadida; el Paso 12 no modificó ningún módulo cerrado (dos archivos nuevos únicamente, ver §6/§7).

## 11. Decisiones arquitectónicas tomadas durante el Paso 12

- **`SignalInputs` por lado, nunca por evento** (Ambigüedad A, decisión A1) — mismo invariante "nunca cruzados" ya establecido en el Paso 8, ahora reforzado a nivel de tipo en vez de solo por convención de código.
- **`SignalType` separado de `SignalInputs`, sin campo `signal_type` en el contenedor de datos** (Ambigüedad B, decisión B2) — mismo patrón ya usado `PModelOutput`→`QualityScoreOutput` en los Pasos 5a/7 (un tipo nuevo separado en vez de mutar/dejar un campo `None` a la espera en el original).
- **`dataclass(frozen=True)`, no pydantic** (Ambigüedad C, decisión C2) — consistente con el patrón mayoritario de Fase 2 (`PModelOutput`, `QualityScoreOutput`), y la inmutabilidad refuerza al nivel del tipo la misma pureza que `edge.py`/`expected_value.py` ya declaran por escrito.
- **Acoplamiento mínimo: solo `ModelStatus`/`Sport`** (Ambigüedad D, decisión D3) — reutiliza únicamente dos enums estables sin lógica, ya usados por `edge.py`/`expected_value.py`/`evaluation/reports.py`; nunca embebe `PModelOutput`/`QualityScoreOutput`/`NormalizedRecord` completos.
- **Auditoría arquitectónica final de 6 propiedades antes de autorizar la implementación** (pedida explícitamente por el usuario, adicional a la metodología de 6 puntos ya estándar): aditividad total, ausencia de ciclo de dependencias, ausencia de acoplamiento nuevo, reutilizable por futuros motores de clasificación, `SignalInputs` = solo datos nunca comportamiento, lógica de clasificación fuera del archivo — las seis verificadas contra el código real (`grep`/`git diff`) antes de escribir código, no solo argumentadas en abstracto.

## 12. Ambigüedades encontradas y resueltas (acumulado completo)

Paso 11 tuvo seis ambigüedades explícitas (A-F, ver historial previo de este documento). Paso 12 tuvo cuatro ambigüedades explícitas (A-D), resueltas con la misma metodología de 6 puntos (descripción/ventajas/desventajas/impacto en arquitectura/impacto en escalabilidad futura/recomendación final), pedida explícitamente por el usuario:
- **Ambigüedad A** (señal por lado o por evento): por lado (A1) — mismo invariante "nunca cruzados" del Paso 8, reforzado a nivel de tipo.
- **Ambigüedad B** (dónde vive `signal_type`): separado de `SignalInputs` (B2) — mismo patrón `PModelOutput`→`QualityScoreOutput`.
- **Ambigüedad C** (`dataclass`/`pydantic`): `dataclass(frozen=True)` (C2) — consistente con el patrón de Fase 2, refuerza pureza.
- **Ambigüedad D** (acoplamiento a `PModelOutput`/`QualityScoreOutput`/`NormalizedRecord`): mínimo, solo `ModelStatus`/`Sport` (D3) — mismo patrón ya usado por `evaluation/reports.py`.

## 13. Decisiones aprobadas explícitamente por el usuario (cronológico, continuación desde el punto 63)

59-63. (Paso 11, ver historial previo de este documento.)
64. Instrucción de iniciar la revisión contractual del Paso 12 (objetivos, alcance, arquitectura, riesgos, dependencias, módulos permitidos/prohibidos, ambigüedades, plan de pruebas), sin código, siguiendo el proceso institucional.
65. Aprobación general de la revisión contractual y del Design Proposal inicial (A1/B2/C2/D3), con instrucción explícita de preparar las cuatro recomendaciones con la metodología de 6 puntos completa (descripción/ventajas/desventajas/impacto arquitectura/impacto escalabilidad futura/recomendación final) antes de aprobar definitivamente, y de no implementar nada todavía.
66. Presentación de las cuatro recomendaciones (A1/B2/C2/D3) con el método de 6 puntos y del Design Proposal completo del Paso 12.
67. Instrucción de realizar una auditoría arquitectónica final de 6 propiedades (aditividad total, ausencia de ciclo de dependencias, ausencia de acoplamiento nuevo, reutilizable por futuros motores de clasificación, `SignalInputs` = solo datos, lógica de clasificación fuera del archivo) antes de autorizar la implementación.
68. Aprobación explícita de la implementación tras la auditoría satisfactoria, con instrucción de ejecutar los tests correspondientes, realizar la auditoría post-implementación y actualizar `CONTINUITY.md`.
69. Instrucción de seguir el proceso institucional antes de iniciar cualquier implementación nueva: confirmar repo limpio, confirmar commits del Paso 12, releer `CONTINUITY.md`, identificar el siguiente paso del plan, y elaborar el Design Proposal del "Paso 13" siguiendo la metodología institucional, sin escribir código hasta aprobación explícita.
70. Tras reportar que `PLAN_PHASE2.md` §12 termina en el Paso 12 (no existe un Paso 13 definido) y presentar la discrepancia del criterio de aceptación #12 (§14) — repository.py/connectors/mlb.py/tennis_normalizer.py con cambios aditivos autorizados pero no "cero cambios" literal — el usuario declaró oficialmente cerrada la Fase 2, con instrucción explícita de: (1) formalizar el cierre, (2) actualizar `PLAN_PHASE2.md` reflejando el estado final real y documentando la excepción, (3) verificar consistencia entre `CONTINUITY.md` y `PLAN_PHASE2.md`, (4) no iniciar ningún Paso 13 ni funcionalidad nueva, y (5) preparar un Informe Final de Cierre (objetivos, arquitectura final, componentes, cobertura de pruebas, riesgos, alcance excluido, recomendaciones para Fase 3) — sin implementar nada hasta una nueva decisión de arquitectura.

## 14. Estado exacto de todos los tests (verificado en el cierre de esta actualización)

```
.venv/bin/python -m pytest tests/ -q
498 passed, 1 warning in ~27s
```
El único warning sigue siendo `NotOpenSSLWarning` de `urllib3`/LibreSSL, preexistente. 12 tests nuevos en esta actualización (486 → 498), todos en `tests/unit/test_signal_schema.py`: construcción válida, `SignalType`/`Side` con exactamente los valores esperados, YES/NO como objetos independientes para el mismo evento, todos los campos opcionales aceptando `None`, `generated_at` naive rechazado, cada campo `[0,1]` fuera de rango rechazado (parametrizado ×3), inmutabilidad (`FrozenInstanceError` al mutar), ausencia de campo `signal_type` en `SignalInputs`, y ausencia de cualquier función de clasificación propia en el módulo. Verificado desde estado limpio (`__pycache__` purgado) antes del commit y de nuevo post-commit.

## 15. Número total de tests existentes

**498** (verificado con la salida final de pytest tras purgar `__pycache__`). Cero tests de pasos anteriores rotos o reducidos.

## 16. Estado de la regresión completa

Verde, sin excepciones, verificado antes del commit (con caché de bytecode purgada) y de nuevo post-commit (`08daf26`). Comando exacto: `.venv/bin/python -m pytest tests/ -q` (nunca `python3` del sistema).

## 17. Dependencias actuales

Sin cambios — ninguna dependencia nueva en el Paso 12:
```
requests>=2.32,<3
pydantic>=2.11,<3
pytest>=8.4,<9
python-dotenv>=1.2,<2
scikit-learn>=1.3,<1.7
```

## 18. Restricciones del proyecto

Sin cambios respecto a la versión anterior.

## 19. Estado de `PLAN_PHASE2.md`

**Actualizado en el cierre formal de Fase 2 (commit `57768b4`).** El
texto de diseño original (secciones 1-17, Revisión 2) se conserva sin
reescribir, como registro histórico de lo aprobado antes de implementar.
Se añadió §18 ("Estado final de implementación — Cierre formal de Fase
2"): mapeo paso→commit de los 13 pasos, verificación de los 13 criterios
de §14 contra el código real, y la excepción documentada al criterio 12
(ver §0 de este documento). La línea final ya no dice "ESPERANDO
APROBACIÓN FINAL" — dice explícitamente **"FASE 2 CERRADA — IMPLEMENTADA,
AUDITADA Y APROBADA (2026-07-26)"**.

## 20. Qué pasos quedan pendientes

| Paso (numeración de `PLAN_PHASE2.md` §12) | Contenido | Estado |
|---|---|---|
| 5a | Infraestructura de modelo MLB | ✅ COMPLETO |
| 5b | `feature_snapshots`/`event_results` wiring + training pipeline real | ✅ COMPLETO |
| 6 | Elo simple MLB (Baseline 2) | ✅ COMPLETO |
| 7 | `src/uncertainty/quality_score.py` | ✅ COMPLETO |
| 8 | `src/signals/edge.py` + `expected_value.py` | ✅ COMPLETO |
| 9 | `src/backtesting/` | ✅ COMPLETO |
| 10 | `src/evaluation/reports.py` | ✅ COMPLETO |
| 11 | Tenis (`src/features/tennis_features.py` + `src/models/tennis_baseline.py`) | ✅ COMPLETO |
| 12 | `src/signals/signal_schema.py` | ✅ **COMPLETO** (este documento) |

## 21. Estado de la automatización (LaunchAgent) — sin cambios

- **DESCARGADO** (`launchctl bootout`), confirmado sin cargar en el cierre de esta actualización (`launchctl print` devuelve "Could not find service... in domain").
- Debe permanecer descargado **hasta finalizar la Fase 2 completa** (instrucción vigente, sin cambios).
- Para reactivarlo (NO ejecutar sin autorización explícita): `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/local.prediction-market-engine.run-e2e-historical.plist`
- Verificar estado: `launchctl print gui/$(id -u)/local.prediction-market-engine.run-e2e-historical`

## 22. Estado real de `data/engine.db` (verificado en el cierre de esta actualización)

```
event_snapshots     -> 93
feature_snapshots   -> 0
event_results       -> 0
normalized_records  -> 94
```
Sin cambios desde la última actualización (mismo `mtime`) — el Paso 12 no toca `data/engine.db` en absoluto: `SignalInputs` es un tipo puro en memoria, sus tests no abren ninguna base de datos ni fixture de repositorio.

## 23. Pendientes técnicos (deuda documentada, acumulado)

Todos los de la versión anterior de este documento, más:
- `DEFAULT_MIN_TRAINING_SAMPLES_TENNIS=30` es una heurística de ingeniería nueva, no calibrada — revisar cuando haya volumen real de tenis.
- `tennis_results_sync.py` no distingue POSTPONED/CANCELLED (a diferencia de MLB) — no verificado contra datos reales cómo ESPN Tennis los representa; se cuentan como `not_yet_decided` hasta que se verifique y, si aplica, se extienda.
- `_fetch_tennis_feature_inputs` hace un recorrido lineal sobre TODO `event_snapshots` por cada partido normalizado — misma deuda de escalabilidad ya documentada para `build_backtest_dataset`/`build_mlb_elo_game_sequence`, aceptable dado el volumen real actual.
- `src/backtesting/`/`src/evaluation/reports.py` nunca se ejecutaron sobre datos de tenis (Ambigüedad F, diferido a propósito) — agnósticos al modelo por diseño, no requieren cambios cuando se decida hacerlo.
- Mapeo participante↔YES de un contrato de Kalshi específico sigue sin resolver (Ambigüedad #2/Paso 4) — afecta también a tenis igual que a MLB.
- Doble bloqueo de tenis (SofaScore 403 + histórico propio bajo) sigue vigente — `model_status` de tenis previsiblemente permanecerá en `INSUFFICIENT_HISTORY` por mucho tiempo, resultado aceptado explícitamente por el plan (§6/§14).
- `signal_schema.py` (Paso 12) no ha sido ejercitado todavía por ningún pipeline real ni por ninguna función de clasificación — es deliberado (§16 sigue prohibiendo umbrales ENTER/WATCH/PASS calibrados sin nueva decisión explícita), no una omisión.

## 24. Todo lo que un chat nuevo debe saber antes de escribir una sola línea de código

- **FASE 2 ESTÁ FORMALMENTE CERRADA (2026-07-26), Y VALIDADA INSTITUCIONALMENTE end-to-end sobre mercados reales (2026-07-26, ver §0.1).** Verifica tú mismo antes de asumir nada de este documento -- `git rev-parse HEAD` y `git status --short` (debe estar limpio). El objetivo de `PLAN_PHASE2.md` se considera cumplido; ver §0/§0.1 de este documento, `PLAN_PHASE2.md` §18, [`FASE2_CIERRE_FINAL.md`](FASE2_CIERRE_FINAL.md) (Informe Final de Cierre) y [`FASE2_VALIDACION_INSTITUCIONAL.md`](FASE2_VALIDACION_INSTITUCIONAL.md) (validación real + fix de aislamiento de tests aplicado).
- **`data/models/` está limpio y NO se regenera solo** -- verificado con 3 corridas independientes de la batería completa tras el fix de `eff754e` (§0.1). Si alguna vez vuelve a aparecer un artefacto sintético ahí, es una regresión real, no un comportamiento esperado.
- **No existe ningún "Paso 13" ni trabajo de Fase 3 autorizado.** El siguiente trabajo conceptual (lógica de clasificación de umbrales ENTER/WATCH/PASS sobre `SignalInputs`, reactivación del LaunchAgent, integración participante↔YES, configuración de `ODDS_API_KEY`, etc. -- ver recomendaciones en `FASE2_CIERRE_FINAL.md` §7) requiere una **nueva propuesta y aprobación explícita del usuario**, siguiendo el mismo proceso institucional (revisión contractual → ambigüedades con metodología de 6 puntos → Design Proposal → aprobación → implementación → tests → auditoría → commits separados). No inicies nada de eso sin esa aprobación nueva, aunque parezca una continuación natural.
- `feature_snapshots`/`event_results` siguen en 0 en `data/engine.db` real (§22) -- tanto MLB como tenis seguirán en `MODEL_NOT_TRAINED`/`INSUFFICIENT_HISTORY` hasta que exista volumen real. Esto **no bloqueó** el cierre de Fase 2 -- `PLAN_PHASE2.md` §14 lo declara explícitamente aceptable.
- El LaunchAgent sigue DESCARGADO. El cierre de Fase 2 no lo reactiva automáticamente -- sigue requiriendo autorización explícita nueva y separada (es la recomendación #1 de `FASE2_CIERRE_FINAL.md` §7 para una futura Fase 3, no una acción ya aprobada).
- **Excepción documentada al criterio de aceptación #12** (`PLAN_PHASE2.md` §14): `repository.py`, `connectors/mlb.py` y `normalization/tennis_normalizer.py` tienen cambios aditivos reales respecto al baseline de Fase 1 (verificado con `git diff --stat`), cada uno autorizado individualmente en su paso correspondiente -- documentado explícitamente en `PLAN_PHASE2.md` §18.3, no oculto ni reescrito para "aparentar" cumplimiento literal.
- **`SignalInputs` es por lado, nunca por evento** (`Side.YES`/`Side.NO` del mismo `event_id` son objetos independientes) -- mismo invariante "nunca cruzados" del Paso 8, reforzado a nivel de tipo.
- **`SignalType` (ENTER/WATCH/PASS) vive separado de `SignalInputs`** -- ningún campo `signal_type` en el contenedor de datos, ninguna función en el proyecto lo calcula todavía. Un futuro motor de clasificación define su propio tipo de salida encima, sin modificar `signal_schema.py`.
- **`tennis_baseline.py` tiene persistencia totalmente independiente de `registry.py`** (prefijo de archivo `tennis_baseline_*`) — nunca reutilizar/generalizar `registry.py` para tenis sin una nueva decisión explícita.
- **Identidad de jugador de tenis = `competitor.id` de ESPN** (`model_inputs.context.participant_{a,b}_espn_id`), nunca nombre de texto — verificado estable contra la API real.
- **`round.displayName`** (ESPN) es la fuente directa de `tournament_round_context` — verificado real, no bloqueado por SofaScore.
- Patrón de trabajo ya validado en ocho pasos consecutivos de Fase 2 (5b, 7, 6, 8, 9, 10, 11, 12) y en el propio cierre de fase: revisión contractual → (si hay ambigüedades) resolución punto por punto con metodología de 6 puntos → Design Proposal → aprobación explícita → (cuando aplique) auditoría de propiedades concretas antes de autorizar → implementación → tests → auditoría → commit separado de código/contenido → commit separado de `CONTINUITY.md`. Sigue este mismo patrón para cualquier trabajo futuro, incluida una eventual Fase 3.
- Para correr tests: `.venv/bin/python -m pytest tests/ -q` (nunca `python3` del sistema).
