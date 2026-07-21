from models import Candidato, Oferta
from batching import generar_lotes, procesar_lote_solicitudes, procesar_solicitudes_en_lotes


def test_generar_lotes_agrupa_en_tamano_exacto():
    lotes = list(generar_lotes(range(6), tam_lote=2))
    assert lotes == [[0, 1], [2, 3], [4, 5]]


def test_generar_lotes_ultimo_lote_incompleto():
    lotes = list(generar_lotes(range(5), tam_lote=2))
    assert lotes == [[0, 1], [2, 3], [4]]


def test_generar_lotes_iterable_vacio():
    assert list(generar_lotes([], tam_lote=3)) == []


def _candidatos():
    return [
        Candidato(id=1, nombre="Ana", ubicacion="CABA", skills={"python"}, anios_experiencia=3),
        Candidato(id=2, nombre="Beto", ubicacion="CABA", skills={"python", "sql"}, anios_experiencia=1),
    ]


def _ofertas():
    return [
        Oferta(
            id=10,
            empresa="Acme",
            titulo="Dev",
            ubicacion="CABA",
            skills_requeridas={"python", "sql"},
            anios_experiencia_min=2,
        ),
        Oferta(
            id=20,
            empresa="Beta",
            titulo="QA",
            ubicacion="CABA",
            skills_requeridas={"python"},
            anios_experiencia_min=0,
        ),
    ]


def test_procesar_lote_solicitudes_agrupa_por_oferta_y_respeta_top_n():
    resultados = procesar_lote_solicitudes(
        _ofertas(), _candidatos, top_n=1, delay_io=0
    )

    assert set(resultados.keys()) == {10, 20}
    assert len(resultados[10]) == 1
    assert len(resultados[20]) == 1


def test_procesar_lote_solicitudes_ordena_por_score_descendente():
    resultados = procesar_lote_solicitudes(
        _ofertas(), _candidatos, top_n=2, delay_io=0
    )

    scores_oferta_10 = [r["score"] for r in resultados[10]]
    assert scores_oferta_10 == sorted(scores_oferta_10, reverse=True)
    assert resultados[10][0]["candidato_id"] == 2


def test_procesar_solicitudes_en_lotes_combina_todos_los_lotes():
    resultados = procesar_solicitudes_en_lotes(
        iter(_ofertas()), _candidatos, tam_lote=1, top_n=2, delay_io=0
    )

    assert set(resultados.keys()) == {10, 20}
    assert len(resultados[10]) == 2
    assert len(resultados[20]) == 2
