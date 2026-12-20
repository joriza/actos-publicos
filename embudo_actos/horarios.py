"""Parser de horarios v3 y franjas por dia (dominio puro).

Regla v3 (issue «reglas v3», apd-scrap docs/RELACION_ACTOSPUBLICOS.md L12;
referencia: commit 2a8a337):
1. Minutos opcionales en cada lado del rango ('20 A 20:50' -> 20:00-20:50).
2. Hora compacta de 4 digitos se normaliza antes de parsear ('0940' -> 09:40).
3. Ilegibles genuinos: invertido, hora invalida, rango sin conector.

Convencion: minutos desde medianoche, franja (inicio, fin) con fin > inicio.
"""

import re

# separacion minima entre escuelas distintas (regla v2, L8)
GAP_MIN = 30
DIAS = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado"]

# rango con minutos opcionales en cada lado (v3.1): separador hora [:._],
# conector a/A/-/al
RANGO = re.compile(
    r"(\d{1,2})(?:\s*[:.h_]\s*(\d{1,2}))?\s*(?:a|A|-|al)\s*"
    r"(\d{1,2})(?:\s*[:.h_]\s*(\d{1,2}))?",
    re.IGNORECASE,
)
# rango solo horas sin minutos: RANGO no lo matchea con fullmatch cuando hay
# caracteres restantes; se usa para '20 a 22' limpio (v2 ya lo tenia)
RANGO_Horas = re.compile(r"(\d{1,2})\s*(?:a|A|-|al)\s*(\d{1,2})", re.IGNORECASE)


def parse_rango(txt):
    """Lista de (inicio_min, fin_min) del dia, [] si vacio, None si ilegible."""
    if not txt or not txt.strip():
        return []
    t = txt.replace("Hs", " ").replace("HS", " ").replace("hs", " ")
    # v3.2: hora compacta de 4 digitos sin separador ('0940' -> '09:40')
    t = re.sub(r"\b(\d{2})(\d{2})\b", r"\1:\2", t)
    franjas = []
    for parte in re.split(r"[;,/]| y ", t):
        parte = parte.strip()
        if not parte:
            continue
        m = RANGO.search(parte)
        if not m:
            m = RANGO_Horas.fullmatch(parte)
            if not m:
                return None  # ilegible (ej. rango sin conector)
            h1, h2 = int(m.group(1)), int(m.group(2))
            m1, m2 = 0, 0
        else:
            # v3.1: minutos opcionales en cada lado
            h1 = int(m.group(1))
            m1 = int(m.group(2)) if m.group(2) else 0
            h2 = int(m.group(3))
            m2 = int(m.group(4)) if m.group(4) else 0
        if h1 > 23 or h2 > 23 or m1 > 59 or m2 > 59:
            return None  # hora invalida (ej. 45:00)
        ini, fin = h1 * 60 + m1, h2 * 60 + m2
        if fin <= ini:
            return None  # invertido (ej. 17:10 a 16:10)
        franjas.append((ini, fin))
    return franjas or None


def franjas_oferta(row):
    """Franjas por dia {dia: [(ini, fin), ...]} o None si alguna ilegible.

    row: mapeo dia (minuscula, sin acentos) -> texto de horario.
    Dias sin texto no aportan franja; oferta sin franjas = None.
    """
    dias = {}
    for d in DIAS:
        val = row.get(d) if hasattr(row, "get") else getattr(row, d, None)
        if val and val.strip():
            p = parse_rango(val)
            if p is None:
                return None
            if p:
                dias[d] = p
    return dias if dias else None
