"""
matching.py
-----------
Calcula qué tan "compatible" es un candidato con una oferta laboral.

Concepto aplicado:
"IA: algoritmo de recomendacion basado en similitud de perfiles".

Da un numero entre 0 (nada en comun) y 1 (mismas skills exactas).
"""

from models import Candidato, Oferta
from sklearn.metrics import recall_score
from functools import lru_cache

# def similitud_cobertura(skills_candidato: set, skills_oferta: set) -> float:
#     """Calcula que porcentaje de las skills pedidas por la oferta
#     tiene el candidato, usando sklearn.metrics.recall_score.

#     Funcionamiento:
#         - "y_true" (etiquetas verdaderas) = las skills que la oferta
#           pide (1 si la skill esta en skills_oferta, 0 si no).
#         - "y_pred" (prediccion) = las skills que tiene el candidato
#           (1 si esta en skills_candidato, 0 si no).
#         - recall = cuantas de las skills requeridas SI tiene el
#           candidato, sobre el total de skills requeridas.
#           Los "falsos positivos" (skills de mas del candidato)
#           no afectan el recall.

#     Args:
#         skills_candidato: conjunto de skills del candidato.
#         skills_oferta: conjunto de skills requeridas por la oferta.

#     Returns:
#         Un float entre 0.0 y 1.0. Si la oferta no pide skills,
#         devuelve 1.0 (cualquier candidato cumple).
#     """
#     if not skills_oferta:
#         return 1.0

#     universo = sorted(skills_candidato | skills_oferta)
#     y_true = [1 if s in skills_oferta else 0 for s in universo]
#     y_pred = [1 if s in skills_candidato else 0 for s in universo]

#     return round(recall_score(y_true, y_pred, zero_division=0), 3)


@lru_cache(maxsize=10_000)
def similitud_cobertura_memo(skills_candidato: frozenset, skills_oferta: frozenset) -> float:
    """Version memoizada de similitud_cobertura.
 
    Concepto aplicado: "Memoizacion".
 
    Por que frozenset y no set:
        lru_cache guarda internamente un diccionario donde la clave
        son los argumentos de la funcion. Un `set` es mutable, no
        puede ser clave de diccionario (no es hashable). `frozenset`
        es la version inmutable de un set, por eso la usamos aca.
 
    La logica de calculo es identica a similitud_cobertura(). Lo
    unico que cambia es que, si esta funcion ya fue llamada antes
    con exactamente el mismo par de conjuntos de skills, el
    resultado se devuelve directo desde el cache, sin volver a
    calcular el recall.
 
    Args:
        skills_candidato: skills del candidato (debe ser frozenset).
        skills_oferta: skills requeridas (debe ser frozenset).
 
    Returns:
        Un float entre 0.0 y 1.0.
    """
    if not skills_oferta:
        return 1.0
 
    universo = sorted(skills_candidato | skills_oferta)
    y_true = [1 if s in skills_oferta else 0 for s in universo]
    y_pred = [1 if s in skills_candidato else 0 for s in universo]
 
    return round(recall_score(y_true, y_pred, zero_division=0), 3)
 


def calcular_match(candidato: Candidato, oferta: Oferta) -> dict:
    """Evalua que tan compatible es un candidato con una oferta.

    Combina dos factores:
        - Similitud de skills (Jaccard), con peso 0.8.
        - Cumplimiento del minimo de experiencia, con peso 0.2.

    Args:
        candidato: el candidato a evaluar.
        oferta: la oferta laboral a evaluar.

    Returns:
        Un diccionario con el score final y el detalle del calculo,
        por ejemplo:
        {
            "candidato_id": 1,
            "oferta_id": 3,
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
        "oferta_id": oferta.id,
        "score": round(score, 3),
        "similitud_skills": round(similitud, 3),
        "cumple_experiencia": cumple_experiencia,
    }




def mejores_ofertas_para(candidato: Candidato, ofertas: list, top_n: int = 3) -> list:
    """Devuelve las `top_n` ofertas mas compatibles para un candidato.

    Args:
        candidato: el candidato a evaluar.
        ofertas: lista de ofertas disponibles.
        top_n: cuantos resultados devolver como maximo.

    Returns:
        Lista de dicts (resultado de calcular_match), ordenada de
        mayor a menor score.
    """
    resultados = [calcular_match(candidato, oferta) for oferta in ofertas]
    resultados.sort(key=lambda r: r["score"], reverse=True)
    return resultados[:top_n]



def mejores_candidatos_para(oferta: Oferta, candidatos: list, top_n: int = 3) -> list:
    """Devuelve los `top_n` candidatos mas compatibles para una
    oferta (solicitud de una empresa).
 
    Es el "reverso" de mejores_ofertas_para: en vez de buscar
    ofertas para un candidato, busca candidatos para una oferta.
    Se usa para el batching de solicitudes de empresas (paso 6).
 
    Args:
        oferta: la oferta/solicitud de la empresa a evaluar.
        candidatos: lista de candidatos disponibles.
        top_n: cuantos resultados devolver como maximo.
 
    Returns:
        Lista de dicts (resultado de calcular_match), ordenada de
        mayor a menor score.
    """
    resultados = [calcular_match(candidato, oferta) for candidato in candidatos]
    resultados.sort(key=lambda r: r["score"], reverse=True)
    return resultados[:top_n]