"""
main.py
-------
Punto de entrada del proyecto. Orquesta todo el pipeline:

    generadores -> batching -> paralelismo -> memoizacion (IA/matching)

Correr con:
    python3 main.py
"""

import time

from data_gen import generar_candidatos, generar_ofertas
from batching import procesar_solicitudes_en_lotes
from matching_deprecated import similitud_cobertura_memo, mejores_ofertas_para


# --- Configuracion general (ajustar aca para probar distintos tamanos) ---
CANTIDAD_CANDIDATOS = 5
CANTIDAD_OFERTAS = 2
TAMANO_LOTE = 2
TOP_N = 3
DELAY_IO_SIMULADO = 0.02  # segundos, simula guardar cada postulacion


def mostrar_resultado(oferta_id, resultados):
    """Imprime el ranking de una oferta de forma legible."""
    print(f"\nOferta #{oferta_id} - mejores candidatos:")
    if not resultados:
        print("  (sin candidatos evaluados)")
        return
    for r in resultados:
        print(
            f"  Candidato #{r['candidato_id']} -> score={r['score']} "
            f"(skills={r['similitud_skills']}, "
            f"experiencia_ok={r['cumple_experiencia']})"
        )


def main():
    print("=" * 60)
    print("SIMULADOR DE BOLSA DE TRABAJO - MATCHING INTELIGENTE")
    print("=" * 60)

    # 1. Generar datos de prueba (generadores, paso 2)
    # Ni candidatos ni ofertas se materializan en una lista completa:
    # - ofertas se deja como GENERADOR (se recorre una sola vez, en
    #   lotes, dentro del batching).
    # - candidatos se deja como FACTORY (una funcion que devuelve un
    #   generador nuevo cada vez que se la llama), porque hace falta
    #   recorrer todos los candidatos una vez por cada oferta del
    #   lote, y un generador comun solo se puede recorrer una vez.
    print(f"\nGenerando {CANTIDAD_CANDIDATOS} candidatos y {CANTIDAD_OFERTAS} ofertas (de forma lazy)...")
    candidatos_factory = lambda: generar_candidatos(CANTIDAD_CANDIDATOS, seed=42)
    ofertas_generador = generar_ofertas(CANTIDAD_OFERTAS, seed=99)

    # 2. Procesar todas las solicitudes de empresas en lotes,
    #    resolviendo las postulaciones de cada lote en paralelo
    #    (batching + paralelismo + memoizacion, todo integrado)
    print(f"\nProcesando solicitudes en lotes de {TAMANO_LOTE}...\n")
    inicio = time.perf_counter()

    resultados = procesar_solicitudes_en_lotes(
        ofertas_generador,
        candidatos_factory,
        tam_lote=TAMANO_LOTE,
        top_n=TOP_N,
        delay_io=DELAY_IO_SIMULADO,
    )
    tiempo_total = time.perf_counter() - inicio

    # 3. Mostrar resultados de algunas ofertas de ejemplo
    print("\n" + "-" * 60)
    print("RESULTADOS (muestra de las primeras 3 ofertas)")
    print("-" * 60)
    for oferta_id in list(resultados.keys())[:3]:
        mostrar_resultado(oferta_id, resultados[oferta_id])

    # 4. Metricas finales
    print("\n" + "-" * 60)
    print("METRICAS")
    print("-" * 60)
    print(f"Solicitudes (ofertas) procesadas: {len(resultados)}")
    print(f"Tiempo total: {tiempo_total:.2f} segundos")
    print(f"Cache de similitud (memoizacion): {similitud_cobertura_memo.cache_info()}")

    # 5. Ejemplo extra: consulta desde el punto de vista de UN candidato
    #    (regeneramos ofertas y candidatos con la misma seed: el
    #    generador de ofertas original ya se consumio enteramente en
    #    el batching, y candidatos_factory() siempre entrega un
    #    generador nuevo)
    print("\n" + "-" * 60)
    print("EJEMPLO: mejores ofertas para el candidato #1")
    print("-" * 60)
    ofertas_para_ejemplo = generar_ofertas(CANTIDAD_OFERTAS, seed=99)
    candidato_ejemplo = next(candidatos_factory())
    print(f"Candidato: {candidato_ejemplo}")
    for r in mejores_ofertas_para(candidato_ejemplo, ofertas_para_ejemplo, top_n=TOP_N):
        print(f"  Oferta #{r['oferta_id']} -> score={r['score']}")


if __name__ == "__main__":
    main()