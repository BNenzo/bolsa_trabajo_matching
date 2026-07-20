"""
Concepto aplicado: "Interfaz Grafica".
"""

import time

import pandas as pd
import streamlit as st

from data_gen import generar_candidatos, generar_ofertas
from batching import procesar_solicitudes_en_lotes
from matching import similitud_cobertura_memo, mejores_ofertas_para
from indices import (
    construir_indice_por_ubicacion,
    construir_indice_skills_candidatos,
    construir_indice_skills_ofertas,
)


st.set_page_config(page_title="Bolsa de Trabajo - Matching", layout="wide")
st.title("Simulador de Bolsa de Trabajo con Matching Inteligente")


with st.sidebar:
    st.header("Parametros")
    cantidad_candidatos = st.number_input("Cantidad de candidatos", 1, 5000, 50)
    cantidad_ofertas = st.number_input("Cantidad de ofertas", 1, 500, 10)
    tam_lote = st.number_input("Tamano de lote (ofertas)", 1, 100, 5)
    top_n = st.number_input("Top N candidatos por oferta", 1, 20, 3)
    delay_io = st.slider("Delay de I/O simulado por postulacion (s)", 0.0, 0.1, 0.02, 0.01)
    seed_candidatos = st.number_input("Seed candidatos", value=42)
    seed_ofertas = st.number_input("Seed ofertas", value=99)

if "resultados" not in st.session_state:
    st.session_state.resultados = None
    st.session_state.tiempo = None
    st.session_state.candidatos_preview = None
    st.session_state.ofertas_preview = None

candidatos_factory = lambda: generar_candidatos(cantidad_candidatos, seed=seed_candidatos)

tab_resultados, tab_indices = st.tabs(
    [
        "Mejores candidatos para una oferta",
        "Buscar por ubicacion / skill",
    ]
)

with tab_resultados:
    st.caption(
    "Generadores lazy -> batching de solicitudes de empresas -> "
    "paralelismo de postulaciones -> memoizacion de similitud."
    )
    procesar = st.button("Generar y procesar", type="primary")

    if procesar:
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

        # Vistas de datos generados
        preview_candidatos = min(cantidad_candidatos, 200)
        st.session_state.candidatos_preview = list(
            generar_candidatos(preview_candidatos, seed=seed_candidatos)
        )
        st.session_state.ofertas_preview = list(
            generar_ofertas(cantidad_ofertas, seed=seed_ofertas)
        )

    resultados = st.session_state.resultados

    if resultados is None:
        st.info("Configura los parametros en la barra lateral y toca 'Generar y procesar' aca arriba.")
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
with tab_indices:
    st.caption(
        "Generadores -> Armar Indices para busquedas O(1) [{ubicacion/skill: [elementos]}]"
    )

    col_tipo, col_criterio = st.columns(2)
    tipo = col_tipo.radio("Buscar en", ["Candidatos", "Ofertas"], horizontal=True)
    criterio = col_criterio.radio("Criterio", ["Ubicacion", "Skill"], horizontal=True)

    if tipo == "Candidatos":
        elementos = list(candidatos_factory())
    else:
        elementos = list(generar_ofertas(cantidad_ofertas, seed=seed_ofertas))

    if criterio == "Ubicacion":
        indice = construir_indice_por_ubicacion(elementos)
    elif tipo == "Candidatos":
        indice = construir_indice_skills_candidatos(elementos)
    else:
        indice = construir_indice_skills_ofertas(elementos)

    claves = sorted(indice.keys())
    clave_elegida = st.selectbox(f"Elegir {criterio.lower()}", claves)
    encontrados = indice.get(clave_elegida, [])

    st.write(f"**{len(encontrados)}** resultado(s)")
    if tipo == "Candidatos":
        filas = [
            {
                "id": c.id,
                "nombre": c.nombre,
                "ubicacion": c.ubicacion,
                "skills": ", ".join(sorted(c.skills)),
                "experiencia": c.anios_experiencia,
            }
            for c in encontrados
        ]
    else:
        filas = [
            {
                "id": o.id,
                "empresa": o.empresa,
                "titulo": o.titulo,
                "ubicacion": o.ubicacion,
                "skills_requeridas": ", ".join(sorted(o.skills_requeridas)),
                "experiencia_min": o.anios_experiencia_min,
            }
            for o in encontrados
        ]
    st.dataframe(pd.DataFrame(filas), width="stretch")
