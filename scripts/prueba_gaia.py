import astropy.units as u
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.time import Time
from astroquery.vizier import Vizier

# ==========================================
# 1. CONFIGURACIÓN DE LA PRUEBA
# ==========================================

# Región de prueba: Alcor
ra = 201.3064
dec = 54.9879

# Radio de búsqueda en minutos de arco
radio = 5

# Fecha de observación en UTC
fecha_observacion = Time("2026-11-28T21:00:00", scale="utc")

# Época de referencia de Gaia DR3
epoca_gaia = Time(2016.0, format="jyear")

# Centro de búsqueda
centro = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, frame="icrs")

# Conexión con VizieR Harvard
vizier = Vizier(vizier_server="vizier.cfa.harvard.edu", columns=["**"], row_limit=-1, timeout=120)


# ==========================================
# 2. VALIDACIÓN DE DATOS
# ==========================================


def numero_valido(valor):
    if np.ma.is_masked(valor):
        return False

    try:
        return bool(np.isfinite(float(valor)))
    except (ValueError, TypeError, OverflowError):
        return False


# ==========================================
# 3. CONSULTA A GAIA DR3
# ==========================================

print("Consultando Gaia DR3 mediante VizieR Harvard...")

try:
    # Consultar catálogo principal
    datos = vizier.query_region(centro, radius=radio * u.arcmin, catalog="I/355/gaiadr3")

    # Consultar clasificación estelar
    clasificaciones = vizier.query_region(centro, radius=radio * u.arcmin, catalog="I/355/paramp")

    if len(datos) == 0 or len(clasificaciones) == 0:
        print("No hay datos suficientes para esta región.")

    else:
        estrellas = datos[0]
        clases = clasificaciones[0]

        # ==========================================
        # 4. FILTRAR CLASIFICACIONES
        # ==========================================

        probabilidades = {}

        for fila in clases:
            valores = [fila["Pstar"], fila["Pbin"], fila["PWD"]]

            # Excluir fuentes con clasificación incompleta
            if not all(numero_valido(v) for v in valores):
                continue

            source = int(fila["Source"])

            probabilidad_total = sum(float(v) for v in valores)

            probabilidades[source] = probabilidad_total

        # ==========================================
        # 5. SELECCIONAR ESTRELLAS
        # ==========================================

        seleccion = []

        for i, fila in enumerate(estrellas):
            source = int(fila["Source"])

            # Debe tener clasificación disponible
            if source not in probabilidades:
                continue

            # Probabilidad estelar superior al 50 %
            if probabilidades[source] <= 0.5:
                continue

            # Brillo y movimiento propio registrados
            campos = ("RA_ICRS", "DE_ICRS", "Gmag", "pmRA", "pmDE")

            if not all(numero_valido(fila[c]) for c in campos):
                continue

            seleccion.append(i)

        # Filtrar y ordenar por brillo
        resultado = estrellas[seleccion]

        resultado.sort("Gmag")

        # Seleccionar hasta 50 estrellas
        resultado = resultado[:50]

        print("\n===== RESULTADOS DE GAIA DR3 =====")

        print(f"Fuentes principales: {len(estrellas)}")
        print(f"Con clasificación válida: {len(probabilidades)}")
        print(f"Estrellas seleccionadas: {len(resultado)}")

        print("\nEstrellas más brillantes:")

        print(resultado[["Source", "RA_ICRS", "DE_ICRS", "pmRA", "pmDE", "Gmag"]][:10])

        # ==========================================
        # 6. CALCULAR MOVIMIENTO PROPIO
        # ==========================================

        print("\n===== MOVIMIENTO PROPIO =====")

        print(f"Fecha de observación: {fecha_observacion.isot} UTC")

        print("Source | RA original | RA nueva | Dec original | Dec nueva")

        for fila in resultado:
            estrella = SkyCoord(
                ra=float(fila["RA_ICRS"]) * u.deg,
                dec=float(fila["DE_ICRS"]) * u.deg,
                pm_ra_cosdec=(float(fila["pmRA"]) * u.mas / u.yr),
                pm_dec=(float(fila["pmDE"]) * u.mas / u.yr),
                frame="icrs",
                obstime=epoca_gaia,
            )

            # Propagar coordenadas a la nueva fecha
            nueva = estrella.apply_space_motion(new_obstime=fecha_observacion)

            print(
                f"{fila['Source']} | "
                f"{estrella.ra.deg:.8f} | "
                f"{nueva.ra.deg:.8f} | "
                f"{estrella.dec.deg:.8f} | "
                f"{nueva.dec.deg:.8f}"
            )

        print("\nProceso finalizado correctamente.")

except Exception as error:
    print(f"Error: {type(error).__name__}: {error}")
