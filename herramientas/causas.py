"""Vocabulario de causas de caida en P2: FUENTE UNICA compartida por el pipeline y la
regresion (DRY). Si el pipeline cambia un texto, la regresion lo sigue sin tocar codigo.

Nota: 'curso ocupado (' es un prefijo (el pipeline lo completa con el motivo: CUIL,
Docente Designado, 'POSIBLE CIERRE', etc.).
"""
CAUSA_OCUPADO = 'curso ocupado ('
CAUSA_ILEGIBLE = 'horario ilegible (excluido por seguridad, revisar dato)'
CAUSA_BANDA = 'escuela banda efectiva ROJO/ROJO+ sin rehabilitacion via ancla (piloto)'

CAUSAS_P2 = {CAUSA_ILEGIBLE, CAUSA_BANDA}
