"""Pipeline por asignatura(s) sobre un origen DD-*-*.xlsx (version validada en NTI/IAF).
Reglas: exclusion acumulativa de escuelas; MS0007 sin restriccion de turno (el usuario la quito 2026-12-17 junto con DM0461 de las excluidas por distancia);
franjas con ubicacion (sin solape y separacion >= traslado minimo entre escuelas distintas:
0' mismo edificio, 10' cercanas, 30' general); orden mas cursos -> menos dias -> mas empalmes
plenos -> mas empalmes con traslado -> menos NP.

Ejecucion en lote (decision usuario 2026-12-15): el origen se parsea UNA vez y cada asignatura
del lote genera sus salidas con esos datos. Frescura: si el origen es una planilla Google
(DD-<nivel>-Google-<anio>.xlsx) con mas de 6 hs (EDAD_MAX_HORAS) se re-descarga y aplana
automaticamente (herramientas/actualizar_origenes_web.py) antes de procesar; FORZAR_WEB=1
fuerza la re-descarga. La web es la fuente de verdad; el local fresco es la via rapida.
"""

import glob
import json
import os
import re
import shutil
import sys
import time
from typing import NamedTuple

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from actualizar_origenes_web import (
    principal as actualizar_web,  # import seguro (ronda 4 E3)
)
from causas import CAUSA_BANDA, CAUSA_ILEGIBLE, CAUSA_OCUPADO
from coords import banda_efectiva as banda_efectiva_de
from coords import cargar as cargar_coords
from coords import gap_min, grupo_de, traslado_txt
from coords import zona_ancla as zona_ancla_de
from correcciones import (
    CORRECCIONES,
    aplicar_correcciones,
    avisar_correcciones_ignoradas,
)
from horarios import (
    DIAS_COD,
    f,
    hueco,
    leer_franjas_ocupadas,
    sesiones_de_celda,
    solapan,
)
from origen import (
    buscar_fila_encabezado,
    cargar_libro_doble,
    clasificacion_base,
    codigo_escuela,
    col_hdr,
    cols_dias_hdr,
    consolidado_vigente,
    es_celda_roja,
    esta_ocupado,
    nivel_web_de,
    origenes_vigentes,
    pid_de_celda,
    ref_int,
    tag_de_origen,
)

# convencion del proyecto: comentarios y salidas en espanol


class Config(NamedTuple):
    """Configuracion efectiva de la corrida (H9): argv + env + defaults, construida UNA vez por
    _configurar() e impresa al arrancar. Fin de la dispersion en globals mutables."""

    codes_arg: str
    archivo: str
    tag_base: str
    sim_cursos: frozenset
    sufijo_sim: str
    franjas_libres: frozenset
    sufijo_cond: str
    max_horas: float
    forzar_web: bool
    agenda_auto: bool


def _configurar(argv):
    """Parsea argv y env y devuelve la Config de la corrida (H9). Unica via de efectos de
    configuracion (H4 ronda 3): un argumento fuera del formato esperado (con directorio, otro
    sufijo o mayusculas) produciria un tag invalido y fallaria aqui, no a mitad de corrida."""
    codes_arg = argv[1].upper() if len(argv) > 1 else "MTM"
    # default: la fuente de verdad (planilla Google local, decision usuario 2026-12-19); el
    # origen historico crudo DD-Secundaria-2026.xlsx se usa solo pasandolo explicitamente
    archivo = argv[2] if len(argv) > 2 else "entradas/DD-Secundaria-Google-2026.xlsx"
    tag_base = tag_de_origen(archivo)  # fuente unica de la convencion (ronda 5 T25)
    if not re.fullmatch(r"[a-z0-9_-]+", tag_base):
        sys.exit(
            f"nombre de origen no soportado: {archivo!r} (se espera DD-<tag>-<anio>.xlsx)"
        )
    # simulacion (no permanente): con EXCL_CURSOS_SIM='9029,9030,...' se sacan esos cursos de p3
    # solo para esta corrida y la salida lleva sufijo _sim en el nombre del archivo (nota: la
    # disponibilidad por Docente/CUIL ya NO es simulacion, decision usuario 2026-12-15)
    sim_cursos = frozenset(
        int(x)
        for x in os.environ.get("EXCL_CURSOS_SIM", "").replace(" ", "").split(",")
        if x
    )
    # simulacion de horarios (no permanente, decision usuario 2026-12-29): con
    # FRANJAS_LIBRES='VIE 16:00-18:00 MS0004' (varias separadas por coma) esas franjas se
    # descartan SOLO en esta corrida (filter P3 y anclas derivadas) y la salida lleva sufijo
    # _cond. horarios_ocupados.md NO se toca: la fuente unica manda; el escenario es de corrida.
    franjas_libres, errores_libres = set(), []
    _DIAS = {"LUN": 0, "MAR": 1, "MIE": 2, "JUE": 3, "VIE": 4, "SAB": 5}
    for texto_f in (
        x.strip() for x in os.environ.get("FRANJAS_LIBRES", "").split(",") if x.strip()
    ):
        m_f = re.fullmatch(
            r"(LUN|MAR|MIE|JUE|VIE|SAB)\s+(\d{1,2}):(\d{2})\s*[-–]\s*(\d{1,2}):(\d{2})\s+([A-Z]{2}\d{4})",
            texto_f.upper(),
        )
        if not m_f:
            errores_libres.append(texto_f)
            continue
        franjas_libres.add(
            (
                _DIAS[m_f.group(1)],
                int(m_f.group(2)) * 60 + int(m_f.group(3)),
                int(m_f.group(4)) * 60 + int(m_f.group(5)),
                m_f.group(6),
            )
        )
    if errores_libres:
        sys.exit(
            "FRANJAS_LIBRES: entrada(s) invalida(s): "
            + ", ".join(errores_libres)
            + " (formato esperado: 'VIE 16:00-18:00 MS0004', varias separadas por coma)"
        )
    franjas_libres = frozenset(franjas_libres)
    # decision usuario 2026-12-15: 6 hs de frescura (hubo cambios a mitad del dia)
    return Config(
        codes_arg=codes_arg,
        archivo=archivo,
        tag_base=tag_base,
        sim_cursos=sim_cursos,
        sufijo_sim="_sim" if sim_cursos else "",
        franjas_libres=franjas_libres,
        sufijo_cond="_cond" if franjas_libres else "",
        max_horas=float(os.environ.get("EDAD_MAX_HORAS", "6")),
        forzar_web=bool(os.environ.get("FORZAR_WEB")),
        agenda_auto=os.environ.get("AGENDA_AUTO") != "0",
    )


def _config_txt(cfg):
    """Una linea con la configuracion efectiva, para trazabilidad de cada corrida (H9)."""
    return (
        f"config: codigos={cfg.codes_arg} origen={cfg.archivo} tag={cfg.tag_base} "
        f"frescura_max={cfg.max_horas:g}hs forzar_web={cfg.forzar_web} "
        f"agenda_auto={cfg.agenda_auto} sim_cursos={sorted(cfg.sim_cursos) or '-'} "
        f"franjas_libres={sorted(cfg.franjas_libres) or '-'}"
    )


def asegurar_origen_fresco(archivo, cfg):
    """Si el origen es una planilla Google local mas vieja que cfg.max_horas (o FORZAR_WEB),
    la re-descarga y aplana con actualizar_origenes_web.py. Devuelve la edad en horas."""
    nivel = nivel_web_de(archivo)
    if (
        not nivel
    ):  # origen no-web (historico, consolidado, _simu): sin chequeo de frescura
        return None
    edad_h = (time.time() - os.path.getmtime(archivo)) / 3600
    if edad_h <= cfg.max_horas and not cfg.forzar_web:
        print(
            f"origen local {os.path.basename(archivo)} con {edad_h:.1f} hs "
            f"(menos de {cfg.max_horas:g} hs): se usa cache local, sin tocar la red"
        )
        return edad_h
    print(
        f"origen local con {edad_h:.1f} hs (>{cfg.max_horas:g} hs o FORZAR_WEB): actualizo desde la web ({nivel})"
    )
    r = actualizar_web(
        [nivel]
    )  # import directo (ronda 4 E3): sin proceso nuevo ni re-import de openpyxl
    if r != 0:
        print(
            f"aviso: la actualizacion web fallo (exit {r}); se procesa con el local existente"
        )
    return (time.time() - os.path.getmtime(archivo)) / 3600


# -----------------------------------------------------------------------------
# PILOTO DE PONDERACION DE ESCUELAS (ACTIVADO 2026-12-18, orden directa del usuario;
# reglas.md "Ponderacion de escuelas (PILOTO 2026-12-18)").
# LISTA MANUAL CONGELADA — SOLO REFERENCIA DOCUMENTAL, SIN EFECTO (S1): la exclusion pasa a
# ser por banda efectiva ROJO/ROJO+ (coords.banda_efectiva) con rehabilitacion via ancla.
# Historial completo de la lista en git.
# EXCL = {'MS0002','MS0008','MS0015','MS0023','MS0027','MS0028','MS0029','MS0031','MS0032','MS0033','MS0036','MS0038','MS0040','MS0043','MS0047','MS0050','MS0053','MS0054','MS0056','MS0058','MS0059','MS0062','MS0064','MS0065','MS0071','MS0072','MS0073','MS0077','MS0080','MS0081','MS0082','MS0083','MS0084'}  # exclusion acumulativa general (CONGELADA 2026-12-18)
# DM0461: hubo exclusion por distancia (2026-12-13, revocada 2026-12-15). POLÍTICA (usuario
# 2026-12-17): MS0007 y DM0461 SIN ningun tipo de exclusion mientras tenga cursos tomados en
# esa escuela; si justifica el viaje lo valora el (un empalme con cero tiempos muertos lo
# justificaria mas). No re-agregar a EXCL ni restricciones de turno sin orden directa.
# EXCL |= {'DM0455', 'DM0457'}  # excluidas a nivel general (usuario, 2026-12-14) (CONGELADA)
# -----------------------------------------------------------------------------

# correcciones de dato confirmadas por el usuario (2026-12-13): fuente unica en correcciones.py,
# compartida con consolidar.py para que el consolidado y el pipeline nunca diverjan
# franjas ocupadas: FUENTE UNICA horarios_ocupados.md (decision usuario 2026-12-15),
# parseada por horarios.leer_franjas_ocupadas(); sin copia en codigo (DRY). Carga DIFERIDA (H2):
# el modulo se importa sin IO; main()/tests llaman cargar_franjas() explicitamente.
_CARGA_FRANJAS: list = []  # [franjas, ruta] cache de la unica carga (H2); vacio = sin cargar


def cargar_franjas():
    """Carga diferida de las franjas ocupadas (H2): leer_franjas_ocupadas() corre una vez, en el
    primer uso, NO al importar. Devuelve (franjas, ruta_del_md)."""
    if not _CARGA_FRANJAS:
        franjas, _n, ruta = leer_franjas_ocupadas()
        _CARGA_FRANJAS.extend([franjas, ruta])
    return _CARGA_FRANJAS[0], _CARGA_FRANJAS[1]


# escuelas con curso marcado DEBIL por el usuario (atributo curso por curso, hoy MT0003 martes;
# reglas piloto §4): un curso DEBIL NO genera ancla. Si la escuela tuviera otros cursos no
# debiles, esos anclarian igual — hoy la constante es por escuela y se actualiza a mano.
CURSOS_DEBILES = {"MT0003"}

# traslado minimo entre escuelas (MISMO_EDIFICIO/CERCANIAS/gap_min): FUENTE UNICA coords.py
# (ronda 4 E1): datos de geografia, se consumen via gap_min()/grupo_de().


def anclas_de(franjas):
    """Anclas del piloto (reglas piloto §3): toda escuela con franja ocupada en horarios_ocupados.md
    (claves 'fe' de franjas), salvo las DEBILES (CURSOS_DEBILES). Radio unico 1550 m (coords.RADIO_ANCLA_M).
    Derivada por corrida (H2): sin estado global al importar."""
    return sorted(
        {fe for franjas_dia in franjas.values() for _fa, _fb, fe in franjas_dia}
        - CURSOS_DEBILES
    )


def sedes_ancla_de(anclas):
    """Grupos de edificio con ancla (regla de sede, reglas piloto §5): el edificio hereda la situacion
    del ancla, asi que la exclusion por banda NO aplica a un ancla ni a sus hermanos de edificio
    (hoy DM0461/MS0007, politica permanente 2026-12-17: sin ningun tipo de exclusion)."""
    return {grupo_de(a) for a in anclas}


AGENDA = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "horarios_ocupados.xlsx"
)
# frescura del consolidado (decision usuario 2026-12-19): como el consolidado es regeneracion
# manual, el pipeline avisa si quedo viejo respecto de las planillas Google locales
# (el consolidado vigente se resuelve en _avisar_agenda_y_consolidado via origen.consolidado_vigente:
# agnóstico del acto público; sin IO a nivel de import, mismo criterio H2 que las franjas)
_ORIGENES_WEB = [a for a, _r in origenes_vigentes() if os.path.exists(a)]


def _avisar_agenda_y_consolidado(cfg):
    """Efectos de arranque (H4 ronda 3: corren desde main(), NO al importar): regeneracion
    automatica de la agenda si el md es mas nuevo, y aviso de consolidado viejo."""
    _franjas, _ruta_franjas = (
        cargar_franjas()
    )  # H2: la carga diferida ocurre en el arranque de main
    if os.path.exists(AGENDA) and os.path.getmtime(AGENDA) < os.path.getmtime(
        _ruta_franjas
    ):
        if not cfg.agenda_auto:  # tests: sin efectos sobre archivos de produccion (H9)
            print(
                "aviso: horarios_ocupados.xlsx desactualizado (AGENDA_AUTO=0, no se regenera)"
            )
        else:
            # decision usuario 2026-12-19: regeneracion automatica (antes solo avisaba); por
            # import (ronda 4 E3): sin proceso nuevo ni re-import de openpyxl. Import diferido:
            # la carga de generar_agenda solo ocurre si hay que regenerar.
            print(
                "horarios_ocupados.md es mas nuevo que la agenda: regenero horarios_ocupados.xlsx..."
            )
            from generar_agenda import main as generar_agenda_main

            # JD-J-001 (judgment day ronda 1): degradar con aviso y CONTINUAR con la agenda
            # vieja: generar_agenda.main devuelve int, y su wb.save lanza PermissionError si
            # el Excel del usuario tiene la agenda abierta (antes el fallo mataba la corrida
            # y la rama de error usaba r.returncode sobre un int, residuo del subprocess).
            try:
                r = generar_agenda_main([])
            except OSError as e:
                print(
                    f"aviso: la agenda no se pudo regenerar (¿Excel abierto con el archivo? {type(e).__name__}: {e}); "
                    "correla a mano con: python herramientas/generar_agenda.py"
                )
            else:
                if r != 0:
                    print(
                        f"aviso: la agenda no se pudo regenerar (¿Excel abierto con el archivo? exit {r}); "
                        "correla a mano con: python herramientas/generar_agenda.py"
                    )
    _cons = (
        consolidado_vigente()
    )  # agnóstico del acto (TI-consolidado-2027 hoy; legacy si no hay)
    if os.path.exists(_cons) and _ORIGENES_WEB:
        _viejos = [
            os.path.basename(f)
            for f in _ORIGENES_WEB
            if os.path.getmtime(_cons) < os.path.getmtime(f)
        ]
        if _viejos:
            print(
                f"aviso: el consolidado ({os.path.basename(_cons)}) es mas viejo que {_viejos}; "
                "regenerar con: python herramientas/consolidar.py"
            )


DIAS_BASE = DIAS_COD  # unica tabla de dias del proyecto (horarios.py); indexing por numero de dia


def par_viable(esc_a, ses_a, esc_b, ses_b):
    """Regla UNICA de factibilidad par a par (H4, reglas.md §1-3): dos sesiones del mismo dia
    no se solapan y, entre escuelas distintas, queda hueco >= traslado minimo. Fuente unica:
    compat() (curso-curso) y filtrar_p3 (curso-franja ocupada, franja tratada como sesion)
    la consumen, de modo que un cambio de regla toca UN solo lugar."""
    for d1, a1, b1 in ses_a:
        for d2, a2, b2 in ses_b:
            if d1 == d2 and solapan(a1, b1, a2, b2):
                return False
            if d1 == d2 and esc_a != esc_b:
                g = gap_min(esc_a, esc_b)
                if not (b1 + g <= a2 or b2 + g <= a1):
                    return False
    return True


def compat(x, y):
    _r1, e1, s1 = (
        x  # las refs no participan en la compatibilidad fisica (solo escuela y sesiones)
    )
    _r2, e2, s2 = y
    return par_viable(e1, s1, e2, s2)


def np_por_dia(sesiones):
    """Hueco crudo entre sesiones consecutivas de cada dia (NP por contenido, reglas.md §4):
    el hueco real entre sesiones ordenadas, con el traslado incluido POR CONTENIDO. Fuente
    unica del calculo (H14 ronda 3): np_dias (grupo -> total) y filas() (grupo -> desglose por
    dia para la planilla) usaban dos implementaciones de la misma suma. sesiones: iterable de
    tuplas (dia, inicio, fin, ...). Devuelve dict dia -> np del dia."""
    dias = {}
    for d, a, b, *_rest in sesiones:
        dias.setdefault(d, []).append((a, b))
    npd = {}
    for d, ss in dias.items():
        ss.sort()
        npd[d] = sum(ss[i + 1][0] - ss[i][1] for i in range(len(ss) - 1))
    return npd


def np_dias(gr):
    ses = []
    for _ref, _esc, sesiones in gr:
        ses.extend(sesiones)
    npd = np_por_dia(ses)
    return len(npd), sum(npd.values())


def n_empalmes(gr, franjas):
    """Cuenta conexiones sin tiempo muerto del grupo, en dos niveles:
    - empalme pleno: gap 0 (misma escuela/edificio) entre sesiones de cursos, o con franja ocupada.
    - empalme con traslado: gap exactamente igual al minimo exigido y corto (10', escuelas cercanas):
      no hay tiempo muerto mas alla del traslado minimo. Un hueco de 30' exactos con una escuela lejana
      es lo normal, no se destaca. Devuelve (plenos, con_traslado)."""
    plenos = traslado = 0
    dias = {}
    for _ref, esc, sesiones in gr:
        for dd, aa, bb in sesiones:
            dias.setdefault(dd, []).append((aa, bb, esc))
    for dd, ss in dias.items():
        ss.sort()
        # pares consecutivos del dia: sesiones entre si, y sesiones contra franjas ocupadas,
        # todo ordenado por hora de inicio para que el orden del par refleje el cronologico
        items = ss + [(fa, fb, fe) for fa, fb, fe in franjas.get(dd, [])]
        items.sort(key=lambda t: (t[0], t[1]))
        for i in range(len(items) - 1):
            a1, b1, e1 = items[i]
            a2, b2, e2 = items[i + 1]
            if solapan(a1, b1, a2, b2):
                continue  # se pisan (ya excluido en factibilidad)
            g = hueco(a1, b1, a2, b2)
            gmin = gap_min(e1, e2)
            if g == 0 and gmin == 0:
                plenos += 1
            elif g == gmin and 0 < gmin <= 10:
                traslado += 1
    return plenos, traslado


_sd = Side(style="thin", color="CCCCCC")
thin = Border(left=_sd, right=_sd, top=_sd, bottom=_sd)


class Elegible(NamedTuple):
    """Curso elegible que avanza por el pipeline (H6): fin de la tupla anonima (ref, esc, ses).
    NamedTuple a proposito: el unpacking y el orden lexicografico de las tuplas se conservan
    (compat(), sorted(p3), refs3), pero los accesos ganan nombre (el.ref/el.esc/el.ses)."""

    ref: int
    esc: str
    ses: list


class DatosOrigen(NamedTuple):
    """Resultado del parseo del origen (H6): fin del dict agarradero D. Todo lo que viaja del
    parseo al procesamiento del lote, con nombre; coords llega por _replace en main()."""

    parsed: list
    dudosos: list
    marcados_ilegibles: list
    anio2: str
    col_rama: bool
    parsed_por_pid: dict
    dudosos_por_pid: dict
    coords: dict | None = None
    sigla: str = "DD"


def cargar_origen(archivo):
    """Parsea el origen UNA vez para todas las asignaturas del lote. Cada fila con PID queda en
    'parsed' con su causa de caida en P0 (None si pasa a P2); el filtro por asignatura se hace
    despues, por lo que el costo de parseo no se multiplica por la cantidad de codigos."""
    wb_val, wb_font = cargar_libro_doble(
        archivo
    )  # crudo tal como llega + formatos para el ROJO
    ws = wb_val.worksheets[0]
    # nombre del documento publicado: la celda A1 trae 'Vacantes <NOMBRE DEL ACTO> <ANIO>' (el nombre
    # completo de Google, p.ej. '5️⃣ Secundaria - Vacantes...', no llega en la export). Del ANIO sale el
    # prefijo de salidas (ej. '27TI' = 2 ultimos digitos del año + sigla del acto); fallback 26.
    _m = re.search(r"20(\d{2})", str(ws["A1"].value or ""))
    anio2 = _m.group(1) if _m else ""
    if not anio2:  # encabezado sin año visible: derivar del nombre del
        _mf = re.search(
            r"20(\d{2})", archivo
        )  # archivo y, ultimo recurso, del año actual
        anio2 = _mf.group(1) if _mf else time.strftime("%y")
    # sigla del acto publico: iniciales del titulo en A1 sin 'Vacante(s)' ni el año, misma regla
    # de sigla que nombro el prefijo DD en la era Destino Definitivo
    # ('Vacantes Destino Definitivo 2026' -> DD; 'Vacantes Titular Interino 2027' -> TI);
    # fallback DD ante un encabezado inesperado (nunca cambia el comportamiento sin aviso).
    _t = re.sub(r"[^\w\s]", " ", str(ws["A1"].value or ""), flags=re.UNICODE)
    _palabras = [
        p
        for p in _t.split()
        if p.upper() not in ("VACANTES", "VACANTE") and not re.fullmatch(r"20\d{2}", p)
    ]
    sigla = "".join(p[0].upper() for p in _palabras) or "DD"
    ws_font = wb_font.worksheets[0]

    # localizar fila de encabezado y derivar de ahi las columnas reales: los origenes varian
    # (Secundaria: PID en F, dias L-P; c3z: PID en D, dias L-S), nada se asume por posicion fija
    fila_header = buscar_fila_encabezado(ws)
    if (
        not fila_header
    ):  # H3: validacion de entrada del usuario, no assert (desapareceria con -O)
        sys.exit(
            f"no encontre la fila de encabezado Referencia/Ref en {os.path.basename(archivo)}"
        )
    _hdr = [
        str(v or "").strip().lower()
        for v in next(
            ws.iter_rows(min_row=fila_header, max_row=fila_header, values_only=True)
        )
    ]
    # mapeo encabezado -> columnas via helpers compartidos en origen.py (DRY ronda 3, misma
    # normalizacion y salvage de orden canonico que consolidar.py; nada se asume por posicion)
    col_pid = col_hdr(_hdr, ("pid", "asignatura"))
    cols_dias = cols_dias_hdr(_hdr, archivo)
    col_turno = col_hdr(_hdr, ("turno",))
    col_docente = col_hdr(_hdr, ("docente",))
    col_esc = col_hdr(_hdr, ("escuela",))
    col_dir = col_hdr(_hdr, ("direccion",))
    col_rama = col_hdr(_hdr, ("rama",))
    col_cuil = col_hdr(_hdr, ("cuil",))
    if col_esc is None or col_dir is None:  # H3: validacion de entrada, no assert
        sys.exit(f"encabezado sin Escuela/Direccion en {os.path.basename(archivo)}")
    if col_pid is None or not cols_dias:  # H3: validacion de entrada, no assert
        sys.exit(f"encabezado sin PID ni dias en {os.path.basename(archivo)}")
    dias = [nom for _, nom in cols_dias]
    print(
        f"orden de dias del origen verificado (canonico LUN..SAB): {' > '.join(dias)}"
    )
    print(
        f"entrada cruda: datos desde la fila {fila_header + 1} (PID col {col_pid + 1}, dias: {', '.join(dias)})"
    )

    parsed = []  # filas con PID de TODAS las asignaturas (cache del lote)
    dudosos = []  # (ref, pid, dia, celda, problema)
    marcados_ilegibles: list[int] = []
    filas_sin_ref = 0  # filas con PID y sin Referencia legible (aviso visible al final)
    for fila_i, r in enumerate(
        ws.iter_rows(min_row=fila_header + 1, values_only=True), start=fila_header + 1
    ):
        if r[col_pid] is None:
            continue
        pid_cod = pid_de_celda(
            r[col_pid], fallback_crudo=True
        ).upper()  # fuente unica origen.py (ronda 4 E2)
        esc = codigo_escuela(
            r[col_esc]
        )  # fuente unica del patron MS/MT/DM (ronda 4 E4: antes RE_ESCUELA.search directo)
        # era DD: explotaba ante ref invalida ('todo curso con PID debe tener ref valida').
        # La planilla TI trae filas con PID y sin Referencia (ej. Adultos fila 7): se saltan CON
        # aviso visible (misma filosofia de la regla de seguridad de datos), no en silencio.
        try:
            ref = ref_int(r[0])
        except ValueError:
            filas_sin_ref += 1
            continue
        ses = []
        dudoso_curso = False
        dias_legibles = (
            set()
        )  # dias con sesion parseada sin dudo (reparables NO por correccion)
        dias_dudosos = (
            set()
        )  # dias con al menos un rango fuera de rango (reparables SI)
        for d, (ci, _nom) in enumerate(cols_dias):
            c = r[ci]
            buenas, estado = sesiones_de_celda(c)  # fuente unica del criterio (ronda 5)
            ses.extend((d, a, b) for a, b in buenas)
            if estado == "sin_dato":
                continue  # celda vacia: ni legible ni dudosa
            if estado == "ok":
                dias_legibles.add(d)  # JD-J-002: legible = sesion parseada y valida
            elif estado == "sin_digitos":
                pass  # texto sin horario: reparable por la correccion, ni legible ni dudoso
                # (unificacion judgment day ronda 1, mismo criterio que consolidar)
            elif isinstance(
                estado, str
            ):  # ValueError de hm_celdas: una entrada con su texto
                dudosos.append((r[0], pid_cod, dias[d], str(c), estado))
                dias_dudosos.add(d)
                marcados_ilegibles.append(ref)
                dudoso_curso = True
            else:  # fuera de rango: UNA ENTRADA POR RANGO MALO, forma original del 5to elemento
                # (tupla (a,b), ver diagnostico P0-1; restaurado tras la ronda 5 a pedido del
                # verificador: la salida preexistente del comando no cambia sin pedido)
                for ab in estado:
                    dudosos.append((r[0], pid_cod, dias[d], str(c), ab))
                dias_dudosos.add(d)
                marcados_ilegibles.append(ref)
                dudoso_curso = True
        # REGLA UNICA DE CORRECCIONES (decision usuario 2026-12-19, politica central en
        # correcciones.aplicar_correcciones, compartida con consolidar.py): una correccion SOLO
        # repara dias ilegibles o sin dato; si el dia tiene sesion legible, manda la planilla y
        # la correccion se AVISA como ignorada (caso concreto en pantalla: el usuario decide
        # aplicarla o quitarla). Rescata filas TOTALMENTE ilegibles que de otro modo caerian
        # en caen0 sin aviso ni rescue.
        if ref in CORRECCIONES:
            aplicables, ignorados = aplicar_correcciones(ref, dias_legibles)
            for d_c, rangos in aplicables.items():
                ses = [(d, a, b) for d, a, b in ses if d != d_c]
                ses += [(d_c, a, b) for a, b in rangos]
                dias_dudosos.discard(d_c)
            ses.sort()
            dudoso_curso = bool(dias_dudosos)
            if ref in marcados_ilegibles and not dudoso_curso:
                marcados_ilegibles.remove(ref)
            if aplicables:
                print(
                    f"correccion de dato aplicada (confirmada por el usuario): ref {ref} ->",
                    ", ".join(
                        f"{dias[d_c]} {f(a)}-{f(b)}"
                        for d_c, rangos in aplicables.items()
                        for a, b in rangos
                    ),
                )
            if ignorados:
                avisar_correcciones_ignoradas(ref, [dias[d] for d in ignorados])
        causa = None
        docente = str(r[col_docente] or "").strip() if col_docente is not None else ""
        if not ses and not dudoso_curso:
            causa = "sin horario legible en toda la fila"
        else:
            # vacante cubierta en ROJO (marca del operador); usa la fila fisica real de esta fila de
            # datos (antes se calculaba por posicion relativa y derivaba si el origen tiene filas sin PID).
            # Orden roja > cierre via clasificacion_base (fuente unica ronda 5), vocabulario propio.
            marca = clasificacion_base(
                es_celda_roja(ws_font.cell(row=fila_i, column=1)), docente
            )
            if marca == "roja":
                causa = "vacante cubierta (roja)"
            elif marca == "cierre":
                causa = f"cierre de curso ({docente})"
        parsed.append(
            {
                "pid": pid_cod,
                "ref": ref,
                "esc": esc,
                "turno": str(r[col_turno] or "") if col_turno is not None else "",
                "ses": ses,
                "causa": causa,
                "cuil": bool(col_cuil is not None and str(r[col_cuil] or "").strip()),
                "docente": str(r[col_docente] or "").strip()
                if col_docente is not None
                else "",
                "dir": str(r[col_dir] or "").strip(),
                "rama": str(r[col_rama]).strip().lower()
                if col_rama is not None and r[col_rama] is not None
                else None,
            }
        )
        parsed[-1]["ocupado"] = esta_ocupado(
            parsed[-1]["docente"], parsed[-1]["cuil"]
        )  # regla general: basta UNA de las dos columnas (decision usuario 2026-12-15; predicado unico en origen.py)
    if filas_sin_ref:
        print(
            f"aviso: {filas_sin_ref} fila(s) con PID pero sin Referencia legible se saltaron (no entran al analisis)"
        )
    return DatosOrigen(
        parsed=parsed,
        dudosos=dudosos,
        marcados_ilegibles=marcados_ilegibles,
        anio2=anio2,
        col_rama=col_rama is not None,
        # indice O(1) por pid (ronda 4 E4): antes procesar re-filtraba parsed y dudosos por
        # cada codigo del lote ALL (O(codigos x filas)); ante pid repetido manda la lista completa
        parsed_por_pid={},
        dudosos_por_pid={},
        sigla=sigla,
    )


def _indexar_por_pid(D):
    """Construye los indices por pid del lote (separado de cargar_origen para poder testearlo
    sin planilla; cargar_origen los deja vacios y main() los llena una vez por corrida)."""
    for p in D.parsed:
        D.parsed_por_pid.setdefault(p["pid"], []).append(p)
    for d in D.dudosos:
        D.dudosos_por_pid.setdefault(d[1], []).append(d)


def rehabilita_via_ancla(esc, ses, datos, franjas, anclas):
    """Orden 2 del piloto, VIA ANCLA a nivel curso (S4; reglas piloto §3): escuela con banda
    efectiva ROJO/ROJO+ dentro de la zona de un ancla (<= 1550 m) queda rehabilitada para este
    curso si hay enganche con una franja del ancla el mismo dia: tiempo muerto total (incluyendo
    traslado por gap_min) < 60', O horas efectivas del dia (duracion curso + duracion franja)
    >= 3 x tiempo muerto acumulado.
    ROJO+ usa la misma via ancla que ROJO (S5); la via "dia rentable" NO se implementa en esta
    etapa (es a nivel combinacion; pendiente, ver reglas piloto §3).
    Devuelve texto de detalle ('ANCLA (DIA: ...)') si rehabilita, '' si no."""
    if not zona_ancla_de(esc, anclas, datos):
        return ""  # fuera de toda zona de ancla: sin via de rehabilitacion
    ses_dia = {}
    for d, a, b in ses:
        ses_dia.setdefault(d, []).append((a, b))
    for d in sorted(ses_dia):
        for ancla in anclas:
            franjas_ancla = [
                (fa, fb) for fa, fb, fe in franjas.get(d, []) if fe == ancla
            ]
            if not franjas_ancla:
                continue
            muertos = 0
            viable = True
            for a, b in ses_dia[d]:
                mejor = None
                for fa, fb in franjas_ancla:
                    if solapan(
                        a, b, fa, fb
                    ):  # solape con la franja del ancla: lo excluye P3,
                        viable = False  # no es via de rehabilitacion
                        break
                    g = hueco(a, b, fa, fb)
                    cand = g + gap_min(
                        esc, ancla
                    )  # muertos incluyen el traslado minimo
                    mejor = cand if mejor is None else min(mejor, cand)
                if mejor is None:
                    viable = False
                    break
                muertos += mejor  # muertos acumulados del dia
            if not viable:
                continue
            efectivas = sum(b - a for a, b in ses_dia[d]) + sum(
                fb - fa for fa, fb in franjas_ancla
            )
            if muertos < 60 or efectivas >= 3 * muertos:
                return f"{ancla} ({DIAS_BASE[d]}: muertos {muertos}', efectivas {efectivas}')"
    return ""


def filtrar_p2(parsed, marcados_ilegibles, datos_coords, franjas, anclas):
    """Paso P2 (exclusiones) sobre los cursos sin causa de caida. Cursos con horario marcado
    ilegible, ocupado, banda ROJO/ROJO+ sin rehabilitacion via ancla caen en caen2; el resto
    pasa a p2. Devuelve (p2, caen2)."""
    rows = [
        (p["ref"], p["esc"], p["turno"], p["ses"]) for p in parsed if not p["causa"]
    ]
    p2 = []
    caen2 = []
    sedes_ancla = sedes_ancla_de(anclas)  # regla de sede (H2: derivada, sin global)
    por_ref = {}  # H13 ronda 3: lookup O(1); mismo caso de borde que el
    for p in parsed:  # next() viejo: ante refs repetidas manda la PRIMERA fila
        por_ref.setdefault(p["ref"], p)
    for ref, esc, _turno, ses in rows:
        if ref in marcados_ilegibles:
            caen2.append((ref, esc, CAUSA_ILEGIBLE))
            continue
        p_row = por_ref[ref]
        if p_row["ocupado"]:
            # regla general (decision usuario 2026-12-15): basta UNA de las dos columnas con dato;
            # sin excepciones (se elimino el metodo conservador y con el la regla del comodin 0465:
            # 'POSIBLE CIERRE' ahora tambien ocupa)
            motivo = " y ".join(
                x
                for x in ("Docente Designado", "CUIL")
                if (x == "CUIL" and p_row["cuil"])
                or (x == "Docente Designado" and p_row["docente"])
            )
            caen2.append((ref, esc, f"{CAUSA_OCUPADO}{motivo} con dato)"))
        elif grupo_de(esc) in sedes_ancla:
            # ancla o hermano de edificio de un ancla (regla de sede): sin exclusion por banda
            p2.append(Elegible(ref, esc, ses))
        elif banda_efectiva_de(esc, datos_coords) in ("ROJO", "ROJO+"):
            rehab = rehabilita_via_ancla(esc, ses, datos_coords, franjas, anclas)
            if rehab:
                p2.append(Elegible(ref, esc, ses))
                print(
                    f"  {ref}@{esc} rehabilitada via ancla {rehab}"
                )  # S6: nunca silencioso
            else:
                caen2.append((ref, esc, CAUSA_BANDA))
        else:
            p2.append(Elegible(ref, esc, ses))
    print(f"P2: quedan {len(p2)} (caen {len(caen2)})")
    return p2, caen2


def filtrar_p3(p2, franjas):
    """Paso P3 (franjas ocupadas): un curso cae si alguna sesion solapa una franja ocupada o
    deja menos del traslado minimo a una franja de escuela distinta. Devuelve (p3, caen3)."""
    p3 = []
    caen3 = {}
    for ref, esc, ses in p2:
        causa = None
        for d, a, b in ses:
            for fa, fb, fe in franjas.get(d, []):
                if solapan(a, b, fa, fb):
                    causa = f"{DIAS_BASE[d]} {f(a)}-{f(b)} solapa franja {f(fa)}-{f(fb)}@{fe}"
                elif not par_viable(
                    esc, [(d, a, b)], fe, [(d, fa, fb)]
                ):  # H4: misma regla unica; la franja viaja como sesion de su escuela
                    gap = hueco(a, b, fa, fb)
                    causa = (
                        f"{DIAS_BASE[d]} {f(a)}-{f(b)} deja solo {gap}' a franja "
                        f"{f(fa)}-{f(fb)}@{fe} (necesita {gap_min(esc, fe)}')"
                    )
        if causa:
            caen3[ref] = (esc, causa)
        else:
            p3.append(Elegible(ref, esc, ses))
    print(f"P3: quedan {len(p3)}: {sorted(r for r, _, _ in p3)}")
    return p3, caen3


def generar_catalogo(items, refs3, sufijo, franjas):
    """Genera las filas de combinaciones para un universo dado; sufijo='' para el completo
    (el markdown ya no se genera: decision usuario 2026-12-15, el _vivo.xlsx contiene todo).
    Backtracking con poda (decision usuario 2026-12-19): extiende solo subconjuntos ya
    compatibles y memoiza compat par a par. Genera EXACTAMENTE los mismos grupos que la
    enumeracion 2^n de antes (los mismos passan el mismo filtro), pero corta ramas
    incompatibles temprano: blindaje para universos grandes (>= ~20 elegibles)."""
    memo = {}

    def compat_memo(x, y):
        clave = (x[0], y[0]) if x[0] < y[0] else (y[0], x[0])
        r = memo.get(clave)
        if r is None:
            r = compat(x, y)
            memo[clave] = r
        return r

    orden = sorted(items, key=lambda x: x[0])  # determinista como la enumeracion vieja
    grupos = []

    def dfs(i, comb):
        if comb:
            dd, nn = np_dias(comb)
            ee, et = n_empalmes(comb, franjas)
            grupos.append(
                (len(comb), dd, ee, et, nn, tuple(sorted(x[0] for x in comb)))
            )
        for j in range(i, len(orden)):
            if all(compat_memo(orden[j], c) for c in comb):
                dfs(j + 1, comb + [orden[j]])

    dfs(0, [])
    # orden: mas cursos -> menos dias -> mas empalmes plenos -> mas empalmes con traslado -> menos NP
    grupos.sort(key=lambda g: (-g[0], g[1], -g[2], -g[3], g[4], g[5]))
    tams = tamanos(grupos)  # unica fuente del tamano de grupo (ronda 4 E4)
    por_t = [(n, tams.count(n)) for n in range(1, max(tams) + 1)] if grupos else []

    def filas(refs):
        ss = []
        for r in refs:
            e, s = refs3[r]
            for d, a, b in s:
                ss.append((d, a, b, e))
        ss.sort()
        npd_d = np_por_dia(ss)  # unica implementacion del NP por dia (H14 ronda 3)
        npd = [f"{DIAS_BASE[d]} {npd_d[d]}'" for d in sorted(npd_d)]
        tot = sum(npd_d.values())
        ses = ", ".join(f"{DIAS_BASE[d]} {f(a)}-{f(b)}({e})" for d, a, b, e in ss)
        return (
            "+".join(map(str, refs)),
            ", ".join(DIAS_BASE[d] for d in sorted(npd_d)),
            ", ".join(npd) if npd else "0",
            tot,
            ses,
        )

    R = []
    for g in grupos:
        fila = list(filas(g[5]))
        fila.insert(
            3, f"{g[2]}+{g[3]}t" if g[3] else str(g[2])
        )  # Empalmes (t = con traslado corto)
        R.append(fila)
    print(f"salidas {sufijo or 'completo'}: {len(grupos)} grupos", por_t)
    return grupos, R


def escribir_vivo(
    vivo,
    code,
    archivo,
    sigla,
    p2,
    p3,
    esc0,
    n0,
    grupos_base,
    R_base,
    marcas_previas,
    DIRS,
    datos_coords,
):
    """Planilla de consulta en vivo: cursos (con marca) + combinaciones con columna de estado.
    Solo IO de presentacion (openpyxl): las reglas de negocio viven en filtrar_p2/p3 y
    generar_catalogo (H1)."""
    wbv = openpyxl.Workbook()
    wsv = wbv.active
    assert wsv is not None
    wsv.title = "Consulta"
    _prefijo = sigla  # sigla del acto publico derivada de A1 (DD era Destino Definitivo; hoy TI)
    # leyenda (decision usuario 2026-12-15): (DD-NTI) elegibles, escuelas antes/tras exclusiones,
    # cursos P0 - combinaciones totales (desglose de mayor a menor, sin las de a 1: no se listan)
    # tamaño de grupo via tamanos() (unica fuente, ronda 4 E4); R_base es paralelo a grupos_base
    tams = tamanos(grupos_base)
    vivos = [
        fila for fila, g in zip(R_base, grupos_base, strict=True) if len(g[5]) > 1
    ]  # de a 1 fuera
    por_t = [(n, tams.count(n)) for n in sorted(set(tams), reverse=True)]
    resumen_t = (
        ", ".join(f"de {n}: {c}" for n, c in por_t if n > 1)
        or "todas de a 1, no se listan"
    )
    esc_p2 = len(
        {e for _, e, _ in p2}
    )  # escuelas que sobreviven al paso de exclusiones
    wsv["A1"] = (
        f"({_prefijo}-{code}) {len(p3)} elegibles, {len(esc0)}/{esc_p2} escuelas, {n0} cursos - {len(R_base)} combinaciones ({resumen_t})"
    )
    wsv["A1"].font = Font(bold=True)
    wsv["A2"] = (
        "Escribir la marca (cualquier caracter) en la columna Tomado; abajo las combinaciones que la incluyen quedan rotuladas TOMADO"
    )
    wsv.append(
        [
            "Tomado",
            "Ref",
            "Escuela",
            "Sesiones",
            "Días",
            "Franjas",
            "Dirección",
            "Traslado",
            "Banda",
        ]
    )
    primera_curso = (
        4  # fila del primer curso (despues del resumen, la instruccion y el encabezado)
    )
    ultima_curso = 3 + len(p3)
    sin_traslado = sorted({e for _, e, _ in p3 if not traslado_txt(e, datos_coords)})
    if sin_traslado:
        print(
            f"ATENCION: escuelas de elegibles sin coordenadas (traslado vacio, aportar a mano): {', '.join(sin_traslado)}"
        )
    for r, e, s in sorted(p3):
        ses_txt = ", ".join(f"{DIAS_BASE[d]} {f(a)}-{f(b)}" for d, a, b in s)
        dias_txt = ", ".join(DIAS_BASE[d] for d in sorted({d for d, _, _ in s}))
        banda = banda_efectiva_de(e, datos_coords) or "SIN DATO"
        wsv.append(
            [
                marcas_previas.get(r, ""),
                r,
                e,
                ses_txt,
                dias_txt,
                len(s),
                DIRS.get(r, ""),
                traslado_txt(e, datos_coords),
                banda,
            ]
        )
    wsv.append([])  # fila en blanco separadora
    wsv.append(
        [
            f"Combinaciones ({len(vivos)} grupos) — TOMADO = incluye al menos un curso marcado arriba"
        ]
    )
    wsv.append(
        [
            "Estado",
            "Grupo",
            "Días",
            "NP por día",
            "Empalmes",
            "NP semanal",
            "Sesiones",
        ]
    )
    primera_combo = ultima_curso + 4
    for i, g in enumerate(vivos):
        fila = primera_combo + i
        formula = (
            f'=IF(SUMPRODUCT(($A${primera_curso}:$A${ultima_curso}<>"")'
            f'*ISNUMBER(FIND("+"&$B${primera_curso}:$B${ultima_curso}&"+","+"&B{fila}&"+")))>0,"TOMADO","")'
        )
        wsv.append([formula, *g])
    enc_combo = wsv[primera_combo - 1]
    for fila, solo_con_valor in (
        (wsv[3], False),
        (enc_combo, True),
    ):  # estilos de los dos encabezados (ronda 4 E4: un solo bucle)
        for c in fila:
            if solo_con_valor and c.value is None:
                continue
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F4E78")
            c.border = thin
    for row in wsv.iter_rows(min_row=primera_combo):
        row[0].font = Font(bold=True)  # columna de estado, bien visible
        for c in row:
            c.border = thin
    for col, w in zip(
        "ABCDEFGHI", [10, 22, 17, 34, 10, 12, 80, 13, 10], strict=True
    ):  # B y C a 2/3 para pantalla de telefono
        wsv.column_dimensions[col].width = w
    for row in wsv.iter_rows(min_row=primera_curso, max_row=ultima_curso):
        row[0].fill = PatternFill("solid", fgColor="FFF2CC")
        row[1].alignment = Alignment(
            horizontal="left"
        )  # ref visible sin scroll en pantallas angostas
    wbv.save(vivo)
    print(
        f"consulta en vivo generada: {vivo} ({len(R_base)} grupos, formula de estado en columna A)"
    )


def procesar(code, D, archivo, franjas, anclas, cfg):
    """Procesa UNA asignatura del lote con los datos ya parseados del origen. Orquestador H1:
    resumen P0, filtrado (filtrar_p2/filtrar_p3), generacion (generar_catalogo) y escritura
    (escribir_vivo); sin reglas de negocio ni openpyxl mezclados."""
    parsed = D.parsed_por_pid.get(code) or [p for p in D.parsed if p["pid"] == code]
    dudosos = D.dudosos_por_pid.get(code) or [
        d for d in D.dudosos if d[1] == code
    ]  # fallback sin indices (H14-style): mismo resultado
    marcados_ilegibles = D.marcados_ilegibles
    if not parsed:
        print(f"\n== {code}: sin cursos en este origen, se omite ==")
        return
    anio2 = D.anio2
    sigla = D.sigla
    n0 = len(parsed)
    esc0 = {p["esc"] for p in parsed}
    caen0 = [(p["ref"], p["esc"], p["causa"]) for p in parsed if p["causa"]]
    DIRS = {
        p["ref"]: p["dir"] for p in parsed
    }  # direccion de la escuela (recordatorio en la col G del vivo)
    print(f"\n== {code} ==")
    print(
        f"P0-1: {n0} cursos / {len(esc0)} escuelas; dudosos: {[(d[0], d[2], d[3], d[4]) for d in dudosos] or 'ninguno'}"
    )
    for ref, esc, c in caen0:
        print(f"  {ref} {esc}: {c}")
    print(
        "cursos con horario ilegible (EXCLUIDOS por seguridad):",
        sorted(r for r in marcados_ilegibles if any(p["ref"] == r for p in parsed))
        or "ninguno",
    )

    datos_coords = (
        D.coords or cargar_coords()
    )  # una lectura por corrida (H3 ronda 3: la carga hace main y viaja en D)
    p2, _caen2 = filtrar_p2(parsed, marcados_ilegibles, datos_coords, franjas, anclas)
    p3, _caen3 = filtrar_p3(p2, franjas)
    if (
        cfg.sim_cursos
    ):  # simulacion: exclusion de cursos solo para esta corrida, salida con sufijo _sim
        caidos_sim = sorted(r for r, _, _ in p3 if r in cfg.sim_cursos)
        p3 = [x for x in p3 if x[0] not in cfg.sim_cursos]
        print(
            f"SIMULACION (solo esta corrida): quito {caidos_sim} -> elegibles {len(p3)}; la salida lleva sufijo _sim"
        )
    refs3 = {r: (e, s) for r, e, s in p3}

    # tag: el base del origen; con columna Rama y una unica rama en los cursos de esta asignatura,
    # el nombre lleva la rama real (ej. adultos) en vez de la del archivo (consolidado)
    ramas = {p["rama"] for p in parsed if p["rama"]}
    tag = next(iter(ramas)) if D.col_rama and len(ramas) == 1 else cfg.tag_base
    VIVO = f"salidas/{anio2}{sigla}_{code}_{tag}_comb_vivo{cfg.sufijo_sim}{cfg.sufijo_cond}.xlsx"

    # marcas de la corrida anterior: la planilla se reescribe pero las marcas se conservan; esas
    # mismas marcas alimentan los _disponible
    marcas_previas = {}
    if os.path.exists(VIVO):
        wbv0 = openpyxl.load_workbook(VIVO)
        wsv0 = wbv0.active
        assert wsv0 is not None
        for row in wsv0.iter_rows(min_row=3, values_only=True):
            if len(row) < 4 or not isinstance(row[1], (int, float)):
                continue  # fin del bloque de cursos (filas de combinaciones: col A formula, col B grupo texto)
            marca = str(row[0] or "").strip()
            if marca:
                marcas_previas[int(row[1])] = marca

    tomados = {
        r for r in marcas_previas if r in refs3 and str(marcas_previas[r]).strip()
    }
    for ref, marca in sorted(marcas_previas.items()):
        if ref not in refs3:
            print(
                f"aviso: la marca de {ref} ({marca!r}) se pierde porque el curso ya no es elegible"
            )
    print(
        f"consulta en vivo: {VIVO} ({len(p3)} elegibles, {len(tomados)} marcados como tomados)"
    )

    grupos_base, R_base = generar_catalogo(p3, refs3, "", franjas)

    escribir_vivo(
        VIVO,
        code,
        archivo,
        sigla,
        p2,
        p3,
        esc0,
        n0,
        grupos_base,
        R_base,
        marcas_previas,
        DIRS,
        datos_coords,
    )
    # H5: la elegibilidad es dato de dominio y se persiste en su formato propio; el vivo.xlsx
    # queda como vista de consulta y deja de ser la fuente que otros comandos parsean
    ELEGIBLES_JSON = f"salidas/{anio2}{sigla}_{code}_{tag}_elegibles{cfg.sufijo_sim}{cfg.sufijo_cond}.json"
    try:
        with open(ELEGIBLES_JSON, "w", encoding="utf-8") as fh:
            json.dump(
                {"code": code, "tag": tag, "elegibles": sorted({e for _, e, _ in p3})},
                fh,
                ensure_ascii=False,
            )
        print(f"elegibles persistidos: {ELEGIBLES_JSON}")
    except (
        OSError
    ) as e:  # degradacion: el JSON falta no rompe la corrida; el fallback lee el vivo
        print(f"aviso: no se pudo persistir {ELEGIBLES_JSON} ({e})")
    if tomados:
        # decision 2026-12-19: el listado _disponible se deriva por filtrado de R_base
        # (monotonia: quitar cursos nunca crea combinaciones nuevas); ya no se regenera
        # el catalogo entero con el universo recortado
        refs_por_fila = [
            [int(x) for x in fila[0].split("+")] for fila in R_base
        ]  # H14: tamaño desde las refs, no contando '+'
        disp, tams_d = [], []
        for fila, refs in zip(R_base, refs_por_fila, strict=True):
            if all(x not in tomados for x in refs):
                disp.append(fila)
                tams_d.append(len(refs))
        por_t_d = [
            (n, tams_d.count(n)) for n in range(1, (max(tams_d) if tams_d else 0) + 1)
        ]
        print(f"salidas _disponible: {len(disp)} grupos", por_t_d)
    # respaldo local (decision usuario 2026-12-15): en cada ejecucion queda en entradas/ una copia
    # COMPLETA del origen usado (todas las columnas y formatos: copia a nivel de archivo), como
    # respaldo de la ultima ejecucion por origen; la version web es la fuente de verdad
    try:
        respaldo = f"entradas/respaldo-{tag}.xlsx"
        shutil.copyfile(archivo, respaldo)
        print(f"respaldo local: {respaldo} (copia completa de la ultima ejecucion)")
    except OSError as e:
        print(f"respaldo local no generado ({e})")


def tamanos(grupos):
    """Tamaños (cantidad de cursos) de cada grupo, derivados de las tuplas de refs (H14 ronda 3:
    sin contar '+' en el string). Unico calculo compartido por generar_catalogo y generar_vivo
    (ronda 4 E4: antes cada uno lo recomputaba a su manera)."""
    return [len(g[5]) for g in grupos]


def elegibles_de_vivos(codigos):
    """Escuelas de los ELEGIBLES actuales por codigo. Fuente primaria (H5): el JSON de elegibles
    que el pipeline persiste en cada corrida; el parseo del vivo.xlsx queda como fallback para
    vivos anteriores a H5 (mismas convenciones: el mas reciente por codigo, ronda 4 E4).
    Unica implementacion (H4 ronda 3): antes coords.py --verificar duplicaba este bucle
    porque importar este modulo rompia con otros argv; hoy el import es seguro."""
    eleg = set()
    for cod in codigos:
        jsons = glob.glob(f"salidas/*{cod}_*_elegibles*.json")
        if jsons:
            try:
                with open(
                    max(jsons, key=os.path.getmtime), encoding="utf-8"
                ) as fh:  # el mas reciente
                    eleg.update(json.load(fh)["elegibles"])
                continue
            except (OSError, ValueError, KeyError) as e:
                # JSON ausente/corrupto o sin la clave: cae al parseo del vivo.xlsx (fallback)
                print(
                    f"aviso: elegibles JSON de {cod} ilegible ({e}); parseo el vivo.xlsx"
                )
        vivos = glob.glob(f"salidas/*{cod}_*_comb_vivo.xlsx")
        if not vivos:
            print(f"aviso: sin vivo para {cod}, salteo")
            continue
        wbv = openpyxl.load_workbook(
            max(vivos, key=os.path.getmtime)
        )  # el mas reciente (ronda 4 E4: max en vez de sorted()[-1])
        wsv = wbv.worksheets[0]
        leyendo = False
        for r in wsv.iter_rows(values_only=True):
            if r[0] == "Tomado":
                leyendo = True
                continue
            if leyendo:
                if r[1] is None:
                    break
                eleg.add(str(r[2]))
    return eleg


if __name__ == "__main__":
    cfg = _configurar(sys.argv)
    print(_config_txt(cfg))  # H9: configuracion efectiva visible en cada corrida
    asegurar_origen_fresco(cfg.archivo, cfg)
    _avisar_agenda_y_consolidado(cfg)
    D = cargar_origen(cfg.archivo)
    _indexar_por_pid(D)  # indices O(1) por pid, una vez por corrida (ronda 4 E4)
    D = D._replace(
        coords=cargar_coords()
    )  # una lectura de coords POR CORRIDA (H3 ronda 3): viaja en D (NamedTuple, H6)
    FRANJAS, _ruta = cargar_franjas()  # una lectura de franjas POR CORRIDA (H2)
    if cfg.franjas_libres:
        # escenario condicional (solo esta corrida): descarta las franjas pedidas ANTES de
        # derivar anclas, para que el filtro P3 y la rehabilitacion por cercanía usen el
        # horario simulado (ej. franja liberada por cambio de horario de la escuela).
        def _queda(f):
            return (
                f[2],
                f[0],
                f[1],
                f[3],
            ) not in cfg.franjas_libres

        FRANJAS = {d: [f for f in ses if _queda((d, *f))] for d, ses in FRANJAS.items()}
        n_libres = sum(len(s) for s in FRANJAS.values())
        print(
            f"escenario condicional (_cond): libero {len(cfg.franjas_libres)} franja(s) pedidas; "
            f"quedan {n_libres} bloques ocupados; horarios_ocupados.md SIN cambios"
        )
    ANCLAS_CORRIDA = anclas_de(FRANJAS)
    if cfg.codes_arg == "ALL":
        codes = sorted({p["pid"] for p in D.parsed})
        print(
            f"lote ALL: {len(codes)} asignaturas presentes en el origen: {', '.join(codes)}"
        )
    else:
        codes = [c.strip() for c in cfg.codes_arg.split(",") if c.strip()]
    for code in codes:
        procesar(code, D, cfg.archivo, FRANJAS, ANCLAS_CORRIDA, cfg)
    print("salidas ok")
