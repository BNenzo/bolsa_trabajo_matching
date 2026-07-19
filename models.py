"""
models.py
---------
Define las estructuras de datos principales del sistema:
Candidato y Oferta.

Concepto aplicado: "Estructuras de datos adecuadas".
Usamos dataclasses (livianas, con __init__ automático) y
sets para las skills, porque:
    - Un set permite calcular intersecciones/uniones en O(min(len(a), len(b)))
    - Es exactamente lo que necesitamos para medir similitud entre
      candidato y oferta (más adelante, en el paso de matching).
"""


from dataclasses import dataclass, field


@dataclass
class Candidato:
    """Representa a una persona que busca trabajo.

    Attributes:
        id: identificador único del candidato.
        nombre: nombre completo.
        ubicacion: ciudad o zona donde vive/busca trabajo.
        skills: conjunto de habilidades (ej: {"python", "sql", "docker"}).
        anios_experiencia: años de experiencia laboral.
    """
    id: int
    nombre: str
    ubicacion: str
    skills: set = field(default_factory=set)
    anios_experiencia: int = 0


@dataclass
class Oferta:
    """Representa una oferta laboral publicada por una empresa.

    Attributes:
        id: identificador único de la oferta.
        empresa: nombre de la empresa.
        titulo: título del puesto (ej: "Backend Developer").
        ubicacion: ciudad o zona del puesto.
        skills_requeridas: conjunto de habilidades pedidas.
        anios_experiencia_min: años mínimos de experiencia requeridos.
    """
    id: int
    empresa: str
    titulo: str
    ubicacion: str
    skills_requeridas: set = field(default_factory=set)
    anios_experiencia_min: int = 0
