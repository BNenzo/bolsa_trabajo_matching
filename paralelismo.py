"""
paralelismo.py
---------------
Procesa multiples postulaciones (pares candidato-oferta) en
paralelo, usando ThreadPoolExecutor.

Concepto aplicado: "Paralelismo para procesar multiples
postulaciones."

Por que threads y no otra cosa:
    Python tiene el GIL (Global Interpreter Lock): dos threads no
    pueden ejecutar bytecode de Python al mismo tiempo. Por eso
    ThreadPoolExecutor no acelera tareas de CPU pura (para eso
    serviria ProcessPoolExecutor). Pero SI acelera tareas que
    esperan algo externo (I/O): una consulta a una base de datos,
    una llamada a una API, escribir en disco, etc. Mientras un
    thread esta "esperando", el GIL se libera y otro thread puede
    avanzar.

    En una postulacion real, ademas de calcular el matching (CPU),
    normalmente hay que GUARDAR la postulacion en algun lado (base
    de datos, API de notificaciones a la empresa, etc.) - eso es
    I/O, y ahi es donde el paralelismo con threads da beneficio
    real. Por eso simulamos esa espera con time.sleep().
"""

import time
from concurrent.futures import ThreadPoolExecutor

from matching_deprecated import calcular_match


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

    # Simula la espera de I/O: guardar en base de datos, notificar
    # a la empresa por email, etc. Durante este sleep, el GIL se
    # libera y otros threads pueden trabajar.
    time.sleep(delay_io)

    return resultado


def procesar_postulaciones_secuencial(pares_candidato_oferta, delay_io=0.05):
    """Procesa postulaciones una por una, en orden.

    Args:
        pares_candidato_oferta: lista de tuplas (candidato, oferta).
        delay_io: segundos simulados de I/O por postulacion.

    Returns:
        Lista de resultados (uno por postulacion).
    """
    resultados = []
    for candidato, oferta in pares_candidato_oferta:
        resultados.append(registrar_postulacion(candidato, oferta, delay_io))
    return resultados


def procesar_postulaciones_en_paralelo(pares_candidato_oferta, delay_io=0.05, max_workers=8):
    """Procesa postulaciones en paralelo usando un pool de threads.

    Args:
        pares_candidato_oferta: lista de tuplas (candidato, oferta).
        delay_io: segundos simulados de I/O por postulacion.
        max_workers: cantidad maxima de threads simultaneos.

    Returns:
        Lista de resultados (uno por postulacion). El orden puede
        no coincidir exactamente con el de entrada, porque las
        postulaciones terminan en momentos distintos.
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