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
