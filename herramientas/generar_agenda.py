"""Agenda semanal del docente en Excel: FUENTE UNICA horarios_ocupados.md (DRY).

Genera horarios_ocupados.xlsx (STANDARD con TRES hojas: 'Agenda' (grilla de 30 min, bloques
fusionados y centrados, LUN-VIE al doble de ancho), 'Cuadro' (texto Dia|Horario|Escuela) y
'Distancias' (domicilio -> escuelas que alimentan el tiempo ocupado, derivada del md +
coords/escuelas_coords.json — REGLA usuario 2026-12-17: mantener relacion automatica con las
escuelas ocupadas; sin coords = fila 'sin coords' con aviso en pantalla)).
PASO opcional distinto de 30 genera horarios_ocupados_<PASO>min.xlsx.
Uso: python -X utf8 herramientas/generar_agenda.py [PASO]   (default 30)
Regenerar SIEMPRE tras cambiar el md (con el Excel cerrado).
"""
import datetime
import os
import sys

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

import coords
from coords import haversine_km, traslado_min
from horarios import DIAS_COD, f, leer_franjas_ocupadas

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
_REGEN = 'Regenerar tras cada cambio: python herramientas/generar_agenda.py'


def leyenda_fuente(n):
    """Leyenda compartida de las hojas Agenda y Cuadro (H15 ronda 3: un solo texto)."""
    return (f'Fuente única: horarios_ocupados.md ({n} bloques) — generada '
            f'{datetime.date.today().isoformat()}. {_REGEN}')
INI = 7 * 60
FIN = 23 * 60
DIAS = DIAS_COD   # unica tabla de dias del proyecto (horarios.py)


def main(argv=None):
    """argv: secuencia de argumentos CLI (default None = sin argumentos, paso 30).
    Ronda 4 E3: acepta argv para que el pipeline la importe en vez de lanzar un subprocess
    (antes leia sys.argv adentro y el import con otro argv no era posible)."""
    argv = list(argv) if argv is not None else []
    paso = int(argv[0]) if argv else 30
    salida = os.path.join(RAIZ, 'horarios_ocupados.xlsx' if paso == 30 else f'horarios_ocupados_{paso}min.xlsx')
    fr, n, ruta = leer_franjas_ocupadas()
    wb = openpyxl.Workbook()
    ws = wb.active
    if ws is None:                      # nunca ocurre; narrowing para el type checker
        ws = wb.create_sheet('Agenda')
    ws.title = 'Agenda'

    ws['A1'] = 'AGENDA SEMANAL DEL DOCENTE (bloques ocupados con ubicación)'
    ws['A1'].font = Font(bold=True, size=13)
    ws['A2'] = leyenda_fuente(n)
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
            ocup = escuela_en(j - 2, m)   # H15 ronda 3: una llamada, antes dos
            if ocup is not None:
                cc.value = ocup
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
    ws2['A2'] = leyenda_fuente(n)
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

    # hoja 3: distancias desde el domicilio a las escuelas que alimentan el tiempo ocupado.
    # REGLA (usuario 2026-12-17): esta hoja mantiene relacion automatica con las escuelas del
    # md (se deriva de fr + escuelas_coords.json; si una escuela no tiene coords, fila con aviso).
    datos = coords.cargar()
    dias_por_esc = {}
    bloques = {}
    for d in range(6):
        for _a, _b, e in fr.get(d, []):
            dias_por_esc.setdefault(e, set()).add(DIAS[d])
            bloques[e] = bloques.get(e, 0) + 1
    ws3 = wb.create_sheet('Distancias')
    ws3['A1'] = 'Distancias del domicilio a las escuelas que alimentan el tiempo ocupado'
    ws3['A1'].font = Font(bold=True, size=13)
    ws3['A2'] = ('Derivada de horarios_ocupados.md + escuelas_coords.json (recargo urbano x2). '
                 + _REGEN)
    ws3['A2'].font = Font(italic=True, size=9)
    for j, h in enumerate(('Escuela', 'Días', 'Viajes/sem', 'Bloques', 'Distancia', 'Nominal', 'Ajustado'), start=1):
        c = ws3.cell(row=4, column=j, value=h)
        c.font = Font(bold=True)
        c.border = borde
        c.fill = fill
    fila3 = 5
    sin_coords = []
    lat0, lng0 = coords.domicilio(datos)
    for e in sorted(dias_por_esc):
        c1 = ws3.cell(row=fila3, column=1, value=e)
        c2 = ws3.cell(row=fila3, column=2, value=', '.join(sorted(dias_por_esc[e], key=DIAS.index)))
        c3 = ws3.cell(row=fila3, column=3, value=len(dias_por_esc[e]))   # viajes = dias distintos
        c3b = ws3.cell(row=fila3, column=4, value=bloques[e])
        cc = datos['escuelas'].get(e)
        if cc:
            k = haversine_km(lat0, lng0, cc['lat'], cc['lng'])
            c4 = ws3.cell(row=fila3, column=5, value=f'{k:.1f} km')
            c5 = ws3.cell(row=fila3, column=6, value=f"{round(k / coords.KM_POR_HORA * 60 + coords.MIN_BASE)}'")
            c6 = ws3.cell(row=fila3, column=7, value=f"{traslado_min(k)}'")
        else:
            sin_coords.append(e)
            c4 = ws3.cell(row=fila3, column=5, value='sin coords')
            c5, c6 = ws3.cell(row=fila3, column=6, value='—'), ws3.cell(row=fila3, column=7, value='—')
        for c in (c1, c2, c3, c3b, c4, c5, c6):
            c.border = borde
        fila3 += 1
    ws3.cell(row=fila3 + 1, column=1,
             value=f'{len(dias_por_esc)} escuelas · coordenadas: escuelas_coords.json · recargo urbano x{coords.RECARGO_TRAFICO:g}')
    ws3.cell(row=fila3 + 1, column=1).font = Font(italic=True, size=9)
    for col, w in zip('ABCDEFG', [10, 14, 10, 9, 11, 10, 10], strict=True):
        ws3.column_dimensions[col].width = w

    wb.save(salida)
    print(f'agenda ({paso} min): {salida}')
    print(f'  {n} bloques desde {os.path.basename(ruta)}; {n_celdas} celdas de {paso} min marcadas ocupadas')
    if paso >= 30:
        print(f'  {n_fusiones} bloques fusionados (celda unica centrada por bloque)')
    total = sum(b - a for franjas in fr.values() for a, b, _e in franjas)
    print(f'  ocupacion total: {total} minutos/semana')
    print(f'  hoja Distancias: {len(dias_por_esc)} escuelas ocupadas' + (f'; SIN coords: {", ".join(sin_coords)}' if sin_coords else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
