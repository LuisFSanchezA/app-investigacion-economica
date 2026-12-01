"""Sección Fuentes de datos: consulta de series económicas de fuentes oficiales.

Fuentes integradas:
- Banco Mundial (API pública)
- Banxico (SIE)
- INEGI (API de Indicadores)
"""

import streamlit as st
import plotly.express as px

from src.fuentes import (
    BancoMundial,
    INDICADORES,
    PAISES,
    Banxico,
    SERIES,
    INEGI,
    INDICADORES_INEGI,
    normalizar_serie,
    normalizar_serie_fechas,
    resumen_calidad,
)


def render():
    """Renderiza la sección Fuentes de datos completa."""
    st.header("🌐 Fuentes de datos")

    st.write(
        "Consulta series económicas de fuentes oficiales: Banco Mundial, "
        "Banco de México e INEGI."
    )

    # --- Selector de fuente ---
    fuente = st.radio(
        "Selecciona la fuente:",
        options=["Banco Mundial", "Banxico", "INEGI"],
        horizontal=True,
        key="selector_fuente",
    )

    st.divider()

    # ========================================================
    # CONTROLES SEGÚN LA FUENTE SELECCIONADA
    # ========================================================

    if fuente == "Banco Mundial":

        col1, col2 = st.columns(2)

        with col1:
            pais_codigo = st.selectbox(
                "País:",
                options=list(PAISES.keys()),
                format_func=lambda x: f"{PAISES[x]} ({x})",
                key="bm_pais",
            )

        with col2:
            indicador_codigo = st.selectbox(
                "Indicador:",
                options=list(INDICADORES.keys()),
                format_func=lambda x: INDICADORES[x]["nombre"],
                key="bm_indicador",
            )

        col3, col4 = st.columns(2)

        with col3:
            anio_inicio = st.number_input(
                "Año inicial:",
                min_value=1960,
                max_value=2026,
                value=2000,
                key="bm_anio_inicio",
            )

        with col4:
            anio_fin = st.number_input(
                "Año final:",
                min_value=1960,
                max_value=2026,
                value=2024,
                key="bm_anio_fin",
            )

    elif fuente == "Banxico":

        indicador_codigo = st.selectbox(
            "Serie:",
            options=list(SERIES.keys()),
            format_func=lambda x: f"{SERIES[x]['nombre']} ({x})",
            key="bx_serie",
        )

        col3, col4 = st.columns(2)

        with col3:
            anio_inicio = st.number_input(
                "Año inicial:",
                min_value=2000,
                max_value=2026,
                value=2024,
                key="bx_anio_inicio",
            )

        with col4:
            anio_fin = st.number_input(
                "Año final:",
                min_value=2000,
                max_value=2026,
                value=2024,
                key="bx_anio_fin",
            )

        pais_codigo = "MEX"

    elif fuente == "INEGI":

        indicador_codigo = st.selectbox(
            "Indicador INEGI:",
            options=list(INDICADORES_INEGI.keys()),
            format_func=lambda x: INDICADORES_INEGI[x]["nombre"],
            key="inegi_indicador",
        )

        col3, col4 = st.columns(2)

        with col3:
            anio_inicio = st.number_input(
                "Año inicial:",
                min_value=2000,
                max_value=2026,
                value=2015,
                key="inegi_anio_inicio",
            )

        with col4:
            anio_fin = st.number_input(
                "Año final:",
                min_value=2000,
                max_value=2026,
                value=2024,
                key="inegi_anio_fin",
            )

        pais_codigo = "MEX"

    # ========================================================
    # CONSULTA DE LA FUENTE SELECCIONADA
    # ========================================================

    if st.button("Consultar", key="btn_consultar_datos"):

        if anio_inicio > anio_fin:
            st.error("El año inicial no puede ser mayor que el año final.")

        else:
            with st.spinner(f"Consultando {fuente}..."):

                try:

                    if fuente == "Banco Mundial":
                        conector = BancoMundial()

                    elif fuente == "Banxico":
                        conector = Banxico()

                    else:
                        conector = INEGI()

                    df, meta = conector.consultar(
                        indicador=indicador_codigo,
                        pais=pais_codigo,
                        periodo_inicio=int(anio_inicio),
                        periodo_fin=int(anio_fin),
                    )

                    if "fecha" in df.columns:
                        df_norm = normalizar_serie_fechas(df)
                    else:
                        df_norm = normalizar_serie(df)

                    resumen = resumen_calidad(df_norm, meta)

                    st.session_state["df_fuente"] = df_norm
                    st.session_state["meta_fuente"] = meta
                    st.session_state["resumen_fuente"] = resumen
                    st.session_state["error_fuente"] = None

                except Exception as e:
                    st.session_state["df_fuente"] = None
                    st.session_state["error_fuente"] = str(e)

    # ========================================================
    # MOSTRAR RESULTADOS
    # ========================================================

    if st.session_state.get("error_fuente"):

        st.error(
            f"Error en la consulta: {st.session_state['error_fuente']}"
        )

    elif st.session_state.get("df_fuente") is not None:

        df_norm = st.session_state["df_fuente"]
        meta = st.session_state["meta_fuente"]
        resumen = st.session_state["resumen_fuente"]

        st.success(f"Consulta exitosa: {len(df_norm)} observaciones.")

        st.subheader("Metadatos de la fuente")
        st.json(meta.como_dict())

        st.subheader("Resumen de calidad")

        col_a, col_b, col_c = st.columns(3)

        col_a.metric("Observaciones", resumen["observaciones"])
        col_b.metric("Duplicados", resumen["duplicados"])
        col_c.metric(
            "Faltantes (total)",
            sum(resumen["faltantes"].values()),
        )

        st.subheader("Contexto de la serie")

        st.markdown(
            f"""
            - **Periodo:** {resumen['anio_min']} – {resumen['anio_max']}
            - **Unidad:** {resumen['unidad']}
            - **Indicador:** {resumen['indicador']}
            """
        )

        st.subheader("Serie temporal")

        fig = px.line(
            df_norm,
            x="anio",
            y="valor",
            markers=True,
            title=f"{resumen['indicador']} — {resumen['fuente']}",
            labels={
                "anio": "Año",
                "valor": f"Valor ({resumen['unidad']})",
            },
        )

        fig.update_layout(
            xaxis=dict(tickmode="linear", dtick=1),
            hovermode="x unified",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="grafica_fuente",
        )

        st.subheader("Datos")
        st.dataframe(df_norm, use_container_width=True)

        st.subheader("Descargar")

        csv_bytes = df_norm.to_csv(index=False).encode("utf-8")

        nombre_archivo = (
            f"{meta.codigo_indicador}_{meta.pais}_"
            f"{meta.periodo_inicio}_{meta.periodo_fin}.csv"
        )

        st.download_button(
            label="Descargar CSV",
            data=csv_bytes,
            file_name=nombre_archivo,
            mime="text/csv",
            key="btn_descargar_datos",
        ) 