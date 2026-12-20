# Análisis de relación ActosPublicos ↔ apd-scrap y posible fusión

Rama: `261219-analisis-relacion-fusion` · Fecha: 2026-12-20 · Estado: análisis, sin cambios de código.

## Los tres procesos

Hay **dos etapas de acto público** y **un flujo continuo distinto**:

1. **Destino Definitivo (DD)** — ActosPublicos, fin de año.
2. **Titular Interino (TI)** — primera etapa, antes del inicio del ciclo lectivo. **Mismo tipo de origen que DD** (hoja Google DD): es el mismo embudo sobre otra corrida del acto.
3. **APD** — proyecto `apd-scrap`: ofertas **durante todo el año**, origen **API REST** distinto.

| | ActosPublicos (este repo: DD y TI) | apd-scrap (APD) |
|---|---|---|
| Acto | DD (fin de año) y TI (pre-ciclo lectivo) | ofertas diarias, **todo el año** |
| Volumen | muchos cursos por corrida, pocas corridas | pocas ofertas por día, **ofertas todos los días** |
| Origen | hojas Google `DD-*-Google-<anio>.xlsx` (aplanadas, cache local 6 hs) — **mismo origen para DD y TI** | **API REST** oficial ABC (`apd.oferta.encabezado`), con datos adicionales |
| Asignaturas | lista acotada | **muchas más** (lista a definir por el usuario) |
| Vigencia por curso | el acto se congela en la corrida | **fecha de finalización variable** (desde el día siguiente a ~una semana), informada por la API por curso |
| Salida | Excels "vivos" estáticos (`salidas/27DD_*`) | Excel/JSON de export + **historial en SQLite** |
| Historial | no: cada corrida sobrescribe | **requerido**: guardar cada ingesta porque atributos de fechas anteriores pueden cambiar y pueden requerir tratamiento distinto |

## Punto de contacto

El **embudo de elegibilidad es el mismo**: P0-P3 (legibilidad → ocupación/cierre/banda → franjas ocupadas con traslado), coords/bandas/anclas, compatibilidad y combinaciones. La presentación al usuario difiere hoy (vivos Excel estáticos vs. vista dinámica), pero eso es capa de presentación, no de dominio.

## Similitudes y diferencias (síntesis del usuario)

1. **Origen de distinto tipo con casi los mismos datos**: a ActosPublicos le sobran datos de la API y no le importa (no los usa).
2. **Mismo criterio de elegibles**: el embudo es idéntico; la presentación difiere (por ahora).
3. **Salida distinta**: Excel estático vs. historial por ingesta (proyecto dinámico).

## Opciones evaluadas

### A. Fusión total (un solo repo, dos orígenes)
- El embudo se usa una vez; ingesta Google + API conviven; SQLite para ambos.
- Contras: acopla un acto anual (corrida única, congelable) con uno diario (ingesta continua, historial obligatorio); cualquier cambio de reglas se testea contra los dos ritmos; el historial que DD no necesita pasa a ser obligatorio en la base común.

### B. Dos proyectos + dominio común (ELEGIDA)
- Extraer el **dominio de elegibilidad** (P0-P3, franjas/solapes, coords/bandas/anclas, compatibilidad de pares, combinaciones) a un **paquete común**.
- Cada proyecto conserva su ingesta (Google vs. API), su cadencia y su salida natural (vivos Excel vs. historial SQLite + export).
- Facilitador: el refactor H1-H9 de `pipeline_asignatura.py` ya separó dominio/presentación con inyección de dependencias (`_configurar`, `D` como NamedTuple, memoización de coords) — el dominio ya está a medio extraer.
- Base elegida: **apd-scrap** (en refactor de separación de responsabilidades, rama `261218-ofertas-ganadores`).
- Forma del paquete: a definir por el usuario (repo tercero / submódulo / paquete instalable).

### C. Dos proyectos sin código común
- Cero costo hoy, divergencia garantizada: las reglas cambian con frecuencia (piloto de bandas, política MS0007/DM0461, franjas con ubicación). Descartada.

## Decisión

**Opción B** — dos proyectos con dominio común, base **apd-scrap**. Motivos: reglas únicas que no divergen, ciclos de vida independientes (acto anual vs. diario), cada ingesta y salida donde corresponde, y el dominio ya separable gracias al refactor reciente.

## Datos nuevos para el dominio común (APD)

- **Fecha de finalización por curso**: dato adicional de la API que el embudo no usa hoy; en APD condiciona el tratamiento (oferta vigente vs. vencida). Debe entrar como atributo opcional del curso en el dominio común.
- **Más asignaturas**: la lista la aportará el usuario; el embudo es por-assignatura (`procesar(code, ...)`), escala sin cambios de reglas.
- **Historial**: capa de APD; el dominio común debe ser **puro** (datos de entrada → elegibles/combinaciones), sin efectos de escritura, para que la persistencia quede en cada proyecto.

## Pendientes (orden del usuario)

1. Terminar el refactor de apd-scrap (separación de responsabilidades).
2. Usuario aporta la lista de asignaturas de APD.
3. Definir forma del paquete común y plan de extracción.

## Log

- L1 (2026-12-20): análisis inicial — comparación DD vs. apd-scrap, tres opciones, decisión B (dominio común, base apd-scrap).
- L2 (2026-12-20): corrección del usuario — «Titular Interino tiene origen como Destino Definitivo, es apd el que tiene un origen de datos distinto». TI es una corrida del mismo embudo con origen Google, no el proyecto APD. Sección "Los actos públicos" reescrita como "Los tres procesos" (DD, TI, APD).
