# Horarios ocupados del docente (bloques con ubicación)

Fuente: indicado por el usuario. **Suelen cambiar pero poco en el tiempo** — actualizar este archivo
cuando cambien y regenerar los análisis bajo pedido. **Reverificados por el usuario (2026-12-29,
inicio del acto Titular Interino): los 11 bloques siguen siendo los mismos**; conviene volver a
verificarlos cada cierto tiempo (disposición del usuario). Nota: los cursos 9033/9035 que generan
los bloques de VIE en DM0461 son del acto DD; si desaparecen de la planilla TI, el origen de esos
bloques se revisa con el usuario.

**Fuente única (2026-12-15): la tabla de abajo es la única fuente de las franjas ocupadas.**
El pipeline (`herramientas/pipeline_asignatura.py`) la parsea directamente — ya no hay copia
hardcodeada. Solo se actualiza por orden directa del usuario (regla permanente en `reglas.md`).

**Agenda en Excel (STANDARD)**: `horarios_ocupados.xlsx` (raíz del proyecto) — grilla de 30 min,
bloques fusionados en una sola celda centrada, columnas LUN–VIE al doble de ancho. Se genera desde
esta tabla con `python herramientas/generar_agenda.py` (paso opcional distinto de 30 → sufijo
`_<paso>min.xlsx`). Desde 2026-12-19 el pipeline la **regenera automáticamente** cuando este archivo
es más nuevo que la agenda (a mano solo si el Excel está abierto y bloquea el archivo).

| Día | Horario | Escuela |
|---|---|---|
| LUN | 08:30–12:30 | MS0005 |
| MAR | 09:30–12:30 | MS0005 |
| MAR | 13:00–15:00 | MT0003 |
| MIE | 07:15–10:15 | MS0009 |
| MIE | 17:30–21:30 | MT0003 |
| JUE | 17:30–21:30 | MT0003 |
| VIE | 07:40–10:40 | MS0005 |
| VIE | 16:00–18:00 | MS0004 |
| VIE | 18:30–19:05 | DM0461 |
| VIE | 19:50–21:00 | DM0461 |
| VIE | 21:35–22:10 | DM0461 |

Cursos tomados que generan los bloques de VIE en DM0461 (agregados dic 2026): **9033**
(18:30–19:05 y 21:35–22:10, horario partido en una celda) y **9035** (19:50–21:00).

Regla de factibilidad (**confirmada por el usuario**):

- El **solape estricto es excluyente** entre sesiones de cursada, y entre una sesión y una franja ocupada
  **cuando son de escuelas distintas** (implicaría estar en dos lugares a la vez).
- **Misma escuela**: terminar justo cuando empieza la franja, o empezar justo cuando termina, es viable
  (empalme en sede, sin traslado) — igual que el empalme permitido entre dos cursos de la misma sede.
- **Escuelas distintas**: exigir gap ≥ 30 min (traslado uniforme supuesto; luego real por par de sedes).
- Los traslados entre las propias franjas del docente también suponen ≤ 30 min (MAR MS0005 12:30 → MT0003 13:00: confirmado).

Estado de la validación: lista completa (11 bloques, sin otros horarios ocupados); código MT0003 correcto;
VIE DM0461 = cursos 9033 + 9035 tomados (misma sede: los empalmes/gaps internos 19:05→19:50 y
21:00→21:35 son viables por regla de misma escuela);
solape estricto excluyente solo entre cursadas o contra franja de escuela distinta; el traslado uniforme
de 30 min es lo único relajable cuando estén las distancias reales entre escuelas.
