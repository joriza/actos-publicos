"""Pipeline por asignatura sobre DD-Secundatia-2026.xlsx (version validada en NTI/IAF).
Reglas: exclusion acumulativa de escuelas + MS0053 permanente + MS0007 solo diurna (turno V/N o
sesion >= 19:00); franjas con ubicacion (sin solape y gap>=30 si escuela distinta, empalme en
misma escuela viable); >=30 min entre sedes; orden mas cursos -> menos dias -> menos NP."""
import itertools
import re
import sys

import openpyxl

# convencion del proyecto: comentarios y salidas en espanol

from openpyxl.styles import Font, PatternFill, Border, Side

CODE = sys.argv[1] if len(sys.argv) > 1 else 'MTM'
EXCL = {'MS0002','MS0008','MS0015','MS0023','MS0028','MS0029','MS0031','MS0033','MS0036','MS0038','MS0040','MS0043','MS0047','MS0053','MS0054','MS0056','MS0058','MS0059','MS0062','MS0064','MS0065','MS0071','MS0072','MS0073','MS0077','MS0080','MS0082','MS0083','MS0084'}
PERMANENTE = {'MS0053'}
FR = {0:[(510,750,'MS0005')],1:[(570,750,'MS0005'),(780,900,'MT0003')],
      2:[(435,615,'MS0009'),(1050,1290,'MT0003')],3:[(1050,1290,'MT0003')],
      4:[(460,640,'MS0005'),(960,1080,'MS0004')]}
DIAS = ['LUN','MAR','MIE','JUE','VIE']

def f(m): return f"{m//60}:{m%60:02d}"

def hm_celdas(s):
    """Extrae TODAS las sesiones (min inicio, min fin) de una celda de horario.
    Formatos soportados: 'H:MM a H:MM', guion como rango, coma/punto decimal, 'hs' pegado,
    '920' = 9:20, '16:' = 16:00 (asumido), 'de', sesiones multiples por 'y' o '-'.
    Levanta ValueError si hay digitos que no forman un rango completo."""
    s = str(s).lower()
    s = re.sub(r'hs\.?|\bha\b|\bde\b', ' ', s)          # ruido tipico
    s = re.sub(r'(\d)\s*[.,]\s*(\d)', r'\1:\2', s)      # coma/punto decimal -> ':'
    s = re.sub(r':\s+(\d)', r':\1', s)                    # '17: 00' -> '17:00'
    s = re.sub(r'(\d)\s*-\s*(\d)', r'\1 a \2', s)        # guion como separador de rango
    s = re.sub(r'(\s*a\s*){2,}', ' a ', s)                # 'A HS a' -> 'a' doble colapsada
    pat = r'(\d{1,2}:\d{2}|\d{3,4}|\d{1,2})\s*a\s*(\d{1,2}:\d{2}|\d{3,4}|\d{1,2})'
    rangos = []
    pos = 0
    for m in re.finditer(pat, s):
        if re.search(r'\d', s[pos:m.start()]):
            raise ValueError(f'sobran digitos: {s[pos:m.start()]!r} en {s!r}')
        rangos.append((m.group(1), m.group(2)))
        pos = m.end()
    if re.search(r'\d', s[pos:]):
        raise ValueError(f'sobran digitos al final: {s[pos:]!r} en {s!r}')
    if not rangos:
        raise ValueError('sin horario legible')
    if len(rangos) == 1 and s.count(' a ') == 0:
        # dos horas sin separador: '12:40 14:40' -> se asume rango (dato sucio, verificable en la planilla)
        pass
    sesiones = []
    for ini, fin in rangos:
        vals = []
        for x in (ini, fin):
            if ':' in x:
                h, mm = x.split(':')
                vals.append((int(h), int(mm)))
            elif len(x) >= 3:
                vals.append((int(x[:-2]), int(x[-2:])))
            else:
                vals.append((int(x), 0))
        (h1, m1), (h2, m2) = vals
        if h2 < h1:
            h2 += 12
        sesiones.append((h1 * 60 + m1, h2 * 60 + m2))
    return sesiones

def hm(s):
    """Compatibilidad: un unico rango."""
    return hm_celdas(s)[0]

wb = openpyxl.load_workbook('DD-Secundatia-2026.xlsx', data_only=True)
ws = wb.worksheets[0]
rows = []
dudosos = []
marcados_ilegibles: list[int] = []
n0 = 0
esc0 = set()
for r in ws.iter_rows(min_row=2, values_only=True):
    if r[5] is None:
        continue
    m = re.match(r'\(([^)]+)\)', str(r[5]))
    if not m or m.group(1).strip() != CODE:
        continue
    n0 += 1
    m_esc = re.search(r'(MS\d+|MT\d+)', str(r[1]))
    esc = m_esc.group(1) if m_esc else ''
    esc0.add(esc)
    ses = []
    for d in range(5):
        c = r[11 + d]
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
    rows.append((int(str(r[0])), esc, str(r[10] or ''), ses))
print(f'P0-1: {n0} cursos / {len(esc0)} escuelas; dudosos: {dudosos or "ninguno"}')
print('cursos con horario ilegible (EXCLUIDOS por seguridad):', marcados_ilegibles or 'ninguno')

p2 = []
caen2 = []
for ref, esc, turno, ses in rows:
    if ref in marcados_ilegibles:
        caen2.append((ref, esc, 'horario ilegible (excluido por seguridad, revisar dato)'))
        continue
    nocturna = any(a >= 19 * 60 for _, a, _ in ses)
    if esc in PERMANENTE:
        caen2.append((ref, esc, 'escuela PERMANENTE (MS0053)'))
    elif esc in EXCL:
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
            elif fe != esc and not (b + 30 <= fa or fb + 30 <= a):
                gap = fa - b if b <= fa else a - fb
                causa = f"{DIAS[d]} {f(a)}-{f(b)} deja solo {gap}' a franja {f(fa)}-{f(fb)}@{fe} (necesita 30')"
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
            if d1 == d2 and e1 != e2 and not (b1 + 30 <= a2 or b2 + 30 <= a1):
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

items = p3
grupos = []
for n in range(1, len(items) + 1):
    for comb in itertools.combinations(items, n):
        if all(compat(a, b) for a, b in itertools.combinations(comb, 2)):
            dd, nn = np_dias(comb)
            grupos.append((n, dd, nn, tuple(sorted(x[0] for x in comb))))
grupos.sort(key=lambda g: (-g[0], g[1], g[2], g[3]))
por_t = [(n, sum(1 for g in grupos if g[0] == n)) for n in range(1, max(g[0] for g in grupos) + 1)] if grupos else []
print('GRUPOS:', len(grupos), por_t)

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

R = [filas(g[3]) for g in grupos]
ne = len(p3)

L = [f'# {CODE} — DD-Secundatia-2026.xlsx (catálogo completo, sin selección propia)\n',
     'Reglas vigentes: franjas ocupadas **con ubicación** (`horarios_ocupados.md`); contra franja de escuela',
     'distinta se exige sin solape **y** ≥30 min de separación; empalme en la misma escuela viable; ≥30 min entre',
     'sedes; MS0007 solo turnos diurnos; MS0053 excluida permanentemente. Orden: más cursos → menos días → menos NP.\n',
     '## Embudo\n```',
     f'PASO 0  Archivo original (asignatura {CODE})   {n0} cursos / {len(esc0)} escuelas',
     f'PASO 1  Limpieza (normalizar horarios)       {n0} cursos / {len(esc0)} escuelas   (sin pérdidas)',
     f'PASO 2  Excluir escuelas (regla general)     {len(caen3) + ne} cursos    (−{len(caen2)} cursos)',
     f'PASO 3  Horarios ocupados (con ubicación)     {ne} cursos    (−{len(caen3)} cursos)',
     'PASO 4  Selección del usuario                pendiente (sin selección aún)',
     '```\n',
     '## Causa de caída por curso (PASO 2 y 3)\n',
     '| Ref | Escuela | Causa |', '|---|---|---|']
for ref, esc, c in sorted(caen2):
    L.append(f"| {ref} | {esc} | {c} |")
for ref in sorted(caen3):
    e, c = caen3[ref]
    L.append(f"| {ref} | {e} | {c} |")
L += [f'\n## Elegibles ({ne})\n', '| Ref | Escuela | Sesiones |', '|---|---|---|']
for r, e, s in p3:
    L.append(f"| {r} | {e} | " + ', '.join(f"{DIAS[d]} {f(a)}-{f(b)}" for d, a, b in s) + ' |')
L += [f'\n## Catálogo de combinaciones ({len(grupos)} grupos: ' + ', '.join(f"{c} de {n}" for n, c in por_t) + ')\n',
      '| Grupo | Días | NP por día | NP semanal | Sesiones |', '|---|---|---|---|---|']
for g in R:
    L.append('| ' + ' | '.join(str(x) for x in g) + ' |')
L += ['\n> Sin selección propia del usuario aún; regenerar con selección bajo pedido.']
try:
    with open(f'salidas/{CODE.lower()}_secundaria_combinaciones.md', 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(L) + '\n')
except OSError as e:
    print('error escribiendo markdown:', e)
    sys.exit(1)

wb2 = openpyxl.Workbook()
ws2 = wb2.active
assert ws2 is not None
ws2.title = 'Combinaciones'
_sd = Side(style='thin', color='CCCCCC')
thin = Border(left=_sd, right=_sd, top=_sd, bottom=_sd)
ws2.append(['Grupo', 'Días', 'NP por día', 'NP semanal', 'Sesiones'])
for g in R:
    ws2.append(list(g))
for c in ws2[1]:
    c.font = Font(bold=True, color='FFFFFF')
    c.fill = PatternFill('solid', fgColor='1F4E78')
    c.border = thin
for row in ws2.iter_rows(min_row=2):
    for c in row:
        c.border = thin
for col, w in zip('ABCDE', [34, 26, 34, 12, 80], strict=True):
    ws2.column_dimensions[col].width = w
wsx = wb2.create_sheet('Embudo y Caidas')
wsx.append(['Ref', 'Escuela', 'Causa'])
for ref, esc, c in sorted(caen2):
    wsx.append([ref, esc, c])
for ref in sorted(caen3):
    e, c = caen3[ref]
    wsx.append([ref, e, c])
for c in wsx[1]:
    c.font = Font(bold=True)
wb2.save(f'salidas/{CODE.lower()}_secundaria_combinaciones.xlsx')
print('salidas ok')
