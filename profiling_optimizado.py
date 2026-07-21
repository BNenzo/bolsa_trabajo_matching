from data_gen import generar_candidatos, generar_ofertas
from batching import procesar_solicitudes_en_lotes


CANTIDAD_CANDIDATOS = 20
CANTIDAD_OFERTAS = 30
TAMANO_LOTE = 10
TOP_N = 3
DELAY_IO_SIMULADO = 0.02


def main():
    procesar_solicitudes_en_lotes(
        generar_ofertas(CANTIDAD_OFERTAS, seed=99),
        lambda: generar_candidatos(CANTIDAD_CANDIDATOS, seed=42),
        tam_lote=TAMANO_LOTE,
        top_n=TOP_N,
        delay_io=DELAY_IO_SIMULADO,
    )


if __name__ == "__main__":
    main()
