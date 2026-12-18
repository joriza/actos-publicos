# Activación del piloto de ponderación de escuelas

Especificación fuente: `reglas.md`, sección "## Ponderacion de escuelas (PILOTO 2026-12-18)". Esa sección es la única fuente de verdad de las reglas; este documento solo organiza la implementación.

## Specs

- S1: "pongase en vigencia el piloto" (2026-12-18): el pipeline deja de usar la lista manual de escuelas excluidas (lineas 77-82 de `herramientas/pipeline_asignatura.py`) y pasa a excluir por banda efectiva (ROJO/ROJO+) segun `reglas.md` §2. La lista manual queda congelada SOLO como referencia documental (no debe seguir activa en el codigo).
- S2: banda base = haversine domicilio->escuela con cortes VERDE <3, AMBAR 3-5, ROJO 5-7, ROJO+ >7. Banda efectiva = campo opcional `banda_efectiva` por escuela en `entradas/escuelas_coords.json`; sin campo, efectiva = base. Valores declarados hoy: DM0458=AMBAR, MS0071=ROJO, MS0082=ROJO, MS0006=AMBAR (ejemplos del usuario). Escuelas SIN coordenadas: entran SIN exclusion (el pipeline ya avisa que hay que aportar coords).
- S3: radio de ancla unico 1550 m, no depende de revista. Anclas = escuelas con franjas ocupadas en `horarios_ocupados.md` que no esten marcadas debiles (hoy: DM0461, MS0005, MS0009, MS0004; MT0003 es DEBIL y no ancla).
- S4: orden 2 via ancla, a nivel curso (P2): una escuela con banda efectiva ROJO/ROJO+ DENTRO de la zona de un ancla queda rehabilitada para ese curso si hay enganche con una franja del ancla el mismo dia: tiempo muerto total (incluyendo traslado por `gap_min`) < 60', O horas efectivas del dia (duracion curso + duracion franja) >= 3 x tiempo muerto acumulado.
- S5: opcion B: ROJO+ rehabilitable SOLO via ancla (igual condicion que ROJO para via ancla). La via "dia rentable" (>=3 h en zona sin ancla operando) NO se implementa en esta etapa: es a nivel combinacion; documentar como pendiente.
- S6: los cursos rehabilitados via ancla deben quedar identificados en el stdout de la corrida (ej. "rehabilitada via ancla DM0461"), nunca silenciosos.
- S7: la lista `EXCL` actual debe dejar de usarse como filtro (S1); conservar el comportamiento del resto del pipeline intacto: ocupados (P2), franjas (P3), marcas del vivo, sufijo _sim, respaldo local.

## Tasks

- T1 (S2,S3): agregar en `herramientas/coords.py` (fuente unica, DRY): funciones banda_base/banda_efectiva/zona_ancla; leer campos opcionales del JSON.
- T2 (S1,S4,S6,S7): `herramientas/pipeline_asignatura.py`: reemplazar el filtro EXCL por el del piloto (orden 1 + via ancla a nivel curso); anclas derivadas de FR menos debiles; constante/comment para escuelas debiles (hoy MT0003). La lista vieja queda comentada como referencia congelada.
- T3: verificacion: correr IAF sobre `entradas/DD-Secundaria-Google-2026.xlsx` y comparar elegibles P2/P3 contra la corrida con lista vieja (esperado con coords cargadas: P2 viejo=15, P2 piloto=16 con 5802@MS0032 sumado; P3=7 identicos en ambas). Verificar que el vivo oficial conserva marcas y que los avisos de sin-coords aparecen.
- T4: documentar en `reglas.md` (marcar piloto ACTIVO, fecha, limitacion S5 pendiente) y anotar en el README si corresponde.

## Log

- L7 (2026-12-18): MERGE a main (ec85255) y pusheado a origin/main; verificacion post-merge IAF P2=16/P3=7 identica. La rama depuracion-salidas-post-main queda como copia de seguridad (2411a5d), sin borrar, por orden del usuario.
- L6 (2026-12-18): COMMITS en rama depuracion-salidas-post-main y pusheados a origin: 98f6227 feat(piloto), 7b6b349 data(coords), 62ba07e docs, 0811aa3 chore(salidas). T1-T4 cerradas, piloto en vigencia.
- L5 (2026-12-18, cierre): T1-T4 COMPLETAS. Implementado por gentle-ai-worker y verificado por el parent: corrida IAF con `py -X utf8 herramientas/pipeline_asignatura.py IAF entradas/DD-Secundaria-Google-2026.xlsx` -> P2=16 (caen 36), P3=7 refs [5782,5788,5790,5794,5814,5815,5827] identicas al oficial pre-cambio; vivo oficial regenerado (7 elegibles, 63 combinaciones, 0 marcas). reglas.md marcado ACTIVADO con limitacion S5. Nota: durante la verificacion, la regla de frescura del origen (MAX_HORAS=6) re-descargo `entradas/DD-Secundaria-Google-2026.xlsx` desde la web (comportamiento estandar del pipeline).
- L4 (2026-12-18): campos banda_efectiva cargados en entradas/escuelas_coords.json (DM0458=AMBAR, MS0006=AMBAR, MS0071=ROJO, MS0082=ROJO), autorizado por el parent sobre opcion A del worker (fuera de sus superficies).
- L3: _SEDE_ANCLA revisada contra reglas §5 F2: la exencion por edificio se acota a grupos MISMO_EDIFICIO con ancla con cursos tomados (hoy DM0461+MS0007; DM0459/DM0465 por MS0005); MT0003 debil no ancla ni se exime.
- L2: "ok. ponga en vigencia el piloto. documente todo lo que considere. verifique que ha quedado correctamente." (2026-12-18)
- L2: Contexto previo: la seccion piloto de reglas.md fue auditada en varias rondas; corrida de verificacion manual ya hecha con sufijo _piloto (salidas/27DD_IAF_secundaria_comb_vivo_piloto.xlsx): P2 15->23 intermedio, y con las 4 coords cargadas (MS0036, MS0064, MS0073, MS0080) el esperado es P2=16, P3=7 identico al oficial.
