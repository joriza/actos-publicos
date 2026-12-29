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
import sys

import openpyxl
from openpyxl.cell.cell import MergedCell

import red
from origen import nombre_origen_web

# enlaces vigentes (mantener en reglas.md tambien)
ENLACES = {
    "Secundaria": "https://docs.google.com/spreadsheets/d/17BwwYOp7tswW5qW1LrYJJAXRmCPQ6B_O6qyCYN-jbzo",
    "Adultos": "https://docs.google.com/spreadsheets/d/1YiXQMLHbQi_knP-HH72BB0p7TIU4GAja3bqHr6Zz6Sk",
    "Tecnica": "https://docs.google.com/spreadsheets/d/1NLdyeFv9gXvoCDz1wtgzoG46Yu8xoYnqOWTtcZyFNSw",
}


def abrir_xlsx_valido_bytes(datos):
    """Un cuerpo HTML de error/consent de Google llega con exit 0 de curl: se valida el
    contenido (magic bytes ZIP + apertura real desde BytesIO, sin importar la extension).
    Toma los bytes YA leidos (H15 ronda 3) y devuelve el workbook de valores cacheados
    ABIERTO (ronda 4 E3: el mismo parse de la validacion se reusa para leer dimensiones y
    aplanar — antes se parseaban los mismos bytes 3 veces). None si no es xlsx valido."""
    if datos[:4] != b"PK\x03\x04":
        return None
    try:
        wb = openpyxl.load_workbook(io.BytesIO(datos), data_only=True)
        if not wb.sheetnames:
            wb.close()
            return None
        return wb
    except Exception as e:  # noqa: BLE001 — preexistente: xlsx corrupto puede lanzar cualquier tipo; se reporta y devuelve None
        print(f"  validacion fallo: {type(e).__name__}: {e}")
        return None


def es_xlsx_valido_bytes(datos):
    """Predicado clasico sobre abrir_xlsx_valido_bytes (compatible con usos previos)."""
    return abrir_xlsx_valido_bytes(datos) is not None


def _borrar_tmp(tmp):
    try:
        if os.path.exists(tmp):
            os.remove(tmp)
    except OSError as e:
        print(f"  aviso: no se pudo borrar el temporal {tmp}: {e}")


def principal(argv):
    """Flujo de actualizacion de los origenes indicados (ronda 4 E3: todo el cuerpo vivia a
    nivel de modulo, asi que el modulo no era importable y el pipeline lo llamaba por
    subprocess con re-import de openpyxl por corrida; mismo patron que _configurar H4 ronda 3).
    Devuelve 0/1; el CLI hace sys.exit. Los mensajes de error van a stderr (igual que el
    sys.exit de texto que reemplaza)."""
    fallos = []
    niveles = argv or list(ENLACES)
    for nivel in niveles:
        if nivel not in ENLACES:
            print(
                f"nivel desconocido: {nivel} (validos: {', '.join(ENLACES)})",
                file=sys.stderr,
            )
            return 1
        # destino: si ya existe una copia local DD-<nivel>-Google-<anio>.xlsx se usa ESE nombre
        # (el traspaso de año es solo renombrar/crear el archivo); si no, el año en curso.
        # Convencion de nombres via origen.nombre_origen_web (fuente unica, ronda 5 T25):
        # con anio '20??*' la misma funcion arma el patron de glob de los previos.
        previos = sorted(
            glob.glob(os.path.join("entradas", nombre_origen_web(nivel, "20??*")))
        )
        destino = (
            previos[-1]
            if previos
            else os.path.join(
                "entradas", nombre_origen_web(nivel, datetime.date.today().year)
            )
        )
        tmp = destino + ".tmp"
        url = f"{ENLACES[nivel]}/export?format=xlsx&gid=0"
        r = red.curl(
            ["-o", tmp, url]
        )  # helper unico de red (ronda 4 E4); sin captura: salida en pantalla
        if r.returncode != 0:
            print(
                f"{nivel}: fallo la descarga (exit {r.returncode}); se conserva el archivo anterior"
            )
            _borrar_tmp(tmp)
            fallos.append(nivel)
            continue
        try:  # los mismos bytes sirven para validar y para aplanar: UNA lectura (H15 ronda 3)
            with open(tmp, "rb") as fh:
                datos = fh.read()
        except OSError as e:
            print(
                f"{nivel}: no se pudo leer el temporal ({e}); se conserva el archivo anterior"
            )
            _borrar_tmp(tmp)
            fallos.append(nivel)
            continue
        # E3 ronda 4: la validacion ABRE el libro de valores; ese mismo parse se reusa como
        # wbv (3 parses de los mismos bytes -> 2: solo wbf se abre aparte).
        wbv = abrir_xlsx_valido_bytes(datos)
        if wbv is None:
            print(
                f"{nivel}: la descarga NO es un xlsx valido (cuerpo HTML o corrupto); "
                f"se conserva el archivo anterior y no se escribe el destino"
            )
            _borrar_tmp(tmp)
            fallos.append(nivel)
            continue
        if os.path.exists(destino):
            shutil.copy2(
                destino, destino + ".bak"
            )  # respaldo del local previo, siempre
        # aplana formulas a valores cacheados (todo sobre bytes: la extension .tmp no importa
        # para openpyxl via BytesIO) y recien ahi reemplaza el destino
        wbf = openpyxl.load_workbook(io.BytesIO(datos))  # formulas
        aplanadas = 0
        for nombre in wbf.sheetnames:
            wsf, wsv = wbf[nombre], wbv[nombre]
            for fila_i, fila in enumerate(wsf.iter_rows(), start=1):
                for col_i, c in enumerate(fila, start=1):
                    if isinstance(c, MergedCell):
                        continue
                    if isinstance(c.value, str) and c.value.startswith("="):
                        c.value = wsv.cell(
                            row=fila_i, column=col_i
                        ).value  # valor cacheado como texto
                        aplanadas += 1
        plano = io.BytesIO()
        wbf.save(plano)
        try:
            with open(tmp, "wb") as fh:
                fh.write(plano.getvalue())
            os.replace(tmp, destino)
        except OSError as e:
            print(
                f"{nivel}: no se pudo escribir el destino ({e}); se conserva el archivo anterior"
            )
            _borrar_tmp(tmp)
            fallos.append(nivel)
            continue
        ws = wbv.worksheets[0]
        print(
            f"{nivel}: {destino} ({ws.dimensions}); formulas aplanadas a valores: {aplanadas} (respaldo: {destino}.bak)"
        )
    if fallos:
        print(
            f"actualizacion CON fallos en: {', '.join(fallos)} (los locales no tocados)",
            file=sys.stderr,
        )
        return 1
    print("actualizacion ok")
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
