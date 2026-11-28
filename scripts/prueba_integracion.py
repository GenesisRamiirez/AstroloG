from typing import cast

import astropy.units as u
from astropy.coordinates import Angle, SkyCoord
from astropy.time import Time

from simcampo.astro import posicion, sitio
from simcampo.catalog import consultar_estrellas
from simcampo.models import Limites, Observador, objetivo_desde_texto

# ==========================================
# 1. CONFIGURACIÓN DE LA PRUEBA
# ==========================================

# Ubicación ficticia del observador
observador = Observador(lat=10.0, lon=-66.0, altura_m=0.0)

# Límites operativos del telescopio simulado
limites = Limites()

# Fecha de observación en UTC
fecha = Time("2026-11-28T21:00:00", scale="utc")

# Región de Alcor
objetivo = objetivo_desde_texto("13h25m13.54s", "+54d59m16.44s")


# ==========================================
# 2. UBICACIÓN DEL OBSERVADOR
# ==========================================

lugar = sitio(observador)


# ==========================================
# 3. CONSULTAR CATÁLOGO GAIA DR3
# ==========================================


# Obtener las coordenadas del objetivo en grados
ra_centro = float(cast(Angle, objetivo.ra).to_value(u.deg))

dec_centro = float(cast(Angle, objetivo.dec).to_value(u.deg))

# Consultar catálogo Gaia DR3
estrellas = consultar_estrellas(
    ra=ra_centro, dec=dec_centro, radio_arcmin=5, fecha_observacion=fecha, max_estrellas=50
)


print(f"Estrellas encontradas: {len(estrellas)}")


# ==========================================
# 4. CALCULAR POSICIONES
# ==========================================

print("\n===== CAMPO ESTELAR =====")

for fila in estrellas[:5]:
    # Obtener los datos numéricos del catálogo
    ra = float(cast(float, fila["RA_observacion"]))
    dec = float(cast(float, fila["Dec_observacion"]))
    magnitud = float(cast(float, fila["Gmag"]))

    # Crear coordenadas corregidas de la estrella
    estrella = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, frame="icrs")

    # Calcular posición respecto al observador
    resultado = posicion(estrella, fecha, lugar)

    # Mostrar información de la estrella
    print(f"\nEstrella Gaia: {fila['Source']}")
    print(f"Magnitud G: {magnitud:.2f}")
    print(f"Altitud: {resultado.alt_deg:.2f} grados")
    print(f"Azimut: {resultado.az_deg:.2f} grados")
    print(f"Ángulo horario: {resultado.ha_h:.2f} horas")

    # ==========================================
    # 5. COMPROBAR LÍMITES OPERATIVOS
    # ==========================================

    if resultado.alt_deg < 0:
        print("ALERTA: Estrella debajo del horizonte.")

    elif resultado.alt_deg < limites.alt_min_deg:
        print("ALERTA: Altitud menor al límite operativo.")

    if abs(resultado.ha_h) > limites.ha_max_h:
        print("ALERTA: Ángulo horario fuera del límite.")

    if resultado.alt_deg >= limites.alt_min_deg and abs(resultado.ha_h) <= limites.ha_max_h:
        print("Posición dentro de los límites operativos.")


print("\nIntegración finalizada.")
