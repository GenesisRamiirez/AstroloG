import streamlit as st
from ui.styles import aplicar_estilos
from ui.landing import render_portada
from ui.sidebar import render_sidebar
from ui.components import (
    render_barra_superior,
    render_estado_y_alertas,
    render_cajitas_metricas,
)

st.set_page_config(page_title="Simulador de campos estelares", layout="wide")
aplicar_estilos()

render_portada()

# 3. Función puente con src/ (por ahora mock)
def ejecutar_simulacion(entradas: dict) -> dict:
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
        "tiempo_giro_s": 102,
        "nivel_alerta": "advertencia",
        "titulo_alerta": "Estás cerca del límite de ángulo horario.",
        "mensaje_alerta": "El objeto está a 3,69 h del meridiano y el límite del ejercicio es ±4 h.",
    }

# 4. Barra lateral
calcular, entradas = render_sidebar()

if calcular or "resultado" not in st.session_state:
    st.session_state.resultado = ejecutar_simulacion(entradas)
    st.session_state.sitio_actual = entradas["sitio"]

# 5. Cuerpo principal
sonido_activo = render_barra_superior()
render_estado_y_alertas(st.session_state.resultado, st.session_state.sitio_actual, sonido_activo)
render_cajitas_metricas(st.session_state.resultado)