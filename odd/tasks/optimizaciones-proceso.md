# Optimizaciones al proceso del pipeline

Trabajo por etapas en rama `optimizaciones-proceso`, con confirmación del usuario antes de cada etapa. Origen del análisis: exploración read-only de 2025 (informe entregado en sesión).

## Ronda 4 (auditoría 2026-12-19 post-ronda-3, 13 hallazgos)

- Etapa 1 — Fuente única de solape/hueco/traslado (hallazgos 1+12): `horarios.solapan()` y `horarios.hueco()` únicas (antes repetidas en `compat`, P3, `rehabilita_via_ancla` y `n_empalmes` del pipeline); `MISMO_EDIFICIO`/`CERCANIAS`/`gap_min()` migran a `coords.py` (datos de geografía, accesibles via `gap_min()`/`grupo_de()`). Commit `45d98af`. [LISTA: diferencial 0 celdas en vivo NTI (621 comparadas), logs de corrida idénticos, prueba_regla_ocupacion verde, gaps verificados 0/10/30]
- Etapa 2 — Regex de PID única (hallazgo 2): `origen.pid_de_celda()` única (regex `\(([^)]+)\)` anclada al inicio); la política de fallback la elige explícitamente cada consumidor (`fallback_crudo=True` en pipeline con `.upper()` propio, `''` en consolidar), eliminando la divergencia silenciosa. Commit `2bebd12`. [LISTA: diferencial 0 celdas en consolidado (48.384) y en vivo NTI (621, contra HEAD pre-etapa), logs idénticos en ambas corridas, prueba_regla_ocupacion verde; `re` deja de importarse en consolidar]
- Etapa 3 — Importabilidad y parses (hallazgos 3+4): `actualizar_origenes_web.principal(argv)` (todo el flujo a nivel de módulo → función con rc 0/1, errores a stderr; CLI idéntico) y `generar_agenda.main(argv=None)` con retorno de código; el pipeline los llama por import (import diferido para la agenda) en vez de `subprocess` — sin proceso nuevo ni re-import de openpyxl por corrida; `abrir_xlsx_valido_bytes()` devuelve el workbook de la validación y se reusa como `wbv` (3 parses de los mismos bytes → 2). Commit `b7eb710`. [LISTA: import silencioso, nivel inválido → stderr+exit 1, agenda CLI vs import 0 diferencias, vivo NTI 621 celdas 0 diferencias contra HEAD pre-etapa, logs idénticos, prueba_regla_ocupacion verde]
- Etapa 4 — Menores (hallazgos 5-11 y 13): helper único de red `red.curl()` (coords.resolver_enlace + actualizar_origenes_web); `escuelas_del_origen` usa `origen.col_hdr`/`norm_encabezado`; `prueba_regla_ocupacion` valida contra el predicado único `esta_ocupado` (ya no re-implementa la regla); vocabulario de días derivado de `DIAS_TITULO` + `DIAS_COD` (sin 3 literales); `traslado_txt` memoizado por identidad de datos (igual que banda_efectiva/zona_ancla); índice O(1) por pid (`_indexar_por_pid`, re-filtrado O(códigos×filas) eliminado); `tamanos()` única fuente del tamaño de grupo (generar_catalogo/generar_vivo); cleanups: sin re-imports en `elegibles_de_vivos`, `codigo_escuela` en vez de `RE_ESCUELA.search`, un solo bucle de estilo para los dos encabezados, `except ValueError` (única excepción que lanza hm_celdas), `max()` en vez de `sorted()[-1]`, `compat` sin unpacking sin uso. Config: `.ruff.toml` con `src = ["herramientas"]` (elimina el I001 preexistente de todo el proyecto sin tocar imports). Descartado con justificación: mover `es_color_rojo` de horarios a origen (churn sin beneficio, ya documentado como compartido); `guardar()` de coords sin try (preexistente a propósito: fallar debe propagar). Commit `869b753`. [LISTA: diferencial 0 celdas en vivo NTI (621) y consolidado (48.384) contra HEAD pre-etapa, logs idénticos en ambas corridas, prueba_regla_ocupacion verde, memo de traslado_txt verificado, validador bytes True/False, I001 del proyecto en 0] [LISTA: diferencial 0 celdas en vivo NTI (621 comparadas), logs de corrida idénticos, prueba_regla_ocupacion verde, gaps verificados 0/10/30]

## Specs

- S1: "Cree una nueva rama y trabaje en esta nueva rama." (verificado: `optimizaciones-proceso`)
- S2: "realice las correcciones por etapa, comenzando en el orden que considere mas adecuado."
- S3: "indique cada tarea de cada etapa antes de comenzar, esperando mi confirmacion en cada etapa"

## Etapas

- Etapa 1 — Protección: A2 (validar descarga web antes de sobrescribir) + A3 (reparar prueba_regla_ocupacion.py). [pendiente confirmación]
- Etapa 2 — Proceso: A1 (default pipeline → origen Google). [LISTA: T3, commit `8160d52`, tag 'secundaria-google' verificado, regresion verde]
- Etapa 3 — Correcciones: B1 (ref float en consolidar), B2 (SAB en consolidado), B3 (aviso filas descartadas en horarios), B4 (detección ROJO por tonos de tema). [LISTA: T4/T5 commit `f2383e5`, T6 commit `d000e40`, T7 commit `ff4aa7a`; diferencial 0 celdas, regresión verde]
- Etapa 4 — Fricción: A4 (frescura consolidado), A5 (auto-regenerar agenda), A6 (domicilio al JSON). [LISTA: T8/T9 commit `f9eb4e2`, T10 commit `33ad9fd`; verificados con escenarios reales]
- Etapa B (auditoría DRY 2026-12-19, ronda 2): B1 regla única de correcciones "solo repara lo ilegible o sin dato, aviso si el día es legible" (decisión usuario, criterio conservador), B2 docs (vocabularios distintos a propósito; NP por contenido), B3 consolidar header-based con fallback. Commit `752ede5`.
- Etapa C (última de la ronda 2, commit `78abb2a`): C1 generar_catalogo por backtracking con poda + memo de compat (equivalencia verificada contra enumeración 2^n: salida idéntica, 18 cursos sintéticos 0.16s→0.00s); C2 una lectura de coords por asignatura. Diferencial real 0 celdas + regresión verde. AUDITORÍA DE RONDA 2 CERRADA: todo lo relevado quedó implementado, descartado con justificación (universos actuales no requieren más poda) o documentado (NP por contenido, vocabularios a propósito).

## Ronda 3 (auditoría 2026-12-19, 15 hallazgos H1-H15)

- Etapa 1 — Fuente única: T11 (H1/H8) mapeo encabezado→columnas unificado en origen.py (norm_encabezado, cols_dias_hdr con salvage de orden, col_hdr); pipeline y consolidar consumen los helpers compartidos. T12 (H2) política de aplicación de correcciones como única función correcciones.aplicar_correcciones; pipeline y consolidar consultan la decisión aplicar/ignorar en un solo lugar. [LISTA: diferencial 0 celdas en consolidado y en vivo NTI; prueba_regla_ocupacion verde]
- Etapa 2 — Docs (pendiente): H5/H6 actualizar reglas.md (orden P2 real, EXCL congelado, ubicación de FR y CORRECCIONES).
- Etapa 2 — Docs: T13 (H5/H6) reglas.md sincronizado con el código: EXCL marcado como congelado/comentario con advertencia de no re-agregar; orden real del filtro P2 (ilegible → ocupado → sede-ancla → banda ROJO/ROJO+ con rehabilitación vía ancla); FR fuente única horarios_ocupados.md via horarios.py; CORRECCIONES fuente única correcciones.py con política aplicar_correcciones. [LISTA: sin cambios de código; verificación de lectura contra pipeline_asignatura.py:437-456 y :69-77]
- Etapa 3 — Rendimiento (pendiente): H3 hoist de coords + memo por escuela; H4 main() en pipeline, eliminar duplicación de elegibles en coords.py.
- Etapa 3 — Rendimiento: T14 (H3) coords.py memoizado (cargar por proceso, banda_efectiva y zona_ancla por escuela con identidad de datos); el pipeline carga coords UNA vez por corrida (viaja en D['coords']) en vez de por asignatura. T15 (H4) pipeline import-seguro: argv/tag/simulación via _configurar() y efectos de agenda/consolidado via _avisar_agenda_y_consolidado(), ambos solo desde main(); helper único elegibles_de_vivos() junto al módulo que escribe los vivos, y coords.py --verificar lo consume (se elimina el bucle duplicado). [LISTA: import silencioso verificado, memos consistentes, elegibles NTI ok, diferencial 0 filas vivo NTI, prueba_regla_ocupacion verde]
- Etapa 4 — Menores: T16 (H7) predicado único de ocupación/cierre en origen.py (esta_ocupado, es_cierre_de_curso), usado por pipeline y consolidar. T17 (H10) origenes_vigentes() + CONSOLIDADO_XLSX como fuente única en origen.py. T18 (H11) regex de escuela única (origen.RE_ESCUELA/codigo_escuela) + tiene_digitos compartido. T19 (H12) ref_int tolerante única en origen.py (pipeline explota, consolidar salta fila — decisión documentada). T20 (H13) lookup O(1) por_ref en P2 y Counter en consolidar. T21 (H14) np_por_dia única implementación del NP por día + tamaños de grupo derivados de las tuplas de refs (sin contar '+'). T22 (H15) actualizar_origenes_web lee/parsea los mismos bytes una sola vez (es_xlsx_valido_bytes); generar_agenda sin doble escuela_en, sin re-import de coords y leyenda compartida. H9 (rutas CWD vs __file__) DESCARTADO CON JUSTIFICACIÓN: unificar cambia el comportamiento hermético del test (prueba_regla_ocupacion depende de la mezcla); requiere verificación propia, se documenta como decisión. [LISTA: diferencial 0 filas en consolidado y vivo NTI; agenda intacta tras lock de Excel (smoke via paso 15 min, correcto); validador bytes True/False; regresión verde; los orígenes web se refrescaron como efecto de validar el script (actualización normal, con .bak)]
- RONDA 3 CERRADA (2026-12-19): 15 hallazgos relevados, todos implementados (H1-H8, H10-H15) o descartados con justificación (H9).

## Log (continuación)

- L3 (corte de slice): la rama alcanza 402 líneas cambiadas en 9 commits → límite de slice reviewable. Siguiente etapa (si la hay) empieza slice nuevo. Entrega (push/PR/merge): decisión del usuario.

## Tareas

- T1 (S2, Etapa 1, commit `f55780d`): validar descarga en actualizar_origenes_web.py: backup `.bak` + chequeo de contenido xlsx antes de sobrescribir. [LISTA: verificado con descarga real, HTML invalido rechazado, validacion via BytesIO]
- T2 (S2, Etapa 1, commit `219f2d5`): reparar prueba_regla_ocupacion.py: vocabulario vigente, salidas a temp, sin red, sin path hardcodeado; snapshots refijados al dato 2026-12-19. [LISTA: verde, hermetica]

## Log

- L1 (petición original): "Cree una nueva rama y trabaje en esta nueva rama. realice las correcciones por etapa, comenzando en el orden que considere mas adecuado. indique cada tarea de cada etapa antes de comenzar, esperando mi confirmacion en cada etapa"
- L2: rama `optimizaciones-proceso` creada desde main (e90dde6).

## Log (ronda 3)

- L4: "ok, inicie la primer etapa" — confirmación de la Etapa 1 de la ronda 3 (H1/H8 fuente única de mapeo de encabezados y días; H2 política de correcciones como función única). Verificado: consolidar y pipeline NTI contra línea base con 0 celdas de diferencia; prueba_regla_ocupacion.py verde.
- L5: corte de slice de la ronda 3 Etapa 1: commit `cb4916f` lleva la rama a ~804 líneas cambiadas desde origin/main (nuevo slice). Entrega (push/PR/merge): decisión del usuario.
- L6: "si" — confirmación de la Etapa 2 (docs). reglas.md actualizado en 4 puntos (H5/H6); commit incluido en Etapa 2.
- L7: "si" — confirmación de la Etapa 3 (rendimiento). T14/T15; verificado con import silencioso, memos, diferencial 0 filas y regresión verde.
- L8: "ejecute la etapa siguiente" — confirmación de la Etapa 4 (menores). T16-T22; H9 descartado con justificación. Aclaración al usuario sobre memoización y haversine pedida y aplicada al README (sección Notas técnicas, commit 7a2b707).
- L9: "pushee a remoto, documente todo lo necesario, cierre acá, voy a limpiar contexto." — entrega: push de la rama a origin (sin PR/merge: sin orden). Pendiente deliberado: archivos de dato/salidas sin commitear (entradas/*, horarios_ocupados.*, salidas/*, borrado de especificacion_listado_pares_sin_mier_jue.pdf y cambio en pdt-actosPublicos.md) — quedan en el working tree para decisión del usuario.

## Log (ronda 4)

- L10: "Analice profundamente el proyecto... DRY... optimizaciones" + "ordene los pasos en etapas segun considere mas apropiado, ejecute la primer etapa." — auditoría ronda 4 (13 hallazgos, ver memoria auditoria-dry-ronda-4) y ejecución de la Etapa 1 (hallazgos 1+12): solapan()/hueco() únicas en horarios.py, geografía de traslados a coords.py. Commit `45d98af`. Verificado: diferencial 0 celdas (vivo NTI, 621 comparadas), logs de corrida idénticos, regresión verde. Slice: la rama supera las ~400 líneas desde origin/main (23 commits) — el corte de slice ya estaba registrado en L3; la entrega (push/PR/merge) sigue siendo decisión del usuario.
- Etapas restantes pendientes de confirmación: E2 regex de PID única (origen.pid_de_celda, políticas de fallback explícitas); E3 importabilidad y parses (principal(argv) en actualizar_origenes_web, main(argv) en generar_agenda, validación reusa el wb); E4 menores (helper de red, escuelas_del_origen via col_hdr, test contra esta_ocupado, vocabulario de días, memo traslado_txt, índice por pid, por_t único).
