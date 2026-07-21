from codigo_ineficiente import (
    generar_candidatos_lista,
    generar_ofertas_lista,
    procesar_solicitudes_sin_optimizaciones,
)


CANTIDAD_CANDIDATOS = 20
CANTIDAD_OFERTAS = 30
TOP_N = 3
DELAY_IO_SIMULADO = 0.02


def main():
    procesar_solicitudes_sin_optimizaciones(
        generar_candidatos_lista(CANTIDAD_CANDIDATOS, seed=42),
        generar_ofertas_lista(CANTIDAD_OFERTAS, seed=99),
        top_n=TOP_N,
        delay_io=DELAY_IO_SIMULADO,
    )


if __name__ == "__main__":
    main()
