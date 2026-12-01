"""Sección Laboratorio de datos: análisis descriptivo, correlacional,
econométrico de series de tiempo y de datos panel, con datos ficticios.

Cada pestaña incluye:
- Una breve descripción de qué se hace.
- Un ejemplo ejecutable con datos ficticios.
- La interpretación de los resultados.
"""

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# GENERADORES DE DATOS FICTICIOS
# ============================================================

def _generar_datos_descriptivo(n: int = 200, seed: int = 42) -> pd.DataFrame:
    """Genera datos ficticios de salarios, educación y experiencia."""
    rng = np.random.default_rng(seed)
    educacion = rng.integers(6, 23, size=n)
    experiencia = rng.integers(0, 45, size=n)
    salario = (
        5000
        + 850 * educacion
        + 120 * experiencia
        + rng.normal(0, 2500, size=n)
    )
    salario = np.maximum(salario, 2000)
    genero = rng.choice(["Mujer", "Hombre"], size=n, p=[0.5, 0.5])
    region = rng.choice(["Norte", "Centro", "Sur"], size=n, p=[0.3, 0.4, 0.3])
    return pd.DataFrame(
        {
            "salario": salario.round(2),
            "educacion": educacion,
            "experiencia": experiencia,
            "genero": genero,
            "region": region,
        }
    )


def _generar_serie_tiempo(n: int = 120, seed: int = 7) -> pd.DataFrame:
    """Genera una serie de tiempo ficticia (PIB trimestral, 30 años)."""
    rng = np.random.default_rng(seed)
    t = np.arange(n)
    tendencia = 100 + 0.8 * t
    estacionalidad = 5 * np.sin(2 * np.pi * t / 4)
    ruido = rng.normal(0, 2, size=n)
    pib = tendencia + estacionalidad + ruido
    fechas = pd.date_range("1995-01-01", periods=n, freq="QS")
    return pd.DataFrame({"fecha": fechas, "pib": pib.round(2)})


def _generar_panel(
    n_entidades: int = 10, n_anios: int = 15, seed: int = 11
) -> pd.DataFrame:
    """Genera un panel ficticio: entidades × años."""
    rng = np.random.default_rng(seed)
    entidades = [f"Entidad {i:02d}" for i in range(1, n_entidades + 1)]
    anios = list(range(2010, 2010 + n_anios))

    registros = []
    for ent in entidades:
        efecto_fijo = rng.normal(0, 5)
        for anio in anios:
            inversion = 10 + 0.5 * (anio - 2010) + rng.normal(0, 2)
            pib = (
                50
                + efecto_fijo
                + 1.2 * inversion
                + 0.8 * (anio - 2010)
                + rng.normal(0, 3)
            )
            registros.append(
                {
                    "entidad": ent,
                    "anio": anio,
                    "pib": round(pib, 2),
                    "inversion": round(inversion, 2),
                }
            )
    return pd.DataFrame(registros)


# ============================================================
# PESTAÑA 1: ANÁLISIS DESCRIPTIVO
# ============================================================

def _render_descriptivo():
    st.subheader("📊 Análisis descriptivo")
    st.markdown(
        """
        El **análisis descriptivo** resume las características principales de
        los datos: medias, medianas, dispersión, distribuciones y valores
        atípicos. Es el primer paso de cualquier análisis: **antes de modelar,
        conoce tus datos**.
        """
    )

    df = _generar_datos_descriptivo()

    st.markdown("### Datos ficticios: salarios, educación y experiencia")
    st.dataframe(df.head(10), use_container_width=True)

    st.markdown("### Estadísticas descriptivas")
    st.dataframe(
        df[["salario", "educacion", "experiencia"]].describe().round(2),
        use_container_width=True,
    )

    st.markdown("### Distribución del salario")
    fig_hist = px.histogram(
        df,
        x="salario",
        nbins=30,
        title="Histograma del salario",
        labels={"salario": "Salario (MXN)", "count": "Frecuencia"},
    )
    st.plotly_chart(fig_hist, use_container_width=True, key="lab_desc_hist")

    st.markdown("### Salario por género")
    fig_box = px.box(
        df,
        x="genero",
        y="salario",
        color="genero",
        title="Distribución del salario por género",
        labels={"salario": "Salario (MXN)", "genero": "Género"},
    )
    st.plotly_chart(fig_box, use_container_width=True, key="lab_desc_box")

    st.markdown("### Salario promedio por región")
    df_region = (
        df.groupby("region", as_index=False)["salario"]
        .mean()
        .sort_values("salario", ascending=False)
    )
    fig_bar = px.bar(
        df_region,
        x="region",
        y="salario",
        color="region",
        title="Salario promedio por región",
        labels={"salario": "Salario promedio (MXN)", "region": "Región"},
    )
    st.plotly_chart(fig_bar, use_container_width=True, key="lab_desc_bar")

    with st.expander("📖 ¿Qué aprendimos?"):
        st.markdown(
            """
            - La distribución del salario tiene **cola a la derecha** (pocos
              salarios muy altos).
            - Hay **diferencias por género** y **por región**.
            - La educación y la experiencia parecen **correlacionadas** con el
              salario (lo confirmamos en la siguiente pestaña).

            **Conclusión**: el análisis descriptivo sugiere relaciones que
            luego probamos formalmente con modelos.
            """
        )


# ============================================================
# PESTAÑA 2: ANÁLISIS CORRELACIONAL
# ============================================================

def _correlacion_parcial(x, y, z) -> float:
    """Correlación parcial entre x e y, controlando por z."""
    r_xy = np.corrcoef(x, y)[0, 1]
    r_xz = np.corrcoef(x, z)[0, 1]
    r_yz = np.corrcoef(y, z)[0, 1]
    return (r_xy - r_xz * r_yz) / np.sqrt((1 - r_xz**2) * (1 - r_yz**2))


def _render_correlacional():
    st.subheader("🔗 Análisis correlacional")
    st.markdown(
        """
        El **análisis correlacional** mide la **fuerza y dirección** de la
        relación lineal entre dos variables. El coeficiente de correlación
        de Pearson va de -1 a 1:

        - **> 0**: relación positiva (cuando una sube, la otra sube).
        - **< 0**: relación negativa (cuando una sube, la otra baja).
        - **≈ 0**: no hay relación lineal.

        **Importante**: correlación **no implica causalidad**.
        """
    )

    df = _generar_datos_descriptivo()

    st.markdown("### Matriz de correlación")
    corr = df[["salario", "educacion", "experiencia"]].corr().round(3)
    st.dataframe(corr, use_container_width=True)

    fig_heat = px.imshow(
        corr,
        text_auto=True,
        aspect="auto",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Matriz de correlación (Pearson)",
    )
    st.plotly_chart(fig_heat, use_container_width=True, key="lab_corr_heat")

    st.markdown("### Relación: educación vs salario")
    fig_scatter = px.scatter(
        df,
        x="educacion",
        y="salario",
        trendline="ols",
        title="Salario vs años de educación",
        labels={
            "educacion": "Años de educación",
            "salario": "Salario (MXN)",
        },
    )
    st.plotly_chart(
        fig_scatter, use_container_width=True, key="lab_corr_scatter"
    )

    st.markdown("### Correlación parcial (controlando por experiencia)")
    st.markdown(
        """
        La **correlación parcial** mide la relación entre dos variables
        **eliminando el efecto** de una tercera.
        """
    )

    r_parcial = _correlacion_parcial(
        df["educacion"], df["salario"], df["experiencia"]
    )
    st.metric(
        "Correlación parcial (educación, salario | experiencia)",
        f"{r_parcial:.3f}",
    )

    with st.expander("📖 ¿Qué aprendimos?"):
        st.markdown(
            """
            - La educación y el salario están **positivamente correlacionados**.
            - La experiencia también correlaciona, pero menos.
            - Al **controlar por experiencia**, la correlación entre educación
              y salario sigue siendo fuerte.

            **Conclusión**: hay evidencia de relación, pero para hablar de
            causalidad necesitamos un modelo econométrico (siguiente pestaña).
            """
        )


# ============================================================
# PESTAÑA 3: ECONOMÉTRICO SERIES DE TIEMPO
# ============================================================

def _render_series_tiempo():
    st.subheader("📈 Econométrico: series de tiempo")
    st.markdown(
        """
        Las **series de tiempo** analizan datos ordenados en el tiempo. Los
        conceptos clave son:

        - **Tendencia**: dirección de largo plazo.
        - **Estacionalidad**: patrones que se repiten cada año/trimestre.
        - **Autocorrelación**: correlación de la serie consigo misma en
          distintos rezagos.

        Aquí veremos un ejemplo sencillo de **descomposición** y
        **autocorrelación**.
        """
    )

    df = _generar_serie_tiempo()
    df = df.set_index("fecha")

    st.markdown("### Serie original")
    fig_serie = px.line(
        df,
        x=df.index,
        y="pib",
        title="PIB trimestral ficticio (1995-2025)",
        labels={"pib": "PIB (índice)", "fecha": "Fecha"},
    )
    st.plotly_chart(fig_serie, use_container_width=True, key="lab_ts_serie")

    st.markdown("### Descomposición: tendencia y estacionalidad")
    df["tendencia"] = df["pib"].rolling(window=4, center=True).mean()
    df["estacionalidad"] = df["pib"] - df["tendencia"]

    fig_trend = px.line(
        df,
        x=df.index,
        y=["pib", "tendencia"],
        title="Serie original vs tendencia (media móvil de 4 trimestres)",
        labels={"value": "PIB (índice)", "fecha": "Fecha"},
    )
    st.plotly_chart(fig_trend, use_container_width=True, key="lab_ts_trend")

    fig_estac = px.line(
        df,
        x=df.index,
        y="estacionalidad",
        title="Componente estacional (residuo de la tendencia)",
        labels={"estacionalidad": "Estacionalidad", "fecha": "Fecha"},
    )
    st.plotly_chart(fig_estac, use_container_width=True, key="lab_ts_estac")

    st.markdown("### Autocorrelación (ACF)")
    st.markdown(
        """
        La **ACF** mide la correlación de la serie con sus propios rezagos.
        Si decae lentamente, la serie es **no estacionaria**.
        """
    )

    serie = df["pib"].dropna()
    lags = list(range(1, 21))
    acf = [serie.autocorr(lag=lag) for lag in lags]
    df_acf = pd.DataFrame({"rezago": lags, "acf": acf})

    fig_acf = px.bar(
        df_acf,
        x="rezago",
        y="acf",
        title="Función de autocorrelación (ACF)",
        labels={"rezago": "Rezago (trimestres)", "acf": "Autocorrelación"},
    )
    st.plotly_chart(fig_acf, use_container_width=True, key="lab_ts_acf")

    with st.expander("📖 ¿Qué aprendimos?"):
        st.markdown(
            """
            - La serie tiene **tendencia creciente**.
            - Tiene **estacionalidad trimestral**.
            - La **ACF decae lentamente**, señal de **no estacionariedad**.

            **Conclusión**: habría que diferenciar la serie antes de modelar
            con ARIMA.
            """
        )


# ============================================================
# PESTAÑA 4: ECONOMÉTRICO DATOS PANEL
# ============================================================

def _render_panel():
    st.subheader("🗂️ Econométrico: datos panel")
    st.markdown(
        """
        Los **datos panel** combinan **corte transversal** (varias entidades)
        con **serie de tiempo** (varios años). Permiten controlar por
        **heterogeneidad no observada** (efectos fijos).

        Modelos típicos:

        - **Pooled OLS**: ignora la estructura de panel.
        - **Efectos fijos (FE)**: permite efectos propios de cada entidad.

        Aquí veremos un ejemplo con un panel ficticio de 10 entidades × 15 años.
        """
    )

    df = _generar_panel()

    st.markdown("### Datos panel (primeras 10 filas)")
    st.dataframe(df.head(10), use_container_width=True)

    st.markdown("### Relación: inversión vs PIB, por entidad")
    fig_scatter = px.scatter(
        df,
        x="inversion",
        y="pib",
        color="entidad",
        title="Inversión vs PIB por entidad (panel)",
        labels={"inversion": "Inversión", "pib": "PIB"},
    )
    st.plotly_chart(
        fig_scatter, use_container_width=True, key="lab_panel_scatter"
    )

    st.markdown("### Evolución del PIB por entidad")
    fig_line = px.line(
        df,
        x="anio",
        y="pib",
        color="entidad",
        title="PIB por entidad a lo largo del tiempo",
        labels={"anio": "Año", "pib": "PIB", "entidad": "Entidad"},
    )
    st.plotly_chart(fig_line, use_container_width=True, key="lab_panel_line")

    st.markdown("### Modelo de efectos fijos (FE)")
    st.markdown(
        """
        Estimamos `PIB_it = alpha_i + beta * Inversion_it + error_it`,
        donde `alpha_i` es un **efecto fijo** por entidad.
        """
    )

    X = pd.get_dummies(df[["inversion", "entidad"]], drop_first=True)
    X = X.astype(float)
    y = df["pib"].values.astype(float)

    X_mat = np.column_stack([np.ones(len(X)), X.values])
    beta = np.linalg.lstsq(X_mat, y, rcond=None)[0]
    y_pred = X_mat @ beta
    residuos = y - y_pred
    r2 = 1 - np.sum(residuos**2) / np.sum((y - y.mean()) ** 2)

    st.metric("Coeficiente de inversión (beta)", f"{beta[1]:.3f}")
    st.metric("R² del modelo FE", f"{r2:.3f}")

    st.markdown("### Comparación: Pooled OLS vs Efectos Fijos")
    X_pooled = np.column_stack([np.ones(len(df)), df["inversion"].values])
    beta_pooled = np.linalg.lstsq(X_pooled, y, rcond=None)[0]

    col1, col2 = st.columns(2)
    with col1:
        st.metric("beta (Pooled OLS)", f"{beta_pooled[1]:.3f}")
    with col2:
        st.metric("beta (Efectos Fijos)", f"{beta[1]:.3f}")

    st.markdown(
        f"""
        El coeficiente de **Pooled OLS** ({beta_pooled[1]:.3f}) es mayor que el
        de **Efectos Fijos** ({beta[1]:.3f}). Esto sugiere que las entidades
        con mayor inversión también tienen mayor PIB por características no
        observadas, y que **Pooled OLS sobreestima** el efecto de la inversión.

        **Moraleja**: si sospechas heterogeneidad no observada, usa efectos
        fijos.
        """
    )

    with st.expander("📖 ¿Qué aprendimos?"):
        st.markdown(
            """
            - Los datos panel combinan entidades y tiempo.
            - Los **efectos fijos** controlan por heterogeneidad no observada.
            - **Pooled OLS** puede sesgar el coeficiente.
            - Para un análisis formal, usa `linearmodels.PanelOLS` o
              `statsmodels`.
            """
        )


# ============================================================
# RENDER PRINCIPAL
# ============================================================

def render():
    """Renderiza la sección Laboratorio de datos completa."""
    st.header("🧪 Laboratorio de datos")
    st.caption(
        "Explora técnicas de análisis con datos ficticios. Cada pestaña "
        "incluye una descripción, un ejemplo ejecutable y la interpretación."
    )

    st.info(
        "⚠️ **Todos los datos son ficticios** y se generan al vuelo con "
        "`numpy`. El objetivo es **pedagógico**: entender qué hace cada "
        "técnica antes de aplicarla a datos reales."
    )

    tab_desc, tab_corr, tab_ts, tab_panel = st.tabs(
        [
            "📊 Descriptivo",
            "🔗 Correlacional",
            "📈 Series de tiempo",
            "🗂️ Datos panel",
        ]
    )

    with tab_desc:
        _render_descriptivo()

    with tab_corr:
        _render_correlacional()

    with tab_ts:
        _render_series_tiempo()

    with tab_panel:
        _render_panel() 