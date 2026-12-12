# MTM — DD-Secundatia-2026.xlsx (catálogo completo, sin selección propia)

Reglas vigentes: franjas ocupadas **con ubicación** (`horarios_ocupados.md`); contra franja de escuela
distinta se exige sin solape **y** ≥30 min de separación; empalme en la misma escuela viable; ≥30 min entre
sedes; MS0007 solo turnos diurnos; MS0053 excluida permanentemente. Orden: más cursos → menos días → menos NP.

## Embudo
```
PASO 0  Archivo original (asignatura MTM)   128 cursos / 51 escuelas
PASO 1  Limpieza (normalizar horarios)       128 cursos / 51 escuelas   (sin pérdidas)
PASO 2  Excluir escuelas (regla general)     65 cursos    (−63 cursos)
PASO 3  Horarios ocupados (con ubicación)     10 cursos    (−55 cursos)
PASO 4  Selección del usuario                pendiente (sin selección aún)
```

## Causa de caída por curso (PASO 2 y 3)

| Ref | Escuela | Causa |
|---|---|---|
| 3302 | MS0002 | escuela excluida (regla general) |
| 3315 | MS0007 | MS0007 solo turnos diurnos (sesion nocturna) |
| 3316 | MS0007 | MS0007 solo turnos diurnos (sesion nocturna) |
| 3323 | MS0015 | escuela excluida (regla general) |
| 3324 | MS0015 | escuela excluida (regla general) |
| 3325 | MS0015 | escuela excluida (regla general) |
| 3326 | MS0015 | escuela excluida (regla general) |
| 3333 | MS0023 | escuela excluida (regla general) |
| 3334 | MS0023 | escuela excluida (regla general) |
| 3340 | MS0027 | escuela excluida (regla general) |
| 3341 | MS0027 | escuela excluida (regla general) |
| 3345 | MS0031 | escuela excluida (regla general) |
| 3347 | MS0033 | escuela excluida (regla general) |
| 3348 | MS0033 | escuela excluida (regla general) |
| 3353 | MS0036 | escuela excluida (regla general) |
| 3354 | MS0036 | escuela excluida (regla general) |
| 3355 | MS0036 | escuela excluida (regla general) |
| 3356 | MS0036 | escuela excluida (regla general) |
| 3357 | MS0036 | escuela excluida (regla general) |
| 3358 | MS0036 | escuela excluida (regla general) |
| 3359 | MS0036 | escuela excluida (regla general) |
| 3361 | MS0040 | escuela excluida (regla general) |
| 3362 | MS0040 | escuela excluida (regla general) |
| 3365 | MS0043 | escuela excluida (regla general) |
| 3366 | MS0043 | escuela excluida (regla general) |
| 3367 | MS0043 | escuela excluida (regla general) |
| 3368 | MS0043 | escuela excluida (regla general) |
| 3369 | MS0043 | escuela excluida (regla general) |
| 3370 | MS0043 | escuela excluida (regla general) |
| 3371 | MS0043 | escuela excluida (regla general) |
| 3372 | MS0043 | escuela excluida (regla general) |
| 3380 | MS0050 | escuela excluida (regla general) |
| 3384 | MS0053 | escuela excluida (regla general) |
| 3385 | MS0053 | escuela excluida (regla general) |
| 3386 | MS0054 | escuela excluida (regla general) |
| 3387 | MS0054 | escuela excluida (regla general) |
| 3388 | MS0054 | escuela excluida (regla general) |
| 3389 | MS0056 | escuela excluida (regla general) |
| 3390 | MS0059 | escuela excluida (regla general) |
| 3391 | MS0062 | escuela excluida (regla general) |
| 3392 | MS0062 | escuela excluida (regla general) |
| 3393 | MS0062 | escuela excluida (regla general) |
| 3394 | MS0064 | escuela excluida (regla general) |
| 3395 | MS0064 | escuela excluida (regla general) |
| 3396 | MS0065 | escuela excluida (regla general) |
| 3397 | MS0065 | escuela excluida (regla general) |
| 3398 | MS0065 | escuela excluida (regla general) |
| 3399 | MS0065 | escuela excluida (regla general) |
| 3400 | MS0065 | escuela excluida (regla general) |
| 3401 | MS0065 | escuela excluida (regla general) |
| 3402 | MS0065 | escuela excluida (regla general) |
| 3403 | MS0065 | escuela excluida (regla general) |
| 3407 | MS0071 | escuela excluida (regla general) |
| 3408 | MS0072 | escuela excluida (regla general) |
| 3409 | MS0072 | escuela excluida (regla general) |
| 3410 | MS0072 | escuela excluida (regla general) |
| 3411 | MS0073 | escuela excluida (regla general) |
| 3414 | MS0077 | escuela excluida (regla general) |
| 3415 | MS0077 | escuela excluida (regla general) |
| 3416 | MS0080 | escuela excluida (regla general) |
| 3417 | MS0080 | escuela excluida (regla general) |
| 3418 | MS0084 | escuela excluida (regla general) |
| 3419 | MS0084 | escuela excluida (regla general) |
| 3300 | MS0001 | MIE 21:25-22:15 solapa franja 17:30-21:30@MT0003 |
| 3301 | MS0001 | VIE 17:40-19:25 solapa franja 16:00-18:00@MS0004 |
| 3303 | MS0003 | VIE 9:30-11:30 solapa franja 7:40-10:40@MS0005 |
| 3304 | MS0003 | VIE 15:20-17:20 solapa franja 16:00-18:00@MS0004 |
| 3306 | MS0003 | JUE 15:20-17:20 deja solo 10' a franja 17:30-21:30@MT0003 (necesita 30') |
| 3307 | MS0003 | VIE 9:30-11:30 solapa franja 7:40-10:40@MS0005 |
| 3308 | MS0004 | MAR 14:50-17:00 solapa franja 13:00-15:00@MT0003 |
| 3309 | MS0005 | MAR 9:30-11:40 solapa franja 9:30-12:30@MS0005 |
| 3310 | MS0005 | MIE 15:10-17:20 deja solo 10' a franja 17:30-21:30@MT0003 (necesita 30') |
| 3311 | MS0005 | MAR 15:10-17:20 deja solo 10' a franja 13:00-15:00@MT0003 (necesita 30') |
| 3312 | MS0005 | VIE 7:20-9:20 solapa franja 7:40-10:40@MS0005 |
| 3313 | MS0005 | MIE 9:30-11:40 solapa franja 7:15-10:15@MS0009 |
| 3314 | MS0006 | MAR 14:40-16:40 solapa franja 13:00-15:00@MT0003 |
| 3318 | MS0007 | MIE 17:00-18:00 solapa franja 17:30-21:30@MT0003 |
| 3319 | MS0007 | VIE 17:00-18:00 solapa franja 16:00-18:00@MS0004 |
| 3320 | MS0013 | MAR 11:50-12:50 deja solo 10' a franja 13:00-15:00@MT0003 (necesita 30') |
| 3321 | MS0013 | VIE 9:40-11:50 solapa franja 7:40-10:40@MS0005 |
| 3322 | MS0013 | JUE 17:20-18:20 solapa franja 17:30-21:30@MT0003 |
| 3327 | MS0016 | JUE 16:50-17:40 solapa franja 17:30-21:30@MT0003 |
| 3328 | MS0016 | MIE 16:40-17:40 solapa franja 17:30-21:30@MT0003 |
| 3330 | MS0017 | MIE 18:00-19:50 solapa franja 17:30-21:30@MT0003 |
| 3331 | MS0017 | LUN 12:45-14:45 deja solo 15' a franja 8:30-12:30@MS0005 (necesita 30') |
| 3332 | MS0017 | VIE 17:00-18:00 solapa franja 16:00-18:00@MS0004 |
| 3336 | MS0026 | VIE 15:15-17:15 solapa franja 16:00-18:00@MS0004 |
| 3337 | MS0026 | MIE 9:45-11:45 solapa franja 7:15-10:15@MS0009 |
| 3339 | MS0026 | MIE 7:30-9:30 solapa franja 7:15-10:15@MS0009 |
| 3342 | MS0030 | VIE 9:40-11:40 solapa franja 7:40-10:40@MS0005 |
| 3343 | MS0030 | LUN 7:20-9:20 solapa franja 8:30-12:30@MS0005 |
| 3344 | MS0030 | LUN 9:40-11:40 solapa franja 8:30-12:30@MS0005 |
| 3349 | MS0034 | VIE 9:45-11:45 solapa franja 7:40-10:40@MS0005 |
| 3350 | MS0034 | VIE 7:25-9:25 solapa franja 7:40-10:40@MS0005 |
| 3351 | MS0035 | MIE 16:45-17:45 solapa franja 17:30-21:30@MT0003 |
| 3352 | MS0035 | MAR 7:10-9:10 deja solo 20' a franja 9:30-12:30@MS0005 (necesita 30') |
| 3360 | MS0037 | VIE 9:35-11:35 solapa franja 7:40-10:40@MS0005 |
| 3363 | MS0041 | LUN 7:20-9:20 solapa franja 8:30-12:30@MS0005 |
| 3364 | MS0041 | LUN 9:40-11:40 solapa franja 8:30-12:30@MS0005 |
| 3374 | MS0045 | VIE 15:10-17:10 solapa franja 16:00-18:00@MS0004 |
| 3376 | MS0045 | JUE 17:10-18:10 solapa franja 17:30-21:30@MT0003 |
| 3377 | MS0046 | VIE 17:00-18:00 solapa franja 16:00-18:00@MS0004 |
| 3378 | MS0046 | VIE 7:20-9:20 solapa franja 7:40-10:40@MS0005 |
| 3379 | MS0048 | VIE 7:15-9:15 solapa franja 7:40-10:40@MS0005 |
| 3382 | MS0051 | JUE 15:20-17:20 deja solo 10' a franja 17:30-21:30@MT0003 (necesita 30') |
| 3383 | MS0052 | MAR 9:45-11:45 solapa franja 9:30-12:30@MS0005 |
| 3405 | MS0069 | MAR 14:40-16:40 solapa franja 13:00-15:00@MT0003 |
| 3406 | MS0070 | VIE 7:20-9:20 solapa franja 7:40-10:40@MS0005 |
| 3412 | MS0074 | MAR 11:30-12:30 solapa franja 9:30-12:30@MS0005 |
| 3413 | MS0076 | VIE 7:10-9:10 solapa franja 7:40-10:40@MS0005 |
| 3420 | MS2130 | VIE 7:30-9:40 solapa franja 7:40-10:40@MS0005 |
| 3421 | MS2130 | MAR 13:00-15:10 solapa franja 13:00-15:00@MT0003 |
| 3422 | MS2130 | MAR 7:30-9:40 solapa franja 9:30-12:30@MS0005 |
| 3423 | MS2130 | MAR 9:40-10:40 solapa franja 9:30-12:30@MS0005 |
| 3424 | MS2130 | MIE 9:40-11:50 solapa franja 7:15-10:15@MS0009 |
| 3425 | MS2130 | MAR 15:10-17:20 deja solo 10' a franja 13:00-15:00@MT0003 (necesita 30') |
| 3426 | MS2130 | JUE 15:10-17:20 deja solo 10' a franja 17:30-21:30@MT0003 (necesita 30') |
| 3427 | MS3061 | VIE 14:40-16:40 solapa franja 16:00-18:00@MS0004 |

## Elegibles (10)

| Ref | Escuela | Sesiones |
|---|---|---|
| 3305 | MS0003 | MIE 13:00-15:00, JUE 13:00-15:00 |
| 3317 | MS0007 | LUN 15:00-17:00, MAR 16:00-18:00 |
| 3329 | MS0017 | MAR 19:55-21:45, VIE 19:55-21:45 |
| 3335 | MS0025 | LUN 13:20-15:20, JUE 13:20-15:20 |
| 3338 | MS0026 | MIE 12:00-15:00, JUE 12:00-13:00 |
| 3346 | MS0032 | MIE 11:40-12:40, JUE 9:30-12:40 |
| 3373 | MS0045 | MIE 11:50-12:50, JUE 7:30-9:30, VIE 11:50-12:50 |
| 3375 | MS0045 | LUN 15:10-17:10, MAR 17:10-18:10, VIE 11:50-12:50 |
| 3381 | MS0051 | LUN 15:20-17:20, JUE 13:00-15:00 |
| 3404 | MS0069 | MIE 14:40-16:40, JUE 14:40-16:40 |

## Catálogo de combinaciones (53 grupos: 10 de 1, 23 de 2, 17 de 3, 3 de 4)

| Grupo | Días | NP por día | NP semanal | Sesiones |
|---|---|---|---|---|
| 3317+3329+3346+3404 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 115', MIE 120', JUE 120', VIE 0' | 355 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MAR 19:55-21:45(MS0017), MIE 11:40-12:40(MS0032), MIE 14:40-16:40(MS0069), JUE 9:30-12:40(MS0032), JUE 14:40-16:40(MS0069), VIE 19:55-21:45(MS0017) |
| 3329+3346+3375+3404 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 105', MIE 120', JUE 120', VIE 425' | 770 | LUN 15:10-17:10(MS0045), MAR 17:10-18:10(MS0045), MAR 19:55-21:45(MS0017), MIE 11:40-12:40(MS0032), MIE 14:40-16:40(MS0069), JUE 9:30-12:40(MS0032), JUE 14:40-16:40(MS0069), VIE 11:50-12:50(MS0045), VIE 19:55-21:45(MS0017) |
| 3317+3329+3373+3404 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 115', MIE 110', JUE 310', VIE 425' | 960 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MAR 19:55-21:45(MS0017), MIE 11:50-12:50(MS0045), MIE 14:40-16:40(MS0069), JUE 7:30-9:30(MS0045), JUE 14:40-16:40(MS0069), VIE 11:50-12:50(MS0045), VIE 19:55-21:45(MS0017) |
| 3317+3346+3404 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 120', JUE 120' | 240 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MIE 11:40-12:40(MS0032), MIE 14:40-16:40(MS0069), JUE 9:30-12:40(MS0032), JUE 14:40-16:40(MS0069) |
| 3329+3346+3404 | MAR, MIE, JUE, VIE | MAR 0', MIE 120', JUE 120', VIE 0' | 240 | MAR 19:55-21:45(MS0017), MIE 11:40-12:40(MS0032), MIE 14:40-16:40(MS0069), JUE 9:30-12:40(MS0032), JUE 14:40-16:40(MS0069), VIE 19:55-21:45(MS0017) |
| 3329+3373+3404 | MAR, MIE, JUE, VIE | MAR 0', MIE 110', JUE 310', VIE 425' | 845 | MAR 19:55-21:45(MS0017), MIE 11:50-12:50(MS0045), MIE 14:40-16:40(MS0069), JUE 7:30-9:30(MS0045), JUE 14:40-16:40(MS0069), VIE 11:50-12:50(MS0045), VIE 19:55-21:45(MS0017) |
| 3329+3335+3346 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 0', MIE 0', JUE 40', VIE 0' | 40 | LUN 13:20-15:20(MS0025), MAR 19:55-21:45(MS0017), MIE 11:40-12:40(MS0032), JUE 9:30-12:40(MS0032), JUE 13:20-15:20(MS0025), VIE 19:55-21:45(MS0017) |
| 3305+3317+3329 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 115', MIE 0', JUE 0', VIE 0' | 115 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MAR 19:55-21:45(MS0017), MIE 13:00-15:00(MS0003), JUE 13:00-15:00(MS0003), VIE 19:55-21:45(MS0017) |
| 3317+3329+3338 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 115', MIE 0', JUE 0', VIE 0' | 115 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MAR 19:55-21:45(MS0017), MIE 12:00-15:00(MS0026), JUE 12:00-13:00(MS0026), VIE 19:55-21:45(MS0017) |
| 3317+3329+3346 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 115', MIE 0', JUE 0', VIE 0' | 115 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MAR 19:55-21:45(MS0017), MIE 11:40-12:40(MS0032), JUE 9:30-12:40(MS0032), VIE 19:55-21:45(MS0017) |
| 3317+3329+3404 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 115', MIE 0', JUE 0', VIE 0' | 115 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MAR 19:55-21:45(MS0017), MIE 14:40-16:40(MS0069), JUE 14:40-16:40(MS0069), VIE 19:55-21:45(MS0017) |
| 3346+3375+3404 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 0', MIE 120', JUE 120', VIE 0' | 240 | LUN 15:10-17:10(MS0045), MAR 17:10-18:10(MS0045), MIE 11:40-12:40(MS0032), MIE 14:40-16:40(MS0069), JUE 9:30-12:40(MS0032), JUE 14:40-16:40(MS0069), VIE 11:50-12:50(MS0045) |
| 3317+3373+3404 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 0', MIE 110', JUE 310', VIE 0' | 420 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MIE 11:50-12:50(MS0045), MIE 14:40-16:40(MS0069), JUE 7:30-9:30(MS0045), JUE 14:40-16:40(MS0069), VIE 11:50-12:50(MS0045) |
| 3305+3329+3375 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 105', MIE 0', JUE 0', VIE 425' | 530 | LUN 15:10-17:10(MS0045), MAR 17:10-18:10(MS0045), MAR 19:55-21:45(MS0017), MIE 13:00-15:00(MS0003), JUE 13:00-15:00(MS0003), VIE 11:50-12:50(MS0045), VIE 19:55-21:45(MS0017) |
| 3329+3338+3375 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 105', MIE 0', JUE 0', VIE 425' | 530 | LUN 15:10-17:10(MS0045), MAR 17:10-18:10(MS0045), MAR 19:55-21:45(MS0017), MIE 12:00-15:00(MS0026), JUE 12:00-13:00(MS0026), VIE 11:50-12:50(MS0045), VIE 19:55-21:45(MS0017) |
| 3329+3346+3375 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 105', MIE 0', JUE 0', VIE 425' | 530 | LUN 15:10-17:10(MS0045), MAR 17:10-18:10(MS0045), MAR 19:55-21:45(MS0017), MIE 11:40-12:40(MS0032), JUE 9:30-12:40(MS0032), VIE 11:50-12:50(MS0045), VIE 19:55-21:45(MS0017) |
| 3329+3375+3404 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 105', MIE 0', JUE 0', VIE 425' | 530 | LUN 15:10-17:10(MS0045), MAR 17:10-18:10(MS0045), MAR 19:55-21:45(MS0017), MIE 14:40-16:40(MS0069), JUE 14:40-16:40(MS0069), VIE 11:50-12:50(MS0045), VIE 19:55-21:45(MS0017) |
| 3317+3329+3373 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 115', MIE 0', JUE 0', VIE 425' | 540 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MAR 19:55-21:45(MS0017), MIE 11:50-12:50(MS0045), JUE 7:30-9:30(MS0045), VIE 11:50-12:50(MS0045), VIE 19:55-21:45(MS0017) |
| 3329+3373+3381 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 0', MIE 0', JUE 210', VIE 425' | 635 | LUN 15:20-17:20(MS0051), MAR 19:55-21:45(MS0017), MIE 11:50-12:50(MS0045), JUE 7:30-9:30(MS0045), JUE 13:00-15:00(MS0051), VIE 11:50-12:50(MS0045), VIE 19:55-21:45(MS0017) |
| 3329+3335+3373 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 0', MIE 0', JUE 230', VIE 425' | 655 | LUN 13:20-15:20(MS0025), MAR 19:55-21:45(MS0017), MIE 11:50-12:50(MS0045), JUE 7:30-9:30(MS0045), JUE 13:20-15:20(MS0025), VIE 11:50-12:50(MS0045), VIE 19:55-21:45(MS0017) |
| 3346+3404 | MIE, JUE | MIE 120', JUE 120' | 240 | MIE 11:40-12:40(MS0032), MIE 14:40-16:40(MS0069), JUE 9:30-12:40(MS0032), JUE 14:40-16:40(MS0069) |
| 3335+3346 | LUN, MIE, JUE | LUN 0', MIE 0', JUE 40' | 40 | LUN 13:20-15:20(MS0025), MIE 11:40-12:40(MS0032), JUE 9:30-12:40(MS0032), JUE 13:20-15:20(MS0025) |
| 3317+3329 | LUN, MAR, VIE | LUN 0', MAR 115', VIE 0' | 115 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MAR 19:55-21:45(MS0017), VIE 19:55-21:45(MS0017) |
| 3373+3404 | MIE, JUE, VIE | MIE 110', JUE 310', VIE 0' | 420 | MIE 11:50-12:50(MS0045), MIE 14:40-16:40(MS0069), JUE 7:30-9:30(MS0045), JUE 14:40-16:40(MS0069), VIE 11:50-12:50(MS0045) |
| 3329+3375 | LUN, MAR, VIE | LUN 0', MAR 105', VIE 425' | 530 | LUN 15:10-17:10(MS0045), MAR 17:10-18:10(MS0045), MAR 19:55-21:45(MS0017), VIE 11:50-12:50(MS0045), VIE 19:55-21:45(MS0017) |
| 3305+3317 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MIE 13:00-15:00(MS0003), JUE 13:00-15:00(MS0003) |
| 3305+3329 | MAR, MIE, JUE, VIE | MAR 0', MIE 0', JUE 0', VIE 0' | 0 | MAR 19:55-21:45(MS0017), MIE 13:00-15:00(MS0003), JUE 13:00-15:00(MS0003), VIE 19:55-21:45(MS0017) |
| 3317+3338 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MIE 12:00-15:00(MS0026), JUE 12:00-13:00(MS0026) |
| 3317+3346 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MIE 11:40-12:40(MS0032), JUE 9:30-12:40(MS0032) |
| 3317+3404 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MIE 14:40-16:40(MS0069), JUE 14:40-16:40(MS0069) |
| 3329+3335 | LUN, MAR, JUE, VIE | LUN 0', MAR 0', JUE 0', VIE 0' | 0 | LUN 13:20-15:20(MS0025), MAR 19:55-21:45(MS0017), JUE 13:20-15:20(MS0025), VIE 19:55-21:45(MS0017) |
| 3329+3338 | MAR, MIE, JUE, VIE | MAR 0', MIE 0', JUE 0', VIE 0' | 0 | MAR 19:55-21:45(MS0017), MIE 12:00-15:00(MS0026), JUE 12:00-13:00(MS0026), VIE 19:55-21:45(MS0017) |
| 3329+3346 | MAR, MIE, JUE, VIE | MAR 0', MIE 0', JUE 0', VIE 0' | 0 | MAR 19:55-21:45(MS0017), MIE 11:40-12:40(MS0032), JUE 9:30-12:40(MS0032), VIE 19:55-21:45(MS0017) |
| 3329+3381 | LUN, MAR, JUE, VIE | LUN 0', MAR 0', JUE 0', VIE 0' | 0 | LUN 15:20-17:20(MS0051), MAR 19:55-21:45(MS0017), JUE 13:00-15:00(MS0051), VIE 19:55-21:45(MS0017) |
| 3329+3404 | MAR, MIE, JUE, VIE | MAR 0', MIE 0', JUE 0', VIE 0' | 0 | MAR 19:55-21:45(MS0017), MIE 14:40-16:40(MS0069), JUE 14:40-16:40(MS0069), VIE 19:55-21:45(MS0017) |
| 3373+3381 | LUN, MIE, JUE, VIE | LUN 0', MIE 0', JUE 210', VIE 0' | 210 | LUN 15:20-17:20(MS0051), MIE 11:50-12:50(MS0045), JUE 7:30-9:30(MS0045), JUE 13:00-15:00(MS0051), VIE 11:50-12:50(MS0045) |
| 3335+3373 | LUN, MIE, JUE, VIE | LUN 0', MIE 0', JUE 230', VIE 0' | 230 | LUN 13:20-15:20(MS0025), MIE 11:50-12:50(MS0045), JUE 7:30-9:30(MS0045), JUE 13:20-15:20(MS0025), VIE 11:50-12:50(MS0045) |
| 3329+3373 | MAR, MIE, JUE, VIE | MAR 0', MIE 0', JUE 0', VIE 425' | 425 | MAR 19:55-21:45(MS0017), MIE 11:50-12:50(MS0045), JUE 7:30-9:30(MS0045), VIE 11:50-12:50(MS0045), VIE 19:55-21:45(MS0017) |
| 3305+3375 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 0', MIE 0', JUE 0', VIE 0' | 0 | LUN 15:10-17:10(MS0045), MAR 17:10-18:10(MS0045), MIE 13:00-15:00(MS0003), JUE 13:00-15:00(MS0003), VIE 11:50-12:50(MS0045) |
| 3317+3373 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 0', MIE 0', JUE 0', VIE 0' | 0 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007), MIE 11:50-12:50(MS0045), JUE 7:30-9:30(MS0045), VIE 11:50-12:50(MS0045) |
| 3338+3375 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 0', MIE 0', JUE 0', VIE 0' | 0 | LUN 15:10-17:10(MS0045), MAR 17:10-18:10(MS0045), MIE 12:00-15:00(MS0026), JUE 12:00-13:00(MS0026), VIE 11:50-12:50(MS0045) |
| 3346+3375 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 0', MIE 0', JUE 0', VIE 0' | 0 | LUN 15:10-17:10(MS0045), MAR 17:10-18:10(MS0045), MIE 11:40-12:40(MS0032), JUE 9:30-12:40(MS0032), VIE 11:50-12:50(MS0045) |
| 3375+3404 | LUN, MAR, MIE, JUE, VIE | LUN 0', MAR 0', MIE 0', JUE 0', VIE 0' | 0 | LUN 15:10-17:10(MS0045), MAR 17:10-18:10(MS0045), MIE 14:40-16:40(MS0069), JUE 14:40-16:40(MS0069), VIE 11:50-12:50(MS0045) |
| 3305 | MIE, JUE | MIE 0', JUE 0' | 0 | MIE 13:00-15:00(MS0003), JUE 13:00-15:00(MS0003) |
| 3317 | LUN, MAR | LUN 0', MAR 0' | 0 | LUN 15:00-17:00(MS0007), MAR 16:00-18:00(MS0007) |
| 3329 | MAR, VIE | MAR 0', VIE 0' | 0 | MAR 19:55-21:45(MS0017), VIE 19:55-21:45(MS0017) |
| 3335 | LUN, JUE | LUN 0', JUE 0' | 0 | LUN 13:20-15:20(MS0025), JUE 13:20-15:20(MS0025) |
| 3338 | MIE, JUE | MIE 0', JUE 0' | 0 | MIE 12:00-15:00(MS0026), JUE 12:00-13:00(MS0026) |
| 3346 | MIE, JUE | MIE 0', JUE 0' | 0 | MIE 11:40-12:40(MS0032), JUE 9:30-12:40(MS0032) |
| 3381 | LUN, JUE | LUN 0', JUE 0' | 0 | LUN 15:20-17:20(MS0051), JUE 13:00-15:00(MS0051) |
| 3404 | MIE, JUE | MIE 0', JUE 0' | 0 | MIE 14:40-16:40(MS0069), JUE 14:40-16:40(MS0069) |
| 3373 | MIE, JUE, VIE | MIE 0', JUE 0', VIE 0' | 0 | MIE 11:50-12:50(MS0045), JUE 7:30-9:30(MS0045), VIE 11:50-12:50(MS0045) |
| 3375 | LUN, MAR, VIE | LUN 0', MAR 0', VIE 0' | 0 | LUN 15:10-17:10(MS0045), MAR 17:10-18:10(MS0045), VIE 11:50-12:50(MS0045) |

> Sin selección propia del usuario aún; regenerar con selección bajo pedido.
