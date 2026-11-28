from skyfield.api import Loader, Star, wgs84

_load = Loader("data/skyfield")
_EPH = _load("de421.bsp")           # descarga ~17 MB la primera vez
_TS = _load.timescale()

SITIOS = [(8.79, -70.87, 3600), (-30.24, -70.74, 2200), (-17.8, 178.0, 10)]
OBJETOS = [("M42", "05h35m17s", "-05d23m28s"), ("Sirio", "06h45m09s", "-16d42m58s")]
HORAS = ["2026-11-15 03:00:00", "2026-11-15 07:00:00"]


def altaz_skyfield(obj, t, lat, lon, h):
    d = t.utc.datetime
    lugar = _EPH["earth"] + wgs84.latlon(lat, lon, elevation_m=h)
    st = _TS.utc(d.year, d.month, d.day, d.hour, d.minute, d.second)
    star = Star(ra_hours=obj.ra.hour, dec_degrees=obj.dec.deg)
    alt, az, _ = lugar.at(st).observe(star).apparent().altaz()
    return alt.degrees, az.degrees