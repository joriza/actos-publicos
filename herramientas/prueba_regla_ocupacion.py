"""Regresion de la regla de ocupacion (decision usuario 2026-12-15, regla GENERAL tras eliminar
el comodin 0465) + vocabulario de causas vigente del piloto de bandas (2026-12-18).
Un curso esta OCUPADO si tiene dato en CUIL o en Docente Designado (basta UNA de las dos;
'POSIBLE CIERRE' tambien ocupa). El sufijo _sim queda solo para EXCL_CURSOS_SIM.
Correr: python herramientas/prueba_regla_ocupacion.py
Hermética: corre el pipeline en un directorio temporal (no toca salidas/ ni entradas/
de produccion) y con EDAD_MAX_HORAS enorme para no tocar la red nunca.
"""
import io
import os
import runpy
import shutil
import sys
import tempfile
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from causas import CAUSA_OCUPADO as OCUP
from causas import CAUSAS_P2
from origen import esta_ocupado

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # raiz del proyecto
TMP = tempfile.mkdtemp(prefix='prueba_ocupacion_')
ENTRADAS_TMP = os.path.join(TMP, 'entradas')
try:
    os.makedirs(ENTRADAS_TMP, exist_ok=True)
    os.makedirs(os.path.join(TMP, 'salidas'), exist_ok=True)   # el pipeline no crea el directorio de salida
except OSError as e:
    sys.exit(f'no se pudo preparar el directorio temporal: {e}')

def correr(code, archivo, env=None):
    """Corre el pipeline capturando stdout y los locals de retorno de procesar/cargar_origen.
    El pipeline corre con cwd=TMP: sus salidas (salidas/_vivo, respaldos) caen en el temporal."""
    viejos = {k: os.environ.get(k) for k in ('EXCL_CURSOS_SIM', 'EDAD_MAX_HORAS', 'AGENDA_AUTO')}
    os.environ.pop('EXCL_CURSOS_SIM', None)
    os.environ['EDAD_MAX_HORAS'] = '999999'   # cache siempre fresca: el test nunca toca la red
    os.environ['AGENDA_AUTO'] = '0'           # el test no regenera la agenda de produccion
    os.environ.update(env or {})
    copia = os.path.join('entradas', os.path.basename(archivo)).replace('\\', '/')
    shutil.copy2(os.path.join(RAIZ, archivo), os.path.join(ENTRADAS_TMP, os.path.basename(archivo)))
    shutil.copy2(os.path.join(RAIZ, 'entradas', 'escuelas_coords.json'),
                 os.path.join(ENTRADAS_TMP, 'escuelas_coords.json'))
    cap, out = [], io.StringIO()

    def loc(f, e, a):
        if e == 'return':
            cap.append((f.f_code.co_name, dict(f.f_locals)))
        return loc

    def glob(f, e, a):
        return loc if e == 'call' and f.f_code.co_name in ('procesar', 'cargar_origen') else None

    previo = os.getcwd()
    os.chdir(TMP)
    sys.argv = ['pipeline_asignatura.py', code, copia]
    sys.settrace(glob)
    try:
        with redirect_stdout(out):
            runpy.run_path(os.path.join(RAIZ, 'herramientas', 'pipeline_asignatura.py'), run_name='__main__')
    finally:
        os.chdir(previo)
        sys.settrace(None)
        for k, v in viejos.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    return cap, out.getvalue()


def chequear(code, archivo, fijar_ocup=None, fijar_p3=None, fijar_grupos=None):
    cap, out = correr(code, archivo)
    parsed = [loc for n, loc in cap if n == 'cargar_origen'][-1]['parsed']
    # el invariante usa el PREDICADO UNICO (ronda 4 E4: antes re-implementaba la regla
    # 'cuil o docente' y quedaria ciego si la regla general cambia; los valores fijados
    # de abajo siguen protegiendo el dato concreto)
    assert all(p['ocupado'] == esta_ocupado(p['docente'], p['cuil']) for p in parsed), 'ocupado != esta_ocupado(docente, cuil)'
    assert all(p['cuil'] or p['docente'] or not p['causa'] for p in parsed), 'fila sin dato de ocupacion mal clasificada'
    proc = [loc for n, loc in cap if n == 'procesar' and loc.get('code') == code][-1]
    caen2, p2, p3 = proc['caen2'], proc['p2'], proc['p3']
    por_ref = {p['ref']: p for p in parsed}
    ocup = [r for r, e, c in caen2 if c.startswith(OCUP)]
    assert all(c in CAUSAS_P2 or c.startswith(OCUP) for r, e, c in caen2), 'causa P2 fuera de vocabulario'
    assert all(por_ref[r]['cuil'] or por_ref[r]['docente'] for r in ocup), 'ocupacion sin CUIL ni docente'
    assert not ({r for r, _, _ in p2} & {r for r in por_ref if por_ref[r]['ocupado']}), 'curso ocupado sobrevivio P2'
    assert not ({r for r, _, _ in p3} & {r for r in por_ref if por_ref[r]['ocupado']}), 'curso ocupado sobrevivio P3'
    if fijar_ocup is not None:
        assert sorted(ocup) == fijar_ocup, f'ocupados: {sorted(ocup)}'
    if fijar_p3 is not None:
        assert sorted(r for r, _, _ in p3) == fijar_p3, f'p3: {sorted(r for r, _, _ in p3)}'
    if fijar_grupos is not None:
        assert f'salidas completo: {fijar_grupos} grupos' in out, 'conteo de grupos'
    return proc, out


# invariantes + valores fijados al dato vigente al reparar la regresion (2026-12-19)
chequear('NTI', 'entradas/DD-Secundaria-Google-2026.xlsx',
         fijar_ocup=[3430, 3431, 3433, 3434, 3446, 3448, 3449], fijar_p3=[3436, 3438, 3439, 3440, 3451, 3459, 3464])
proc_c3z, _ = chequear('C3Z', 'entradas/DD-Adultos-Google-2026.xlsx',
                       fijar_ocup=[9020, 9021, 9029, 9030, 9031, 9033, 9034, 9035, 9036, 9037, 9038, 9039, 9040, 9043],
                       fijar_p3=[9026, 9027], fijar_grupos=3)
# 9037-9040 (0465, 'POSIBLE CIERRE' en Docente Designado) ocupan por la regla general:
causa9037 = {r: c for r, _, c in proc_c3z['caen2']}[9037]
assert 'Docente Designado' in causa9037 and '9037' not in {r for r, _, _ in proc_c3z['p3']}, 'comodin debe caer por ocupacion'
# sufijo _sim solo con EXCL_CURSOS_SIM
out_sim = correr('NTI', 'entradas/DD-Secundaria-Google-2026.xlsx', env={'EXCL_CURSOS_SIM': '3436'})[1]
assert 'quito [3436]' in out_sim and '_vivo_sim.xlsx' in out_sim, 'sufijo _sim requiere EXCL_CURSOS_SIM'
assert '_vivo.xlsx (' in correr('NTI', 'entradas/DD-Secundaria-Google-2026.xlsx')[1], 'sin env no debe haber _sim'
try:
    shutil.rmtree(TMP, ignore_errors=True)
except OSError as e:
    print(f'aviso: el temporal no se pudo borrar ({e}); queda en {TMP}')
print('regresion de ocupacion OK')
