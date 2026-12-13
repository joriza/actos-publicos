# C3Z — entradas/DD-consolidado-2026.xlsx (catálogo completo, sin selección propia)

Reglas vigentes: franjas ocupadas **con ubicación** (`horarios_ocupados.md`); contra franja de escuela
distinta se exige sin solape **y** separación ≥ traslado mínimo (0' mismo edificio, 10' escuelas
cercanas, 30' general); MS0007 solo turnos diurnos; MS0053 excluida permanentemente.
Orden: más cursos → menos días → más empalmes plenos → más empalmes con traslado → menos NP.

## Embudo
```
PASO 0  Archivo original (asignatura C3Z)   27 cursos / 10 escuelas
PASO 1  Limpieza (normalizar horarios)       27 cursos / 10 escuelas   (sin pérdidas)
PASO 2  Excluir escuelas (regla general)     21 cursos    (−6 cursos)
PASO 3  Horarios ocupados (con ubicación)     21 cursos    (−13 cursos)
PASO 4  Selección del usuario                pendiente (sin selección aún)
```

## Causa de caída por curso (PASO 0 a 3)

| Ref | Escuela | Causa |
|---|---|---|
| 9020 | DM0455 | escuela excluida (regla general) |
| 9021 | DM0455 | escuela excluida (regla general) |
| 9028 | DM0457 | escuela excluida (regla general) |
| 9033 | DM0461 | escuela excluida (regla general) |
| 9034 | DM0461 | escuela excluida (regla general) |
| 9035 | DM0461 | escuela excluida (regla general) |
| 9022 | DM0456 | JUE 21:05-21:40 solapa franja 17:30-21:30@MT0003 |
| 9023 | DM0456 | JUE 21:40-22:15 deja solo 10' a franja 17:30-21:30@MT0003 (necesita 30') |
| 9024 | DM0456 | JUE 20:30-21:05 solapa franja 17:30-21:30@MT0003 |
| 9025 | DM0456 | MIE 19:40-20:15 solapa franja 17:30-21:30@MT0003 |
| 9032 | DM0460 | MIE 19:35-20:50 solapa franja 17:30-21:30@MT0003 |
| 9036 | DM0464 | MIE 20:50-22:00 solapa franja 17:30-21:30@MT0003 |
| 9037 | DM0465 | JUE 21:25-22:00 solapa franja 17:30-21:30@MT0003 |
| 9038 | DM0465 | MIE 20:50-21:25 solapa franja 17:30-21:30@MT0003 |
| 9039 | DM0465 | MIE 18:30-19:05 solapa franja 17:30-21:30@MT0003 |
| 9040 | DM0465 | JUE 19:40-20:15 solapa franja 17:30-21:30@MT0003 |
| 9041 | DM0466 | MIE 18:10-18:50 solapa franja 17:30-21:30@MT0003 |
| 9042 | DM0466 | JUE 18:50-19:30 solapa franja 17:30-21:30@MT0003 |
| 9044 | DM0466 | JUE 19:30-20:10 solapa franja 17:30-21:30@MT0003 |

## Elegibles (8)

| Ref | Escuela | Sesiones |
|---|---|---|
| 9026 | DM0456 | LUN 18:30-19:05, MAR 21:40-22:15 |
| 9027 | DM0456 | LUN 19:05-19:40, MAR 18:30-19:05 |
| 9029 | DM0458 | LUN 19:40-20:15, MAR 19:40-20:15 |
| 9030 | DM0458 | LUN 21:00-21:35, VIE 21:00-21:35 |
| 9031 | DM0460 | VIE 19:35-20:50 |
| 9043 | DM0466 | LUN 19:30-20:10, MAR 21:30-22:10 |
| 9045 | DM0467 | LUN 18:55-19:35, MAR 19:35-20:15 |
| 9046 | DM0467 | LUN 19:35-20:15, VIE 20:15-20:55 |

## Catálogo de combinaciones (26 grupos: 8 de 1, 14 de 2, 4 de 3)

Empalmes: sesiones consecutivas sin tiempo muerto. Sin sufijo = empalme pleno (misma escuela o mismo edificio, incluye franja ocupada); Nt = empalmes con traslado justo (cercanas, 10 min sin tiempo muerto).

| Grupo | Días | NP por día | Empalmes | NP semanal | Sesiones |
|---|---|---|---|---|---|
| 9026+9027+9031 | LUN, MAR, VIE | LUN 0', MAR 155', VIE 0' | 1 | 155 | LUN 18:30-19:05(DM0456), LUN 19:05-19:40(DM0456), MAR 18:30-19:05(DM0456), MAR 21:40-22:15(DM0456), VIE 19:35-20:50(DM0460) |
| 9026+9027+9030 | LUN, MAR, VIE | LUN 80', MAR 155', VIE 0' | 1 | 235 | LUN 18:30-19:05(DM0456), LUN 19:05-19:40(DM0456), LUN 21:00-21:35(DM0458), MAR 18:30-19:05(DM0456), MAR 21:40-22:15(DM0456), VIE 21:00-21:35(DM0458) |
| 9026+9029+9031 | LUN, MAR, VIE | LUN 35', MAR 85', VIE 0' | 0 | 120 | LUN 18:30-19:05(DM0456), LUN 19:40-20:15(DM0458), MAR 19:40-20:15(DM0458), MAR 21:40-22:15(DM0456), VIE 19:35-20:50(DM0460) |
| 9026+9029+9030 | LUN, MAR, VIE | LUN 80', MAR 85', VIE 0' | 0 | 165 | LUN 18:30-19:05(DM0456), LUN 19:40-20:15(DM0458), LUN 21:00-21:35(DM0458), MAR 19:40-20:15(DM0458), MAR 21:40-22:15(DM0456), VIE 21:00-21:35(DM0458) |
| 9026+9027 | LUN, MAR | LUN 0', MAR 155' | 1 | 155 | LUN 18:30-19:05(DM0456), LUN 19:05-19:40(DM0456), MAR 18:30-19:05(DM0456), MAR 21:40-22:15(DM0456) |
| 9026+9029 | LUN, MAR | LUN 35', MAR 85' | 0 | 120 | LUN 18:30-19:05(DM0456), LUN 19:40-20:15(DM0458), MAR 19:40-20:15(DM0458), MAR 21:40-22:15(DM0456) |
| 9045+9046 | LUN, MAR, VIE | LUN 0', MAR 0', VIE 0' | 1 | 0 | LUN 18:55-19:35(DM0467), LUN 19:35-20:15(DM0467), MAR 19:35-20:15(DM0467), VIE 20:15-20:55(DM0467) |
| 9026+9031 | LUN, MAR, VIE | LUN 0', MAR 0', VIE 0' | 0 | 0 | LUN 18:30-19:05(DM0456), MAR 21:40-22:15(DM0456), VIE 19:35-20:50(DM0460) |
| 9027+9031 | LUN, MAR, VIE | LUN 0', MAR 0', VIE 0' | 0 | 0 | LUN 19:05-19:40(DM0456), MAR 18:30-19:05(DM0456), VIE 19:35-20:50(DM0460) |
| 9029+9031 | LUN, MAR, VIE | LUN 0', MAR 0', VIE 0' | 0 | 0 | LUN 19:40-20:15(DM0458), MAR 19:40-20:15(DM0458), VIE 19:35-20:50(DM0460) |
| 9031+9043 | LUN, MAR, VIE | LUN 0', MAR 0', VIE 0' | 0 | 0 | LUN 19:30-20:10(DM0466), MAR 21:30-22:10(DM0466), VIE 19:35-20:50(DM0460) |
| 9031+9045 | LUN, MAR, VIE | LUN 0', MAR 0', VIE 0' | 0 | 0 | LUN 18:55-19:35(DM0467), MAR 19:35-20:15(DM0467), VIE 19:35-20:50(DM0460) |
| 9026+9046 | LUN, MAR, VIE | LUN 30', MAR 0', VIE 0' | 0 | 30 | LUN 18:30-19:05(DM0456), LUN 19:35-20:15(DM0467), MAR 21:40-22:15(DM0456), VIE 20:15-20:55(DM0467) |
| 9029+9030 | LUN, MAR, VIE | LUN 45', MAR 0', VIE 0' | 0 | 45 | LUN 19:40-20:15(DM0458), LUN 21:00-21:35(DM0458), MAR 19:40-20:15(DM0458), VIE 21:00-21:35(DM0458) |
| 9030+9043 | LUN, MAR, VIE | LUN 50', MAR 0', VIE 0' | 0 | 50 | LUN 19:30-20:10(DM0466), LUN 21:00-21:35(DM0458), MAR 21:30-22:10(DM0466), VIE 21:00-21:35(DM0458) |
| 9027+9030 | LUN, MAR, VIE | LUN 80', MAR 0', VIE 0' | 0 | 80 | LUN 19:05-19:40(DM0456), LUN 21:00-21:35(DM0458), MAR 18:30-19:05(DM0456), VIE 21:00-21:35(DM0458) |
| 9030+9045 | LUN, MAR, VIE | LUN 85', MAR 0', VIE 0' | 0 | 85 | LUN 18:55-19:35(DM0467), LUN 21:00-21:35(DM0458), MAR 19:35-20:15(DM0467), VIE 21:00-21:35(DM0458) |
| 9026+9030 | LUN, MAR, VIE | LUN 115', MAR 0', VIE 0' | 0 | 115 | LUN 18:30-19:05(DM0456), LUN 21:00-21:35(DM0458), MAR 21:40-22:15(DM0456), VIE 21:00-21:35(DM0458) |
| 9031 | VIE | VIE 0' | 0 | 0 | VIE 19:35-20:50(DM0460) |
| 9026 | LUN, MAR | LUN 0', MAR 0' | 0 | 0 | LUN 18:30-19:05(DM0456), MAR 21:40-22:15(DM0456) |
| 9027 | LUN, MAR | LUN 0', MAR 0' | 0 | 0 | LUN 19:05-19:40(DM0456), MAR 18:30-19:05(DM0456) |
| 9029 | LUN, MAR | LUN 0', MAR 0' | 0 | 0 | LUN 19:40-20:15(DM0458), MAR 19:40-20:15(DM0458) |
| 9030 | LUN, VIE | LUN 0', VIE 0' | 0 | 0 | LUN 21:00-21:35(DM0458), VIE 21:00-21:35(DM0458) |
| 9043 | LUN, MAR | LUN 0', MAR 0' | 0 | 0 | LUN 19:30-20:10(DM0466), MAR 21:30-22:10(DM0466) |
| 9045 | LUN, MAR | LUN 0', MAR 0' | 0 | 0 | LUN 18:55-19:35(DM0467), MAR 19:35-20:15(DM0467) |
| 9046 | LUN, VIE | LUN 0', VIE 0' | 0 | 0 | LUN 19:35-20:15(DM0467), VIE 20:15-20:55(DM0467) |

> Sin selección propia del usuario aún; regenerar con selección bajo pedido.
