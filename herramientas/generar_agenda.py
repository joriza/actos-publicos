"""Agenda semanal del docente en Excel: FUENTE UNICA horarios_ocupados.md (DRY).

Genera horarios_ocupados.xlsx (STANDARD: grilla de 30 min, bloques fusionados y centrados,
columnas LUN-VIE al doble de ancho). PASO opcional distinto de 30 genera horarios_ocupados_<PASO>min.xlsx.
Uso: python -X utf8 herramientas/generar_agenda.py [PASO]   (default 30)
Regenerar SIEMPRE tras cambiar el md (con el Excel cerrado).
"""
import datetime
import os
import sys

import openpyxl
from horarios import leer_franjas_ocupadas
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
INI = 7 * 60
FIN = 23 * 60
DIAS = ['LUN', 'MAR', 'MIE', 'JUE', 'VIE', 'SAB']


def f(m):
    return f'{m // 60}:{m % 60:02d}'


def main():
    paso = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    salida = os.path.join(RAIZ, 'horarios_ocupados.xlsx' if paso == 30 else f'horarios_ocupados_{paso}min.xlsx')
    fr, n, ruta = leer_franjas_ocupadas()
    wb = openpyxl.Workbook()
    ws = wb.active
    if ws is None:                      # nunca ocurre; narrowing para el type checker
        ws = wb.create_sheet('Agenda')
    ws.title = 'Agenda'

    ws['A1'] = 'AGENDA SEMANAL DEL DOCENTE (bloques ocupados con ubicación)'
    ws['A1'].font = Font(bold=True, size=13)
    ws['A2'] = (f'Fuente única: horarios_ocupados.md ({n} bloques) — generada '
                f'{datetime.date.today().isoformat()}. '
                'Regenerar tras cada cambio: python herramientas/generar_agenda.py')
    ws['A2'].font = Font(italic=True, size=9)

    ws.cell(row=4, column=1, value='Hora').font = Font(bold=True)
    for j, dia in enumerate(DIAS, start=2):
        c = ws.cell(row=4, column=j, value=dia)
        c.font = Font(bold=True)
        c.alignment = Alignment(horizontal='center')

    # una celda de 15 min esta ocupada si solapa con algun bloque (aunque el inicio
    # del bloque caiga a mitad de celda, ej. 07:40 -> pinta 07:45)
    def escuela_en(d, m):
        for a, b, e in fr.get(d, []):
            if m < b and a < m + paso:
                return e
        return None

    fill = PatternFill('solid', fgColor='D9E1F2')
    side = Side(style='thin', color='BFBFBF')
    borde = Border(left=side, right=side, top=side, bottom=side)
    n_celdas = 0
    fila = 5
    filas_slot = {}   # (dia, inicio_slot) -> fila de grilla
    for m in range(INI, FIN, paso):
        c = ws.cell(row=fila, column=1, value=f(m))
        c.border = borde
        c.font = Font(size=9)
        for j in range(2, 8):
            cc = ws.cell(row=fila, column=j)
            cc.border = borde
            if escuela_en(j - 2, m) is not None:
                cc.value = escuela_en(j - 2, m)
                cc.fill = fill
                cc.font = Font(size=8, bold=True)
                n_celdas += 1
        for j in range(2, 8):
            filas_slot[(j - 2, m)] = fila
        fila += 1

    # modo fusionado (paso 30): cada bloque del md es UNA sola celda combinada
    # verticalmente (Agrupar y centrar), alineada entre el inicio y el fin del bloque,
    # con el texto centrado en el medio.
    n_fusiones = 0
    if paso >= 30:
        for j, dia_idx in enumerate(range(6), start=2):
            dia = dia_idx
            franjas = sorted(fr.get(dia, []))
            for a, b, e in franjas:
                slots = [m for m in range(INI, FIN, paso) if m < b and a < m + paso]
                if not slots:
                    continue
                r1, r2 = filas_slot[(dia_idx, slots[0])], filas_slot[(dia_idx, slots[-1])]
                ws.merge_cells(start_row=r1, start_column=j, end_row=r2, end_column=j)
                c = ws.cell(row=r1, column=j, value=e)
                c.fill = fill
                c.font = Font(size=9, bold=True)
                c.alignment = Alignment(horizontal='center', vertical='center')
                n_fusiones += 1

    ws.column_dimensions['A'].width = 8
    for j in range(2, 8):
        # LUN-VIE al doble de ancho; SAB normal
        ws.column_dimensions[get_column_letter(j)].width = 24 if j <= 6 else 12
    ws.freeze_panes = 'B5'

    # hoja 2: cuadro en texto (Día | Horario | Escuela), igual al que se comparte por chat
    ws2 = wb.create_sheet('Cuadro')
    ws2['A1'] = 'Horarios ocupados del docente'
    ws2['A1'].font = Font(bold=True, size=13)
    ws2['A2'] = (f'Fuente única: horarios_ocupados.md ({n} bloques) — generada '
                 f'{datetime.date.today().isoformat()}. Regenerar tras cada cambio: '
                 'python herramientas/generar_agenda.py')
    ws2['A2'].font = Font(italic=True, size=9)
    for j, h in enumerate(('Día', 'Horario', 'Escuela'), start=1):
        c = ws2.cell(row=4, column=j, value=h)
        c.font = Font(bold=True)
        c.border = borde
        c.fill = fill
    fila2 = 5
    for d in range(6):
        for a, b, e in sorted(fr.get(d, [])):
            c1 = ws2.cell(row=fila2, column=1, value=DIAS[d])
            c2 = ws2.cell(row=fila2, column=2, value=f'{f(a)}–{f(b)}')
            c3 = ws2.cell(row=fila2, column=3, value=e)
            for c in (c1, c2, c3):
                c.border = borde
            fila2 += 1
    ws2.cell(row=fila2 + 1, column=1,
             value=f'{n} bloques · {sum(b - a for franjas in fr.values() for a, b, _e in franjas)} min/semana')
    ws2.cell(row=fila2 + 1, column=1).font = Font(italic=True, size=9)
    ws2.column_dimensions['A'].width = 8
    ws2.column_dimensions['B'].width = 14
    ws2.column_dimensions['C'].width = 10

    wb.save(salida)
    print(f'agenda ({paso} min): {salida}')
    print(f'  {n} bloques desde {os.path.basename(ruta)}; {n_celdas} celdas de {paso} min marcadas ocupadas')
    if paso >= 30:
        print(f'  {n_fusiones} bloques fusionados (celda unica centrada por bloque)')
    total = sum(b - a for franjas in fr.values() for a, b, _e in franjas)
    print(f'  ocupacion total: {total} minutos/semana')


if __name__ == '__main__':
    sys.exit(main())
