"""Verificacion de sincronizacion embudo_actos vs apd-scrap (issue «reglas v3», spec S5).

Corre la fecha 2026-08-14 (distrito Merlo) con embudo_actos leyendo apd.db de
apd-scrap y compara con el esperado del issue: 130 ofertas -> 25 autorizadas ->
9 elegibles / 16 caidas (solape distinta 10, traslado < 30 min 3, ilegible 3).

Datos externos INYECTADOS (el paquete es puro):
- apd.db: base de apd-scrap (default: ../apd-scrap/apd.db relativo a este repo).
- ASIGNATURAS_AUTORIZADAS: constante de apd_scrap.database.schema.

Uso: python herramientas/verificar_sincronizacion_v3.py [ruta_apd_db] [fecha]
"""

import importlib.util
import sqlite3
import sys

sys.path.insert(0, ".")

from embudo_actos.embudo import correr
from embudo_actos.horarios import DIAS, franjas_oferta
from embudo_actos.modelo import Oferta

FECHA = "2026-08-14"
DISTrito = "MERLO"
ESPERADO = {
    "ofertas": 130,
    "autorizadas": 25,
    "elegibles": 9,
    "caidas": 16,
    # desglose de la referencia viva (simulacion_embudo.py, 2026-12-20).
    # El issue decia 10/3/3: era de un snapshot anterior de la BD; el 9/16 se
    # conserva y las causas se alinean a lo que hoy produce la referencia.
    "causas": {
        "CAUSA_SOLAPE_DISTINTA": 12,
        "CAUSA_TRASLADO_MENOR_30": 4,
        "CAUSA_ILEGIBLE": 0,
    },
}


def cargar_autorizadas(ruta_apd_scrap):
    """Constante del repo apd-scrap; inyectada, nunca copiada. Carga dinámica
    por ruta: apd_scrap no es dependencia estática de ActosPublicos."""
    ruta = f"{ruta_apd_scrap}/apd_scrap/database/schema.py"
    spec = importlib.util.spec_from_file_location("apd_schema_externo", ruta)
    if spec is None or spec.loader is None:
        raise FileNotFoundError(f"no se pudo cargar {ruta}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.ASIGNATURAS_AUTORIZADAS


def cargar_ofertas(db, fecha, distrito):
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    try:
        return con.execute(
            "SELECT * FROM ofertas WHERE finoferta LIKE ? AND descdistrito LIKE ?",
            (fecha + "%", distrito),
        ).fetchall()
    finally:
        con.close()


def a_oferta(r):
    franjas = franjas_oferta({d: r[d] for d in DIAS})
    return Oferta(
        ige=r["ige"],
        materia=r["areaincumbencia"] or "",
        escuela=r["escuela"] or "",
        franjas=franjas,
        estado=r["estado"] or "",
    )


def main():
    db = sys.argv[1] if len(sys.argv) > 1 else "../apd-scrap/apd.db"
    fecha = sys.argv[2] if len(sys.argv) > 2 else FECHA
    ruta_apd_scrap = "D:/Desarrollo/apd-scrap"

    autorizadas = cargar_autorizadas(ruta_apd_scrap)
    rows = cargar_ofertas(db, fecha, DISTrito)
    ofertas = [a_oferta(r) for r in rows]
    # simulacion: se ignoran estados (ofertas simuladas Publicada), como la referencia
    elegidos, causas = correr(ofertas, autorizadas, respetar_estado=False)

    autorizadas_n = len([o for o in ofertas if o.materia in autorizadas])
    conteo = {}
    for cs in causas.values():
        for c in cs:
            conteo[c] = conteo.get(c, 0) + 1

    print(f"fecha={fecha} distrito={DISTrito}")
    print(f"ofertas: {len(ofertas)} (esperado {ESPERADO['ofertas']})")
    print(f"autorizadas: {autorizadas_n} (esperado {ESPERADO['autorizadas']})")
    print(
        f"elegibles: {len(elegidos)} / caidas: {len(causas)} "
        f"(esperado {ESPERADO['elegibles']}/{ESPERADO['caidas']})"
    )
    print(f"causas: {conteo}")
    print(f"causas esperadas: {ESPERADO['causas']}")

    fallas = []
    if len(ofertas) != ESPERADO["ofertas"]:
        fallas.append(f"ofertas {len(ofertas)} != {ESPERADO['ofertas']}")
    if autorizadas_n != ESPERADO["autorizadas"]:
        fallas.append(f"autorizadas {autorizadas_n} != {ESPERADO['autorizadas']}")
    if len(elegidos) != ESPERADO["elegibles"] or len(causas) != ESPERADO["caidas"]:
        fallas.append(f"9/16 no reproducido: {len(elegidos)}/{len(causas)}")
    for causa, n in ESPERADO["causas"].items():
        if conteo.get(causa, 0) != n:
            fallas.append(f"{causa}: {conteo.get(causa, 0)} != {n}")

    if fallas:
        print("FALLA DE SINCRONIZACION (desviacion de reglas):")
        for f in fallas:
            print(" -", f)
        sys.exit(1)
    print(
        "SINCRONIZACION OK: embudo_actos reproduce 9/16 con el desglose de causas "
        "de la referencia viva"
    )


if __name__ == "__main__":
    main()
