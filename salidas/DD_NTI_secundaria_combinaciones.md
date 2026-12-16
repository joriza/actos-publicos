# NTI — 6 elegibles, 27 escuelas, 15 tras exclusiones, 39 cursos - 47 combinaciones (de 1: 6, de 2: 14, de 3: 16, de 4: 9, de 5: 2)

Reglas vigentes: franjas ocupadas **con ubicación** (`horarios_ocupados.md`); contra franja de escuela
distinta se exige sin solape **y** separación ≥ traslado mínimo (0' mismo edificio, 10' escuelas
cercanas, 30' general); MS0007 solo turnos diurnos; MS0053 excluida permanentemente.
Orden: más cursos → menos días → más empalmes plenos → más empalmes con traslado → menos NP.

## Embudo
```
PASO 0  Archivo original (asignatura NTI)   39 cursos / 27 escuelas
PASO 1  Limpieza (normalizar horarios)       39 cursos / 27 escuelas   (sin pérdidas)
PASO 2  Excluir escuelas (regla general)     15 cursos    (−24 cursos)
PASO 3  Horarios ocupados (con ubicación)     15 cursos    (−9 cursos)
PASO 4  Selección del usuario                pendiente (sin selección aún)
```

## Causa de caída por curso (PASO 0 a 3)

| Ref | Escuela | Causa |
|---|---|---|
| 3430 | MS0002 | escuela excluida (regla general) |
| 3431 | MS0002 | escuela excluida (regla general) |
| 3432 | MS0002 | escuela excluida (regla general) |
| 3433 | MS0002 | escuela excluida (regla general) |
| 3434 | MS0002 | escuela excluida (regla general) |
| 3437 | MS0007 | MS0007 solo turnos diurnos (sesion nocturna) |
| 3443 | MS0023 | escuela excluida (regla general) |
| 3444 | MS0029 | escuela excluida (regla general) |
| 3445 | MS0031 | escuela excluida (regla general) |
| 3446 | MS0036 | escuela excluida (regla general) |
| 3447 | MS0036 | escuela excluida (regla general) |
| 3450 | MS0040 | escuela excluida (regla general) |
| 3452 | MS0047 | escuela excluida (regla general) |
| 3453 | MS0053 | escuela excluida (regla general) |
| 3454 | MS0053 | escuela excluida (regla general) |
| 3455 | MS0056 | escuela excluida (regla general) |
| 3457 | MS0058 | escuela excluida (regla general) |
| 3458 | MS0058 | escuela excluida (regla general) |
| 3459 | MS0062 | escuela excluida (regla general) |
| 3460 | MS0065 | escuela excluida (regla general) |
| 3461 | MS0071 | escuela excluida (regla general) |
| 3462 | MS0072 | escuela excluida (regla general) |
| 3463 | MS0073 | escuela excluida (regla general) |
| 3466 | MS0083 | escuela excluida (regla general) |
| 3428 | MS0001 | MIE 17:40-19:25 solapa franja 17:30-21:30@MT0003 |
| 3429 | MS0001 | MIE 19:25-21:25 solapa franja 17:30-21:30@MT0003 |
| 3435 | MS0006 | MIE 16:40-17:40 solapa franja 17:30-21:30@MT0003 |
| 3441 | MS0020 | LUN 11:30-12:30 solapa franja 8:30-12:30@MS0005 |
| 3442 | MS0020 | VIE 17:00-18:00 solapa franja 16:00-18:00@MS0004 |
| 3448 | MS0037 | MIE 7:20-9:20 solapa franja 7:15-10:15@MS0009 |
| 3449 | MS0037 | JUE 15:05-17:05 deja solo 25' a franja 17:30-21:30@MT0003 (necesita 30') |
| 3456 | MS0057 | LUN 9:40-11:40 solapa franja 8:30-12:30@MS0005 |
| 3465 | MS0075 | MAR 14:45-15:45 solapa franja 13:00-15:00@MT0003 |

## Elegibles (6)

| Ref | Escuela | Sesiones |
|---|---|---|
| 3436 | MS0006 | LUN 19:30-21:20 |
| 3438 | MS0010 | JUE 7:20-9:20 |
| 3439 | MS0013 | LUN 17:20-18:20, JUE 15:10-16:10 |
| 3440 | MS0013 | VIE 13:00-15:10 |
| 3451 | MS0046 | JUE 12:40-14:40 |
| 3464 | MS0074 | MIE 11:30-12:30, JUE 11:30-12:30 |

## Catálogo de combinaciones (47 grupos: 6 de 1, 14 de 2, 16 de 3, 9 de 4, 2 de 5)

Empalmes: sesiones consecutivas sin tiempo muerto. Sin sufijo = empalme pleno (misma escuela o mismo edificio, incluye franja ocupada); Nt = empalmes con traslado justo (cercanas, 10 min sin tiempo muerto).

| Grupo | Días | NP por día | Empalmes | NP semanal | Sesiones |
|---|---|---|---|---|---|
| 3436+3438+3439+3440+3451 | LUN, JUE, VIE | LUN 70', JUE 230', VIE 0' | 0 | 300 | LUN 17:20-18:20(MS0013), LUN 19:30-21:20(MS0006), JUE 7:20-9:20(MS0010), JUE 12:40-14:40(MS0046), JUE 15:10-16:10(MS0013), VIE 13:00-15:10(MS0013) |
| 3436+3438+3439+3440+3464 | LUN, MIE, JUE, VIE | LUN 70', MIE 0', JUE 290', VIE 0' | 0 | 360 | LUN 17:20-18:20(MS0013), LUN 19:30-21:20(MS0006), MIE 11:30-12:30(MS0074), JUE 7:20-9:20(MS0010), JUE 11:30-12:30(MS0074), JUE 15:10-16:10(MS0013), VIE 13:00-15:10(MS0013) |
| 3436+3438+3439+3451 | LUN, JUE | LUN 70', JUE 230' | 0 | 300 | LUN 17:20-18:20(MS0013), LUN 19:30-21:20(MS0006), JUE 7:20-9:20(MS0010), JUE 12:40-14:40(MS0046), JUE 15:10-16:10(MS0013) |
| 3436+3439+3440+3451 | LUN, JUE, VIE | LUN 70', JUE 30', VIE 0' | 0 | 100 | LUN 17:20-18:20(MS0013), LUN 19:30-21:20(MS0006), JUE 12:40-14:40(MS0046), JUE 15:10-16:10(MS0013), VIE 13:00-15:10(MS0013) |
| 3436+3438+3440+3451 | LUN, JUE, VIE | LUN 0', JUE 200', VIE 0' | 0 | 200 | LUN 19:30-21:20(MS0006), JUE 7:20-9:20(MS0010), JUE 12:40-14:40(MS0046), VIE 13:00-15:10(MS0013) |
| 3438+3439+3440+3451 | LUN, JUE, VIE | LUN 0', JUE 230', VIE 0' | 0 | 230 | LUN 17:20-18:20(MS0013), JUE 7:20-9:20(MS0010), JUE 12:40-14:40(MS0046), JUE 15:10-16:10(MS0013), VIE 13:00-15:10(MS0013) |
| 3436+3438+3439+3464 | LUN, MIE, JUE | LUN 70', MIE 0', JUE 290' | 0 | 360 | LUN 17:20-18:20(MS0013), LUN 19:30-21:20(MS0006), MIE 11:30-12:30(MS0074), JUE 7:20-9:20(MS0010), JUE 11:30-12:30(MS0074), JUE 15:10-16:10(MS0013) |
| 3436+3438+3439+3440 | LUN, JUE, VIE | LUN 70', JUE 350', VIE 0' | 0 | 420 | LUN 17:20-18:20(MS0013), LUN 19:30-21:20(MS0006), JUE 7:20-9:20(MS0010), JUE 15:10-16:10(MS0013), VIE 13:00-15:10(MS0013) |
| 3436+3438+3440+3464 | LUN, MIE, JUE, VIE | LUN 0', MIE 0', JUE 130', VIE 0' | 0 | 130 | LUN 19:30-21:20(MS0006), MIE 11:30-12:30(MS0074), JUE 7:20-9:20(MS0010), JUE 11:30-12:30(MS0074), VIE 13:00-15:10(MS0013) |
| 3436+3439+3440+3464 | LUN, MIE, JUE, VIE | LUN 70', MIE 0', JUE 160', VIE 0' | 0 | 230 | LUN 17:20-18:20(MS0013), LUN 19:30-21:20(MS0006), MIE 11:30-12:30(MS0074), JUE 11:30-12:30(MS0074), JUE 15:10-16:10(MS0013), VIE 13:00-15:10(MS0013) |
| 3438+3439+3440+3464 | LUN, MIE, JUE, VIE | LUN 0', MIE 0', JUE 290', VIE 0' | 0 | 290 | LUN 17:20-18:20(MS0013), MIE 11:30-12:30(MS0074), JUE 7:20-9:20(MS0010), JUE 11:30-12:30(MS0074), JUE 15:10-16:10(MS0013), VIE 13:00-15:10(MS0013) |
| 3436+3439+3451 | LUN, JUE | LUN 70', JUE 30' | 0 | 100 | LUN 17:20-18:20(MS0013), LUN 19:30-21:20(MS0006), JUE 12:40-14:40(MS0046), JUE 15:10-16:10(MS0013) |
| 3436+3438+3451 | LUN, JUE | LUN 0', JUE 200' | 0 | 200 | LUN 19:30-21:20(MS0006), JUE 7:20-9:20(MS0010), JUE 12:40-14:40(MS0046) |
| 3438+3440+3451 | JUE, VIE | JUE 200', VIE 0' | 0 | 200 | JUE 7:20-9:20(MS0010), JUE 12:40-14:40(MS0046), VIE 13:00-15:10(MS0013) |
| 3438+3439+3451 | LUN, JUE | LUN 0', JUE 230' | 0 | 230 | LUN 17:20-18:20(MS0013), JUE 7:20-9:20(MS0010), JUE 12:40-14:40(MS0046), JUE 15:10-16:10(MS0013) |
| 3436+3438+3439 | LUN, JUE | LUN 70', JUE 350' | 0 | 420 | LUN 17:20-18:20(MS0013), LUN 19:30-21:20(MS0006), JUE 7:20-9:20(MS0010), JUE 15:10-16:10(MS0013) |
| 3436+3438+3440 | LUN, JUE, VIE | LUN 0', JUE 0', VIE 0' | 0 | 0 | LUN 19:30-21:20(MS0006), JUE 7:20-9:20(MS0010), VIE 13:00-15:10(MS0013) |
| 3436+3440+3451 | LUN, JUE, VIE | LUN 0', JUE 0', VIE 0' | 0 | 0 | LUN 19:30-21:20(MS0006), JUE 12:40-14:40(MS0046), VIE 13:00-15:10(MS0013) |
| 3439+3440+3451 | LUN, JUE, VIE | LUN 0', JUE 30', VIE 0' | 0 | 30 | LUN 17:20-18:20(MS0013), JUE 12:40-14:40(MS0046), JUE 15:10-16:10(MS0013), VIE 13:00-15:10(MS0013) |
| 3436+3439+3440 | LUN, JUE, VIE | LUN 70', JUE 0', VIE 0' | 0 | 70 | LUN 17:20-18:20(MS0013), LUN 19:30-21:20(MS0006), JUE 15:10-16:10(MS0013), VIE 13:00-15:10(MS0013) |
| 3436+3438+3464 | LUN, MIE, JUE | LUN 0', MIE 0', JUE 130' | 0 | 130 | LUN 19:30-21:20(MS0006), MIE 11:30-12:30(MS0074), JUE 7:20-9:20(MS0010), JUE 11:30-12:30(MS0074) |
| 3438+3440+3464 | MIE, JUE, VIE | MIE 0', JUE 130', VIE 0' | 0 | 130 | MIE 11:30-12:30(MS0074), JUE 7:20-9:20(MS0010), JUE 11:30-12:30(MS0074), VIE 13:00-15:10(MS0013) |
| 3436+3439+3464 | LUN, MIE, JUE | LUN 70', MIE 0', JUE 160' | 0 | 230 | LUN 17:20-18:20(MS0013), LUN 19:30-21:20(MS0006), MIE 11:30-12:30(MS0074), JUE 11:30-12:30(MS0074), JUE 15:10-16:10(MS0013) |
| 3438+3439+3464 | LUN, MIE, JUE | LUN 0', MIE 0', JUE 290' | 0 | 290 | LUN 17:20-18:20(MS0013), MIE 11:30-12:30(MS0074), JUE 7:20-9:20(MS0010), JUE 11:30-12:30(MS0074), JUE 15:10-16:10(MS0013) |
| 3438+3439+3440 | LUN, JUE, VIE | LUN 0', JUE 350', VIE 0' | 0 | 350 | LUN 17:20-18:20(MS0013), JUE 7:20-9:20(MS0010), JUE 15:10-16:10(MS0013), VIE 13:00-15:10(MS0013) |
| 3436+3440+3464 | LUN, MIE, JUE, VIE | LUN 0', MIE 0', JUE 0', VIE 0' | 0 | 0 | LUN 19:30-21:20(MS0006), MIE 11:30-12:30(MS0074), JUE 11:30-12:30(MS0074), VIE 13:00-15:10(MS0013) |
| 3439+3440+3464 | LUN, MIE, JUE, VIE | LUN 0', MIE 0', JUE 160', VIE 0' | 0 | 160 | LUN 17:20-18:20(MS0013), MIE 11:30-12:30(MS0074), JUE 11:30-12:30(MS0074), JUE 15:10-16:10(MS0013), VIE 13:00-15:10(MS0013) |
| 3438+3451 | JUE | JUE 200' | 0 | 200 | JUE 7:20-9:20(MS0010), JUE 12:40-14:40(MS0046) |
| 3436+3438 | LUN, JUE | LUN 0', JUE 0' | 0 | 0 | LUN 19:30-21:20(MS0006), JUE 7:20-9:20(MS0010) |
| 3436+3440 | LUN, VIE | LUN 0', VIE 0' | 0 | 0 | LUN 19:30-21:20(MS0006), VIE 13:00-15:10(MS0013) |
| 3436+3451 | LUN, JUE | LUN 0', JUE 0' | 0 | 0 | LUN 19:30-21:20(MS0006), JUE 12:40-14:40(MS0046) |
| 3438+3440 | JUE, VIE | JUE 0', VIE 0' | 0 | 0 | JUE 7:20-9:20(MS0010), VIE 13:00-15:10(MS0013) |
| 3440+3451 | JUE, VIE | JUE 0', VIE 0' | 0 | 0 | JUE 12:40-14:40(MS0046), VIE 13:00-15:10(MS0013) |
| 3439+3451 | LUN, JUE | LUN 0', JUE 30' | 0 | 30 | LUN 17:20-18:20(MS0013), JUE 12:40-14:40(MS0046), JUE 15:10-16:10(MS0013) |
| 3436+3439 | LUN, JUE | LUN 70', JUE 0' | 0 | 70 | LUN 17:20-18:20(MS0013), LUN 19:30-21:20(MS0006), JUE 15:10-16:10(MS0013) |
| 3438+3464 | MIE, JUE | MIE 0', JUE 130' | 0 | 130 | MIE 11:30-12:30(MS0074), JUE 7:20-9:20(MS0010), JUE 11:30-12:30(MS0074) |
| 3438+3439 | LUN, JUE | LUN 0', JUE 350' | 0 | 350 | LUN 17:20-18:20(MS0013), JUE 7:20-9:20(MS0010), JUE 15:10-16:10(MS0013) |
| 3436+3464 | LUN, MIE, JUE | LUN 0', MIE 0', JUE 0' | 0 | 0 | LUN 19:30-21:20(MS0006), MIE 11:30-12:30(MS0074), JUE 11:30-12:30(MS0074) |
| 3439+3440 | LUN, JUE, VIE | LUN 0', JUE 0', VIE 0' | 0 | 0 | LUN 17:20-18:20(MS0013), JUE 15:10-16:10(MS0013), VIE 13:00-15:10(MS0013) |
| 3440+3464 | MIE, JUE, VIE | MIE 0', JUE 0', VIE 0' | 0 | 0 | MIE 11:30-12:30(MS0074), JUE 11:30-12:30(MS0074), VIE 13:00-15:10(MS0013) |
| 3439+3464 | LUN, MIE, JUE | LUN 0', MIE 0', JUE 160' | 0 | 160 | LUN 17:20-18:20(MS0013), MIE 11:30-12:30(MS0074), JUE 11:30-12:30(MS0074), JUE 15:10-16:10(MS0013) |
| 3436 | LUN | LUN 0' | 0 | 0 | LUN 19:30-21:20(MS0006) |
| 3438 | JUE | JUE 0' | 0 | 0 | JUE 7:20-9:20(MS0010) |
| 3440 | VIE | VIE 0' | 0 | 0 | VIE 13:00-15:10(MS0013) |
| 3451 | JUE | JUE 0' | 0 | 0 | JUE 12:40-14:40(MS0046) |
| 3439 | LUN, JUE | LUN 0', JUE 0' | 0 | 0 | LUN 17:20-18:20(MS0013), JUE 15:10-16:10(MS0013) |
| 3464 | MIE, JUE | MIE 0', JUE 0' | 0 | 0 | MIE 11:30-12:30(MS0074), JUE 11:30-12:30(MS0074) |

> Sin selección propia del usuario aún; regenerar con selección bajo pedido.
