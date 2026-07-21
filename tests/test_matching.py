from models import Candidato, Oferta
from matching import similitud_cobertura_memo, calcular_match


def test_similitud_sin_skills_requeridas_es_maxima():
    assert similitud_cobertura_memo(frozenset({"python"}), frozenset()) == 1.0
    assert similitud_cobertura_memo(frozenset(), frozenset()) == 1.0


def test_similitud_match_perfecto():
    skills = frozenset({"python", "sql"})
    assert similitud_cobertura_memo(skills, skills) == 1.0


def test_similitud_match_parcial():
    skills_candidato = frozenset({"python"})
    skills_oferta = frozenset({"python", "sql"})
    assert similitud_cobertura_memo(skills_candidato, skills_oferta) == 0.5


def test_similitud_sin_coincidencias():
    skills_candidato = frozenset({"java"})
    skills_oferta = frozenset({"python", "sql"})
    assert similitud_cobertura_memo(skills_candidato, skills_oferta) == 0.0


def test_similitud_memoiza_resultados():
    similitud_cobertura_memo.cache_clear()
    skills_candidato = frozenset({"python"})
    skills_oferta = frozenset({"python"})

    similitud_cobertura_memo(skills_candidato, skills_oferta)
    info_despues_primera = similitud_cobertura_memo.cache_info()

    similitud_cobertura_memo(skills_candidato, skills_oferta)
    info_despues_segunda = similitud_cobertura_memo.cache_info()

    assert info_despues_primera.misses == 1
    assert info_despues_segunda.hits == 1


def test_calcular_match_incluye_datos_de_candidato_y_oferta():
    candidato = Candidato(
        id=1,
        nombre="Ana Perez",
        ubicacion="CABA",
        skills={"python", "sql"},
        anios_experiencia=3,
    )
    oferta = Oferta(
        id=3,
        empresa="Acme",
        titulo="Backend Dev",
        ubicacion="CABA",
        skills_requeridas={"python"},
        anios_experiencia_min=2,
    )

    resultado = calcular_match(candidato, oferta)

    assert resultado["candidato_id"] == 1
    assert resultado["candidato_nombre"] == "Ana Perez"
    assert resultado["oferta_id"] == 3
    assert resultado["oferta_titulo"] == "Backend Dev"
    assert resultado["similitud_skills"] == 1.0
    assert resultado["cumple_experiencia"] is True
    assert resultado["score"] == 1.0


def test_calcular_match_no_cumple_experiencia_penaliza_score():
    candidato = Candidato(
        id=1, nombre="Ana", ubicacion="CABA", skills={"python"}, anios_experiencia=1
    )
    oferta = Oferta(
        id=2,
        empresa="Acme",
        titulo="Dev",
        ubicacion="CABA",
        skills_requeridas={"python"},
        anios_experiencia_min=5,
    )

    resultado = calcular_match(candidato, oferta)

    assert resultado["cumple_experiencia"] is False
    # score = similitud(1.0) * 0.8 + 0.0 (no cumple experiencia)
    assert resultado["score"] == 0.8
