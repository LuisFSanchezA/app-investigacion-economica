"""Sección Diagnóstico: estado global de los insumos del proyecto."""

import streamlit as st


def _insumos_disponibles() -> dict:
    """Devuelve un dict con el estado de los insumos."""
    pregunta = st.session_state.get("pregunta_final", "")
    objetivos = st.session_state.get("objetivos_sugeridos", "")
    corpus = st.session_state.get("lit_corpus", [])
    df_fuente = st.session_state.get("df_fuente")
    meta_fuente = st.session_state.get("meta_fuente")

    datos_str = ""
    if meta_fuente is not None:
        datos_str = f"{meta_fuente.fuente}: {meta_fuente.indicador}"

    return {
        "pregunta": pregunta,
        "objetivos": objetivos,
        "n_corpus": len(corpus),
        "datos": datos_str,
        "tiene_pregunta": bool(pregunta),
        "tiene_objetivos": bool(objetivos),
        "tiene_corpus": len(corpus) > 0,
        "tiene_datos": df_fuente is not None,
    }


def render():
    """Renderiza la sección Diagnóstico completa."""
    st.header("📊 Diagnóstico del proyecto")
    st.caption(
        "Revisa el estado de los insumos de tu investigación. "
        "Los insumos faltantes no bloquean el trabajo, pero mejoran la "
        "calidad de las sugerencias de IA."
    )

    insumos = _insumos_disponibles()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Pregunta",
            "✅" if insumos["tiene_pregunta"] else "⚠️",
            delta="Lista" if insumos["tiene_pregunta"] else "Falta",
            delta_color="normal" if insumos["tiene_pregunta"] else "inverse",
        )

    with col2:
        st.metric(
            "Objetivos",
            "✅" if insumos["tiene_objetivos"] else "⚠️",
            delta="Listos" if insumos["tiene_objetivos"] else "Faltan",
            delta_color="normal" if insumos["tiene_objetivos"] else "inverse",
        )

    with col3:
        st.metric(
            "Corpus",
            f"{insumos['n_corpus']}" if insumos["tiene_corpus"] else "⚠️",
            delta="Listo" if insumos["tiene_corpus"] else "Falta",
            delta_color="normal" if insumos["tiene_corpus"] else "inverse",
        )

    with col4:
        st.metric(
            "Datos",
            "✅" if insumos["tiene_datos"] else "⚠️",
            delta="Listos" if insumos["tiene_datos"] else "Faltan",
            delta_color="normal" if insumos["tiene_datos"] else "inverse",
        )

    if not insumos["tiene_pregunta"]:
        st.info(
            "💡 **Sugerencia:** define tu pregunta de investigación en "
            "**Protocolo** antes de delimitar el tema. Es el insumo más importante."
        )

    if insumos["tiene_pregunta"] and insumos["tiene_objetivos"]:
        st.success("✅ Tienes los insumos mínimos para trabajar en **Tema**.")

    with st.expander("📋 Checklist detallado"):
        st.markdown(
            f"""
            - **Pregunta**: {'✅ ' + insumos['pregunta'][:120] if insumos['tiene_pregunta'] else '⚠️ No definida'}
            - **Objetivos**: {'✅ Definidos' if insumos['tiene_objetivos'] else '⚠️ No definidos'}
            - **Corpus**: {f'✅ {insumos["n_corpus"]} trabajos' if insumos['tiene_corpus'] else '⚠️ Vacío'}
            - **Datos**: {f'✅ {insumos["datos"]}' if insumos['tiene_datos'] else '⚠️ No consultados'}
            """
        )

    with st.expander("📖 ¿Cómo usar esta sección?"):
        st.markdown(
            """
            Esta sección te da una **vista global** del estado de tu proyecto.
            Úsala para:

            - Ver qué insumos tienes y cuáles te faltan.
            - Decidir qué sección visitar a continuación.
            - Verificar que no te falta nada antes de generar el resumen ejecutivo.

            **No es un requisito**: puedes trabajar en Tema, Protocolo o
            Laboratorio de datos sin pasar por aquí.
            """
        ) 