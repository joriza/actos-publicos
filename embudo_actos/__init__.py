"""embudo_actos: dominio comun de elegibilidad para los actos publicos.

Paquete PURO: sin I/O, sin sqlite, sin openpyxl. Los datos (ofertas,
asignaturas autorizadas, coordenadas) se inyectan; el dominio solo decide.

Reglas vigentes: v3 (doc RELACION_ACTOSPUBLICOS.md de apd-scrap, L8-L12;
referencia de implementacion: commit 2a8a337, parse_rango).
"""

from embudo_actos.horarios import DIAS, GAP_MIN, franjas_oferta, parse_rango

__all__ = ["DIAS", "GAP_MIN", "franjas_oferta", "parse_rango"]
