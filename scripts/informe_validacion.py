import itertools
import pathlib

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.time import Time

from simcampo.astro import posicion, sitio
from simcampo.models import Observador
from simcampo.referencia import HORAS, OBJETOS, SITIOS, altaz_skyfield
from simcampo.trajectory import camino_corto

filas = [
    "| Objeto | Latitud | Longitud | UTC | Error alt (°) | Error az (°) |",
    "|---|---|---|---|---|---|",
]
err_alt, err_az = [], []

for (lat, lon, h), (nombre, ra, dec), utc in itertools.product(SITIOS, OBJETOS, HORAS):
    t, obj = Time(utc), SkyCoord(ra, dec)
    p = posicion(obj, t, sitio(Observador(lat=lat, lon=lon, altura_m=h)))
    alt_s, az_s = altaz_skyfield(obj, t, lat, lon, h)
    da, dz = p.alt_deg - alt_s, camino_corto(p.az_deg, az_s)
    err_alt.append(da)
    err_az.append(dz)
    filas.append(f"| {nombre} | {lat} | {lon} | {utc} | {da:.4f} | {dz:.4f} |")


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


resumen = [
    "",
    "## Resumen",
    "",
    f"- Casos comparados: {len(err_alt)}",
    f"- Altitud: error máximo {max(map(abs, err_alt)):.4f}°, RMS {rms(err_alt):.4f}°",
    f"- Azimut: error máximo {max(map(abs, err_az)):.4f}°, RMS {rms(err_az):.4f}°",
    "",
    "Referencia: Skyfield (efemérides DE421). Sin refracción atmosférica en ambos.",
]

pathlib.Path("docs").mkdir(exist_ok=True)
texto = "# Validación del núcleo astronómico\n\n" + "\n".join(filas + resumen)
pathlib.Path("docs/validacion.md").write_text(texto, encoding="utf-8")
print("\n".join(resumen))
