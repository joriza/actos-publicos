# Optimizaciones al proceso del pipeline

Trabajo por etapas en rama `optimizaciones-proceso`, con confirmación del usuario antes de cada etapa. Origen del análisis: exploración read-only de 2025 (informe entregado en sesión).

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
- Etapa 4 — Menores (pendiente): H7 predicado ocupado/cierre importable; H9 convención de rutas; H10 orígenes vigentes únicos; H11-H15.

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
