# Calcula la posición actual/objetivo, valida límites (Alt, H), llama a giro_hacia_objetivo o trayectoria_giro
# (y opcionalmente curva_noche) de trajectory.py, y devuelve un diccionario con trayectoria ya lista como lista
# de tuplas (az, alt) y tiempos
#
# Parsea ra_texto y dec_texto con SkyCoord, calcula JD, GMST, LST, H, Alt, Az, evalúa las reglas
# de seguridad (Alt <= 0, límite de horizonte, |H| > 4h) y construye la trayectoria desde la posición previa
# guardada en st.session_state.
#
# Toma entradas y la posición actual del telescopio. Usa astro.py para sacar altitud, azimut, ángulo horario y
# altitud solar; llama a safety.py para evaluar reglas y alertas; y llama a trajectory.py para calcular el giro
# hacia el objetivo y la curva nocturna. Devuelve un diccionario unificado con todo lo que la UI necesita

from types import SimpleNamespace

import astropy.units as u
from astropy.coordinates import SkyCoord
from astropy.time import Time

from simcampo.astro import altitud_sol, posicion, sitio
from simcampo.safety import EstadoSeguridad, evaluar_seguridad
from simcampo.trajectory import curva_noche, giro_hacia_objetivo


def _estado_a_nivel(estado: EstadoSeguridad) -> str:
    if estado == EstadoSeguridad.PELIGRO:
        return "peligro"
    if estado == EstadoSeguridad.ADVERTENCIA:
        return "advertencia"
    return "ok"


def _az_a_cardinal(az_deg: float) -> str:
    rumbos = [
        "Norte",
        "Noreste",
        "Este",
        "Sureste",
        "Sur",
        "Suroeste",
        "Oeste",
        "Noroeste",
    ]
    idx = int(((az_deg % 360.0) + 22.5) // 45.0) % 8
    return rumbos[idx]


def ejecutar_simulacion(
    entradas: dict,
    posicion_actual: tuple[float, float] = (0.0, 90.0),
    vel_deg_s: float = 5.0,
    alt_min_deg: float = 20.0,
    ha_max_h: float = 4.0,
    sol_alt_max_deg: float = -18.0,
) -> dict:
    coord_obj = SkyCoord(
        ra=entradas["ra_texto"].strip(),
        dec=entradas["dec_texto"].strip(),
        unit=(u.hourangle, u.deg),
        frame="icrs",
    )
    obs_cfg = SimpleNamespace(
        lat=entradas["lat"],
        lon=entradas["lon"],
        altura_m=entradas["altura"],
    )
    lugar = sitio(obs_cfg)
    t0 = Time(entradas["dt_utc"], scale="utc")

    pos_actual = posicion(coord_obj, t0, lugar)
    sol_alt_deg = altitud_sol(t0, lugar)

    chequeo = evaluar_seguridad(
        alt_deg=pos_actual.alt_deg,
        ha_h=pos_actual.ha_h,
        sol_alt_deg=sol_alt_deg,
        alt_min_deg=alt_min_deg,
        ha_max_h=ha_max_h,
        sol_alt_max_deg=sol_alt_max_deg,
    )

    # Trayectoria cinemática desde trajectory.py
    tt, az_traj, alt_traj = giro_hacia_objetivo(
        objetivo=coord_obj,
        t0=t0,
        lugar=lugar,
        reposo=posicion_actual,
        vel_deg_s=vel_deg_s,
    )
    trayectoria = list(zip(az_traj.tolist(), alt_traj.tolist()))
    duracion_giro_s = float(tt[-1]) if len(tt) > 0 else 0.0

    # Curva opcional del objeto en la noche para mostrar su recorrido
    _, az_noche, alt_noche = curva_noche(coord_obj, t0, lugar, horas=4, n=81)
    curva_noche_coords = [(float(a), float(e)) for a, e in zip(az_noche, alt_noche) if e > 0.0]

    nivel_alerta = _estado_a_nivel(chequeo.estado)

    return {
        "nombre_objeto": f"{entradas['ra_texto']} / {entradas['dec_texto']}",
        "ra_deg": float(coord_obj.ra.deg),
        "dec_deg": float(coord_obj.dec.deg),
        "visible": pos_actual.alt_deg > 0.0,
        "bloqueado": chequeo.bloqueado,
        "alert_sound": chequeo.alert_sound,
        "altitud_deg": pos_actual.alt_deg,
        "minimo_operativo_deg": alt_min_deg,
        "azimut_deg": pos_actual.az_deg,
        "punto_cardinal": _az_a_cardinal(pos_actual.az_deg),
        "angulo_horario_h": pos_actual.ha_h,
        "limite_ha_h": ha_max_h,
        "sol_altitud_deg": sol_alt_deg,
        "tiempo_giro_s": round(duracion_giro_s, 1),
        "trayectoria": trayectoria,
        "curva_noche": curva_noche_coords,
        "nivel_alerta": nivel_alerta,
        "titulo_alerta": chequeo.estado.value,
        "mensaje_alerta": " · ".join(chequeo.motivos),
    }
