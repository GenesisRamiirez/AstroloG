from astropy.time import Time

from simcampo.astro import altitud_sol, posicion, sitio
from simcampo.models import Observador, objetivo_desde_texto

lugar = sitio(Observador(lat=8.79, lon=-70.87, altura_m=3600))
t = Time("2026-11-15 03:00:00", scale="utc")          # 23:00 hora de Venezuela (UTC-4)
m42 = objetivo_desde_texto("05h35m17s", "-05d23m28s")

print(posicion(m42, t, lugar))
print("Altitud del Sol:", round(altitud_sol(t, lugar), 1), "grados")