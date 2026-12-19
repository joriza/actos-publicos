"""Coordenadas de escuelas y domicilio: fuente UNICA (principio DRY).

Guarda lat/lng en entradas/escuelas_coords.json; pipeline y cualquier otra
herramienta leen de ahi. Los enlaces 'Ubicación en Maps' de la planilla web
(goo.gl) se resuelven UNA sola vez y quedan en el JSON; lo que no se pueda
resolver automaticamente lo aporta el usuario a mano (editar el JSON).

Uso:
  python -X utf8 herramientas/coords.py entradas/DD-Secundaria-Google-2026.xlsx [otro.xlsx ...]
  -> resuelve los enlaces faltantes de las escuelas de esos origenes y guarda.
  python -X utf8 herramientas/coords.py --verificar C3Z,NTI,IAF entradas/DD-Secundaria-Google-2026.xlsx entradas/DD-Adultos-Google-2026.xlsx
  -> ademas lista escuelas de elegibles SIN coords (para pedirlas al usuario).

Domicilio del docente (dato aportado por el usuario 2026-12-17).
"""
import json
import math
import os
import re
import subprocess
import sys

ARCHIVO_COORDS = os.path.join('entradas', 'escuelas_coords.json')

# domicilio de respaldo (dato aportado por el usuario 2026-12-17); la FUENTE es el campo
# 'domicilio' del JSON (ver domicilio()): si el usuario cambia de domicilio editando el JSON,
# el calculo lo sigue sin tocar codigo. Se usa solo si el JSON no trae el campo o es invalido.
DOMICILIO_RESPALDO = (-34.7034304, -58.7184234)

# supuesto de traslado (calibrable): velocidad media + demora base + recargo de trafico urbano
KM_POR_HORA = 40.0
MIN_BASE = 3.0
RECARGO_TRAFICO = 2.0   # usuario 2026-12-17: tiempos reales bajo trafico urbano = doble del nominal

UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}


def cargar():
    """Lee el JSON de coordenadas (crea el inicial si no existe). Un JSON corrupto o
    ilegible no corta el analisis: respaldo en la constante con aviso en pantalla."""
    if os.path.exists(ARCHIVO_COORDS):
        try:
            with open(ARCHIVO_COORDS, encoding='utf-8') as fh:
                return json.load(fh)
        except (OSError, ValueError) as e:
            print(f'aviso: {ARCHIVO_COORDS} no se pudo leer ({e}); se usa el domicilio de respaldo y escuelas sin coords')
            return {'escuelas': {}}
    return {'domicilio': {'lat': DOMICILIO_RESPALDO[0], 'lng': DOMICILIO_RESPALDO[1], 'nombre': 'Domicilio docente'}, 'escuelas': {}}


def domicilio(datos=None):
    """Domicilio del docente como (lat, lng). Fuente: campo 'domicilio' del JSON (editable
    por el usuario sin tocar codigo); respaldo en la constante si falta o es invalido."""
    datos = datos or cargar()
    dom = datos.get('domicilio') or {}
    try:
        return (float(dom['lat']), float(dom['lng']))
    except (KeyError, TypeError, ValueError):
        return DOMICILIO_RESPALDO


def guardar(datos):
    os.makedirs(os.path.dirname(ARCHIVO_COORDS), exist_ok=True)
    with open(ARCHIVO_COORDS, 'w', encoding='utf-8') as fh:
        json.dump(datos, fh, ensure_ascii=False, indent=1, sort_keys=True)


def haversine_km(lat1, lng1, lat2, lng2):
    """Distancia en linea recta entre dos puntos (km)."""
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def traslado_min(km):
    """Estimacion de minutos: nominal por velocidad + demora base, con recargo de trafico urbano."""
    return round((km / KM_POR_HORA * 60 + MIN_BASE) * RECARGO_TRAFICO)


def traslado_txt(esc, datos=None):
    """Texto para la columna Traslado del vivo: \"12' (8.3 km)\" desde el domicilio.
    Devuelve '' si la escuela no tiene coordenadas (el pipeline avisa aparte)."""
    datos = datos or cargar()
    c = datos['escuelas'].get(esc)
    if not c:
        return ''
    lat0, lng0 = domicilio(datos)
    km = haversine_km(lat0, lng0, c['lat'], c['lng'])
    return f"{traslado_min(km)}' ({km:.1f} km)"


# --- Piloto de ponderacion de escuelas (reglas.md PILOTO 2026-12-18, fuente unica DRY) ---

# cortes de banda base por distancia haversine al domicilio (km): VERDE <3, AMBAR 3-5,
# ROJO 5-7, ROJO+ >7 (reglas piloto §2). Ajustar los cortes es barato (reglas §2).
CORTES_BANDA = ((3.0, 'VERDE'), (5.0, 'AMBAR'), (7.0, 'ROJO'))   # por encima del ultimo corte: 'ROJO+'

# radio UNICO de zona de ancla en metros; NO depende de la situacion de revista
# (decision 2026-12-18, reglas piloto §3). Valor global ajustable.
RADIO_ANCLA_M = 1550.0


def banda_base(km):
    """Banda base: solo distancia al domicilio (km haversine), inmutable y auditable."""
    for corte, nombre in CORTES_BANDA:
        if km < corte:
            return nombre
    return 'ROJO+'


def banda_efectiva(esc, datos=None):
    """Banda efectiva de la escuela (reglas piloto §2): campo opcional 'banda_efectiva' por
    escuela en el JSON (accesibilidad combinada con base, dato del usuario). Sin campo,
    efectiva = base. Sin coordenadas devuelve None (sin banda; entra sin exclusion)."""
    datos = datos or cargar()
    c = datos['escuelas'].get(esc)
    if not c:
        return None
    lat0, lng0 = domicilio(datos)
    km = haversine_km(lat0, lng0, c['lat'], c['lng'])
    return c.get('banda_efectiva', banda_base(km))


def zona_ancla(esc, anclas, datos=None, radio_m=RADIO_ANCLA_M):
    """Anclas dentro de la zona de 'esc': las que quedan a <= radio_m (default 1550 m).
    Devuelve [(ancla, metros)] ordenado por distancia; [] si 'esc' no tiene coordenadas."""
    datos = datos or cargar()
    c = datos['escuelas'].get(esc)
    if not c:
        return []
    res = []
    for a in anclas:
        ca = datos['escuelas'].get(a)
        if not ca:
            continue
        m = haversine_km(c['lat'], c['lng'], ca['lat'], ca['lng']) * 1000
        if m <= radio_m:
            res.append((a, round(m)))
    return sorted(res, key=lambda t: t[1])


def resolver_enlace(url):
    """Sigue la redireccion de un enlace corto de maps y extrae lat/lng. None si falla."""
    # mismo patron de red que actualizar_origenes_web.py: curl via subprocess (aprobado por linter)
    # -sL sigue la redireccion de goo.gl; -w %\{url_effective\} devuelve la URL final con @lat,lng
    try:
        r = subprocess.run(['curl', '-sL', '--max-time', '20', '-o', os.devnull,
                            '-w', '%{url_effective}', url],
                           capture_output=True, text=True, timeout=30)
        final = (r.stdout or '').strip()
        if r.returncode != 0:
            print(f'  aviso: no pude resolver {url}: curl rc={r.returncode}')
            return None
    except Exception as e:                     # red sin disponibilidad: no es error de dato
        print(f'  aviso: no pude resolver {url}: {e}')
        return None
    m = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', final)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.search(r'!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)', final)
    if m:
        return float(m.group(1)), float(m.group(2))
    return None


def escuelas_del_origen(archivo):
    """Mapa codigo_escuela -> enlace maps del origen (por nombre de encabezado)."""
    import openpyxl
    wb = openpyxl.load_workbook(archivo)
    ws = wb.worksheets[0]
    assert ws is not None
    fila_header = None
    for i, row in enumerate(ws.iter_rows(max_row=20, values_only=True), start=1):
        if row[0] is not None and str(row[0]).strip().lower().startswith('referencia'):
            fila_header = i
            break
    if fila_header is None:
        sys.exit(f'{archivo}: no encontre la fila de encabezado Referencia')
    hdr = ws[fila_header]
    assert hdr is not None
    col_esc = next((c.column - 1 for c in hdr if c.value is not None and str(c.value).strip().lower().startswith('escuela')), None)
    col_map = next((c.column - 1 for c in hdr if c.value is not None and 'maps' in str(c.value).lower()), None)
    if col_esc is None or col_map is None:
        sys.exit(f'{archivo}: encabezado sin Escuela o sin Ubicación en Maps')
    sal = {}
    for r in ws.iter_rows(min_row=fila_header + 1, values_only=True):
        m = re.search(r'(MS\d+|MT\d+|DM\d+)', str(r[col_esc] or ''))
        enlace = str(r[col_map] or '').strip()
        if m and enlace.startswith('http'):
            sal.setdefault(m.group(1), enlace)
    return sal


def principal(argv):
    verificar = '--verificar' in argv
    archivos = [a for a in argv if a.endswith('.xlsx')]
    codigos = []
    if verificar:
        pos = argv.index('--verificar') + 1
        while pos < len(argv) and not argv[pos].endswith('.xlsx'):
            codigos.extend(argv[pos].split(','))
            pos += 1
    if not archivos:
        print('uso: coords.py [--verificar COD1,COD2] origen1.xlsx [origen2.xlsx ...]')
        return 1

    datos = cargar()
    esc_map = {}
    for a in archivos:
        esc_map.update(escuelas_del_origen(a))
    nuevas, fallas = 0, []
    for esc, enlace in sorted(esc_map.items()):
        if esc in datos['escuelas']:
            continue
        res = resolver_enlace(enlace)
        if res:
            datos['escuelas'][esc] = {'lat': res[0], 'lng': res[1], 'fuente': enlace, 'modo': 'auto'}
            nuevas += 1
            print(f'  {esc}: {res[0]}, {res[1]}')
        else:
            fallas.append(esc)
    guardar(datos)
    print(f'coordenadas: {nuevas} nuevas, {len(datos["escuelas"])} total en {ARCHIVO_COORDS}')
    if fallas:
        print('sin enlace resoluble (quedan pendientes):', ', '.join(fallas))

    if verificar and codigos:
        # escuelas de los ELEGIBLES actuales: leo los vivos ya generados (bloque de cursos, col C)
        # sin importar el pipeline (su validacion de argv al importar rompe con otros args)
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
        falta = sorted(e for e in eleg if e not in datos['escuelas'])
        print(f'escuelas de elegibles ({"/".join(codigos)}) sin coordenadas:', ', '.join(falta) or 'ninguna')
    return 0


if __name__ == '__main__':
    sys.exit(principal(sys.argv[1:]))
