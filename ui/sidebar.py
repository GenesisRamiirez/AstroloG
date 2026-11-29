import streamlit as st
from datetime import datetime, date, time, timedelta

SITIOS = {
    "Llano del Hato (Mérida)": (8.79, -70.87, 3600),
    "Mi ubicación": (0.0, 0.0, 0),
}

ZONAS_HORARIAS = {
    "America/Caracas (UTC-4)": -4,
    "UTC (UTC+0)": 0,
    "America/Bogota (UTC-5)": -5,
    "America/Santiago (UTC-3)": -3,
}


def render_sidebar():
    with st.sidebar:
        st.header("Observación")
        st.caption("Escribe los datos y pulsa Calcular.")

        st.caption("UBICACIÓN DEL TELESCOPIO")
        sitio = st.selectbox("Sitio de ejemplo", list(SITIOS.keys()))
        lat_def, lon_def, alt_def = SITIOS[sitio]

        if sitio == "Mi ubicación":
            nombre_sitio = st.text_input(
                "Nombre de tu ubicación",
                value="",
                placeholder="Ej: Observatorio Paranal, Mérida...",
            ).strip() or "Mi ubicación"
        else:
            nombre_sitio = sitio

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
        radio_campo = c_radio.number_input("Radio del campo (°)", 0.1, 5.0, value=0.5, step=0.1)
        mag_limite = c_mag.number_input("Magnitud límite", 1.0, 20.0, value=9.0, step=0.5)

        calcular = st.button("Calcular", type="primary", use_container_width=True)

    entradas = {
        "sitio": nombre_sitio,
        "lat": lat,
        "lon": lon,
        "altura": altura,
        "dt_utc": dt_utc,
        "ra_texto": ra_texto,
        "dec_texto": dec_texto,
        "radio_campo": radio_campo,
        "mag_limite": mag_limite,
    }

    return calcular, entradas