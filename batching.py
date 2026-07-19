"""
batching.py
-----------
Procesa candidatos en lotes (batches) en vez de uno por uno o todos
juntos.

Concepto aplicado: "Batching para procesar varias consultas de rutas
de forma eficiente" (adaptado: batching de candidatos contra el
catalogo de ofertas).

Por que batching:
    - Procesar de a UNO: mucho overhead repetido por cada candidato
      (por ejemplo, si hubiera una consulta a base de datos o a una
      API por candidato, se pagaria ese costo miles de veces).
    - Procesar TODOS juntos: hay que tener todos los candidatos en
      memoria al mismo tiempo, lo cual no escala si son millones.
    - Batching: punto medio. Se agrupan en lotes de tamano fijo y se
      procesa lote por lote, sin perder los beneficios del generador
      (nunca se acumulan TODOS los candidatos en memoria, solo un
      lote a la vez).

Sobre `candidatos_factory` (ofertas x candidatos, en paralelo):
    El cruce oferta-candidato necesita recorrer TODOS los candidatos
    por cada oferta del lote, y esto se repite para cada lote de
    ofertas. Un generador comun se agota a la primera pasada, asi
    que no sirve para eso. Por eso `candidatos` no se recibe como
    lista ni como generador, sino como "factory": una funcion sin
    argumentos que, cada vez que se la llama, devuelve un generador
    NUEVO (ej: `lambda: generar_candidatos(N, seed=42)`).

    Con esto, tanto ofertas como candidatos se recorren de forma
    lazy: las ofertas se consumen una sola vez, en lotes acotados
    por `tam_lote`; los candidatos se vuelven a "transmitir" desde
    cero en cada cruce, pero nunca quedan guardados como una lista
    completa y persistente durante toda la corrida del programa.
    Es el mismo patron que usan las bases de datos para hacer un
    join sin cargar ambas tablas enteras en RAM (block nested loop
    join): una tabla se recorre en bloques, la otra se vuelve a
    escanear por cada bloque.
"""

from matching_deprecated import mejores_ofertas_para, mejores_candidatos_para
from paralelismo import procesar_postulaciones_en_paralelo

def generar_lotes(iterable, tam_lote):
    """Agrupa los elementos de un iterable (por ejemplo, un
    generador de candidatos) en listas de tamano `tam_lote`.

    Esta funcion tambien es un generador: no arma todos los lotes
    de una, los va produciendo a medida que se los piden.

    Args:
        iterable: cualquier iterable (lista, generador, etc.).
        tam_lote: cuantos elementos entran en cada lote.

    Yields:
        list: un lote con hasta `tam_lote` elementos. El ultimo
            lote puede tener menos elementos si no alcanza para
            completar el tamano exacto.
    """
    lote_actual = []

    for elemento in iterable:
        lote_actual.append(elemento)
        if len(lote_actual) == tam_lote:
            yield lote_actual
            lote_actual = []

    # Si quedaron elementos sueltos sin llegar a completar un lote,
    # los entregamos igual (ultimo lote, mas chico).
    if lote_actual:
        yield lote_actual


# ENCONTRAR MEJOR OFERTA PARA CANDIDATO
def procesar_lote(lote_candidatos, ofertas, top_n=3):
    """Calcula el ranking de mejores ofertas para cada candidato
    de un lote.

    Args:
        lote_candidatos: lista de candidatos (un lote).
        ofertas: catalogo de ofertas disponibles.
        top_n: cuantas ofertas devolver por candidato.

    Returns:
        Un diccionario {candidato_id: lista_de_resultados}.
    """
    resultados_lote = {}
    for candidato in lote_candidatos:
        resultados_lote[candidato.id] = mejores_ofertas_para(
            candidato, ofertas, top_n=top_n
        )
    return resultados_lote


def procesar_candidatos_en_lotes(candidatos, ofertas, tam_lote=10, top_n=3):
    """Procesa un conjunto (potencialmente muy grande) de candidatos
    en lotes, calculando el matching contra las ofertas para cada
    uno.

    Args:
        candidatos: iterable (o generador) de candidatos.
        ofertas: catalogo de ofertas disponibles.
        tam_lote: cuantos candidatos procesar por lote.
        top_n: cuantas ofertas devolver por candidato.

    Returns:
        Un diccionario {candidato_id: lista_de_resultados} con
        TODOS los candidatos procesados, sin importar en cuantos
        lotes se hayan dividido.
    """
    resultados_totales = {}
    numero_lote = 0

    for lote in generar_lotes(candidatos, tam_lote):
        numero_lote += 1
        print(f"Procesando lote {numero_lote} ({len(lote)} candidatos)...")
        resultados_lote = procesar_lote(lote, ofertas, top_n=top_n)
        resultados_totales.update(resultados_lote)

    return resultados_totales




# ENCONTRAR MEJOR CANDIDATO PARA LA OFERTA
def procesar_lote_solicitudes(lote_ofertas, candidatos_factory, top_n=3, delay_io=0.0, max_workers=8):
    """Calcula el ranking de mejores candidatos para cada solicitud
    (oferta) de empresa de un lote, procesando todas las
    postulaciones del lote EN PARALELO.

    Args:
        lote_ofertas: lista de ofertas/solicitudes (un lote).
        candidatos_factory: funcion sin argumentos que, al llamarla,
            devuelve un generador nuevo de candidatos (ver docstring
            del modulo). Se llama una vez por cada oferta del lote,
            para poder recorrer todos los candidatos por cada una
            sin tener que guardarlos como lista.
        top_n: cuantos candidatos devolver por oferta.
        delay_io: segundos simulados de I/O por postulacion (0 para
            desactivar la simulacion y correr mas rapido).
        max_workers: cantidad maxima de threads simultaneos.

    Returns:
        Un diccionario {oferta_id: lista_de_resultados}.
    """
    # Armamos TODAS las postulaciones (pares candidato-oferta) del
    # lote de una: cada oferta del lote, cruzada con cada candidato.
    # `candidatos_factory()` se llama de nuevo por cada oferta porque
    # un generador se agota despues de recorrerlo una vez.
    pares = [
        (candidato, oferta)
        for oferta in lote_ofertas
        for candidato in candidatos_factory()
    ]

    # Las resolvemos todas en paralelo, no una por una.
    resultados_planos = procesar_postulaciones_en_paralelo(
        pares, delay_io=delay_io, max_workers=max_workers
    )

    # Agrupamos los resultados por oferta_id y nos quedamos con el
    # top_n de cada una.
    resultados_lote = {oferta.id: [] for oferta in lote_ofertas}


    for resultado in resultados_planos:
        resultados_lote[resultado["oferta_id"]].append(resultado)
 
    for oferta_id in resultados_lote:
        resultados_lote[oferta_id].sort(key=lambda r: r["score"], reverse=True)
        resultados_lote[oferta_id] = resultados_lote[oferta_id][:top_n]
 
    return resultados_lote
 
 
def procesar_solicitudes_en_lotes(ofertas, candidatos_factory, tam_lote=10, top_n=3, delay_io=0.0):
    """Procesa un conjunto de solicitudes
    de empresas en lotes, calculando los mejores candidatos para
    cada una. Dentro de cada lote, las postulaciones se resuelven
    en paralelo.

    Args:
        ofertas: iterable (o generador) de ofertas/solicitudes. Se
            recorre una sola vez, en lotes de a `tam_lote`.
        candidatos_factory: funcion sin argumentos que devuelve un
            generador nuevo de candidatos cada vez que se la llama
            (ver docstring del modulo). Se re-crea el generador por
            cada oferta procesada, en vez de guardar los candidatos
            en una lista.
        tam_lote: cuantas solicitudes procesar por lote.
        top_n: cuantos candidatos devolver por oferta.
        delay_io: segundos simulados de I/O por postulacion.

    Returns:
        Un diccionario {oferta_id: lista_de_resultados} con TODAS
        las solicitudes procesadas, sin importar en cuantos lotes
        se hayan dividido.
    """
    resultados_totales = {}
    numero_lote = 0

    for lote in generar_lotes(ofertas, tam_lote):
        numero_lote += 1
        print(f"Procesando lote {numero_lote} ({len(lote)} solicitudes de empresas, en paralelo)...")
        resultados_lote = procesar_lote_solicitudes(
            lote, candidatos_factory, top_n=top_n, delay_io=delay_io
        )
        resultados_totales.update(resultados_lote)

    return resultados_totales