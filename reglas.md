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
9. **Escuela 0465** (cursos 9037–9040, "POSIBLE CIERRE"): comodín, usar SOLO en última instancia, si completa alguna pareja.
10. **Escuela 0461** (cursos 9033, 9034, 9035): **EXCLUIDA** — es la que más lejos queda.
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
6. Horarios ocupados: ver sección propia arriba — REGLA GENERAL para todas las asignaturas; el usuario los ajustará según cambien sus compromisos.
7. Escuelas lejanas: se acumulan a medida que el usuario las detecta — REGLA GENERAL acumulativa, 34 escuelas (33 MS/MT + DM0461 de Adultos):
   - Lista completa: MS0002, MS0008, MS0015, MS0023, MS0027, MS0028, MS0029, MS0031, MS0032, MS0033, MS0036, MS0038, MS0040, MS0043, MS0047, MS0050, MS0053, MS0054, MS0056, MS0058, MS0059, MS0062, MS0064, MS0065, MS0071, MS0072, MS0073, MS0077, MS0080, MS0081, MS0082, MS0083, MS0084 (MS0007 vigente en turnos diurnos; agregadas por el usuario: MS0027, MS0050, MS0032, MS0081) + **DM0461** (Adultos, excluida por distancia; misma escuela física que el 0461 excluido en el análisis C3Z original — reconfirmada por el usuario 2026-12-13).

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

- **Ubicacion y rol del consolidado (2026-12-13; aclaracion posterior)**: `DD-consolidado-2026.xlsx`
  vive en **entradas/** junto a los archivos origen DD-*-2026.xlsx. Es el archivo de entrada comun a todas las ejecuciones: los proximos
  procesos (pipeline, analisis por asignatura) toman datos de ALLI, salvo pedido explicito del
  usuario de usar otro origen. Funciona como cache compartida: regenerarlo con
  `python -X utf8 herramientas/consolidar.py` cuando cambien los archivos DD-* origen.
