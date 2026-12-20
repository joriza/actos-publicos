"""Regresion de las fuentes unicas de la ronda 5 DRY: horarios.sesiones_de_celda alimenta
a normalizar_dia (consolidar) y a cargar_origen (pipeline); clasificacion_base y
avisar_correcciones_ignoradas son las fuentes unicas de la clasificacion roja>cierre y del
aviso de correccion ignorada; nivel_web_de/tag_de_origen/nombre_origen_web son la fuente
unica de la convencion de nombres de los origenes (T25). Correr:
python herramientas/prueba_sesiones_celda.py
"""

import io
import os
import sys
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from correcciones import avisar_correcciones_ignoradas
from horarios import normalizar_dia, sesiones_de_celda
from origen import clasificacion_base, nivel_web_de, nombre_origen_web, tag_de_origen

# --- sesiones_de_celda: el criterio unico y sus 4 estados ---
assert sesiones_de_celda(None) == ([], "sin_dato")
assert sesiones_de_celda("   ") == ([], "sin_dato")
assert sesiones_de_celda("sin clase") == (
    [],
    "sin_digitos",
)  # texto sin digitos: legible, sin sesion
assert sesiones_de_celda("18:30-19:05") == ([(1110, 1145)], "ok")
assert sesiones_de_celda("18:30-19:05 21:00-22:30") == (
    [(1110, 1145), (1260, 1350)],
    "ok",
)
# fin anterior al inicio: hora fin < hora inicio suma +12 y cae fuera de rango razonable
assert sesiones_de_celda("19:30 A 18:05") == ([], [(1170, 1805)])
# horas iguales con minutos invertidos: a >= b, fuera de rango sin +12 (caso crudo 9026)
assert sesiones_de_celda("18:30 A 18:05") == ([], [(1110, 1085)])
# celda mixta: la sesion valida se conserva y el detalle viaja en el estado
assert sesiones_de_celda("18:30-19:05 23:30-25:00") == ([(1110, 1145)], [(1410, 1500)])
# impares: ValueError de hm_celdas, el detalle es su texto
_buenas, estado = sesiones_de_celda("18:30 y mas")
assert _buenas == [] and "impares" in estado, estado

# --- normalizar_dia reescrita sobre la fuente unica: tabla de equivalencia ---
assert normalizar_dia(None) == ""
assert normalizar_dia("   ") == ""
assert normalizar_dia("sin clase") == ""
assert normalizar_dia("18:30-19:05") == "18:30-19:05"
assert normalizar_dia("18:30-19:05 21:00-22:30") == "18:30-19:05 + 21:00-22:30"
assert normalizar_dia("19:30 A 18:05") is None
assert normalizar_dia("18:30 A 18:05") is None  # caso crudo 9026: a >= b
assert (
    normalizar_dia("18:30-19:05 23:30-25:00") is None
)  # uno solo fuera de rango: ilegible

# --- clasificacion_base: orden unico roja > cierre, vocabulario afuera ---
assert clasificacion_base(True, "CIERRE DE CURSO de fulano") == "roja"  # la roja manda
assert clasificacion_base(False, "CIERRE DE CURSO de fulano") == "cierre"
assert clasificacion_base(False, "") == ""
assert clasificacion_base(False, "Perez") == ""

# --- aviso unico de correccion ignorada: texto compartido, silencio si no hay ignorados ---
buf = io.StringIO()
with redirect_stdout(buf):
    avisar_correcciones_ignoradas(9026, [])
assert buf.getvalue() == "", "sin ignorados no debe imprimir nada"
buf = io.StringIO()
with redirect_stdout(buf):
    avisar_correcciones_ignoradas(9026, ["LUN"])
assert buf.getvalue() == (
    "aviso: correccion ref 9026 ignorada en LUN: el dia tiene "
    "sesion legible y manda la planilla (quitar la correccion si debe aplicarse)\n"
)

# --- convencion de nombres de origenes (T25): parseo y construccion con una sola tabla ---
assert nivel_web_de("entradas/DD-Secundaria-Google-2026.xlsx") == "Secundaria"
assert nivel_web_de("DD-Adultos-Google-2026.xlsx") == "Adultos"
assert nivel_web_de("entradas/DD-Secundaria-2026.xlsx") is None  # historico: no es web
assert (
    nivel_web_de("DD-Secundaria-Google-2026_simu.xlsx") is None
)  # sufijo fuera de convencion
assert nivel_web_de("consolidado.xlsx") is None
assert nombre_origen_web("Secundaria", 2026) == "DD-Secundaria-Google-2026.xlsx"
assert (
    nombre_origen_web("Adultos", "20??*") == "DD-Adultos-Google-20??*.xlsx"
)  # patron de glob
assert tag_de_origen("DD-Secundaria-2026.xlsx") == "secundaria"
assert tag_de_origen("DD-Adultos-Google-2026.xlsx") == "adultos-google"
assert tag_de_origen("DD-Secundaria-Google-2026.xlsx") == "secundaria-google"
assert tag_de_origen("DD-Secundaria-2026_simu.xlsx") == "secundaria"
assert (
    tag_de_origen("DD-Adultos-2026-ant.xlsx") == "adultos-2026-ant.xlsx"
)  # sin anio-sufijo: queda el resto crudo (valida el pipeline)
assert tag_de_origen("foo.xlsx") == "foo.xlsx"


# --- bookkeeping de cargar_origen sobre la fuente unica (ronda 5, probe del verificador) ---
def _walk(celdas):
    ses, dudosos, leg, dud, marc, cur = [], [], set(), set(), [], False
    for d, c in enumerate(celdas):
        buenas, estado = sesiones_de_celda(c)
        ses.extend((d, a, b) for a, b in buenas)
        if estado == "sin_dato":
            continue
        if estado == "ok":  # JD-J-002: legible = sesion valida
            leg.add(d)
        elif estado == "sin_digitos":
            pass  # texto sin horario: reparable, ni legible ni dudoso
        else:
            # el pipeline expande UNA ENTRADA POR RANGO MALO (forma original del 5to elemento
            # de dudosos, tupla (a,b)); el texto de ValueError viaja como una sola entrada str
            if isinstance(estado, str):
                dudosos.append(estado)
            else:
                dudosos.extend(estado)
            dud.add(d)
            marc.append(1)
            cur = True
    return ses, dudosos, leg, dud, marc, cur


assert _walk([""]) == ([], [], set(), set(), [], False)  # vacia: ni legible ni dudosa
assert _walk(["sin clase"]) == (
    [],
    [],
    set(),
    set(),
    [],
    False,
)  # JD-J-002: sin digitos = reparable, NO legible
_b, _d, _l, _dd, _m, _c = _walk(
    ["18:30-19:05 23:30-25:00"]
)  # mixta: validas + dia dudoso
assert _b == [(0, 1110, 1145)] and _dd == {0} and _c and _l == set()
assert _d == [(1410, 1500)], (
    _d
)  # una entrada por rango malo, tupla como el pipeline original
assert "impares" in _walk(["18:30 y mas"])[1][0]

print("regresion de fuentes unicas de la ronda 5 OK")
