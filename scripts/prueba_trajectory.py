from astropy.time import Time

from simcampo.astro import sitio
from simcampo.models import Limites, Observador, objetivo_desde_texto
from simcampo.trajectory import curva_noche, giro_hacia_objetivo

lugar = sitio(Observador(lat=8.79, lon=-70.87, altura_m=3600))
t = Time("2026-11-15 03:00:00", scale="utc")
m42 = objetivo_desde_texto("05h35m17s", "-05d23m28s")
lim = Limites()
reposo = (lim.reposo_az_deg, lim.reposo_alt_deg)

tt, az, alt = giro_hacia_objetivo(m42, t, lugar, reposo, lim.vel_giro_deg_s)
print("Duración del giro (s):", round(tt[-1], 1))
print("Inicio (az, alt):", round(az[0], 1), round(alt[0], 1))
print("Final  (az, alt):", round(az[-1], 1), round(alt[-1], 1))

_, az_n, alt_n = curva_noche(m42, t, lugar)
print("Puntos de la curva de la noche:", len(az_n))
print("Altitud máxima en la ventana (°):", round(max(alt_n), 1))
