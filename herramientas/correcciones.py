"""Correcciones de dato confirmadas por el usuario (2026-12-13), en minutos.
FUENTE UNICA: tanto pipeline_asignatura.py como consolidar.py importan de aca.
Historial: el crudo trae 9026 (Adultos) LUN '18:30 A 18:05' (fin anterior al inicio,
ilegible); correccion vigente desde el analisis C3Z original: LUN 18:30-19:05.
Regla del proyecto: nuevas correcciones solo con confirmacion explicita del usuario.

POLITICA UNICA DE APLICACION (decision usuario 2026-12-19, mismo criterio en pipeline y
consolidar): una correccion SOLO repara dias ilegibles o sin dato. Si el dia tiene sesion
legible, manda la planilla y la correccion se AVISA como ignorada en pantalla (el usuario
decide aplicarla — quitando el aviso — o eliminar la correccion). Claves: ref ->
{indice_de_dia (0=LUN..5=SAB) -> [(inicio, fin), ...]}.

VOCABULARIOS DISTINTOS A PROPOSITO (decision usuario 2026-12-19): el pipeline (causas en
minuscula, tecnicas, de este modulo) y el consolidado (estados Title Case: 'Cubierta (roja)',
'Ocupada (CUIL o Docente Designado)', 'Horario ilegible', 'Sin horario') describen lo mismo
con estilos distintos: el vivo es el menu tecnico de decision y el consolidado es resumen
humano de verificacion. NO unificar sin orden directa del usuario.
"""

CORRECCIONES = {9026: {0: [(1110, 1145)]}}


def aplicar_correcciones(ref, dias_legibles):
    """POLITICA UNICA DE APLICACION (decision usuario 2026-12-19, fuente unica ronda 3 DRY):
    una correccion SOLO repara dias ilegibles o sin dato; si el dia tiene sesion legible,
    manda la planilla y la correccion se AVISA como ignorada en pantalla (el usuario decide
    aplicarla — quitando el aviso — o eliminar la correccion).

    ref: referencia del curso. dias_legibles: iterable de indices de dia (0=LUN..5=SAB)
    con sesion parseada y valida. DEFINICION UNICA DE 'LEGIBLE' (JD-J-002, unificacion
    judgment day ronda 1): legible es SOLO un dia con sesion parseada y en rango ('ok' de
    sesiones_de_celda); un dia con texto sin horario ('sin_digitos') o vacio ('sin_dato')
    es REPARABLE por la correccion, igual criterio en el pipeline y en el consolidado (antes
    el pipeline contaba sin_digitos como legible y divergia del consolidado). Devuelve
    (aplicables, ignorados):
      aplicables: dict {indice_de_dia: [(inicio, fin), ...]} a reemplazar en el dia;
      ignorados:  lista de indices de dia cuya correccion se ignora (dia legible).
    pipeline_asignatura.py y consolidar.py aplican el resultado cada uno a su estructura
    (sesiones tecnicas vs celdas normalizadas) pero la decision de aplicar/ignorar vive SOLO aqui.
    """
    if ref not in CORRECCIONES:
        return {}, []
    aplicables, ignorados = {}, []
    for d_c, rangos in CORRECCIONES[ref].items():
        if d_c in dias_legibles:
            ignorados.append(d_c)
        else:
            aplicables[d_c] = rangos
    return aplicables, ignorados


def avisar_correcciones_ignoradas(ref, dias_ignorados):
    """Aviso UNICO de correccion ignorada (ronda 5 DRY): el texto es compartido por el
    pipeline y el consolidado (antes duplicado verbatim en ambos). La decision de
    aplicar/ignorar sigue siendo unica en aplicar_correcciones; aqui solo vive el texto
    del aviso al usuario. dias_ignorados: textos de dia ya formateados por el consumidor
    ('LUN' en el pipeline, 'Lunes 18:30-19:05' en el consolidado)."""
    if dias_ignorados:
        print(
            f"aviso: correccion ref {ref} ignorada en {', '.join(dias_ignorados)}: el dia tiene "
            f"sesion legible y manda la planilla (quitar la correccion si debe aplicarse)"
        )
