# Análisis FÍSICA (FIS) — DD-Secundatia-2026.xlsx

Fuente: planilla Secundaria 2026 (2.775 filas, ~80 asignaturas). Filas de FIS detectadas
por el código entre paréntesis de la celda de asignatura: `(FIS) FÍSICA` → 8 cursos (refs 5404–5411).

## Embudo

```
PASO 0  Archivo original (fila FIS)          8 cursos / 7 escuelas
PASO 1  Limpieza (normalizar horarios)       8 cursos / 7 escuelas   (sin pérdidas)
PASO 2  Excluir escuelas (regla general)     4 cursos / 4 escuelas   (−4 cursos: MS0002, MS0031, MS0084 x2)
PASO 3  Horarios ocupados (regla general)    0 cursos                (−4 cursos)
```
**Resultado: 0 cursos elegibles → no hay catálogo de combinaciones para FIS.**

## Detalle por curso

Franjas ocupadas con ubicación (ver `horarios_ocupados.md`); solape estricto contra franja de escuela
distinta = excluyente; empalme en la misma escuela = viable. Ningún caso FIS cae en el borde viable.

| Ref | Escuela | Turno | Sesiones | Causa de caída |
|---|---|---|---|---|
| 5404 | MS0002 | M | MIE 7:30-8:30, JUE 9:40-11:50 | escuela excluida (regla general) |
| 5405 | MS0003 | M | VIE 9:30-12:30 | solapa franja VIE 7:40-10:40 @ MS0005 (escuela distinta) |
| 5406 | MS0005 | T | JUE 15:10-16:10, VIE 15:10-17:20 | solapa franja VIE 16:00-18:00 @ MS0004 (escuela distinta) |
| 5407 | MS0006 | T | MAR 12:30-14:30, VIE 16:40-17:40 | solapa franjas MAR 13:00-15:00 @ MT0003 y VIE 16:00-18:00 @ MS0004 (distintas) |
| 5408 | MS0021 | T | VIE 15:20-18:20 | solapa franja VIE 16:00-18:00 @ MS0004 (escuela distinta) |
| 5409 | MS0031 | M | MAR 11:30-12:30, MIE 7:10-9:10 | escuela excluida (regla general) |
| 5410 | MS0084 | T | MAR 13:00-15:00, MIE 14:00-15:00 | escuela excluida (regla general) |
| 5411 | MS0084 | M | JUE 7:30-9:30, VIE 9:50-10:50 | escuela excluida (regla general) |

## Notas
- La escuela MS0007 sigue vigente en turnos diurnos, pero ningún curso FIS pertenece a ella.
- Los 4 cursos que superan el filtro de escuelas caen todos por franjas ocupadas, 3 de ellos
  por la franja de viernes 16:00-18:00 (las cursadas vespertinas de FIS caen adentro).
- Si el usuario relaja o mueve sus franjas ocupadas (p. ej. la de viernes a la tarde), el
  análisis de FIS se regenera bajo pedido.