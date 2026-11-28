# Gráficos Plotly: Domo celeste polar y Campo Estelar (FOV)
import numpy as np
import pandas as pd
import plotly.graph_objects as go


def crear_domo_celeste(
    trayectoria: list[tuple[float, float]],
    az_objetivo: float,
    alt_objetivo: float,
    limite_horizonte_deg: float = 20.0,
    es_observable: bool = True,
    curva_noche: list[tuple[float, float]] | None = None,
) -> go.Figure:
    """
    trayectoria: lista de tuplas (az_deg, alt_deg) desde reposo hasta destino.
    """

    fig = go.Figure()

    # Dentro de crear_domo_celeste, si pasas curva_noche: list[tuple[float, float]] | None = None:
    if curva_noche:
        az_n = [p[0] for p in curva_noche]
        r_n = [90.0 - p[1] for p in curva_noche]
        fig.add_trace(
            go.Scatterpolar(
                r=r_n,
                theta=az_n,
                mode="lines",
                line=dict(color="rgba(250, 204, 21, 0.45)", width=1.5, dash="dash"),
                name="Recorrido nocturno (±4h)",
                hoverinfo="skip",
            )
        )

    # 1. Zona sombreada de límite de horizonte (alt < limite_horizonte_deg -> r > 90 - limite)
    r_min_zona = 90.0 - limite_horizonte_deg
    theta_circle = np.linspace(0, 360, 361)

    # Polígono cerrado entre el círculo de límite y el borde del horizonte (r=90)
    r_banda = np.concatenate([np.full_like(theta_circle, r_min_zona), np.full_like(theta_circle, 90.0)])
    theta_banda = np.concatenate([theta_circle, theta_circle[::-1]])

    fig.add_trace(
        go.Scatterpolar(
            r=r_banda,
            theta=theta_banda,
            fill="toself",
            fillcolor="rgba(239, 68, 68, 0.22)",
            line=dict(color="rgba(239, 68, 68, 0.75)", width=1.5, dash="dash"),
            name=f"Límite horizonte (< {limite_horizonte_deg:.0f}°)",
            hoverinfo="skip",
        )
    )

    # 2. Trayectoria del telescopio desde reposo hasta destino
    if trayectoria:
        az_traj = [p[0] for p in trayectoria]
        r_traj = [90.0 - p[1] for p in trayectoria]
        alt_traj = [p[1] for p in trayectoria]

        fig.add_trace(
            go.Scatterpolar(
                r=r_traj,
                theta=az_traj,
                mode="lines+markers",
                line=dict(color="#38bdf8", width=2.5, dash="dot"),
                marker=dict(size=5, color="#38bdf8"),
                name="Trayectoria de apuntamiento",
                customdata=np.column_stack([az_traj, alt_traj]),
                hovertemplate=("Az: %{customdata[0]:.1f}°<br>Alt: %{customdata[1]:.1f}°<extra></extra>"),
            )
        )

        # Punto inicial de reposo
        fig.add_trace(
            go.Scatterpolar(
                r=[90.0 - trayectoria[0][1]],
                theta=[trayectoria[0][0]],
                mode="markers",
                marker=dict(size=9, color="#94a3b8", symbol="square"),
                name="Posición de reposo",
                hovertemplate=(
                    f"Reposo<br>Az: {trayectoria[0][0]:.1f}°<br>Alt: {trayectoria[0][1]:.1f}°<extra></extra>"
                ),
            )
        )

    # 3. Marcador del objeto objetivo
    color_obj = "#22c55e" if es_observable else "#ef4444"
    estado_txt = "Observable" if es_observable else "Restringido / No visible"
    fig.add_trace(
        go.Scatterpolar(
            r=[90.0 - alt_objetivo],
            theta=[az_objetivo],
            mode="markers",
            marker=dict(
                size=13,
                color=color_obj,
                symbol="star",
                line=dict(width=1.5, color="#ffffff"),
            ),
            name=f"Objetivo ({estado_txt})",
            hovertemplate=(
                f"Destino ({estado_txt})<br>Az: {az_objetivo:.2f}°<br>Alt: {alt_objetivo:.2f}°<extra></extra>"
            ),
        )
    )

    # Etiquetas radiales invertidas para leer Altitud real (90° centro -> 0° borde)
    tick_vals = [0, 20, 40, 60, 70, 90]
    tick_text = ["90° (Cenit)", "70°", "50°", "30°", "20°", "0° (Horizonte)"]

    fig.update_layout(
        polar=dict(
            bgcolor="#0b1020",
            radialaxis=dict(
                range=[0, 90],
                tickvals=tick_vals,
                ticktext=tick_text,
                gridcolor="rgba(148, 163, 184, 0.25)",
                tickfont=dict(size=10, color="#cbd5e1"),
            ),
            angularaxis=dict(
                direction="clockwise",
                rotation=90,  # 0° Norte arriba
                tickmode="array",
                tickvals=[0, 45, 90, 135, 180, 225, 270, 315],
                ticktext=[
                    "0° N",
                    "45° NE",
                    "90° E",
                    "135° SE",
                    "180° S",
                    "225° SO",
                    "270° O",
                    "315° NO",
                ],
                gridcolor="rgba(148, 163, 184, 0.25)",
                tickfont=dict(size=11, color="#e2e8f0"),
            ),
        ),
        paper_bgcolor="#050811",
        font=dict(color="#f8fafc"),
        legend=dict(orientation="h", y=-0.15),
        margin=dict(l=40, r=40, t=40, b=70),
        height=540,
    )
    return fig


def crear_campo_estelar(
    df_estrellas: pd.DataFrame,
    ra_centro_deg: float,
    dec_centro_deg: float,
    fov_arcmin: float = 60.0,  # 60' = 1° de diámetro (radio = fov_arcmin / 2)
    nombre_objetivo: str = "Objetivo",
) -> go.Figure:
    """
    df_estrellas: DataFrame con columnas ['ra', 'dec', 'phot_g_mean_mag'] (opcional 'source_id').
    fov_arcmin: diámetro total del campo de visión en minutos de arco (ej. 60.0 para 1°, 30.0 para 30').
    """
    fig = go.Figure()

    if not df_estrellas.empty:
        cos_dec = np.cos(np.deg2rad(dec_centro_deg))
        d_ra_arcmin = (df_estrellas["ra"].to_numpy() - ra_centro_deg) * cos_dec * 60.0
        d_dec_arcmin = (df_estrellas["dec"].to_numpy() - dec_centro_deg) * 60.0
        mags = df_estrellas["phot_g_mean_mag"].to_numpy()

        # Tamaño proporcional a (15 - mag)
        sizes = np.clip((15.0 - mags) * 1.4, 2.0, 10.0)

        ids = (
            df_estrellas["source_id"].astype(str).tolist()
            if "source_id" in df_estrellas.columns
            else ["N/A"] * len(df_estrellas)
        )

        fig.add_trace(
            go.Scatter(
                x=d_ra_arcmin,
                y=d_dec_arcmin,
                mode="markers",
                marker=dict(
                    size=sizes,
                    color="#f8fafc",
                    opacity=0.9,
                    line=dict(width=0.5, color="#93c5fd"),
                ),
                name="Estrellas (Gaia)",
                customdata=np.column_stack([ids, mags]),
                hovertemplate=(
                    "Gaia ID: %{customdata[0]}<br>Mag G: %{customdata[1]:.2f}<br>"
                    "Δα cos(δ): %{x:.2f}'<br>Δδ: %{y:.2f}'<extra></extra>"
                ),
            )
        )

    # Objeto centrado en (0, 0)
    fig.add_trace(
        go.Scatter(
            x=[0.0],
            y=[0.0],
            mode="markers",
            marker=dict(
                size=14,
                color="rgba(0,0,0,0)",
                symbol="circle-open",
                line=dict(width=2, color="#38bdf8"),
            ),
            name=f"Centro: {nombre_objetivo}",
            hovertemplate=f"{nombre_objetivo} (0.0', 0.0')<extra></extra>",
        )
    )

    # Círculo delimitador del FOV
    radio_fov = fov_arcmin / 2.0
    angulos = np.linspace(0, 2 * np.pi, 200)
    fig.add_trace(
        go.Scatter(
            x=radio_fov * np.cos(angulos),
            y=radio_fov * np.sin(angulos),
            mode="lines",
            line=dict(color="#f59e0b", width=2, dash="dash"),
            name=f"FOV ({fov_arcmin:.0f}' diámetro)",
            hoverinfo="skip",
        )
    )

    limite_eje = radio_fov * 1.12
    fig.update_layout(
        xaxis=dict(
            title="Δα · cos(δ) [minutos de arco]",
            range=[limite_eje, -limite_eje],  # Este a la izquierda (convención celeste)
            zeroline=True,
            zerolinecolor="rgba(148,163,184,0.25)",
            gridcolor="rgba(148,163,184,0.12)",
            scaleanchor="y",
            scaleratio=1,
        ),
        yaxis=dict(
            title="Δδ [minutos de arco]",
            range=[-limite_eje, limite_eje],
            zeroline=True,
            zerolinecolor="rgba(148,163,184,0.25)",
            gridcolor="rgba(148,163,184,0.12)",
        ),
        plot_bgcolor="#070b16",
        paper_bgcolor="#050811",
        font=dict(color="#f8fafc"),
        legend=dict(orientation="h", y=-0.18),
        margin=dict(l=55, r=30, t=40, b=75),
        height=540,
    )
    return fig


def _color_desde_bp_rp(bp_rp_series: pd.Series) -> list[str]:
    """Mapea índice de color Gaia (BP - RP) a colores hex aproximados."""
    colores = []
    for val in bp_rp_series:
        if pd.isna(val):
            colores.append("#e2e8f0")
        elif val < 0.2:
            colores.append("#93c5fd")  # azulado (estrellas calientes)
        elif val < 0.75:
            colores.append("#f8fafc")  # blanco
        elif val < 1.35:
            colores.append("#fef08a")  # amarillo suave
        elif val < 2.2:
            colores.append("#fdba74")  # naranja
        else:
            colores.append("#f87171")  # rojizo (frías / gigantes rojas)
    return colores


def crear_campo_estelar_realista(
    df_estrellas: pd.DataFrame,
    ra_centro_deg: float,
    dec_centro_deg: float,
    fov_arcmin: float = 60.0,
    nombre_objetivo: str = "Objetivo",
) -> go.Figure:
    fig = go.Figure()
    radio_fov = fov_arcmin / 2.0
    limite_eje = radio_fov * 1.15

    if not df_estrellas.empty:
        cos_dec = np.cos(np.deg2rad(dec_centro_deg))
        d_ra_arcmin = (df_estrellas["ra"].to_numpy() - ra_centro_deg) * cos_dec * 60.0
        d_dec_arcmin = (df_estrellas["dec"].to_numpy() - dec_centro_deg) * 60.0
        mags = df_estrellas["phot_g_mean_mag"].to_numpy()

        # Flujo relativo normalizado para jerarquía de brillo más natural
        flujo_rel = 10.0 ** (-0.4 * (mags - np.min(mags)))
        sizes = np.clip(2.2 + 12.0 * (flujo_rel**0.35), 2.2, 16.0)
        opacidades = np.clip(0.35 + 0.65 * (flujo_rel**0.25), 0.35, 0.98)

        if "bp_rp" in df_estrellas.columns:
            colores = _color_desde_bp_rp(df_estrellas["bp_rp"])
        else:
            colores = ["#f8fafc"] * len(df_estrellas)

        ids = (
            df_estrellas["source_id"].astype(str).tolist()
            if "source_id" in df_estrellas.columns
            else ["N/A"] * len(df_estrellas)
        )

        fig.add_trace(
            go.Scatter(
                x=d_ra_arcmin,
                y=d_dec_arcmin,
                mode="markers",
                marker=dict(
                    size=sizes,
                    color=colores,
                    opacity=float(np.mean(opacidades)) if len(opacidades) == 0 else opacidades,
                    line=dict(width=0),
                ),
                name="Estrellas",
                customdata=np.column_stack([ids, mags]),
                hovertemplate=(
                    "ID: %{customdata[0]}<br>Mag G: %{customdata[1]:.2f}<br>"
                    "Δα·cos(δ): %{x:.2f}'<br>Δδ: %{y:.2f}'<extra></extra>"
                ),
            )
        )

    fig.add_trace(
        go.Scatter(
            x=[0.0],
            y=[0.0],
            mode="markers",
            marker=dict(
                size=14,
                color="rgba(0,0,0,0)",
                symbol="circle-open",
                line=dict(width=1.5, color="#38bdf8"),
            ),
            name=f"Centro ({nombre_objetivo})",
            hovertemplate=f"{nombre_objetivo} (0.0', 0.0')<extra></extra>",
        )
    )

    angulos = np.linspace(0, 2 * np.pi, 200)
    fig.add_trace(
        go.Scatter(
            x=radio_fov * np.cos(angulos),
            y=radio_fov * np.sin(angulos),
            mode="lines",
            line=dict(color="rgba(245, 158, 11, 0.65)", width=1.5, dash="dash"),
            name=f"FOV ({fov_arcmin:.0f}')",
            hoverinfo="skip",
        )
    )

    fig.update_layout(
        xaxis=dict(
            title="Δα · cos(δ) [arcmin]",
            range=[limite_eje, -limite_eje],
            constrain="domain",
            zeroline=False,
            showgrid=False,
        ),
        yaxis=dict(
            title="Δδ [arcmin]",
            range=[-limite_eje, limite_eje],
            scaleanchor="x",
            scaleratio=1,
            zeroline=False,
            showgrid=False,
        ),
        dragmode="zoom",
        plot_bgcolor="#03060c",
        paper_bgcolor="#050811",
        font=dict(color="#f8fafc"),
        legend=dict(orientation="h", y=-0.18),
        margin=dict(l=55, r=30, t=40, b=75),
        height=520,
    )
    return fig
