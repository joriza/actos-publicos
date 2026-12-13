"""Pipeline por asignatura sobre DD-Secundatia-2026.xlsx (version validada en NTI/IAF).
Reglas: exclusion acumulativa de escuelas + MS0007 solo diurna (turno V/N o
sesion >= 19:00); franjas con ubicacion (sin solape y separacion >= traslado minimo entre
escuelas distintas: 0' mismo edificio, 10' cercanas, 30' general); orden mas cursos ->
menos dias -> mas empalmes plenos -> mas empalmes con traslado -> menos NP."""
import itertools
import os
import re
import sys

import openpyxl
from correcciones import CORRECCIONES
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

# convencion del proyecto: comentarios y salidas en espanol

CODE = sys.argv[1].upper() if len(sys.argv) > 1 else 'MTM'   # codigo siempre en mayusculas (decision usuario)
ARCHIVO = sys.argv[2] if len(sys.argv) > 2 else 'entradas/DD-Secundaria-2026.xlsx'
# tag de salida: 'secundaria' para el origen historico; para otro origen se deriva del nombre
# del archivo (entradas/DD-Adultos-2026.xlsx -> 'adultos'). Acepta rutas con directorio.
# reinician al cambiar de archivo origen; las generales (franjas, exclusiones acumulativas) siguen aplicando.
TAG = 'secundaria' if os.path.basename(ARCHIVO) == 'DD-Secundaria-2026.xlsx' else re.sub(r'^DD-|-2026\.xlsx$', '', os.path.basename(ARCHIVO)).lower()
# validacion temprana: un argumento fuera del formato esperado (con directorio, otro sufijo o
# mayusculas) produciria un tag invalido y fallaria a mitad de corrida, con salidas parciales
if not re.fullmatch(r'[a-z0-9_-]+', TAG):
    sys.exit(f"nombre de origen no soportado: {ARCHIVO!r} (se espera DD-<tag>-<anio>.xlsx)")

EXCL = {'MS0002','MS0008','MS0015','MS0023','MS0027','MS0028','MS0029','MS0031','MS0032','MS0033','MS0036','MS0038','MS0040','MS0043','MS0047','MS0050','MS0053','MS0054','MS0056','MS0058','MS0059','MS0062','MS0064','MS0065','MS0071','MS0072','MS0073','MS0077','MS0080','MS0081','MS0082','MS0083','MS0084',
        'DM0461'}  # C3Z/Adultos: escuela excluida por distancia (misma fisica que el 0461 del analisis original; reconfirmada por el usuario 2026-12-13)
EXCL |= {'DM0455', 'DM0457'}  # excluidas a nivel general (usuario, 2026-12-14)

# escuelas que funcionan en el mismo edificio: traslado 0 entre cualquiera de sus miembros (empalme
# viable, igual que sesiones de la misma sede). Grupo por linea.
MISMO_EDIFICIO = [
    frozenset({'DM0459', 'DM0465', 'MS0005'}),   # Rawson 4541, Parque San Martin
    frozenset({'MS0001', 'DM0456'}),             # Maestro Gonzalez N.7, Merlo
    frozenset({'DM0466', 'MS0016'}),             # Rosas e/ Jujuy, Merlo
]

# pares de escuelas realmente cercanas (menos de 5 cuadras, a pie menos de 10 min): entre ellas el
# traslado minimo baja de 30' a 10'. Cargadas por el usuario 2026-12-14; la cercania se extiende
# automaticamente a los hermanos de edificio (abajo) y todo par ausente sigue con 30'.
CERCANIAS = {
    frozenset({'MS0075', 'MS0006'}),
    frozenset({'DM0456', 'MS0025'}),
    frozenset({'MS0013', 'MS0005'}),
    frozenset({'MT0004', 'MS0005'}),   # MT0004 aun sin ofertas ni franjas; queda situada para el futuro
    frozenset({'MT0004', 'MS0001'}),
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
FR = {0:[(510,750,'MS0005')],1:[(570,750,'MS0005'),(780,900,'MT0003')],
      2:[(435,615,'MS0009'),(1050,1290,'MT0003')],3:[(1050,1290,'MT0003')],
      4:[(460,640,'MS0005'),(960,1080,'MS0004')]}
DIAS_BASE = ['LUN','MAR','MIE','JUE','VIE','SAB']   # recortada segun los dias del origen

def f(m): return f"{m//60}:{m%60:02d}"

def hm_celdas(s):
    """Extrae TODAS las sesiones de una celda de horario.
    Modelo del dato (regla del dominio confirmada por el usuario): los horarios vienen SIEMPRE
    en pares inicio/fin, a veces 4 valores (dos sesiones en la misma celda); el separador
    depende del operador que cargo el dato ('a', '-', espacio, nada).
    Devuelve [(inicio, fin)] en minutos. 0 tokens = dia sin clase. Impares = dato ilegible."""
    s = str(s).lower()
    s = re.sub(r'hs\.?|\bha\b|\bde\b', ' ', s)          # ruido tipico
    s = re.sub(r'(\d)\s*[.,;]\s*(\d)', r'\1:\2', s)    # coma/punto/punto y coma decimal -> ':'
    s = re.sub(r'(\d)\s*-\s*(\d)', r'\1:\2', s)           # guion como separador h:m ('12-30' -> '12:30');
                                                           # un rango real '19:50-21:00' ya trae ':' en ambos
                                                           # lados y queda igual tras el tokenizado
    s = re.sub(r':\s+(\d)', r':\1', s)                    # '17: 00' -> '17:00' (espacio suelto)
    s = s.rstrip().rstrip(':')                              # '16:' -> '16' (minutos asumidos 00)
    toks = re.findall(r'\d{1,2}:\d{2}|\d{3,4}|\d{1,2}', s)
    if not toks:
        return []
    if len(toks) % 2 != 0:
        raise ValueError(f'horarios impares (deben venir en pares): {toks} en {s!r}')
    try:
        vals = []
        for x in toks:
            if ':' in x:
                h, mm = x.split(':')
                vals.append((int(h), int(mm)))
            elif len(x) >= 3:
                vals.append((int(x[:-2]), int(x[-2:])))
            else:
                vals.append((int(x), 0))
    except ValueError as e:
        raise ValueError(f'token de horario no numerico: {toks} en {s!r}') from e
    sesiones = []
    for i in range(0, len(vals), 2):
        (h1, m1), (h2, m2) = vals[i], vals[i + 1]
        if h2 < h1:
            h2 += 12
        sesiones.append((h1 * 60 + m1, h2 * 60 + m2))
    return sesiones

def hm(s):
    """Compatibilidad: un unico rango."""
    return hm_celdas(s)[0]

wb_val = openpyxl.load_workbook(ARCHIVO, data_only=True)   # crudo tal como llega (definitivo)
wb_font = openpyxl.load_workbook(ARCHIVO)                 # para detectar vacantes en ROJO
ws = wb_val.worksheets[0]
ws_font = wb_font.worksheets[0]

# localizar fila de encabezado (col A = 'Referencia' formato largo, o 'Ref' formato corto)
# y derivar de ahi las columnas reales: los origenes varian (Secundaria: PID en F, dias L-P;
# c3z: PID en D, dias L-S), asi que nada se asume por posicion fija
fila_header = None
for i, row in enumerate(ws.iter_rows(max_row=20, values_only=True), start=1):
    if row[0] is not None and str(row[0]).strip().lower().startswith(('referencia', 'ref')):
        fila_header = i
        break
assert fila_header, 'no encontre la fila de encabezado Referencia/Ref'
_hdr = [str(v or '').strip().lower() for v in next(ws.iter_rows(min_row=fila_header, max_row=fila_header, values_only=True))]
_DIAS_NOMBRE = {'lunes': 'LUN', 'martes': 'MAR', 'miercoles': 'MIE', 'miércoles': 'MIE',
                'jueves': 'JUE', 'viernes': 'VIE', 'sabado': 'SAB', 'sábado': 'SAB'}
col_pid = next((i for i, h in enumerate(_hdr) if 'pid' in h or h.startswith('asignatura')), None)
cols_dias = [(i, _DIAS_NOMBRE[h]) for i, h in enumerate(_hdr) if h in _DIAS_NOMBRE]
col_turno = next((i for i, h in enumerate(_hdr) if h.startswith('turno')), None)
col_docente = next((i for i, h in enumerate(_hdr) if 'docente' in h), None)
col_esc = next((i for i, h in enumerate(_hdr) if h.startswith('escuela')), None)
col_dir = next((i for i, h in enumerate(_hdr) if h.startswith('direccion')), None)
col_rama = next((i for i, h in enumerate(_hdr) if h.startswith('rama')), None)
assert col_esc is not None and col_dir is not None, 'encabezado sin Escuela/Direccion'
DIAS = [nom for _, nom in cols_dias]
assert col_pid is not None and cols_dias, 'encabezado sin PID ni dias'
print(f'entrada cruda: datos desde la fila {fila_header + 1} (PID col {col_pid + 1}, dias: {", ".join(DIAS)})')
rows = []
dudosos = []
marcados_ilegibles: list[int] = []
caen0 = []
n0 = 0
esc0 = set()
DIRS = {}   # ref -> direccion de la escuela (recordatorio en la columna G de la consulta en vivo)
RAMAS = set()   # valores de la columna Rama de los cursos matched (para el tag de salida)
for fila_i, r in enumerate(ws.iter_rows(min_row=fila_header + 1, values_only=True), start=fila_header + 1):
    if r[col_pid] is None:
        continue
    m = re.match(r'\(([^)]+)\)', str(r[col_pid]))
    pid_cod = (m.group(1) if m else str(r[col_pid])).strip().upper()
    if pid_cod != CODE:
        continue
    n0 += 1
    m_esc = re.search(r'(MS\d+|MT\d+|DM\d+)', str(r[col_esc]))  # DM = escuelas de Adultos
    esc = m_esc.group(1) if m_esc else ''
    if col_rama is not None and r[col_rama] is not None:
        RAMAS.add(str(r[col_rama]).strip().lower())
    DIRS[int(str(r[0]))] = str(r[col_dir] or '').strip()
    esc0.add(esc)
    ses = []
    dudoso_curso = False
    for d, (ci, _nom) in enumerate(cols_dias):
        c = r[ci]
        if c is None or not str(c).strip():
            continue
        ilegible = False
        if re.search(r'\d', str(c)):
            try:
                for a, b in hm_celdas(c):
                    if a >= b or a < 300 or b > 1400 or b - a > 300:
                        dudosos.append((r[0], DIAS[d], str(c), (a, b)))
                        ilegible = True
                    else:
                        ses.append((d, a, b))
            except Exception as e:
                dudosos.append((r[0], DIAS[d], str(c), str(e)))
                ilegible = True
        if ilegible:
            marcados_ilegibles.append(int(str(r[0])))
            dudoso_curso = True
    # correcciones de dato confirmadas por el usuario (ver CORRECCIONES): se aplican durante el
    # parseo para que tambien rescaten filas TOTALMENTE ilegibles (que de otro modo caerian en
    # caen0 sin llegar nunca al mecanismo de correccion, sin aviso ni rescue)
    if int(str(r[0])) in CORRECCIONES:
        ref_c = int(str(r[0]))
        ses = [(d, a, b) for d, a, b in ses if d not in CORRECCIONES[ref_c]]
        for d_c, rangos in CORRECCIONES[ref_c].items():
            ses += [(d_c, a, b) for a, b in rangos]
        ses.sort()
        if ref_c in marcados_ilegibles:
            marcados_ilegibles.remove(ref_c)
        print(f'correccion de dato aplicada (confirmada por el usuario 2026-12-13): ref {ref_c}',
              '->', ', '.join(f"{DIAS[d]} {f(a)}-{f(b)}" for d, a, b in ses))
    if not ses and not dudoso_curso:
        caen0.append((int(str(r[0])), esc, 'sin horario legible en toda la fila'))
        continue
    if not ses and not dudoso_curso:
        caen0.append((int(str(r[0])), esc, 'sin horario legible en toda la fila'))
        continue
    # vacante cubierta en ROJO (marca del operador); usa la fila fisica real de esta fila de
    # datos (antes se calculaba por posicion relativa y derivaba si el origen tiene filas sin PID)
    c_ref = ws_font.cell(row=fila_i, column=1)
    col = c_ref.font.color
    es_roja = bool(col and col.type == 'rgb' and isinstance(col.rgb, str) and 'FF0000' in col.rgb.upper())
    if es_roja:
        caen0.append((int(str(r[0])), esc, 'vacante cubierta (roja)'))
        continue
    docente = str(r[col_docente] or '').strip() if col_docente is not None else ''
    if 'cierre de curso' in docente.lower():
        caen0.append((int(str(r[0])), esc, f'cierre de curso ({docente})'))
        continue
    rows.append((int(str(r[0])), esc, str(r[col_turno] or '') if col_turno is not None else '', ses))
print(f'P0-1: {n0} cursos / {len(esc0)} escuelas; dudosos: {dudosos or "ninguno"}')
for ref, esc, c in caen0:
    print(f'  {ref} {esc}: {c}')
print('cursos con horario ilegible (EXCLUIDOS por seguridad):', marcados_ilegibles or 'ninguno')

p2 = []
caen2 = []
for ref, esc, turno, ses in rows:
    if ref in marcados_ilegibles:
        caen2.append((ref, esc, 'horario ilegible (excluido por seguridad, revisar dato)'))
        continue
    nocturna = any(a >= 19 * 60 for _, a, _ in ses)
    if esc in EXCL:
        caen2.append((ref, esc, 'escuela excluida (regla general)'))
    elif esc == 'MS0007' and (turno in ('V', 'N') or nocturna):
        caen2.append((ref, esc, 'MS0007 solo turnos diurnos (sesion nocturna)'))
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
                causa = f"{DIAS[d]} {f(a)}-{f(b)} solapa franja {f(fa)}-{f(fb)}@{fe}"
            elif fe != esc and not (b + gap_min(esc, fe) <= fa or fb + gap_min(esc, fe) <= a):
                gap = fa - b if b <= fa else a - fb
                causa = f"{DIAS[d]} {f(a)}-{f(b)} deja solo {gap}' a franja {f(fa)}-{f(fb)}@{fe} (necesita {gap_min(esc, fe)}')"
    if causa:
        caen3[ref] = (esc, causa)
    else:
        p3.append((ref, esc, ses))
print(f'P3: quedan {len(p3)}: {sorted(r for r, _, _ in p3)}')
refs3 = {r: (e, s) for r, e, s in p3}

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

def np_dias(gr):
    dias = {}
    for _ref, _esc, sesiones in gr:
        for dd, aa, bb in sesiones:
            dias.setdefault(dd, []).append((aa, bb))
    tot = 0
    for _d, ss in dias.items():
        ss.sort()
        for i in range(len(ss) - 1):
            tot += ss[i + 1][0] - ss[i][1]
    return len(dias), tot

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

VIVO = f'salidas/DD_{CODE}_{TAG}_combinaciones_vivo.xlsx'
# rama real desde la columna 'Rama' (origen consolidado): el nombre lleva la rama de los cursos
# (ej. adultos), no la del archivo; con mas de una rama en la misma corrida, cae al tag del origen
if col_rama is not None and len(RAMAS) == 1:
    TAG = next(iter(RAMAS))
    VIVO = f'salidas/DD_{CODE}_{TAG}_combinaciones_vivo.xlsx'
_sd = Side(style='thin', color='CCCCCC')
thin = Border(left=_sd, right=_sd, top=_sd, bottom=_sd)

# PASO 4b: planilla de consulta en vivo. Un solo archivo con dos bloques en la misma hoja:
# arriba los cursos elegibles con columna 'Tomado' (marca libre, cualquier caracter), abajo
# todas las combinaciones con una PRIMERA COLUMNA DE ESTADO calculada con funciones nativas
# (SUMPRODUCT+FIND, sin macros ni autofiltro): muestra 'TOMADO' si el grupo incluye algun
# curso marcado arriba. La planilla se reescribe en cada corrida pero las marcas se leen
# del archivo previo y se conservan; esas mismas marcas alimentan los _disponible.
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

def generar_catalogo(items, tomados_set, sufijo):
    """Genera catalogo md+xlsx para un universo dado; sufijo='' para el completo."""
    grupos = []
    for n in range(1, len(items) + 1):
        for comb in itertools.combinations(items, n):
            if all(compat(a, b) for a, b in itertools.combinations(comb, 2)):
                dd, nn = np_dias(comb)
                ee, et = n_empalmes(comb)
                grupos.append((n, dd, ee, et, nn, tuple(sorted(x[0] for x in comb))))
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
        dias = {}
        for d, a, b, e in ss:
            dias.setdefault(d, []).append((a, b, e))
        npd = []
        tot = 0
        for d in sorted(dias):
            arr = sorted(dias[d])
            np_ = 0
            for i in range(len(arr) - 1):
                np_ += arr[i + 1][0] - arr[i][1]
            npd.append(f"{DIAS[d]} {np_}'")
            tot += np_
        ses = ', '.join(f"{DIAS[d]} {f(a)}-{f(b)}({e})" for d, a, b, e in ss)
        return '+'.join(map(str, refs)), ', '.join(DIAS[d] for d in sorted(dias)), ', '.join(npd) if npd else '0', tot, ses

    R = []
    for g in grupos:
        fila = list(filas(g[5]))
        fila.insert(3, f"{g[2]}+{g[3]}t" if g[3] else str(g[2]))   # Empalmes (t = con traslado corto)
        R.append(fila)
    ne = len(items)

    L = [f'# {CODE} — {ARCHIVO} (catálogo completo, sin selección propia)\n',
         'Reglas vigentes: franjas ocupadas **con ubicación** (`horarios_ocupados.md`); contra franja de escuela',
         'distinta se exige sin solape **y** separación ≥ traslado mínimo (0\' mismo edificio, 10\' escuelas',
         'cercanas, 30\' general); MS0007 solo turnos diurnos; MS0053 excluida permanentemente.',
         'Orden: más cursos → menos días → más empalmes plenos → más empalmes con traslado → menos NP.\n']
    if tomados_set:
        L += [f'**Catálogo con disponibilidad aplicada**: {len(tomados_set)} curso(s) marcados como tomados en',
              f'`salidas/control_disponibilidad_{CODE.lower()}.xlsx`: {", ".join(map(str, sorted(tomados_set)))}.',
              'Los catálogos completos quedan sin tocar; regenerar con `python herramientas/pipeline_asignatura.py ' + CODE + '`.\n']
    L += ['## Embudo\n```',
          f'PASO 0  Archivo original (asignatura {CODE})   {n0} cursos / {len(esc0)} escuelas',
          f'PASO 1  Limpieza (normalizar horarios)       {n0} cursos / {len(esc0)} escuelas   (sin pérdidas)',
          f'PASO 2  Excluir escuelas (regla general)     {len(caen3) + ne} cursos    (−{len(caen2)} cursos)',
          f'PASO 3  Horarios ocupados (con ubicación)     {len(caen3) + ne} cursos    (−{len(caen3)} cursos)']
    if tomados_set:
        L.append(f'PASO 4  Tomados (control disponibilidad)      {ne} cursos    (−{len(tomados_set)} cursos)')
    else:
        L.append('PASO 4  Selección del usuario                pendiente (sin selección aún)')
    L += ['```\n',
          '## Causa de caída por curso (PASO 0 a 3)\n',
          '| Ref | Escuela | Causa |', '|---|---|---|']
    for ref, esc, c in sorted(caen0 + caen2):
        L.append(f"| {ref} | {esc} | {c} |")
    for ref in sorted(caen3):
        e, c = caen3[ref]
        L.append(f"| {ref} | {e} | {c} |")
    if tomados_set:
        L.append(f"\nTomados (PASO 4): {', '.join(map(str, sorted(tomados_set)))}")
    L += [f'\n## Elegibles ({ne})\n', '| Ref | Escuela | Sesiones |', '|---|---|---|']
    for r, e, s in items:
        L.append(f"| {r} | {e} | " + ', '.join(f"{DIAS[d]} {f(a)}-{f(b)}" for d, a, b in s) + ' |')
    L += [f'\n## Catálogo de combinaciones ({len(grupos)} grupos: ' + ', '.join(f"{c} de {n}" for n, c in por_t) + ')\n',
          "Empalmes: sesiones consecutivas sin tiempo muerto. Sin sufijo = empalme pleno (misma escuela o mismo edificio, incluye franja ocupada); Nt = empalmes con traslado justo (cercanas, 10 min sin tiempo muerto).\n",
          '| Grupo | Días | NP por día | Empalmes | NP semanal | Sesiones |', '|---|---|---|---|---|---|']
    for g in R:
        L.append('| ' + ' | '.join(str(x) for x in g) + ' |')
    L += ['\n> Sin selección propia del usuario aún; regenerar con selección bajo pedido.'] if not tomados_set else ['\n> Regenerado con control de disponibilidad; marcar/desmarcar en el control y volver a correr el pipeline.']
    try:
        with open(f'salidas/DD_{CODE}_{TAG}_combinaciones{sufijo}.md', 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(L) + '\n')
    except OSError as e:
        print('error escribiendo markdown:', e)
        sys.exit(1)

    wb2 = openpyxl.Workbook()
    ws2 = wb2.active
    assert ws2 is not None
    ws2.title = 'Combinaciones'
    ws2.append(['Grupo', 'Días', 'NP por día', 'Empalmes', 'NP semanal', 'Sesiones'])
    for g in R:
        ws2.append(list(g))
    for c in ws2[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor='1F4E78')
        c.border = thin
    for row in ws2.iter_rows(min_row=2):
        for c in row:
            c.border = thin
    for col, w in zip('ABCDEF', [34, 26, 34, 10, 12, 80], strict=True):
        ws2.column_dimensions[col].width = w
    wsx = wb2.create_sheet('Embudo y Caidas')
    wsx.append(['Ref', 'Escuela', 'Causa'])
    for ref, esc, c in sorted(caen0 + caen2):
        wsx.append([ref, esc, c])
    for ref in sorted(caen3):
        e, c = caen3[ref]
        wsx.append([ref, e, c])
    for ref in sorted(tomados_set):
        wsx.append([ref, refs3[ref][0], 'tomado (control disponibilidad PASO 4)'])
    for c in wsx[1]:
        c.font = Font(bold=True)
    wb2.save(f'salidas/DD_{CODE}_{TAG}_combinaciones{sufijo}.xlsx')
    print(f'salidas {sufijo or "completo"}: {len(grupos)} grupos', por_t)
    return grupos, R

grupos_base, R_base = generar_catalogo(p3, set(), '')
def generar_vivo():
    """Planilla de consulta en vivo: cursos (con marca) + combinaciones con columna de estado."""
    wbv = openpyxl.Workbook()
    wsv = wbv.active
    assert wsv is not None
    wsv.title = 'Consulta'
    _prefijo = os.path.basename(ARCHIVO)[:2]   # instancia: 2 primeros caracteres del origen (DD = destino definitivo)
    wsv['A1'] = f'Cursos elegibles ({_prefijo}-{CODE}) escribir la marca (cualquier caracter) en la columna Tomado; abajo las combinaciones que la incluyen quedan rotuladas TOMADO'
    wsv['A1'].font = Font(bold=True)
    wsv.append(['Tomado', 'Ref', 'Escuela', 'Sesiones', 'Días', 'Franjas', 'Dirección'])
    primera_curso = 3                        # fila del primer curso (despues del encabezado)
    ultima_curso = 2 + len(p3)
    for r, e, s in sorted(p3):
        ses_txt = ', '.join(f"{DIAS[d]} {f(a)}-{f(b)}" for d, a, b in s)
        dias_txt = ', '.join(DIAS[d] for d in sorted({d for d, _, _ in s}))
        wsv.append([marcas_previas.get(r, ''), r, e, ses_txt, dias_txt, len(s), DIRS.get(r, '')])
    wsv.append([])                           # fila en blanco separadora
    wsv.append([f'Combinaciones ({len(R_base)} grupos) — TOMADO = incluye al menos un curso marcado arriba'])
    wsv.append(['Estado', 'Grupo', 'Días', 'NP por día', 'Empalmes', 'NP semanal', 'Sesiones'])
    primera_combo = ultima_curso + 4
    for i, g in enumerate(R_base):
        fila = primera_combo + i
        formula = (f'=IF(SUMPRODUCT(($A${primera_curso}:$A${ultima_curso}<>"")'
                   f'*ISNUMBER(FIND("+"&$B${primera_curso}:$B${ultima_curso}&"+","+"&B{fila}&"+")))>0,"TOMADO","")')
        wsv.append([formula, *g])
    for c in wsv[2]:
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
    for col, w in zip('ABCDEFG', [10, 22, 17, 34, 10, 12, 80], strict=True):   # B y C a 2/3 para pantalla de telefono
        wsv.column_dimensions[col].width = w
    for row in wsv.iter_rows(min_row=3, max_row=ultima_curso):
        row[0].fill = PatternFill('solid', fgColor='FFF2CC')
        row[1].alignment = Alignment(horizontal='left')   # ref visible sin scroll en pantallas angostas
    wbv.save(VIVO)
    print(f'consulta en vivo generada: {VIVO} ({len(R_base)} grupos, formula de estado en columna A)')

generar_vivo()
if tomados:
    restantes = [x for x in p3 if x[0] not in tomados]
    generar_catalogo(restantes, tomados, '_disponible')
print('salidas ok')
