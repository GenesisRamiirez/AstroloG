from dataclasses import dataclass

import astropy.units as u
from astropy.coordinates import AltAz, EarthLocation, SkyCoord, TETE, get_sun
from astropy.time import Time


@dataclass(frozen=True)
class Posicion:
    alt_deg: float      # altitud sobre el horizonte, en grados
    az_deg: float       # azimut (0 = Norte, 90 = Este), en grados
    ha_h: float         # ángulo horario en horas, rango [-12, +12)


def sitio(obs) -> EarthLocation:
    return EarthLocation(lat=obs.lat * u.deg, lon=obs.lon * u.deg, height=obs.altura_m * u.m)


def posicion(objetivo: SkyCoord, t: Time, lugar: EarthLocation) -> Posicion:
    altaz = objetivo.transform_to(AltAz(obstime=t, location=lugar))
    tete = objetivo.transform_to(TETE(obstime=t))
    lst = t.sidereal_time("apparent", longitude=lugar.lon)
    ha = (lst - tete.ra).wrap_at(180 * u.deg)
    return Posicion(
        float(altaz.alt.deg),
        float(altaz.az.deg),
        float(ha.to(u.hourangle).value),
    )


def altitud_sol(t: Time, lugar: EarthLocation) -> float:
    sol = get_sun(t).transform_to(AltAz(obstime=t, location=lugar))
    return float(sol.alt.deg)