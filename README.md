# ActosPublicos

Análisis de ofertas laborales docentes (**DD-c3z-2026.xlsx**, zona C3Z) para agrupar
cursos y **minimizar la cantidad de viajes a los establecimientos** durante la toma
de turnos.

## Problema

Cada fila de la planilla es **un curso** (oferta laboral docente), con 1 o 2 sesiones
semanales en horario vespertino/nocturno, distribuidas en 8 escuelas. La selección de
ofertas se hace **por turno** y no se conoce de antemano cómo se desarrollará, por lo
que se necesitan **combinaciones de 2 o más cursos** que minimicen días involucrados,
traslados y tiempos muertos, para poder decidir en vivo sobre el catálogo.

## Reglas vigentes (resumen)

1. **Misma escuela, mismo día**: sesiones contiguas permitidas (sin traslado); el solapamiento prohíbe la combinación.
2. **Escuelas distintas, mismo día**: hueco real mínimo de **30 minutos** (aproximación uniforme; luego se afinarán tiempos por par de sedes). Más tiempo no penaliza.
3. **Tiempos muertos en la misma escuela**: permitidos, sin tope definido aún.
4. **Tiempo no productivo (NP)**: el hueco real entre sesiones consecutivas de un mismo día, **con el traslado incluido** (no se suma 30 min aparte). NP semanal = suma de los NP diarios.
5. **Escuela 0461**: excluida por distancia.
6. **Escuela 0465** ("posible cierre"): comodín, última instancia, solo si completa una pareja.
7. **Excluyentes**: 9034 y 9035 son idénticos (mismo horario) — solo uno puede tomarse.
8. **Corrección de dato**: curso 9026, lunes `18:30-18:05` se interpreta `18:30-19:05`.
9. **Orden de los listados**: menor cantidad de días involucrados, luego menor NP.
10. Los escenarios de **días activos/inactivos son conmutables** (miércoles, jueves, etc.): se regeneran bajo pedido.

## Archivos

### Documentación y reglas (raíz)

| Archivo | Contenido |
|---|---|
| `reglas.md` | Reglas completas del análisis, hallazgos clave y pendientes |
| `especificacion_listado_pares_sin_mier_jue.md` | Especificación detallada (22 reglas, S1-S22) del listado de C3Z |
| `especificacion_nti_combinaciones_seleccion.md` | Especificación (23 reglas) del listado vigente de NTI (selección con orden por más cursos → menos días → menos NP) |
| `ejemplo_formato_cuadro.md` | Plantilla del formato de tabla preferido |
| `DD-c3z-2026.xlsx`, `DD-NTI-2026.xlsx`, `DD-IAF-2026.xlsx` | Planillas fuente (no modificar) |

### Salidas de análisis (carpeta `salidas/`)

Todos los catálogos y listados generados, en los tres formatos (.md / .xlsx / .pdf) cuando corresponde:

| Archivo (en `salidas/`) | Contenido |
|---|---|
| `pares_sin_mier_jue.*` | Escenario vigente C3Z: pares sin miércoles ni jueves (14 pares) |
| `pares_todos_ordenados.md` | Los 140 pares de C3Z con la semana completa |
| `agrupamientos_*.md`, `combinaciones*.md` | Catálogos históricos de C3Z (referencia) |
| `nti_pares_pasada1.*` | NTI pasada 1: dataset limpio + 628 pares (semana completa) |
| `nti_pares_pasada2.*` | NTI pasada 2: 18 cursos, 13 escuelas, 139 pares |
| `nti_trios_pasada2.*` | NTI pasada 2: 609 tríos |
| `nti_cuartetos_pasada2.*` | NTI pasada 2: 574 cuartetos con techo NP 180 min/día |
| `nti_grupos_todos_pasada3.*` | NTI pasada 3: todos los tamaños con techo 180 min/día |
| `nti_grupos_todos_sin_techo.*` | NTI pasada 3: todos los tamaños SIN techo (63 grupos) |
| `nti_grupos_sin_3438.*` | NTI: catálogo sin curso 3438 (31 grupos) |
| `nti_combinaciones_seleccion.*` | **NTI vigente**: selección 3436/3439/3440/3451/3464 → 23 combinaciones ordenadas (más cursos → menos días → menos NP) + referencia de cursos individuales |
| `iaf_combinaciones.*` | **IAF**: catálogo completo sin selección propia — 9 cursos elegibles, 110 grupos (máximo 5 cursos), ordenados más cursos → menos días → menos NP |
| `fqa_combinaciones.*` | **FQA**: catálogo completo sin selección propia — 14 cursos elegibles, 817 grupos (máximo 8 cursos), ordenados más cursos → menos días → menos NP |

> Convención: los archivos generados por el análisis (listados y catálogos) se guardan en `salidas/`;
> la documentación y reglas quedan en la raíz. Próximas salidas seguirán esa estructura.

## Procedimiento de filtrado (embudo) — ejemplo NTI

El orden del procedimiento para llegar a los cursos elegibles es fijo:

```
PASO 0  Archivo original                    39 cursos / 27 escuelas
PASO 1  Limpieza (normalizar horarios)      39 cursos / 27 escuelas   (sin pérdidas)
PASO 2  Excluir escuelas (regla general)    18 cursos / 13 escuelas   (−21 cursos, 14 escuelas)
PASO 3  Horarios ocupados (regla general)    7 cursos /  6 escuelas   (−11 cursos)
PASO 4  Selección del usuario (criterio propio, ej. −3438, −3459)   5 cursos
```

- Los pasos 2 y 3 son filtros duros automáticos (reglas generales); el paso 4 es decisión del usuario.
- Luego viene la **combinación**: con los cursos elegibles se generan todos los grupos posibles
  (de 1 a N cursos), ordenados por **más cursos → menos días → menos tiempo muerto**.
- Detalle de qué curso cae y por qué en cada paso: ver `salidas/nti_pares_pasada3.md` y `reglas.md`.

## Estado actual (rama `pruebas-nti`)

- **Selección activa del usuario**: cursos 3436, 3439, 3440, 3451, 3464 (excluidos del juego: 3438 y 3459).
- **Exclusiones de escuelas — REGLA GENERAL acumulativa** (persisten entre asignaturas y sesiones): 29 escuelas (MS0002, MS0008, MS0015, MS0023, MS0028, MS0029, MS0031, MS0033, MS0036, MS0038, MS0040, MS0043, MS0047, MS0053, MS0054, MS0056, MS0058, MS0059, MS0062, MS0064, MS0065, MS0071, MS0072, MS0073, MS0077, MS0080, MS0082, MS0083, MS0084). **MS0007 (Curupaytí 714) vigente en turnos diurnos.** C3Z excluye 0461 por distancia.
- **Horarios ocupados — REGLA GENERAL para todas las asignaturas** (no solapar, ≥30 min de separación): LUN 8:30-12:30 · MAR 9:30-15:00 · MIE 7:15-10:15 y 17:30-21:30 · JUE 17:30-21:30 · VIE 7:40-10:40 y 16:00-18:00.
- **Techo de NP diario: retirado** (los tiempos muertos largos son válidos y se informan).
- **Orden de listados: más cursos → menos días → menos NP semanal.**
- **IAF (DD-IAF-2026.xlsx)**: embudo 52 cursos/35 escuelas → −26 cursos/16 escuelas (exclusiones generales, ahora 22 escuelas, + MS0007 nocturna) → −17 por franjas ocupadas → **9 cursos elegibles / 8 escuelas** → 110 grupos (máximo 5 cursos; mejor NP de 5 cursos: 220' en 4 días). Sin selección propia del usuario aún.
- **FQA (DD-FQA-2026.xlsx)**: embudo 97 cursos/48 escuelas → dato corregido 5464 (JUE 9:20-11:20) → −52 cursos/23 escuelas (exclusiones generales, ahora 29 escuelas) → −31 por franjas ocupadas → **14 cursos elegibles / 12 escuelas** → 817 grupos (máximo 8 cursos; mejor NP de 8 cursos: 640' en 5 días). Sin selección propia del usuario aún.
- Flujo: rama por experimento, commit por avance, el usuario decide merge o descarte.

## FIS (DD-Secundatia-2026.xlsx)

Planilla Secundaria 2026 (~80 asignaturas; el código va entre paréntesis en la celda, ej. `(FIS) FÍSICA`).
Trabajo de a una asignatura por vez; análisis por pedido. **FIS: 8 cursos → 0 elegibles**
(−4 por escuelas excluidas, −4 por franjas ocupadas de viernes a la tarde). No hay catálogo.
Detalle: `salidas/fis_analisis.md`.

## Estado y pendientes

- Máximo general: 7 cursos simultáneos factibles (sin restricción de días).
- El bloque 0456 completo implica ~155 min de muertos el martes ("muro" del martes).
- Pendientes: tope aceptable de muertos; ponderar duración de sesión; tiempos reales de traslado por par de sedes; índice por curso para consulta en vivo.

## Formato de los cuadros

Columnas: **Grupo** (cursos con `+`; escuela entre paréntesis si es única) |
**Días** | **No productivo por día** (`X'` = minutos) | **NP semanal** |
**Sesiones** (cronológicas: día, horario, escuela entre paréntesis).

## Cómo retomar

1. Leer `reglas.md` (reglas + pendientes).
2. Definir qué días están activos y qué cursos/escuelas quedan fuera.
3. Regenerar el listado en el formato estándar (`.md` + `.xlsx` + `.pdf`).

## NTI Secundaria (DD-Secundatia-2026.xlsx)

Embudo con franjas con ubicación: 39 → 16 (escuelas) → 6 elegibles (3436, 3438, 3439, 3440, 3451, 3464) → 47 grupos (máx 5 cursos; 3449 cae por quedar a 25' de una franja en escuela distinta). Sin selección propia aún. Detalle: salidas/nti_secundaria_combinaciones.md.

## IAF Secundaria (DD-Secundatia-2026.xlsx)

Embudo con franjas con ubicación: 52 → 24 (escuelas, MS0007 nocturna excluida) → **9 elegibles** (5782, 5788, 5791, 5794, 5797, 5812, 5814, 5815, 5827) → 119 grupos incl. 9 individuales (máx 5 cursos). Idéntico embudo al de DD-IAF-2026.xlsx con reglas nuevas (salidas/iaf_reglas_nuevas_combinaciones.md): los datos IAF son iguales en ambas planillas. Sin selección propia aún.

## Herramientas

`herramientas/pipeline_asignatura.py` — automatiza el embudo por asignatura sobre DD-Secundatia-2026.xlsx:
`python herramientas/pipeline_asignatura.py <CODIGO>` (ej. MTM). Genera `salidas/<codigo>_secundaria_combinaciones.md/.xlsx`.
Limpieza de horarios (PASO 1) con parser tolerante; curso con celda ilegible → **excluido por seguridad** y reportado, nunca elegible con horario parcial.
