# Horarios ocupados del docente (bloques con ubicación)

Fuente: indicado por el usuario. **Suelen cambiar pero poco en el tiempo** — actualizar este archivo
cuando cambien y regenerar los análisis bajo pedido. Vigencia: rama `pruebas-secundaria-fis`, dic 2025.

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

Regla de factibilidad (**confirmada por el usuario**):

- El **solape estricto es excluyente** entre sesiones de cursada, y entre una sesión y una franja ocupada
  **cuando son de escuelas distintas** (implicaría estar en dos lugares a la vez).
- **Misma escuela**: terminar justo cuando empieza la franja, o empezar justo cuando termina, es viable
  (empalme en sede, sin traslado) — igual que el empalme permitido entre dos cursos de la misma sede.
- **Escuelas distintas**: exigir gap ≥ 30 min (traslado uniforme supuesto; luego real por par de sedes).
- Los traslados entre las propias franjas del docente también suponen ≤ 30 min (MAR MS0005 12:30 → MT0003 13:00: confirmado).

Estado de la validación: lista completa (8 bloques, sin otros horarios ocupados); código MT0003 correcto;
solape estricto excluyente solo entre cursadas o contra franja de escuela distinta; el traslado uniforme
de 30 min es lo único relajable cuando estén las distancias reales entre escuelas.
