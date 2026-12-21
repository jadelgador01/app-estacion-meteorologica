
import requests
import streamlit as st
import pandas as pd

from datetime import datetime
from streamlit_autorefresh import st_autorefresh


# ==========================================
# CONFIGURACIÓN DE LA APLICACIÓN
# ==========================================

st.set_page_config(
    page_title="Mi estación meteorológica",
    page_icon="⛅",
    layout="wide"
)

URL_API = "https://servidor-meteo-1bach-juanandres.onrender.com/api/estado"

INTERVALO_ACTUALIZACION = 30_000  # 30 segundos



# ==========================================
# DISEÑO VISUAL
# ==========================================

# ==========================================
# DISEÑO VISUAL
# ==========================================

st.markdown("""
<style>
    /* Fondo general */
    .stApp {
        background-color: #EAF1F8;
        color: #172B45;
    }

    /* Texto general */
    .stApp p,
    .stApp li,
    .stApp label,
    .stMarkdown {
        color: #172B45;
    }

    /* Títulos */
    h1, h2, h3, h4 {
        color: #123456 !important;
        font-weight: 800 !important;
    }

    /* Tarjetas de mediciones */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        padding: 20px;
        border-radius: 14px;
        border: 2px solid #C5D8EB;
        box-shadow: 0 3px 8px rgba(0,0,0,0.08);
    }

    /* Nombres de mediciones */
    div[data-testid="stMetricLabel"] {
        color: #24496D !important;
    }

    /* Valores numéricos */
    div[data-testid="stMetricValue"] {
        color: #102E50 !important;
        font-weight: 800 !important;
    }

    /* Cabecera */
    .cabecera {
        background: linear-gradient(120deg, #102B46, #2878B5);
        padding: 28px;
        border-radius: 16px;
        color: white;
        margin-bottom: 20px;
    }

    .cabecera h1 {
        color: white !important;
    }

    .cabecera p {
        color: #FFFFFF !important;
        font-size: 17px;
    }

    /* Tarjetas */
    .tarjeta {
        background-color: white;
        padding: 18px;
        border-radius: 14px;
        border: 2px solid #C5D8EB;
    }

    /* Tablas */
    [data-testid="stDataFrame"] {
        background-color: white;
        border-radius: 10px;
    }

    /* Botones */
    .stButton button,
    .stDownloadButton button {
        background-color: #175B91;
        color: white !important;
        border-radius: 10px;
        font-weight: bold;
    }

    /* BARRAS DE AVISOS */

    /* Verde: éxito */
    div[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) {
        background-color: #167447 !important;
    }

    /* Naranja: advertencia */
    div[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) {
        background-color: #A85D00 !important;
    }

    /* Rojo: error */
    div[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) {
        background-color: #B52B35 !important;
    }

    /* Azul: información */
    div[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) {
        background-color: #17649B !important;
    }

    /* Texto blanco en las barras */
    div[data-testid="stAlert"] p,
    div[data-testid="stAlert"] span,
    div[data-testid="stAlert"] div {
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }

    /* Expansores */
    [data-testid="stExpander"] {
        background-color: white;
        border: 1px solid #B9CEE3;
        border-radius: 12px;
    }

    /* Separadores */
    hr {
        border-color: #B9CEE3;
    }

    /* Texto secundario */
    [data-testid="stCaptionContainer"] p {
        color: #344D68 !important;
    }

</style>
""", unsafe_allow_html=True)


# ==========================================
# ACTUALIZACIÓN AUTOMÁTICA
# ==========================================

st_autorefresh(
    interval=INTERVALO_ACTUALIZACION,
    key="actualizacion_meteorologica"
)


# ==========================================
# HISTORIAL DE MEDICIONES
# ==========================================

if "historial" not in st.session_state:
    st.session_state.historial = []

if "ultima_actualizacion" not in st.session_state:
    st.session_state.ultima_actualizacion = None


# ==========================================
# FUNCIÓN PARA OBTENER DATOS
# ==========================================

def obtener_datos():

    try:
        respuesta = requests.get(
            URL_API,
            timeout=20
        )

        respuesta.raise_for_status()

        datos = respuesta.json()

        if not isinstance(datos, dict):
            return None

        return datos

    except (requests.RequestException, ValueError):
        return None


# ==========================================
# CONVERSIÓN SEGURA DE VALORES
# ==========================================

def numero(valor):

    try:
        if valor is None:
            return None

        resultado = float(valor)

        if pd.isna(resultado):
            return None

        return resultado

    except (ValueError, TypeError):
        return None


# ==========================================
# CÁLCULO DE SENSACIÓN TÉRMICA
# ==========================================

def calcular_sensacion_termica(temp, humedad, viento):

    if temp is None:
        return None

    # Índice de calor (fórmula NOAA)
    if temp >= 27 and humedad is not None and humedad >= 40:

        t = temp * 9 / 5 + 32

        hi = (
            -42.379
            + 2.04901523 * t
            + 10.14333127 * humedad
            - 0.22475541 * t * humedad
            - 0.00683783 * t ** 2
            - 0.05481717 * humedad ** 2
            + 0.00122874 * t ** 2 * humedad
            + 0.00085282 * t * humedad ** 2
            - 0.00000199 * t ** 2 * humedad ** 2
        )

        # Ajustes de la fórmula NOAA
        if humedad < 13 and 80 <= t <= 112:
            hi -= (
                (13 - humedad) / 4
                * ((17 - abs(t - 95)) / 17) ** 0.5
            )

        elif humedad > 85 and 80 <= t <= 87:
            hi += (
                (humedad - 85) / 10
                * ((87 - t) / 5)
            )

        return round((hi - 32) * 5 / 9, 1)

    # Sensación térmica por viento (wind chill)
    if temp <= 10 and viento is not None and viento >= 4.8:

        sensacion = (
            13.12
            + 0.6215 * temp
            - 11.37 * viento ** 0.16
            + 0.3965 * temp * viento ** 0.16
        )

        return round(sensacion, 1)

    return round(temp, 1)


# ==========================================
# CABECERA
# ==========================================

st.markdown("""
<div class="cabecera">
    <h1>⛅ Mi estación meteorológica</h1>
    <p>Panel de control meteorológico en tiempo real</p>
</div>
""", unsafe_allow_html=True)

st.caption("📡 Datos recibidos desde tu servidor de Render")


# ==========================================
# CONSULTAR API
# ==========================================

datos = obtener_datos()


if datos:

    temperatura = numero(datos.get("temperatura_C"))
    humedad = numero(datos.get("humedad_pct"))
    viento = numero(datos.get("viento_kmh"))
    lluvia = numero(datos.get("lluvia_acumulada_mm"))

    # Comprobar que los valores son válidos
    if humedad is not None and not 0 <= humedad <= 100:
        humedad = None

    if viento is not None and viento < 0:
        viento = None

    if lluvia is not None and lluvia < 0:
        lluvia = None

    # Fecha de recepción de los datos
    ahora = datetime.now()

    fecha_api = datos.get("fecha", "Sin dato")

    # Guardar medición
    medicion = {
        "fecha": ahora,
        "temperatura": temperatura,
        "humedad": humedad,
        "viento": viento,
        "lluvia": lluvia
    }

    st.session_state.historial.append(medicion)

    # Limitar historial a 500 mediciones
    st.session_state.historial = (
        st.session_state.historial[-500:]
    )

    st.session_state.ultima_actualizacion = ahora

    # ======================================
    # SENSACIÓN TÉRMICA
    # ======================================

    sensacion = calcular_sensacion_termica(
        temperatura,
        humedad,
        viento
    )

    # ======================================
    # ESTADO DE CONEXIÓN
    # ======================================

    st.success("🟢 Estación conectada correctamente")

    st.caption(
        f"Última actualización del servidor: {fecha_api}"
    )

    # ======================================
    # MEDICIONES PRINCIPALES
    # ======================================

    st.subheader("🌤️ Condiciones meteorológicas actuales")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "🌡️ Temperatura",
            f"{temperatura:.1f} °C" if temperatura is not None else "--"
        )

    with col2:
        st.metric(
            "💧 Humedad",
            f"{humedad:.1f} %" if humedad is not None else "--"
        )

    with col3:
        st.metric(
            "💨 Velocidad del viento",
            f"{viento:.1f} km/h" if viento is not None else "--"
        )

    col4, col5, col6 = st.columns(3)

    with col4:
        st.metric(
            "🌧️ Lluvia acumulada",
            f"{lluvia:.1f} mm" if lluvia is not None else "--"
        )

    with col5:
        st.metric(
            "🌡️ Sensación térmica",
            f"{sensacion:.1f} °C" if sensacion is not None else "--"
        )

    with col6:
        if temperatura is not None:
            if temperatura >= 30:
                estado = "Caluroso"
            elif temperatura >= 20:
                estado = "Agradable"
            elif temperatura >= 10:
                estado = "Fresco"
            else:
                estado = "Frío"
        else:
            estado = "Sin datos"

        st.metric(
            "🌤️ Estado térmico",
            estado
        )

    # ======================================
    # TEMPERATURA MÁXIMA Y MÍNIMA
    # ======================================

    st.divider()

    st.subheader("📊 Temperaturas máximas y mínimas")

    historial = pd.DataFrame(
        st.session_state.historial
    )

    temperaturas_validas = historial[
        "temperatura"
    ].dropna()

    if not temperaturas_validas.empty:

        maxima = temperaturas_validas.max()
        minima = temperaturas_validas.min()

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "🔥 Temperatura máxima",
            f"{maxima:.1f} °C"
        )

        c2.metric(
            "❄️ Temperatura mínima",
            f"{minima:.1f} °C"
        )

        c3.metric(
            "📈 Mediciones guardadas",
            len(historial)
        )

    else:
        st.info("Todavía no hay suficientes datos de temperatura.")

    # ======================================
    # GRÁFICAS
    # ======================================

    st.divider()

    st.subheader("📈 Evolución meteorológica")

    if len(historial) >= 2:

        # Gráfica de temperatura
        st.markdown("#### 🌡️ Evolución de la temperatura")

        grafica_temp = historial[
            ["fecha", "temperatura"]
        ].dropna().set_index("fecha")

        if not grafica_temp.empty:
            st.line_chart(
                grafica_temp,
                use_container_width=True
            )
        else:
            st.info("No hay datos de temperatura.")

        # Gráfica de humedad
        st.markdown("#### 💧 Evolución de la humedad")

        grafica_humedad = historial[
            ["fecha", "humedad"]
        ].dropna().set_index("fecha")

        if not grafica_humedad.empty:
            st.line_chart(
                grafica_humedad,
                use_container_width=True
            )

        # Gráfica de viento
        st.markdown("#### 💨 Evolución del viento")

        grafica_viento = historial[
            ["fecha", "viento"]
        ].dropna().set_index("fecha")

        if not grafica_viento.empty:
            st.line_chart(
                grafica_viento,
                use_container_width=True
            )

    else:
        st.info(
            "Las gráficas aparecerán cuando haya "
            "al menos dos mediciones."
        )

    # ======================================
    # ALERTAS METEOROLÓGICAS
    # ======================================

    st.divider()

    st.subheader("⚠️ Alertas meteorológicas")

    alertas = []

    if temperatura is not None:

        if temperatura >= 35:
            alertas.append(
                ("danger", "🔥 Temperatura muy elevada: "
                 "35 °C o más.")
            )

        elif temperatura >= 30:
            alertas.append(
                ("warning", "🌡️ Hace bastante calor.")
            )

        elif temperatura <= 0:
            alertas.append(
                ("danger", "🥶 Temperatura igual o inferior a 0 °C.")
            )

        elif temperatura < 5:
            alertas.append(
                ("warning", "❄️ Temperatura muy baja.")
            )

    if viento is not None:

        if viento >= 70:
            alertas.append(
                ("danger", "💨 Viento muy fuerte: precaución.")
            )

        elif viento >= 50:
            alertas.append(
                ("warning", "💨 Rachas de viento o viento fuerte.")
            )

    if lluvia is not None:

        if lluvia >= 20:
            alertas.append(
                ("warning", "🌧️ Precipitación acumulada elevada.")
            )

    if humedad is not None and humedad >= 90:
        alertas.append(
            ("warning", "💧 Humedad ambiental muy elevada.")
        )

    if alertas:

        for tipo, mensaje in alertas:

            if tipo == "danger":
                st.error(mensaje)

            else:
                st.warning(mensaje)

    else:
        st.success(
            "✅ No hay alertas meteorológicas según "
            "los umbrales configurados."
        )

    # ======================================
    # TABLA DE HISTORIAL
    # ======================================

    st.divider()

    with st.expander("📋 Consultar historial de mediciones"):

        tabla = historial.copy()

        tabla["fecha"] = tabla["fecha"].dt.strftime(
            "%d/%m/%Y %H:%M:%S"
        )

        tabla = tabla.rename(columns={
            "fecha": "Fecha",
            "temperatura": "Temperatura (°C)",
            "humedad": "Humedad (%)",
            "viento": "Viento (km/h)",
            "lluvia": "Lluvia (mm)"
        })

        st.dataframe(
            tabla.sort_values(
                "Fecha",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

        # Descargar historial
        csv = historial.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="📥 Descargar historial CSV",
            data=csv,
            file_name="historial_meteorologico.csv",
            mime="text/csv"
        )


else:

    # ======================================
    # ERROR DE CONEXIÓN
    # ======================================

    st.error(
        "🔴 No se ha podido conectar con la estación meteorológica."
    )

    st.write(
        "Comprueba que el servidor de Render está funcionando "
        "y que la dirección de la API es correcta."
    )

    # Mostrar datos anteriores si existen
    if st.session_state.historial:

        st.info(
            "Se conservan las mediciones anteriores de esta sesión."
        )

        st.write(
            f"Mediciones guardadas: "
            f"{len(st.session_state.historial)}"
        )


# ==========================================
# PIE DE PÁGINA
# ==========================================

st.divider()

st.caption(
    "⛅ Mi estación meteorológica | "
    "Proyecto de 1.º de Bachillerato"
)

st.caption(
    "Los datos se actualizan automáticamente cada 30 segundos."
)
