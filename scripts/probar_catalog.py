from astropy.time import Time

from simcampo.catalog import consultar_estrellas

fecha = Time("2026-11-28T21:00:00", scale="utc")

estrellas = consultar_estrellas(
    ra=201.3064,
    dec=54.9879,
    radio_arcmin=5,
    fecha_observacion=fecha,
)

print(f"Estrellas seleccionadas: {len(estrellas)}")

if len(estrellas) > 0:
    print(
        estrellas[
            [
                "Source",
                "Gmag",
                "RA_observacion",
                "Dec_observacion",
            ]
        ][:10]
    )
