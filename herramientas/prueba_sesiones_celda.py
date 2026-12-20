"""Regresion de la fuente unica del criterio de parseo por celda (ronda 5 DRY):
horarios.sesiones_de_celda alimenta a normalizar_dia (consolidar) y a cargar_origen
(pipeline); clasificacion_base y avisar_correcciones_ignoradas son las fuentes unicas de
la clasificacion roja>cierre y del aviso de correccion ignorada. Correr:
python herramientas/prueba_sesiones_celda.py
"""

import io
import os
import sys
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from correcciones import avisar_correcciones_ignoradas
from horarios import normalizar_dia, sesiones_de_celda
from origen import clasificacion_base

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

print("regresion de parseo por celda (ronda 5) OK")
