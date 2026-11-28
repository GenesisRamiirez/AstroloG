# Validación de reglas (Horizonte, HA>4h, Sol) y estados de alarma
# Recibe los números ya calculados (alt_deg, ha_h, sol_alt_deg) y devuelve
# ChequeoSeguridad (SEGURO, ADVERTENCIA, PELIGRO, si está bloqueado y los motivos).
"""
Reglas:

alt_deg < alt_min_deg: PELIGRO (Riesgo de colisión con estructura / bajo el horizonte).
abs(ha_h) > 4.0: PELIGRO / ADVERTENCIA (Límite mecánico de montura ecuatorial / ángulo horario excedido).
alt_sol > sol_alt_max_deg (ej. > -18°): ADVERTENCIA (No hay noche astronómica completa / crepúsculo o día
"""

from dataclasses import dataclass
from enum import Enum


class EstadoSeguridad(str, Enum):
    SEGURO = "SEGURO"
    ADVERTENCIA = "ADVERTENCIA"
    PELIGRO = "PELIGRO"


@dataclass
class ChequeoSeguridad:
    estado: EstadoSeguridad
    bloqueado: bool
    motivos: list[str]
    alert_sound: bool


def evaluar_seguridad(
    alt_deg: float,
    ha_h: float,
    sol_alt_deg: float,
    alt_min_deg: float = 20.0,
    ha_max_h: float = 4.0,
    sol_alt_max_deg: float = -18.0,
) -> ChequeoSeguridad:
    motivos: list[str] = []
    estado = EstadoSeguridad.SEGURO
    bloqueado = False

    if alt_deg < alt_min_deg:
        estado = EstadoSeguridad.PELIGRO
        bloqueado = True
        motivos.append(f"Altitud {alt_deg:.1f}° por debajo del mínimo {alt_min_deg:.1f}° (colisión / bajo horizonte).")

    if abs(ha_h) > ha_max_h:
        estado = EstadoSeguridad.PELIGRO
        bloqueado = True
        motivos.append(f"Ángulo horario |H| = {abs(ha_h):.2f} h excede ±{ha_max_h:.1f} h.")

    if sol_alt_deg > sol_alt_max_deg:
        if estado != EstadoSeguridad.PELIGRO:
            estado = EstadoSeguridad.ADVERTENCIA
        motivos.append(f"Altitud solar {sol_alt_deg:.1f}° > {sol_alt_max_deg:.1f}° (sin noche astronómica).")

    if not motivos:
        motivos.append("Todos los parámetros operativos dentro de límites seguros.")

    alert_sound = estado in (EstadoSeguridad.PELIGRO, EstadoSeguridad.ADVERTENCIA)

    return ChequeoSeguridad(
        estado=estado,
        bloqueado=bloqueado,
        motivos=motivos,
        alert_sound=alert_sound,
    )
