"""Embudo APD v2 (dominio puro, reglas del issue «reglas v3», spec S4).

Reglas (L8-L10 de apd-scrap docs/RELACION_ACTOSPUBLICOS.md):
- filtro de asignaturas autorizadas ANTES del embudo (no autorizadas nunca
  ingresan: no compiten ni generan causas);
- estado: solo 'Publicada' es elegible cuando se respeta el estado
  (respetar_estado=True); la simulacion usa respetar_estado=False;
- solape excluyente SIEMPRE (misma escuela incluida);
- misma escuela = sin traslado (empalme viable si no solapa);
- escuelas distintas: gap >= GAP_MIN entre franjas del MISMO dia;
- conflicto/traslado solo entre cursos del MISMO dia: dias distintos nunca
  conflictan;
- causas MULTI: se reportan todas las causas de caida por oferta.
"""

from embudo_actos.horarios import GAP_MIN


def solapa(fa, fb, dia):
    return any(
        a0 < b1 and b0 < a1 for a0, a1 in fa.get(dia, []) for b0, b1 in fb.get(dia, [])
    )


def hueco_mismo_dia(fa, fb):
    """(solapa, mejor_hueco) considerando SOLO dias compartidos."""
    solapa_algo = False
    mejor = None
    for dia in set(fa) & set(fb):
        for a0, a1 in fa[dia]:
            for b0, b1 in fb[dia]:
                if a0 < b1 and b0 < a1:
                    solapa_algo = True
                else:
                    gap = b0 - a1 if b0 >= a1 else a0 - b1
                    if gap >= 0 and (mejor is None or gap < mejor):
                        mejor = gap
    return solapa_algo, mejor


def _candidatas(ofertas, autorizadas, respetar_estado):
    """Filtro previo: autorizadas (+ Publicada si se respeta el estado)."""
    out = []
    for o in ofertas:
        if o.materia not in autorizadas:
            continue
        if respetar_estado and not o.publicada:
            continue
        out.append(o)
    return sorted(out, key=lambda x: x.ige)


def correr(ofertas, autorizadas, respetar_estado=True, gap_min=GAP_MIN):
    """Corre el embudo. Devuelve (elegibles, causas).

    elegibles: ofertas elegibles ordenadas por ige. causas: {ige: set(str)}
    de TODAS las causas de caida. CAUSA_ILEGIBLE cuando franjas is None
    (sin franjas el curso no entra al calculo de conflictos).
    """
    parsed = _candidatas(ofertas, autorizadas, respetar_estado)
    ilegibles = {o.ige for o in parsed if o.franjas is None}
    viables = [o for o in parsed if o.franjas is not None]

    elegidos = []
    causas = {}
    for o in viables:
        por_que = set()
        for e in elegidos:
            solapa_algo, mejor = hueco_mismo_dia(o.franjas, e.franjas)
            if solapa_algo:
                por_que.add(
                    "CAUSA_SOLAPE_MISMA_ESCUELA"
                    if o.escuela == e.escuela
                    else "CAUSA_SOLAPE_DISTINTA"
                )
            elif mejor is not None and o.escuela != e.escuela and mejor < gap_min:
                por_que.add("CAUSA_TRASLADO_MENOR_30")
        if por_que:
            causas[o.ige] = por_que
            continue
        elegidos.append(o)

    for ige in ilegibles:
        causas[ige] = {"CAUSA_ILEGIBLE"}
    return elegidos, causas
