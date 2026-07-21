
import time

from data_gen import generar_candidatos, generar_ofertas
from batching import procesar_solicitudes_en_lotes
from codigo_ineficiente import (
    generar_candidatos_lista,
    generar_ofertas_lista,
    procesar_solicitudes_sin_optimizaciones,
)

CANTIDAD_CANDIDATOS = 20
CANTIDAD_OFERTAS = 30
TAMANO_LOTE = 10
TOP_N = 3
DELAY_IO_SIMULADO = 0.02


def main():
    print("\n" + "-" * 60)
    print("TIEMPO: version optimizada vs sin optimizar")
    print("-" * 60)

    # Ejecucion optimizada
    inicio = time.perf_counter()
    procesar_solicitudes_en_lotes(
        generar_ofertas(CANTIDAD_OFERTAS, seed=99),
        lambda: generar_candidatos(CANTIDAD_CANDIDATOS, seed=42),
        tam_lote=TAMANO_LOTE,
        top_n=TOP_N,
        delay_io=DELAY_IO_SIMULADO,
    )
    tiempo_optimizado = time.perf_counter() - inicio
    print(f"Version optimizada:   {tiempo_optimizado:.3f} segundos")

    # Ejecucion sin optimizar
    inicio = time.perf_counter()
    print(f"Procesando version sin optimizacion...")
    procesar_solicitudes_sin_optimizaciones(
        generar_candidatos_lista(CANTIDAD_CANDIDATOS, seed=42),
        generar_ofertas_lista(CANTIDAD_OFERTAS, seed=99),
        top_n=TOP_N,
        delay_io=DELAY_IO_SIMULADO,
    )
    tiempo_sin_optimizar = time.perf_counter() - inicio
    print(f"Version sin optimizar: {tiempo_sin_optimizar:.3f} segundos")


if __name__ == "__main__":
    main()
