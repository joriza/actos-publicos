"""Actualiza los origenes web (planillas Google del operador) a copias locales COMPLETAS y con TEXTOS.

Por cada enlace: descarga la export xlsx a un temporal, VALIDA que sea un xlsx real
(magic bytes ZIP + apertura con openpyxl, sobre bytes: sin depender de la extension),
respalda el archivo local previo como .bak y recien entonces lo reemplaza. Si la descarga
o la validacion fallan, el archivo local bueno NO se toca (proteccion de la fuente de
verdad local) y el proceso termina con codigo de salida != 0.
Uso: python herramientas/actualizar_origenes_web.py [Secundaria Adultos Tecnica]  (sin args: todas)
"""
import datetime
import glob
import io
import os
import shutil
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


def es_xlsx_valido_bytes(datos):
    """Un cuerpo HTML de error/consent de Google llega con exit 0 de curl: se valida el
    contenido (magic bytes ZIP + apertura real desde BytesIO, sin importar la extension).
    Toma los bytes YA leidos (H15 ronda 3): los mismos bytes se reusan para aplanar, sin
    re-leer ni re-parsear el temporal una tercera vez."""
    if datos[:4] != b'PK\x03\x04':
        return False
    try:
        wb = openpyxl.load_workbook(io.BytesIO(datos), data_only=True)
        ok = bool(wb.sheetnames)
        wb.close()
        return ok
    except Exception as e:   # archivo corrupto, truncado o HTML disfrazado
        print(f'  validacion fallo: {type(e).__name__}: {e}')
        return False


def _borrar_tmp(tmp):
    try:
        if os.path.exists(tmp):
            os.remove(tmp)
    except OSError as e:
        print(f'  aviso: no se pudo borrar el temporal {tmp}: {e}')


fallos = []
niveles = sys.argv[1:] or list(ENLACES)
for nivel in niveles:
    if nivel not in ENLACES:
        sys.exit(f'nivel desconocido: {nivel} (validos: {", ".join(ENLACES)})')
    # destino: si ya existe una copia local DD-<nivel>-Google-<anio>.xlsx se usa ESE nombre
    # (el traspaso de año es solo renombrar/crear el archivo); si no, el año en curso
    previos = sorted(glob.glob(f'entradas/DD-{nivel}-Google-20??*.xlsx'))
    destino = previos[-1] if previos else f'entradas/DD-{nivel}-Google-{datetime.date.today().year}.xlsx'
    tmp = destino + '.tmp'
    url = f'{ENLACES[nivel]}/export?format=xlsx&gid=0'
    r = subprocess.run(['curl', '-sL', url, '-o', tmp])
    if r.returncode != 0:
        print(f'{nivel}: fallo la descarga (exit {r.returncode}); se conserva el archivo anterior')
        _borrar_tmp(tmp)
        fallos.append(nivel)
        continue
    try:   # los mismos bytes sirven para validar y para aplanar: UNA lectura (H15 ronda 3)
        with open(tmp, 'rb') as fh:
            datos = fh.read()
    except OSError as e:
        print(f'{nivel}: no se pudo leer el temporal ({e}); se conserva el archivo anterior')
        _borrar_tmp(tmp)
        fallos.append(nivel)
        continue
    if not es_xlsx_valido_bytes(datos):
        print(f'{nivel}: la descarga NO es un xlsx valido (cuerpo HTML o corrupto); '
              f'se conserva el archivo anterior y no se escribe el destino')
        _borrar_tmp(tmp)
        fallos.append(nivel)
        continue
    if os.path.exists(destino):
        shutil.copy2(destino, destino + '.bak')   # respaldo del local previo, siempre
    # aplana formulas a valores cacheados (todo sobre bytes: la extension .tmp no importa
    # para openpyxl via BytesIO) y recien ahi reemplaza el destino
    wbf = openpyxl.load_workbook(io.BytesIO(datos))                    # formulas
    wbv = openpyxl.load_workbook(io.BytesIO(datos), data_only=True)    # valores cacheados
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
    plano = io.BytesIO()
    wbf.save(plano)
    try:
        with open(tmp, 'wb') as fh:
            fh.write(plano.getvalue())
        os.replace(tmp, destino)
    except OSError as e:
        print(f'{nivel}: no se pudo escribir el destino ({e}); se conserva el archivo anterior')
        _borrar_tmp(tmp)
        fallos.append(nivel)
        continue
    ws = wbv.worksheets[0]
    print(f'{nivel}: {destino} ({ws.dimensions}); formulas aplanadas a valores: {aplanadas} (respaldo: {destino}.bak)')
if fallos:
    sys.exit(f'actualizacion CON fallos en: {", ".join(fallos)} (los locales no tocados)')
print('actualizacion ok')
