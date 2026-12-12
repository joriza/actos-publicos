# ActosPublicos

Análisis de ofertas laborales docentes (**DD-c3z-2026.xlsx**, zona C3Z) para agrupar
cursos y **minimizar la cantidad de viajes a los establecimientos** durante la toma
de turnos.

## Problema

Cada fila de la planilla es **un curso** (oferta laboral docente), con 1 o 2 sesiones
semanales en horario vespertino/nocturno, distribuidas en 8 escuelas. La selección de
ofertas se hace **por turno** y no se conoce de antemano cómo se desarrollará, por lo
que se necesitan **combinaciones de 2 o más cursos** que minimicen días involucrados,
traslados y tiempos muertos, para poder decidir en vivo sobre el catálogo.

## Reglas vigentes (resumen)

1. **Misma escuela, mismo día**: sesiones contiguas permitidas (sin traslado); el solapamiento prohíbe la combinación.
2. **Escuelas distintas, mismo día**: hueco real mínimo de **30 minutos** (aproximación uniforme; luego se afinarán tiempos por par de sedes). Más tiempo no penaliza.
3. **Tiempos muertos en la misma escuela**: permitidos, sin tope definido aún.
4. **Tiempo no productivo (NP)**: el hueco real entre sesiones consecutivas de un mismo día, **con el traslado incluido** (no se suma 30 min aparte). NP semanal = suma de los NP diarios.
5. **Escuela 0461**: excluida por distancia.
6. **Escuela 0465** ("posible cierre"): comodín, última instancia, solo si completa una pareja.
7. **Excluyentes**: 9034 y 9035 son idénticos (mismo horario) — solo uno puede tomarse.
8. **Corrección de dato**: curso 9026, lunes `18:30-18:05` se interpreta `18:30-19:05`.
9. **Orden de los listados**: menor cantidad de días involucrados, luego menor NP.
10. Los escenarios de **días activos/inactivos son conmutables** (miércoles, jueves, etc.): se regeneran bajo pedido.

## Archivos

| Archivo | Contenido |
|---|---|
| `reglas.md` | Reglas completas del análisis, hallazgos clave y pendientes |
| `especificacion_listado_pares_sin_mier_jue.md` | Especificación detallada (22 reglas, S1-S22) del listado vigente |
| `pares_sin_mier_jue.md` / `.xlsx` / `.pdf` | Escenario vigente: todos los pares sin miércoles ni jueves (14 pares), en tres formatos |
| `pares_todos_ordenados.md` | Los 140 pares con la semana completa |
| `agrupamientos_con_miercoles.md` | Grupos de 2 a 7 cursos con miércoles activo |
| `agrupamientos_sin_0461.md` | Grupos de 2 a 7 cursos (0461 fuera) |
| `agrupamientos_sin_0461_sin_miercoles.md` | Escenario intermedio (superado) |
| `agrupamientos.md`, `combinaciones.md`, `combinaciones_final.md` | Catálogos anteriores (referencia histórica) |
| `ejemplo_formato_cuadro.md` | Plantilla del formato de tabla preferido |
| `DD-c3z-2026.xlsx` | Planilla fuente (no modificar) |

## Estado y pendientes

- Máximo general: 7 cursos simultáneos factibles (sin restricción de días).
- El bloque 0456 completo implica ~155 min de muertos el martes ("muro" del martes).
- Pendientes: tope aceptable de muertos; ponderar duración de sesión; tiempos reales de traslado por par de sedes; índice por curso para consulta en vivo.

## Formato de los cuadros

Columnas: **Grupo** (cursos con `+`; escuela entre paréntesis si es única) |
**Días** | **No productivo por día** (`X'` = minutos) | **NP semanal** |
**Sesiones** (cronológicas: día, horario, escuela entre paréntesis).

## Cómo retomar

1. Leer `reglas.md` (reglas + pendientes).
2. Definir qué días están activos y qué cursos/escuelas quedan fuera.
3. Regenerar el listado en el formato estándar (`.md` + `.xlsx` + `.pdf`).
