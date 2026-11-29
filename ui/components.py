import streamlit as st
from ui.styles import reproducir_alerta_sonora


@st.dialog("Acerca del simulador")
def _modal_acerca_de():
    st.write(
        "Prototipo formativo desarrollado para el **Reto 11 (CoAfina · ULA · CIDATA)**. "
        "Evalúa visibilidad, límites operativos y campo estelar antes de operar un telescopio."
    )
    st.caption("Cálculos con Astropy · Catálogo estelar: ESA/Gaia/DPAC (CC BY-NC 3.0 IGO).")


def render_barra_superior() -> bool:
    """Dibuja el encabezado y devuelve True si el sonido está activado."""
    c_tit, c_aviso, c_sonido, c_info = st.columns([3.5, 2.5, 0.9, 1.0])

    with c_tit:
        st.markdown("### Simulador de campos estelares")
        st.caption("Reto 11 · Universidad de los Andes · CIDATA")

    with c_aviso:
        st.markdown(
            "<div style='background:rgba(245,158,11,0.12); color:#fbbf24; "
            "border:1px solid rgba(245,158,11,0.4); border-radius:999px; "
            "padding:6px 14px; font-size:0.8rem; text-align:center; margin-top:8px;'>"
            "Simulación formativa: no envía comandos a ningún telescopio</div>",
            unsafe_allow_html=True,
        )

    with c_sonido:
        sonido_activo = st.toggle("🔊", value=True, help="Activar o silenciar alertas")

    with c_info:
        if st.button("Acerca de", use_container_width=True):
            _modal_acerca_de()

    st.divider()
    return sonido_activo


def render_estado_y_alertas(res: dict, sitio: str, sonido_activo: bool):
    """Dibuja la píldora de visibilidad, el banner de warning y dispara el sonido."""
    if res["visible"]:
        pildora = "<span class='pill-ok'>✓ Objeto visible</span>"
    else:
        pildora = "<span class='pill-error'>✕ Objeto no visible</span>"

    st.markdown(
        f"{pildora} &nbsp; <span style='color:#94a3b8; font-size:0.85rem;'>"
        f"{res['nombre_objeto']} desde {sitio}</span>",
        unsafe_allow_html=True,
    )

    nivel = res["nivel_alerta"]  # "ok", "advertencia" o "peligro"
    if nivel in ("advertencia", "peligro"):
        clase_css = "alert-red" if nivel == "peligro" else "alert-amber"
        icono = "🚨" if nivel == "peligro" else "⚠️"
        nota_sonido = "2 pitidos" if nivel == "peligro" else "1 pitido"

        c_banner, c_btn = st.columns([5, 1.3])
        with c_banner:
            st.markdown(
                f"<div class='{clase_css}'>"
                f"<strong>{icono} {res['titulo_alerta']}</strong><br>"
                f"<span style='font-size:0.9rem; color:#e2e8f0;'>{res['mensaje_alerta']}</span><br>"
                f"<span style='font-size:0.78rem; color:#94a3b8;'>Aviso: suena {nota_sonido}</span>"
                f"</div>",
                unsafe_allow_html=True,
            )
        with c_btn:
            st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
            if st.button("¿Qué significa esto?", use_container_width=True):
                st.toast("Revisa la tarjeta educativa de ángulo horario abajo 👇")

        # Solo suena si el usuario tiene el toggle encendido
        if sonido_activo:
            reproducir_alerta_sonora(nivel)


def render_cajitas_metricas(res: dict):
    """Dibuja la fila de 5 tarjetas con los cálculos principales."""
    m1, m2, m3, m4, m5 = st.columns(5)

    with m1.container(border=True):
        st.caption("Altitud")
        st.markdown(f"### {res['altitud_deg']:.1f}°")
        st.caption(f"Mínimo operativo {res['minimo_operativo_deg']:.0f}°")

    with m2.container(border=True):
        st.caption("Azimut")
        st.markdown(f"### {res['azimut_deg']:.1f}°")
        st.caption(res["punto_cardinal"])

    with m3.container(border=True):
        st.caption("Ángulo horario")
        st.markdown(f"### {res['angulo_horario_h']:+.2f} h")
        porcentaje = min(abs(res["angulo_horario_h"]) / res["limite_ha_h"], 1.0)
        st.progress(porcentaje)
        st.caption(f"{int(porcentaje * 100)} % del límite de {res['limite_ha_h']:.0f} h")

    with m4.container(border=True):
        st.caption("Sol")
        st.markdown(f"### {res['sol_altitud_deg']:.0f}°")
        st.caption(res["estado_cielo"])

    with m5.container(border=True):
        st.caption("Giro desde reposo")
        mins, segs = divmod(int(res["tiempo_giro_s"]), 60)
        st.markdown(f"### {mins} min {segs} s")
        st.caption("1°/s por eje")