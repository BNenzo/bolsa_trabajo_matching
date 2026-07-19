"""
test_matching.py
-----------------
Tests para mejores_ofertas_para (y calcular_match, del que depende).
"""

from models import Candidato, Oferta
from matching import mejores_ofertas_para


def _candidato(skills, anios_experiencia=3):
    return Candidato(1, "Ana Gomez", "Cordoba", set(skills), anios_experiencia)


def _oferta(id_, skills, anios_experiencia_min=0):
    return Oferta(id_, "Acme", "Backend Developer", "Cordoba", set(skills), anios_experiencia_min)


def test_ordena_de_mayor_a_menor_score():
    candidato = _candidato({"python", "sql", "docker"})
    ofertas = [
        _oferta(1, {"react", "javascript"}),          # sin match
        _oferta(2, {"python", "sql"}),                 # match parcial alto
        _oferta(3, {"python", "sql", "docker"}),        # match total
    ]

    resultados = mejores_ofertas_para(candidato, ofertas)

    scores = [r["score"] for r in resultados]
    assert scores == sorted(scores, reverse=True)
    assert resultados[0]["oferta_id"] == 3


def test_respeta_top_n():
    candidato = _candidato({"python"})
    ofertas = [_oferta(i, {"python"}) for i in range(5)]

    resultados = mejores_ofertas_para(candidato, ofertas, top_n=2)

    assert len(resultados) == 2


def test_top_n_mayor_a_cantidad_de_ofertas_no_falla():
    candidato = _candidato({"python"})
    ofertas = [_oferta(1, {"python"})]

    resultados = mejores_ofertas_para(candidato, ofertas, top_n=10)

    assert len(resultados) == 1


def test_lista_de_ofertas_vacia_devuelve_lista_vacia():
    candidato = _candidato({"python"})

    resultados = mejores_ofertas_para(candidato, [])

    assert resultados == []


def test_cada_resultado_tiene_las_claves_esperadas():
    candidato = _candidato({"python", "sql"}, anios_experiencia=2)
    ofertas = [_oferta(1, {"python"}, anios_experiencia_min=1)]

    resultados = mejores_ofertas_para(candidato, ofertas)

    claves_esperadas = {
        "candidato_id",
        "oferta_id",
        "score",
        "similitud_skills",
        "cumple_experiencia",
    }
    assert set(resultados[0].keys()) == claves_esperadas
