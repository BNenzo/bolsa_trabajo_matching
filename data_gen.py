"""
Genera candidatos y ofertas de prueba.

Concepto aplicado: "Generadores (yield)".

Generadores para recorrer candidatos de forma lazy
"""

import random
from models import Candidato, Oferta

# Datos base para generar datos aleatorios
NOMBRES = ["Ana", "Juan", "Lucia", "Mateo", "Sofia", "Bruno", "Valentina", "Tomas"]
APELLIDOS = ["Gomez", "Perez", "Rodriguez", "Fernandez", "Diaz", "Suarez"]
UBICACIONES = ["Cordoba", "Buenos Aires", "Rosario", "Mendoza", "La Plata"]
SKILLS_POSIBLES = [
    "python", "sql", "docker", "javascript", "react", "django",
    "kubernetes", "aws", "git", "linux", "java", "excel", "figma",
]
TITULOS = [
    "Backend Developer", "Frontend Developer", "Data Analyst",
    "DevOps Engineer", "Full Stack Developer", "QA Tester",
]
EMPRESAS = ["Acme", "Globex", "Initech", "Umbrella", "Soylent", "Hooli"]


def generar_candidatos(cantidad, seed=None):
    """Generador (yield) de candidatos ficticios.

    Args:
        cantidad: cuántos candidatos generar.
        seed: semilla opcional para resultados reproducibles.

    Yields:
        Candidato: un candidato nuevo por cada iteración.
    """
    if seed is not None:
        random.seed(seed)

    for i in range(1, cantidad + 1):
        nombre = f"{random.choice(NOMBRES)} {random.choice(APELLIDOS)}"
        ubicacion = random.choice(UBICACIONES)
        cant_skills = random.randint(2, 5)
        skills = set(random.sample(SKILLS_POSIBLES, cant_skills))
        experiencia = random.randint(0, 10)

        yield Candidato(
            id=i,
            nombre=nombre,
            ubicacion=ubicacion,
            skills=skills,
            anios_experiencia=experiencia,
        )


def generar_ofertas(cantidad, seed=None):
    """Generador (yield) de ofertas laborales ficticias.

    Args:
        cantidad: cuántas ofertas generar.
        seed: semilla opcional para resultados reproducibles.

    Yields:
        Oferta: una oferta nueva por cada iteración.
    """
    if seed is not None:
        random.seed(seed)

    for i in range(1, cantidad + 1):
        empresa = random.choice(EMPRESAS)
        titulo = random.choice(TITULOS)
        ubicacion = random.choice(UBICACIONES)
        cant_skills = random.randint(2, 4)
        skills_requeridas = set(random.sample(SKILLS_POSIBLES, cant_skills))
        experiencia_min = random.randint(0, 5)

        yield Oferta(
            id=i,
            empresa=empresa,
            titulo=titulo,
            ubicacion=ubicacion,
            skills_requeridas=skills_requeridas,
            anios_experiencia_min=experiencia_min,
        )
