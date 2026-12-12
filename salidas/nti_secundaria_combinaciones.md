# NTI — DD-Secundatia-2026.xlsx (catálogo completo, sin selección propia)

Reglas vigentes: franjas ocupadas **con ubicación** (ver `horarios_ocupados.md`); solape estricto
excluyente contra franja de escuela distinta; empalme en la misma escuela viable; ≥30 min entre sedes.
Orden: más cursos → menos días → menos NP.

## Embudo
```
PASO 0  Archivo original (asignatura NTI)    39 cursos / 27 escuelas
PASO 1  Limpieza (normalizar horarios)       39 cursos / 27 escuelas   (sin pérdidas)
PASO 2  Excluir escuelas (regla general)     16 cursos / 7 escuelas    (−23 cursos)
PASO 3  Horarios ocupados (con ubicación)     7 cursos / 7 escuelas     (−9 cursos)
PASO 4  Selección del usuario                pendiente (sin selección aún)
```

## Causa de caída por curso (PASO 3)

| Ref | Escuela | Causa |
|---|---|---|
| 3428 | MS0001 | MIE 17:40-19:25 solapa franja 17:30-21:30@MT0003 (escuela distinta) |
| 3429 | MS0001 | MIE 19:25-21:25 solapa franja 17:30-21:30@MT0003 (escuela distinta) |
| 3435 | MS0006 | MIE 16:40-17:40 solapa franja 17:30-21:30@MT0003 (escuela distinta) |
| 3437 | MS0007 | VIE 16:30-18:25 solapa franja 16:00-18:00@MS0004 (escuela distinta) |
| 3441 | MS0020 | LUN 11:30-12:30 solapa franja 8:30-12:30@MS0005 (escuela distinta) |
| 3442 | MS0020 | VIE 17:00-18:00 solapa franja 16:00-18:00@MS0004 (escuela distinta) |
| 3448 | MS0037 | MIE 7:20-9:20 solapa franja 7:15-10:15@MS0009 (escuela distinta) |
| 3456 | MS0057 | LUN 9:40-11:40 solapa franja 8:30-12:30@MS0005 (escuela distinta) |
| 3465 | MS0075 | MAR 14:45-15:45 solapa franja 13:00-15:00@MT0003 (escuela distinta) |

## Elegibles (7)

| Ref | Escuela | Sesiones |
|---|---|---|
| 3436 | MS0006 | LUN 19:30-21:20 |
| 3438 | MS0010 | JUE 7:20-9:20 |
| 3439 | MS0013 | LUN 17:20-18:20, JUE 10:00-16:10 |
| 3440 | MS0013 | VIE 13:00-15:10 |
| 3449 | MS0037 | JUE 15:05-17:05 |
| 3451 | MS0046 | JUE 12:40-14:40 |
| 3464 | MS0074 | MIE 11:30-12:30, JUE 11:30-12:30 |

## Catálogo de combinaciones (21 grupos: 7 individuales, 10 pares, 4 tríos)

| Grupo | Días | NP por día | NP semanal | Sesiones |
|---|---|---|---|---|
| 3436+3438+3440 | LUN, JUE, VIE | LUN 0' | JUE 0' | VIE 0' | 0 | LUN 19:30-21:20(MS0006), JUE 7:20-9:20(MS0010), VIE 13:00-15:10(MS0013) |
| 3436+3440+3449 | LUN, JUE, VIE | LUN 0' | JUE 0' | VIE 0' | 0 | LUN 19:30-21:20(MS0006), JUE 15:05-17:05(MS0037), VIE 13:00-15:10(MS0013) |
| 3436+3440+3451 | LUN, JUE, VIE | LUN 0' | JUE 0' | VIE 0' | 0 | LUN 19:30-21:20(MS0006), JUE 12:40-14:40(MS0046), VIE 13:00-15:10(MS0013) |
| 3436+3440+3464 | LUN, MIE, JUE, VIE | LUN 0' | MIE 0' | JUE 0' | VIE 0' | 0 | LUN 19:30-21:20(MS0006), MIE 11:30-12:30(MS0074), JUE 11:30-12:30(MS0074), VIE 13:00-15:10(MS0013) |
| 3436+3438 | LUN, JUE | LUN 0' | JUE 0' | 0 | LUN 19:30-21:20(MS0006), JUE 7:20-9:20(MS0010) |
| 3436+3440 | LUN, VIE | LUN 0' | VIE 0' | 0 | LUN 19:30-21:20(MS0006), VIE 13:00-15:10(MS0013) |
| 3436+3449 | LUN, JUE | LUN 0' | JUE 0' | 0 | LUN 19:30-21:20(MS0006), JUE 15:05-17:05(MS0037) |
| 3436+3451 | LUN, JUE | LUN 0' | JUE 0' | 0 | LUN 19:30-21:20(MS0006), JUE 12:40-14:40(MS0046) |
| 3438+3440 | JUE, VIE | JUE 0' | VIE 0' | 0 | JUE 7:20-9:20(MS0010), VIE 13:00-15:10(MS0013) |
| 3440+3449 | JUE, VIE | JUE 0' | VIE 0' | 0 | JUE 15:05-17:05(MS0037), VIE 13:00-15:10(MS0013) |
| 3440+3451 | JUE, VIE | JUE 0' | VIE 0' | 0 | JUE 12:40-14:40(MS0046), VIE 13:00-15:10(MS0013) |
| 3436+3464 | LUN, MIE, JUE | LUN 0' | MIE 0' | JUE 0' | 0 | LUN 19:30-21:20(MS0006), MIE 11:30-12:30(MS0074), JUE 11:30-12:30(MS0074) |
| 3439+3440 | LUN, JUE, VIE | LUN 0' | JUE 0' | VIE 0' | 0 | LUN 17:20-18:20(MS0013), JUE 10:00-16:10(MS0013), VIE 13:00-15:10(MS0013) |
| 3440+3464 | MIE, JUE, VIE | MIE 0' | JUE 0' | VIE 0' | 0 | MIE 11:30-12:30(MS0074), JUE 11:30-12:30(MS0074), VIE 13:00-15:10(MS0013) |
| 3436 | LUN | LUN 0' | 0 | LUN 19:30-21:20(MS0006) |
| 3438 | JUE | JUE 0' | 0 | JUE 7:20-9:20(MS0010) |
| 3440 | VIE | VIE 0' | 0 | VIE 13:00-15:10(MS0013) |
| 3449 | JUE | JUE 0' | 0 | JUE 15:05-17:05(MS0037) |
| 3451 | JUE | JUE 0' | 0 | JUE 12:40-14:40(MS0046) |
| 3439 | LUN, JUE | LUN 0' | JUE 0' | 0 | LUN 17:20-18:20(MS0013), JUE 10:00-16:10(MS0013) |
| 3464 | MIE, JUE | MIE 0' | JUE 0' | 0 | MIE 11:30-12:30(MS0074), JUE 11:30-12:30(MS0074) |

> Sin selección propia del usuario aún. La selección previa de NTI (3436/3439/3440/3451/3464)
> está contenida en este catálogo; regenerar con selección bajo pedido.
