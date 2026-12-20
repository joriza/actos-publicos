"""Parseo de horarios: FUENTE UNICA compartida por consolidar.py y pipeline_asignatura.py.

Decision usuario 2026-12-15: las reglas de parseo no se duplican (DRY). Cualquier formato
nuevo de celda se agrega SOLO aqui; el consolidado y el pipeline nunca divergen.
Los rangos van en minutos desde 00:00 (ej. 18:30 -> 1110).
"""

import os
import re
from pathlib import Path

DIAS_COD = [
    "LUN",
    "MAR",
    "MIE",
    "JUE",
    "VIE",
    "SAB",
]  # unica tabla de dias del proyecto
DIAS_FR = {d: i for i, d in enumerate(DIAS_COD)}  # LUN=0..SAB=5


def es_color_rojo(rgb):
    """True si un color ARGB/RGB de openpyxl es un tono de rojo (FF0000, C00000, 9C0006, ...).
    Toma los ultimos 6 hex (sin canal alpha) y exige R alto con G y B bajos: cubre los rojos
    de tema de Excel que el viejo substring 'FF0000' no detectaba. Compartido por el pipeline
    y el consolidado (DRY)."""
    if not isinstance(rgb, str):
        return False
    s = rgb.upper().strip()
    if not re.fullmatch(r"[0-9A-F]{8}|[0-9A-F]{6}", s):
        return False
    if len(s) == 8:
        s = s[2:]  # ARGB: alpha primero
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    return r >= 0x80 and g <= 0x33 and b <= 0x33


def leer_franjas_ocupadas(ruta=None):
    """Lee la tabla de horarios_ocupados.md (| Dia | Horario | Escuela |).
    FUENTE UNICA de las franjas ocupadas (decision usuario 2026-12-15).
    Devuelve (dict dia->[(inicio, fin, escuela)], n_filas); dias LUN=0..SAB=5, minutos."""
    ruta = ruta or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "horarios_ocupados.md"
    )
    fr = {}
    n = 0
    descartadas = []
    try:
        texto = Path(ruta).read_text(encoding="utf-8")
    except FileNotFoundError as e:
        raise FileNotFoundError(
            f"fuente unica de franjas ocupadas no encontrada: {ruta}"
        ) from e
    for linea in texto.splitlines():
        m = re.match(
            r"^\|\s*(LUN|MAR|MIE|JUE|VIE|SAB)\s*\|\s*(\d{1,2}):(\d{2})\s*[–-]\s*(\d{1,2}):(\d{2})\s*\|\s*([A-Z]{2}\d{4})\s*\|",
            linea,
        )
        if not m:
            # una fila de la tabla con pinta de dato que no matchea el formato estricto no se
            # descarta en silencio: se avisa (el franja faltante cambiaria el analisis)
            if linea.strip().startswith("|"):
                celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
                tok = (
                    celdas[0].split()[0].upper().rstrip(":")
                    if celdas and celdas[0].split()
                    else ""
                )
                if tok in DIAS_FR and not all(
                    set(c) <= set("-: ") for c in celdas if c
                ):
                    descartadas.append(linea.strip())
            continue
        d = DIAS_FR[m.group(1)]
        h1, m1, h2, m2 = map(int, m.groups()[1:5])
        fr.setdefault(d, []).append((h1 * 60 + m1, h2 * 60 + m2, m.group(6)))
        n += 1
    if descartadas:
        print(
            f"aviso: {len(descartadas)} fila(s) de horarios_ocupados.md NO se pudieron parsear "
            f"y quedaron DESCARTADAS (revisar su formato, un franja faltante cambia el analisis):"
        )
        for linea in descartadas:
            print(f"  {linea}")
    if n == 0:
        raise ValueError(f"horarios_ocupados.md sin filas parseables: {ruta}")
    return fr, n, ruta


def solapan(a1, b1, a2, b2):
    """True si dos franjas [a1,b1) y [a2,b2) se solapan en minutos. Unica implementacion
    (ronda 4 E1): antes repetida en pipeline.compat, P3, rehabilita_via_ancla y n_empalmes.
    Dos franjas que se tocan borde a borde NO se solapan."""
    return a1 < b2 and a2 < b1


def hueco(a1, b1, a2, b2):
    """Minutos de tiempo muerto entre dos franjas que NO se solapan, en cualquier orden
    (ronda 4 E1, unica implementacion; antes 'g = fa - b if b <= fa else a - fb' repetido).
    Si se solapan el valor no esta definido (el llamador debe filtrarlo con solapan)."""
    return a2 - b1 if b1 <= a2 else a1 - b2


def f(m):
    """Minutos -> 'H:MM' (ej. 1110 -> '18:30')."""
    return f"{m // 60}:{m % 60:02d}"


def hm_celdas(s):
    """Extrae TODAS las sesiones de una celda de horario.
    Modelo del dato (regla del dominio confirmada por el usuario): los horarios vienen SIEMPRE
    en pares inicio/fin, a veces 4 valores (dos sesiones en la misma celda, ej. 9033); el
    separador depende del operador que cargo el dato ('a', '-', espacio, nada).
    Devuelve [(inicio, fin)] en minutos. 0 tokens = dia sin clase. Impares = dato ilegible."""
    s = str(s).lower()
    s = re.sub(r"hs\.?|\bha\b|\bde\b", " ", s)  # ruido tipico
    s = re.sub(
        r"(\d)\s*[.,;]\s*(\d)", r"\1:\2", s
    )  # coma/punto/punto y coma decimal -> ':'
    s = re.sub(
        r"(\d)\s*-\s*(\d)", r"\1:\2", s
    )  # guion como separador h:m ('12-30' -> '12:30');
    # un rango real '19:50-21:00' ya trae ':' en ambos
    # lados y queda igual tras el tokenizado
    s = re.sub(r":\s+(\d)", r":\1", s)  # '17: 00' -> '17:00' (espacio suelto)
    s = s.rstrip().rstrip(":")  # '16:' -> '16' (minutos asumidos 00)
    toks = re.findall(r"\d{1,2}:\d{2}|\d{3,4}|\d{1,2}", s)
    if not toks:
        return []
    if len(toks) % 2 != 0:
        raise ValueError(f"horarios impares (deben venir en pares): {toks} en {s!r}")
    try:
        vals = []
        for x in toks:
            if ":" in x:
                h, mm = x.split(":")
                vals.append((int(h), int(mm)))
            elif len(x) >= 3:
                vals.append((int(x[:-2]), int(x[-2:])))
            else:
                vals.append((int(x), 0))
    except ValueError as e:
        raise ValueError(f"token de horario no numerico: {toks} en {s!r}") from e
    sesiones = []
    for i in range(0, len(vals), 2):
        (h1, m1), (h2, m2) = vals[i], vals[i + 1]
        if h2 < h1:
            h2 += 12
        sesiones.append((h1 * 60 + m1, h2 * 60 + m2))
    return sesiones


def tiene_digitos(c):
    """True si la celda cruda trae algun digito (guard previo al parseo de horario)."""
    return bool(re.search(r"\d", str(c)))


def rango_valido(a, b):
    """Sesion dentro del rango razonable (REGLA DE DOMINIO, unica fuente del proyecto):
    inicio antes del fin, entre las 05:00 (300) y las 23:20 (1400), duracion <= 5 hs (300')."""
    return not (a >= b or a < 300 or b > 1400 or b - a > 300)


def sesiones_de_celda(c):
    """Celda cruda de dia -> (sesiones, estado). FUENTE UNICA del criterio de parseo por
    celda (ronda 5 DRY): tiene_digitos -> hm_celdas -> rango_valido; antes el pipeline
    (cargar_origen) y normalizar_dia secuenciaban el mismo criterio cada uno a su manera.
    sesiones: [(inicio, fin)] parseadas VALIDAS; las fuera de rango razonable se excluyen
    de aqui y viajan en el estado. estado: 'sin_dato' (celda vacia o en blanco),
    'sin_digitos' (texto sin horario), 'ok' (todo parseado y en rango) o el DETALLE del
    problema (lista de (a,b) fuera de rango o el texto del ValueError de hm_celdas)."""
    if c is None or not str(c).strip():
        return [], "sin_dato"
    if not tiene_digitos(c):
        return [], "sin_digitos"
    try:
        rangos = hm_celdas(c)
    except ValueError as e:
        return [], str(e)
    buenas = [(a, b) for a, b in rangos if rango_valido(a, b)]
    malas = [(a, b) for a, b in rangos if not rango_valido(a, b)]
    return buenas, (malas if malas else "ok")


def normalizar_dia(c):
    """Una celda cruda -> '18:30-19:05' / '18:30-19:05 + 20:00-20:40' / '' o None si ilegible.
    Consume la fuente unica sesiones_de_celda (ronda 5): el criterio vive una sola vez."""
    buenas, estado = sesiones_de_celda(c)
    if estado not in ("sin_dato", "sin_digitos", "ok"):
        return None  # dato ilegible (fuera de rango razonable o impares)
    return " + ".join(f"{f(a)}-{f(b)}" for a, b in buenas)
