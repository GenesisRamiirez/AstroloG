import itertools

import astropy.units as u
import pytest
from astropy.coordinates import TETE, SkyCoord
from astropy.time import Time

from simcampo.astro import posicion, sitio
from simcampo.models import Observador
from simcampo.referencia import HORAS, OBJETOS, SITIOS, altaz_skyfield
from simcampo.trajectory import camino_corto, trayectoria_giro

CASOS = list(itertools.product(SITIOS, OBJETOS, HORAS))


@pytest.mark.parametrize("sitio_, objeto, utc", CASOS)
def test_vs_skyfield(sitio_, objeto, utc):
    lat, lon, h = sitio_
    t, obj = Time(utc), SkyCoord(objeto[1], objeto[2])
    p = posicion(obj, t, sitio(Observador(lat=lat, lon=lon, altura_m=h)))
    alt_s, az_s = altaz_skyfield(obj, t, lat, lon, h)
    assert abs(p.alt_deg - alt_s) < 0.05
    assert abs(camino_corto(p.az_deg, az_s)) < 0.05


@pytest.mark.parametrize("ha_h", [-4.1, -4.0, 0.0, 3.9])
def test_angulo_horario(ha_h):
    lugar = sitio(Observador(lat=8.79, lon=-70.87, altura_m=3600))
    t = Time("2026-11-15 03:00:00")
    lst = t.sidereal_time("apparent", longitude=lugar.lon)
    ra = lst - ha_h * u.hourangle
    obj = SkyCoord(ra=ra, dec=10 * u.deg, frame=TETE(obstime=t)).icrs
    assert posicion(obj, t, lugar).ha_h == pytest.approx(ha_h, abs=0.01)


def test_camino_corto():
    assert camino_corto(350, 10) == pytest.approx(20)
    assert camino_corto(10, 350) == pytest.approx(-20)


def test_giro_extremos():
    tt, az, alt = trayectoria_giro((350, 90), (10, 30), 1.0)
    assert (az[0], alt[0]) == (350, 90)
    assert az[-1] == pytest.approx(10)
    assert alt[-1] == pytest.approx(30)
    assert tt[-1] == pytest.approx(60)
