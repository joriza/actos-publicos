"""Regresion de la regla de ocupacion (decision usuario 2026-12-15, regla GENERAL tras eliminar
el comodin 0465): un curso esta OCUPADO si tiene dato en CUIL o en Docente Designado (basta UNA
de las dos; 'POSIBLE CIERRE' tambien ocupa). El sufijo _sim queda solo para EXCL_CURSOS_SIM.
Correr: C:/Users/USER/AppData/Local/Programs/Python/Python311/python.exe herramientas/prueba_regla_ocupacion.py
"""
import io
import os
import runpy
import sys
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OCUP = 'curso ocupado ('
CAUSAS_P2 = {OCUP, 'escuela excluida (regla general)', 'MS0007 solo turnos diurnos (sesion nocturna)',
             'horario ilegible (excluido por seguridad, revisar dato)'}
EXCL = {'MS0002','MS0008','MS0015','MS0023','MS0027','MS0028','MS0029','MS0031','MS0032','MS0033',
        'MS0036','MS0038','MS0040','MS0043','MS0047','MS0050','MS0053','MS0054','MS0056','MS0058',
        'MS0059','MS0062','MS0064','MS0065','MS0071','MS0072','MS0073','MS0077','MS0080','MS0081',
        'MS0082','MS0083','MS0084','DM0455','DM0457'}


def correr(code, archivo, env=None):
    """Corre el pipeline capturando stdout y los locals de retorno de procesar/cargar_origen."""
    viejo = os.environ.pop('EXCL_CURSOS_SIM', None)
    os.environ.update(env or {})
    cap, out = [], io.StringIO()

    def loc(f, e, a):
        if e == 'return':
            cap.append((f.f_code.co_name, dict(f.f_locals)))
        return loc

    def glob(f, e, a):
        return loc if e == 'call' and f.f_code.co_name in ('procesar', 'cargar_origen') else None

    sys.settrace(glob)
    sys.argv = ['pipeline_asignatura.py', code, archivo]
    try:
        with redirect_stdout(out):
            runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pipeline_asignatura.py'), run_name='__main__')
    finally:
        sys.settrace(None)
        os.environ.pop('EXCL_CURSOS_SIM', None)
        if viejo is not None:
            os.environ['EXCL_CURSOS_SIM'] = viejo
    return cap, out.getvalue()


def chequear(code, archivo, fijar_ocup=None, fijar_p3=None, fijar_grupos=None):
    cap, out = correr(code, archivo)
    parsed = [loc for n, loc in cap if n == 'cargar_origen'][-1]['parsed']
    assert all(p['ocupado'] == (p['cuil'] or bool(p['docente'])) for p in parsed), 'ocupado != cuil o docente'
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
    if fijar_ocup:   # orden: ocupacion gana a EXCL (si hay un caso en el dato)
        gana = [r for r in ocup if por_ref[r]['esc'] in EXCL]
        if gana:
            causa = {r: c for r, _, c in caen2}
            assert all(causa[r].startswith(OCUP) for r in gana), 'EXCL piso la ocupacion'
    return proc, out


# invariantes + valores fijados al dato de hoy (2026-12-15)
chequear('NTI', 'entradas/DD-Secundaria-Google-2026.xlsx',
         fijar_ocup=[3430, 3431, 3433, 3446, 3448, 3449], fijar_p3=[3436, 3438, 3439, 3440, 3451, 3464])
proc_c3z, _ = chequear('C3Z', 'entradas/DD-Adultos-Google-2026.xlsx',
                       fijar_ocup=[9020, 9021, 9029, 9030, 9031, 9033, 9034, 9035, 9036, 9037, 9038, 9039, 9040, 9043],
                       fijar_p3=[9026, 9027, 9045], fijar_grupos=4)
# 9037-9040 (0465, 'POSIBLE CIERRE' en Docente Designado) ahora ocupan por la regla general:
causa9037 = {r: c for r, _, c in proc_c3z['caen2']}[9037]
assert 'Docente Designado' in causa9037 and '9037' not in {r for r, _, _ in proc_c3z['p3']}, 'comodin debe caer por ocupacion'
# sufijo _sim solo con EXCL_CURSOS_SIM
out_sim = correr('NTI', 'entradas/DD-Secundaria-Google-2026.xlsx', env={'EXCL_CURSOS_SIM': '3436'})[1]
assert 'quito [3436]' in out_sim and '_vivo_sim.xlsx' in out_sim, 'sufijo _sim requiere EXCL_CURSOS_SIM'
assert '_vivo.xlsx (' in correr('NTI', 'entradas/DD-Secundaria-Google-2026.xlsx')[1], 'sin env no debe haber _sim'
print('regresion de ocupacion OK')
