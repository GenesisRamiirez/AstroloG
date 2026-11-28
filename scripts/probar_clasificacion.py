import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier

centro = SkyCoord(ra=201.3064 * u.deg, dec=54.9879 * u.deg, frame="icrs")

vizier = Vizier(
    vizier_server="vizier.cfa.harvard.edu",
    columns=["Source", "Pstar", "Pbin", "PWD"],
    row_limit=-1,
    timeout=120,
)

print("Consultando clasificaciones Gaia DR3...")

try:
    tablas = vizier.query_region(centro, radius=5 * u.arcmin, catalog="I/355/paramp")

    if len(tablas) == 0:
        print("No se encontraron clasificaciones.")
    else:
        tabla = tablas[0]
        print(f"Fuentes consultadas: {len(tabla)}")
        print(tabla[:10])

except Exception as error:
    print(f"Error al consultar VizieR: {error}")
