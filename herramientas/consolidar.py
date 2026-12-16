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
from correcciones import CORRECCIONES
from horarios import f, normalizar_dia
from openpyxl import utils as oxl_utils
from openpyxl.styles import Alignment, Font, PatternFill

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
DIAS = ['Lunes', 'Martes', 'Miercoles', 'Jueves', 'Viernes']


def cargar(archivo, rama):
    """Lee un origen y devuelve filas normalizadas + contadores."""
    wb_val = openpyxl.load_workbook(archivo, data_only=True)
    wb_font = openpyxl.load_workbook(archivo)
    ws, ws_font = wb_val.worksheets[0], wb_font.worksheets[0]

    fila_header = None
    for i, row in enumerate(ws.iter_rows(max_row=20, values_only=True), start=1):
        if row[0] is not None and str(row[0]).strip().lower().startswith('referencia'):
            fila_header = i
            break
    if fila_header is None:
        sys.exit(f'{archivo}: no encontre la fila de encabezado Referencia')
    if not fila_header:
        sys.exit('no encontre la fila de encabezado Referencia')

    filas = []
    vistos = set()
    for fila_i, r in enumerate(ws.iter_rows(min_row=fila_header + 1, values_only=True),
                              start=fila_header + 1):
        if r[0] is None or not str(r[0]).strip().isdigit():
            continue
        ref = int(str(r[0]))
        if ref in vistos:
            sys.exit(f'{archivo}: referencia repetida dentro de la rama {rama}: {ref}')
        vistos.add(ref)

        m_pid = re.match(r'\(([^)]+)\)', str(r[5] or ''))
        pid = m_pid.group(1).strip() if m_pid else ''

        docente = str(r[19] or '').strip()
        cuil = str(r[20] or '').strip()   # col 21 del crudo: CUIL del ocupante si ya se cargo
        # estado: cubierta (roja) > cierre de curso > ocupada > horario
        # REGLA GENERAL (reglas.md, decision usuario 2026-12-15): basta UNA de las dos
        # columnas (CUIL o Docente Designado) con dato para que el curso este OCUPADO;
        # incluye marcas informativas como 'POSIBLE CIERRE' / 'NO CORRESPONDE'.
        col = ws_font.cell(row=fila_i, column=1).font.color
        es_roja = bool(col and col.type == 'rgb' and isinstance(col.rgb, str)
                       and 'FF0000' in col.rgb.upper())
        if es_roja:
            estado = 'Cubierta (roja)'
        elif 'cierre de curso' in docente.lower():
            estado = 'Cierre de curso'
        elif cuil or docente:
            estado = 'Ocupada (CUIL o Docente Designado)'
        else:
            estado = ''

        dias = []
        ilegible = False
        for d in range(5):
            nd = normalizar_dia(r[11 + d])
            if nd is None:
                ilegible = True
                dias.append(str(r[11 + d]).strip())
            else:
                dias.append(nd)
        if ilegible and ref in CORRECCIONES:
            for d_c, rangos in CORRECCIONES[ref].items():
                dias[d_c] = ' + '.join(f'{f(a)}-{f(b)}' for a, b in rangos)
            ilegible = False
        if not estado:
            if ilegible:
                estado = 'Horario ilegible'
            elif not any(dias):
                estado = 'Sin horario'
            else:
                estado = 'Disponible'

        filas.append({
            'Referencia': ref, 'Rama': rama,
            'Escuela': str(r[1] or '').strip(),
            'Direccion': str(r[2] or '').strip(),
            'Localidad': str(r[3] or '').strip(),
            'Asignatura (PID)': pid,
            'Tipo': str(r[6] or '').strip(),
            'Cantidad': r[7],
            'Anio': r[8],
            'Division': r[9],
            'Turno': str(r[10] or '').strip(),
            **dict(zip(DIAS, dias, strict=True)),
            'Observaciones': str(r[16] or '').strip(),
            'Tipo de Vacante': str(r[17] or '').strip(),
            'CUPOF': r[18],
            'Docente Designado': docente,
            'Estado': estado,
        })
    return filas


def main():
    todas = []
    for archivo, rama in ORIGENES:
        filas = cargar(archivo, rama)
        est = {}
        for x in filas:
            est[x['Estado']] = est.get(x['Estado'], 0) + 1
        print(f'{archivo} ({rama}): {len(filas)} vacantes - ' +
              ', '.join(f'{k}: {v}' for k, v in sorted(est.items())))
        todas += filas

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
                *DIAS, 'Observaciones', 'Tipo de Vacante', 'CUPOF',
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
        if c in DIAS:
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
