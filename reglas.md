# Reglas y estado del análisis — DD-c3z-2026.xlsx

Última actualización: cierre de sesión (retomar desde acá).

## Contexto
- Archivo: `DD-c3z-2026.xlsx` (hoja "Hoja1"), 24 filas con datos, 8 escuelas, zona (C3Z).
- Cada fila = UN CURSO (oferta laboral docente). Una fila con 2 días = 2 sesiones semanales.
- La selección de ofertas se hace por turno y no se conoce de antemano cómo se desarrollará:
  se necesita agrupar cursos para ir la MENOR cantidad de veces a los establecimientos.
- Al elegir, un curso de una combinación puede estar ya tomado y el otro no: las combinaciones
  son menús independientes, no paquetes obligatorios.

## Reglas de factibilidad (conformadas)
1. **Formato de horarios inconsistente**: asumir lo razonable al normalizar (`:`, `.`, `,`, `HS`, sin separador). Confirmado OK.
2. **Mayúsculas/direcciones**: irrelevantes, son domicilios de establecimientos. Solo filas con datos.
3. **Error conocido**: curso 9026, lunes `18:30 A 18:05` → se asume `18:30–19:05` (validado por el usuario). **Reconfirmado 2026-12-13** para el nuevo origen `DD-Adultos-2026.xlsx` (el crudo nuevo repite el mismo dato anómalo); la corrección vive en `CORRECCIONES` del pipeline y reemplaza la exclusión por seguridad.
4. **Curso con horario partido en una celda**: 9033 = "18:30 a 19:05 y de 21,35 a 22,10" (2 sesiones el mismo día, VIE).
5. **Cursos excluyentes** (ej. 9034 y 9035: idénticos, VIE 19:50–21:00, 0461) — solo uno puede tomarse. Procedimiento confirmado: cada uno puede aparecer en el listado como alternativa (los grupos son menús independientes), pero **ambos juntos nunca forman una combinación válida** — el solape estándar ya lo impide, sin regla extra. Hoy es informativo (0461 está excluida); queda situado para cualquier caso futuro de cursos excluyentes.
6. **Misma sede, mismo día**: sesiones contiguas permitidas (fin = inicio, sin traslado). Solapamiento prohibido.
7. **Sedes distintas, mismo día**: mínimo **30 min** de traslado (aproximación uniforme; luego se afinarán tiempos reales por par de sedes). Más tiempo no penaliza.
8. **Tiempos muertos en la misma sede**: permitidos, sin tope definido aún (pendiente definir máximo aceptable).
9. **Escuela 0465** (cursos 9037–9040, "POSIBLE CIERRE"): la regla del comodín fue ELIMINADA
   (2026-12-15). Con la regla general de disponibilidad, `POSIBLE CIERRE` en Docente Designado
   ocupa el curso: 9037–9040 caen como ocupados.
10. **Escuela 0461** (cursos 9033, 9034, 9035): la exclusión por distancia fue revertida
    (2026-12-15, vuelve al catálogo); hoy esos cursos están ocupados por CUIL cargado en la web.
11. **MIÉRCOLES ACTIVO** (fue excluido y se reactivó): los grupos pueden incluir sesiones de miércoles; el patrón preferido del usuario son grupos tipo 9022+9042+9043+9044 que abarcan varios días, incluido el miércoles.
12. Todos los cursos tienen el mismo peso (aún).

## Objetivo de agrupamiento
- Combinaciones de 2 o más cursos que **minimicen días y traslados**.
- No hay orden de selección: es un AGRUPAMIENTO minimizando tiempos de traslado, tiempos muertos y respetando el mínimo entre sedes.
- Ranking usado: días → traslados → minutos muertos.

## Datos por curso (sin 0461; 21 cursos)
- 0456 (9022–9027), 0458 (9029, 9030), 0465 (9037–9040): 2 sesiones/semana de 35'.
- 0460 (9031, 9032): 1 sesión/semana de 75'.
- 0464 (9036): 1 sesión/semana de 70'.
- 0466 (9041–9044), 0467 (9045, 9046): 2 sesiones/semana de 40'.
- Duración por sesión: dato informativo, aún SIN ponderar en el ranking.

## Hallazgos clave
- Máximo teórico de cursos simultáneos (con 0461): 7.
- Sin 0461: los grupos grandes pasan por el bloque 0456 (9022+9023+9026+9027), que fija ~240' de muertos semanales (50'+35' LUN + 155' MAR).
- Ruta alternativa sin el "muro" del martes: usar 9025 (LUN+MIER) como puente → 6-7 cursos con ~175' no productivos.
- Clústeres naturales: LUN+JUE (0456 ↔ 0466) y MIER+VIE (0460/0464/0458).
- Grandes generadores de muertos: MAR 0456 (155'), LUN 0456 (120'), interno de 9033 (150', excluido).

## Formato de presentacion (estandar fijado)
- Tabla tipo cuadro (ver `ejemplo_formato_cuadro.md`): Grupo | Dias | Costos por dia | No productivo | Sesiones.
- Columna "Sesiones": TODAS las sesiones del grupo en orden cronologico (por dia de la semana y, a igual dia, por horario), formato `LUN 18:30-19:05(0456)` con el **codigo resumido de ESCUELA** entre parentesis (no el codigo de curso).
- Costos por dia: `X'm` = minutos muertos en sede, `Y't` = traslados (30 min c/u), `0` = dia limpio.
- No productivo = muertos + traslados x 30, por semana.
- Orden de listados (VIGENTE): más cursos primero, luego menor cantidad de dias involucrados, luego
  **más empalmes plenos** y luego **más empalmes con traslado**, ambos antes que NP (decisión
  2026-12-14). Niveles de la columna **Empalmes** del catálogo:
  - **Pleno** (sin sufijo): sesiones consecutivas sin traslado — misma escuela, mismo edificio, o
    empalme con franja ocupada de escuela/edificio compartido. Horario agregado sin traslado.
  - **Con traslado** (`Nt`): conexión con gap exactamente igual al traslado corto minimo (10',
    escuelas cercanas), contra franja ocupada o entre cursos: sin tiempo muerto, solo el traslado
    corto. Un hueco de 30' exactos con escuela lejana es lo normal y NO se destaca.

## Archivos generados- `combinaciones_final.md` — informe consolidado: criterios, tabla de cursos, top 10 por tamaño (2 a 7) con detalle horario y costos por día, cuadro destacado de referencia.
- `agrupamientos_sin_0461.md` — catálogo de grupos 2-7 con costos por día (m = muertos, t = traslados ×30').
- `agrupamientos_sin_0461_sin_miercoles.md` — catálogo intermedio (15 cursos, miércoles fuera; superado).
- `agrupamientos_con_miercoles.md` — catálogo VIGENTE: 21 cursos, miércoles activo, columna "Miércoles" marcando [M] los grupos con sesión ese día, más top de grupos con miércoles por tamaño.
- `pares_todos_ordenados.md` — los 140 pares (21 cursos, con miercoles) ordenados por dias y NP.
- `pares_sin_mier_jue.md` — VIGENTE: 14 pares del escenario sin miercoles/jueves, con sesiones cronologicas y escuela entre parentesis.
- `ejemplo_formato_cuadro.md` — plantilla del formato de tabla preferido por el usuario.
- `agrupamientos.md` — catálogo completo ANTERIOR (incluye 0461; quedó superado).
- `combinaciones.md` — catálogo completo ANTERIOR (pares/tríos/cuartetos por compacidad; superado).

## Horarios ocupados (GENERALES — todas las asignaturas)
Aplican a CUALQUIER análisis (C3Z, NTI, IAF, Secundaria o futuros). Viven en `horarios_ocupados.md`,
que es la fuente: bloques con día, horario y **escuela donde está el docente** (suelen cambiar poco; el
usuario los ajusta ahí y los análisis se regeneran bajo pedido).

Regla de factibilidad (confirmada):
- El **solape estricto es excluyente** entre sesiones de cursada, y entre una sesión y una franja ocupada
  **de escuela distinta** (implicaría estar en dos lugares a la vez).
- **Misma escuela**: terminar justo cuando empieza la franja, o empezar justo cuando termina, es viable
  (empalme en sede, sin traslado) — igual que el empalme permitido entre dos cursos de la misma sede.
- **Escuelas distintas**: exigir gap ≥ 30 min. **Solo el traslado es relajable**. El solape de tiempos ocupados nunca se relaja.
- **Matriz de cercanía (cargada 2026-12-14, usuario)**: en vez de tiempos reales para todos los pares,
  se mantiene 30' uniforme y se cargan excepciones en `pipeline_asignatura.py`:
  - `EXCL` nuevas: **DM0455, DM0457** (nivel general).
  - `MISMO_EDIFICIO` (traslado 0, empalme viable): DM0459-DM0465-MS0005 (Rawson 4541, PSM);
    MS0001-DM0456 (Maestro Gonzalez N.7, Merlo); DM0466-MS0016 (Rosas e/ Jujuy, Merlo).
  - `CERCANIAS` (traslado 10'): MS0075-MS0006, DM0456-MS0025, MS0013-MS0005, MT0004-MS0005,
    MT0004-MS0001, MS0046-MS0048, MS0045-MS0048. **La cercanía se extiende automáticamente a los
    hermanos de edificio** (ej.: MS0013 vale también contra DM0459/DM0465; MS0025 contra MS0001;
    MT0004 contra DM0456). MT0004 aún no tiene ofertas ni franjas: queda situada para el futuro.
  Todo par ausente sigue con 30'.
- **Simulación de gap**: para probar "¿qué pasaría con traslado de X minutos?" se corre una copia
  temporal del pipeline con el gap cambiado; las salidas oficiales se regeneran siempre con la regla
  vigente (30' + `CERCANIAS`).
- Los traslados entre las propias franjas del docente también suponen ≤ 30 min (confirmado: MAR
  MS0005 12:30 → MT0003 13:00).

## Vacantes y datos (reglas de entrada cruda)

- **El crudo manda**: `DD-Secundaria-2026.xlsx` es la fuente única (tal como llega del operador
  autorizado); no se heredan correcciones manuales previas. Correcciones futuras de dato solo con
  confirmación explícita del usuario, documentadas acá.
- Se excluyen con causa visible: vacantes en **ROJO** (cubiertas), filas con **"Cierre de curso"**
  en Docente Designado, horarios ilegibles.
- Referencia histórica: `DD-Secundaria-2026-ant.xlsx` (versión limpiada a mano, superada).

## Pendientes (para retomar)
1. ~~Definir tope de minutos muertos aceptables~~ — el techo de 180 min/día fue RETIRADO por el usuario; los tiempos muertos largos son válidos y se informan.
2. Ponderar por duración de sesión (hoy es dato, no ranking). Métrica candidata: cursada por minuto no productivo.
3. Tiempos reales de traslado por par de sedes (hoy: 30 min uniforme). El usuario indica que hay escuelas a MENOS de 30 min entre sí: la aproximación uniforme las penaliza de más. Faltaría afinar cuáles pares de sedes quedan cerca y permitirles menos separación.
4. Geografía real de las sedes para ordenar dentro de cada día.
5. Índice por curso (curso → sus mejores combinaciones) para consulta en vivo.
6. **Criterio de acumulación de cargos** (planteado por el usuario 2026-12-17, pendiente de modelar): al acumular 2 cargos con empalme de poco tiempo de espera, la distancia se JUSTIFICA — ir UNA vez a una escuela lejana puede convenir más que ir 3 veces a una cercana (ej. usuario: 1 viaje a DM0461 vs 3 viajes a MS0001). Es una situación poco frecuente y matemáticamente difícil de estimar: requeriría ponderar frecuencia de viajes por sede dentro de una combinación, no solo distancias por par. Revisar cuando se aborde la ponderación de catálogos.
    - **Matices del usuario (2026-12-17, caso 5790 @ MS0007)**: escuela "lejana pero no tanto"; se justifica porque es UN solo viaje semanal que cubre 2 cursos. NO se justificaría si la escuela estuviera más lejos, o si la cursada durara menos de 3 horas sin tiempos muertos. Variables en juego: distancia (moderada), frecuencia de viajes (baja, por acumulación de cursos en el mismo viaje) y duración/bloque de la permanencia. Cualquier modelo futuro de justificación de viaje debe considerar esas tres.
7. Horarios ocupados: ver sección propia arriba — REGLA GENERAL para todas las asignaturas; el usuario los ajustará según cambien sus compromisos.
    - **Regla permanente (2026-12-15):** `horarios_ocupados.md` SOLO se modifica por orden directa del usuario. Los CUIL cargados en la web son evidencia de ocupación de cursos, nunca fuente de horarios ocupados del docente. Si se detecta el CUIL del usuario (20217355827) en cursos que el usuario no informó, NO actualizar horarios ocupados: informarlo de inmediato como dato importante (integridad de datos: sus datos primero). La coincidencia de prefijo/dígito verificador al enmascarar CUILs no es prueba de identidad — verificar el valor completo.
7. Escuelas lejanas: se acumulan a medida que el usuario las detecta — REGLA GENERAL acumulativa, 33 escuelas MS/MT (DM0461 fue readmitida el 2026-12-15 y confirmada fuera de exclusiones el 2026-12-17):
   - **La lista vigente es la del codigo**: constante `EXCL` en `herramientas/pipeline_asignatura.py`. Esta lista en el doc es informativa y puede quedar atras — ante discrepancia, manda el codigo.
   - Lista completa: MS0002, MS0008, MS0015, MS0023, MS0027, MS0028, MS0029, MS0031, MS0032, MS0033, MS0036, MS0038, MS0040, MS0043, MS0047, MS0050, MS0053, MS0054, MS0056, MS0058, MS0059, MS0062, MS0064, MS0065, MS0071, MS0072, MS0073, MS0077, MS0080, MS0081, MS0082, MS0083, MS0084 (agregadas por el usuario: MS0027, MS0050, MS0032, MS0081). **DM0461 y MS0007 NO están excluidas** (usuario 2026-12-17: quitadas de las excluidas por distancia; DM0461 ya habia sido readmitida el 2026-12-15). MS0007 participa en TODOS los turnos (la restriccion solo-diurna quedo sin efecto).
  - **MS0007 y DM0461 son el mismo establecimiento físico** (Curupaytí 714, Merlo — confirmado por el usuario 2026-12-17): para traslados cuentan como MISMA sede (empalme en el borde viable, gap 0); registadas en MISMO_EDIFICIO del pipeline y con coordenadas compartidas en escuelas_coords.json. **POLÍTICA (2026-12-17): mientras el usuario tenga cursos tomados en esa escuela, SIN ningún tipo de exclusión** (ni distancia, ni turno, ni comodines); si el viaje se justifica lo valora el usuario — un empalme con cero tiempos muertos lo justificaría aún más. No re-agregar exclusiones sin orden directa.

## Consolidado de vacantes (REGLA GENERAL, 2026-12-13)
- `herramientas/consolidar.py` fusiona TODOS los archivos origen DD-*-2026.xlsx en
  `entradas/DD-consolidado-2026.xlsx`: una fila por vacante, campo **Rama** (Secundaria / Adultos),
  horarios normalizados a `HH:MM-HH:MM` por día, estado calculado (Disponible / Cubierta (roja) /
  Cierre de curso / Horario ilegible / Sin horario), orden por Referencia creciente sin ids
  repetidos (hoy Secundaria 3100-5999 y Adultos 9000-9317, sin colisiones).
- Uso: verificación manual puntual del usuario, no insumo del pipeline.
- Las CORRECCIONES de dato se mantienen sincronizadas con pipeline_asignatura.py.
- **Regla de exclusividad de ramas**: al evaluar una asignatura (PID) que existe en más de una
  rama (hoy: CCS), el usuario debe indicar PARA CUÁL rama evalúa, porque son excluyentes: una
  misma asignatura de otra rama se realiza otro día por separado. Nunca mezclar vacantes de
  ambas ramas en un mismo análisis.

- **Orígenes de datos online (planillas Google del operador autorizado; 2026-12-15)**: el pipeline
  procesa directamente la export xlsx de las planillas publicadas, con la misma estructura que los
  archivos locales (encabezados fila 6, datos fila 7, col 21 = CUIL). Enlaces vigentes:
  - Secundaria: https://docs.google.com/spreadsheets/d/16PaJ8v-WLZJBpM36d4_FyoOWMbYo3qLmpwiUM07FLHs/edit?gid=0#gid=0
  - Adultos: https://docs.google.com/spreadsheets/d/1SzLRC6nLRhQTIJv2V6MFNG84qt_dlnie3U7SFd-0rak/edit?gid=0#gid=0
  (Enlaces informativos; **la lista funcional de URLs vive en `herramientas/actualizar_origenes_web.py`** — ante discrepancia, manda el codigo.)
  - Técnica (rama aún no procesada; disponible para análisis futuro):
    https://docs.google.com/spreadsheets/d/1GH9TXm1oE4y1LCKUSeouRGQYv554uuAdw5JjccuGLqM/edit?gid=0#gid=0
  Descarga: `curl -sL "<enlace>/export?format=xlsx&gid=0" -o entradas/DD-<nivel>-Google-<anio>.xlsx`.
  **Los archivos DD-<nivel>-Google-<anio>.xlsx son la copia local COMPLETA de la fuente de verdad
  (la web)**: se descargan SIN recortes ni limpieza (export integra, todas las columnas y filas) y
  son los que el pipeline debe procesar preferentemente; sus hermanos son Secundaria, Adultos y
  Tecnica. Las copias limpiadas/manipuladas quedan aparte con otro nombre (ej. DD-Secundaria-2026.xlsx).
  **Formulas aplanadas (2026-12-15)**: la export trae Direccion/Localidad y otras columnas como
  formulas VLOOKUP contra la hoja 'Soporte', que NO viaja en la export (solo 'Vacantes'): Excel
  las recalcula a vacio. Actualizar con `python herramientas/actualizar_origenes_web.py [Secundaria
  Adultos Tecnica]`: descarga y reemplaza cada formula por su valor cacheado (los TEXTOS quedan
  fijos en el archivo local).

- **Ejecución en lote y frescura (2026-12-15; decisión usuario)**: el pipeline acepta VARIAS
  asignaturas por corrida (`python herramientas/pipeline_asignatura.py FQA,NTI,C3Z <origen>` o
  `ALL` para todas las presentes en el origen) y parsea el origen UNA sola vez. Frescura: si el
  origen es `DD-<nivel>-Google-<anio>.xlsx` con más de 6 hs (configurable con EDAD_MAX_HORAS;
  FORZAR_WEB=1 fuerza), se re-descarga y aplana automáticamente antes de procesar; con el local
  fresco no se toca la red. Los orígenes no web (históricos, consolidado, _simu) no tienen
  chequeo de edad.
  Los archivos históricos son útiles para análisis: si la planilla online no está disponible o se
  necesita un corte histórico, se procesa con la copia local disponible (entradas/ guarda copias con
  y sin limpieza, ej. DD-Secundaria-2026_simu.xlsx). La export trae las referencias como float y el
  pipeline las tolera (`ref_int`). Salidas con prefijo `27DD` (año de la celda A1 del origen + DD).
  **Respaldo automatico (2026-12-15)**: en CADA ejecucion el pipeline copia COMPLETO el origen usado
  (todas las columnas y formatos, copia a nivel de archivo) a `entradas/respaldo-<tag>.xlsx` — una
  ultima version por origen; la version web es la fuente de verdad.

- **Franjas ocupadas y escuelas excluyentes: un solo docente (2026-12-15)**: el análisis modela HOY
  UN único postulante; `FR` (franjas ocupadas con ubicación, en `pipeline_asignatura.py` y
  `correcciones.py`) corresponde a SUS otros cargos y es la única franja vigente. Verificado en la
  primera corrida de la rama Técnica (FQA): las 10 caídas en P3 por franjas son correctas. Queda
  anotado como posibilidad futura manejar VARIOS docentes (múltiples juegos de franjas ocupadas y
  escuelas excluyentes por docente); hoy no hay mecanismo para eso.

- **Disponibilidad: curso ocupado (2026-12-15; REGLA GENERAL, reemplaza al método conservador)**:
  un curso está OCUPADO si tiene dato en **CUIL o en Docente Designado — basta UNA de las dos**
  (cae en P2 como `curso ocupado (Docente Designado y/o CUIL con dato)`). Regla permanente, sin
  excepciones: `POSIBLE CIERRE` en Docente Designado TAMBIÉN ocupa (se eliminó la regla del
  comodín 0465 el mismo día). `Cierre de curso` sigue cayendo en P0 con causa visible, y la
  vacante cubierta en ROJO también ocupa. Orden de reglas en P2: ilegible → ocupado → EXCL →
  MS0007. Auditoría 3 ramas (2026-12-15): filas con solo una de las dos celdas existen
  (Secundaria 4, Adultos 36, Técnica 1) — todas ocupan con esta regla. Impacto C3Z:
  elegibles 11 → 4 (9026, 9027, 9045, 9046).
  **Salvaguarda de orden de días**: `cargar_origen` verifica que los días del origen estén en
  orden canónico LUN..SAB (cualquier subconjunto, en orden); si un origen futuro rompe la regla,
  el pipeline corta con mensaje claro en vez de etiquetar mal las salidas.
  `no corresponde declarado por escuela`; `Cubierto por un titular...`); el texto de docente solo
  cubre la regla de `cierre de curso` (caen0). Auditoría 3 ramas (2026-12-15): Secundaria 4
  solo-docente/0 solo-CUIL; Adultos 36/0; Técnica 0/1 (ref 6012 CNT, ocupada por CUIL).

- **Ubicacion y rol del consolidado (2026-12-13; aclaracion posterior)**: `DD-consolidado-2026.xlsx`
  vive en **entradas/** junto a los archivos origen DD-*-2026.xlsx. Es el archivo de entrada comun a todas las ejecuciones: los proximos
  procesos (pipeline, analisis por asignatura) toman datos de ALLI, salvo pedido explicito del
  usuario de usar otro origen. Funciona como cache compartida: regenerarlo con
  `python -X utf8 herramientas/consolidar.py` cuando cambien los archivos DD-* origen.
