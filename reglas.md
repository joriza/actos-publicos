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
    MS0046-MS0048, MS0045-MS0048. **La cercanía se extiende automáticamente a los
    hermanos de edificio** (ej.: MS0013 vale también contra DM0459/DM0465; MS0025 contra MS0001;
    MT0004 contra DM0456). MT0004 aún no tiene ofertas ni franjas: queda situada para el futuro
    (coords cargadas 2026-12-18: Fleming 4133, Merlo).
    **Corrección (2026-12-18, usuario)**: el par MT0004-MS0001 fue ELIMINADO — era un error;
    medición real con coordenadas: 2.824 m (~17' con factor), no es cercanía de 10'.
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
7. Escuelas lejanas — **LISTA MANUAL CONGELADA (piloto de ponderacion ACTIVADO 2026-12-18)**: ya no rige la exclusion acumulativa por lista; la exclusion vigente es por **banda efectiva ROJO/ROJO+** (distancia al domicilio, con rehabilitacion via ancla; ver seccion "Ponderacion de escuelas" del README). La constante `EXCL` sigue en `herramientas/pipeline_asignatura.py` CONGELADA COMO COMENTARIO (lineas ~69-77), solo referencia documental: NO re-agregar exclusiones desde esta lista.
   - La lista de abajo queda como referencia historica y puede quedar atras — ante discrepancia, manda el codigo y el piloto de bandas.
   - Lista completa: MS0002, MS0008, MS0015, MS0023, MS0027, MS0028, MS0029, MS0031, MS0032, MS0033, MS0036, MS0038, MS0040, MS0043, MS0047, MS0050, MS0053, MS0054, MS0056, MS0058, MS0059, MS0062, MS0064, MS0065, MS0071, MS0072, MS0073, MS0077, MS0080, MS0081, MS0082, MS0083, MS0084 (agregadas por el usuario: MS0027, MS0050, MS0032, MS0081). **DM0461 y MS0007 NO están excluidas** (usuario 2026-12-17: quitadas de las excluidas por distancia; DM0461 ya habia sido readmitida el 2026-12-15). MS0007 participa en TODOS los turnos (la restriccion solo-diurna quedo sin efecto).
  - **MS0007 y DM0461 son el mismo establecimiento físico** (Curupaytí 714, Merlo — confirmado por el usuario 2026-12-17): para traslados cuentan como MISMA sede (empalme en el borde viable, gap 0); registadas en MISMO_EDIFICIO del pipeline y con coordenadas compartidas en escuelas_coords.json. **POLÍTICA (2026-12-17): mientras el usuario tenga cursos tomados en esa escuela, SIN ningún tipo de exclusión** (ni distancia, ni turno, ni comodines); si el viaje se justifica lo valora el usuario — un empalme con cero tiempos muertos lo justificaría aún más. No re-agregar exclusiones sin orden directa.

## Consolidado de vacantes (REGLA GENERAL, 2026-12-13)
- `herramientas/consolidar.py` fusiona TODOS los archivos origen DD-*-2026.xlsx en
  `entradas/<SIGLA>-consolidado-<AÑO>.xlsx` (hoy `TI-consolidado-2027.xlsx`; el nombre es
  agnóstico del acto y consolidar.py lo deriva de la cabecera A1 del origen — decisión
  2026-12-29 tras notar que el literal `DD-consolidado` quedaba anclado a la era DD).
  **Regla de consistencia (usuario 2026-12-29)**: TODOS los orígenes vigentes deben coincidir
  en tipo de acto y año (sigla+2 dígitos de A1); si se mezclan (ej. un origen DD junto a unos
  TI), consolidar corta con mensaje claro antes de fusionar. La lista de orígenes es extensible
  en `origen.origenes_vigentes()` (hoy 3 ramas; agregar la tupla nueva y nada más):
  una fila por vacante, campo **Rama** (Secundaria / Adultos / Técnica),
  horarios normalizados a `HH:MM-HH:MM` por día, estado calculado (Disponible / Cubierta (roja) /
  Cierre de curso / Horario ilegible / Sin horario), orden por Referencia creciente sin ids
  repetidos (hoy Secundaria 3100-5999 y Adultos 9000-9317, sin colisiones).
- Uso: verificación manual puntual del usuario, no insumo del pipeline.
- Las CORRECCIONES de dato son FUENTE UNICA en `herramientas/correcciones.py` (desde 2026-12-19, decision B1); tanto el pipeline como consolidar importan de ahi. La politica de aplicacion tambien es unica: `correcciones.aplicar_correcciones` (ronda 3, 2026-12-19) — solo repara dias ilegibles o sin dato; si el dia tiene sesion legible manda la planilla y la correccion se avisa ignorada.
- **Regla de exclusividad de ramas**: al evaluar una asignatura (PID) que existe en más de una
  rama (hoy: CCS), el usuario debe indicar PARA CUÁL rama evalúa, porque son excluyentes: una
  misma asignatura de otra rama se realiza otro día por separado. Nunca mezclar vacantes de
  ambas ramas en un mismo análisis.

- **Era Titular Interino (2026-12-29)**: nuevo acto público, hoja "2027". El prefijo de salidas
  pasa de `27DD` a `27TI`: la sigla se DERIVA de A1 (iniciales del título sin "Vacante(s)" ni el
  año; fallback `DD`) en `cargar_origen`, viaja en `DatosOrigen.sigla` y nombra vivos/JSON y la
  leyenda. Filas con PID sin Referencia legible (Adultos fila 7) se saltan con aviso visible
  (antes el pipeline explotaba). `prueba_regla_ocupacion.py` reparado: el refactor 9d2ced8 lo
  dejó ciego (local `caen2` → `_caen2`) y los valores fijados eran del dato DD; ahora invariantes
  estructurales sin pins de dato viejo. Las salidas `27DD_*` viejas NO se borran: están en
  `salidas/historico-DD/` como corte histórico del acto anterior (movidas 2026-12-29 a pedido
  del usuario; los `comparacion-*` quedan aparte, ya eran snapshots).
- **Escenario condicional de horarios (2026-12-29; pedido del usuario)**: `FRANJAS_LIBRES` en env
  descarta franjas ocupadas SOLO para esa corrida (sufijo `_cond` en salidas), mismo patrón que
  `EXCL_CURSOS_SIM`; `horarios_ocupados.md` queda intacto. Caso de uso: franja VIE 16:00-18:00
  MS0004 que la escuela puede liberar (el usuario no es titular); verificado que ni reviven ni
  caen elegibles en NTI/IAF/FQA/C3Z; el único efecto real es la pérdida del ancla MS0004, que la
  corrida _cond modela automáticamente porque las anclas se derivan de las franjas filtradas.
- **Orígenes de datos online (planillas Google del operador autorizado; 2026-12-15)**: el pipeline
  procesa directamente la export xlsx de las planillas publicadas, con la misma estructura que los
  archivos locales (encabezados fila 6, datos fila 7, col 21 = CUIL). Enlaces vigentes:
  - Secundaria: https://docs.google.com/spreadsheets/d/17BwwYOp7tswW5qW1LrYJJAXRmCPQ6B_O6qyCYN-jbzo/edit?gid=0#gid=0
  - Adultos: https://docs.google.com/spreadsheets/d/1YiXQMLHbQi_knP-HH72BB0p7TIU4GAja3bqHr6Zz6Sk/edit?gid=0#gid=0
  (Enlaces informativos; **la lista funcional de URLs vive en `herramientas/actualizar_origenes_web.py`** — ante discrepancia, manda el codigo.)
  - Técnica (rama aún no procesada; disponible para análisis futuro):
    https://docs.google.com/spreadsheets/d/1NLdyeFv9gXvoCDz1wtgzoG46Yu8xoYnqOWTtcZyFNSw/edit?gid=0#gid=0
  **Historial de enlaces (acto público anterior, DD 2026, vigente hasta 2026-12-29)**:
  - Secundaria: https://docs.google.com/spreadsheets/d/16PaJ8v-WLZJBpM36d4_FyoOWMbYo3qLmpwiUM07FLHs
  - Adultos: https://docs.google.com/spreadsheets/d/1SzLRC6nLRhQTIJv2V6MFNG84qt_dlnie3U7SFd-0rak
  - Técnica: https://docs.google.com/spreadsheets/d/1GH9TXm1oE4y1LCKUSeouRGQYv554uuAdw5JjccuGLqM
  (Nuevo acto público 2026-12-29: planillas nuevas, hoja "2027"; verificadas por el usuario,
  descargadas y aplanadas el mismo día. Las URLs viejas quedan como referencia histórica.)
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
  UN único postulante; `FR` (franjas ocupadas con ubicación) es la única franja vigente y su
  FUENTE UNICA es `horarios_ocupados.md`, parseada por `horarios.leer_franjas_ocupadas` (desde
  2026-12-15 ya no vive en pipeline_asignatura.py ni correcciones.py). Verificado en la
  primera corrida de la rama Técnica (FQA): las 10 caídas en P3 por franjas son correctas. Queda
  anotado como posibilidad futura manejar VARIOS docentes (múltiples juegos de franjas ocupadas y
  escuelas excluyentes por docente); hoy no hay mecanismo para eso.

- **Disponibilidad: curso ocupado (2026-12-15; REGLA GENERAL, reemplaza al método conservador)**:
  un curso está OCUPADO si tiene dato en **CUIL o en Docente Designado — basta UNA de las dos**
  (cae en P2 como `curso ocupado (Docente Designado y/o CUIL con dato)`). Regla permanente, sin
  excepciones: `POSIBLE CIERRE` en Docente Designado TAMBIÉN ocupa (se eliminó la regla del
  comodín 0465 el mismo día). `Cierre de curso` sigue cayendo en P0 con causa visible, y la
  vacante cubierta en ROJO también ocupa. Orden de reglas en P2 (vigente, ronda 3 corregido
  2026-12-19): ilegible → ocupado → sede-ancla (ancla o hermano de edificio de un ancla: sin
  exclusion por banda) → banda efectiva ROJO/ROJO+ (con rehabilitación vía ancla, avisada en
  stdout) → pasa. MS0007 no tiene restricción de turno (rige en todos los turnos); `EXCL` no
  interviene (congelado como comentario, ver punto 7). Auditoría 3 ramas (2026-12-15): filas con solo una de las dos celdas existen
  (Secundaria 4, Adultos 36, Técnica 1) — todas ocupan con esta regla. Impacto C3Z:
  elegibles 11 → 4 (9026, 9027, 9045, 9046).
  **Salvaguarda de orden de días**: `cargar_origen` verifica que los días del origen estén en
  orden canónico LUN..SAB (cualquier subconjunto, en orden); si un origen futuro rompe la regla,
  el pipeline corta con mensaje claro en vez de etiquetar mal las salidas.
  `no corresponde declarado por escuela`; `Cubierto por un titular...`); el texto de docente solo
  cubre la regla de `cierre de curso` (caen0). Auditoría 3 ramas (2026-12-15): Secundaria 4
  solo-docente/0 solo-CUIL; Adultos 36/0; Técnica 0/1 (ref 6012 CNT, ocupada por CUIL).

- **CUPOF: clave de continuidad entre sistemas (HALLAZGO 2026-12-29)**: el CUPOF (col CUPOF de
  las planillas, col 19) es la clave que une la trayectoria COMPLETA de un cargo entre el acto
  público y APD (apd-scrap, ofertas diarias). Caso verificado: los CUPOF 409713 (mañana) y
  409603 (tarde) de las vacantes ELI en MS0005 del acto TI son LOS MISMOS cargos que APD publicó
  como suplencias en 2025 (mayo: desierta/anulada → junio: DESIGNADA por licencia médica ART114
  del titular CORONEL Juan Carlos). El tipo de vacante "Fallecimiento" en la planilla TI cierra
  el ciclo: la licencia terminó en el fallecimiento del titular y los cargos pasaron a vacantes
  permanentes convocadas por el acto. Lecciones para búsquedas: (1) cruzar APD ↔ acto público
  SIEMPRE por CUPOF, nunca por ige (efímero) ni por escuela+materia sola (ambiguo entre cargos);
  (2) "Desierta" en APD NO es terminal: el cargo se república hasta designarse; (3) cuando el
  motivo de suplencia en APD y el tipo de vacante del acto se corresponden (ART → Fallecimiento),
  la vacante del acto es permanente. En APD de la época el nombre del designado NO quedaba
  registrado (cuil/nombre_ganador vacíos, postulaciones sin datos para esas ofertas).
- **Ubicacion y rol del consolidado (2026-12-13; aclaracion posterior)**: `DD-consolidado-2026.xlsx`
  vive en **entradas/** junto a los archivos origen DD-*-2026.xlsx. Es el archivo de entrada comun a todas las ejecuciones: los proximos
  procesos (pipeline, analisis por asignatura) toman datos de ALLI, salvo pedido explicito del
  usuario de usar otro origen. Funciona como cache compartida: regenerarlo con
  `python -X utf8 herramientas/consolidar.py` cuando cambien los archivos DD-* origen.

## Ponderacion de escuelas (PILOTO ACTIVADO 2026-12-18 — sujeta a ajuste o reversion)

> **ACTIVACION (2026-12-18)**: orden directa del usuario — el piloto esta EN VIGENCIA: el pipeline
> (`herramientas/pipeline_asignatura.py`) excluye por banda efectiva ROJO/ROJO+ (via
> `coords.banda_efectiva`, con rehabilitacion via ancla a nivel curso) y la lista manual de
> escuelas excluidas quedo CONGELADA como comentario (sin efecto).
> **Limitacion S5 pendiente**: la via "dia rentable" (§3) NO esta implementada (es a nivel
> combinacion); ROJO+ y ROJO se rehabilitan hoy SOLO via ancla. Implementar a futuro si el
> usuario lo ordena.
>
> **ADVERTENCIA**: seccion PILOTO, resultado de un analisis exploratorio con el usuario. Al
> ACTIVAR (2026-12-18) las reglas de abajo SI rigen el filtro de elegibles del pipeline (bandas,
> exclusion y rehabilitacion via ancla); el resto de la ponderacion (ordenamiento, informes)
> sigue como especificacion. Son varias reglas anidadas con distinto peso cada una;
> es facil ajustarlas o revertir toda la seccion (borrarla) si hay que reformular. Nada de lo que
> sigue reemplaza las politicas vigentes de mas arriba (exclusiones actuales, politica DM0461/MS0007).
>
> **Migracion (definida 2026-12-18)**: al ACTIVAR el piloto (orden directa del usuario), valen las
> bandas y la lista manual de escuelas excluidas (ver "Exclusion por distancia" mas arriba) DEJA DE
> TENER EFECTO; queda congelada en este documento como referencia para revision futura (el historial
> completo vive en git). Escuelas SIN coordenadas cargadas: entran SIN exclusion y SIN banda base;
> el sistema debe solicitar sus coordenadas para poder ponderar el resto de las condiciones
> (el modo `--verificar` de `coords.py` ya lista esas escuelas).

### 0. Filosofia (principio rector)

El analisis sirve para **conocer posibilidades, no para decidir solo**. El sistema pondera, ordena
e informa; la decision fina es del docente caso por caso. Ninguna regla trunca opciones: las
reordena o las marca. Generaliza el "Criterio de acumulacion de cargos" (ver Pendientes 6).

### 1. Jerarquia de factores (de mayor a menor peso)

1. **Situacion de revista** (mayor peso): Titular > Suplencia larga > Provisional (tecnica > no
   tecnica). Titular: el lugar es suyo, si lo reemplazan lo reubican, no pierde el pago.
   Provisional: en tecnica puede durar años; en otras ramas a fin de año pueden desplazarlo.
   Suplencia: tiempo fijo, a veces mas larga que provisionales no tecnicas. Puede invertir lo que
   dice la distancia: una suplencia larga vale mas que una provisional lejana.
2. **Temporal**: rentabilidad del dia: enganches, tiempos muertos (~60' ORIENTATIVO, no cut-off:
   65' no descarta), horas efectivas del dia.
3. **Espacial**: banda base por distancia al domicilio (ver 2) y pertenencia a zona de ancla.
4. **Relacional**: cursos acumulados en la escuela, historia ("malo conocido que bueno por
   conocer"). Modificador fino, decide al margen.

La ponderacion final es **COMBINATORIA** (2026-12-18): depende de cantidad de horas, distancia,
banda y revista — cuanto mas lejos, menos relevante; cuanto mas cerca de una titular, mas relevante.
No hay formula numerica: es criterio de ordenamiento para informes, no aritmetica.

### 2. Orden 1 — Bandas espaciales

- **Banda base**: solo distancia al domicilio (haversine), cortes VERDE <3 km, AMBAR 3-5,
  ROJO 5-7, ROJO+ >7. Calculada por el sistema, inmutable, referencia auditable. Ajustar los
  cortes es barato.
- **Accesibilidad** (el mapa no es isotropico): niveles buena/media/mala por escuela o zona,
  dato del usuario (default media; se declara solo lo que se desvia de media). Default del
  sistema: **banda efectiva = banda base** (solo distancia) hasta que el usuario la ajuste; la
  accesibilidad se declara escuela por escuela a medida que aparecen cursos elegibles.
- **Storage (DRY)**: accesibilidad y banda efectiva viven como campos opcionales por escuela en
  `entradas/escuelas_coords.json` (fuente unica de coordenadas; `coords.py` preserva campos extra
  al reescribir). Sin campo, efectiva = base.
- **Banda efectiva**: el usuario la modifica de forma directa y puntual combinando base +
  accesibilidad. Ejemplos reales: DM0458 rojo->ambar (buena); MS0071 y MS0082 ambar->rojo (mala);
  MS0006 verde->ambar (media en zona de dificil acceso; la cercania compensa a medias).
- **Todos los calculos usan la banda efectiva**; la base queda visible como ancla.
- **Ponderacion comparativa**: un ambar efectivo puede superar a un verde efectivo (ej. MS0001 y
  sus cercanas de Merlo centro ponderan mejor que MS0006, que esta mas cerca pero de acceso medio).

### 3. Orden 2 — Rehabilitacion temporal (condicional a la combinacion)

**Anclas (2026-12-18)**: toda escuela con cursos tomados en `horarios_ocupados.md` es ancla, con
radio UNICO de 1550 m — el radio NO depende de la situacion de revista (2026-12-18); la revista
pesa en la ponderacion combinatoria (§1), no en el radio. Un curso marcado DEBIL **no genera
ancla**; si la escuela tiene otros cursos no debiles, esos anclan igual y el debil solo se marca
en el informe. Todo informe debe ACLARAR explicitamente cuando omite/invalida un curso debil:
es una decision intencional, no un error.
**ZONA (2026-12-18)**: la zona es la union de los radios de 1550 m alrededor de las escuelas
donde tengo cursos tomados / ocupo horario. No hay otra definicion de zona: la via "dia rentable"
tambien se evalua dentro de esas zonas.

Una escuela en ROJO efectivo deja de estar excluida si alguna via se cumple:

- **Via ancla**: escuela dentro de la zona (<= 1550 m de un ancla; el radio 1550 m es unico y su
  valor global es ajustable) con enganche temporal ese dia.
  Enganche (2026-12-18): tiempo muerto total orientativo < 1 h (viaje incluido), O compensacion
  por ratio: un tiempo muerto mayor se compensa con un bloque mayor de horas efectivas
  consecutivas — regla: horas efectivas >= 3 x tiempo muerto acumulado (ej. 2 h efectivas
  toleran <= 40' de muertos; 6 h efectivas, hasta 2 h).
- **Via dia rentable**: horas efectivas en la zona con tiempos muertos chicos, aun sin ancla
  operando ese dia. NOTA: ambas vias comparten la MISMA condicion espacial (estar en zona); se
  diferencian solo en el requisito temporal (coincidencia ese dia vs. armar horas efectivas en la
  zona aunque ningun curso del ancla opere ese dia). **El umbral depende de la banda (gradiente)**: ROJO es el limite — ROJO
  (5-7 km): >= 3 h efectivas; AMBAR (3-5 km): >= 2 h. **PISO GENERAL (2026-12-18)**: cualquier
  caso que el gradiente marque por debajo de 2 h aplica igualmente 2 h — por AL MENOS 2 h
  efectivas, si no, el dia no interesa. VERDE: no requiere rehabilitacion.

**Gradiente por banda (opcion B, 2026-12-18)**: la distancia extrema exige justificativo
estructural, no solo aritmetica del dia:

- **ROJO (5-7 km)**: rehabilitable por cualquiera de las dos vias (ancla o dia rentable).
- **ROJO+ (>7 km)**: rehabilitable SOLO via ancla; la via dia rentable no alcanza por si sola
  (armar horas efectivas en zona muy lejana no paga el viaje sin un ancla que lo justifique).

### 4. Reemplazo de cursos tomados debiles

- "Debil" es un atributo que marca el usuario curso por curso (hoy: MT0003 martes). Se evalua
  contra el dia completo con y sin el curso, no contra el curso aislado.
- **Patron A**: debil y conveniente comparten zona del ancla (ej. DM0461).
- **Patron B**: debil lejos de todo vs. elegible en zona mejor ubicada con coincidencia temporal
  (ej. MT0003 martes vs. algo cerca de MS0005); el motor es mejora neta de rentabilidad del dia.
- La revista modula: reemplazar lo provisional es barato; tocar titularidad o suplencia larga es
  caro. La relacion acumulada con la escuela tambien pesa ("malo conocido").

### 5. Tablero de situaciones de revista (dato del usuario, 2026-12-18)

La situacion de revista se registra POR ESCUELA (todos sus cursos comparten situacion); al
implementar registro por curso, se distribuye a cada curso para el historial futuro.

| Escuela | Situacion | Ancla? (radio unico 1550 m, no depende de revista) |
|---|---|---|
| DM0461 (9033+9035 VIE) | Titular | Si |
| MS0007 | Mismo edificio fisico que DM0461 (Curupayti 714). REGLA DE SEDE (2026-12-18, opcion F2): el edificio hereda la situacion de revista mas fuerte del/de los cursos TOMADOS en ese edificio (transitiva dentro del grupo MISMO_EDIFICIO); escuelas del edificio sin cursos propios no aportan revista propia | Si (misma sede) |
| MS0005, MS0009 | Suplencia de larga duracion | Si |
| MT0003 (martes) | Provisional (DEBIL: no genera ancla) | No |
| MS0004 | Provisional | Si |

Rama tecnica: por codigo de escuela, formato `MT*`; el resto (`MS*`, `DM*`, otras) no tecnicas.

### 6. Datos de soporte ya relevados

- Distancias domicilio->escuela: fuente `entradas/escuelas_coords.json` (haversine; DM0458
  corregida 2026-12-18 a Sullivan 1200, San Antonio de Padua).
- Radio 1550 m de DM0461: MS0085 (270 m), MS0033 (733 m), MS0041 (1080 m), MS0027 (1471 m),
  MS0021 (1505 m). De esas, < 5 km del domicilio: MS0085, MS0041, MS0021.
- Traslado teorico con factor de seguridad: `coords.py` (km/40*60+3', x2 trafico urbano).
