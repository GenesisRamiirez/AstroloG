import streamlit as st


def render_portada():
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