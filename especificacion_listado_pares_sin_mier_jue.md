## Especificación: "Todos los grupos de 2 cursos — sin miércoles y sin jueves"

Listado vigente al que aplica: `pares_sin_mier_jue.md`.
Documento de revisión: los puntos marcados con ★ son decisiones de prioridad tomadas por el asistente, candidatas a ajuste por el usuario.

---

## 1. Fuente de datos
- **S1.** Entrada: `DD-c3z-2026.xlsx`, hoja `Hoja1`, columnas `Ref, Escuela, Direccion, PID, Lunes…Viernes, Observaciones`. Solo filas con al menos un dato.
- **S2.** Cada fila = **un curso**. `Ref` identifica el curso; `Escuela` (últimos 4 dígitos, ej. 0456) identifica la sede de todas sus sesiones.
- **S3.** Normalización de horarios (formato inconsistente aceptado): separadores `:`, `.`, `,`, `HS`, sin separador (ej. `2030 A 2105`). Una celda puede contener varias franjas unidas por "y/de" (ej. 9033).
- **S4.** Corrección puntual: curso 9026, lunes `18:30-18:05` se interpreta `18:30-19:05`.

## 2. Filtros de exclusión (se aplican ANTES de combinar)
- **S5.** Escuela **0461 excluida** por completo (cursos 9033, 9034, 9035) — queda lejos.
- **S6.** **Días inactivos: miércoles y jueves.** Un curso queda fuera si tiene alguna sesión en esos días. Activo: lunes, martes, viernes.
- **S7. ★** Escuela 0465 (9037-9040) **no se excluye** en el filtro: entra al cálculo como comodín, pero en la práctica sus cursos ya caen por S6 (todos tienen sesión miércoles o jueves). Si se reactivan esos días, 0465 vuelve a aparecer — sin tratamiento especial aparte del filtro de días. → **Revisable**: ¿regla explícita de prioridad contra 0465?

## 3. Universo resultante
- **S8.** Quedan 8 cursos: 9026, 9027, 9029, 9030, 9031, 9043, 9045, 9046 (2 con sesión única: 9031 de 75'; el resto 2 sesiones de 35'-40').

## 4. Reglas de factibilidad de un grupo
- **S9.** Dos sesiones **el mismo día y la misma escuela**: pueden ser contiguas (fin = inicio) o dejar hueco; el **solapamiento** prohíbe el grupo.
- **S10.** Dos sesiones **el mismo día en escuelas distintas**: exige **≥ 30 minutos** entre el fin de una y el inicio de la otra. Más tiempo no penaliza.
- **S11. ★** Los **tiempos muertos en la misma escuela** no tienen tope: cualquier hueco (por grande que sea) deja el grupo factible y solo cuenta en el costo. → **Revisable**: hoy 9026+9027 entra con 155' muertos el martes; con un tope (ej. 120') saldría del listado.
- **S12.** No hay restricción de carga total (cantidad de cursos por día, horas por semana, etc.).

## 5. Costos
- **S13.** **Traslado = 30 minutos fijo**, idéntico para todo par de escuelas distintas. Sin tiempos reales por par de sedes.
- **S14.** **Tiempo muerto** = minutos entre el fin y el inicio de sesiones consecutivas en la **misma escuela** el mismo día.
- **S15.** **No productivo (NP)**: el tiempo de traslado CUENTA como no productivo. NP del grupo = suma de muertos + (traslados × 30), por semana. La columna por día muestra el NP de cada día en minutos (muertos + traslados×30 combinados).
- **S16. ★** La **duración de las sesiones NO pondera** ni en factibilidad ni en orden — se lista solo como dato. → **Revisable**: ¿columna de minutos de cursada por grupo también acá?

## 6. Orden del listado
- **S17. ★** Criterio 1: **menor cantidad de días involucrados** en el grupo.
- **S18. ★** Criterio 2 (desempate): **menor NP** (S15).
- **S19. ★** Desempate final (invisible, para estabilidad): menor número de curso. → Arbitrario; alternativas: más horas de cursada, etc.

## 7. Formato de presentación
- **S20.** Tabla con columnas: **Grupo** (cursos unidos con `+`, escuela entre paréntesis si todos son de la misma) | **Días** | **Costos por día** | **No productivo** | **Sesiones**.
- **S21.** **No productivo por día**: solo los días con sesiones, en orden de semana, en minutos de NP (muertos en sede + traslados × 30, combinados); `0'` = día limpio.
- **S22.** **Sesiones**: todas las sesiones del grupo en **orden cronológico** (por día de la semana y, a igual día, por horario), formato `LUN 18:30-19:05(0456)` con el **código resumido de escuela** entre paréntesis (no el curso).

---

## Puntos clave para la revisión del usuario
1. **S7** — tratamiento de 0465 (comodín vs exclusión explícita).
2. **S11** — tope de tiempo muerto (hoy: inexistente).
3. **S16** — visibilidad de la duración de sesión en este listado.
4. **S19** — desempate final del ordenamiento.
