"""
Concepto aplicado: "Paralelismo para procesar multiples
postulaciones."
"""

import time
from concurrent.futures import ThreadPoolExecutor

from matching import calcular_match


def registrar_postulacion(candidato, oferta, delay_io=0.05):
    """Calcula el match de una postulacion y simula el guardado
    en un sistema externo (base de datos, API, etc.).

    Args:
        candidato: el candidato que se postula.
        oferta: la oferta a la que se postula.
        delay_io: segundos que se simula que tarda el guardado
            (representa la espera de I/O real).

    Returns:
        El resultado de calcular_match (dict con el score).
    """
    resultado = calcular_match(candidato, oferta)

    # Simula la espera de I/O:
    time.sleep(delay_io)

    return resultado


# def procesar_postulaciones_secuencial(pares_candidato_oferta, delay_io=0.05):
#     resultados = []
#     for candidato, oferta in pares_candidato_oferta:
#         resultados.append(registrar_postulacion(candidato, oferta, delay_io))
#     return resultados


def procesar_postulaciones_en_paralelo(pares_candidato_oferta, delay_io=0.05, max_workers=8):
    """Procesa postulaciones en paralelo usando un pool de threads.

    Args:
        pares_candidato_oferta: lista de tuplas (candidato, oferta).
        delay_io: segundos simulados de I/O por postulacion.
        max_workers: cantidad maxima de threads simultaneos.

    Returns:
        Lista de resultados.
    """
    resultados = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(registrar_postulacion, candidato, oferta, delay_io)
            for candidato, oferta in pares_candidato_oferta
        ]
        for future in futures:
            resultados.append(future.result())
    return resultados