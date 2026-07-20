"""
Concepto aplicado: "Estructuras de datos adecuadas (indices)".
"""


def construir_indice_por_ubicacion(elementos):
    """Arma un indice {ubicacion: [elementos]}.

    Args:
        elementos: iterable de candidatos u ofertas.

    Returns:
        dict donde cada clave es una ubicacion y el valor es la
        lista de elementos que estan en esa ubicacion.
    """
    indice = {}
    for elemento in elementos:
        indice.setdefault(elemento.ubicacion, []).append(elemento)
    return indice


def construir_indice_skills_candidatos(candidatos):
    """Arma un indice invertido {skill: [candidatos]}.

    Args:
        candidatos: iterable de candidatos.

    Returns:
        dict donde cada clave es una skill y el valor es la lista
        de candidatos que la tienen.
    """
    indice = {}

    for candidato in candidatos:
        for skill in candidato.skills:
            indice.setdefault(skill, []).append(candidato)
    return indice


def construir_indice_skills_ofertas(ofertas):
    """Arma un indice invertido {skill: [ofertas]}.

    Args:
        ofertas: iterable de ofertas.

    Returns:
        dict donde cada clave es una skill requerida y el valor es
        la lista de ofertas que la piden.
    """
    indice = {}
    for oferta in ofertas:
        for skill in oferta.skills_requeridas:
            indice.setdefault(skill, []).append(oferta)
    return indice
