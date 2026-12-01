import streamlit as st

from app.seccion_diagnostico import render as render_diagnostico
from app.seccion_fuentes import render as render_fuentes
from app.seccion_laboratorio import render as render_laboratorio
from app.seccion_literatura import render as render_literatura
from app.seccion_protocolo import render as render_protocolo
from app.seccion_tema import render as render_tema


# ============================================================
# CONFIGURACIÓN DE LA PÁGINA
# ============================================================

st.set_page_config(
    page_title="Plataforma de Investigación Económica",
    page_icon="📊",
    layout="wide",
)


# ============================================================
# INICIALIZACIÓN GLOBAL DE SESSION_STATE
# ============================================================

_DEFAULTS = {
    "pregunta_final": "",
    "objetivos_sugeridos": "",
    "lit_corpus": [],
    "df_fuente": None,
    "meta_fuente": None,
    "resumen_fuente": None,
    "error_fuente": None,
    "preguntas_sugeridas": "",
    "error_ia": None,
    "protocolo": "",
}
for _k, _v in _DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v


# ============================================================
# SIDEBAR
# ============================================================

_SECCIONES = {
    "🎯 Tema": "tema",
    "📝 Protocolo": "protocolo",
    "📚 Literatura": "literatura",
    "🌐 Fuentes de datos": "fuentes",
    "🧪 Laboratorio de datos": "laboratorio",
    "📊 Diagnóstico": "diagnostico",
}

with st.sidebar:
    st.markdown("## 📊 Investigación Económica")
    st.caption("Economía · UNAM")
    st.divider()

    seccion_label = st.radio(
        "Navegación:",
        options=list(_SECCIONES.keys()),
        label_visibility="collapsed",
    )
    seccion = _SECCIONES[seccion_label]

    st.divider()
    st.markdown("**Estado de insumos:**")

    _pregunta = st.session_state.get("pregunta_final", "")
    _objetivos = st.session_state.get("objetivos_sugeridos", "")
    _corpus = st.session_state.get("lit_corpus", [])
    _df = st.session_state.get("df_fuente")

    if _pregunta:
        st.success("✅ Pregunta")
    else:
        st.warning("⚠️ Pregunta")

    if _objetivos:
        st.success("✅ Objetivos")
    else:
        st.warning("⚠️ Objetivos")

    if _corpus:
        st.success(f"✅ Corpus ({len(_corpus)})")
    else:
        st.warning("⚠️ Corpus")

    if _df is not None:
        st.success("✅ Datos")
    else:
        st.warning("⚠️ Datos")

    st.divider()
    st.caption("v0.2-beta · UNAM")


# ============================================================
# ENCABEZADO (main)
# ============================================================

st.title("📊 Plataforma de Investigación Económica")
st.markdown(
    "Herramientas para organizar y explorar el proceso de investigación "
    "económica: desde la pregunta inicial hasta el análisis de datos y la "
    "construcción del tema."
)
st.divider()


# ============================================================
# ROUTER
# ============================================================

if seccion == "tema":
    render_tema()

elif seccion == "protocolo":
    render_protocolo()

elif seccion == "literatura":
    render_literatura()

elif seccion == "fuentes":
    render_fuentes()

elif seccion == "laboratorio":
    render_laboratorio()

elif seccion == "diagnostico":
    render_diagnostico()


# ============================================================
# PIE DE PÁGINA
# ============================================================

st.divider()
st.caption("Versión 0.2-beta · UNAM") 