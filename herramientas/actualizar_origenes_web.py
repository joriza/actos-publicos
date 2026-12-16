"""Actualiza los origenes web (planillas Google del operador) a copias locales COMPLETAS y con TEXTOS.

Por cada enlace: descarga la export xlsx y "aplana" las formulas a sus valores cacheados
(la export no incluye la hoja 'Soporte' que las VLOOKUP referencian, asi que Excel las recalcula
a vacio; los valores cacheados SI viajan en el archivo y con este paso quedan fijos como texto).
Uso: python herramientas/actualizar_origenes_web.py [Secundaria Adultos Tecnica]  (sin args: todas)
"""
import subprocess
import sys

import openpyxl
from openpyxl.cell.cell import MergedCell

# enlaces vigentes (mantener en reglas.md tambien)
ENLACES = {
    'Secundaria': 'https://docs.google.com/spreadsheets/d/16PaJ8v-WLZJBpM36d4_FyoOWMbYo3qLmpwiUM07FLHs',
    'Adultos': 'https://docs.google.com/spreadsheets/d/1SzLRC6nLRhQTIJv2V6MFNG84qt_dlnie3U7SFd-0rak',
    'Tecnica': 'https://docs.google.com/spreadsheets/d/1GH9TXm1oE4y1LCKUSeouRGQYv554uuAdw5JjccuGLqM',
}

niveles = sys.argv[1:] or list(ENLACES)
for nivel in niveles:
    if nivel not in ENLACES:
        sys.exit(f'nivel desconocido: {nivel} (validos: {", ".join(ENLACES)})')
    destino = f'entradas/DD-{nivel}-Google-2026.xlsx'
    url = f'{ENLACES[nivel]}/export?format=xlsx&gid=0'
    r = subprocess.run(['curl', '-sL', url, '-o', destino])
    if r.returncode != 0:
        print(f'{nivel}: fallo la descarga (exit {r.returncode}); se conserva el archivo anterior')
        continue
    wbf = openpyxl.load_workbook(destino)                    # formulas
    wbv = openpyxl.load_workbook(destino, data_only=True)    # valores cacheados
    aplanadas = 0
    for nombre in wbf.sheetnames:
        wsf, wsv = wbf[nombre], wbv[nombre]
        for fila_i, fila in enumerate(wsf.iter_rows(), start=1):
            for col_i, c in enumerate(fila, start=1):
                if isinstance(c, MergedCell):
                    continue
                if isinstance(c.value, str) and c.value.startswith('='):
                    c.value = wsv.cell(row=fila_i, column=col_i).value   # valor cacheado como texto
                    aplanadas += 1
    wbf.save(destino)
    ws = wbv.worksheets[0]
    print(f'{nivel}: {destino} ({ws.dimensions}); formulas aplanadas a valores: {aplanadas}')
print('actualizacion ok')
