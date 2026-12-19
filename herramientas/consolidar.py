"""Consolidado de vacantes para verificacion manual.
Fusiona los archivos origen DD-*-2026.xlsx en un solo Excel limpio y normalizado:
una fila por vacante, campo Rama (Adultos / Secundaria), horarios normalizados
a 'HH:MM-HH:MM' por dia y estado calculado (cubierta, cierre de curso, ilegible...).
Orden por Referencia creciente; los ids de cada rama no se repiten.
Uso: python -X utf8 herramientas/consolidar.py   (lee los origenes de entradas/)
"""
import os
import re
import sys

import openpyxl
from openpyxl import utils as oxl_utils
from openpyxl.styles import Alignment, Font, PatternFill

from correcciones import aplicar_correcciones
from horarios import f, normalizar_dia
from origen import (
    buscar_fila_encabezado,
    cargar_libro_doble,
    col_hdr,
    cols_dias_hdr,
    es_celda_roja,
)

# convencion del proyecto: comentarios y salidas en espanol

# (archivo origen, rama). A futuro: agregar la tupla nueva y nada mas.
# Los origenes viven en entradas/. Fuente de verdad local: DD-*-Google-2026.xlsx
# (descargadas con actualizar_origenes_web.py); los DD-*-2026.xlsx viejos quedan historicos.
ORIGENES = [
    ('entradas/DD-Secundaria-Google-2026.xlsx', 'Secundaria'),
    ('entradas/DD-Adultos-Google-2026.xlsx', 'Adultos'),
    ('entradas/DD-Tecnica-Google-2026.xlsx', 'Tecnica'),
]
SALIDA = os.path.join('entradas', 'DD-consolidado-2026.xlsx')   # entrada comun/cache de ejecuciones
DIAS = ['Lunes', 'Martes', 'Miercoles', 'Jueves', 'Viernes']          # nombres con 5 dias (L-V)
DIAS_SAB = ['Lunes', 'Martes', 'Miercoles', 'Jueves', 'Viernes', 'Sabado']   # con Sabado (L-S)
DIAS_TITULO = {'LUN': 'Lunes', 'MAR': 'Martes', 'MIE': 'Miercoles', 'JUE': 'Jueves',
               'VIE': 'Viernes', 'SAB': 'Sabado'}   # codigo canonico -> nombre del consolidado


def _ref_int(v):
    """Referencia como int, tolerante a la export de Google (ref como float '9026.0').
    El viejo isdigit() descartaba esas filas en silencio."""
    try:
        return int(float(str(v).strip()))
    except ValueError:
        return None


def _mapear_columnas(fila_hdr, archivo):
    """Deriva del encabezado la posicion de las columnas de dias y de las que les siguen
    (Observaciones, Tipo de Vacante, CUPOF, Docente, CUIL). Con 5 dias reproduce exactamente
    las posiciones fijas viejas; si el operador agrega Sabado, todo el bloque posterior se
    corre una columna en vez de quedar desalineado. Salvaguarda de orden canonico LUN..SAB
    compartida con el pipeline via origen.cols_dias_hdr (DRY ronda 3)."""
    pares_dias = cols_dias_hdr(fila_hdr, archivo)
    cols_dias = [j for j, _ in pares_dias]
    d0, n = cols_dias[0], len(cols_dias)

    def _col(prefixes, default):
        """Columna por prefijo de encabezado normalizado (via origen.col_hdr); fallback a la
        posicion fija historica (conservador: con las planillas actuales ambas coinciden)."""
        j = col_hdr(fila_hdr, prefixes)
        return default if j is None else j

    return {
        'dias': cols_dias,
        'nombres': (DIAS if n == 5 else DIAS_SAB if n == 6 else None) or
                   [DIAS_TITULO[cod] for _, cod in pares_dias],
        'esc': _col(('escuela',), 1),
        'dir': _col(('direccion',), 2),
        'loc': _col(('localidad',), 3),
        'pid': _col(('pid', 'asignatura'), 5),
        'tipo': _col(('horas catedra',), 6),
        'cantidad': _col(('cantidad',), 7),
        'anio': _col(('ano',), 8),
        'division': _col(('division',), 9),
        'turno': _col(('turno',), 10),
        'obs': d0 + n, 'tipo_vacante': d0 + n + 1, 'cupof': d0 + n + 2,
        'docente': d0 + n + 3, 'cuil': d0 + n + 4,
    }


def cargar(archivo, rama):
    """Lee un origen y devuelve filas normalizadas + contadores."""
    wb_val, wb_font = cargar_libro_doble(archivo)
    ws, ws_font = wb_val.worksheets[0], wb_font.worksheets[0]

    fila_header = buscar_fila_encabezado(ws)
    if fila_header is None:
        sys.exit(f'{archivo}: no encontre la fila de encabezado Referencia/Ref')

    filas = []
    vistos = set()
    fila_hdr_vals = next(ws.iter_rows(min_row=fila_header, max_row=fila_header, values_only=True))
    cols = _mapear_columnas(fila_hdr_vals, archivo)
    dias_nombres = cols['nombres']
    for fila_i, r in enumerate(ws.iter_rows(min_row=fila_header + 1, values_only=True),
                              start=fila_header + 1):
        ref = _ref_int(r[0]) if r[0] is not None else None
        if ref is None:
            continue   # fila sin referencia real (totales, notas, filas de separacion)
        if ref in vistos:
            sys.exit(f'{archivo}: referencia repetida dentro de la rama {rama}: {ref}')
        vistos.add(ref)

        m_pid = re.match(r'\(([^)]+)\)', str(r[cols['pid']] or ''))
        pid = m_pid.group(1).strip() if m_pid else ''

        docente = str(r[cols['docente']] or '').strip()
        cuil = str(r[cols['cuil']] or '').strip()   # CUIL del ocupante si ya se cargo
        # estado: cubierta (roja) > cierre de curso > ocupada > horario
        col = ws_font.cell(row=fila_i, column=1)
        es_roja = es_celda_roja(col)
        if es_roja:
            estado = 'Cubierta (roja)'
        elif 'cierre de curso' in docente.lower():
            estado = 'Cierre de curso'
        elif cuil or docente:
            estado = 'Ocupada (CUIL o Docente Designado)'
        else:
            estado = ''

        # REGLA UNICA DE CORRECCIONES (decision usuario 2026-12-19, politica central en
        # correcciones.aplicar_correcciones, igual que el pipeline): reparar solo dias ilegibles
        # o sin dato; si el dia tiene sesion legible, manda la planilla y la correccion se avisa
        # ignorada. La decision aplicar/ignorar se consulta UNA vez por fila; cada dia aplica su
        # resultado a la celda normalizada.
        crudos_dias = [r[j] for j in cols['dias']]
        nds_dias = [normalizar_dia(c) for c in crudos_dias]
        legibles = {k for k, (crudo, nd) in enumerate(zip(crudos_dias, nds_dias, strict=False))
                    if nd and str(crudo or '').strip()}
        aplicables, ignorados = aplicar_correcciones(ref, legibles)
        dias = []
        ilegible = False
        for k, (crudo, nd) in enumerate(zip(crudos_dias, nds_dias, strict=False)):
            if k in aplicables:
                dias.append(' + '.join(f'{f(a)}-{f(b)}' for a, b in aplicables[k]))
            elif nd is None or not str(crudo or '').strip():
                if nd is None:
                    ilegible = True
                dias.append(str(crudo or '').strip())
            else:
                dias.append(nd)
        for k in ignorados:
            print(f'aviso: correccion ref {ref} ignorada en el dia {k} ({nds_dias[k]}): el dia tiene '
                  f'sesion legible y manda la planilla (quitar la correccion si debe aplicarse)')
        if not estado:
            if ilegible:
                estado = 'Horario ilegible'
            elif not any(dias):
                estado = 'Sin horario'
            else:
                estado = 'Disponible'

        filas.append({
            'Referencia': ref, 'Rama': rama,
            'Escuela': str(r[cols['esc']] or '').strip(),
            'Direccion': str(r[cols['dir']] or '').strip(),
            'Localidad': str(r[cols['loc']] or '').strip(),
            'Asignatura (PID)': pid,
            'Tipo': str(r[cols['tipo']] or '').strip(),
            'Cantidad': r[cols['cantidad']],
            'Anio': r[cols['anio']],
            'Division': r[cols['division']],
            'Turno': str(r[cols['turno']] or '').strip(),
            **dict(zip(dias_nombres, dias, strict=True)),
            'Observaciones': str(r[cols['obs']] or '').strip(),
            'Tipo de Vacante': str(r[cols['tipo_vacante']] or '').strip(),
            'CUPOF': r[cols['cupof']],
            'Docente Designado': docente,
            'Estado': estado,
        })
    return filas, dias_nombres


def main():
    todas = []
    dias_out = None
    for archivo, rama in ORIGENES:
        filas, dias_nombres = cargar(archivo, rama)
        if dias_out is None:
            dias_out = dias_nombres
        elif dias_nombres != dias_out:
            sys.exit(f'{archivo}: dias del origen ({dias_nombres}) difieren de la primera rama ({dias_out}); '
                     f'el consolidado requiere los mismos dias en todas las ramas')
        est = {}
        for x in filas:
            est[x['Estado']] = est.get(x['Estado'], 0) + 1
        print(f'{archivo} ({rama}): {len(filas)} vacantes - ' +
              ', '.join(f'{k}: {v}' for k, v in sorted(est.items())))
        todas += filas
    if not todas:
        sys.exit('ningun origen produjo filas: revisar las planillas de entradas/')
    assert dias_out is not None   # garantizado: ORIGENES no vacio y todas no vacio

    # ids unicos entre ramas y orden por Referencia creciente
    ids = [x['Referencia'] for x in todas]
    if len(ids) != len(set(ids)):
        repes = sorted({i for i in ids if ids.count(i) > 1})
        sys.exit(f'referencias repetidas entre ramas: {repes}')
    todas.sort(key=lambda x: x['Referencia'])

    pids = {}
    for x in todas:
        if x['Asignatura (PID)']:
            pids.setdefault(x['Asignatura (PID)'], set()).add(x['Rama'])
    multi = sorted(p for p, r in pids.items() if len(r) > 1)
    if multi:
        print(f'PIDs presentes en mas de una rama (excluyentes al evaluar): {", ".join(multi)}')

    columnas = ['Referencia', 'Rama', 'Escuela', 'Direccion', 'Localidad',
                'Asignatura (PID)', 'Tipo', 'Cantidad', 'Anio', 'Division', 'Turno',
                *dias_out, 'Observaciones', 'Tipo de Vacante', 'CUPOF',
                'Docente Designado', 'Estado']

    wb = openpyxl.Workbook()
    ws = wb.active
    assert ws is not None  # openpyxl siempre crea la hoja inicial
    ws.title = 'Consolidado'
    ws.append(columnas)
    for c in ws[1]:
        c.font = Font(bold=True)
    fill = {
        'Cubierta (roja)': PatternFill('solid', start_color='FFF4CCCC'),
        'Cierre de curso': PatternFill('solid', start_color='FFF4CCCC'),
        'Horario ilegible': PatternFill('solid', start_color='FFFFF2CC'),
        'Sin horario': PatternFill('solid', start_color='FFFFF2CC'),
    }
    for x in todas:
        ws.append([x[c] for c in columnas])
        fl = fill.get(x['Estado'])
        if fl:
            for c in ws[ws.max_row]:
                c.fill = fl
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = ws.dimensions
    for i, c in enumerate(columnas, start=1):
        ancho = max([len(c)] + [len(str(x[c])) for x in todas if x[c] is not None][:200])
        ws.column_dimensions[oxl_utils.get_column_letter(i)].width = min(ancho + 2, 42)
        if c in dias_out:
            ws.column_dimensions[oxl_utils.get_column_letter(i)].width = 26
        ws.cell(row=1, column=i).alignment = Alignment(wrap_text=True)

    d = os.path.dirname(SALIDA)
    if d:
        try:
            os.makedirs(d, exist_ok=True)
        except OSError as e:
            sys.exit(f'no pude crear el directorio de salida {d!r}: {e}')
    wb.save(SALIDA)
    print(f'consolidado: {len(todas)} vacantes -> {SALIDA}')
    print('estados:', ', '.join(f'{k}: {sum(1 for x in todas if x["Estado"] == k)}'
                                for k in sorted({x["Estado"] for x in todas})))


if __name__ == '__main__':
    main()
