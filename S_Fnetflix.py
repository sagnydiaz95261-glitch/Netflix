import pandas as pd
import plotly.express as px
import streamlit as st

# --------------------------------------------------
# CONFIGURACIÓN GENERAL
# --------------------------------------------------

st.set_page_config(
    page_title="Dashboard Netflix",
    page_icon="🎬",
    layout="wide"
)

URL = "https://raw.githubusercontent.com/sagnydiaz95261-glitch/Netflix/main/netflix_titles.csv"

NEGRO = "#000000"
ROJO_OSCURO = "#830000"
ROJO = "#BC0202"

# --------------------------------------------------
# ESTILOS
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #FFFFFF;
    color: #111111;
}

[data-testid="stSidebar"] {
    background-color: #111111;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

h1, h2, h3, h4, p, label {
    color: #111111 !important;
}

h1 {
    font-weight: 800;
}

h2, h3 {
    font-weight: 700;
}

.stMetric {
    background-color: #F2F2F2;
    padding: 18px;
    border-radius: 12px;
    border-left: 5px solid #BC0202;
}

.stMetric label {
    color: #333333 !important;
    font-weight: 700;
}

.stMetric [data-testid="stMetricValue"] {
    color: #830000 !important;
    font-weight: 800;
}

.tarjeta {
    background-color: #F4F4F4;
    border-radius: 14px;
    padding: 20px;
    min-height: 145px;
    border-top: 5px solid #BC0202;
    margin-bottom: 15px;
}

.tarjeta h3 {
    color: #830000 !important;
    font-size: 19px;
    margin-bottom: 10px;
}

.tarjeta p {
    color: #222222 !important;
    font-size: 15px;
}

.interpretacion {
    background-color: #FCEAEA;
    border-left: 5px solid #BC0202;
    border-radius: 8px;
    padding: 12px 16px;
    margin-top: 8px;
    margin-bottom: 25px;
    color: #222222 !important;
}

.interpretacion p {
    color: #222222 !important;
    margin: 0;
}

.stButton button {
    background-color: #BC0202;
    color: white !important;
    border-radius: 8px;
    border: none;
    font-weight: bold;
}

.stButton button:hover {
    background-color: #830000;
    color: white !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid #CCCCCC;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# CARGA Y LIMPIEZA DE DATOS
# --------------------------------------------------

@st.cache_data
def cargar_datos():
    datos = pd.read_csv(URL, encoding="utf-8-sig")

    columnas_texto = [
        "type", "title", "director", "cast",
        "country", "rating", "duration",
        "listed_in", "description"
    ]

    for columna in columnas_texto:
        if columna in datos.columns:
            datos[columna] = (
                datos[columna]
                .fillna("Sin información")
                .astype(str)
                .str.strip()
            )

    datos["release_year"] = pd.to_numeric(
        datos["release_year"], errors="coerce"
    )

    datos["date_added"] = (
        datos["date_added"]
        .astype(str)
        .str.strip()
    )

    datos["date_added"] = pd.to_datetime(
        datos["date_added"],
        errors="coerce"
    )

    datos["year_added"] = datos["date_added"].dt.year

    return datos


datos = cargar_datos()

# Verificar columnas necesarias
columnas_necesarias = [
    "show_id", "type", "title", "country",
    "release_year", "rating", "listed_in",
    "duration", "date_added"
]

faltantes = [
    columna for columna in columnas_necesarias
    if columna not in datos.columns
]

if faltantes:
    st.error(f"Faltan columnas en el archivo: {faltantes}")
    st.stop()


# --------------------------------------------------
# FUNCIONES
# --------------------------------------------------

def separar_valores(valor):
    if pd.isna(valor) or valor == "Sin información":
        return []
    return [elemento.strip() for elemento in str(valor).split(",")]


def filtrar_datos(datos, tipos, paises, clasificaciones, anios):
    filtrados = datos.copy()

    if tipos:
        filtrados = filtrados[
            filtrados["type"].isin(tipos)
        ]

    if paises:
        filtrados = filtrados[
            filtrados["country"].apply(
                lambda x: any(p in separar_valores(x) for p in paises)
            )
        ]

    if clasificaciones:
        filtrados = filtrados[
            filtrados["rating"].isin(clasificaciones)
        ]

    if anios:
        filtrados = filtrados[
            filtrados["release_year"].isin(anios)
        ]

    return filtrados


def estilo_grafica(fig):
    fig.update_layout(
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(color="#111111"),
        title_font=dict(color="#111111", size=18),
        xaxis=dict(
            title_font=dict(color="#111111"),
            tickfont=dict(color="#222222"),
            gridcolor="#DDDDDD"
        ),
        yaxis=dict(
            title_font=dict(color="#111111"),
            tickfont=dict(color="#222222"),
            gridcolor="#DDDDDD"
        ),
        legend=dict(
            font=dict(color="#111111")
        ),
        margin=dict(l=20, r=20, t=55, b=20)
    )
    return fig


def mostrar_interpretacion(texto):
    st.markdown(
        f"""
        <div class="interpretacion">
            <p><b>Interpretación:</b> {texto}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


# --------------------------------------------------
# TÍTULO E INTRODUCCIÓN
# --------------------------------------------------

st.title("🎬 NETFLIX DASHBOARD")

st.markdown(
    "### Análisis de películas y series disponibles en Netflix"
)

st.write(
    "Este dashboard presenta un análisis exploratorio del catálogo "
    "de Netflix, considerando sus tipos de contenido, años de lanzamiento, "
    "países, categorías y otras características."
)

st.divider()


# --------------------------------------------------
# TARJETAS DESCRIPTIVAS
# --------------------------------------------------

st.subheader("Exploración del catálogo")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div class="tarjeta">
        <h3>🎬 Catálogo audiovisual</h3>
        <p>Exploración de películas y series disponibles en el conjunto de datos.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="tarjeta">
        <h3>🌎 Distribución geográfica</h3>
        <p>Identificación de los países asociados a las producciones.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="tarjeta">
        <h3>📅 Evolución temporal</h3>
        <p>Análisis de los años de lanzamiento y de incorporación al catálogo.</p>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="tarjeta">
        <h3>📊 Tendencias del contenido</h3>
        <p>Exploración de categorías, clasificaciones y duración.</p>
    </div>
    """, unsafe_allow_html=True)

st.divider()


# --------------------------------------------------
# FILTROS
# --------------------------------------------------

st.sidebar.title("🎛️ Filtros")

tipos_disponibles = sorted(datos["type"].dropna().unique())
paises_disponibles = sorted({
    pais
    for valor in datos["country"].dropna()
    for pais in separar_valores(valor)
    if pais != "Sin información"
})

clasificaciones_disponibles = sorted(
    datos["rating"].dropna().unique()
)

anios_disponibles = sorted(
    datos["release_year"].dropna().astype(int).unique()
)

tipos_seleccionados = st.sidebar.multiselect(
    "Tipo de contenido",
    tipos_disponibles,
    default=tipos_disponibles
)

paises_seleccionados = st.sidebar.multiselect(
    "País",
    paises_disponibles
)

clasificaciones_seleccionadas = st.sidebar.multiselect(
    "Clasificación",
    clasificaciones_disponibles
)

anios_seleccionados = st.sidebar.multiselect(
    "Año de lanzamiento",
    anios_disponibles
)

if st.sidebar.button("Restablecer filtros"):
    st.rerun()


# Aplicar filtros
df = filtrar_datos(
    datos,
    tipos_seleccionados,
    paises_seleccionados,
    clasificaciones_seleccionadas,
    anios_seleccionados
)

if df.empty:
    st.warning("No hay datos para los filtros seleccionados.")
    st.stop()


# --------------------------------------------------
# INDICADORES
# --------------------------------------------------

st.subheader("Resumen del catálogo")

total_titulos = df["show_id"].nunique()
total_peliculas = df[df["type"] == "Movie"]["show_id"].nunique()
total_series = df[df["type"] == "TV Show"]["show_id"].nunique()

m1, m2, m3 = st.columns(3)

m1.metric("Total de títulos", f"{total_titulos:,}")
m2.metric("Películas", f"{total_peliculas:,}")
m3.metric("Series", f"{total_series:,}")

st.divider()


# --------------------------------------------------
# 1. TIPO DE CONTENIDO
# --------------------------------------------------

st.subheader("1. Clasificación de películas y series")

conteo_tipo = (
    df.groupby("type")["show_id"]
    .nunique()
    .reset_index(name="Cantidad")
)

fig_tipo = px.pie(
    conteo_tipo,
    names="type",
    values="Cantidad",
    hole=0.45,
    color="type",
    color_discrete_map={
        "Movie": ROJO,
        "TV Show": NEGRO
    },
    title="Distribución de películas y series"
)

fig_tipo.update_traces(
    textposition="inside",
    textinfo="percent+label",
    textfont=dict(color="white", size=13)
)

fig_tipo = estilo_grafica(fig_tipo)

st.plotly_chart(fig_tipo, use_container_width=True)

mostrar_interpretacion(
    "Permite comparar la proporción de películas y series dentro del catálogo."
)


# --------------------------------------------------
# 2. AÑOS DE LANZAMIENTO
# --------------------------------------------------

st.subheader("2. Años de lanzamiento del contenido")

anios = (
    df.dropna(subset=["release_year"])
    .groupby("release_year")["show_id"]
    .nunique()
    .reset_index(name="Cantidad")
    .sort_values("release_year")
)

fig_anios = px.line(
    anios,
    x="release_year",
    y="Cantidad",
    markers=True,
    title="Cantidad de títulos por año de lanzamiento"
)

fig_anios.update_traces(
    line=dict(color=ROJO, width=3),
    marker=dict(size=7, color=ROJO)
)

fig_anios.update_layout(
    xaxis_title="Año de lanzamiento",
    yaxis_title="Cantidad de títulos"
)

fig_anios = estilo_grafica(fig_anios)

st.plotly_chart(fig_anios, use_container_width=True)

mostrar_interpretacion(
    "Muestra cómo se distribuyen los títulos según su año de lanzamiento."
)


# --------------------------------------------------
# 3. PAÍSES
# --------------------------------------------------

st.subheader("3. Países asociados a las producciones")

df_paises = df[["show_id", "country"]].copy()

df_paises["country"] = df_paises["country"].apply(separar_valores)

df_paises = df_paises.explode("country")

df_paises = df_paises[
    df_paises["country"].notna()
    & (df_paises["country"] != "Sin información")
]

conteo_paises = (
    df_paises.groupby("country")["show_id"]
    .nunique()
    .reset_index(name="Cantidad")
    .sort_values("Cantidad", ascending=False)
    .head(15)
)

fig_paises = px.bar(
    conteo_paises.sort_values("Cantidad"),
    x="Cantidad",
    y="country",
    orientation="h",
    title="15 países con más títulos asociados",
    labels={
        "country": "País",
        "Cantidad": "Cantidad de títulos"
    },
    color="Cantidad",
    color_continuous_scale=["#830000", "#BC0202"]
)

fig_paises = estilo_grafica(fig_paises)

st.plotly_chart(fig_paises, use_container_width=True)

mostrar_interpretacion(
    "Identifica los países que aparecen con mayor frecuencia en las producciones."
)


# --------------------------------------------------
# 4. CATEGORÍAS
# --------------------------------------------------

st.subheader("4. Principales categorías audiovisuales")

df_generos = df[["show_id", "listed_in"]].copy()

df_generos["listed_in"] = df_generos["listed_in"].apply(separar_valores)

df_generos = df_generos.explode("listed_in")

df_generos = df_generos[
    df_generos["listed_in"].notna()
    & (df_generos["listed_in"] != "Sin información")
]

conteo_generos = (
    df_generos.groupby("listed_in")["show_id"]
    .nunique()
    .reset_index(name="Cantidad")
    .sort_values("Cantidad", ascending=False)
    .head(15)
)

fig_generos = px.bar(
    conteo_generos.sort_values("Cantidad"),
    x="Cantidad",
    y="listed_in",
    orientation="h",
    title="15 categorías más frecuentes",
    labels={
        "listed_in": "Categoría",
        "Cantidad": "Cantidad de títulos"
    },
    color="Cantidad",
    color_continuous_scale=["#830000", "#BC0202"]
)

fig_generos = estilo_grafica(fig_generos)

st.plotly_chart(fig_generos, use_container_width=True)

mostrar_interpretacion(
    "Presenta las categorías más frecuentes entre películas y series."
)


# --------------------------------------------------
# 5. CLASIFICACIÓN DE AUDIENCIA
# --------------------------------------------------

st.subheader("5. Clasificación del contenido según la audiencia")

conteo_rating = (
    df.groupby("rating")["show_id"]
    .nunique()
    .reset_index(name="Cantidad")
    .sort_values("Cantidad", ascending=False)
)

fig_rating = px.bar(
    conteo_rating,
    x="rating",
    y="Cantidad",
    title="Distribución según clasificación de audiencia",
    labels={
        "rating": "Clasificación",
        "Cantidad": "Cantidad de títulos"
    },
    color="Cantidad",
    color_continuous_scale=["#830000", "#BC0202"]
)

fig_rating.update_layout(xaxis_tickangle=-35)

fig_rating = estilo_grafica(fig_rating)

st.plotly_chart(fig_rating, use_container_width=True)

mostrar_interpretacion(
    "Permite observar qué clasificaciones de audiencia son más comunes."
)


# --------------------------------------------------
# 6. EVOLUCIÓN DEL CONTENIDO AGREGADO
# --------------------------------------------------

st.subheader("6. Evolución de películas y series agregadas a Netflix")

df_evolucion = df.dropna(subset=["year_added"]).copy()

if not df_evolucion.empty:

    evolucion = (
        df_evolucion.groupby(["year_added", "type"])["show_id"]
        .nunique()
        .reset_index(name="Cantidad")
        .sort_values("year_added")
    )

    fig_evolucion = px.line(
        evolucion,
        x="year_added",
        y="Cantidad",
        color="type",
        markers=True,
        title="Títulos agregados por año y tipo de contenido",
        labels={
            "year_added": "Año de incorporación",
            "Cantidad": "Cantidad de títulos",
            "type": "Tipo de contenido"
        },
        color_discrete_map={
            "Movie": ROJO,
            "TV Show": NEGRO
        }
    )

    fig_evolucion = estilo_grafica(fig_evolucion)

    st.plotly_chart(fig_evolucion, use_container_width=True)

    mostrar_interpretacion(
        "Compara la incorporación de películas y series al catálogo a lo largo del tiempo."
    )

else:
    st.info("No hay fechas de incorporación disponibles para los filtros seleccionados.")


# --------------------------------------------------
# 7. DURACIÓN DEL CONTENIDO
# --------------------------------------------------

st.subheader("7. Distribución de la duración del contenido")

df_duracion = df[df["duration"] != "Sin información"].copy()

def obtener_duracion(valor):
    if pd.isna(valor):
        return "Sin información"

    valor = str(valor)

    if "Season" in valor:
        return "Series"

    if "min" in valor:
        return "Películas"

    return "Sin información"


df_duracion["tipo_duracion"] = df_duracion["duration"].apply(
    obtener_duracion
)

conteo_duracion = (
    df_duracion[df_duracion["tipo_duracion"] != "Sin información"]
    .groupby(["type", "tipo_duracion"])["show_id"]
    .nunique()
    .reset_index(name="Cantidad")
)

if not conteo_duracion.empty:

    fig_duracion = px.bar(
        conteo_duracion,
        x="type",
        y="Cantidad",
        color="tipo_duracion",
        barmode="group",
        title="Distribución de películas y series según su duración",
        labels={
            "type": "Tipo de contenido",
            "Cantidad": "Cantidad de títulos",
            "tipo_duracion": "Unidad de duración"
        },
        color_discrete_map={
            "Películas": ROJO,
            "Series": NEGRO
        }
    )

    fig_duracion = estilo_grafica(fig_duracion)

    st.plotly_chart(fig_duracion, use_container_width=True)

    mostrar_interpretacion(
        "Distingue las películas, cuya duración se expresa en minutos, "
        "de las series, cuya duración se registra en temporadas."
    )

else:
    st.info("No hay datos de duración para los filtros seleccionados.")


# --------------------------------------------------
# TABLA DE DATOS
# --------------------------------------------------

st.divider()

st.subheader("📋 Consulta de datos")

st.write(
    "Explora los registros que corresponden a los filtros seleccionados."
)

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)

# Descargar datos filtrados
csv = df.to_csv(index=False).encode("utf-8-sig")

st.download_button(
    label="📥 Descargar datos filtrados",
    data=csv,
    file_name="datos_netflix_filtrados.csv",
    mime="text/csv"
)


# --------------------------------------------------
# PIE DE PÁGINA
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div style="text-align:center; padding:15px;">
        <p style="color:#830000 !important; font-weight:bold;">
            PROYECTO DE ANÁLISIS EXPLORATORIO DE DATOS
        </p>
        <p style="color:#333333 !important;">
            Fuente: Netflix Movies and TV Shows - Kaggle
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
