import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
st.set_page_config(page_title="Estimaciones Agrícolas 2023", layout="wide")

st.title("🌾 Estimaciones Agrícolas 2023 — Análisis Exploratorio")
st.markdown(
    """
    Esta aplicación interactiva muestra estimaciones agrícolas de Argentina (2023).  
    Podés filtrar por **provincia**, **cultivo** y **ciclo agrícola** para explorar tendencias de producción.
    """
)


# CARGA Y LIMPIEZA DE DATOS

@st.cache_data
def load_data():
    filename = "estimaciones-agricolas-2023-10.csv"
    try:
        df = pd.read_csv(filename, encoding="utf-8", low_memory=False)
    except UnicodeDecodeError:
        df = pd.read_csv(filename, encoding="latin-1", low_memory=False)
    return df

df = load_data()

df.columns = df.columns.str.strip()
columnas_numericas = ["sup_sembrada", "sup_cosechada", "produccion", "rendimiento"]
for col in columnas_numericas:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

st.subheader("📄 Vista previa de los datos")
st.dataframe(df.head())

# FILTROS INTERACTIVOS
provincias = df["provincia_nombre"].dropna().unique()
cultivos = df["cultivo"].dropna().unique()
ciclos = df["ciclo"].dropna().unique()

col1, col2, col3 = st.columns(3)
prov_sel = col1.selectbox("Provincia", sorted(provincias))
cultivo_sel = col2.selectbox("Cultivo", sorted(cultivos))
ciclo_sel = col3.selectbox("Ciclo agrícola", sorted(ciclos))

df_filtrado = df[
    (df["provincia_nombre"] == prov_sel)
    & (df["cultivo"] == cultivo_sel)
    & (df["ciclo"] == ciclo_sel)
]

st.markdown("### 📊 Datos filtrados")
st.dataframe(df_filtrado)

# ----------------------------------------------------------
# RESUMEN NUMÉRICO
# ----------------------------------------------------------
st.markdown("### 📈 Resumen numérico")

if not df_filtrado.empty:
    sup_sembrada = df_filtrado["sup_sembrada"].sum()
    sup_cosechada = df_filtrado["sup_cosechada"].sum()
    produccion = df_filtrado["produccion"].sum()
    rendimiento_prom = df_filtrado["rendimiento"].mean()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Sup. Sembrada (ha)", f"{sup_sembrada:,.0f}")
    c2.metric("Sup. Cosechada (ha)", f"{sup_cosechada:,.0f}")
    c3.metric("Producción total (tn)", f"{produccion:,.0f}")
    c4.metric("Rendimiento prom. (kg/ha)", f"{rendimiento_prom:,.2f}")
else:
    st.info("Seleccioná filtros para ver las métricas.")


# VISUALIZACIONES 

st.markdown("---")
st.markdown("## 📊 Visualizaciones Finales del Proyecto")

# --- provincias con mayor producción total ---
st.subheader("🏆 Top 5 Provincias con Mayor Producción Total")

top5_provincias = (
    df.groupby("provincia_nombre")["produccion"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
)

fig1, ax1 = plt.subplots(figsize=(4, 2))
ax1.bar(top5_provincias.index, top5_provincias.values, color="teal")
ax1.set_xlabel("Provincia")
ax1.set_ylabel("Producción total (toneladas)")
ax1.set_title("Top 5 Provincias con Mayor Producción Total", fontsize=10)
plt.xticks(rotation=30, ha="right", fontsize=8)
plt.tight_layout()
st.pyplot(fig1)

# --- Top 5 cultivos en Córdoba ---
st.subheader("🌽 Top 5 Cultivos más Producidos en Córdoba")

# Filtramos sin importar mayúsculas ni tildes
cordoba = df[df["provincia_nombre"].str.lower().str.contains("cordoba", na=False)]

if not cordoba.empty:
    top5_cultivos_cba = (
        cordoba.groupby("cultivo")["produccion"]
        .sum()
        .sort_values(ascending=False)
        .head(5)
    )

    fig2, ax2 = plt.subplots(figsize=(4, 4))
    ax2.pie(
        top5_cultivos_cba.values,
        labels=top5_cultivos_cba.index,
        autopct="%1.1f%%",
        startangle=90,
        textprops={'fontsize': 8},
    )
    ax2.set_title("Distribución de Producción por Cultivo en Córdoba", fontsize=10)
    plt.tight_layout()
    st.pyplot(fig2)
else:
    st.warning("No se encontraron datos para Córdoba.")

# --- provincias con mayor superficie sembrada ---
st.subheader("🌾 Top 5 Provincias con Mayor Superficie Sembrada")

top5_sup = (
    df.groupby("provincia_nombre")["sup_sembrada"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
)

fig3, ax3 = plt.subplots(figsize=(4, 4))
ax3.pie(
    top5_sup.values,
    labels=top5_sup.index,
    autopct="%1.1f%%",
    startangle=90,
    textprops={'fontsize': 8},
)
ax3.set_title("Proporción de Superficie Sembrada por Provincia", fontsize=10)
plt.tight_layout()
st.pyplot(fig3)