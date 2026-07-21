from models import Candidato, Oferta
from paralelismo import registrar_postulacion, procesar_postulaciones_en_paralelo


def _par(candidato_id, oferta_id, skills_candidato, skills_oferta):
    candidato = Candidato(
        id=candidato_id, nombre=f"C{candidato_id}", ubicacion="CABA", skills=skills_candidato
    )
    oferta = Oferta(
        id=oferta_id,
        empresa="Acme",
        titulo="Dev",
        ubicacion="CABA",
        skills_requeridas=skills_oferta,
    )
    return candidato, oferta


def test_registrar_postulacion_devuelve_resultado_de_match():
    candidato, oferta = _par(1, 1, {"python"}, {"python"})

    resultado = registrar_postulacion(candidato, oferta, delay_io=0)

    assert resultado["candidato_id"] == 1
    assert resultado["oferta_id"] == 1
    assert resultado["score"] == 1.0


def test_procesar_postulaciones_en_paralelo_devuelve_todos_los_resultados_en_orden():
    pares = [
        _par(1, 1, {"python"}, {"python"}),
        _par(2, 1, {"java"}, {"python"}),
        _par(3, 1, {"python", "sql"}, {"python"}),
    ]

    resultados = procesar_postulaciones_en_paralelo(pares, delay_io=0)

    assert len(resultados) == 3
    assert [r["candidato_id"] for r in resultados] == [1, 2, 3]


def test_procesar_postulaciones_en_paralelo_lista_vacia():
    assert procesar_postulaciones_en_paralelo([], delay_io=0) == []
