import warnings
from math import isfinite

import astropy.units as u
import numpy as np
from astropy.coordinates import Distance, SkyCoord
from astropy.table import Table
from astropy.time import Time
from astroquery.vizier import Vizier
from erfa import ErfaWarning


def _numero_valido(valor):
    if np.ma.is_masked(valor):
        return False

    try:
        return bool(np.isfinite(float(valor)))
    except (TypeError, ValueError, OverflowError):
        return False


def cumple_clasificacion(pstar: float, pbin: float, pwd: float) -> bool:

    probabilidades = (pstar, pbin, pwd)

    # Rechazar valores no finitos como NaN
    if not all(isfinite(p) for p in probabilidades):
        return False

    # Calcular la probabilidad total
    probabilidad_total = sum(probabilidades)

    # Aplicar nuestro umbral estelar
    return probabilidad_total > 0.5


def consultar_estrellas(
    ra: float,
    dec: float,
    radio_arcmin: float,
    fecha_observacion: Time,
    max_estrellas: int = 50,
) -> Table:
    """
    Consulta Gaia DR3 mediante VizieR Harvard.

    Incluye fuentes con:
    - Probabilidad estelar conjunta superior a 0.5.
    - Movimiento propio registrado.
    - Magnitud G disponible.

    Devuelve hasta max_estrellas fuentes, ordenadas
    por brillo, con posiciones propagadas a la fecha
    de observación.

    El campo se selecciona usando coordenadas Gaia
    de la época J2016.0.
    """

    if not (np.isfinite(ra) and 0 <= ra < 360):
        raise ValueError("RA debe estar entre 0 y 360 grados.")

    if not (np.isfinite(dec) and -90 <= dec <= 90):
        raise ValueError("Dec debe estar entre -90 y 90 grados.")

    if not (np.isfinite(radio_arcmin) and radio_arcmin > 0):
        raise ValueError("El radio debe ser positivo.")

    if max_estrellas < 1:
        raise ValueError("max_estrellas debe ser positivo.")

    if not isinstance(fecha_observacion, Time):
        raise TypeError("fecha_observacion debe ser astropy.time.Time.")

    centro = SkyCoord(
        ra=ra * u.deg,
        dec=dec * u.deg,
        frame="icrs",
    )

    vizier = Vizier(
        vizier_server="vizier.cfa.harvard.edu",
        columns=["**"],
        row_limit=-1,
        timeout=120,
    )

    datos = vizier.query_region(
        centro,
        radius=radio_arcmin * u.arcmin,
        catalog="I/355/gaiadr3",
    )

    clasificaciones = vizier.query_region(
        centro,
        radius=radio_arcmin * u.arcmin,
        catalog="I/355/paramp",
    )

    if len(datos) == 0 or len(clasificaciones) == 0:
        return Table()

    estrellas = datos[0]
    clases = clasificaciones[0]

    probabilidades = {}

    for fila in clases:
        valores = [
            fila["Pstar"],
            fila["Pbin"],
            fila["PWD"],
        ]

        if not all(_numero_valido(v) for v in valores):
            continue

        probabilidades[int(fila["Source"])] = cumple_clasificacion(
            float(valores[0]), float(valores[1]), float(valores[2])
        )

        indices = []

    for i, fila in enumerate(estrellas):
        source = int(fila["Source"])

        if not probabilidades.get(source, False):
            continue

        campos = (
            "RA_ICRS",
            "DE_ICRS",
            "Gmag",
            "pmRA",
            "pmDE",
        )

        if not all(_numero_valido(fila[c]) for c in campos):
            continue

        indices.append(i)

    resultado = estrellas[indices]
    resultado.sort("Gmag")
    resultado = resultado[:max_estrellas].copy()

    if len(resultado) == 0:
        return resultado

    epoca_gaia = Time(2016.0, format="jyear")

    ra_corregida = []
    dec_corregida = []

    for fila in resultado:
        parametros = {
            "ra": float(fila["RA_ICRS"]) * u.deg,
            "dec": float(fila["DE_ICRS"]) * u.deg,
            "pm_ra_cosdec": float(fila["pmRA"]) * u.mas / u.yr,
            "pm_dec": float(fila["pmDE"]) * u.mas / u.yr,
            "frame": "icrs",
            "obstime": epoca_gaia,
        }

        # Usar distancia únicamente cuando la
        # paralaje sea positiva y esté disponible.
        if "Plx" in resultado.colnames:
            paralaje = fila["Plx"]

            if _numero_valido(paralaje) and float(paralaje) > 0:
                parametros["distance"] = Distance(parallax=float(paralaje) * u.mas)

                # La velocidad radial es opcional.
                if "RV" in resultado.colnames:
                    rv = fila["RV"]

                    if _numero_valido(rv):
                        parametros["radial_velocity"] = float(rv) * u.km / u.s

        estrella = SkyCoord(**parametros)

        # Sin distancia, Astropy calcula una
        # aproximación del movimiento angular.
        with warnings.catch_warnings():
            warnings.filterwarnings(
                "ignore",
                message=".*distance overridden.*",
                category=ErfaWarning,
            )

            nueva = estrella.apply_space_motion(new_obstime=fecha_observacion)

        ra_corregida.append(nueva.ra.deg)
        dec_corregida.append(nueva.dec.deg)

    resultado["RA_observacion"] = ra_corregida
    resultado["Dec_observacion"] = dec_corregida

    return resultado
