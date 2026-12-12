# TODOS los grupos de 2 cursos - SIN miercoles y SIN jueves (sin 0461)

14 pares factibles de 8 cursos (9026, 9027, 9029, 9030, 9031, 9043, 9045, 9046).

DEFINICION DE TIEMPO NO PRODUCTIVO (ajustada):
- El hueco real entre sesiones consecutivas de un mismo dia es tiempo no productivo,
  INCLUYENDO el traslado (no se cuenta 30 min aparte).
- Ej.: 9026+9030 lunes, sesion termina 19:05 y la siguiente empieza 21:00 => NP=115 min.
- Factibilidad sin cambio: hueco >= 30 min entre sedes distintas; solapamiento prohibido.
- NP semanal = suma de los huecos de todos los dias con sesiones.
Orden: menor cantidad de dias involucrados, luego menor NP.
Sesiones en orden cronologico (dia, luego horario); entre parentesis el codigo resumido de ESCUELA.

| Grupo | Dias | No productivo por dia | No productivo semanal (min) | Sesiones (cronologicas, escuela) |
|---|---|---|---|---|
| 9026+9029 | 2 | LUN:35' · MAR:85' | 120 | LUN 18:30-19:05(0456) + LUN 19:40-20:15(0458) + MAR 19:40-20:15(0458) + MAR 21:40-22:15(0456) |
| 9026+9027 (0456) | 2 | LUN:0' · MAR:155' | 155 | LUN 18:30-19:05(0456) + LUN 19:05-19:40(0456) + MAR 18:30-19:05(0456) + MAR 21:40-22:15(0456) |
| 9026+9031 | 3 | LUN:0' · MAR:0' · VIE:0' | 0 | LUN 18:30-19:05(0456) + MAR 21:40-22:15(0456) + VIE 19:35-20:50(0460) |
| 9027+9031 | 3 | LUN:0' · MAR:0' · VIE:0' | 0 | LUN 19:05-19:40(0456) + MAR 18:30-19:05(0456) + VIE 19:35-20:50(0460) |
| 9029+9031 | 3 | LUN:0' · MAR:0' · VIE:0' | 0 | LUN 19:40-20:15(0458) + MAR 19:40-20:15(0458) + VIE 19:35-20:50(0460) |
| 9031+9043 | 3 | LUN:0' · MAR:0' · VIE:0' | 0 | LUN 19:30-20:10(0466) + MAR 21:30-22:10(0466) + VIE 19:35-20:50(0460) |
| 9031+9045 | 3 | LUN:0' · MAR:0' · VIE:0' | 0 | LUN 18:55-19:35(0467) + MAR 19:35-20:15(0467) + VIE 19:35-20:50(0460) |
| 9045+9046 (0467) | 3 | LUN:0' · MAR:0' · VIE:0' | 0 | LUN 18:55-19:35(0467) + LUN 19:35-20:15(0467) + MAR 19:35-20:15(0467) + VIE 20:15-20:55(0467) |
| 9026+9046 | 3 | LUN:30' · MAR:0' · VIE:0' | 30 | LUN 18:30-19:05(0456) + LUN 19:35-20:15(0467) + MAR 21:40-22:15(0456) + VIE 20:15-20:55(0467) |
| 9029+9030 (0458) | 3 | LUN:45' · MAR:0' · VIE:0' | 45 | LUN 19:40-20:15(0458) + LUN 21:00-21:35(0458) + MAR 19:40-20:15(0458) + VIE 21:00-21:35(0458) |
| 9030+9043 | 3 | LUN:50' · MAR:0' · VIE:0' | 50 | LUN 19:30-20:10(0466) + LUN 21:00-21:35(0458) + MAR 21:30-22:10(0466) + VIE 21:00-21:35(0458) |
| 9027+9030 | 3 | LUN:80' · MAR:0' · VIE:0' | 80 | LUN 19:05-19:40(0456) + LUN 21:00-21:35(0458) + MAR 18:30-19:05(0456) + VIE 21:00-21:35(0458) |
| 9030+9045 | 3 | LUN:85' · MAR:0' · VIE:0' | 85 | LUN 18:55-19:35(0467) + LUN 21:00-21:35(0458) + MAR 19:35-20:15(0467) + VIE 21:00-21:35(0458) |
| 9026+9030 | 3 | LUN:115' · MAR:0' · VIE:0' | 115 | LUN 18:30-19:05(0456) + LUN 21:00-21:35(0458) + MAR 21:40-22:15(0456) + VIE 21:00-21:35(0458) |