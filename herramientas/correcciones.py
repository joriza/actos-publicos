"""Correcciones de dato confirmadas por el usuario (2026-12-13), en minutos.
FUENTE UNICA: tanto pipeline_asignatura.py como consolidar.py importan de aca.
Historial: el crudo trae 9026 (Adultos) LUN '18:30 A 18:05' (fin anterior al inicio,
ilegible); correccion vigente desde el analisis C3Z original: LUN 18:30-19:05.
Regla del proyecto: nuevas correcciones solo con confirmacion explicita del usuario.
"""
CORRECCIONES = {9026: {0: [(1110, 1145)]}}
