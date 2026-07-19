"""
app.py
------
Interfaz grafica (Streamlit) del simulador de bolsa de trabajo.

Concepto aplicado: "Interfaz Grafica".

Es una capa fina sobre el pipeline que ya existe en el proyecto
(generadores -> batching -> paralelismo -> memoizacion): no
reimplementa logica de matching, solo la expone con controles
interactivos y tablas.

Correr con:
    streamlit run app.py
"""

import time

import pandas as pd
import streamlit as st

from data_gen import generar_candidatos, generar_ofertas
from batching import procesar_solicitudes_en_lotes
from matching_deprecated import similitud_cobertura_memo, mejores_ofertas_para


st.set_page_config(page_title="Bolsa de Trabajo - Matching", layout="wide")
st.title("Simulador de Bolsa de Trabajo con Matching Inteligente")
st.caption(
    "Generadores lazy -> batching de solicitudes de empresas -> "
    "paralelismo de postulaciones -> memoizacion de similitud."
)

with st.sidebar:
    st.header("Parametros")
    cantidad_candidatos = st.number_input("Cantidad de candidatos", 1, 5000, 50)
    cantidad_ofertas = st.number_input("Cantidad de ofertas", 1, 500, 10)
    tam_lote = st.number_input("Tamano de lote (ofertas)", 1, 100, 5)
    top_n = st.number_input("Top N candidatos por oferta", 1, 20, 3)
    delay_io = st.slider("Delay de I/O simulado por postulacion (s)", 0.0, 0.1, 0.02, 0.01)
    seed_candidatos = st.number_input("Seed candidatos", value=42)
    seed_ofertas = st.number_input("Seed ofertas", value=99)
    procesar = st.button("Generar y procesar", type="primary")

if "resultados" not in st.session_state:
    st.session_state.resultados = None
    st.session_state.tiempo = None
    st.session_state.candidatos_preview = None
    st.session_state.ofertas_preview = None

# Se define siempre (no solo cuando se aprieta el boton), porque
# Streamlit re-ejecuta el script entero en cada interaccion y la
# necesitamos disponible mas abajo, en el buscador por candidato.
candidatos_factory = lambda: generar_candidatos(cantidad_candidatos, seed=seed_candidatos)

if procesar:
    # Ni candidatos ni ofertas se materializan enteros: ofertas es un
    # generador que se consume una sola vez (en lotes) y candidatos
    # se pasa como "factory" (funcion que devuelve un generador
    # nuevo cada vez), porque hace falta recorrerlos una vez por
    # cada oferta del lote.
    ofertas_generador = generar_ofertas(cantidad_ofertas, seed=seed_ofertas)

    inicio = time.perf_counter()
    with st.spinner("Procesando solicitudes en lotes (batching + paralelismo)..."):
        resultados = procesar_solicitudes_en_lotes(
            ofertas_generador,
            candidatos_factory,
            tam_lote=tam_lote,
            top_n=top_n,
            delay_io=delay_io,
        )
    tiempo_total = time.perf_counter() - inicio

    st.session_state.resultados = resultados
    st.session_state.tiempo = tiempo_total
    # Vistas previas para las tablas de la UI (no forman parte del
    # pipeline lazy de arriba, son solo para mostrar en pantalla).
    preview_candidatos = min(cantidad_candidatos, 200)
    st.session_state.candidatos_preview = list(
        generar_candidatos(preview_candidatos, seed=seed_candidatos)
    )
    st.session_state.ofertas_preview = list(
        generar_ofertas(cantidad_ofertas, seed=seed_ofertas)
    )

resultados = st.session_state.resultados

if resultados is None:
    st.info("Configura los parametros en la barra lateral y toca 'Generar y procesar'.")
else:
    info_cache = similitud_cobertura_memo.cache_info()
    col1, col2, col3 = st.columns(3)
    col1.metric("Ofertas procesadas", len(resultados))
    col2.metric("Tiempo total", f"{st.session_state.tiempo:.2f} s")
    col3.metric("Cache (hits / misses)", f"{info_cache.hits} / {info_cache.misses}")

    st.subheader("Resultados por oferta")
    oferta_ids = list(resultados.keys())
    oferta_elegida = st.selectbox("Elegir oferta", oferta_ids)
    filas = resultados.get(oferta_elegida, [])
    if filas:
        st.dataframe(pd.DataFrame(filas), width="stretch")
    else:
        st.write("Sin candidatos evaluados para esta oferta.")

    with st.expander(f"Ver candidatos generados (muestra de {len(st.session_state.candidatos_preview)})"):
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "id": c.id,
                        "nombre": c.nombre,
                        "ubicacion": c.ubicacion,
                        "skills": ", ".join(sorted(c.skills)),
                        "experiencia": c.anios_experiencia,
                    }
                    for c in st.session_state.candidatos_preview
                ]
            ),
            width="stretch",
        )

    with st.expander("Ver ofertas generadas"):
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "id": o.id,
                        "empresa": o.empresa,
                        "titulo": o.titulo,
                        "ubicacion": o.ubicacion,
                        "skills_requeridas": ", ".join(sorted(o.skills_requeridas)),
                        "experiencia_min": o.anios_experiencia_min,
                    }
                    for o in st.session_state.ofertas_preview
                ]
            ),
            width="stretch",
        )

    st.subheader("Buscar mejores ofertas para un candidato puntual")
    candidato_id = st.number_input("ID de candidato", 1, cantidad_candidatos, 1)
    if st.button("Buscar ofertas para este candidato"):
        candidato = next(
            (c for c in candidatos_factory() if c.id == candidato_id),
            None,
        )
        if candidato is None:
            st.warning("No se encontro un candidato con ese ID.")
        else:
            ofertas_para_busqueda = generar_ofertas(cantidad_ofertas, seed=seed_ofertas)
            resultados_candidato = mejores_ofertas_para(candidato, ofertas_para_busqueda, top_n=top_n)
            st.write(f"**Candidato:** {candidato.nombre} — {candidato.ubicacion} — {candidato.anios_experiencia} anios exp. — skills: {', '.join(sorted(candidato.skills))}")
            st.dataframe(pd.DataFrame(resultados_candidato), width="stretch")
