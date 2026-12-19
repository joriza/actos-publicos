"""Helpers compartidos de lectura de planillas origen (DRY: pipeline / consolidar / coords).

Fuente unica de: carga del libro doble (valores cacheados + formatos), deteccion de la fila
de encabezado y deteccion de celda cubierta en rojo. Los orígenes aceptan encabezado largo
('Referencia...') o corto ('Ref...'): misma regla para todos los consumidores.
"""
import openpyxl
from horarios import es_color_rojo


def cargar_libro_doble(archivo):
    """(wb_valores, wb_fuentes) del mismo archivo: valores cacheados + formatos/colores."""
    wb_val = openpyxl.load_workbook(archivo, data_only=True)
    wb_font = openpyxl.load_workbook(archivo)
    return wb_val, wb_font


def buscar_fila_encabezado(ws):
    """Indice 1-based de la fila de encabezado ('Referencia...' o 'Ref...' en col A),
    buscada en las primeras 20 filas; None si no aparece."""
    for i, row in enumerate(ws.iter_rows(max_row=20, values_only=True), start=1):
        if row[0] is not None and str(row[0]).strip().lower().startswith(('referencia', 'ref')):
            return i
    return None


def es_celda_roja(celda):
    """True si la celda tiene color de fuente rojo (tono rojo real, ver horarios.es_color_rojo)."""
    col = celda.font.color
    return col is not None and col.type == 'rgb' and es_color_rojo(col.rgb)
