# Refactor de diseño H1–H9 (pipeline_asignatura.py) — 2026-12

Auditoría de diseño en modo lectura (SOLID/GRASP, acoplamiento, manejo de errores,
nombrado, complejidad, testabilidad) seguida de refactor por etapas con pausa y
verificación contra línea de base (stdout byte a byte + contenido de celdas del vivo).

## Estado

| Hallazgo | Cambio | Estado |
|---|---|---|
| H1 `procesar()` monolítico (355 líneas, dominio+IO+presentación) | separado en `filtrar_p2`, `filtrar_p3`, `generar_catalogo`, `escribir_vivo`; `procesar` queda orquestador | HECHO |
| H2 estado global + IO al importar (`FR`/`ANCLAS`/`_SEDE_ANCLA`) | carga diferida `cargar_franjas()`; `anclas_de(franjas)`, `sedes_ancla_de(anclas)` derivadas por corrida; firmas inyectadas (`n_empalmes(gr, franjas)`, `rehabilita_via_ancla(..., franjas, anclas)`, `filtrar_p2/p3(..., franjas[, anclas])`, `generar_catalogo(..., franjas)`) | HECHO |
| H3 `assert` como validación de entrada en `cargar_origen` | `sys.exit` con mensaje y archivo (sobrevive `python -O`); los `assert` internos de openpyxl quedan | HECHO |
| H4 regla de factibilidad duplicada (`compat` vs filtro P3) | `par_viable(esc_a, ses_a, esc_b, ses_b)` única; `compat` y `filtrar_p3` delegan (la franja viaja como sesión `(d, fa, fb)`) | HECHO |
| H5 elegibilidad leída del `.xlsx` de presentación | `procesar` persiste `salidas/<anio>DD_<code>_<tag>_elegibles.json`; `elegibles_de_vivos` lo consume y conserva fallback al vivo.xlsx con aviso | HECHO |
| H6 dict agarradero `D` + tuplas `(ref, esc, ses)` | `DatosOrigen` y `Elegible` (NamedTuple a propósito: unpacking y orden lexicográfico intactos); coords via `D._replace` | HECHO |
| H7 nombrado opaco (`p2/p3/caenN/tams`) | PENDIENTE (opcional, cosmético, mejor en la etapa H6 de un futuro pasaje) | pendiente |
| H8 salida solo por `print` sin estructura | PENDIENTE (opcional; habilitaría asserts sobre retorno en vez de stdout) | pendiente |
| H9 configuración dispersa (argv/env/constantes/globals) | `Config` NamedTuple construida por `_configurar(argv)`; sin globals mutables; línea `config: ...` impresa al arrancar; corrección colateral: `cargar_origen` usaba el global `ARCHIVO` como fallback del año en vez de su parámetro | HECHO |

## Convenciones introducidas

- Import del módulo NO ejecuta IO: franjas, anclas y orígenes web se cargan por corrida
  (`cargar_franjas()`, `cargar_coords()`), por lo que tests pueden construir franjas
  sintéticas y llamar `n_empalmes`/`rehabilita_via_ancla`/`filtrar_p2` sin archivos.
- La regla de factibilidad vive SOLO en `par_viable` (herramientas/pipeline_asignatura.py);
  un cambio de regla (ej. tiempos reales por par de sedes) toca un solo lugar.
- La elegibilidad de cada corrida es dato de dominio en `salidas/*_elegibles.json`
  (`{"code", "tag", "elegibles"}`); el `_vivo.xlsx` es vista de consulta.
- La configuración efectiva se imprime en la primera línea de cada corrida.

## Verificación realizada

Corrida de referencia: `py -3.11 herramientas/pipeline_asignatura.py MTM entradas/DD-Secundaria-Google-2026.xlsx`
con `EDAD_MAX_HORAS=9999 AGENDA_AUTO=0`. En cada etapa: exit=0, stdout idéntico al baseline
(salvo drift esperado de la edad del cache y las salidas nuevas deliberadas), y el contenido
celda por celda de `27DD_MTM_secundaria-google_comb_vivo.xlsx` idéntico al baseline original.
Casos límite de `par_viable` y unit tests de `Config`/`Elegible`/`DatosOrigen` ejecutados.

## Pendientes / sugeridos

- H7 y H8 (arriba).
- Commit/push: commit único del refactor en la rama `optimizaciones-proceso`
  (`refactor(herramientas): ...`), sin incluir binarios de `entradas/` ni cambios ajenos.
- Si se agregan tests formales (pytest), los puntos de enganche ya existen: funciones
  puras con dependencias inyectadas y sin IO al importar.
