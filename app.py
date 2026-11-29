import streamlit as st
from ui.styles import aplicar_estilos
from ui.wwt import render_campo_wwt
from simcampo.plots import crear_domo_celeste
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

if calcular or "resultado" not in st.session_state or "entradas_actuales" not in st.session_state:
    st.session_state.resultado = ejecutar_simulacion(entradas)
    st.session_state.sitio_actual = entradas["sitio"]
    st.session_state.entradas_actuales = entradas.copy()
    if calcular:
        st.session_state.wwt_consultar_gaia = True

# 5. Cuerpo principal
sonido_activo = render_barra_superior()
render_estado_y_alertas(st.session_state.resultado, st.session_state.sitio_actual, sonido_activo)
render_cajitas_metricas(st.session_state.resultado)

# 6. Visualizaciones según la maqueta: Cielo local (izquierda) y Campo estelar (derecha)
col_cielo, col_campo = st.columns(2, gap="medium")

with col_cielo:
    with st.container(border=True):
        st.markdown("**Cielo local**")
        st.caption("Altitud y azimut · Norte arriba · centro = cenit")
        res = st.session_state.resultado
        fig = crear_domo_celeste(
            trayectoria=res.get("trayectoria", []),
            az_objetivo=res["azimut_deg"],
            alt_objetivo=res["altitud_deg"],
            limite_horizonte_deg=res["minimo_operativo_deg"],
            es_observable=res["visible"],
            curva_noche=res.get("curva_noche"),
        )
        fig.update_layout(height=428, margin=dict(l=15, r=15, t=25, b=25), showlegend=False)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.caption("Gráfico preliminar: app.py aún usa datos de ejemplo para el cálculo local.")

with col_campo:
    with st.container(border=True):
        render_campo_wwt(
            st.session_state.entradas_actuales,
            consultar_gaia=st.session_state.get("wwt_consultar_gaia", False),
        )
