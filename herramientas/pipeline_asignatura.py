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
import os
import re
import shutil
import subprocess
import sys
import time

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from causas import CAUSA_BANDA, CAUSA_ILEGIBLE, CAUSA_OCUPADO
from coords import banda_efectiva as banda_efectiva_de
from coords import cargar as cargar_coords
from coords import traslado_txt
from coords import zona_ancla as zona_ancla_de
from correcciones import CORRECCIONES, aplicar_correcciones
from horarios import (
    DIAS_COD,
    f,
    hm_celdas,
    leer_franjas_ocupadas,
    rango_valido,
    tiene_digitos,
)
from origen import (
    CONSOLIDADO_XLSX,
    RE_ESCUELA,
    buscar_fila_encabezado,
    cargar_libro_doble,
    col_hdr,
    cols_dias_hdr,
    es_celda_roja,
    es_cierre_de_curso,
    esta_ocupado,
    origenes_vigentes,
    ref_int,
)

# convencion del proyecto: comentarios y salidas en espanol

# Configuracion de ejecucion con defaults; main() la sobreescribe con argv (H4 ronda 3):
# importar este modulo NO lee argv ni ejecuta efectos (sin subprocess ni salidas), para que
# coords.py y otras herramientas puedan importarlo con sus propios argumentos.
CODES_ARG = 'MTM'   # codigo(s): 'NTI' o 'NTI,FQA' o 'ALL'
# default: la fuente de verdad (planilla Google local, decision usuario 2026-12-19); el
# origen historico crudo DD-Secundaria-2026.xlsx se usa solo pasandolo explicitamente
ARCHIVO = 'entradas/DD-Secundaria-Google-2026.xlsx'
# tag de salida: 'secundaria' para el origen historico; para otro origen se deriva del nombre
# del archivo (entradas/DD-Adultos-2026.xlsx -> 'adultos'). Acepta rutas con directorio.
# reinician al cambiar de archivo origen; las generales (franjas, exclusiones acumulativas) siguen aplicando.
TAG_BASE = 'secundaria'
# simulacion (no permanente): con EXCL_CURSOS_SIM='9029,9030,...' se sacan esos cursos de p3 solo
# para esta corrida y la salida lleva sufijo _sim en el nombre del archivo
SIM_CURSOS = set()
SUFIJO_SIM = ''
# nota: la disponibilidad por Docente Designado/CUIL ya NO es simulacion (decision usuario
# 2026-12-15: con una de las dos columnas con dato el curso esta ocupado, regla permanente);
# el sufijo _sim queda solo para EXCL_CURSOS_SIM


def _configurar(argv):
    """Parsea argv y valida el tag. Unica via de efectos de configuracion (H4 ronda 3): un
    argumento fuera del formato esperado (con directorio, otro sufijo o mayusculas) produciria
    un tag invalido y fallaria a mitad de corrida, con salidas parciales."""
    global CODES_ARG, ARCHIVO, TAG_BASE, SIM_CURSOS, SUFIJO_SIM
    CODES_ARG = argv[1].upper() if len(argv) > 1 else 'MTM'
    ARCHIVO = argv[2] if len(argv) > 2 else 'entradas/DD-Secundaria-Google-2026.xlsx'
    TAG_BASE = 'secundaria' if os.path.basename(ARCHIVO) == 'DD-Secundaria-2026.xlsx' else re.sub(r'^DD-|-(20\d{2})(_simu)?\.xlsx$', '', os.path.basename(ARCHIVO)).lower()
    if not re.fullmatch(r'[a-z0-9_-]+', TAG_BASE):
        sys.exit(f"nombre de origen no soportado: {ARCHIVO!r} (se espera DD-<tag>-<anio>.xlsx)")
    SIM_CURSOS = {int(x) for x in os.environ.get('EXCL_CURSOS_SIM', '').replace(' ', '').split(',') if x}
    SUFIJO_SIM = '_sim' if SIM_CURSOS else ''

# frescura del origen web (decision usuario 2026-12-15): la web cambia a lo sumo cada 24 hs;
# con un local mas fresco que eso se procesa directo, sin tocar la red
MAX_HORAS = float(os.environ.get('EDAD_MAX_HORAS', '6'))   # decision usuario 2026-12-15: 6 hs (hubo cambios a mitad del dia; no es para refrescar constante)


def asegurar_origen_fresco(archivo):
    """Si el origen es una planilla Google local mas vieja que MAX_HORAS (o FORZAR_WEB=1),
    la re-descarga y aplana con actualizar_origenes_web.py. Devuelve la edad en horas."""
    m = re.fullmatch(r'DD-([A-Za-z]+)-Google-20\d\d\.xlsx', os.path.basename(archivo))
    if not m:   # origen no-web (historico, consolidado, _simu): sin chequeo de frescura
        return None
    edad_h = (time.time() - os.path.getmtime(archivo)) / 3600
    if edad_h <= MAX_HORAS and not os.environ.get('FORZAR_WEB'):
        print(f'origen local {os.path.basename(archivo)} con {edad_h:.1f} hs '
              f'(menos de {MAX_HORAS:g} hs): se usa cache local, sin tocar la red')
        return edad_h
    nivel = m.group(1)
    print(f'origen local con {edad_h:.1f} hs (>{MAX_HORAS:g} hs o FORZAR_WEB): actualizo desde la web ({nivel})')
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__) or '.', 'actualizar_origenes_web.py'), nivel])
    if r.returncode != 0:
        print(f'aviso: la actualizacion web fallo (exit {r.returncode}); se procesa con el local existente')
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

# escuelas con curso marcado DEBIL por el usuario (atributo curso por curso, hoy MT0003 martes;
# reglas piloto §4): un curso DEBIL NO genera ancla. Si la escuela tuviera otros cursos no
# debiles, esos anclarian igual — hoy la constante es por escuela y se actualiza a mano.
CURSOS_DEBILES = {'MT0003'}

# escuelas que funcionan en el mismo edificio: traslado 0 entre cualquiera de sus miembros (empalme
# viable, igual que sesiones de la misma sede). Grupo por linea.
MISMO_EDIFICIO = [
    frozenset({'DM0459', 'DM0465', 'MS0005'}),   # Rawson 4541, Parque San Martin
    frozenset({'MS0001', 'DM0456'}),             # Maestro Gonzalez N.7, Merlo
    frozenset({'DM0466', 'MS0016'}),             # Rosas e/ Jujuy, Merlo
    frozenset({'DM0461', 'MS0007'}),             # Curupayti 714, Merlo (usuario 2026-12-17)
]

# pares de escuelas realmente cercanas (menos de 5 cuadras, a pie menos de 10 min): entre ellas el
# traslado minimo baja de 30' a 10'. Cargadas por el usuario 2026-12-14; la cercania se extiende
# automaticamente a los hermanos de edificio (abajo) y todo par ausente sigue con 30'.
CERCANIAS = {
    frozenset({'MS0075', 'MS0006'}),
    frozenset({'DM0456', 'MS0025'}),
    frozenset({'MS0013', 'MS0005'}),
    frozenset({'MT0004', 'MS0005'}),   # MT0004 aun sin ofertas ni franjas; queda situada para el futuro
    # MT0004-MS0001 ELIMINADO (2026-12-18, usuario: era un error; medicion real 2.824 m ~17')
    frozenset({'MS0046', 'MS0048'}),
    frozenset({'MS0045', 'MS0048'}),
}

# expansion: cada escuela se mapea al identificador de su grupo de mismo edificio (o a si misma),
# y los pares cercanos se reescriban sobre esos identificadores. Asi la cercania a un miembro vale
# para todo el edificio y gap_min resuelve traslado 0 dentro del grupo con una sola consulta.
_GRUPO_DE = {}
for _g in MISMO_EDIFICIO:
    for _e in _g:
        _GRUPO_DE[_e] = _g
CERCANIAS = {frozenset(_GRUPO_DE.get(e, e) for e in par) for par in CERCANIAS}

def gap_min(e1, e2):
    """Traslado minimo exigido entre dos escuelas distintas: 0 si comparten edificio,
    10' si son cercanas (o son hermanos de edificio de un par cercano), 30' general."""
    g1, g2 = _GRUPO_DE.get(e1, e1), _GRUPO_DE.get(e2, e2)
    if g1 == g2:
        return 0
    return 10 if frozenset((g1, g2)) in CERCANIAS else 30

# correcciones de dato confirmadas por el usuario (2026-12-13): fuente unica en correcciones.py,
# compartida con consolidar.py para que el consolidado y el pipeline nunca diverjan
# franjas ocupadas: FUENTE UNICA horarios_ocupados.md (decision usuario 2026-12-15),
# parseada por horarios.leer_franjas_ocupadas(); sin copia en codigo (DRY).
FR, N_FRANJAS, _RUTA_FRANJAS = leer_franjas_ocupadas()
# anclas del piloto (reglas piloto §3): toda escuela con franja ocupada en horarios_ocupados.md
# (claves 'fe' de FR), salvo las DEBILES (CURSOS_DEBILES). Radio unico 1550 m (coords.RADIO_ANCLA_M).
ANCLAS = sorted({fe for franjas in FR.values() for _fa, _fb, fe in franjas} - CURSOS_DEBILES)
# grupos de edificio con ancla (regla de sede, reglas piloto §5): el edificio hereda la situacion
# del ancla, asi que la exclusion por banda NO aplica a un ancla ni a sus hermanos de edificio
# (hoy DM0461/MS0007, politica permanente 2026-12-17: sin ningun tipo de exclusion).
_SEDE_ANCLA = {_GRUPO_DE.get(a, a) for a in ANCLAS}
AGENDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'horarios_ocupados.xlsx')
# frescura del consolidado (decision usuario 2026-12-19): como el consolidado es regeneracion
# manual, el pipeline avisa si quedo viejo respecto de las planillas Google locales
CONSOLIDADO = CONSOLIDADO_XLSX
_ORIGENES_WEB = [a for a, _r in origenes_vigentes() if os.path.exists(a)]


def _avisar_agenda_y_consolidado():
    """Efectos de arranque (H4 ronda 3: corren desde main(), NO al importar): regeneracion
    automatica de la agenda si el md es mas nuevo, y aviso de consolidado viejo."""
    if os.path.exists(AGENDA) and os.path.getmtime(AGENDA) < os.path.getmtime(_RUTA_FRANJAS):
        if os.environ.get('AGENDA_AUTO') == '0':   # tests: sin efectos sobre archivos de produccion
            print('aviso: horarios_ocupados.xlsx desactualizado (AGENDA_AUTO=0, no se regenera)')
        else:
            # decision usuario 2026-12-19: regeneracion automatica (antes solo avisaba)
            print('horarios_ocupados.md es mas nuevo que la agenda: regenero horarios_ocupados.xlsx...')
            r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__) or '.', 'generar_agenda.py')])
            if r.returncode != 0:
                print(f'aviso: la agenda no se pudo regenerar (¿Excel abierto con el archivo? exit {r.returncode}); '
                      'correla a mano con: python herramientas/generar_agenda.py')
    if os.path.exists(CONSOLIDADO) and _ORIGENES_WEB:
        _viejos = [os.path.basename(f) for f in _ORIGENES_WEB
                   if os.path.getmtime(CONSOLIDADO) < os.path.getmtime(f)]
        if _viejos:
            print(f'aviso: el consolidado (DD-consolidado-2026.xlsx) es mas viejo que {_viejos}; '
                  'regenerar con: python herramientas/consolidar.py')
DIAS_BASE = DIAS_COD   # unica tabla de dias del proyecto (horarios.py); indexing por numero de dia

def compat(x, y):
    r1, e1, s1 = x
    r2, e2, s2 = y
    for d1, a1, b1 in s1:
        for d2, a2, b2 in s2:
            if d1 == d2 and a1 < b2 and a2 < b1:
                return False
            if d1 == d2 and e1 != e2:
                g = gap_min(e1, e2)
                if not (b1 + g <= a2 or b2 + g <= a1):
                    return False
    return True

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

def n_empalmes(gr):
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
        items = ss + [(fa, fb, fe) for fa, fb, fe in FR.get(dd, [])]
        items.sort(key=lambda t: (t[0], t[1]))
        for i in range(len(items) - 1):
            a1, b1, e1 = items[i]
            a2, b2, e2 = items[i + 1]
            if b1 > a2:
                continue                         # se pisan (ya excluido en factibilidad)
            g = a2 - b1
            gmin = gap_min(e1, e2)
            if g == 0 and gmin == 0:
                plenos += 1
            elif g == gmin and 0 < gmin <= 10:
                traslado += 1
    return plenos, traslado

_sd = Side(style='thin', color='CCCCCC')
thin = Border(left=_sd, right=_sd, top=_sd, bottom=_sd)


def cargar_origen(archivo):
    """Parsea el origen UNA vez para todas las asignaturas del lote. Cada fila con PID queda en
    'parsed' con su causa de caida en P0 (None si pasa a P2); el filtro por asignatura se hace
    despues, por lo que el costo de parseo no se multiplica por la cantidad de codigos."""
    wb_val, wb_font = cargar_libro_doble(archivo)   # crudo tal como llega + formatos para el ROJO
    ws = wb_val.worksheets[0]
    # nombre del documento publicado: la celda A1 trae 'Vacantes Destino Definitivo <ANIO>' (el nombre
    # completo de Google, p.ej. '5️⃣ Secundaria - Vacantes...', no llega en la export). Del ANIO sale el
    # prefijo de salidas '27DD' (Destino Definitivo + 2 ultimos digitos del año); fallback 26.
    _m = re.search(r'20(\d{2})', str(ws['A1'].value or ''))
    anio2 = _m.group(1) if _m else ''
    if not anio2:                      # encabezado sin año visible: derivar del nombre del
        _mf = re.search(r'20(\d{2})', ARCHIVO)   # archivo y, ultimo recurso, del año actual
        anio2 = _mf.group(1) if _mf else time.strftime('%y')
    ws_font = wb_font.worksheets[0]

    # localizar fila de encabezado y derivar de ahi las columnas reales: los origenes varian
    # (Secundaria: PID en F, dias L-P; c3z: PID en D, dias L-S), nada se asume por posicion fija
    fila_header = buscar_fila_encabezado(ws)
    assert fila_header, 'no encontre la fila de encabezado Referencia/Ref'
    _hdr = [str(v or '').strip().lower() for v in next(ws.iter_rows(min_row=fila_header, max_row=fila_header, values_only=True))]
    # mapeo encabezado -> columnas via helpers compartidos en origen.py (DRY ronda 3, misma
    # normalizacion y salvage de orden canonico que consolidar.py; nada se asume por posicion)
    col_pid = col_hdr(_hdr, ('pid', 'asignatura'))
    cols_dias = cols_dias_hdr(_hdr, ARCHIVO)
    col_turno = col_hdr(_hdr, ('turno',))
    col_docente = col_hdr(_hdr, ('docente',))
    col_esc = col_hdr(_hdr, ('escuela',))
    col_dir = col_hdr(_hdr, ('direccion',))
    col_rama = col_hdr(_hdr, ('rama',))
    col_cuil = col_hdr(_hdr, ('cuil',))
    assert col_esc is not None and col_dir is not None, 'encabezado sin Escuela/Direccion'
    assert col_pid is not None and cols_dias, 'encabezado sin PID ni dias'
    dias = [nom for _, nom in cols_dias]
    print(f'orden de dias del origen verificado (canonico LUN..SAB): {" > ".join(dias)}')
    print(f'entrada cruda: datos desde la fila {fila_header + 1} (PID col {col_pid + 1}, dias: {", ".join(dias)})')

    parsed = []            # filas con PID de TODAS las asignaturas (cache del lote)
    dudosos = []           # (ref, pid, dia, celda, problema)
    marcados_ilegibles: list[int] = []
    for fila_i, r in enumerate(ws.iter_rows(min_row=fila_header + 1, values_only=True), start=fila_header + 1):
        if r[col_pid] is None:
            continue
        m = re.match(r'\(([^)]+)\)', str(r[col_pid]))
        pid_cod = (m.group(1) if m else str(r[col_pid])).strip().upper()
        m_esc = RE_ESCUELA.search(str(r[col_esc]))  # DM = escuelas de Adultos (fuente unica en origen.py)
        esc = m_esc.group(1) if m_esc else ''
        ref = ref_int(r[0])
        ses = []
        dudoso_curso = False
        dias_legibles = set()   # dias con sesion parseada sin dudo (reparables NO por correccion)
        dias_dudosos = set()    # dias con al menos un rango fuera de rango (reparables SI)
        for d, (ci, _nom) in enumerate(cols_dias):
            c = r[ci]
            if c is None or not str(c).strip():
                continue
            ilegible = False
            if tiene_digitos(c):
                try:
                    for a, b in hm_celdas(c):
                        if not rango_valido(a, b):
                            dudosos.append((r[0], pid_cod, dias[d], str(c), (a, b)))
                            ilegible = True
                        else:
                            ses.append((d, a, b))
                except Exception as e:
                    dudosos.append((r[0], pid_cod, dias[d], str(c), str(e)))
                    ilegible = True
            if ilegible:
                dias_dudosos.add(d)
                marcados_ilegibles.append(ref)
                dudoso_curso = True
            else:
                dias_legibles.add(d)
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
                print(f'correccion de dato aplicada (confirmada por el usuario): ref {ref} ->',
                      ', '.join(f"{dias[d_c]} {f(a)}-{f(b)}" for d_c, rangos in aplicables.items()
                                for a, b in rangos))
            if ignorados:
                print(f'aviso: correccion ref {ref} ignorada en {", ".join(dias[d] for d in ignorados)}: el dia tiene '
                      f'sesion legible y manda la planilla (quitar la correccion si debe aplicarse)')
        causa = None
        if not ses and not dudoso_curso:
            causa = 'sin horario legible en toda la fila'
        else:
            # vacante cubierta en ROJO (marca del operador); usa la fila fisica real de esta fila de
            # datos (antes se calculaba por posicion relativa y derivaba si el origen tiene filas sin PID)
            c_ref = ws_font.cell(row=fila_i, column=1)
            es_roja = es_celda_roja(c_ref)
            if es_roja:
                causa = 'vacante cubierta (roja)'
            else:
                docente = str(r[col_docente] or '').strip() if col_docente is not None else ''
                if es_cierre_de_curso(docente):
                    causa = f'cierre de curso ({docente})'
        parsed.append({
            'pid': pid_cod, 'ref': ref, 'esc': esc, 'turno': str(r[col_turno] or '') if col_turno is not None else '',
            'ses': ses, 'causa': causa,
            'cuil': bool(col_cuil is not None and str(r[col_cuil] or '').strip()),
            'docente': str(r[col_docente] or '').strip() if col_docente is not None else '',
            'dir': str(r[col_dir] or '').strip(),
            'rama': str(r[col_rama]).strip().lower() if col_rama is not None and r[col_rama] is not None else None,
        })
        parsed[-1]['ocupado'] = esta_ocupado(parsed[-1]['docente'], parsed[-1]['cuil'])   # regla general: basta UNA de las dos columnas (decision usuario 2026-12-15; predicado unico en origen.py)
    return {'parsed': parsed, 'dudosos': dudosos, 'marcados_ilegibles': marcados_ilegibles,
            'anio2': anio2, 'col_rama': col_rama is not None}


def rehabilita_via_ancla(esc, ses, datos):
    """Orden 2 del piloto, VIA ANCLA a nivel curso (S4; reglas piloto §3): escuela con banda
    efectiva ROJO/ROJO+ dentro de la zona de un ancla (<= 1550 m) queda rehabilitada para este
    curso si hay enganche con una franja del ancla el mismo dia: tiempo muerto total (incluyendo
    traslado por gap_min) < 60', O horas efectivas del dia (duracion curso + duracion franja)
    >= 3 x tiempo muerto acumulado.
    ROJO+ usa la misma via ancla que ROJO (S5); la via "dia rentable" NO se implementa en esta
    etapa (es a nivel combinacion; pendiente, ver reglas piloto §3).
    Devuelve texto de detalle ('ANCLA (DIA: ...)') si rehabilita, '' si no."""
    if not zona_ancla_de(esc, ANCLAS, datos):
        return ''                       # fuera de toda zona de ancla: sin via de rehabilitacion
    ses_dia = {}
    for d, a, b in ses:
        ses_dia.setdefault(d, []).append((a, b))
    for d in sorted(ses_dia):
        for ancla in ANCLAS:
            franjas = [(fa, fb) for fa, fb, fe in FR.get(d, []) if fe == ancla]
            if not franjas:
                continue
            muertos = 0
            viable = True
            for a, b in ses_dia[d]:
                mejor = None
                for fa, fb in franjas:
                    if a < fb and fa < b:      # solape con la franja del ancla: lo excluye P3,
                        viable = False         # no es via de rehabilitacion
                        break
                    g = fa - b if b <= fa else a - fb
                    cand = g + gap_min(esc, ancla)   # muertos incluyen el traslado minimo
                    mejor = cand if mejor is None else min(mejor, cand)
                if mejor is None:
                    viable = False
                    break
                muertos += mejor               # muertos acumulados del dia
            if not viable:
                continue
            efectivas = sum(b - a for a, b in ses_dia[d]) + sum(fb - fa for fa, fb in franjas)
            if muertos < 60 or efectivas >= 3 * muertos:
                return f'{ancla} ({DIAS_BASE[d]}: muertos {muertos}\', efectivas {efectivas}\')'
    return ''


def procesar(code, D, archivo):
    """Procesa UNA asignatura del lote con los datos ya parseados del origen."""
    parsed = [p for p in D['parsed'] if p['pid'] == code]
    dudosos = [d for d in D['dudosos'] if d[1] == code]
    marcados_ilegibles = D['marcados_ilegibles']
    if not parsed:
        print(f'\n== {code}: sin cursos en este origen, se omite ==')
        return
    anio2 = D['anio2']
    n0 = len(parsed)
    esc0 = {p['esc'] for p in parsed}
    caen0 = [(p['ref'], p['esc'], p['causa']) for p in parsed if p['causa']]
    DIRS = {p['ref']: p['dir'] for p in parsed}   # direccion de la escuela (recordatorio en la col G del vivo)
    print(f'\n== {code} ==')
    print(f'P0-1: {n0} cursos / {len(esc0)} escuelas; dudosos: {[(d[0], d[2], d[3], d[4]) for d in dudosos] or "ninguno"}')
    for ref, esc, c in caen0:
        print(f'  {ref} {esc}: {c}')
    print('cursos con horario ilegible (EXCLUIDOS por seguridad):',
          sorted(r for r in marcados_ilegibles if any(p['ref'] == r for p in parsed)) or 'ninguno')

    rows = [(p['ref'], p['esc'], p['turno'], p['ses']) for p in parsed if not p['causa']]
    p2 = []
    caen2 = []
    datos_coords = D.get('coords') or cargar_coords()   # una lectura por corrida (H3 ronda 3: la carga hace main y viaja en D)
    por_ref = {}                       # H13 ronda 3: lookup O(1); mismo caso de borde que el
    for p in parsed:                   # next() viejo: ante refs repetidas manda la PRIMERA fila
        por_ref.setdefault(p['ref'], p)
    for ref, esc, _turno, ses in rows:
        if ref in marcados_ilegibles:
            caen2.append((ref, esc, CAUSA_ILEGIBLE))
            continue
        p_row = por_ref[ref]
        if p_row['ocupado']:
            # regla general (decision usuario 2026-12-15): basta UNA de las dos columnas con dato;
            # sin excepciones (se elimino el metodo conservador y con el la regla del comodin 0465:
            # 'POSIBLE CIERRE' ahora tambien ocupa)
            motivo = ' y '.join(x for x in ('Docente Designado', 'CUIL')
                                                        if (x == 'CUIL' and p_row['cuil']) or (x == 'Docente Designado' and p_row['docente']))
            caen2.append((ref, esc, f'{CAUSA_OCUPADO}{motivo} con dato)'))
        elif _GRUPO_DE.get(esc, esc) in _SEDE_ANCLA:
            # ancla o hermano de edificio de un ancla (regla de sede): sin exclusion por banda
            p2.append((ref, esc, ses))
        elif banda_efectiva_de(esc, datos_coords) in ('ROJO', 'ROJO+'):
            rehab = rehabilita_via_ancla(esc, ses, datos_coords)
            if rehab:
                p2.append((ref, esc, ses))
                print(f'  {ref}@{esc} rehabilitada via ancla {rehab}')   # S6: nunca silencioso
            else:
                caen2.append((ref, esc, CAUSA_BANDA))
        else:
            p2.append((ref, esc, ses))
    print(f'P2: quedan {len(p2)} (caen {len(caen2)})')

    p3 = []
    caen3 = {}
    for ref, esc, ses in p2:
        causa = None
        for d, a, b in ses:
            for fa, fb, fe in FR.get(d, []):
                if a < fb and fa < b:
                    causa = f"{DIAS_BASE[d]} {f(a)}-{f(b)} solapa franja {f(fa)}-{f(fb)}@{fe}"
                elif fe != esc and not (b + gap_min(esc, fe) <= fa or fb + gap_min(esc, fe) <= a):
                    gap = fa - b if b <= fa else a - fb
                    causa = (f"{DIAS_BASE[d]} {f(a)}-{f(b)} deja solo {gap}' a franja "
                             f"{f(fa)}-{f(fb)}@{fe} (necesita {gap_min(esc, fe)}')")
        if causa:
            caen3[ref] = (esc, causa)
        else:
            p3.append((ref, esc, ses))
    print(f'P3: quedan {len(p3)}: {sorted(r for r, _, _ in p3)}')
    if SIM_CURSOS:   # simulacion: exclusion de cursos solo para esta corrida, salida con sufijo _sim
        caidos_sim = sorted(r for r, _, _ in p3 if r in SIM_CURSOS)
        p3 = [x for x in p3 if x[0] not in SIM_CURSOS]
        print(f'SIMULACION (solo esta corrida): quito {caidos_sim} -> elegibles {len(p3)}; la salida lleva sufijo _sim')
    refs3 = {r: (e, s) for r, e, s in p3}

    # tag: el base del origen; con columna Rama y una unica rama en los cursos de esta asignatura,
    # el nombre lleva la rama real (ej. adultos) en vez de la del archivo (consolidado)
    ramas = {p['rama'] for p in parsed if p['rama']}
    tag = next(iter(ramas)) if D['col_rama'] and len(ramas) == 1 else TAG_BASE
    VIVO = f'salidas/{anio2}DD_{code}_{tag}_comb_vivo{SUFIJO_SIM}.xlsx'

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
            marca = str(row[0] or '').strip()
            if marca:
                marcas_previas[int(row[1])] = marca

    tomados = {r for r in marcas_previas if r in refs3 and str(marcas_previas[r]).strip()}
    for ref, marca in sorted(marcas_previas.items()):
        if ref not in refs3:
            print(f'aviso: la marca de {ref} ({marca!r}) se pierde porque el curso ya no es elegible')
    print(f"consulta en vivo: {VIVO} ({len(p3)} elegibles, {len(tomados)} marcados como tomados)")

    def generar_catalogo(items, sufijo):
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
        orden = sorted(items, key=lambda x: x[0])   # determinista como la enumeracion vieja
        grupos = []
        def dfs(i, comb):
            if comb:
                dd, nn = np_dias(comb)
                ee, et = n_empalmes(comb)
                grupos.append((len(comb), dd, ee, et, nn, tuple(sorted(x[0] for x in comb))))
            for j in range(i, len(orden)):
                if all(compat_memo(orden[j], c) for c in comb):
                    dfs(j + 1, comb + [orden[j]])
        dfs(0, [])
        # orden: mas cursos -> menos dias -> mas empalmes plenos -> mas empalmes con traslado -> menos NP
        grupos.sort(key=lambda g: (-g[0], g[1], -g[2], -g[3], g[4], g[5]))
        por_t = [(n, sum(1 for g in grupos if g[0] == n)) for n in range(1, max(g[0] for g in grupos) + 1)] if grupos else []

        def filas(refs):
            ss = []
            for r in refs:
                e, s = refs3[r]
                for d, a, b in s:
                    ss.append((d, a, b, e))
            ss.sort()
            npd_d = np_por_dia(ss)   # unica implementacion del NP por dia (H14 ronda 3)
            npd = [f"{DIAS_BASE[d]} {npd_d[d]}'" for d in sorted(npd_d)]
            tot = sum(npd_d.values())
            ses = ', '.join(f"{DIAS_BASE[d]} {f(a)}-{f(b)}({e})" for d, a, b, e in ss)
            return '+'.join(map(str, refs)), ', '.join(DIAS_BASE[d] for d in sorted(npd_d)), ', '.join(npd) if npd else '0', tot, ses

        R = []
        for g in grupos:
            fila = list(filas(g[5]))
            fila.insert(3, f"{g[2]}+{g[3]}t" if g[3] else str(g[2]))   # Empalmes (t = con traslado corto)
            R.append(fila)
        print(f'salidas {sufijo or "completo"}: {len(grupos)} grupos', por_t)
        return grupos, R

    grupos_base, R_base = generar_catalogo(p3, '')

    def generar_vivo():
        """Planilla de consulta en vivo: cursos (con marca) + combinaciones con columna de estado."""
        # datos_coords llega por closure desde procesar: una lectura por asignatura (C2)
        wbv = openpyxl.Workbook()
        wsv = wbv.active
        assert wsv is not None
        wsv.title = 'Consulta'
        _prefijo = os.path.basename(archivo)[:2]   # instancia: 2 primeros caracteres del origen (DD = destino definitivo)
        # leyenda (decision usuario 2026-12-15): (DD-NTI) elegibles, escuelas antes/tras exclusiones,
        # cursos P0 - combinaciones totales (desglose de mayor a menor, sin las de a 1: no se listan)
        # tamaño de grupo derivado de las tuplas de refs (H14: sin contar '+' en el string,
        # fragil si cambia el formato); R_base es paralelo a grupos_base
        tams = [len(g[5]) for g in grupos_base]
        vivos = [fila for fila, g in zip(R_base, grupos_base, strict=True) if len(g[5]) > 1]   # de a 1 fuera
        por_t = [(n, tams.count(n)) for n in sorted(set(tams), reverse=True)]
        resumen_t = ', '.join(f'de {n}: {c}' for n, c in por_t if n > 1) or 'todas de a 1, no se listan'
        esc_p2 = len({e for _, e, _ in p2})   # escuelas que sobreviven al paso de exclusiones
        wsv['A1'] = f'({_prefijo}-{code}) {len(p3)} elegibles, {len(esc0)}/{esc_p2} escuelas, {n0} cursos - {len(R_base)} combinaciones ({resumen_t})'
        wsv['A1'].font = Font(bold=True)
        wsv['A2'] = 'Escribir la marca (cualquier caracter) en la columna Tomado; abajo las combinaciones que la incluyen quedan rotuladas TOMADO'
        wsv.append(['Tomado', 'Ref', 'Escuela', 'Sesiones', 'Días', 'Franjas', 'Dirección', 'Traslado', 'Banda'])
        primera_curso = 4                        # fila del primer curso (despues del resumen, la instruccion y el encabezado)
        ultima_curso = 3 + len(p3)
        sin_traslado = sorted({e for _, e, _ in p3 if not traslado_txt(e, datos_coords)})
        if sin_traslado:
            print(f'ATENCION: escuelas de elegibles sin coordenadas (traslado vacio, aportar a mano): {", ".join(sin_traslado)}')
        for r, e, s in sorted(p3):
            ses_txt = ', '.join(f"{DIAS_BASE[d]} {f(a)}-{f(b)}" for d, a, b in s)
            dias_txt = ', '.join(DIAS_BASE[d] for d in sorted({d for d, _, _ in s}))
            banda = banda_efectiva_de(e, datos_coords) or 'SIN DATO'
            wsv.append([marcas_previas.get(r, ''), r, e, ses_txt, dias_txt, len(s), DIRS.get(r, ''), traslado_txt(e, datos_coords), banda])
        wsv.append([])                           # fila en blanco separadora
        wsv.append([f'Combinaciones ({len(vivos)} grupos) — TOMADO = incluye al menos un curso marcado arriba'])
        wsv.append(['Estado', 'Grupo', 'Días', 'NP por día', 'Empalmes', 'NP semanal', 'Sesiones'])
        primera_combo = ultima_curso + 4
        for i, g in enumerate(vivos):
            fila = primera_combo + i
            formula = (f'=IF(SUMPRODUCT(($A${primera_curso}:$A${ultima_curso}<>"")'
                       f'*ISNUMBER(FIND("+"&$B${primera_curso}:$B${ultima_curso}&"+","+"&B{fila}&"+")))>0,"TOMADO","")')
            wsv.append([formula, *g])
        for c in wsv[3]:
            c.font = Font(bold=True, color='FFFFFF')
            c.fill = PatternFill('solid', fgColor='1F4E78')
            c.border = thin
        enc_combo = wsv[primera_combo - 1]
        for c in enc_combo:
            if c.value is not None:
                c.font = Font(bold=True, color='FFFFFF')
                c.fill = PatternFill('solid', fgColor='1F4E78')
                c.border = thin
        for row in wsv.iter_rows(min_row=primera_combo):
            row[0].font = Font(bold=True)        # columna de estado, bien visible
            for c in row:
                c.border = thin
        for col, w in zip('ABCDEFGHI', [10, 22, 17, 34, 10, 12, 80, 13, 10], strict=True):   # B y C a 2/3 para pantalla de telefono
            wsv.column_dimensions[col].width = w
        for row in wsv.iter_rows(min_row=primera_curso, max_row=ultima_curso):
            row[0].fill = PatternFill('solid', fgColor='FFF2CC')
            row[1].alignment = Alignment(horizontal='left')   # ref visible sin scroll en pantallas angostas
        wbv.save(VIVO)
        print(f'consulta en vivo generada: {VIVO} ({len(R_base)} grupos, formula de estado en columna A)')

    generar_vivo()
    if tomados:
        # decision 2026-12-19: el listado _disponible se deriva por filtrado de R_base
        # (monotonia: quitar cursos nunca crea combinaciones nuevas); ya no se regenera
        # el catalogo entero con el universo recortado
        refs_por_fila = [[int(x) for x in fila[0].split('+')] for fila in R_base]   # H14: tamaño desde las refs, no contando '+'
        disp, tams_d = [], []
        for fila, refs in zip(R_base, refs_por_fila, strict=True):
            if all(x not in tomados for x in refs):
                disp.append(fila)
                tams_d.append(len(refs))
        por_t_d = [(n, tams_d.count(n)) for n in range(1, (max(tams_d) if tams_d else 0) + 1)]
        print(f'salidas _disponible: {len(disp)} grupos', por_t_d)
    # respaldo local (decision usuario 2026-12-15): en cada ejecucion queda en entradas/ una copia
    # COMPLETA del origen usado (todas las columnas y formatos: copia a nivel de archivo), como
    # respaldo de la ultima ejecucion por origen; la version web es la fuente de verdad
    try:
        respaldo = f'entradas/respaldo-{tag}.xlsx'
        shutil.copyfile(archivo, respaldo)
        print(f'respaldo local: {respaldo} (copia completa de la ultima ejecucion)')
    except OSError as e:
        print(f'respaldo local no generado ({e})')


def elegibles_de_vivos(codigos):
    """Escuelas de los ELEGIBLES actuales, leidas de los vivos ya generados (bloque de cursos,
    col C desde la fila 'Tomado'). Fuente del formato: este modulo ESCRIBE los vivos; leerlos
    aqui es una cache barata (re-ejecutar el filtro completo para saberlo seria mas caro).
    Unica implementacion (H4 ronda 3): antes coords.py --verificar duplicaba este bucle
    porque importar este modulo rompia con otros argv; hoy el import es seguro."""
    import glob as _glob

    import openpyxl
    eleg = set()
    for cod in codigos:
        vivos = _glob.glob(f'salidas/*DD_{cod}_*_comb_vivo.xlsx')
        if not vivos:
            print(f'aviso: sin vivo para {cod}, salteo')
            continue
        wbv = openpyxl.load_workbook(sorted(vivos, key=os.path.getmtime)[-1])
        wsv = wbv.worksheets[0]
        leyendo = False
        for r in wsv.iter_rows(values_only=True):
            if r[0] == 'Tomado':
                leyendo = True
                continue
            if leyendo:
                if r[1] is None:
                    break
                eleg.add(str(r[2]))
    return eleg


if __name__ == '__main__':
    _configurar(sys.argv)
    asegurar_origen_fresco(ARCHIVO)
    _avisar_agenda_y_consolidado()
    D = cargar_origen(ARCHIVO)
    D['coords'] = cargar_coords()   # una lectura de coords POR CORRIDA (H3 ronda 3): viaja en D
    if CODES_ARG == 'ALL':
        codes = sorted({p['pid'] for p in D['parsed']})
        print(f'lote ALL: {len(codes)} asignaturas presentes en el origen: {", ".join(codes)}')
    else:
        codes = [c.strip() for c in CODES_ARG.split(',') if c.strip()]
    for code in codes:
        procesar(code, D, ARCHIVO)
    print('salidas ok')
