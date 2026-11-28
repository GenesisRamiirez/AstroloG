
import streamlit as st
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

st.set_page_config(page_title="Starfield simulator", layout="wide")   

st.title("Starfield simulator")
st.caption("Challenge 11 · Universidad de los Andes · CIDATA")

with st.sidebar:
    st.header("Observations")
    side = st.selectbox("Example", ["Llano del Hato (Mérida)", "Otro"])

    col_lat, col_lon = st.columns(2)
    lat = col_lat.number_input("Latitude", value=8.79)
    lon = col_lon.number_input("Longitude", value=-70.87)
    calcular = st.button("Calcular", type="primary", use_container_width=True)


m1, m2, m3, m4, m5 = st.columns(5)
with m1.container(border=True):
    st.metric("Altitud", "32.9°")
with m2.container(border=True):
    st.metric("Azimut", "102.3°")
with m3.container(border=True):
    st.metric("Ángulo horario", "-3.69 h")
    st.progress(0.92)
with m4.container(border=True):
    st.metric("Sol", "-45°")
with m5.container(border=True):
    st.metric("Giro desde reposo", "1 min 42 s")

# 5. Dos columnas grandes para los gráficos
col_izq, col_der = st.columns(2)
with col_izq.container(border=True):
    st.subheader("Cielo local")
    st.write("Aquí irá el gráfico polar de Plotly")

with col_der.container(border=True):
    st.subheader("Campo estelar")
    st.write("Aquí irá el campo de estrellas de Gaia")

