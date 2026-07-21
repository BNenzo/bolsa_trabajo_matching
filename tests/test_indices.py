from models import Candidato, Oferta
from indices import (
    construir_indice_por_ubicacion,
    construir_indice_skills_candidatos,
    construir_indice_skills_ofertas,
)


def _candidatos():
    return [
        Candidato(id=1, nombre="Ana", ubicacion="CABA", skills={"python", "sql"}),
        Candidato(id=2, nombre="Beto", ubicacion="Cordoba", skills={"java"}),
        Candidato(id=3, nombre="Cami", ubicacion="CABA", skills={"python"}),
    ]


def _ofertas():
    return [
        Oferta(id=1, empresa="A", titulo="Dev", ubicacion="CABA", skills_requeridas={"python"}),
        Oferta(id=2, empresa="B", titulo="QA", ubicacion="Rosario", skills_requeridas={"java", "sql"}),
    ]


def test_indice_por_ubicacion_agrupa_correctamente():
    indice = construir_indice_por_ubicacion(_candidatos())

    assert set(indice.keys()) == {"CABA", "Cordoba"}
    assert [c.id for c in indice["CABA"]] == [1, 3]
    assert [c.id for c in indice["Cordoba"]] == [2]


def test_indice_por_ubicacion_iterable_vacio():
    assert construir_indice_por_ubicacion([]) == {}


def test_indice_skills_candidatos_es_invertido():
    indice = construir_indice_skills_candidatos(_candidatos())

    assert set(indice.keys()) == {"python", "sql", "java"}
    assert {c.id for c in indice["python"]} == {1, 3}
    assert [c.id for c in indice["sql"]] == [1]
    assert [c.id for c in indice["java"]] == [2]


def test_indice_skills_ofertas_es_invertido():
    indice = construir_indice_skills_ofertas(_ofertas())

    assert set(indice.keys()) == {"python", "java", "sql"}
    assert [o.id for o in indice["python"]] == [1]
    assert {o.id for o in indice["sql"]} == {2}
