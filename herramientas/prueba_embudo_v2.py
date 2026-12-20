"""Tests del embudo APD v2 en embudo_actos (issue «reglas v3», spec S4).

Reglas: filtro de autorizadas previo; estado Publicada; solape excluyente SIEMPRE
(misma escuela incluida); misma escuela sin traslado; escuelas distintas gap >= 30;
conflicto/traslado solo entre cursos del MISMO dia. Causas multi por oferta.
Correr: python herramientas/prueba_embudo_v2.py
"""

import sys

sys.path.insert(0, ".")

from embudo_actos.embudo import correr
from embudo_actos.modelo import Oferta

MIN = 60


def oferta(ige, esc, escuela, materia="MA", **franjas_por_dia):
    franjas = (
        None
        if any(v is None for v in franjas_por_dia.values())
        else {d: [tuple(v) for v in vs] for d, vs in franjas_por_dia.items()}
    )
    return Oferta(
        ige=ige, materia=materia, escuela=escuela, franjas=franjas, estado=esc
    )


fallas = []


def chequear(nombre, cond, detalle=""):
    if not cond:
        fallas.append(f"{nombre}: {detalle}")


A = "MA"  # autorizada
B = "XX"  # no autorizada

# 1. oferta sola autorizada y legible: elegible
e, c = correr([oferta(1, "Publicada", "E1", lunes=[[8 * MIN, 9 * MIN]])], {A})
chequear("sola", [o.ige for o in e] == [1] and c == {}, f"e={e} c={c}")

# 2. solape MISMA escuela: excluyente siempre (S4)
e, c = correr(
    [
        oferta(1, "Publicada", "E1", lunes=[[8 * MIN, 10 * MIN]]),
        oferta(2, "Publicada", "E1", lunes=[[9 * MIN, 11 * MIN]]),
    ],
    {A},
)
chequear(
    "solape misma escuela",
    [o.ige for o in e] == [1] and c.get(2) == {"CAUSA_SOLAPE_MISMA_ESCUELA"},
    f"e={[o.ige for o in e]} c={c}",
)

# 3. solape escuelas DISTINTAS: excluyente
e, c = correr(
    [
        oferta(1, "Publicada", "E1", lunes=[[8 * MIN, 10 * MIN]]),
        oferta(2, "Publicada", "E2", lunes=[[9 * MIN, 11 * MIN]]),
    ],
    {A},
)
chequear(
    "solape distinta escuela",
    [o.ige for o in e] == [1] and c.get(2) == {"CAUSA_SOLAPE_DISTINTA"},
    f"e={[o.ige for o in e]} c={c}",
)

# 4. gap < 30 escuelas distintas: traslado
e, c = correr(
    [
        oferta(1, "Publicada", "E1", lunes=[[8 * MIN, 10 * MIN]]),
        oferta(2, "Publicada", "E2", lunes=[[10 * MIN + 15, 12 * MIN]]),
    ],
    {A},
)
chequear(
    "traslado < 30",
    [o.ige for o in e] == [1] and c.get(2) == {"CAUSA_TRASLADO_MENOR_30"},
    f"e={[o.ige for o in e]} c={c}",
)

# 5. gap >= 30 escuelas distintas: viable
e, c = correr(
    [
        oferta(1, "Publicada", "E1", lunes=[[8 * MIN, 10 * MIN]]),
        oferta(2, "Publicada", "E2", lunes=[[10 * MIN + 30, 12 * MIN]]),
    ],
    {A},
)
chequear(
    "gap 30 viable",
    [o.ige for o in e] == [1, 2] and c == {},
    f"e={[o.ige for o in e]} c={c}",
)

# 6. misma escuela, gap corto: sin traslado, viable
e, c = correr(
    [
        oferta(1, "Publicada", "E1", lunes=[[8 * MIN, 10 * MIN]]),
        oferta(2, "Publicada", "E1", lunes=[[10 * MIN + 5, 12 * MIN]]),
    ],
    {A},
)
chequear(
    "misma escuela sin traslado",
    [o.ige for o in e] == [1, 2] and c == {},
    f"e={[o.ige for o in e]} c={c}",
)

# 7. dias distintos: nunca conflictan
e, c = correr(
    [
        oferta(1, "Publicada", "E1", lunes=[[8 * MIN, 10 * MIN]]),
        oferta(2, "Publicada", "E2", martes=[[8 * MIN, 10 * MIN]]),
    ],
    {A},
)
chequear(
    "dias distintos",
    [o.ige for o in e] == [1, 2] and c == {},
    f"e={[o.ige for o in e]} c={c}",
)

# 8. ilegible: CAUSA_ILEGIBLE
e, c = correr(
    [
        oferta(1, "Publicada", "E1", lunes=[[8 * MIN, 10 * MIN]]),
        oferta(2, "Publicada", "E2", lunes=None),
    ],
    {A},
)
chequear(
    "ilegible",
    [o.ige for o in e] == [1] and c.get(2) == {"CAUSA_ILEGIBLE"},
    f"e={[o.ige for o in e]} c={c}",
)

# 9. no autorizada: no entra NI compite (no genera causas a otras)
e, c = correr(
    [
        oferta(1, "Publicada", "E1", lunes=[[8 * MIN, 10 * MIN]]),
        oferta(2, "Publicada", "E2", lunes=[[8 * MIN, 10 * MIN]], materia=B),
    ],
    {A},
)
chequear(
    "no autorizada no compite",
    [o.ige for o in e] == [1] and c == {},
    f"e={[o.ige for o in e]} c={c}",
)

# 10. estado: por defecto se respeta (solo Publicada); modo simulacion lo ignora
pub = oferta(1, "Publicada", "E1", lunes=[[8 * MIN, 9 * MIN]])
otra = oferta(2, "Aprobada", "E2", martes=[[8 * MIN, 9 * MIN]])
e, c = correr([pub, otra], {A}, respetar_estado=True)
chequear(
    "estado respeta Publicada", [o.ige for o in e] == [1], f"e={[o.ige for o in e]}"
)
e, c = correr([pub, otra], {A}, respetar_estado=False)
chequear(
    "simulacion ignora estado",
    [o.ige for o in e] == [1, 2],
    f"e={[o.ige for o in e]}",
)

# 11. causas MULTI: solape con uno y traslado con otro en el mismo ige
e, c = correr(
    [
        oferta(1, "Publicada", "E1", lunes=[[8 * MIN, 10 * MIN]]),
        oferta(2, "Publicada", "E3", martes=[[8 * MIN, 9 * MIN]]),
        oferta(
            4,
            "Publicada",
            "E4",
            lunes=[[10 * MIN + 15, 11 * MIN]],  # traslado < 30 con 1
            martes=[[8 * MIN + 30, 9 * MIN]],  # solape con 2
        ),
    ],
    {A},
)
chequear(
    "causas multi",
    c.get(4) == {"CAUSA_TRASLADO_MENOR_30", "CAUSA_SOLAPE_DISTINTA"},
    f"c={c}",
)

if fallas:
    print("RED: fallos del embudo v2:")
    for f in fallas:
        print(" -", f)
    sys.exit(1)

print("GREEN: embudo v2 OK (11 casos)")
