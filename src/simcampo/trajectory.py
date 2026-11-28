# Resuelve solo la cinemática y el recorrido angular (camino_corto, trayectoria_giro, giro_hacia_objetivo, curva_noche).
import astropy.units as u
import numpy as np
from astropy.coordinates import AltAz

from .astro import posicion


'''
Calcula la diferencia angular más corta entre dos azimutes en el rango -180°, 180°.
Evita que el telescopio dé una vuelta de 330° en vez de girar 30° al cruzar el norte (0° / 360°)
'''
def camino_corto(az0, az1):
    """Diferencia de azimut por el camino más corto, en [-180, 180)."""
    return (az1 - az0 + 180.0) % 360.0 - 180.0


'''
Interpola linealmente el azimut y la altitud en pasos instantes (s va de 0.0 a 1.0).
Toma duracion como el tiempo del eje más lento (max(|d_az|, |d_alt|) / vel_deg_s) para
que ambos ejes lleguen al mismo tiempo. Devuelve tres arreglos: tiempos, azimuts y altitudes
'''
def trayectoria_giro(reposo, destino, vel_deg_s, pasos=60):
    """reposo y destino son (azimut, altitud) en grados. Los dos ejes giran a la vez."""
    d_az = camino_corto(reposo[0], destino[0])
    d_alt = destino[1] - reposo[1]
    duracion = max(abs(d_az), abs(d_alt)) / vel_deg_s
    s = np.linspace(0.0, 1.0, pasos)
    return s * duracion, (reposo[0] + s * d_az) % 360.0, reposo[1] + s * d_alt


'''
Como el cielo rota mientras el telescopio se mueve, estima la duración del giro, consulta
dónde estará el objetivo en t0 + dur y repite el cálculo 3 veces para refinar
el punto de intercepción
'''
def giro_hacia_objetivo(objetivo, t0, lugar, reposo, vel_deg_s):
    """El objeto se mueve mientras el telescopio gira: se recalcula el destino 3 veces."""
    dur = 0.0
    for _ in range(3):
        p = posicion(objetivo, t0 + dur * u.s, lugar)
        tt, az, alt = trayectoria_giro(reposo, (p.az_deg, p.alt_deg), vel_deg_s)
        dur = tt[-1]
    return tt, az, alt


'''
Calcula el recorrido de la estrella en el cielo a lo largo de una ventana de ±horas
alrededor de t0 (útil para dibujar la curva de paso o revisar cuándo supera los 4h de
ángulo horario o cae bajo el horizonte).
'''
def curva_noche(objetivo, t0, lugar, horas=6, n=121):
    """Recorrido del objeto en el cielo, desde -horas hasta +horas respecto a t0."""
    t = t0 + np.linspace(-horas, horas, n) * u.hour
    aa = objetivo.transform_to(AltAz(obstime=t, location=lugar))
    return t, aa.az.deg, aa.alt.deg
