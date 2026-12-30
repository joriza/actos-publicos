# ActosPublicos

Análisis de **ofertas laborales docentes** para agrupar cursos y **minimizar la cantidad de
viajes a los establecimientos** durante la toma de turnos. El método es **general**: funciona
sobre cualquier planilla de ofertas (`DD-*.xlsx`) y procesa **una o varias asignaturas por
vez** (las planillas traen el código entre paréntesis en la celda, ej. `(FIS) FÍSICA`).
Los orígenes vigentes son las **planillas Google del operador** (fuente de verdad), con copias
locales completas en `entradas/DD-<nivel>-Google-<anio>.xlsx` y cache con frescura de 6 hs.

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
   **con el traslado incluido POR CONTENIDO** (la factibilidad exige hueco ≥ traslado mínimo,
   así que los minutos de traslado están dentro del hueco contado; el NP reportado es el
   hueco crudo, no una suma aritmética de traslados). NP semanal = suma de los NP diarios.
   **Sin techo de NP**: los
   tiempos muertos largos son válidos y se informan.
5. **Horarios ocupados — CON UBICACIÓN**: fuente única en `horarios_ocupados.md`; cada bloque dice
   día, horario y **escuela donde está el docente**. Contra franja de escuela **distinta** se exige
   sin solape **y** ≥30 min de separación. En la **misma escuela**, el empalme en el borde de la
   franja es viable (sin traslado). **El solape de ocupación nunca se relaja; solo el traslado**
   es afinable cuando existan tiempos reales.
6. **Exclusiones de escuelas — PILOTO DE PONDERACION (ACTIVADO 2026-12-18)**: ya no rige la lista
   manual acumulativa (congelada como referencia en `reglas.md`). Ahora se excluye por **banda
   efectiva ROJO/ROJO+** (distancia al domicilio, ajustable con accesibilidad; detalle en la
   seccion "Ponderacion de escuelas"). Escuelas sin coordenadas: entran sin exclusion y el
   pipeline pide aportarlas. **DM0461 y MS0007 SIN exclusion** (mismo edificio, Curupayti 714;
   titularidad del docente; MS0007 vale en todos los turnos). Rehabilitacion via ancla a nivel
   curso (<=1550 m de un ancla + enganche), marcada en stdout. La regla del comodin 0465 fue
   **eliminada** (2026-12-15).
7. **Disponibilidad — curso ocupado (2026-12-15, regla general)**: basta que **CUIL o Docente
   Designado** tenga dato (una de las dos). El texto de Docente Designado que no es un docente
   (ej. `POSIBLE CIERRE`, `no corresponde`) también ocupa desde que se eliminó el comodín.
   `Cierre de curso` cae en P0 con causa visible. **Vacante cubierta en ROJO** = ocupada.
8. **Orden de los listados**: más cursos → menos días → más empalmes plenos → más empalmes con
   traslado → menos NP (decisión 2026-12-14).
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

```text
PASO 0  Filas de la asignatura en la planilla          (cursos / escuelas)
PASO 1  Limpieza de horarios (parser tolerante)        (sin pérdidas; ilegibles marcados)
PASO 2  Exclusion por banda efectiva ROJO/ROJO+     (piloto; rehabilitacion via ancla)
PASO 3  Horarios ocupados con ubicación                (filtro duro automático)
PASO 4  Selección del usuario (criterio propio)        (decisión humana)
PASO 5  Combinación de todos los tamaños factibles, ordenada más cursos → menos días → menos NP
```

Ejemplo real (NTI sobre `DD-Secundatia-2026.xlsx`): 39 cursos → 16 (escuelas) → 6 elegibles →
47 grupos. Los pasos 2-3 son monotónicos: quitar cursos nunca crea combinaciones nuevas.

## Herramientas

`herramientas/consolidar.py` fusiona los orígenes de `entradas/` en el **consolidado**
`entradas/<SIGLA>-consolidado-<AÑO>.xlsx` (ej. `TI-consolidado-2027.xlsx`; nombre agnóstico
que consolidar.py deriva de la cabecera A1 del origen; el `DD-consolidado-2026.xlsx` anterior
queda como histórico): una fila por vacante, campo **Rama**, horarios normalizados
(`HH:MM-HH:MM` por día), estado calculado (Disponible / Cubierta (roja) / Cierre de curso /
Horario ilegible / Sin horario), orden por Referencia creciente sin ids repetidos. Es el **archivo
de entrada común** a las ejecuciones (funciona como caché compartida): los procesos toman datos de
ahí salvo pedido explícito de otro origen. Regenerar con `python -X utf8 herramientas/consolidar.py`
cuando cambien los `DD-*` de `entradas/`.

`herramientas/pipeline_asignatura.py` automatiza el embudo sobre un origen de `entradas/`
(acepta rutas con directorio). **Lote (2026-12-15)**: el origen se parsea UNA vez y cada
asignatura genera sus salidas:

```
python herramientas/pipeline_asignatura.py <CODIGO>[,<CODIGO2>...] [ARCHIVO]   # ej. FQA,NTI,C3Z entradas/DD-Secundaria-Google-2026.xlsx
python herramientas/pipeline_asignatura.py ALL <ARCHIVO>                       # todas las del origen
```

**Frescura**: si el origen es `DD-<nivel>-Google-<anio>.xlsx` con más de **6 hs**
(`EDAD_MAX_HORAS`; `FORZAR_WEB=1` fuerza), se re-descarga y aplana automáticamente con
`herramientas/actualizar_origenes_web.py` (export Google → fórmulas a valores: Dirección/Localidad
quedan como texto). Con el local fresco no se toca la red. Los orígenes no web (históricos,
consolidado, `_simu`) no tienen chequeo de edad.

**Escenario condicional de horarios (2026-12-29)**: `FRANJAS_LIBRES="VIE 16:00-18:00 MS0004"
(varias separadas por coma)` descarta esas franjas ocupadas SOLO para esa corrida — el filtro P3
y las anclas derivadas usan el horario simulado, y las salidas llevan sufijo `_cond` (ej.
`27TI_IAF_..._comb_vivo_cond.xlsx`). `horarios_ocupados.md` NO se toca: la fuente única manda;
el condicional es un escenario de corrida (ej. franja que la escuela puede liberar por cambio de
horario). Entrada inválida corta con mensaje claro.

Genera `salidas/27TI_<CODIGO>_<TAG>_comb_vivo[_sim].xlsx` con: leyenda A1 (elegibles, escuelas,
cursos, combinaciones con desglose), cursos elegibles arriba y catálogo de combinaciones abajo
(las de a 1 no se listan). Prefijo `27TI` = año de la celda A1 del origen + sigla del acto
publico tomada de A1 (iniciales del titulo sin "Vacantes" ni el año: era "Destino Definitivo"
→ `DD`, hoy "Titular Interino" → `TI`); fallback `DD` ante encabezado inesperado. El sufijo
`_sim` solo aparece con `EXCL_CURSOS_SIM=refs` (simulación no permanente que quita cursos).
El markdown ya no se genera: el `_vivo.xlsx` contiene todo (decisión 2026-12-15). **Columna
"Traslado" (2026-12-17)**: en el bloque de cursos, tiempo estimado domicilio→escuela con recargo
de tráfico urbano ×2 (`coordenadas` de `entradas/escuelas_coords.json`; sin coords = celda vacía
y aviso en pantalla).

**Consulta en vivo (PASO 4)**: en cada corrida el pipeline genera el `_vivo.xlsx`: una sola hoja
con los cursos elegibles arriba (columna **"Tomado"** para marcar con cualquier caracter los
cursos llevados por otros, y columna **"Dirección"** como recordatorio de la escuela de cada
curso) y todas las combinaciones abajo con una **columna de estado** calculada con funciones
nativas de planilla (SUMPRODUCT+FIND, sin macros ni autofiltro): muestra `TOMADO` en cada grupo
que incluye un curso marcado. Las marcas se conservan entre corridas. Quitar cursos nunca crea
combinaciones nuevas (factibilidad pairwise), por lo que filtrar es suficiente y barato.

**Respaldo automático**: en cada corrida queda `entradas/respaldo-<tag>.xlsx`, copia COMPLETA
del origen usado (todas las columnas y formatos; última versión por origen).

**Regresión**: `python herramientas/prueba_regla_ocupacion.py` (con el Python 3.11) valida la
regla de ocupación y el sufijo `_sim`; falla con exit ≠ 0 si la regla se rompe.

`herramientas/coords.py` + `entradas/escuelas_coords.json`: **fuente única de coordenadas** (DRY).
Resuelve los enlaces "Ubicación en Maps" de los orígenes una sola vez (haversine para distancias;
supuestos calibrables arriba del módulo: `KM_POR_HORA=40`, `MIN_BASE=3`, `RECARGO_TRAFICO=2.0`).
Los enlaces que no exponen coordenadas se aportan a mano (entradas `modo: usuario`). CLI:
`python herramientas/coords.py [--verificar COD1,COD2] <origenes.xlsx>` (verificar lista escuelas
de elegibles sin coordenadas).

`herramientas/generar_agenda.py` regenera `horarios_ocupados.xlsx` (STANDARD confirmado:
tres hojas — `Agenda`, `Cuadro` y `Distancias`, esta última derivada automáticamente de
`horarios_ocupados.md` + `escuelas_coords.json`). Desde 2026-12-19 el pipeline la regenera
automáticamente cuando el `.md` es más nuevo; a mano (con el Excel cerrado):
`python -X utf8 herramientas/generar_agenda.py [PASO]`.

El pipeline además **avisa si el consolidado quedó viejo** (más antiguo que alguna planilla
Google local); regenerar con `python -X utf8 herramientas/consolidar.py`.

**Limpieza automática del crudo**: salta las filas de notas del encabezado; excluye con causa
visible las **vacantes en ROJO** (cubiertas, marca del operador), las filas con **"Cierre de
curso"** en Docente Designado y las de horario ilegible. **El crudo manda**: no se heredan
correcciones manuales previas — cualquier corrección de dato futuro se documenta explícitamente
en `reglas.md` con confirmación del usuario. Filas con PID pero **sin Referencia legible**
(planilla TI) se saltan con aviso visible en stdout. El parser de horarios (PASO 1)
tolera los formatos que deja cada operador de carga (`hs` pegado, coma/punto decimal, `920` =
9:20, guion como rango, sesiones dobles en una celda, espacios en los minutos); los horarios
**siempre vienen en pares inicio/fin** y se emparejan en orden.

## Archivos

### Raíz (documentación y reglas)

| Archivo | Contenido |
|---|---|
| `reglas.md` | Reglas completas, hallazgos y pendientes |
| `horarios_ocupados.md` | **Fuente única** de los bloques ocupados (día, horario, escuela) |
| `entradas/escuelas_coords.json` | **Fuente única de coordenadas** (domicilio + escuelas; lat/lng por código, `modo: auto` desde enlaces goo.gl o `modo: usuario` aportadas a mano) |
| `ejemplo_formato_cuadro.md` | Plantilla del formato de tabla |
| `especificacion_pares_c3z_sin_mier_jue.md` | Especificación C3Z (S1-S22) |
| `especificacion_nti_con_reglas_generales.md` | Especificación NTI con selección (S1-S25) |

### `entradas/` (datos de entrada — no modificar)

| Archivo | Contenido |
|---|---|
| `DD-Secundaria-Google-2026.xlsx` | **Fuente de verdad local (Secundaria)** — export Google completa, con textos (fórmulas aplanadas) |
| `DD-Adultos-Google-2026.xlsx` | **Fuente de verdad local (Adultos)** — idem |
| `DD-Tecnica-Google-2026.xlsx` | **Fuente de verdad local (Técnica)** — idem; rama aún no procesada |
| `DD-Google-2026.xlsx` | **Unificado — SOLO A PEDIDO o si la web de alguna rama no está accesible** (respaldo). Duplica las ramas; no usar como fuente primaria (ej.: regenerar NTI desde él produce el mismo vivo que desde Secundaria-Google, verificado 2026-12-18) |
| `respaldo-<tag>.xlsx` | Respaldo automático por corrida (copia completa del origen usado) |
| `DD-Secundaria-2026.xlsx` | Origen Secundaria histórico (copias limpiadas a mano) |
| `DD-Secundaria-2026_simu.xlsx` | Copia para simulaciones de disponibilidad |
| `DD-Adultos-2026.xlsx` | Origen Adultos histórico |
| `DD-IAF-2026.xlsx`, `DD-NTI-2026.xlsx`, `DD-c3z-2026.xlsx` | Orígenes de una asignatura (etapa vieja) |
| `DD-Secundaria-2026-ant.xlsx` | Versión limpiada a mano, superada (referencia histórica) |
| `DD-consolidado-2026.xlsx` | **Consolidado**: fusión de los orígenes con campo Rama — regenerar con `consolidar.py` |

Los enlaces de las planillas Google del operador están en `reglas.md`; actualizar las copias
locales con `python herramientas/actualizar_origenes_web.py` (descarga + aplanado de fórmulas).
Las planillas online son la **fuente de verdad**; si no están disponibles se procesa con la
copia local disponible (archivos históricos = útil para análisis y cortes históricos).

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

### Era web (2026-12-15): orígenes Google del operador, lote y regla de ocupación

- **Orígenes con textos**: la export Google trae Dirección/Localidad como fórmulas VLOOKUP a la
  hoja `Soporte` que no viaja en la export — `actualizar_origenes_web.py` las aplana a valores.
- **Verificaciones independientes APROBADAS (gentle-ai-verify)**: refactor en lote (equivalencia
  fila a fila vs git HEAD) y regla de ocupación (4/4 puntos).
- **NTI**: 39 cursos → 6 elegibles (3436, 3438, 3439, 3440, 3451, 3464) → 47 grupos (máx 5);
  los 6 cursos con CUIL cargado por el operador caen ocupados (3430, 3431, 3433, 3446, 3448,
  3449) — ninguno era elegible.
- **C3Z (Adultos-web)**: el operador cargó CUILs nuevos en 10 cursos (9020, 9021, 9029, 9030,
  9031, 9033, 9034, 9035, 9036, 9043) → elegibles 11 → **4** (9026, 9027, 9045, 9046), 7 grupos.
- **FQA (Técnica-web)**: 11 cursos → 1 elegible (6043) — las franjas ocupadas con ubicación
  aplican (un solo docente postulante).
- **Auditoría de disponibilidad 3 ramas**: filas con solo una de las dos celdas (CUIL/Docente)
  existen: Secundaria 4, Adultos 36 (`POSIBLE CIERRE`), Técnica 1 — con la regla general todas
  ocupan salvo que el operador las libere.
- **FQA regenerado con reglas vigentes**: 12 elegibles / 479 grupos desde el consolidado
  (pendiente histórico cerrado).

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

### Planilla Secundaria 2026 (`DD-Secundatia-2026.xlsx`) — multi-asignatura, HISTORIAL

Seccion historica (reglas de esa época, ya superadas: hoy manda el piloto de ponderacion de
`reglas.md`; MS0007 vale en TODOS los turnos desde 2026-12-17). Se conserva por trazabilidad de
incidentes y decisiones. Totales por
asignatura: `salidas/cursos_por_asignatura.xlsx`.

- **FIS**: 8 cursos → **0 elegibles** (4 por escuelas excluidas, 4 por franjas de viernes).
  Primer análisis multi-asignatura; motivó guardar el detalle de caída por curso.
- **NTI Secundaria**: 6 elegibles → 47 grupos (máx 5). **3438 revivió** gracias a las franjas
  con ubicación; **3449 cayó por gap de 25'** < 30 a una franja en escuela distinta — ese caso
  fijó la regla de que el chequeo contra franjas exige separación, no solo ausencia de solape.
- **IAF Secundaria**: 9 elegibles → 119 grupos. **Incidente resuelto**: una corrida previa dio
  10 elegibles por no aplicar bien la regla MS0007-solo-diurna (regla OBOLETA: eliminada
  2026-12-17, MS0007 vale en todos los turnos) al curso 5790 (LUN 20:20-22:10);
  detectado al comparar contra el archivo IAF viejo, corregido y regenerado.
- **MTM** (materia de bajo puntaje del usuario — catálogo preparatorio): 128 cursos → 10
  elegibles → 53 grupos (máx 4; las exclusiones de MS0027 y MS0050 retiraron 2 cursos y
  redujeron de 73 a 53). **Incidente resuelto**: 5 cursos con horarios ilegibles motivaron el
  parser v2 (pares inicio/fin, separador libre) y la regla de seguridad de datos. Quedan 4
  cursos candidatos a revivir cuando haya tiempos reales de traslado (gaps de 15' y 25').
- **Cursos esperando traslados reales**: 5785, 5787, 5826 (gap 15' a MS0005) y 3449 (gap 25' a
  MT0003) — 3 mediciones de distancia los revivirían.

## Ponderacion de escuelas (PILOTO ACTIVADO 2026-12-18)

Reemplaza a la lista manual de escuelas excluidas (congelada como referencia en `reglas.md`).
Reglas completas: seccion "Ponderacion de escuelas" de `reglas.md`; doc de implementacion en
`odd/tasks/piloto-ponderacion-escuelas.md`. Resumen operativo:

- **Banda base**: haversine domicilio->escuela (VERDE <3 km, AMBAR 3-5, ROJO 5-7, ROJO+ >7);
  la calcula `coords.py`.
- **Banda efectiva**: campo opcional `banda_efectiva` por escuela en `entradas/escuelas_coords.json`
  (default: igual a la base). Es la que usan todos los calculos. Declaradas hoy: DM0458 y MS0006
  AMBAR, MS0071 y MS0082 ROJO.
- **Excluidas**: efectiva ROJO/ROJO+. Sin coordenadas: entran sin exclusion y el pipeline pide
  aportar coords (aviso en stdout).
- **Rehabilitacion via ancla** (nivel curso): escuela rojo/rojo+ a <=1550 m de un ancla (escuela
  con franja ocupada que no sea debil; hoy DM0461, MS0005, MS0009, MS0004; MT0003 es debil y no
  ancla) con enganche ese dia (muertos <60' o efectivas >=3x muertos). Queda marcada en stdout.
- **Columna Banda** en el bloque de cursos de cada vivo (`*_comb_vivo.xlsx`).
- **Pendiente**: via "dia rentable" (>=3 h en zona sin ancla operando) a nivel combinacion.

## Notas técnicas (puntos no triviales del codigo)

Decisiones de implementacion que no se deducen de leer el codigo por primera vez, documentadas
para que queden constancia de los puntos técnicos aplicados (ronda 3, 2026-12-19).

### Memoización de coordenadas (`coords.py`)

La memoización (memoization) es guardar el resultado de un cálculo costoso la primera vez que
se hace y reutilizarlo en las siguientes llamadas con la misma entrada, en lugar de recalcular.
En `coords.py` aplica a tres funciones cuyo resultado NO cambia dentro de una corrida:

- `cargar()`: memoizado por PROCESO (`_DATOS_CACHE`) — el JSON de coordenadas se lee y parsea
  una vez por ejecución, no una por asignatura del lote. `guardar()` re-sincroniza el cache
  (misma identidad de dict), así escribir el JSON no invalida nada innecesariamente.
- `banda_efectiva(esc)`: memoizado por ESCUELA (`_BANDA_CACHE`) — el haversine contra el
  domicilio se calcula una vez por escuela por corrida, no una por fila de curso.
- `zona_ancla(esc, anclas, radio)`: memoizado por (escuela, anclas, radio) (`_ZONA_CACHE`) —
  las distancias a cada ancla solo dependen de coordenadas, no de las sesiones del curso.

El detalle fino es la **validación por identidad**: cada entrada del cache guarda la pareja
`(dict_de_datos, resultado)` y se reutiliza solo si `hit[0] is datos` (mismo objeto en memoria).
Si el JSON se re-carga (nuevo objeto), la identidad no coincide y se recalcula: nunca se
devuelve un valor calculado contra coordenadas viejas. Trade-off: se gasta memoria para ahorrar
tiempo; con cientos de escuelas y números flotantes, el canje es trivial.

### Haversine y su rol en el piloto

El haversine es la fórmula que calcula la distancia entre dos puntos de la Tierra por sus
coordenadas (lat/lng), tratando la Tierra como esfera de radio ~6371 km: la distancia "en
línea recta" sobre la superficie (ortodrómica), sin rutas ni calles. En el proyecto es
`haversine_km` de `coords.py`.

- **Para qué se usa**: clasificar la banda base de cada escuela (VERDE <3 km, ÁMBAR 3-5,
  ROJO 5-7, ROJO+ >7 al domicilio) y las zonas de ancla (escuela a <=1550 m de un ancla).
  "Un haversine por escuela" = un cálculo de distancia por escuela evaluada; con el memo,
  una vez por escuela y corrida.
- **Para qué NO se usa**: como tiempo de viaje real. La distancia por línea recta no es la
  distancia por calle ni el tiempo de traslado: encima del haversine hay un modelo
  (`traslado_min`: velocidad media + demora base + recargo de tráfico urbano), y la regla
  general de factibilidad sigue siendo el gap de 30' uniforme con excepciones `CERCANIAS`
  cargadas a mano. El haversine alcanza para decidir exclusión por banda; no para cronometrar
  un viaje.

### Pipeline import-seguro (`pipeline_asignatura.py`)

Importar `pipeline_asignatura` NO lee argv, NO ejecuta subprocess y NO imprime: toda la
configuración de ejecución (códigos, origen, tag, simulación) vive en `_configurar(argv)` y los
efectos de arranque (regeneración de agenda, aviso de consolidado viejo) en
`_avisar_agenda_y_consolidado()`, ambos invocados SOLO desde `main()`. Esto permite que otras
herramientas (ej. `coords.py --verificar`) importen funciones del pipeline con sus propios
argumentos. Contrato: si se agrega un efecto de arranque nuevo, va en esas funciones, no a
nivel de módulo.

### Generación de combinaciones: backtracking con poda y memo de compatibilidad

El catálogo de combinaciones no enumera 2^n subconjuntos: `generar_catalogo` (ronda 2, C1)
construye grupos por backtracking con poda (un curso incompatible con el grupo en construcción
corta la rama entera) y memoiza la compatibilidad par a par (`compat`), que es la operación
más repetida. La equivalencia contra la enumeración completa se verificó con salida idéntica
(18 cursos sintéticos: 0.16s -> 0.00s).

### Politica única de correcciones de dato

La decisión de aplicar o ignorar una corrección vive en UNA función (`correcciones.aplicar_
correcciones`): una corrección SOLO repara días ilegibles o sin dato; si el día tiene sesión
legible, manda la planilla y la corrección se avisa ignorada en pantalla. El pipeline y el
consolidado aplican el resultado cada uno a su estructura, pero NUNCA deciden por su cuenta.

### Salvaguarda de orden canónico de días

El origen se acepta solo con los días completos y en orden LUN..SAB (`origen.cols_dias_hdr`,
compartida por pipeline y consolidar). El indexing por posición depende de ese orden: ante un
origen futuro que salte o reordene un día, el pipeline corta con mensaje claro en vez de
devolver salidas mal etiquetadas. Es fail-fast a propósito.

### Entorno de ejecución

- Python **3.11** (con `openpyxl` instalado): `C:/Users/USER/AppData/Local/Programs/Python/Python311/python.exe`.
  El `python` default del PATH (3.14) NO tiene openpyxl.
- Lint: `ruff` (convención de imports ordenados I001 activa).

### Fuentes únicas de la ronda 4 (2026-12-19)

Auditoría DRY ronda 4: los últimos puntos duplicados quedaron unificados.

- **Solape y hueco entre franjas**: `horarios.solapan(a1,b1,a2,b2)` y `horarios.hueco(...)`
  son los únicos predicados del proyecto (antes repetidos en `compat`, P3, `rehabilita_via_
ancla` y `n_empalmes` del pipeline). Dos franjas que se tocan borde a borde NO se solapan.
- **Traslado mínimo entre escuelas**: `MISMO_EDIFICIO`, `CERCANIAS`, `gap_min()` y `grupo_de()`
  viven en `coords.py` (datos de geografía junto a banda/zona), no en el pipeline.
- **PID de asignatura**: `origen.pid_de_celda(valor, fallback_crudo=False)` — única regex;
  la política ante celda sin paréntesis la declara cada consumidor (pipeline: texto crudo
  + upper propio; consolidar: ''). La divergencia es visible, no silenciosa.
- **Red**: `red.curl(args)` es la única vía de curl (subprocess) del proyecto; la usan
  `coords.resolver_enlace` y `actualizar_origenes_web.principal`.
- **Importabilidad total**: `actualizar_origenes_web.principal(argv)` (rc 0/1, errores a
  stderr) y `generar_agenda.main(argv)` aceptan argumentos y devuelven código de salida; el
  pipeline los llama por import (agenda con import diferido) en vez de `subprocess` — sin
  proceso nuevo ni re-import de openpyxl por corrida. La validación de descarga reusa el
  workbook que abre (`abrir_xlsx_valido_bytes`): los mismos bytes pasan de 3 parses a 2.
- **Memoización ampliada**: `traslado_txt` se suma a `banda_efectiva`/`zona_ancla` (mismo
  criterio de identidad de datos). El lote ALL usa índice O(1) por PID (`_indexar_por_pid`).
- **`.ruff.toml`**: `src = ["herramientas"]` declara el paquete first-party; la convención
  de imports del proyecto (grupo local separado) queda válida sin tocar imports.

### Fuentes únicas de la ronda 5 (2026-12-20, verificación independiente + judgment day APPROVED)

- **Criterio de parseo por celda**: `horarios.sesiones_de_celda(c)` es la única fuente de
  la secuencia tiene_digitos → hm_celdas → rango_valido, con estados 'sin_dato' / 'sin_
digitos' / 'ok' / detalle de ilegible. `normalizar_dia` y `pipeline.cargar_origen` la
  consumen (bookkeeping de dudosos/legibles preservado, incl. una entrada por rango malo).
  Regresión permanente: `herramientas/prueba_sesiones_celda.py`.
- **Clasificación roja > cierre**: `origen.clasificacion_base(es_roja, docente)` unifica el
  orden; el vocabulario de salida sigue siendo de cada consumidor (causas técnicas vs Title
  Case, decisión documentada).
- **Aviso de corrección ignorada**: `correcciones.avisar_correcciones_ignoradas(ref, dias)`
  — texto único compartido por pipeline y consolidar (antes duplicado verbatim).
- **Política de 'día legible' unificada** (judgment day JD-J-002): legible = solo sesion
  parseada y válida ('ok'); texto sin horario ('sin_digitos') y celda vacía son REPARABLES
  por la corrección, igual criterio en pipeline y consolidar (antes divergían).
- **Degradación de la agenda** (judgment day JD-J-001): si la regeneración automática falla
  (p.ej. Excel abierto con `horarios_ocupados.xlsx` → PermissionError), el pipeline avisa y
  CONTINÚA con la agenda vieja en vez de abortar la corrida.
- **Convención de nombres de orígenes**: `origen.nivel_web_de()`, `tag_de_origen()` y
  `nombre_origen_web()` son la única fuente de `DD-<Nivel>-Google-<anio>.xlsx` (parseo del
  nivel, tag de salida, construcción del nombre y del patrón de glob). Antes vivía en tres
  lugares (regex de tag del pipeline, frescura web, f-strings de `actualizar_origenes_web`).

## Pendientes generales

- Traslados por par de sedes: parcialmente resuelto (coords cargadas; excepciones `CERCANIAS` con
  traslado 10'). Fuera de esos pares sigue 30' uniforme. **Siguen cayendo por gap los 4 cursos del
  limbo del historial** (5785 y 5787 @ MS0003, 5826 @ MS0075 hacia MS0005; 3449 @ MS0037 hacia
  MT0003): las coordenadas cargadas confirmaron que NO son cercanas a esas sedes (MS0003 esta a
  5,8 km de MS0005), asi que no reviven salvo que el usuario defina nuevos pares de cercania.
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
