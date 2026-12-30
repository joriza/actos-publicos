# Análisis de relación ActosPublicos ↔ apd-scrap y posible fusión

Rama: `261219-analisis-relacion-fusion` · Fecha: 2026-12-20 · Estado: análisis, sin cambios de código.

## Los tres procesos

Hay **dos etapas de acto público** y **un flujo continuo distinto**:

1. **Destino Definitivo (DD)** — ActosPublicos, fin de año.
2. **Titular Interino (TI)** — primera etapa, antes del inicio del ciclo lectivo. **Mismo tipo de origen que DD** (hoja Google DD): es el mismo embudo sobre otra corrida del acto.
3. **APD** — proyecto `apd-scrap`: ofertas **durante todo el año**, origen **API REST** distinto.

| | ActosPublicos (este repo: DD y TI) | apd-scrap (APD) |
|---|---|---|
| Acto | DD (fin de año) y TI (pre-ciclo lectivo) | ofertas diarias, **todo el año** |
| Volumen | muchos cursos por corrida, pocas corridas | pocas ofertas por día, **ofertas todos los días** |
| Origen | hojas Google `DD-*-Google-<anio>.xlsx` (aplanadas, cache local 6 hs) — **mismo origen para DD y TI** | **API REST** oficial ABC (`apd.oferta.encabezado`), con datos adicionales |
| Asignaturas | lista acotada | **muchas más** (lista a definir por el usuario) |
| Vigencia por curso | el acto se congela en la corrida | **fecha de finalización variable** (desde el día siguiente a ~una semana), informada por la API por curso |
| Salida | Excels "vivos" estáticos (`salidas/27DD_*`) | Excel/JSON de export + **historial en SQLite** |
| Historial | no: cada corrida sobrescribe | **requerido**: guardar cada ingesta porque atributos de fechas anteriores pueden cambiar y pueden requerir tratamiento distinto |

## Punto de contacto

El **embudo de elegibilidad es el mismo**: P0-P3 (legibilidad → ocupación/cierre/banda → franjas ocupadas con traslado), coords/bandas/anclas, compatibilidad y combinaciones. La presentación al usuario difiere hoy (vivos Excel estáticos vs. vista dinámica), pero eso es capa de presentación, no de dominio.

## Similitudes y diferencias (síntesis del usuario)

1. **Origen de distinto tipo con casi los mismos datos**: a ActosPublicos le sobran datos de la API y no le importa (no los usa).
2. **Mismo criterio de elegibles**: el embudo es idéntico; la presentación difiere (por ahora).
3. **Salida distinta**: Excel estático vs. historial por ingesta (proyecto dinámico).

## Opciones evaluadas

### A. Fusión total (un solo repo, dos orígenes)
- El embudo se usa una vez; ingesta Google + API conviven; SQLite para ambos.
- Contras: acopla un acto anual (corrida única, congelable) con uno diario (ingesta continua, historial obligatorio); cualquier cambio de reglas se testea contra los dos ritmos; el historial que DD no necesita pasa a ser obligatorio en la base común.

### B. Dos proyectos + dominio común (ELEGIDA)
- Extraer el **dominio de elegibilidad** (P0-P3, franjas/solapes, coords/bandas/anclas, compatibilidad de pares, combinaciones) a un **paquete común**.
- Cada proyecto conserva su ingesta (Google vs. API), su cadencia y su salida natural (vivos Excel vs. historial SQLite + export).
- Facilitador: el refactor H1-H9 de `pipeline_asignatura.py` ya separó dominio/presentación con inyección de dependencias (`_configurar`, `D` como NamedTuple, memoización de coords) — el dominio ya está a medio extraer.
- Base elegida: **apd-scrap** (en refactor de separación de responsabilidades, rama `261218-ofertas-ganadores`).
- Forma del paquete: a definir por el usuario (repo tercero / submódulo / paquete instalable).

### C. Dos proyectos sin código común
- Cero costo hoy, divergencia garantizada: las reglas cambian con frecuencia (piloto de bandas, política MS0007/DM0461, franjas con ubicación). Descartada.

## Decisión

**Opción B** — dos proyectos con dominio común, base **apd-scrap**. Motivos: reglas únicas que no divergen, ciclos de vida independientes (acto anual vs. diario), cada ingesta y salida donde corresponde, y el dominio ya separable gracias al refactor reciente.

## Datos nuevos para el dominio común (APD)

- **Fecha de finalización por curso**: dato adicional de la API que el embudo no usa hoy; en APD condiciona el tratamiento (oferta vigente vs. vencida). Debe entrar como atributo opcional del curso en el dominio común.
- **Más asignaturas**: la lista la aportará el usuario; el embudo es por-assignatura (`procesar(code, ...)`), escala sin cambios de reglas.
- **Historial**: capa de APD; el dominio común debe ser **puro** (datos de entrada → elegibles/combinaciones), sin efectos de escritura, para que la persistencia quede en cada proyecto.

## Forma del paquete común (análisis 2026-12-20)

### Qué es el dominio común (y qué no)

El paquete es **solo lógica pura de elegibilidad**: entra dato normalizado, sale decisión trazable. No incluye ingesta (parser Google / scraper API), ni persistencia (SQLite, vivos Excel), ni presentación.

**Contenido migrable** (desde ActosPublicos, ya con tests):

| Módulo del paquete | Origen actual | Nota |
|---|---|---|
| `modelo` | NamedTuples de `pipeline_asignatura.py` | `Curso` normalizado con **campos extra opcionales** (`fecha_fin`, …): lo que sobra no se usa pero no se pierde (requisito APD) |
| `franjas` | `horarios.py` | sesiones de celda, solapes, hueco, separación mínima — ya puro |
| `traslados` | lógica de `coords.py` | haversine, gap_min, banda_efectiva, rehabilita_via_ancla, zona_ancla — **lógica sí, datos no**: `escuelas_coords.json` se inyecta como parámetro |
| `filtro` | `filtrar_p2` / `filtrar_p3` + política de ocupación | P2/P3 con causas tipadas (`causas.py` → enum, alineado con el refactor de excepciones de apd-scrap) |
| `combinaciones` | `par_viable`, `compat`, `np_por_dia`, `n_empalmes`, `generar_catalogo` | determinista, ya separado de openpyxl |
| `correcciones` | `correcciones.py` | mecanismo común, **datos por proyecto** |
| tests | `prueba_regla_ocupacion.py`, `prueba_sesiones_celda.py` | migran con el código |

**Queda en cada proyecto**: ActosPublicos conserva `origen.py` (parser Google), `actualizar_origenes_web.py`, `escribir_vivo`/agenda/consolidar. apd-scrap conserva scraper, SQLite (historial), exporters, CLI.

### Reglas de diseño del paquete

1. **Puro**: sin I/O, sin Excel, sin SQLite; franjas, coords y config inyectadas.
2. **Contrato explícito**: dataclass de entrada con passthrough de campos extra; salida = elegibles + caídas con causa + combinaciones, en datos planos (serializables a JSON).
3. **Determinista y 100% unit-testable**; los tests viajan con el paquete.
4. **Versionado semver + tags + changelog**: las reglas cambian seguido (piloto de bandas, MS0007/DM0461) y ambos proyectos fijan versión.

### Opciones de hosting evaluadas

| Opción | Pros | Contras | Veredicto |
|---|---|---|---|
| **A2. Subpaquete instalable dentro de ActosPublicos** | el embudo vive donde ya está **testeado y estable**; dirección de dependencia correcta (apd-scrap en desarrollo → embudo probado); ActosPublicos es el dueño natural de la lógica que hoy tiene con sus tests | requiere dar estructura de paquete instalable a ActosPublicos (pyproject + subpaquete) | **RECOMENDADA** (propuesta del usuario 2026-12-20) |
| A. Subpaquete instalable dentro de apd-scrap | 2 repos solo; coherente con "base = apd-scrap" | el embudo viviría en el repo menos estable; los tests del embudo migrarían a un repo en refactor | descartada por el usuario |
| B. Tercer repo `embudo-actos` | ownership y versionado más limpios | tercer repo para mantener, para uso personal | alternativa si aparecen más consumidores |
| C. Submódulo git | sin tercer repo | fricción crónica (detached HEAD, sync) | descartada |
| D. Copia vendor + script de sync | cero | divergencia encubierta (= opción C del análisis anterior) | descartada |

### Recomendación (revisada)

**Opción A2**: `embudo_actos/` como subpaquete instalable en el repo de **ActosPublicos**, con pyproject propio del subpaquete. apd-scrap lo consume mediante **instalación editable** (`pip install -e D:/Desarrollo/ActosPublicos`): así el cambio del embudo queda disponible para ambos proyectos de inmediato, sin versión intermedia — exactamente el comportamiento pedido ("si el embudo cambia, ambos lo utilizan de la nueva forma"). Protecciones:

- Los tests del embudo (`prueba_regla_ocupacion`, `prueba_sesiones_celda`) migran con el código y corren en ambos entornos.
- En una máquina remota (si existiera), `pip install git+…@vX` con tag fija la versión; editable solo en la máquina de desarrollo.
- Dependencia unidireccional: apd-scrap → embudo; ActosPublicos **nunca** importa `apd_scrap`.

### Orden de migración

1. Terminar el refactor de apd-scrap (en curso).
2. Extraer el paquete con sus tests dentro de apd-scrap; CI/verificación verde.
3. ActosPublicos consume el paquete, elimina los módulos duplicados y valida con **verificación diferencial 0 diff** contra los vivos vigentes.
4. APD consume el mismo paquete sobre la ingesta API con historial.

## Pendientes (orden del usuario)

1. Terminar el refactor de apd-scrap (separación de responsabilidades).
2. Usuario aporta la lista de asignaturas de APD.
3. Definir forma del paquete común y plan de extracción.

## Log

- L1 (2026-12-20): análisis inicial — comparación DD vs. apd-scrap, tres opciones, decisión B (dominio común, base apd-scrap).
- L5 (2026-12-20): issue «reglas v3» implementado — paquete `embudo_actos/` creado en ActosPublicos (rama 261220-embudo-actos-v3): parser de horarios v3 (minutos opcionales cada lado, hora compacta 4 dígitos, ilegibles invertido/inválido/sin conector), embudo APD v2 (autorizadas previo, Publicada, solape excluyente siempre, misma escuela sin traslado, gap ≥ 30 distinta, conflicto solo mismo día, causas multi). Tests RED→GREEN (9 casos parser + 11 casos embudo). Verificación de sincronización: fecha 2026-08-14 Merlo 130→25→9/16 EXACTA ige por ige contra la referencia de apd-scrap (notar: el desglose 10/3/3 del issue era de un snapshot viejo de la BD; la referencia viva da 12/4/0 y se reproduce exactamente). pyproject instalable (embudo-actos 3.0.0).
- L2 (2026-12-20): corrección del usuario — «Titular Interino tiene origen como Destino Definitivo, es apd el que tiene un origen de datos distinto». TI es una corrida del mismo embudo con origen Google, no el proyecto APD. Sección "Los actos públicos" reescrita como "Los tres procesos" (DD, TI, APD).
- L3 (2026-12-20): análisis de la forma del paquete común — contenido migrable, reglas de diseño (pureza, contrato, semver), hosting recomendado: subpaquete instalable `embudo_actos/` en apd-scrap, orden de migración en 4 pasos.
- L4 (2026-12-20): el usuario invierte el hosting — «¿si apd-scrap importa dinámicamente el embudo?». El embudo vive en ActosPublicos (repo testeado y estable) y apd-scrap (en desarrollo) lo consume editable: cambios del embudo disponibles para ambos al instante. Recomendación revisada: opción A2.
