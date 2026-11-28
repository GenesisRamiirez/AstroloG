
import streamlit as st
from datetime import datetime, date, time, timedelta
st.set_page_config(page_title="Starfield simulator", layout="wide")   

st.markdown("""
<style>
     div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #111a2c;
        border: 1px solid #22304a;
        border-radius: 12px;
        padding: 12px;
    }
    
    .pill-ok {
        display: inline-block;
        background-color: rgba(34, 197, 94, 0.15);
        color: #4ade80;
        border: 1px solid rgba(74, 222, 128, 0.4);
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 600;
    }
  
    .alert-amber {
        background-color: rgba(245, 158, 11, 0.12);
        border: 1px solid rgba(245, 158, 11, 0.5);
        border-radius: 10px;
        padding: 14px 18px;
        margin: 12px 0;
    }
</style>
""", unsafe_allow_html=True)

if "en_simulador" not in st.session_state:
    st.session_state.en_simulador = False

if not st.session_state.en_simulador:
    _, centro, _ = st.columns([1, 2, 1])

    with centro:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.caption("RETO 11 · COAFINA · UNIVERSIDAD DE LOS ANDES · CIDATA")
        st.title("Antes de mover el telescopio")
        st.subheader("Simulador abierto de apuntamiento y campos estelares")

        st.write(
            "Verifica la visibilidad de un objeto celeste, comprueba los límites "
            "operativos del horizonte y ángulo horario, y visualiza el campo estelar "
            "real antes de iniciar una observación."
        )

        st.info("Simulación formativa: esta herramienta no envía comandos a ningún telescopio físico.")

        if st.button("Iniciar simulación →", type="primary", use_container_width=True):
            st.session_state.en_simulador = True
            st.rerun()
    st.stop()

st.title("Starfield simulator")
st.caption("Challenge 11 · Universidad de los Andes · CIDATA")

SITIOS = {
    "Llano del Hato (Mérida)": (8.79, -70.87, 3600),
    "Personalizado": (0.0, 0.0, 0),
}

ZONAS_HORARIAS = {
    "America/Caracas (UTC-4)": -4,
    "UTC (UTC+0)": 0,
    "America/Bogota (UTC-5)": -5,
    "America/Santiago (UTC-3)": -3,
}

def ejecutar_simulacion(entradas: dict) -> dict:
    #muchachos dejo estoy aqui para conectar los datos con las funciones y lo que deberiamos devolver 
    # entradas["lat"], entradas["lon"], entradas["altura"],
    # entradas["dt_utc"], entradas["ra_texto"], entradas["dec_texto"],
    # entradas["radio_campo"], entradas["mag_limite"]

    return {
        "nombre_objeto": "M42",
        "visible": True,
        "altitud_deg": 32.9,
        "minimo_operativo_deg": 20.0,
        "azimut_deg": 102.3,
        "punto_cardinal": "Este-sureste",
        "angulo_horario_h": -3.69,
        "limite_ha_h": 4.0,
        "sol_altitud_deg": -45.0,
        "estado_cielo": "Noche astronómica",
        "tiempo_giro_s": 102,  # 1 min 42 s
        # nivel_alerta puede ser: "ok", "advertencia", "peligro"
        "nivel_alerta": "advertencia",
        "titulo_alerta": "Estás cerca del límite de ángulo horario.",
        "mensaje_alerta": (
            "El objeto está a 3,69 h del meridiano y el límite del ejercicio es ±4 h. "
            "Queda en el borde del rango operativo."
        ),
    }

with st.sidebar:
    st.header("Observación")
    st.caption("Escribe los datos y pulsa Calcular.")

    st.caption("UBICACIÓN DEL TELESCOPIO")
    sitio = st.selectbox("Sitio de ejemplo", list(SITIOS.keys()))
    lat_def, lon_def, alt_def = SITIOS[sitio]

    c_lat, c_lon = st.columns(2)
    lat = c_lat.number_input("Latitud (°, Norte +)", -90.0, 90.0, value=lat_def, format="%.2f")
    lon = c_lon.number_input("Longitud (°, Este +)", -180.0, 180.0, value=lon_def, format="%.2f")
    altura = st.number_input("Altura (m)", 0, 6000, value=alt_def)

    st.divider()

    st.caption("FECHA Y HORA")
    c_fecha, c_hora = st.columns(2)
    fecha = c_fecha.date_input("Fecha", value=date(2026, 11, 14))
    hora = c_hora.time_input("Hora local", value=time(23, 0))

    zona_nombre = st.selectbox("Zona horaria", list(ZONAS_HORARIAS.keys()))
    offset = ZONAS_HORARIAS[zona_nombre]

    dt_local = datetime.combine(fecha, hora)
    dt_utc = dt_local - timedelta(hours=offset)
    st.caption(f"Equivale a {dt_utc.strftime('%d/%m/%Y %H:%M')} UTC")

    st.divider()

    st.caption("OBJETO")
    ra_texto = st.text_input("Ascensión recta", value="05h 35m 17s")
    dec_texto = st.text_input("Declinación", value="-05° 23' 28\"")

    c_radio, c_mag = st.columns(2)
    radio_campo = c_radio.number_input("Radio del campo (°)", 0.1, 5.0, value=1.5, step=0.1)
    mag_limite = c_mag.number_input("Magnitud límite", 1.0, 20.0, value=9.0, step=0.5)

    calcular = st.button("Calcular", type="primary", use_container_width=True)

    if calcular:
        entradas = {
            "sitio": sitio,
            "lat": lat,
            "lon": lon,
            "altura": altura,
            "dt_utc": dt_utc,
            "ra_texto": ra_texto,
            "dec_texto": dec_texto,
            "radio_campo": radio_campo,
            "mag_limite": mag_limite,
        }
        st.session_state.resultado = ejecutar_simulacion(entradas)
        st.session_state.sitio_actual = sitio


if "resultado" not in st.session_state:
    st.session_state.resultado = ejecutar_simulacion({})
    st.session_state.sitio_actual = "Llano del Hato (Mérida)"