from astropy.coordinates import SkyCoord
from pydantic import BaseModel, Field


class Observador(BaseModel):
    lat: float = Field(ge=-90, le=90)             # grados, Norte positivo
    lon: float = Field(ge=-180, le=180)           # grados, Este positivo
    altura_m: float = Field(default=0.0, ge=-500, le=9000)


class Limites(BaseModel):
    ha_max_h: float = 4.0                         # límite de ángulo horario (±, en horas)
    alt_min_deg: float = 20.0                     # altitud mínima operativa (ejemplo)
    vel_giro_deg_s: float = Field(default=1.0, gt=0)
    sol_alt_max_deg: float = -18.0                # Sol por debajo = noche astronómica
    reposo_az_deg: float = 0.0                    # posición de reposo (ejemplo)
    reposo_alt_deg: float = 90.0


def objetivo_desde_texto(ra: str, dec: str) -> SkyCoord:
    return SkyCoord(ra, dec, frame="icrs")        # "05h35m17s", "-05d23m28s"