"""Comparacion ige por ige: embudo_actos vs simulacion de referencia de apd-scrap.

Temporal (no se versiona): valida la sincronizacion del issue «reglas v3».
"""

import re
import subprocess
import sys

sys.path.insert(0, ".")

from embudo_actos.embudo import correr
from herramientas.verificar_sincronizacion_v3 import (
    a_oferta,
    cargar_autorizadas,
    cargar_ofertas,
)

PY = "C:/Users/USER/AppData/Local/Programs/Python/Python311/python.exe"
REF = "D:/Desarrollo/apd-scrap/zz-no-utilizados/simulacion_embudo.py"

res = subprocess.run(
    [PY, REF, "2026-08-14"],
    cwd="D:/Desarrollo/apd-scrap",
    capture_output=True,
    text=True,
    check=True,
    env={
        "PYTHONPATH": ".",
        "SYSTEMROOT": __import__("os").environ.get("SYSTEMROOT", ""),
    },
)
# la simulacion de referencia reporta por stderr
salida = res.stderr or res.stdout

ref_e, ref_c = set(), {}
seccion_caidas = False
for ln in salida.splitlines():
    if ln.startswith("Caidas"):
        seccion_caidas = True
        continue
    m2 = re.match(r"\s+(\d+)\s+\S+\s+\[(.+)\]", ln)
    if m2 and seccion_caidas:
        ref_c[int(m2.group(1))] = {c.strip().strip("'") for c in m2.group(2).split(",")}
        continue
    if not seccion_caidas:
        m = re.match(r"\s+(\d+)\s+\S+$", ln)
        if m:
            ref_e.add(int(m.group(1)))

aut = cargar_autorizadas("D:/Desarrollo/apd-scrap")
rows = cargar_ofertas("../apd-scrap/apd.db", "2026-08-14", "MERLO")
e, c = correr([a_oferta(r) for r in rows], aut, respetar_estado=False)
mios_e = {o.ige for o in e}
mios_c = {ige: set(cs) for ige, cs in c.items()}

ok_e = mios_e == ref_e
ok_c = mios_c == ref_c
print(f"elegibles: ref {len(ref_e)}, embudo_actos {len(mios_e)} -> identicos: {ok_e}")
print(f"caidas: ref {len(ref_c)}, embudo_actos {len(mios_c)} -> identicas: {ok_c}")
if not ok_e:
    print("  solo ref:", sorted(ref_e - mios_e), "| solo mio:", sorted(mios_e - ref_e))
if not ok_c:
    for k in sorted(set(mios_c) | set(ref_c)):
        if mios_c.get(k) != ref_c.get(k):
            print(" ", k, "ref:", ref_c.get(k), "mio:", mios_c.get(k))

if ok_e and ok_c:
    print("SINCRONIZACION EXACTA ige por ige: OK")
    sys.exit(0)
sys.exit(1)
