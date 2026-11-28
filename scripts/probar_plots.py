import astropy.units as u
import numpy as np
import pandas as pd
from astropy.coordinates import AltAz, EarthLocation, SkyCoord
from astropy.time import Time
from astroquery.vizier import Vizier

from simcampo.plots import crear_campo_estelar, crear_domo_celeste


def consultar_campo_vizier(
    ra_deg: float,
    dec_deg: float,
    radio_arcmin: float = 39.0,  # ~0.65°
    mag_max: float = 14.0,
    max_filas: int = 1000,
    catalogo: str = "I/355/gaiadr3",
    servidor: str = "vizier.cfa.harvard.edu",
) -> pd.DataFrame:
    viz = Vizier(
        vizier_server=servidor,
        row_limit=max_filas,
        columns=["Source", "RAJ2000", "DEJ2000", "Gmag"],
        column_filters={"Gmag": f"<= {mag_max}"},
    )

    centro = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg, frame="icrs")
    tablas = viz.query_region(centro, radius=radio_arcmin * u.arcmin, catalog=catalogo)

    if not tablas or len(tablas) == 0:
        return pd.DataFrame(columns=["source_id", "ra", "dec", "phot_g_mean_mag"])

    df = tablas[0].to_pandas()

    # Normalizamos nombres para que coincidan con crear_campo_estelar
    renombrar = {}
    if "Source" in df.columns:
        renombrar["Source"] = "source_id"
    elif "GaiaDR3" in df.columns:
        renombrar["GaiaDR3"] = "source_id"

    if "RAJ2000" in df.columns:
        renombrar["RAJ2000"] = "ra"
    elif "_RAJ2000" in df.columns:
        renombrar["_RAJ2000"] = "ra"

    if "DEJ2000" in df.columns:
        renombrar["DEJ2000"] = "dec"
    elif "_DEJ2000" in df.columns:
        renombrar["_DEJ2000"] = "dec"

    if "Gmag" in df.columns:
        renombrar["Gmag"] = "phot_g_mean_mag"

    df = df.rename(columns=renombrar)
    return df[["source_id", "ra", "dec", "phot_g_mean_mag"]].dropna()


def generar_trayectoria_lineal(
    az_inicio: float,
    alt_inicio: float,
    az_fin: float,
    alt_fin: float,
    pasos: int = 30,
) -> list[tuple[float, float]]:
    # Interpolación corta del azimut manejando el cruce por 0°/360°
    delta_az = ((az_fin - az_inicio + 180.0) % 360.0) - 180.0
    az_vals = (az_inicio + np.linspace(0.0, 1.0, pasos) * delta_az) % 360.0
    alt_vals = np.linspace(alt_inicio, alt_fin, pasos)
    return list(zip(az_vals.tolist(), alt_vals.tolist()))


if __name__ == "__main__":
    # 1. Coordenadas de prueba (M42) y campo de visión de 60' (1° de diámetro)
    ra_obj = 83.822
    dec_obj = -5.391
    fov_arcmin = 60.0

    # Pedimos un radio un poco mayor que el radio del FOV (0.5°) para ver estrellas justo fuera del borde
    df_gaia = consultar_campo_vizier(
        ra_deg=ra_obj,
        dec_deg=dec_obj,
        radio_arcmin=39.0,
        mag_max=14.0,
        max_filas=1000,
    )
    # Guardar
    df_gaia.to_csv("m42_gaia_prueba.csv", index=False)

    # Cargar después en tus pruebas o en Streamlit
    df_gaia = pd.read_csv("m42_gaia_prueba.csv")
    print(f"Estrellas descargadas de Gaia: {len(df_gaia)}")
    print(df_gaia.head())

    # 2. Calcular posición local (Alt, Az) desde Mérida
    ubicacion = EarthLocation(lat=8.60 * u.deg, lon=-71.15 * u.deg, height=1600 * u.m)
    tiempo = Time("2026-11-28 04:00:00", scale="utc")
    coord_obj = SkyCoord(ra=ra_obj * u.deg, dec=dec_obj * u.deg, frame="icrs")
    local = coord_obj.transform_to(AltAz(obstime=tiempo, location=ubicacion))

    az_dest = float(local.az.deg)
    alt_dest = float(local.alt.deg)
    observable = alt_dest >= 20.0

    # 3. Trayectoria desde reposo (ej. Az=0°, Alt=90° cenit) hasta destino
    trayectoria = generar_trayectoria_lineal(0.0, 90.0, az_dest, alt_dest)

    # 4. Construir figuras y abrirlas en el navegador para inspección rápida
    fig_campo = crear_campo_estelar(
        df_estrellas=df_gaia,
        ra_centro_deg=ra_obj,
        dec_centro_deg=dec_obj,
        fov_arcmin=fov_arcmin,
        nombre_objetivo="M42",
    )
    fig_domo = crear_domo_celeste(
        trayectoria=trayectoria,
        az_objetivo=az_dest,
        alt_objetivo=alt_dest,
        limite_horizonte_deg=20.0,
        es_observable=observable,
    )

    fig_campo.write_html("campo_m42.html", auto_open=True)
    fig_domo.write_html("domo_m42.html", auto_open=True)
