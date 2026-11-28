import astropy.units as u

from astropy.coordinates import SkyCoord
from astropy.time import Time

from simcampo.models import Observador, objetivo_desde_texto, Limites
from simcampo.astro import sitio, posicion
from simcampo.catalog import consultar_estrellas

# 1. Datos de prueba
# Ubicación ficticia; no representa el telescopio real
observador = Observador(
    lat=10.0,
    lon=-66.0,
    altura_m=0.0
)

limites = Limites()

fecha = Time("2026-11-28T21:00:00", scale="utc")

# Región de Alcor, en formato RA/Dec
objetivo = objetivo_desde_texto(
    "13h25m13.54s",
    "+54d59m16.44s"
)

# 2. Obtener el lugar de observación
lugar = sitio(observador)

# 3. Consultar catálogo Gaia DR3
estrellas = consultar_estrellas(
    ra=objetivo.ra.deg,
    dec=objetivo.dec.deg,
    radio_arcmin=5,
    fecha_observacion=fecha,
    max_estrellas=50
)

print(f"Estrellas encontradas: {len(estrellas)}")

# 4. Calcular altitud y azimut
print("\n===== CAMPO ESTELAR =====")

for fila in estrellas[:5]:

    # Obtener coordenadas corregidas de Gaia
    estrella = SkyCoord(
        ra=float(fila["RA_observacion"]) * u.deg,
        dec=float(fila["Dec_observacion"]) * u.deg,
        frame="icrs"
    )

    # Calcular posición respecto al observador
    resultado = posicion(estrella, fecha, lugar)

    # Mostrar información de la estrella
    print(f'\nEstrella Gaia: {fila["Source"]}')
    print(f'Magnitud G: {float(fila["Gmag"]):.2f}')
    print(f'Altitud: {resultado.alt_deg:.2f} grados')
    print(f'Azimut: {resultado.az_deg:.2f} grados')
    print(f'Ángulo horario: {resultado.ha_h:.2f} horas')

    # ==========================================
    # COMPROBAR LÍMITES OPERATIVOS
    # ==========================================

    if resultado.alt_deg < 0:
        print("ALERTA: Estrella debajo del horizonte.")

    elif resultado.alt_deg < limites.alt_min_deg:
        print("ALERTA: Altitud menor al límite operativo.")

    if abs(resultado.ha_h) > limites.ha_max_h:
        print("ALERTA: Ángulo horario fuera del límite.")

    if (
        resultado.alt_deg >= limites.alt_min_deg
        and abs(resultado.ha_h) <= limites.ha_max_h
    ):
        print("Posición dentro de los límites operativos.")


print("\nIntegración finalizada.")
