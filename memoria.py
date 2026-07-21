from memory_profiler import memory_usage

from data_gen import generar_candidatos
from codigo_ineficiente import (
    generar_candidatos_lista,
)


CANTIDAD_CANDIDATOS = 20
CANTIDAD_OFERTAS = 30
TAMANO_LOTE = 10
TOP_N = 3
DELAY_IO_SIMULADO = 0.02
CANDIDATOS_PARA_MEMORIA = 300_000


def main():
    print("\n" + "-" * 60)
    print("MEMORIA: lista completa vs generador (solo generacion de datos)")
    print("-" * 60)

    def construir_lista_candidatos():
        return generar_candidatos_lista(CANDIDATOS_PARA_MEMORIA, seed=42)

    def consumir_generador_candidatos():
        for _ in generar_candidatos(CANDIDATOS_PARA_MEMORIA, seed=42):
            pass

    mem_lista = memory_usage((construir_lista_candidatos, (), {}))
    mem_generador = memory_usage((consumir_generador_candidatos, (), {}))
    print(f"Lista completa ({CANDIDATOS_PARA_MEMORIA} candidatos): pico {max(mem_lista):.2f} MiB")
    print(f"Generador (yield, mismo N): pico {max(mem_generador):.2f} MiB")


if __name__ == "__main__":
    main()
