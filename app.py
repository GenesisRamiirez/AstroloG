import pandas as pd
import streamlit as st
from astropy.time import Time

from simcampo.catalog import consultar_estrellas
from simcampo.engine import ejecutar_simulacion as simular_backend
from simcampo.widgets import widget_campo_estelar, widget_domo_celeste

from ui.components import (
    render_barra_superior,
    render_cajitas_metricas,
    render_estado_y_alertas,
)
from ui.landing import render_portada
from ui.sidebar import render_sidebar
from ui.styles import aplicar_estilos

st.set_page_config(page_title="Simulador de campos estelares", layout="wide")
aplicar_estilos()
render_portada()


def _clasificar_cielo(sol_alt_deg: float) -> str:
    if sol_alt_deg <= -18.0:
        return "Noche astronómica"
    if sol_alt_deg <= -12.0:
        return "Crepúsculo astronómico"
    if sol_alt_deg <= -6.0:
        return "Crepúsculo náutico"
    if sol_alt_deg < 0.0:
        return "Crepúsculo civil"
    return "Día"


@st.cache_data(ttl=1800, show_spinner="Consultando estrellas en Gaia DR3...")
def obtener_estrellas_df(
    ra_deg: float,
    dec_deg: float,
    radio_arcmin: float,
    dt_utc_iso: str,
    mag_limite: float,
) -> pd.DataFrame:
    """Llama a catalog.py, convierte Table -> DataFrame y adapta nombres para plots.py."""
    tabla = consultar_estrellas(
        ra=ra_deg,
        dec=dec_deg,
        radio_arcmin=radio_arcmin,
        fecha_observacion=Time(dt_utc_iso, scale="utc"),
        max_estrellas=150,
        mag_limite=mag_limite,
    )
    if len(tabla) == 0:
        return pd.DataFrame()

    df = tabla.to_pandas()
    if "Gmag" in df.columns:
        df = df[df["Gmag"] <= mag_limite].copy()

    # CORRECCIÓN 1: Traducimos los nombres de columnas de catalog.py a lo que pide plots.py
    df["ra"] = df["RA_observacion"] if "RA_observacion" in df.columns else df["RA_ICRS"]
    df["dec"] = df["Dec_observacion"] if "Dec_observacion" in df.columns else df["DE_ICRS"]

    if "Gmag" in df.columns:
        df["mag"] = df["Gmag"]
        df["gmag"] = df["Gmag"]
    if "BP-RP" in df.columns:
        df["bp_rp"] = df["BP-RP"]
    if "Source" in df.columns:
        df["source_id"] = df["Source"].astype(str)
    # Traducimos los nombres de columnas de VizieR (catalog.py) a los de Gaia TAP (plots.py)
    df["ra"] = df["RA_observacion"] if "RA_observacion" in df.columns else df["RA_ICRS"]
    df["dec"] = df["Dec_observacion"] if "Dec_observacion" in df.columns else df["DE_ICRS"]

    if "Gmag" in df.columns:
        df["phot_g_mean_mag"] = df["Gmag"]
        df["mag"] = df["Gmag"]
        df["gmag"] = df["Gmag"]
    if "BP-RP" in df.columns:
        df["bp_rp"] = df["BP-RP"]
    if "Source" in df.columns:
        df["source_id"] = df["Source"].astype(str)
    if "Plx" in df.columns:
        df["parallax"] = df["Plx"]
        
    return df


def correr_todo(entradas: dict):
    """Conecta engine.py + catalog.py y prepara los datos para la UI."""
    pos_previa = st.session_state.get("posicion_telescopio", (0.0, 90.0))

    # 1. Cálculos astronómicos, límites y trayectoria (engine.py)
    res = simular_backend(entradas=entradas, posicion_actual=pos_previa)
    res["estado_cielo"] = _clasificar_cielo(res["sol_altitud_deg"])

    if not res["bloqueado"]:
        st.session_state.posicion_telescopio = (res["azimut_deg"], res["altitud_deg"])

    # 2. Consulta al catálogo Gaia DR3 (catalog.py)
    try:
        df_estrellas = obtener_estrellas_df(
            ra_deg=res["ra_deg"],
            dec_deg=res["dec_deg"],
            radio_arcmin=entradas["radio_campo"] * 60.0,  # CORRECCIÓN 2: grados -> minutos de arco
            dt_utc_iso=entradas["dt_utc"].isoformat(),
            mag_limite=entradas["mag_limite"],
        )
        fuente = "Gaia DR3 (VizieR)"
    except Exception as e:
        st.warning(f"No se pudo descargar el catálogo Gaia DR3: {e}")
        df_estrellas = pd.DataFrame()
        fuente = "Sin conexión al catálogo"

    st.session_state.resultado = res
    st.session_state.df_estrellas = df_estrellas
    st.session_state.fuente_datos = fuente
    st.session_state.sitio_actual = entradas["sitio"]


calcular, entradas = render_sidebar()

if calcular or "resultado" not in st.session_state:
    try:
        correr_todo(entradas)
    except ValueError as e:
        st.error(f"Revisa las coordenadas o parámetros ingresados: {e}")
        st.stop()

res = st.session_state.resultado

sonido_activo = render_barra_superior()
render_estado_y_alertas(res, st.session_state.sitio_actual, sonido_activo)
render_cajitas_metricas(res)

# --- GRÁFICOS DE PLOTLY (lado a lado) ---
col_domo, col_campo = st.columns(2)
with col_domo:
    widget_domo_celeste(res)

with col_campo:
    widget_campo_estelar(
        df_estrellas=st.session_state.df_estrellas,
        ra_centro_deg=res["ra_deg"],
        dec_centro_deg=res["dec_deg"],
        nombre_objetivo=res["nombre_objeto"],
        fuente_datos=st.session_state.fuente_datos,
    )