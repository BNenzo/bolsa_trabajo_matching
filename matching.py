"""
matching.py
-----------
Calcula qué tan "compatible" es un candidato con una oferta laboral.

Concepto aplicado: "Optimizacion algoritmica" + "IA: algoritmo de
recomendacion basado en similitud de perfiles".

Usamos similitud de Jaccard entre el conjunto de skills del candidato
y el conjunto de skills requeridas por la oferta:

    Jaccard(A, B) = |A interseccion B| / |A union B|

Da un numero entre 0 (nada en comun) y 1 (mismas skills exactas).
Es un algoritmo simple, clasico de sistemas de recomendacion, y
barato de calcular porque las operaciones de interseccion/union
sobre sets en Python son muy eficientes.
"""

from functools import lru_cache
from models import Candidato, Oferta


def similitud_jaccard(skills_a: set, skills_b: set) -> float:
    """Calcula la similitud de Jaccard entre dos conjuntos de skills.

    Args:
        skills_a: primer conjunto de skills.
        skills_b: segundo conjunto de skills.

    Returns:
        Un float entre 0.0 y 1.0. Si ambos conjuntos estan vacios,
        devuelve 0.0 para evitar division por cero.
    """
    if not skills_a and not skills_b:
        return 0.0

    interseccion = skills_a & skills_b
    union = skills_a | skills_b

    return len(interseccion) / len(union)


@lru_cache(maxsize=10_000)
def similitud_jaccard_memo(skills_a: frozenset, skills_b: frozenset) -> float:
    """Version memoizada de similitud_jaccard.

    Concepto aplicado: "Memoizacion".

    Por que frozenset y no set:
        `lru_cache` guarda un diccionario interno donde la clave son
        los argumentos de la funcion. Para que algo sea clave de un
        diccionario, tiene que ser *hashable* (inmutable). Un `set`
        normal es mutable -> no es hashable -> no se puede usar como
        clave. `frozenset` es la version inmutable de un set, por
        eso la usamos aca.

    La logica del calculo es identica a similitud_jaccard(). Lo unico
    que cambia es que, si esta funcion ya fue llamada antes con
    exactamente el mismo par de conjuntos de skills, el resultado
    se devuelve directo desde el cache, sin volver a calcular la
    interseccion/union.

    Args:
        skills_a: primer conjunto de skills (debe ser frozenset).
        skills_b: segundo conjunto de skills (debe ser frozenset).

    Returns:
        Un float entre 0.0 y 1.0.
    """
    if not skills_a and not skills_b:
        return 0.0

    interseccion = skills_a & skills_b
    union = skills_a | skills_b

    return len(interseccion) / len(union)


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
    # Usamos la version memoizada: convertimos los sets a frozenset
    # porque lru_cache necesita argumentos hashables (inmutables).
    skills_candidato = frozenset(candidato.skills)
    skills_oferta = frozenset(oferta.skills_requeridas)
    similitud = similitud_jaccard_memo(skills_candidato, skills_oferta)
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
