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
import sys

import red
from origen import buscar_fila_encabezado, codigo_escuela, col_hdr, norm_encabezado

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

# memo del JSON cargado (ver cargar/guardar); None = aun no leido
_DATOS_CACHE = None


def cargar():
    """Lee el JSON de coordenadas (crea el inicial si no existe). Un JSON corrupto o
    ilegible no corta el analisis: respaldo en la constante con aviso en pantalla.
    Memoizado por proceso (H3 ronda 3): pipeline y herramientas repiten la lectura muchas
    veces por corrida; el JSON solo cambia via guardar(), que actualiza el cache."""
    global _DATOS_CACHE
    if _DATOS_CACHE is not None:
        return _DATOS_CACHE
    if os.path.exists(ARCHIVO_COORDS):
        try:
            with open(ARCHIVO_COORDS, encoding='utf-8') as fh:
                datos = json.load(fh)
        except (OSError, ValueError) as e:
            print(f'aviso: {ARCHIVO_COORDS} no se pudo leer ({e}); se usa el domicilio de respaldo y escuelas sin coords')
            datos = {'escuelas': {}}
    else:
        datos = {'domicilio': {'lat': DOMICILIO_RESPALDO[0], 'lng': DOMICILIO_RESPALDO[1], 'nombre': 'Domicilio docente'}, 'escuelas': {}}
    _DATOS_CACHE = datos
    return datos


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
    global _DATOS_CACHE
    os.makedirs(os.path.dirname(ARCHIVO_COORDS), exist_ok=True)
    with open(ARCHIVO_COORDS, 'w', encoding='utf-8') as fh:
        json.dump(datos, fh, ensure_ascii=False, indent=1, sort_keys=True)
    _DATOS_CACHE = datos   # el cache queda sincronizado con lo persistido (misma identidad)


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
    Devuelve '' si la escuela no tiene coordenadas (el pipeline avisa aparte).
    Memoizada por escuela con identidad de datos (ronda 4 E4, mismo criterio que
    banda_efectiva/zona_ancla): el pipeline la invoca varias veces por escuela y el
    haversine no cambia dentro de una corrida."""
    datos = datos or cargar()
    hit = _TRASLADO_CACHE.get(esc)
    if hit is not None and hit[0] is datos:
        return hit[1]
    c = datos['escuelas'].get(esc)
    if not c:
        res = ''
    else:
        lat0, lng0 = domicilio(datos)
        km = haversine_km(lat0, lng0, c['lat'], c['lng'])
        res = f"{traslado_min(km)}' ({km:.1f} km)"
    _TRASLADO_CACHE[esc] = (datos, res)
    return res


_TRASLADO_CACHE = {}


# --- Piloto de ponderacion de escuelas (reglas.md PILOTO 2026-12-18, fuente unica DRY) ---

# cortes de banda base por distancia haversine al domicilio (km): VERDE <3, AMBAR 3-5,
# ROJO 5-7, ROJO+ >7 (reglas piloto §2). Ajustar los cortes es barato (reglas §2).
CORTES_BANDA = ((3.0, 'VERDE'), (5.0, 'AMBAR'), (7.0, 'ROJO'))   # por encima del ultimo corte: 'ROJO+'

# radio UNICO de zona de ancla en metros; NO depende de la situacion de revista
# (decision 2026-12-18, reglas piloto §3). Valor global ajustable.
RADIO_ANCLA_M = 1550.0

# --- Traslado minimo exigido entre escuelas (ronda 4 E1, unico lugar del proyecto) ---
# Datos de geografia de escuelas: viven aqui junto a banda/zona, no en el pipeline.
#Decisiones usuario: mismo edificio (2026-12-17 y previas), cercanias <5 cuadras (2026-12-14,
# MT0004-MS0001 ELIMINADO 2026-12-18, medicion real 2.824 m ~17').

# escuelas que funcionan en el mismo edificio: traslado 0 entre cualquiera de sus miembros (empalme
# viable, igual que sesiones de la misma sede). Grupo por linea.
MISMO_EDIFICIO = [
    frozenset({'DM0459', 'DM0465', 'MS0005'}),   # Rawson 4541, Parque San Martin
    frozenset({'MS0001', 'DM0456'}),             # Maestro Gonzalez N.7, Merlo
    frozenset({'DM0466', 'MS0016'}),             # Rosas e/ Jujuy, Merlo
    frozenset({'DM0461', 'MS0007'}),             # Curupayti 714, Merlo (usuario 2026-12-17)
]

# pares de escuelas realmente cercanas (menos de 5 cuadras, a pie menos de 10 min): entre ellas el
# traslado minimo baja de 30' a 10'. La cercania se extiende automaticamente a los hermanos de
# edificio (expansion de abajo) y todo par ausente sigue con 30'.
CERCANIAS = {
    frozenset({'MS0075', 'MS0006'}),
    frozenset({'DM0456', 'MS0025'}),
    frozenset({'MS0013', 'MS0005'}),
    frozenset({'MT0004', 'MS0005'}),   # MT0004 aun sin ofertas ni franjas; queda situada para el futuro
    frozenset({'MS0046', 'MS0048'}),
    frozenset({'MS0045', 'MS0048'}),
}

# expansion: cada escuela se mapea al identificador de su grupo de mismo edificio (o a si misma),
# y los pares cercanos se reescriben sobre esos identificadores. Asi la cercania a un miembro vale
# para todo el edificio y gap_min resuelve traslado 0 dentro del grupo con una sola consulta.
_GRUPO_DE = {}
for _g in MISMO_EDIFICIO:
    for _e in _g:
        _GRUPO_DE[_e] = _g
CERCANIAS = {frozenset(_GRUPO_DE.get(e, e) for e in par) for par in CERCANIAS}


def grupo_de(esc):
    """Identificador del grupo de mismo edificio de 'esc' (o la propia escuela si no tiene grupo)."""
    return _GRUPO_DE.get(esc, esc)


def gap_min(e1, e2):
    """Traslado minimo exigido entre dos escuelas distintas: 0 si comparten edificio,
    10' si son cercanas (o son hermanos de edificio de un par cercano), 30' general.
    Unica implementacion (ronda 4 E1): antes en pipeline_asignatura.py; la consumen el filtro
    de factibilidad (compat/P3), la via ancla y el conteo de empalmes."""
    g1, g2 = grupo_de(e1), grupo_de(e2)
    if g1 == g2:
        return 0
    return 10 if frozenset((g1, g2)) in CERCANIAS else 30


def banda_base(km):
    """Banda base: solo distancia al domicilio (km haversine), inmutable y auditable."""
    for corte, nombre in CORTES_BANDA:
        if km < corte:
            return nombre
    return 'ROJO+'


def banda_efectiva(esc, datos=None):
    """Banda efectiva de la escuela (reglas piloto §2): campo opcional 'banda_efectiva' por
    escuela en el JSON (accesibilidad combinada con base, dato del usuario). Sin campo,
    efectiva = base. Sin coordenadas devuelve None (sin banda; entra sin exclusion).
    Memoizada por escuela (H3 ronda 3): el haversine contra el domicilio no cambia dentro de
    una corrida; el cache se valida por identidad del dict de datos (si cambia el JSON,
    cambia la identidad y se recalcula)."""
    datos = datos or cargar()
    hit = _BANDA_CACHE.get(esc)
    if hit is not None and hit[0] is datos:
        return hit[1]
    c = datos['escuelas'].get(esc)
    if not c:
        res = None
    else:
        lat0, lng0 = domicilio(datos)
        km = haversine_km(lat0, lng0, c['lat'], c['lng'])
        res = c.get('banda_efectiva', banda_base(km))
    _BANDA_CACHE[esc] = (datos, res)
    return res


_BANDA_CACHE = {}
_ZONA_CACHE = {}


def zona_ancla(esc, anclas, datos=None, radio_m=RADIO_ANCLA_M):
    """Anclas dentro de la zona de 'esc': las que quedan a <= radio_m (default 1550 m).
    Devuelve [(ancla, metros)] ordenado por distancia; [] si 'esc' no tiene coordenadas.
    Memoizada por (escuela, anclas, radio) con identidad de datos (H3 ronda 3): las distancias
    a cada ancla se repiten por curso; solo dependen de las coordenadas, no de las sesiones."""
    datos = datos or cargar()
    clave = (esc, tuple(sorted(anclas)), radio_m)
    hit = _ZONA_CACHE.get(clave)
    if hit is not None and hit[0] is datos:
        return hit[1]
    c = datos['escuelas'].get(esc)
    if not c:
        res = []
    else:
        res = []
        for a in anclas:
            ca = datos['escuelas'].get(a)
            if not ca:
                continue
            m = haversine_km(c['lat'], c['lng'], ca['lat'], ca['lng']) * 1000
            if m <= radio_m:
                res.append((a, round(m)))
        res = sorted(res, key=lambda t: t[1])
    _ZONA_CACHE[clave] = (datos, res)
    return res


def resolver_enlace(url):
    """Sigue la redireccion de un enlace corto de maps y extrae lat/lng. None si falla."""
    # curl via red.curl: helper unico compartido con actualizar_origenes_web (ronda 4 E4)
    # -sL (en red.curl) sigue la redireccion de goo.gl; -w %{url_effective} devuelve la URL final con @lat,lng
    try:
        r = red.curl(['-o', os.devnull, '-w', '%{url_effective}', url], max_time=20, timeout=30)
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
    fila_header = buscar_fila_encabezado(ws)
    if fila_header is None:
        sys.exit(f'{archivo}: no encontre la fila de encabezado Referencia/Ref')
    hdr_vals = [c.value for c in ws[fila_header]]
    col_esc = col_hdr(hdr_vals, ('escuela',))   # mapeo de encabezados unico en origen.col_hdr (ronda 4 E4)
    col_map = next((j for j, v in enumerate(hdr_vals) if 'maps' in norm_encabezado(v)), None)   # substring como antes, ahora con acentos normalizados
    if col_esc is None or col_map is None:
        sys.exit(f'{archivo}: encabezado sin Escuela o sin Ubicación en Maps')
    sal = {}
    for r in ws.iter_rows(min_row=fila_header + 1, values_only=True):
        esc = codigo_escuela(r[col_esc])   # fuente unica del patron MS/MT/DM (H11 ronda 3)
        enlace = str(r[col_map] or '').strip()
        if esc and enlace.startswith('http'):
            sal.setdefault(esc, enlace)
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
        # escuelas de los ELEGIBLES actuales: una sola implementacion en pipeline_asignatura
        # (H4 ronda 3: el import ya es seguro — sin argv ni efectos al importar — y la lectura
        # de vivos vive junto al modulo que los ESCRIBE, no duplicada aca)
        from pipeline_asignatura import elegibles_de_vivos

        eleg = elegibles_de_vivos(codigos)
        falta = sorted(e for e in eleg if e not in datos['escuelas'])
        print(f'escuelas de elegibles ({"/".join(codigos)}) sin coordenadas:', ', '.join(falta) or 'ninguna')
    return 0


if __name__ == '__main__':
    sys.exit(principal(sys.argv[1:]))
