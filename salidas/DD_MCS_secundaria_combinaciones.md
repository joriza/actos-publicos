# MCS — entradas/DD-Secundaria-2026.xlsx (catálogo completo, sin selección propia)

Reglas vigentes: franjas ocupadas **con ubicación** (`horarios_ocupados.md`); contra franja de escuela
distinta se exige sin solape **y** separación ≥ traslado mínimo (0' mismo edificio, 10' escuelas
cercanas, 30' general); MS0007 solo turnos diurnos; MS0053 excluida permanentemente.
Orden: más cursos → menos días → más empalmes plenos → más empalmes con traslado → menos NP.

## Embudo
```
PASO 0  Archivo original (asignatura MCS)   81 cursos / 42 escuelas
PASO 1  Limpieza (normalizar horarios)       81 cursos / 42 escuelas   (sin pérdidas)
PASO 2  Excluir escuelas (regla general)     52 cursos    (−27 cursos)
PASO 3  Horarios ocupados (con ubicación)     52 cursos    (−44 cursos)
PASO 4  Selección del usuario                pendiente (sin selección aún)
```

## Causa de caída por curso (PASO 0 a 3)

| Ref | Escuela | Causa |
|---|---|---|
| 3220 | MS0001 | cierre de curso (Cierre de curso 01/03/2027) |
| 3221 | MS0001 | cierre de curso (Cierre de curso 01/03/2027) |
| 3228 | MS0007 | MS0007 solo turnos diurnos (sesion nocturna) |
| 3241 | MS0023 | escuela excluida (regla general) |
| 3251 | MS0036 | escuela excluida (regla general) |
| 3252 | MS0036 | escuela excluida (regla general) |
| 3256 | MS0040 | escuela excluida (regla general) |
| 3260 | MS0043 | escuela excluida (regla general) |
| 3261 | MS0043 | escuela excluida (regla general) |
| 3267 | MS0047 | escuela excluida (regla general) |
| 3268 | MS0047 | escuela excluida (regla general) |
| 3269 | MS0047 | escuela excluida (regla general) |
| 3275 | MS0053 | escuela excluida (regla general) |
| 3276 | MS0053 | escuela excluida (regla general) |
| 3277 | MS0059 | horario ilegible (excluido por seguridad, revisar dato) |
| 3278 | MS0059 | escuela excluida (regla general) |
| 3280 | MS0062 | escuela excluida (regla general) |
| 3282 | MS0064 | escuela excluida (regla general) |
| 3283 | MS0064 | escuela excluida (regla general) |
| 3284 | MS0064 | escuela excluida (regla general) |
| 3288 | MS0071 | escuela excluida (regla general) |
| 3290 | MS0077 | escuela excluida (regla general) |
| 3291 | MS0080 | escuela excluida (regla general) |
| 3292 | MS0080 | escuela excluida (regla general) |
| 3293 | MS0080 | escuela excluida (regla general) |
| 3294 | MS0080 | escuela excluida (regla general) |
| 3295 | MS0081 | escuela excluida (regla general) |
| 3296 | MS0081 | escuela excluida (regla general) |
| 3297 | MS0081 | escuela excluida (regla general) |
| 3222 | MS0003 | LUN 9:30-11:30 solapa franja 8:30-12:30@MS0005 |
| 3223 | MS0004 | VIE 17:00-18:00 solapa franja 16:00-18:00@MS0004 |
| 3224 | MS0004 | MAR 12:40-14:50 solapa franja 13:00-15:00@MT0003 |
| 3226 | MS0005 | VIE 7:20-9:20 solapa franja 7:40-10:40@MS0005 |
| 3227 | MS0007 | LUN 11:40-12:40 solapa franja 8:30-12:30@MS0005 |
| 3229 | MS0009 | LUN 7:15-9:15 solapa franja 8:30-12:30@MS0005 |
| 3231 | MS0010 | MIE 7:20-9:20 solapa franja 7:15-10:15@MS0009 |
| 3232 | MS0013 | MAR 15:10-16:10 deja solo 10' a franja 13:00-15:00@MT0003 (necesita 30') |
| 3233 | MS0013 | VIE 7:30-9:40 solapa franja 7:40-10:40@MS0005 |
| 3234 | MS0013 | MAR 10:50-12:50 deja solo 10' a franja 13:00-15:00@MT0003 (necesita 30') |
| 3235 | MS0016 | MIE 7:20-9:20 solapa franja 7:15-10:15@MS0009 |
| 3236 | MS0017 | MAR 15:00-17:00 deja solo 0' a franja 13:00-15:00@MT0003 (necesita 30') |
| 3237 | MS0017 | MAR 15:00-16:00 deja solo 0' a franja 13:00-15:00@MT0003 (necesita 30') |
| 3239 | MS0020 | MIE 17:00-18:00 solapa franja 17:30-21:30@MT0003 |
| 3242 | MS0024 | VIE 14:50-15:50 deja solo 10' a franja 16:00-18:00@MS0004 (necesita 30') |
| 3243 | MS0025 | MIE 8:10-9:10 solapa franja 7:15-10:15@MS0009 |
| 3244 | MS0026 | LUN 7:30-9:30 solapa franja 8:30-12:30@MS0005 |
| 3246 | MS0026 | MAR 7:30-9:30 deja solo 0' a franja 9:30-12:30@MS0005 (necesita 30') |
| 3247 | MS0026 | MIE 16:15-17:15 deja solo 15' a franja 17:30-21:30@MT0003 (necesita 30') |
| 3248 | MS0030 | LUN 11:40-12:40 solapa franja 8:30-12:30@MS0005 |
| 3249 | MS0035 | VIE 14:45-16:45 solapa franja 16:00-18:00@MS0004 |
| 3253 | MS0037 | VIE 9:35-12:35 solapa franja 7:40-10:40@MS0005 |
| 3254 | MS0037 | MAR 11:35-12:35 deja solo 25' a franja 13:00-15:00@MT0003 (necesita 30') |
| 3255 | MS0037 | VIE 9:35-11:35 solapa franja 7:40-10:40@MS0005 |
| 3257 | MS0041 | LUN 11:40-12:40 solapa franja 8:30-12:30@MS0005 |
| 3258 | MS0041 | VIE 17:20-18:20 solapa franja 16:00-18:00@MS0004 |
| 3259 | MS0042 | VIE 7:20-9:20 solapa franja 7:40-10:40@MS0005 |
| 3262 | MS0045 | LUN 9:45-11:45 solapa franja 8:30-12:30@MS0005 |
| 3263 | MS0045 | MIE 15:10-17:10 deja solo 20' a franja 17:30-21:30@MT0003 (necesita 30') |
| 3264 | MS0045 | VIE 17:15-18:10 solapa franja 16:00-18:00@MS0004 |
| 3265 | MS0046 | MAR 15:00-17:00 deja solo 0' a franja 13:00-15:00@MT0003 (necesita 30') |
| 3266 | MS0046 | MAR 11:40-12:40 deja solo 20' a franja 13:00-15:00@MT0003 (necesita 30') |
| 3270 | MS0048 | LUN 7:15-9:15 solapa franja 8:30-12:30@MS0005 |
| 3271 | MS0048 | MAR 15:00-17:00 deja solo 0' a franja 13:00-15:00@MT0003 (necesita 30') |
| 3272 | MS0048 | VIE 7:15-9:15 solapa franja 7:40-10:40@MS0005 |
| 3273 | MS0048 | MIE 9:30-11:30 solapa franja 7:15-10:15@MS0009 |
| 3279 | MS0061 | MAR 13:45-14:45 solapa franja 13:00-15:00@MT0003 |
| 3281 | MS0063 | MIE 15:15-17:15 deja solo 15' a franja 17:30-21:30@MT0003 (necesita 30') |
| 3285 | MS0066 | VIE 10:30-11:30 solapa franja 7:40-10:40@MS0005 |
| 3286 | MS0066 | VIE 10:30-11:30 solapa franja 7:40-10:40@MS0005 |
| 3287 | MS0067 | MIE 15:05-17:05 deja solo 25' a franja 17:30-21:30@MT0003 (necesita 30') |
| 3289 | MS0076 | MIE 16:45-17:45 solapa franja 17:30-21:30@MT0003 |
| 3298 | MS0085 | MAR 7:10-9:10 deja solo 20' a franja 9:30-12:30@MS0005 (necesita 30') |
| 3299 | MS0085 | MIE 7:10-9:10 solapa franja 7:15-10:15@MS0009 |

## Elegibles (8)

| Ref | Escuela | Sesiones |
|---|---|---|
| 3219 | MS0001 | LUN 20:30-22:15, MAR 19:25-20:15 |
| 3225 | MS0004 | LUN 17:00-18:00, MAR 16:00-18:00 |
| 3230 | MS0009 | LUN 17:00-18:00, MAR 16:00-18:00 |
| 3238 | MS0017 | LUN 19:55-21:45, MAR 19:55-21:45 |
| 3240 | MS0022 | LUN 14:50-15:50, MAR 16:00-18:00 |
| 3245 | MS0026 | MIE 10:45-12:45, JUE 11:45-12:45 |
| 3250 | MS0035 | MAR 7:10-8:10, MIE 11:25-12:25, JUE 11:25-12:25 |
| 3274 | MS0048 | MIE 12:45-14:45, JUE 12:45-14:45 |

## Catálogo de combinaciones (47 grupos: 8 de 1, 21 de 2, 18 de 3)

Empalmes: sesiones consecutivas sin tiempo muerto. Sin sufijo = empalme pleno (misma escuela o mismo edificio, incluye franja ocupada); Nt = empalmes con traslado justo (cercanas, 10 min sin tiempo muerto).

| Grupo | Días | NP por día | Empalmes | NP semanal | Sesiones |
|---|---|---|---|---|---|
| 3225+3238+3245 | LUN, MAR, MIE, JUE | LUN 115', MAR 115', MIE 0', JUE 0' | 0 | 230 | LUN 17:00-18:00(MS0004), LUN 19:55-21:45(MS0017), MAR 16:00-18:00(MS0004), MAR 19:55-21:45(MS0017), MIE 10:45-12:45(MS0026), JUE 11:45-12:45(MS0026) |
| 3225+3238+3274 | LUN, MAR, MIE, JUE | LUN 115', MAR 115', MIE 0', JUE 0' | 0 | 230 | LUN 17:00-18:00(MS0004), LUN 19:55-21:45(MS0017), MAR 16:00-18:00(MS0004), MAR 19:55-21:45(MS0017), MIE 12:45-14:45(MS0048), JUE 12:45-14:45(MS0048) |
| 3230+3238+3245 | LUN, MAR, MIE, JUE | LUN 115', MAR 115', MIE 0', JUE 0' | 0 | 230 | LUN 17:00-18:00(MS0009), LUN 19:55-21:45(MS0017), MAR 16:00-18:00(MS0009), MAR 19:55-21:45(MS0017), MIE 10:45-12:45(MS0026), JUE 11:45-12:45(MS0026) |
| 3230+3238+3274 | LUN, MAR, MIE, JUE | LUN 115', MAR 115', MIE 0', JUE 0' | 0 | 230 | LUN 17:00-18:00(MS0009), LUN 19:55-21:45(MS0017), MAR 16:00-18:00(MS0009), MAR 19:55-21:45(MS0017), MIE 12:45-14:45(MS0048), JUE 12:45-14:45(MS0048) |
| 3219+3225+3245 | LUN, MAR, MIE, JUE | LUN 150', MAR 85', MIE 0', JUE 0' | 0 | 235 | LUN 17:00-18:00(MS0004), LUN 20:30-22:15(MS0001), MAR 16:00-18:00(MS0004), MAR 19:25-20:15(MS0001), MIE 10:45-12:45(MS0026), JUE 11:45-12:45(MS0026) |
| 3219+3225+3274 | LUN, MAR, MIE, JUE | LUN 150', MAR 85', MIE 0', JUE 0' | 0 | 235 | LUN 17:00-18:00(MS0004), LUN 20:30-22:15(MS0001), MAR 16:00-18:00(MS0004), MAR 19:25-20:15(MS0001), MIE 12:45-14:45(MS0048), JUE 12:45-14:45(MS0048) |
| 3219+3230+3245 | LUN, MAR, MIE, JUE | LUN 150', MAR 85', MIE 0', JUE 0' | 0 | 235 | LUN 17:00-18:00(MS0009), LUN 20:30-22:15(MS0001), MAR 16:00-18:00(MS0009), MAR 19:25-20:15(MS0001), MIE 10:45-12:45(MS0026), JUE 11:45-12:45(MS0026) |
| 3219+3230+3274 | LUN, MAR, MIE, JUE | LUN 150', MAR 85', MIE 0', JUE 0' | 0 | 235 | LUN 17:00-18:00(MS0009), LUN 20:30-22:15(MS0001), MAR 16:00-18:00(MS0009), MAR 19:25-20:15(MS0001), MIE 12:45-14:45(MS0048), JUE 12:45-14:45(MS0048) |
| 3238+3240+3245 | LUN, MAR, MIE, JUE | LUN 245', MAR 115', MIE 0', JUE 0' | 0 | 360 | LUN 14:50-15:50(MS0022), LUN 19:55-21:45(MS0017), MAR 16:00-18:00(MS0022), MAR 19:55-21:45(MS0017), MIE 10:45-12:45(MS0026), JUE 11:45-12:45(MS0026) |
| 3238+3240+3274 | LUN, MAR, MIE, JUE | LUN 245', MAR 115', MIE 0', JUE 0' | 0 | 360 | LUN 14:50-15:50(MS0022), LUN 19:55-21:45(MS0017), MAR 16:00-18:00(MS0022), MAR 19:55-21:45(MS0017), MIE 12:45-14:45(MS0048), JUE 12:45-14:45(MS0048) |
| 3219+3240+3245 | LUN, MAR, MIE, JUE | LUN 280', MAR 85', MIE 0', JUE 0' | 0 | 365 | LUN 14:50-15:50(MS0022), LUN 20:30-22:15(MS0001), MAR 16:00-18:00(MS0022), MAR 19:25-20:15(MS0001), MIE 10:45-12:45(MS0026), JUE 11:45-12:45(MS0026) |
| 3219+3240+3274 | LUN, MAR, MIE, JUE | LUN 280', MAR 85', MIE 0', JUE 0' | 0 | 365 | LUN 14:50-15:50(MS0022), LUN 20:30-22:15(MS0001), MAR 16:00-18:00(MS0022), MAR 19:25-20:15(MS0001), MIE 12:45-14:45(MS0048), JUE 12:45-14:45(MS0048) |
| 3225+3238+3250 | LUN, MAR, MIE, JUE | LUN 115', MAR 585', MIE 0', JUE 0' | 0 | 700 | LUN 17:00-18:00(MS0004), LUN 19:55-21:45(MS0017), MAR 7:10-8:10(MS0035), MAR 16:00-18:00(MS0004), MAR 19:55-21:45(MS0017), MIE 11:25-12:25(MS0035), JUE 11:25-12:25(MS0035) |
| 3230+3238+3250 | LUN, MAR, MIE, JUE | LUN 115', MAR 585', MIE 0', JUE 0' | 0 | 700 | LUN 17:00-18:00(MS0009), LUN 19:55-21:45(MS0017), MAR 7:10-8:10(MS0035), MAR 16:00-18:00(MS0009), MAR 19:55-21:45(MS0017), MIE 11:25-12:25(MS0035), JUE 11:25-12:25(MS0035) |
| 3219+3225+3250 | LUN, MAR, MIE, JUE | LUN 150', MAR 555', MIE 0', JUE 0' | 0 | 705 | LUN 17:00-18:00(MS0004), LUN 20:30-22:15(MS0001), MAR 7:10-8:10(MS0035), MAR 16:00-18:00(MS0004), MAR 19:25-20:15(MS0001), MIE 11:25-12:25(MS0035), JUE 11:25-12:25(MS0035) |
| 3219+3230+3250 | LUN, MAR, MIE, JUE | LUN 150', MAR 555', MIE 0', JUE 0' | 0 | 705 | LUN 17:00-18:00(MS0009), LUN 20:30-22:15(MS0001), MAR 7:10-8:10(MS0035), MAR 16:00-18:00(MS0009), MAR 19:25-20:15(MS0001), MIE 11:25-12:25(MS0035), JUE 11:25-12:25(MS0035) |
| 3238+3240+3250 | LUN, MAR, MIE, JUE | LUN 245', MAR 585', MIE 0', JUE 0' | 0 | 830 | LUN 14:50-15:50(MS0022), LUN 19:55-21:45(MS0017), MAR 7:10-8:10(MS0035), MAR 16:00-18:00(MS0022), MAR 19:55-21:45(MS0017), MIE 11:25-12:25(MS0035), JUE 11:25-12:25(MS0035) |
| 3219+3240+3250 | LUN, MAR, MIE, JUE | LUN 280', MAR 555', MIE 0', JUE 0' | 0 | 835 | LUN 14:50-15:50(MS0022), LUN 20:30-22:15(MS0001), MAR 7:10-8:10(MS0035), MAR 16:00-18:00(MS0022), MAR 19:25-20:15(MS0001), MIE 11:25-12:25(MS0035), JUE 11:25-12:25(MS0035) |
| 3225+3238 | LUN, MAR | LUN 115', MAR 115' | 0 | 230 | LUN 17:00-18:00(MS0004), LUN 19:55-21:45(MS0017), MAR 16:00-18:00(MS0004), MAR 19:55-21:45(MS0017) |
| 3230+3238 | LUN, MAR | LUN 115', MAR 115' | 0 | 230 | LUN 17:00-18:00(MS0009), LUN 19:55-21:45(MS0017), MAR 16:00-18:00(MS0009), MAR 19:55-21:45(MS0017) |
| 3219+3225 | LUN, MAR | LUN 150', MAR 85' | 0 | 235 | LUN 17:00-18:00(MS0004), LUN 20:30-22:15(MS0001), MAR 16:00-18:00(MS0004), MAR 19:25-20:15(MS0001) |
| 3219+3230 | LUN, MAR | LUN 150', MAR 85' | 0 | 235 | LUN 17:00-18:00(MS0009), LUN 20:30-22:15(MS0001), MAR 16:00-18:00(MS0009), MAR 19:25-20:15(MS0001) |
| 3238+3240 | LUN, MAR | LUN 245', MAR 115' | 0 | 360 | LUN 14:50-15:50(MS0022), LUN 19:55-21:45(MS0017), MAR 16:00-18:00(MS0022), MAR 19:55-21:45(MS0017) |
| 3219+3240 | LUN, MAR | LUN 280', MAR 85' | 0 | 365 | LUN 14:50-15:50(MS0022), LUN 20:30-22:15(MS0001), MAR 16:00-18:00(MS0022), MAR 19:25-20:15(MS0001) |
| 3219+3245 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | 0 | LUN 20:30-22:15(MS0001), MAR 19:25-20:15(MS0001), MIE 10:45-12:45(MS0026), JUE 11:45-12:45(MS0026) |
| 3219+3274 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | 0 | LUN 20:30-22:15(MS0001), MAR 19:25-20:15(MS0001), MIE 12:45-14:45(MS0048), JUE 12:45-14:45(MS0048) |
| 3225+3245 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | 0 | LUN 17:00-18:00(MS0004), MAR 16:00-18:00(MS0004), MIE 10:45-12:45(MS0026), JUE 11:45-12:45(MS0026) |
| 3225+3274 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | 0 | LUN 17:00-18:00(MS0004), MAR 16:00-18:00(MS0004), MIE 12:45-14:45(MS0048), JUE 12:45-14:45(MS0048) |
| 3230+3245 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | 0 | LUN 17:00-18:00(MS0009), MAR 16:00-18:00(MS0009), MIE 10:45-12:45(MS0026), JUE 11:45-12:45(MS0026) |
| 3230+3274 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | 0 | LUN 17:00-18:00(MS0009), MAR 16:00-18:00(MS0009), MIE 12:45-14:45(MS0048), JUE 12:45-14:45(MS0048) |
| 3238+3245 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | 0 | LUN 19:55-21:45(MS0017), MAR 19:55-21:45(MS0017), MIE 10:45-12:45(MS0026), JUE 11:45-12:45(MS0026) |
| 3238+3274 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | 0 | LUN 19:55-21:45(MS0017), MAR 19:55-21:45(MS0017), MIE 12:45-14:45(MS0048), JUE 12:45-14:45(MS0048) |
| 3240+3245 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | 0 | LUN 14:50-15:50(MS0022), MAR 16:00-18:00(MS0022), MIE 10:45-12:45(MS0026), JUE 11:45-12:45(MS0026) |
| 3240+3274 | LUN, MAR, MIE, JUE | LUN 0', MAR 0', MIE 0', JUE 0' | 0 | 0 | LUN 14:50-15:50(MS0022), MAR 16:00-18:00(MS0022), MIE 12:45-14:45(MS0048), JUE 12:45-14:45(MS0048) |
| 3225+3250 | LUN, MAR, MIE, JUE | LUN 0', MAR 470', MIE 0', JUE 0' | 0 | 470 | LUN 17:00-18:00(MS0004), MAR 7:10-8:10(MS0035), MAR 16:00-18:00(MS0004), MIE 11:25-12:25(MS0035), JUE 11:25-12:25(MS0035) |
| 3230+3250 | LUN, MAR, MIE, JUE | LUN 0', MAR 470', MIE 0', JUE 0' | 0 | 470 | LUN 17:00-18:00(MS0009), MAR 7:10-8:10(MS0035), MAR 16:00-18:00(MS0009), MIE 11:25-12:25(MS0035), JUE 11:25-12:25(MS0035) |
| 3240+3250 | LUN, MAR, MIE, JUE | LUN 0', MAR 470', MIE 0', JUE 0' | 0 | 470 | LUN 14:50-15:50(MS0022), MAR 7:10-8:10(MS0035), MAR 16:00-18:00(MS0022), MIE 11:25-12:25(MS0035), JUE 11:25-12:25(MS0035) |
| 3219+3250 | LUN, MAR, MIE, JUE | LUN 0', MAR 675', MIE 0', JUE 0' | 0 | 675 | LUN 20:30-22:15(MS0001), MAR 7:10-8:10(MS0035), MAR 19:25-20:15(MS0001), MIE 11:25-12:25(MS0035), JUE 11:25-12:25(MS0035) |
| 3238+3250 | LUN, MAR, MIE, JUE | LUN 0', MAR 705', MIE 0', JUE 0' | 0 | 705 | LUN 19:55-21:45(MS0017), MAR 7:10-8:10(MS0035), MAR 19:55-21:45(MS0017), MIE 11:25-12:25(MS0035), JUE 11:25-12:25(MS0035) |
| 3219 | LUN, MAR | LUN 0', MAR 0' | 0 | 0 | LUN 20:30-22:15(MS0001), MAR 19:25-20:15(MS0001) |
| 3225 | LUN, MAR | LUN 0', MAR 0' | 0 | 0 | LUN 17:00-18:00(MS0004), MAR 16:00-18:00(MS0004) |
| 3230 | LUN, MAR | LUN 0', MAR 0' | 0 | 0 | LUN 17:00-18:00(MS0009), MAR 16:00-18:00(MS0009) |
| 3238 | LUN, MAR | LUN 0', MAR 0' | 0 | 0 | LUN 19:55-21:45(MS0017), MAR 19:55-21:45(MS0017) |
| 3240 | LUN, MAR | LUN 0', MAR 0' | 0 | 0 | LUN 14:50-15:50(MS0022), MAR 16:00-18:00(MS0022) |
| 3245 | MIE, JUE | MIE 0', JUE 0' | 0 | 0 | MIE 10:45-12:45(MS0026), JUE 11:45-12:45(MS0026) |
| 3274 | MIE, JUE | MIE 0', JUE 0' | 0 | 0 | MIE 12:45-14:45(MS0048), JUE 12:45-14:45(MS0048) |
| 3250 | MAR, MIE, JUE | MAR 0', MIE 0', JUE 0' | 0 | 0 | MAR 7:10-8:10(MS0035), MIE 11:25-12:25(MS0035), JUE 11:25-12:25(MS0035) |

> Sin selección propia del usuario aún; regenerar con selección bajo pedido.
