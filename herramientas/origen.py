"""Helpers compartidos de lectura de planillas origen (DRY: pipeline / consolidar / coords).

Fuente unica de: carga del libro doble (valores cacheados + formatos), deteccion de la fila
de encabezado y deteccion de celda cubierta en rojo. Los orígenes aceptan encabezado largo
('Referencia...') o corto ('Ref...'): misma regla para todos los consumidores.
"""

import os
import re
import sys
import unicodedata

import openpyxl

from horarios import DIAS_COD, es_color_rojo

# raiz del proyecto (para rutas __file__-relativas, independientes del cwd)
_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cargar_libro_doble(archivo):
    """(wb_valores, wb_fuentes) del mismo archivo: valores cacheados + formatos/colores."""
    wb_val = openpyxl.load_workbook(archivo, data_only=True)
    wb_font = openpyxl.load_workbook(archivo)
    return wb_val, wb_font


def buscar_fila_encabezado(ws):
    """Indice 1-based de la fila de encabezado ('Referencia...' o 'Ref...' en col A),
    buscada en las primeras 20 filas; None si no aparece."""
    for i, row in enumerate(ws.iter_rows(max_row=20, values_only=True), start=1):
        if row[0] is not None and str(row[0]).strip().lower().startswith(
            ("referencia", "ref")
        ):
            return i
    return None


def norm_encabezado(s):
    """Encabezado de celda a clave comparable: lower + sin acentos.
    Fuente unica compartida por pipeline y consolidar (DRY, ronda 3): antes cada
    consumidor normalizaba a su manera (dict manual con acentos vs unicodedata).
    """
    s = str(s or "").strip().lower()
    return "".join(
        c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn"
    )


# nombre de dia del encabezado (sin acentos, post norm_encabezado) -> codigo canonico
dias_nombre_a_codigo = {
    "lunes": "LUN",
    "martes": "MAR",
    "miercoles": "MIE",
    "jueves": "JUE",
    "viernes": "VIE",
    "sabado": "SAB",
}
assert set(dias_nombre_a_codigo.values()) == set(DIAS_COD)  # salvaguarda de coherencia


def cols_dias_hdr(fila_hdr, archivo):
    """Columnas de dias del encabezado -> [(indice_col, 'LUN'..)] en orden canonico LUN..SAB.
    Fuente unica (DRY, ronda 3): mismo criterio de salvage para todos los consumidores
    (decision usuario 2026-12-15): si un origen salta o reordena un dia, fallar aca es mejor
    que etiquetar mal las salidas. fila_hdr: valores crudos de la fila de encabezado.
    """
    pares = [
        (j, dias_nombre_a_codigo[norm_encabezado(v)])
        for j, v in enumerate(fila_hdr)
        if norm_encabezado(v) in dias_nombre_a_codigo
    ]
    if not pares:
        sys.exit(f"{archivo}: encabezado sin columnas de dias (LUN..SAB)")
    dias = [cod for _, cod in pares]
    canonica = [n for n in DIAS_COD if n in dias]
    if dias != canonica:
        sys.exit(
            f"{archivo}: dias del origen no estan en orden canonico LUN..SAB "
            f"(columnas {[j for j, _ in pares]}); avisar al usuario para extender el soporte"
        )
    return pares


def col_hdr(fila_hdr, prefixes):
    """Indice de la primera columna cuyo encabezado normalizado empieza con alguno de los
    prefijos; None si no aparece (cada consumidor decide su fallback/aviso)."""
    return next(
        (j for j, v in enumerate(fila_hdr) if norm_encabezado(v).startswith(prefixes)),
        None,
    )


def es_celda_roja(celda):
    """True si la celda tiene color de fuente rojo (tono rojo real, ver horarios.es_color_rojo)."""
    col = celda.font.color
    return col is not None and col.type == "rgb" and es_color_rojo(col.rgb)


# codigo de escuela en texto libre de la planilla ('Escuela Secundaria MS0042 - ...');
# DM = escuelas de Adultos. Fuente unica (H11 ronda 3): antes vivia en pipeline y coords.
RE_ESCUELA = re.compile(r"(MS\d+|MT\d+|DM\d+)")

# PID de la celda 'Asignatura (PID)': texto entre parentesis INICIAL (anclado; el formato de
# la planilla es '(NTI) Nombre...'). Fuente unica ronda 4 E2 (antes duplicada en pipeline y
# consolidar con fallbacks divergentes ante celda sin parentesis).
RE_PID = re.compile(r"\(([^)]+)\)")


def codigo_escuela(s):
    """Codigo de escuela (MS/MT/DM + numero) dentro de texto libre; '' si no aparece."""
    m = RE_ESCUELA.search(str(s or ""))
    return m.group(1) if m else ""


def pid_de_celda(valor, fallback_crudo=False):
    """Codigo de asignatura (PID) de la celda 'Asignatura (PID)': el texto entre parentesis
    inicial (re.match anclado, igual que las implementaciones que reemplaza). Fuente unica
    (ronda 4 E2): antes la regex vivia duplicada en pipeline y consolidar con fallbacks
    divergentes silenciosos (texto crudo + upper vs '') ante una celda sin parentesis.
    Sin parentesis, la politica la elige cada consumidor explicitamente:
    fallback_crudo=True devuelve el texto crudo limpio (pipeline: el PID es lo que queda);
    False devuelve '' (consolidado: columna informativa). El upper lo aplica el pipeline
    (politica propia); aqui no se cambia caso."""
    m = RE_PID.match(str(valor or ""))
    if m:
        return m.group(1).strip()
    return str(valor or "").strip() if fallback_crudo else ""


def ref_int(x):
    """Referencia de curso como int, tolerante a la export de Google Sheets (ref como float
    '3428.0'). Fuente unica de la tolerancia (H12 ronda 3): antes pipeline (raise) y consolidar
    (skip silencioso) la reimplementaban. Cada consumidor decide el manejo del ValueError:
    el pipeline deja explotar (todo curso con PID debe tener ref valida); consolidar salta la
    fila (el consolidado SI trae totales, notas y filas de separacion sin ref)."""
    return int(float(str(x).strip()))


def es_cierre_de_curso(docente):
    """True si el texto de Docente Designado declara cierre de curso (deteccion unica, H7;
    el vocabulario de salida lo elige cada modulo: causa tecnica o estado Title Case)."""
    return "cierre de curso" in str(docente or "").lower()


def clasificacion_base(es_roja, docente):
    """Clasificacion NEUTRA de las marcas de fila en orden unico roja > cierre (ronda 5 DRY):
    'roja' (vacante cubierta en ROJO), 'cierre' (cierre de curso) o '' (sin marca). Antes el
    pipeline y el consolidado secuenciaban el mismo orden con vocabularios propios; aqui
    vive solo el orden: el texto de salida lo elige cada consumidor (vocabularios distintos
    a proposito, decision usuario 2026-12-19: causas tecnicas vs estados Title Case)."""
    if es_roja:
        return "roja"
    if es_cierre_de_curso(docente):
        return "cierre"
    return ""


def esta_ocupado(docente, cuil):
    """REGLA GENERAL (decision usuario 2026-12-15): basta UNA de las dos columnas (CUIL o
    Docente Designado) con dato para que el curso este OCUPADO; incluye marcas informativas
    como 'POSIBLE CIERRE' / 'no corresponde' (predicado unico, H7; el vocabulario de salida
    lo elige cada modulo). cuil acepta texto crudo o bool 'tiene dato' (como lo guarda el
    pipeline); docente, texto crudo."""
    tiene_cuil = cuil if isinstance(cuil, bool) else bool(str(cuil or "").strip())
    return tiene_cuil or bool(str(docente or "").strip())


def origenes_vigentes():
    """[(archivo, rama)] de los origenes Google vigentes (fuente unica H10 ronda 3; rutas
    __file__-relativas para no depender del cwd). A futuro: agregar la tupla nueva y nada mas.
    Los DD-*-2026.xlsx viejos quedan historicos."""
    return [
        (
            os.path.join(_RAIZ, "entradas", "DD-Secundaria-Google-2026.xlsx"),
            "Secundaria",
        ),
        (os.path.join(_RAIZ, "entradas", "DD-Adultos-Google-2026.xlsx"), "Adultos"),
        (os.path.join(_RAIZ, "entradas", "DD-Tecnica-Google-2026.xlsx"), "Tecnica"),
    ]


# consolidado: entrada comun/cache de ejecuciones. El NOMBRE es agnóstico del acto público
# (decisión usuario 2026-12-29): consolidar.py lo deriva de la cabecera A1 de los orígenes
# (ej. 'Vacantes Titular Interino 2027' -> TI-consolidado-2027.xlsx); antes era literal
# 'DD-consolidado-2026.xlsx' y al cambiar el acto el archivo dejaba de reflejar la era.
# CONSOLIDADO_XLSX queda como fallback/patrón histórico para el aviso de frescura.
CONSOLIDADO_XLSX = os.path.join(_RAIZ, "entradas", "DD-consolidado-2026.xlsx")


def sigla_de_a1(a1, fallback="DD"):
    """Sigla del acto publico desde la cabecera A1 (misma regla que el pipeline: iniciales del
    titulo sin 'Vacante(s)' ni el año; fallback 'DD'). Fuente unica para consolidar.py."""
    t = re.sub(r"[^\w\s]", " ", str(a1 or ""), flags=re.UNICODE)
    pal = [
        p
        for p in t.split()
        if p.upper() not in ("VACANTES", "VACANTE") and not re.fullmatch(r"20\d{2}", p)
    ]
    return "".join(p[0].upper() for p in pal) or fallback


def anio2_de_a1(a1, archivo=""):
    """Dos digitos del año desde A1; fallback al nombre de archivo y luego al año actual
    (mismos fallbacks del pipeline)."""
    import time

    m = re.search(r"20(\d{2})", str(a1 or ""))
    if m:
        return m.group(1)
    m = re.search(r"20(\d{2})", str(archivo))
    return m.group(1) if m else time.strftime("%y")


def consolidado_vigente():
    """Ruta del consolidado vigente: el *-consolidado-20*.xlsx MAS RECIENTE de entradas/;
    si no hay ninguno, el nombre legacy (aviso de frescura y consumos siguen funcionando
    antes de la primera consolidacion con el nuevo esquema)."""
    import glob

    previos = glob.glob(os.path.join(_RAIZ, "entradas", "*-consolidado-20*.xlsx"))
    return max(previos, key=os.path.getmtime) if previos else CONSOLIDADO_XLSX


# Convencion de nombres de los origenes (FUENTE UNICA, ronda 5 T25): los archivos de
# entradas/ se llaman DD-<Nivel>-Google-<anio>.xlsx (descarga web, fuente de verdad) o
# DD-<Nivel>-<anio>.xlsx (historico crudo), con sufijo opcional _simu. Antes la convencion
# vivia en tres lugares (regex de tag del pipeline, frescura web del pipeline y las
# f-strings de actualizar_origenes_web); un renombre rompia en silencio en cualquiera.
RE_ORIGEN_WEB = re.compile(r"DD-([A-Za-z]+)-Google-20\d\d\.xlsx")
RE_TAG_ORIGEN = re.compile(r"^DD-|-(20\d{2})(_simu)?\.xlsx$")


def nivel_web_de(archivo):
    """Nivel de un origen web ('DD-Secundaria-Google-2026.xlsx' -> 'Secundaria'); None si el
    nombre no sigue la convencion web (historicos, consolidado, _simu: sin chequeo de
    frescura, igual que el fullmatch que reemplaza)."""
    m = RE_ORIGEN_WEB.fullmatch(os.path.basename(archivo))
    return m.group(1) if m else None


def nombre_origen_web(nivel, anio):
    """Nombre de archivo de un origen web segun la convencion; el anio acepta un patron de
    glob ('20??*') para que la busqueda de previos use la MISMA fuente (actualizar_origenes_web)."""
    return f"DD-{nivel}-Google-{anio}.xlsx"


def tag_de_origen(archivo):
    """Tag de salida derivado del nombre del origen, sin mayusculas: 'DD-<Nivel>-<anio>.xlsx'
    -> 'nivel', 'DD-<Nivel>-Google-<anio>.xlsx' -> 'nivel-google', _simu se ignora. Si el
    nombre no tiene anio-sufijo, queda el resto crudo (p.ej. 'adultos-2026-ant.xlsx'); la
    validacion y su error siguen siendo del consumidor (pipeline _configurar)."""
    return RE_TAG_ORIGEN.sub("", os.path.basename(archivo)).lower()
