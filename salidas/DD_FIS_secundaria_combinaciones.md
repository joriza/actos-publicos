# FIS — entradas/DD-Secundaria-2026.xlsx (catálogo completo, sin selección propia)

Reglas vigentes: franjas ocupadas **con ubicación** (`horarios_ocupados.md`); contra franja de escuela
distinta se exige sin solape **y** separación ≥ traslado mínimo (0' mismo edificio, 10' escuelas
cercanas, 30' general); MS0007 solo turnos diurnos; MS0053 excluida permanentemente.
Orden: más cursos → menos días → más empalmes plenos → más empalmes con traslado → menos NP.

## Embudo
```
PASO 0  Archivo original (asignatura FIS)   8 cursos / 7 escuelas
PASO 1  Limpieza (normalizar horarios)       8 cursos / 7 escuelas   (sin pérdidas)
PASO 2  Excluir escuelas (regla general)     4 cursos    (−4 cursos)
PASO 3  Horarios ocupados (con ubicación)     4 cursos    (−4 cursos)
PASO 4  Selección del usuario                pendiente (sin selección aún)
```

## Causa de caída por curso (PASO 0 a 3)

| Ref | Escuela | Causa |
|---|---|---|
| 5404 | MS0002 | escuela excluida (regla general) |
| 5409 | MS0031 | escuela excluida (regla general) |
| 5410 | MS0084 | escuela excluida (regla general) |
| 5411 | MS0084 | escuela excluida (regla general) |
| 5405 | MS0003 | VIE 9:30-12:30 solapa franja 7:40-10:40@MS0005 |
| 5406 | MS0005 | VIE 15:10-17:20 solapa franja 16:00-18:00@MS0004 |
| 5407 | MS0006 | VIE 16:40-17:40 solapa franja 16:00-18:00@MS0004 |
| 5408 | MS0021 | VIE 15:20-18:20 solapa franja 16:00-18:00@MS0004 |

## Elegibles (0)

| Ref | Escuela | Sesiones |
|---|---|---|

## Catálogo de combinaciones (0 grupos: )

Empalmes: sesiones consecutivas sin tiempo muerto. Sin sufijo = empalme pleno (misma escuela o mismo edificio, incluye franja ocupada); Nt = empalmes con traslado justo (cercanas, 10 min sin tiempo muerto).

| Grupo | Días | NP por día | Empalmes | NP semanal | Sesiones |
|---|---|---|---|---|---|

> Sin selección propia del usuario aún; regenerar con selección bajo pedido.
