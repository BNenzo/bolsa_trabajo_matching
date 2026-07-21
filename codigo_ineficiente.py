import random
import time

from sklearn.metrics import recall_score

from models import Candidato, Oferta
from data_gen import (
    NOMBRES, APELLIDOS, UBICACIONES, SKILLS_POSIBLES, TITULOS, EMPRESAS,
)

def generar_candidatos_lista(cantidad, seed=None):
    if seed is not None:
        random.seed(seed)

    candidatos = []
    for i in range(1, cantidad + 1):
        nombre = f"{random.choice(NOMBRES)} {random.choice(APELLIDOS)}"
        ubicacion = random.choice(UBICACIONES)
        cant_skills = random.randint(2, 5)
        skills = set(random.sample(SKILLS_POSIBLES, cant_skills))
        experiencia = random.randint(0, 10)
        candidatos.append(
            Candidato(id=i, nombre=nombre, ubicacion=ubicacion,
                      skills=skills, anios_experiencia=experiencia)
        )
    return candidatos


def generar_ofertas_lista(cantidad, seed=None):
    if seed is not None:
        random.seed(seed)

    ofertas = []
    for i in range(1, cantidad + 1):
        empresa = random.choice(EMPRESAS)
        titulo = random.choice(TITULOS)
        ubicacion = random.choice(UBICACIONES)
        cant_skills = random.randint(2, 4)
        skills_requeridas = set(random.sample(SKILLS_POSIBLES, cant_skills))
        experiencia_min = random.randint(0, 5)
        ofertas.append(
            Oferta(id=i, empresa=empresa, titulo=titulo, ubicacion=ubicacion,
                   skills_requeridas=skills_requeridas,
                   anios_experiencia_min=experiencia_min)
        )
    return ofertas

def similitud_cobertura_sin_cache(skills_candidato: set, skills_oferta: set) -> float:
    if not skills_oferta:
        return 1.0

    universo = sorted(skills_candidato | skills_oferta)
    y_true = [1 if s in skills_oferta else 0 for s in universo]
    y_pred = [1 if s in skills_candidato else 0 for s in universo]

    return round(recall_score(y_true, y_pred, zero_division=0), 3)


def calcular_match_sin_cache(candidato: Candidato, oferta: Oferta) -> dict:
    similitud = similitud_cobertura_sin_cache(candidato.skills, oferta.skills_requeridas)
    cumple_experiencia = candidato.anios_experiencia >= oferta.anios_experiencia_min
    score = (similitud * 0.8) + (0.2 if cumple_experiencia else 0.0)

    return {
        "candidato_id": candidato.id,
        "oferta_id": oferta.id,
        "score": round(score, 3),
        "similitud_skills": round(similitud, 3),
        "cumple_experiencia": cumple_experiencia,
    }


def registrar_postulacion_secuencial(candidato, oferta, delay_io=0.02):
    resultado = calcular_match_sin_cache(candidato, oferta)
    time.sleep(delay_io)
    return resultado


def procesar_solicitudes_sin_optimizaciones(candidatos, ofertas, top_n=3, delay_io=0.02):
    resultados_totales = {}

    for oferta in ofertas:
        resultados_oferta = [
            registrar_postulacion_secuencial(candidato, oferta, delay_io=delay_io)
            for candidato in candidatos
        ]
        resultados_oferta.sort(key=lambda r: r["score"], reverse=True)
        resultados_totales[oferta.id] = resultados_oferta[:top_n]

    return resultados_totales
