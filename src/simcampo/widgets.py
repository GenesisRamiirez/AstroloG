# Envuelve cada gráfico con sus controles locales (como el FOV o el umbral de horizonte) para llamarlos en app.py
import pandas as pd
import streamlit as st

from simcampo.plots import crear_campo_estelar, crear_campo_estelar_realista, crear_domo_celeste


def widget_domo_celeste(resultado: dict) -> None:
    with st.container(border=True):
        st.subheader("Domo celeste local")
        limite_hz = st.slider(
            "Límite mecánico / relieve (°)",
            min_value=0.0,
            max_value=45.0,
            value=float(resultado["minimo_operativo_deg"]),
            step=1.0,
            key="slider_limite_hz_widget",
        )

        fig_domo = crear_domo_celeste(
            trayectoria=resultado["trayectoria"],
            az_objetivo=resultado["azimut_deg"],
            alt_objetivo=resultado["altitud_deg"],
            limite_horizonte_deg=limite_hz,
            es_observable=resultado["visible"] and resultado["altitud_deg"] >= limite_hz,
        )
        st.plotly_chart(
            fig_domo,
            use_container_width=True,
            config={"scrollZoom": True, "displayModeBar": True},
            key="chart_domo_celeste",
        )
        st.caption(
            f"Destino: Az {resultado['azimut_deg']:.1f}°"
            f" ({resultado['punto_cardinal']}) · Alt"
            f" {resultado['altitud_deg']:.1f}° · H"
            f" {resultado['angulo_horario_h']:+.2f} h"
        )


def widget_campo_estelar(
    df_estrellas: pd.DataFrame,
    ra_centro_deg: float,
    dec_centro_deg: float,
    nombre_objetivo: str,
    fuente_datos: str,
) -> None:
    with st.container(border=True):
        st.subheader("Campo estelar (CCD / Ocular)")

        col_fov, col_modo = st.columns([3, 2])
        with col_fov:
            fov_arcmin = st.select_slider(
                "Diámetro del campo de visión (FOV)",
                options=[15.0, 30.0, 45.0, 60.0, 90.0, 120.0],
                value=60.0,
                format_func=lambda x: f"{int(x)}'",
                key="slider_fov_widget",
            )
        with col_modo:
            modo_realista = st.toggle(
                "Vista realista (color y flujo)",
                value=True,
                key="toggle_campo_realista",
            )

        if modo_realista:
            fig_campo = crear_campo_estelar_realista(
                df_estrellas=df_estrellas,
                ra_centro_deg=ra_centro_deg,
                dec_centro_deg=dec_centro_deg,
                fov_arcmin=fov_arcmin,
                nombre_objetivo=nombre_objetivo,
            )
        else:
            fig_campo = crear_campo_estelar(
                df_estrellas=df_estrellas,
                ra_centro_deg=ra_centro_deg,
                dec_centro_deg=dec_centro_deg,
                fov_arcmin=fov_arcmin,
                nombre_objetivo=nombre_objetivo,
            )

        st.plotly_chart(
            fig_campo,
            use_container_width=True,
            config={"scrollZoom": True, "displayModeBar": True},
            key="chart_campo_estelar",
        )
        estilo_txt = "Realista" if modo_realista else "Esquemático"
        st.caption(
            f"Estilo: {estilo_txt} · Estrellas en vista: {len(df_estrellas)} ·"
            f" Fuente: {fuente_datos}"
        )
