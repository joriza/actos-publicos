# ActosPublicos

Análisis de **ofertas laborales docentes** para agrupar cursos y **minimizar la cantidad de
viajes a los establecimientos** durante la toma de turnos. El método es **general**: funciona
sobre cualquier planilla de ofertas (`DD-*.xlsx`) y, dentro de ella, **de a una asignatura por
vez** (las planillas nuevas traen el código de asignatura entre paréntesis en la celda, ej.
`(FIS) FÍSICA`; las viejas traen una asignatura por archivo).

## Problema

Cada fila de la planilla es **un curso** (oferta laboral docente), con 1 o 2 sesiones semanales
en horario vespertino/nocturno, distribuidas en varias escuelas. La selección de ofertas se hace
**por turno** y no se conoce de antemano cómo se desarrollará, por lo que se necesitan
**combinaciones de cursos** que minimicen días involucrados, traslados y tiempos muertos, para
poder decidir en vivo sobre el catálogo. Las combinaciones son **menús independientes**, no
paquetes obligatorios.

## Reglas generales (resumen — detalle completo en `reglas.md`)

1. **Factibilidad siempre par a par**: dos cursos son compatibles si no se solapan y respetan los
   traslados; un grupo es viable si todos sus pares lo son.
2. **Misma escuela, mismo día**: sesiones contiguas permitidas (sin traslado); el solapamiento prohíbe la combinación.
3. **Escuelas distintas, mismo día**: hueco real mínimo de **30 minutos** (aproximación uniforme;
   luego se afinarán tiempos por par de sedes). Más tiempo no penaliza.
4. **Tiempo no productivo (NP)**: el hueco real entre sesiones consecutivas de un mismo día,
   **con el traslado incluido**. NP semanal = suma de los NP diarios. **Sin techo de NP**: los
   tiempos muertos largos son válidos y se informan.
5. **Horarios ocupados — CON UBICACIÓN**: fuente única en `horarios_ocupados.md`; cada bloque dice
   día, horario y **escuela donde está el docente**. Contra franja de escuela **distinta** se exige
   sin solape **y** ≥30 min de separación. En la **misma escuela**, el empalme en el borde de la
   franja es viable (sin traslado). **El solape de ocupación nunca se relaja; solo el traslado**
   es afinable cuando existan tiempos reales.
6. **Exclusiones de escuelas — regla general acumulativa** (31 escuelas, persisten entre
   asignaturas, planillas y sesiones; lista completa en `reglas.md`). **MS0007 solo vale en turnos diurnos** (sesión nocturna o
   turno V/N = excluida). C3Z excluye además 0461 por distancia; 0465 ("posible cierre") es
   comodín de última instancia.
7. **Orden de los listados**: más cursos → menos días → menos NP semanal (desempate: menor ref).
8. **Correcciones de dato**: se aplican solo con confirmación del usuario y quedan documentadas
   (ej. 9026 LUN `18:30-18:05` → `18:30-19:05`; 5464 JUE → `9:20-11:20`).
9. Los escenarios de **días activos/inactivos son conmutables**: se regeneran bajo pedido.
10. **Seguridad de datos**: un curso con celda de horario ilegible queda **excluido con causa
    visible** — nunca entra a un catálogo con horario parcial o asumido sin marcar.
11. **Ramas excluyentes**: el consolidado marca cada vacante con su **Rama** (Secundaria / Adultos).
    Una asignatura (PID) puede existir en más de una rama (hoy: CCS): al evaluar, el usuario indica
    **para cuál rama** — la misma asignatura de otra rama se realiza otro día por separado; nunca
    se mezclan vacantes de ambas ramas en un mismo análisis.

## El embudo (igual para toda asignatura)

```
PASO 0  Filas de la asignatura en la planilla          (cursos / escuelas)
PASO 1  Limpieza de horarios (parser tolerante)        (sin pérdidas; ilegibles marcados)
PASO 2  Exclusión de escuelas (regla general)          (filtro duro automático)
PASO 3  Horarios ocupados con ubicación                (filtro duro automático)
PASO 4  Selección del usuario (criterio propio)        (decisión humana)
PASO 5  Combinación de todos los tamaños factibles, ordenada más cursos → menos días → menos NP
```

Ejemplo real (NTI sobre `DD-Secundatia-2026.xlsx`): 39 cursos → 16 (escuelas) → 6 elegibles →
47 grupos. Los pasos 2-3 son monotónicos: quitar cursos nunca crea combinaciones nuevas.

## Herramientas

`herramientas/consolidar.py` fusiona los orígenes de `entradas/` en el **consolidado**
`entradas/DD-consolidado-2026.xlsx`: una fila por vacante, campo **Rama**, horarios normalizados
(`HH:MM-HH:MM` por día), estado calculado (Disponible / Cubierta (roja) / Cierre de curso /
Horario ilegible / Sin horario), orden por Referencia creciente sin ids repetidos. Es el **archivo
de entrada común** a las ejecuciones (funciona como caché compartida): los procesos toman datos de
ahí salvo pedido explícito de otro origen. Regenerar con `python -X utf8 herramientas/consolidar.py`
cuando cambien los `DD-*` de `entradas/`.

`herramientas/pipeline_asignatura.py` automatiza el embudo por asignatura sobre un origen de
`entradas/` (acepta rutas con directorio; el default es `entradas/DD-Secundaria-2026.xlsx`):

```
python herramientas/pipeline_asignatura.py <CODIGO> [ARCHIVO]    # ej. MTM; IAF entradas/DD-IAF-2026.xlsx
```

Genera `salidas/<codigo>_<tag>_combinaciones.md/.xlsx` con: embudo, causa de caída por
curso, tabla de elegibles y catálogo completo de combinaciones.

**Consulta en vivo (PASO 4)**: en cada corrida el pipeline genera
`salidas/<codigo>_<tag>_combinaciones_vivo.xlsx`: una sola hoja con los cursos elegibles
arriba (columna **"Tomado"** para marcar con cualquier caracter los cursos llevados por otros,
y columna **"Dirección"** como recordatorio de la escuela de cada curso)
y todas las combinaciones abajo con una **columna de estado** calculada con funciones nativas
de planilla (SUMPRODUCT+FIND, sin macros ni autofiltro): muestra `TOMADO` en cada grupo que
incluye un curso marcado. Las marcas se conservan entre corridas y alimentan los catálogos
filtrados `salidas/<codigo>_secundaria_combinaciones_disponible.md/.xlsx` cuando hay marcas
(los completos quedan sin tocar). Quitar cursos nunca crea combinaciones nuevas (factibilidad
pairwise), por lo que filtrar es suficiente y barato.

**Limpieza automática del crudo**: salta las filas de notas del encabezado; excluye con causa
visible las **vacantes en ROJO** (cubiertas, marca del operador), las filas con **"Cierre de
curso"** en Docente Designado y las de horario ilegible. **El crudo manda**: no se heredan
correcciones manuales previas — cualquier corrección de dato futuro se documenta explícitamente
en `reglas.md` con confirmación del usuario. El parser de horarios (PASO 1)
tolera los formatos que deja cada operador de carga (`hs` pegado, coma/punto decimal, `920` =
9:20, guion como rango, sesiones dobles en una celda, espacios en los minutos); los horarios
**siempre vienen en pares inicio/fin** y se emparejan en orden.

## Archivos

### Raíz (documentación y reglas)

| Archivo | Contenido |
|---|---|
| `reglas.md` | Reglas completas, hallazgos y pendientes |
| `horarios_ocupados.md` | **Fuente única** de los bloques ocupados (día, horario, escuela) |
| `ejemplo_formato_cuadro.md` | Plantilla del formato de tabla |
| `especificacion_listado_pares_sin_mier_jue.md` | Especificación C3Z (S1-S22) |
| `especificacion_nti_combinaciones_seleccion.md` | Especificación NTI con selección (S1-S25) |

### `entradas/` (datos de entrada — no modificar)

| Archivo | Contenido |
|---|---|
| `DD-Secundaria-2026.xlsx` | Origen Secundaria (multi-asignatura, reglas vigentes) |
| `DD-Adultos-2026.xlsx` | Origen Adultos |
| `DD-IAF-2026.xlsx`, `DD-NTI-2026.xlsx`, `DD-c3z-2026.xlsx`, `DD-FQA-2026.xlsx` (en `salidas/`) | Orígenes de una asignatura (etapa vieja) |
| `DD-Secundaria-2026-ant.xlsx` | Versión limpiada a mano, superada (referencia histórica) |
| `DD-consolidado-2026.xlsx` | **Consolidado**: fusión de los orígenes con campo Rama; entrada común/caché — regenerar con `consolidar.py` |

Las correcciones de dato confirmadas viven en `herramientas/correcciones.py` (fuente única,
compartida por pipeline y consolidador).

### `salidas/` (todo lo generado)

Convención: catálogos y listados en `salidas/`, documentación en la raíz. Formatos `.md` +
`.xlsx` (+ `.pdf` si hay LibreOffice disponible; sin él, se omite y se informa).

## Formato de los cuadros

Columnas: **Grupo** (cursos con `+`) | **Días** | **NP por día** (`X'` = minutos) |
**NP semanal** | **Sesiones** (cronológicas: día, horario, escuela entre paréntesis).

---

## Historial por planilla y asignatura

Registro real de lo procesado: resultados e inconvenientes encontrados y cómo se resolvieron.

### Planillas C3Z / NTI / IAF / FQA (una asignatura por archivo, reglas viejas)

Las salidas `pares_*`, `agrupamientos_*`, `combinaciones*`, `nti_*`, `iaf_combinaciones.*` y
`fqa_combinaciones.*` son de esta etapa. Hitos con lecciones:

- **C3Z** (`DD-c3z-2026.xlsx`, 8 escuelas): 14 pares vigentes sin mié/jue. Corrección pionera de
  dato (9026) y primera convención de formato.
- **NTI** (`DD-NTI-2026.xlsx`): tres pasadas — techo NP 180' puesto y luego **retirado**;
  selección del usuario 3436/3439/3440/3451/3464 → 23 combinaciones. Las franjas ocupadas
  descartaban cursos enteros (11 de 18): motivó el modelo con ubicación actual.
- **IAF** (`DD-IAF-2026.xlsx`): 9 elegibles → 110 grupos. **Lección clave**: regenerado con las
  reglas nuevas dio el mismo embudo — los datos IAF son idénticos a los de la planilla
  Secundaria (verificado ref por ref); la única diferencia de conteo (110 vs 119) es que el
  nuevo catálogo incluye los cursos individuales.
- **FQA** (`DD-FQA-2026.xlsx`): corrección de dato 5464; 14 elegibles → 817 grupos (máximo 8
  cursos). Única anomalía de horario de la planilla. **Pendiente regenerar con franjas con
  ubicación** — puede revivir cursos.

### Planilla Secundaria 2026 (`DD-Secundatia-2026.xlsx`) — multi-asignatura, reglas vigentes

1782 cursos con código de asignatura válido, 81 asignaturas, trabajo de a una. Totales por
asignatura: `salidas/cursos_por_asignatura.xlsx`.

- **FIS**: 8 cursos → **0 elegibles** (4 por escuelas excluidas, 4 por franjas de viernes).
  Primer análisis multi-asignatura; motivó guardar el detalle de caída por curso.
- **NTI Secundaria**: 6 elegibles → 47 grupos (máx 5). **3438 revivió** gracias a las franjas
  con ubicación; **3449 cayó por gap de 25'** < 30 a una franja en escuela distinta — ese caso
  fijó la regla de que el chequeo contra franjas exige separación, no solo ausencia de solape.
- **IAF Secundaria**: 9 elegibles → 119 grupos. **Incidente resuelto**: una corrida previa dio
  10 elegibles por no aplicar bien la regla MS0007-solo-diurna al curso 5790 (LUN 20:20-22:10);
  detectado al comparar contra el archivo IAF viejo, corregido y regenerado.
- **MTM** (materia de bajo puntaje del usuario — catálogo preparatorio): 128 cursos → 10
  elegibles → 53 grupos (máx 4; las exclusiones de MS0027 y MS0050 retiraron 2 cursos y
  redujeron de 73 a 53). **Incidente resuelto**: 5 cursos con horarios ilegibles motivaron el
  parser v2 (pares inicio/fin, separador libre) y la regla de seguridad de datos. Quedan 4
  cursos candidatos a revivir cuando haya tiempos reales de traslado (gaps de 15' y 25').
- **Cursos esperando traslados reales**: 5785, 5787, 5826 (gap 15' a MS0005) y 3449 (gap 25' a
  MT0003) — 3 mediciones de distancia los revivirían.

## Pendientes generales

- Regenerar FQA con las reglas vigentes (franjas con ubicación).
- Tiempos reales de traslado por par de sedes (hoy 30' uniforme; 4 cursos en el limbo, ver historial).
- Ponderar duración de sesión (hoy es dato informativo, no ranking).
- Índice por curso (curso → sus mejores combinaciones) para consulta en vivo.
- Selección del usuario (PASO 4) para FQA, IAF y MTM.
- Depuración de ramas de resguardo (`pruebas-nti`, `pruebas-secundaria-fis`) — solo con decisión del usuario.

## Flujo de trabajo

1. Leer `reglas.md` y `horarios_ocupados.md` (si cambió la ocupación, actualizarla primero).
2. Si cambiaron los `DD-*` de `entradas/`, regenerar el consolidado (`consolidar.py`).
3. Elegir asignatura y correr `python herramientas/pipeline_asignatura.py <CODIGO>`.
4. Rama por experimento, commit por avance; el usuario decide merge o descarte.
5. Si hay selección del usuario (PASO 4), regenerar el catálogo filtrado.
