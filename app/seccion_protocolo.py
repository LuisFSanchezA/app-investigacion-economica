"""Sección Protocolo: pregunta de investigación, objetivos y borrador de protocolo.

Antes era la sección "Pregunta" en app.py. Ahora es un módulo propio.
"""

import streamlit as st


def render():
    """Renderiza la sección Protocolo completa."""
    st.header("📝 Protocolo")

    st.write(
        "Define tu tema, recibe sugerencias de preguntas y construye un "
        "borrador de protocolo."
    )

    # --- Paso 1: Tema ---
    st.subheader("1. Escribe tu tema de interés")

    tema = st.text_area(
        "Puede ser amplio al inicio:",
        placeholder="Ej: informalidad laboral en México",
        height=100,
        key="tema_input",
    )

    # --- Paso 2: Sugerir preguntas ---
    if st.button("Sugerir preguntas de investigación", key="btn_preguntas"):

        if not tema.strip():
            st.warning("Primero escribe un tema.")

        else:
            with st.spinner("Generando sugerencias..."):
                try:
                    from src.ai import sugerir_preguntas

                    sugerencias = sugerir_preguntas(tema)

                    st.session_state["preguntas_sugeridas"] = sugerencias
                    st.session_state["error_ia"] = None

                except (ValueError, ConnectionError) as e:
                    st.session_state["error_ia"] = str(e)

    if st.session_state.get("error_ia"):
        st.error(f"Error: {st.session_state['error_ia']}")

    if st.session_state.get("preguntas_sugeridas"):
        st.markdown(st.session_state["preguntas_sugeridas"])

    # --- Paso 3: Elegir y guardar pregunta ---
    st.subheader("2. Elige y refina tu pregunta")

    pregunta_input = st.text_area(
        "Escribe la pregunta que vas a investigar:",
        value=st.session_state.get("pregunta_final", ""),
        height=100,
        key="pregunta_input",
    )

    if st.button("💾 Guardar pregunta", key="btn_guardar_pregunta"):
        if pregunta_input.strip():
            st.session_state["pregunta_final"] = pregunta_input.strip()
            st.success(
                "Pregunta guardada. Ya está disponible en Literatura y Tema."
            )
        else:
            st.warning("Escribe una pregunta antes de guardar.")

    if st.session_state.get("pregunta_final"):
        st.info(f"📌 Pregunta activa: *{st.session_state['pregunta_final']}*")

    pregunta_final = st.session_state.get("pregunta_final", "")

    # --- Paso 4: Sugerir objetivos ---
    if st.button("Sugerir objetivos", key="btn_objetivos"):

        if not pregunta_final.strip():
            st.warning("Primero escribe y guarda tu pregunta de investigación.")

        else:
            with st.spinner("Generando objetivos..."):
                try:
                    from src.ai import sugerir_objetivos

                    objetivos = sugerir_objetivos(pregunta_final)

                    st.session_state["objetivos_sugeridos"] = objetivos
                    st.session_state["error_ia"] = None

                except (ValueError, ConnectionError) as e:
                    st.session_state["error_ia"] = str(e)

    if st.session_state.get("objetivos_sugeridos"):
        st.markdown(st.session_state["objetivos_sugeridos"])

    # --- Paso 5: Generar protocolo ---
    st.subheader("3. Generar borrador de protocolo")

    st.caption(
        "⚠️ El protocolo es un **borrador** generado con IA. "
        "Debes revisarlo, corregirlo y verificar las fuentes antes de usarlo."
    )

    if st.button("Generar borrador de protocolo", key="btn_protocolo"):

        if not tema.strip() or not pregunta_final.strip():
            st.warning("Necesitas tema y pregunta para generar el protocolo.")

        else:
            with st.spinner("Generando protocolo..."):
                try:
                    from src.ai import generar_protocolo

                    objetivos_actuales = st.session_state.get(
                        "objetivos_sugeridos", ""
                    )

                    protocolo = generar_protocolo(
                        tema=tema,
                        pregunta=pregunta_final,
                        objetivos=objetivos_actuales,
                    )

                    st.session_state["protocolo"] = protocolo
                    st.session_state["error_ia"] = None

                except (ValueError, ConnectionError) as e:
                    st.session_state["error_ia"] = str(e)

    if st.session_state.get("protocolo"):
        st.markdown(st.session_state["protocolo"])

        st.download_button(
            "Descargar protocolo (Markdown)",
            data=st.session_state["protocolo"],
            file_name="protocolo_borrador.md",
            mime="text/markdown",
            key="btn_descargar_protocolo",
        ) 