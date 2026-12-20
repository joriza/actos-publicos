# embudo_actos v3 — paquete común con reglas APD v3

Implementa el paquete común `embudo_actos/` (ActosPublicos) con el parser de horarios en regla v3 y el embudo APD mínimo, según el issue «reglas v3» (referencia: apd-scrap `docs/RELACION_ACTOSPUBLICOS.md` L12, commit 2a8a337 `parse_rango`).

## Specs

- S1 (issue, regla v3.1): «Minutos opcionales en cada lado del rango»: `20 A 20:50` → 20:00–20:50; `18  A 21.30 HS` → 18:00–21:30; `13 A 16:20Hs.` → 13:00–16:20; `19 A 19:50` → 19:00–19:50; «los formatos completos `14:50 A 16:50` siguen igual».
- S2 (issue, regla v3.2): «Hora compacta de 4 dígitos se normaliza antes de parsear: `0940` → `09:40`. Ejemplo real: `MA 07:30 HS A 0940 HS` → 07:30–09:40».
- S3 (issue, regla v3.3): «Sigue siendo ilegible»: rango invertido `17:10 a 16:10`; hora inválida `45:00 a 50:00`; rango sin conector `11:40  12:40`.
- S4 (issue, regla v3.4): «Resto de las reglas del embudo sin cambios (v2): filtro de asignaturas autorizadas previo, estado `Publicada`, solape excluyente siempre (misma escuela incluida), misma escuela sin traslado, escuelas distintas gap ≥ 30 min, conflicto/traslado solo entre cursos del MISMO día».
- S5 (issue, verificación): «fecha_fin 2026-08-14, distrito Merlo: 130 ofertas → 25 autorizadas → 9 elegibles / 16 caídas (solape escuela distinta 10, traslado < 30 min 3, ilegible 3). Si embudo_actos no reproduce 9/16 con esos mismos datos, hay desviación de reglas a corregir». Causas multi por oferta (set, precedencia solo al mostrar: solape > traslado > ilegible).

Nota de diseño: el paquete es puro (sin sqlite/openpyxl); datos inyectados. El estado Publicada se filtra con la simulación correspondiente (verificación corre con estados simulados Publicada, como la referencia). ASIGNATURAS_AUTORIZADAS vive en apd-scrap (`apd_scrap.database.schema`) y se inyecta al paquete.

## Tasks

- T1 (S1-S3) [inline, HECHO 761e16c] parser v3 en `embudo_actos/horarios.py` + tests de los 9 casos del issue
- T2 (S4) [inline, HECHO 761e16c] embudo: modelo, filtro autorizadas, conflictos solape/traslado mismo día, causas multi + tests
- T3 (S5) [inline, HECHO ad800dc] verificación de sincronización contra apd.db (2026-08-14, Merlo): 9/16 EXACTO + comparación ige por ige contra referencia
- T4 [inline, HECHO] pyproject instalable (embudo-actos 3.0.0, pip install -e verificado desde fuera del repo) + log en analisis_relacion_apd.md

## Log

- L1 (2026-12-20): usuario pega cuerpo del issue «reglas v3» con «analice antes de ejecutar». Análisis: embudo_actos no existía; objetivo de verificación confirmado contra BD actual (130→25→9/16, referencia simulacion_embudo.py). Rama 261220-embudo-actos-v3 creada desde 261219-analisis-relacion-fusion.
- L2 (2026-12-20): implementación completa T1-T4. Hallazgo de verificación: el desglose de causas del issue (10/3/3) era de un snapshot viejo de la BD; la referencia viva de apd-scrap da 12/4/0 y embudo_actos la reproduce EXACTAMENTE (9 elegibles y 16 caídas idénticas ige por ige, causas idénticas). El 9/16 del issue sí se cumple. Herramientas: prueba_parser_v3.py (9 casos), prueba_embudo_v2.py (11 casos), verificar_sincronizacion_v3.py (conteo), comparar_con_referencia.py (comparación exacta contra simulacion_embudo.py vía subprocess; la referencia reporta por stderr).
- L3 (2026-12-20): verificación de sincronización con remoto pedida por el usuario — C3Z/NTI/IAF con FORZAR_WEB=1 en sus orígenes canónicos: vivos regenerados IDÉNTICOS celda por celda (xlsx + JSON); cross-validación contra los otros 2 orígenes: «sin cursos en este origen, se omite» (cada asignatura existe solo en su origen; sin vivos espurios). Consolidado regenerado (2303 vacantes). Backups en salidas/comparacion-20261220-b/. Elegibles: C3Z [9026,9027], NTI [3436,3438,3439,3440,3451,3459,3464], IAF [5782,5788,5790,5794,5814,5815,5827]. Commits cb1f47b/205660e/e33445c.
