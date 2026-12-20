# Especificación: "Combinaciones con selección" (NTI pasada 3)

Aplica a: `salidas/nti_combinaciones_seleccion.md/.xlsx/.pdf` — commit `cf4140c`, rama `pruebas-nti`.

---

## 1. Fuente de datos
- **S1.** Entrada: `DD-NTI-2026.xlsx`, hoja `Hoja1`, columnas `Ref, Escuela, Direccion, PID, Lunes…Viernes, Observaciones`. Solo filas con al menos un dato. Cada fila = un curso; `Ref` identifica el curso; escuela = últimos 4 dígitos.
- **S2.** Normalización de horarios: separadores `:`, `.`, `,`, `HS`, sin separador; prefijo del día dentro de la celda removido y validado contra la columna (3455); horas sin minutos → `:00` (3442); espacios faltantes ("A14,40", "A20:10"); puntos finales colgantes; una celda puede contener varias franjas unidas por "y/de".
- **S3.** Corrección puntual heredada de C3Z: curso 9026 lunes `18:30-18:05` → `18:30-19:05` (aplica si el curso está en juego).

## 2. Exclusiones acumuladas — REGLA GENERAL
Las exclusiones de escuelas son generales y acumulativas: persisten entre asignaturas, análisis y sesiones,
así como los horarios ocupados. Los cursos excluidos y los días activos son propios de cada selección/fecha.
- **S4.** Escuelas excluidas por distancia — regla general acumulativa (14, para NTI): MS0002, MS0023, MS0029, MS0031, MS0036, MS0040, MS0047, MS0053, MS0056, MS0058, MS0065, MS0071, MS0072, MS0083.
- **S5.** **MS0007 (Curupaytí 714) queda VIGENTE** en turnos diurnos (decisión del usuario). Si aparecen turnos nocturnos en esa escuela, se excluye.
- **S6.** Cursos excluidos por el usuario para esta selección: **3438 y 3459**.
- **S7.** Restricciones de días: NINGUNA (todos los días activos). Las restricciones de días/horarios se reinician al cambiar de archivo origen; las de escuelas persisten.

## 3. Horarios ocupados — REGLA GENERAL (todas las asignaturas)
- **S8.** Franjas ocupadas, REGLA GENERAL aplicable a cualquier asignatura (C3Z, NTI, IAF, futuras), tratadas como bloques fijos que requieren traslado: LUN 8:30–12:30 · MAR 9:30–15:00 · MIE 7:15–10:15 y 17:30–21:30 · JUE 17:30–21:30 · VIE 7:40–10:40 y 16:00–18:00.
- **S9.** Una sesión de curso no puede solaparse con una franja ocupada y debe dejar **≥ 30 min** de separación. Un curso que viole esto queda fuera del universo.

## 4. Factibilidad de un grupo
- **S10.** Misma escuela, mismo día: sesiones contiguas permitidas; solapamiento prohíbe el grupo.
- **S11.** Escuelas distintas, mismo día: hueco real mínimo 30 min (traslado). Más tiempo no penaliza.
- **S12.** Tiempos muertos en la misma escuela: permitidos, sin tope.
- **S13.** **SIN techo de NP diario**: los huecos largos son válidos y se informan (el techo de 180 min/día fue retirado por decisión del usuario).

## 5. Tiempo no productivo
- **S14.** NP por día = suma de los huecos reales entre sesiones consecutivas del mismo día, **con el traslado incluido** (no se suma 30 min aparte).
- **S15.** NP semanal = suma de los NP diarios.

## 6. Orden del listado
- **S16. ★** Criterio 1: **mayor cantidad de cursos** del grupo primero.
- **S17. ★** Criterio 2: menor cantidad de días involucrados.
- **S18. ★** Criterio 3: menor NP semanal.
- **S19. ★** Desempate final: menor número de curso (estabilidad).

## 7. Formato de presentación
- **S20.** Columnas: **Grupo** (cursos con `+`; escuela entre paréntesis si única, o lista de escuelas) | **Días** | **No productivo por día** (min, por día con sesiones) | **NP semanal (min)** | **Sesiones**.
- **S21.** Sesiones en orden cronológico (día de la semana, luego horario), formato `LUN 19:30-21:20(0006)` con el **código resumido de escuela** entre paréntesis.
- **S22.** Al final del listado, sección/tabla de **referencia con los cursos individuales** de la selección (curso, escuela, dirección, sesiones) — para tener a la vista quiénes son los que se combinan.
- **S23.** Salidas en tres formatos: `.md`, `.xlsx` (con hoja de datos y hoja "Notas"), `.pdf` (horizontal A4). Ubicación: carpeta `salidas/`.

## 8. Universo y resultado de esta selección
- **S24.** Selección del usuario: **3436, 3439, 3440, 3451, 3464** (5 cursos, 4 escuelas: 0006, 0013, 0046, 0074).
- **S25.** Resultado: **23 combinaciones** — 2 cuartetos, 7 tríos, 9 pares, 5 cursos solos. NP entre 0' y 70'.

---

## Puntos revisables por el usuario
1. **S4/S5** — lista de escuelas lejanas (se acumula a medida que se detectan).
2. **S6** — cursos fuera de juego (cambian por selección).
3. **S9/S11** — 30 min de traslado uniforme (a reemplazar por tiempos reales cuando se definan).
4. **S13** — techo de NP diario retirado; puede reinstalarse con otro valor.
