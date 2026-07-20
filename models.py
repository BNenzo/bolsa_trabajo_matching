"""
Concepto aplicado: "Estructuras de datos adecuadas".
"""


from dataclasses import dataclass, field


@dataclass
class Candidato:
    id: int
    nombre: str
    ubicacion: str
    skills: set = field(default_factory=set)
    anios_experiencia: int = 0


@dataclass
class Oferta:
    id: int
    empresa: str
    titulo: str
    ubicacion: str
    skills_requeridas: set = field(default_factory=set)
    anios_experiencia_min: int = 0
