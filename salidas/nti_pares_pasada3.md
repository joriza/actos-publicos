# DD-NTI-2026 — Catalogo de pares (pasada 3: restricciones horarias)

Rama: pruebas-nti. Analisis INDEPENDIENTE de C3Z.

## NUEVO en pasada 3: horarios OCUPADOS (otras asignaturas)
- Lunes 8:30-12:30 | Martes 9:30-15:00 | Miercoles 7:15-10:15 y 17:30-21:30 | Jueves 17:30-21:30 | Viernes 7:40-10:40 y 16:00-18:00.
- Las franjas ocupadas se tratan como bloques fijos que REQUIEREN TRASLADO: una sesion de curso no puede
  solaparse con ellas y debe dejar 30 min o mas de separacion.
- Cursos descartados por entrar en conflicto: 3428, 3429, 3435, 3437, 3441, 3442, 3448, 3449, 3456, 3463, 3465.

## Reglas acumuladas
- Exclusion de 14 escuelas; MS0007 (Curupayti 714) VIGENTE en turnos diurnos.
- Dias activos: todos. Traslado: 30 min minimo entre sedes distintas.
- NP por dia = hueco real entre sesiones consecutivas, traslado incluido. TECHO: 180 min por dia.
- Orden: dias, luego NP semanal. Modalidades: solo informativas.

## Universo: 7 cursos (3436, 3438, 3439, 3440, 3451, 3459, 3464)

| Curso | Escuela | Direccion | Sesiones (dia, horario, duracion) | Observaciones |
|---|---|---|---|---|
| 3436 | 0006 | CORONDA 2451 | LUN 19:30-21:20 (110') | MODALIDAD: ECONOMIA Y ADMINISTRACION |
| 3438 | 0010 | Dardo Rocha 1105 esquina 9 de Julio | JUE 07:20-09:20 (120') | Modalidad CS |
| 3439 | 0013 | ANGEL RODRIGUEZ 5200 esquina MOSCONI | LUN 17:20-18:20 (60') | ORIENTACIÓN EYA |
| 3440 | 0013 | ANGEL RODRIGUEZ 5200 esquina MOSCONI | VIE 13:00-15:10 (130') | ORIENTACIÓN SOCIALES |
| 3451 | 0046 | Torrent entre Bariloche y Cuenca | JUE 12:40-14:40 (120') |  |
| 3459 | 0062 | Mozart 965 | MIER 11:50-12:50 (60') + VIE 11:50-12:50 (60') |  |
| 3464 | 0074 | ESTANISLAO DEL CAMPO Y GARMENDIA | MIER 11:30-12:30 (60') + JUE 11:30-12:30 (60') |  |

## Catalogo de pares factibles: 17 (orden: dias, luego NP)

| Grupo | Dias | No productivo por dia | No productivo semanal (min) | Sesiones (cronologicas, escuela) |
|---|---|---|---|---|
| 3436+3439 | 1 | LUN:70' | 70 | LUN 17:20-18:20(0013) + LUN 19:30-21:20(0006) |
| 3436+3438 | 2 | LUN:0' · JUE:0' | 0 | LUN 19:30-21:20(0006) + JUE 07:20-09:20(0010) |
| 3436+3440 | 2 | LUN:0' · VIE:0' | 0 | LUN 19:30-21:20(0006) + VIE 13:00-15:10(0013) |
| 3436+3451 | 2 | LUN:0' · JUE:0' | 0 | LUN 19:30-21:20(0006) + JUE 12:40-14:40(0046) |
| 3438+3439 | 2 | LUN:0' · JUE:0' | 0 | LUN 17:20-18:20(0013) + JUE 07:20-09:20(0010) |
| 3438+3440 | 2 | JUE:0' · VIE:0' | 0 | JUE 07:20-09:20(0010) + VIE 13:00-15:10(0013) |
| 3439+3440 (0013) | 2 | LUN:0' · VIE:0' | 0 | LUN 17:20-18:20(0013) + VIE 13:00-15:10(0013) |
| 3439+3451 | 2 | LUN:0' · JUE:0' | 0 | LUN 17:20-18:20(0013) + JUE 12:40-14:40(0046) |
| 3440+3451 | 2 | JUE:0' · VIE:0' | 0 | JUE 12:40-14:40(0046) + VIE 13:00-15:10(0013) |
| 3438+3464 | 2 | MIER:0' · JUE:130' | 130 | MIER 11:30-12:30(0074) + JUE 07:20-09:20(0010) + JUE 11:30-12:30(0074) |
| 3436+3459 | 3 | LUN:0' · MIER:0' · VIE:0' | 0 | LUN 19:30-21:20(0006) + MIER 11:50-12:50(0062) + VIE 11:50-12:50(0062) |
| 3436+3464 | 3 | LUN:0' · MIER:0' · JUE:0' | 0 | LUN 19:30-21:20(0006) + MIER 11:30-12:30(0074) + JUE 11:30-12:30(0074) |
| 3438+3459 | 3 | MIER:0' · JUE:0' · VIE:0' | 0 | MIER 11:50-12:50(0062) + JUE 07:20-09:20(0010) + VIE 11:50-12:50(0062) |
| 3439+3459 | 3 | LUN:0' · MIER:0' · VIE:0' | 0 | LUN 17:20-18:20(0013) + MIER 11:50-12:50(0062) + VIE 11:50-12:50(0062) |
| 3439+3464 | 3 | LUN:0' · MIER:0' · JUE:0' | 0 | LUN 17:20-18:20(0013) + MIER 11:30-12:30(0074) + JUE 11:30-12:30(0074) |
| 3440+3464 | 3 | MIER:0' · JUE:0' · VIE:0' | 0 | MIER 11:30-12:30(0074) + JUE 11:30-12:30(0074) + VIE 13:00-15:10(0013) |
| 3451+3459 | 3 | MIER:0' · JUE:0' · VIE:0' | 0 | MIER 11:50-12:50(0062) + JUE 12:40-14:40(0046) + VIE 11:50-12:50(0062) |