"""
Concepto aplicado:
"IA: algoritmo de recomendacion basado en similitud de perfiles".
"Memoizacion".
"""

from models import Candidato, Oferta
from sklearn.metrics import recall_score
from functools import lru_cache

@lru_cache(maxsize=10_000)
def similitud_cobertura_memo(skills_candidato: frozenset, skills_oferta: frozenset) -> float:
    """  
    Args:
        skills_candidato: skills del candidato (debe ser frozenset).
        skills_oferta: skills requeridas (debe ser frozenset).
 
    Returns:
        Un float entre 0.0 y 1.0.
    """
    if not skills_oferta:
        return 1.0
 
    todas_las_skills = sorted(skills_candidato | skills_oferta)
    y_true = [1 if s in skills_oferta else 0 for s in todas_las_skills]
    y_pred = [1 if s in skills_candidato else 0 for s in todas_las_skills]
 
    return round(recall_score(y_true, y_pred, zero_division=0), 3)
 


def calcular_match(candidato: Candidato, oferta: Oferta) -> dict:
    """Evalua que tan compatible es un candidato con una oferta.

    Args:
        candidato: el candidato a evaluar.
        oferta: la oferta laboral a evaluar.

    Returns:
        Un diccionario con el score final y el detalle del calculo,
        por ejemplo:
        {
            "candidato_id": 1,
            "candidato_nombre": "Ana Perez",
            "oferta_id": 3,
            "oferta_titulo": "Desarrollador Backend",
            "score": 0.62,
            "similitud_skills": 0.5,
            "cumple_experiencia": True,
        }
    """

    skills_candidato = frozenset(candidato.skills) # convertir set a inmutable para que funcione el memo
    skills_oferta = frozenset(oferta.skills_requeridas)
    similitud = similitud_cobertura_memo(skills_candidato, skills_oferta)

    cumple_experiencia = candidato.anios_experiencia >= oferta.anios_experiencia_min

    score = (similitud * 0.8) + (0.2 if cumple_experiencia else 0.0)

    return {
        "candidato_id": candidato.id,
        "candidato_nombre": candidato.nombre,
        "oferta_id": oferta.id,
        "oferta_titulo": oferta.titulo,
        "score": round(score, 3),
        "similitud_skills": round(similitud, 3),
        "cumple_experiencia": cumple_experiencia,
    }