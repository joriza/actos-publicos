"""Modelo de datos del embudo APD (dominio puro).

Oferta: unidad del embudo (es un Curso: la clave es el ige). Los atributos
adicionales del origen (fecha_fin, domicilio, ...) viajan en ``extras`` como
passthrough: el embudo no los usa pero no los pierde.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Oferta:
    """Una oferta de la API convertida a dominio.

    franjas: {dia (minuscula sin acentos): [(inicio_min, fin_min), ...]}
    o None si el horario es ilegible. estado: texto del estado de la oferta
    (elegible solo 'Publicada' cuando se respeta el estado).
    """

    ige: int
    materia: str
    escuela: str
    franjas: dict | None
    estado: str = "Publicada"
    extras: dict[str, Any] = field(default_factory=dict)

    @property
    def publicada(self):
        return self.estado == "Publicada"
