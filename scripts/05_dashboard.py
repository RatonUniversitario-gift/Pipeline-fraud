"""
=============================================================================
PIPELINE DE DATOS - CREDIT CARD FRAUD DETECTION
Dashboard de Visualización - Streamlit
=============================================================================
Proyecto  : Detección de Fraude en Transacciones con Tarjeta de Crédito
Asignatura: ITY1101 - Gestión de Datos para IA
Integrantes: Ignacio Pizarro, Lucas Quitral, Gabriel Astorga, Aracelly Salgado
=============================================================================
Ejecutar con:
    streamlit run scripts/05_dashboard.py
=============================================================================
"""

import os
import pandas as pd
import streamlit as st

# ── Configuración de página ───────────────────────────────────────────────────
st.set_page_config(
    page_title="Fraud Detection Pipeline",
    page_icon="🔍",
    layout="wide"
)

# ── Ruta del dataset validado ─────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
DATA_PATH  = os.path.join(BASE_DIR, "..", "data", "validated", "fraud_validated_latest.csv")


# ── Cargar datos ──────────────────────────────────────────────────────────────
@st.cache_data
def cargar_datos():
    df = pd.read_csv(DATA_PATH)
    return df


# ── Header ────────────────────────────────────────────────────────────────────
st.title("🔍 Credit Card Fraud Detection")
st.markdown("**ITY1101 - Gestión de Datos para IA | Duoc UC**")
st.markdown("Dashboard de visualización del dataset validado post-pipeline.")
st.divider()

# ── Cargar ────────────────────────────────────────────────────────────────────
with st.spinner("Cargando dataset validado..."):
    df = cargar_datos()

# ── KPIs principales ──────────────────────────────────────────────────────────
st.subheader("📊 Resumen General")

total       = len(df)
fraudes     = df["is_fraud"].sum()
legitimas   = total - fraudes
pct_fraude  = fraudes / total * 100
monto_total = df["amt"].sum()
monto_avg   = df["amt"].mean()

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Transacciones", f"{total:,}")
col2.metric("Transacciones Legítimas", f"{legitimas:,}")
col3.metric("Transacciones Fraudulentas", f"{fraudes:,}")
col4.metric("% Fraude", f"{pct_fraude:.2f}%")
col5.metric("Monto Promedio", f"${monto_avg:.2f}")

st.divider()

# ── Fila 1: Fraude vs Legítima + Por categoría ────────────────────────────────
st.subheader("📈 Distribución de Transacciones")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Fraude vs Legítima**")
    dist_fraude = df["is_fraud"].value_counts().reset_index()
    dist_fraude.columns = ["Tipo", "Cantidad"]
    dist_fraude["Tipo"] = dist_fraude["Tipo"].map({0: "Legítima", 1: "Fraude"})
    st.bar_chart(dist_fraude.set_index("Tipo"))

with col2:
    st.markdown("**Top 10 Categorías con más Fraude**")
    top_cat = (
        df[df["is_fraud"] == 1]
        .groupby("category")
        .size()
        .reset_index(name="fraudes")
        .sort_values("fraudes", ascending=False)
        .head(10)
    )
    st.bar_chart(top_cat.set_index("category"))

st.divider()

# ── Fila 2: Por hora + Por día de semana ─────────────────────────────────────
st.subheader("🕐 Patrones Temporales de Fraude")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Fraudes por Hora del Día**")
    fraude_hora = (
        df[df["is_fraud"] == 1]
        .groupby("trans_hour")
        .size()
        .reset_index(name="fraudes")
    )
    st.bar_chart(fraude_hora.set_index("trans_hour"))

with col2:
    st.markdown("**Fraudes por Día de la Semana**")
    fraude_dia = (
        df[df["is_fraud"] == 1]
        .groupby("trans_dayofweek")
        .size()
        .reset_index(name="fraudes")
    )
    fraude_dia["trans_dayofweek"] = fraude_dia["trans_dayofweek"].map({
        0: "Lunes", 1: "Martes", 2: "Miércoles",
        3: "Jueves", 4: "Viernes", 5: "Sábado", 6: "Domingo"
    })
    st.bar_chart(fraude_dia.set_index("trans_dayofweek"))

st.divider()

# ── Fila 3: Montos + Edad ─────────────────────────────────────────────────────
st.subheader("💰 Análisis de Montos y Edad")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Distribución de Montos (Fraude vs Legítima)**")
    monto_comp = df.groupby("is_fraud")["amt"].mean().reset_index()
    monto_comp["is_fraud"] = monto_comp["is_fraud"].map({0: "Legítima", 1: "Fraude"})
    monto_comp.columns = ["Tipo", "Monto Promedio"]
    st.bar_chart(monto_comp.set_index("Tipo"))

with col2:
    st.markdown("**Fraudes por Grupo Etario**")
    fraude_edad = (
        df[df["is_fraud"] == 1]
        .groupby("age_group", observed=True)
        .size()
        .reset_index(name="fraudes")
    )
    st.bar_chart(fraude_edad.set_index("age_group"))

st.divider()

# ── Fila 4: Top estados + Género ──────────────────────────────────────────────
st.subheader("🗺️ Distribución Geográfica y por Género")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Top 10 Estados con más Fraude**")
    top_estados = (
        df[df["is_fraud"] == 1]
        .groupby("state")
        .size()
        .reset_index(name="fraudes")
        .sort_values("fraudes", ascending=False)
        .head(10)
    )
    st.bar_chart(top_estados.set_index("state"))

with col2:
    st.markdown("**Fraudes por Género**")
    fraude_genero = (
        df[df["is_fraud"] == 1]
        .groupby("gender")
        .size()
        .reset_index(name="fraudes")
    )
    fraude_genero["gender"] = fraude_genero["gender"].map({0: "Femenino", 1: "Masculino"})
    st.bar_chart(fraude_genero.set_index("gender"))

st.divider()

# ── Tabla de datos ────────────────────────────────────────────────────────────
st.subheader("🔎 Explorador de Datos")

col1, col2 = st.columns(2)

with col1:
    filtro_fraude = st.selectbox(
        "Filtrar por tipo:",
        ["Todos", "Solo Fraudes", "Solo Legítimas"]
    )

with col2:
    filtro_cat = st.selectbox(
        "Filtrar por categoría:",
        ["Todas"] + sorted(df["category"].unique().tolist())
    )

df_filtrado = df.copy()

if filtro_fraude == "Solo Fraudes":
    df_filtrado = df_filtrado[df_filtrado["is_fraud"] == 1]
elif filtro_fraude == "Solo Legítimas":
    df_filtrado = df_filtrado[df_filtrado["is_fraud"] == 0]

if filtro_cat != "Todas":
    df_filtrado = df_filtrado[df_filtrado["category"] == filtro_cat]

st.markdown(f"Mostrando **{len(df_filtrado):,}** registros")
st.dataframe(
    df_filtrado[[
        "cc_num", "category", "amt", "state",
        "trans_hour", "trans_dayofweek", "age_group", "is_fraud"
    ]].head(100),
    use_container_width=True
)

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.markdown(
    "**Pipeline de Datos | Credit Card Fraud Detection** | "
    "ITY1101 - Gestión de Datos para IA | Duoc UC 2025"
)