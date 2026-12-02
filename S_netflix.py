import random

import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================
# CONFIGURACIÓN GENERAL
# ==========================================

st.set_page_config(
    page_title="Dashboard Netflix",
    page_icon="🎬",
    layout="wide"
)

# Enlace directo al archivo CSV de GitHub
RUTA_CSV = "https://raw.githubusercontent.com/sagnydiaz95261-glitch/Netflix/main/netflix_titles.csv"


# PALETA DE COLORES
COLOR_1 = "#000000"  # Negro
COLOR_2 = "#830000"  # Rojo oscuro
COLOR_3 = "#BC0202"  # Rojo intenso


# ==========================================
# ESTILOS CSS
# ==========================================

st.markdown(
    f"""
    <style>

        /* FONDO PRINCIPAL */
        .stApp {{
            background-color: #FFFFFF;
            color: {COLOR_1};
        }}

        .main .block-container {{
            background-color: #FFFFFF;
        }}

        /* BARRA LATERAL NEGRA */
        [data-testid="stSidebar"] {{
            background-color: {COLOR_1};
            border-right: 3px solid {COLOR_2};
        }}

        [data-testid="stSidebar"] * {{
            color: #FFFFFF !important;
        }}

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p {{
            color: #FFFFFF !important;
        }}

        /* FILTROS Y SELECTORES */
        [data-testid="stSidebar"] [data-baseweb="select"] > div {{
            background-color: #171717;
            border: 1px solid #777777;
            border-radius: 8px;
        }}

        [data-testid="stSidebar"] [data-baseweb="tag"] {{
            background-color: {COLOR_2};
            color: #FFFFFF !important;
        }}

        [data-testid="stSidebar"] [data-baseweb="tag"] span {{
            color: #FFFFFF !important;
        }}

        /* OPCIONES DESPLEGABLES */
        [data-baseweb="popover"] {{
            background-color: #171717;
        }}

        [role="listbox"] {{
            background-color: #171717;
        }}

        [role="option"] {{
            background-color: #171717;
            color: #FFFFFF !important;
        }}

        [role="option"]:hover {{
            background-color: {COLOR_2} !important;
        }}

        /* TÍTULOS Y TEXTOS */
        h1, h2, h3, h4 {{
            color: {COLOR_1} !important;
            font-weight: bold;
        }}

        p, label {{
            color: {COLOR_1};
        }}

        .titulo-principal {{
            color: {COLOR_2};
            font-size: 38px;
            font-weight: 800;
            text-align: center;
            margin-bottom: 5px;
        }}

        .subtitulo {{
            color: {COLOR_1};
            text-align: center;
            font-size: 16px;
            margin-bottom: 25px;
        }}

        /* INDICADORES */
        div[data-testid="stMetric"] {{
            background-color: #FFFFFF;
            border: 1px solid #CCCCCC;
            padding: 18px;
            border-radius: 12px;
            box-shadow: 0 3px 10px rgba(0,0,0,0.08);
        }}

        div[data-testid="stMetricLabel"] {{
            color: {COLOR_1} !important;
            font-weight: bold;
        }}

        div[data-testid="stMetricValue"] {{
            color: {COLOR_2} !important;
            font-weight: bold;
        }}

        /* TEXTOS INFORMATIVOS */
        .texto-aleatorio {{
            background-color: #F2F2F2;
            border-left: 5px solid {COLOR_3};
            padding: 15px;
            border-radius: 8px;
            color: {COLOR_1};
            font-size: 15px;
            margin-bottom: 15px;
        }}

        /* BOTONES */
        div.stButton > button {{
            background-color: {COLOR_2};
            color: #FFFFFF !important;
            border-radius: 8px;
            border: 1px solid {COLOR_2};
            font-weight: bold;
        }}

        div.stButton > button:hover {{
            background-color: {COLOR_3};
            border: 1px solid {COLOR_3};
            color: #FFFFFF !important;
        }}

        /* PESTAÑAS */
        .stTabs [data-baseweb="tab"] {{
            color: {COLOR_1} !important;
            font-weight: bold;
        }}

        .stTabs [aria-selected="true"] {{
            color: {COLOR_2} !important;
            border-bottom-color: {COLOR_3} !important;
        }}

        /* SEPARADORES */
        hr {{
            border-color: #CCCCCC;
        }}

        /* TABLA */
        [data-testid="stDataFrame"] {{
            border: 1px solid #CCCCCC;
            border-radius: 8px;
        }}

        /* TEXTO DEL EXPANDER */
        [data-testid="stExpander"] summary {{
            color: {COLOR_1} !important;
            font-weight: bold;
        }}

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# CARGA DE DATOS
# ==========================================

@st.cache_data
def cargar_datos():

    df = pd.read_csv(
        RUTA_CSV,
        encoding="utf-8-sig"
    )

    columnas_texto = [
        "type",
        "title",
        "director",
        "cast",
        "country",
        "rating",
        "duration",
        "listed_in",
        "description"
    ]

    for columna in columnas_texto:
        if columna in df.columns:
            df[columna] = (
                df[columna]
                .fillna("Sin información")
                .astype(str)
            )

    df["release_year"] = pd.to_numeric(
        df["release_year"],
        errors="coerce"
    )

    return df


try:
    df = cargar_datos()

except Exception as error:
    st.error("No fue posible cargar el archivo CSV desde GitHub.")
    st.error(f"Detalle del error: {error}")
    st.stop()


# ==========================================
# VALIDACIÓN DE COLUMNAS
# ==========================================

columnas_requeridas = [
    "show_id",
    "type",
    "title",
    "country",
    "release_year",
    "rating",
    "listed_in"
]

faltantes = [
    columna for columna in columnas_requeridas
    if columna not in df.columns
]

if faltantes:
    st.error(f"Faltan estas columnas en el archivo: {faltantes}")
    st.stop()


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def separar_categorias(valor):

    if pd.isna(valor):
        return ["Sin información"]

    return [
        elemento.strip()
        for elemento in str(valor).split(",")
        if elemento.strip()
    ]


def filtrar_datos(
    datos,
    tipos=None,
    paises=None,
    clasificaciones=None,
    anios=None
):

    resultado = datos.copy()

    if tipos:
        resultado = resultado[
            resultado["type"].isin(tipos)
        ]

    if paises:
        resultado = resultado[
            resultado["country"].apply(
                lambda x: any(
                    pais in separar_categorias(x)
                    for pais in paises
                )
            )
        ]

    if clasificaciones:
        resultado = resultado[
            resultado["rating"].isin(clasificaciones)
        ]

    if anios:
        resultado = resultado[
            resultado["release_year"].isin(anios)
        ]

    return resultado


def generar_grafico(datos_grafico, nombre, color):

    fig = px.bar(
        datos_grafico,
        x="Cantidad",
        y=nombre,
        orientation="h",
        text="Cantidad",
        color_discrete_sequence=[color]
    )

    fig.update_layout(
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color=COLOR_1),
        yaxis=dict(autorange="reversed"),
        xaxis_title="Cantidad de títulos",
        yaxis_title="",
        margin=dict(l=10, r=10, t=20, b=10),
        height=450
    )

    fig.update_traces(
        textposition="outside",
        marker_line_width=0
    )

    return fig


# ==========================================
# TÍTULO DEL DASHBOARD
# ==========================================

st.markdown(
    '<div class="titulo-principal">🎬 NETFLIX DASHBOARD</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitulo">Análisis de películas y series disponibles en Netflix</div>',
    unsafe_allow_html=True
)


# ==========================================
# FILTROS LATERALES
# ==========================================

st.sidebar.title("⚙️ Filtros")

st.sidebar.markdown(
    "Selecciona los criterios para analizar el contenido."
)

tipos_disponibles = sorted(
    df["type"].dropna().unique().tolist()
)

paises_disponibles = sorted({
    pais
    for valor in df["country"]
    for pais in separar_categorias(valor)
})

clasificaciones_disponibles = sorted(
    df["rating"].dropna().unique().tolist()
)

anios_disponibles = sorted(
    df["release_year"].dropna().astype(int).unique().tolist(),
    reverse=True
)

tipo_seleccionado = st.sidebar.multiselect(
    "Tipo de contenido",
    tipos_disponibles,
    default=tipos_disponibles,
    key="filtro_tipo"
)

pais_seleccionado = st.sidebar.multiselect(
    "País de producción",
    paises_disponibles,
    key="filtro_pais"
)

clasificacion_seleccionada = st.sidebar.multiselect(
    "Clasificación",
    clasificaciones_disponibles,
    key="filtro_rating"
)

anio_seleccionado = st.sidebar.multiselect(
    "Año de lanzamiento",
    anios_disponibles,
    key="filtro_anio"
)

if st.sidebar.button("Restablecer filtros"):

    for clave in [
        "filtro_tipo",
        "filtro_pais",
        "filtro_rating",
        "filtro_anio"
    ]:
        if clave in st.session_state:
            del st.session_state[clave]

    st.rerun()


# ==========================================
# APLICAR FILTROS
# ==========================================

df_filtrado = filtrar_datos(
    df,
    tipos=tipo_seleccionado,
    paises=pais_seleccionado,
    clasificaciones=clasificacion_seleccionada,
    anios=anio_seleccionado
)


# ==========================================
# INDICADORES PRINCIPALES
# ==========================================

st.markdown("## 📊 Indicadores generales")

total_titulos = len(df_filtrado)

total_peliculas = len(
    df_filtrado[df_filtrado["type"] == "Movie"]
)

total_series = len(
    df_filtrado[df_filtrado["type"] == "TV Show"]
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total de títulos",
        f"{total_titulos:,}"
    )

with col2:
    st.metric(
        "Películas",
        f"{total_peliculas:,}"
    )

with col3:
    st.metric(
        "Series",
        f"{total_series:,}"
    )


st.divider()


# ==========================================
# TEXTOS ALEATORIOS
# ==========================================

textos_tipo = [
    "Netflix reúne películas y series de diferentes partes del mundo.",
    "Explora la variedad de formatos disponibles en la plataforma.",
    "El contenido audiovisual permite identificar tendencias de entretenimiento.",
    "Las películas y series representan diferentes formas de contar historias."
]

textos_paises = [
    "La producción audiovisual de Netflix tiene presencia internacional.",
    "Distintos países aportan historias y culturas al catálogo.",
    "El análisis geográfico permite conocer el origen de los contenidos.",
    "La diversidad de países enriquece la oferta de entretenimiento."
]

textos_generos = [
    "Los géneros permiten identificar las preferencias narrativas del catálogo.",
    "Netflix ofrece diferentes categorías para distintos públicos.",
    "La variedad de géneros refleja la diversidad de contenidos.",
    "Cada título puede estar asociado a más de una categoría."
]


# ==========================================
# PESTAÑAS
# ==========================================

tab1, tab2, tab3 = st.tabs([
    "🎞️ Tipo de contenido",
    "🌎 Países",
    "🎭 Géneros"
])


# ==========================================
# PESTAÑA 1: TIPO DE CONTENIDO
# ==========================================

with tab1:

    st.subheader("Distribución por tipo de contenido")

    st.markdown(
        f'<div class="texto-aleatorio">{random.choice(textos_tipo)}</div>',
        unsafe_allow_html=True
    )

    conteo_tipo = (
        df_filtrado["type"]
        .value_counts()
        .reset_index()
    )

    conteo_tipo.columns = ["Tipo", "Cantidad"]

    if not conteo_tipo.empty:

        fig = px.pie(
            conteo_tipo,
            names="Tipo",
            values="Cantidad",
            hole=0.45,
            color_discrete_sequence=[
                COLOR_2,
                COLOR_3
            ]
        )

        fig.update_layout(
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(color=COLOR_1),
            height=450
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("No hay datos para mostrar con los filtros seleccionados.")


# ==========================================
# PESTAÑA 2: PAÍSES
# ==========================================

with tab2:

    st.subheader("Principales países productores")

    st.markdown(
        f'<div class="texto-aleatorio">{random.choice(textos_paises)}</div>',
        unsafe_allow_html=True
    )

    df_paises = df_filtrado.copy()

    df_paises["country"] = df_paises["country"].apply(
        separar_categorias
    )

    df_paises = df_paises.explode("country")

    conteo_paises = (
        df_paises.groupby("country")["show_id"]
        .nunique()
        .reset_index()
    )

    conteo_paises.columns = [
        "País",
        "Cantidad"
    ]

    conteo_paises = conteo_paises.sort_values(
        "Cantidad",
        ascending=False
    )

    if not conteo_paises.empty:

        principales = conteo_paises.head(20)

        fig = generar_grafico(
            principales,
            "País",
            COLOR_2
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("No hay países disponibles para mostrar.")


# ==========================================
# PESTAÑA 3: GÉNEROS
# ==========================================

with tab3:

    st.subheader("Distribución por géneros")

    st.markdown(
        f'<div class="texto-aleatorio">{random.choice(textos_generos)}</div>',
        unsafe_allow_html=True
    )

    df_generos = df_filtrado.copy()

    df_generos["listed_in"] = df_generos["listed_in"].apply(
        separar_categorias
    )

    df_generos = df_generos.explode("listed_in")

    conteo_generos = (
        df_generos.groupby("listed_in")["show_id"]
        .nunique()
        .reset_index()
    )

    conteo_generos.columns = [
        "Género",
        "Cantidad"
    ]

    conteo_generos = conteo_generos.sort_values(
        "Cantidad",
        ascending=False
    )

    if not conteo_generos.empty:

        principales_generos = conteo_generos.head(20)

        fig = generar_grafico(
            principales_generos,
            "Género",
            COLOR_3
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("No hay géneros disponibles para mostrar.")


# ==========================================
# TABLA DE DATOS
# ==========================================

st.divider()

with st.expander("📋 Consultar tabla de datos"):

    st.markdown("### Información de los títulos de Netflix")

    st.dataframe(
        df_filtrado,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Se muestran {len(df_filtrado):,} registros."
    )


# ==========================================
# NOTA FINAL
# ==========================================

st.markdown(
    f"""
    <div style="
        text-align:center;
        color:{COLOR_2};
        padding:20px;
        font-size:13px;
    ">
        Dashboard de Netflix | Análisis de películas y series
    </div>
    """,
    unsafe_allow_html=True
)
