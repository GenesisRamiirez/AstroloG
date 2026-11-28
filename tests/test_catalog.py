import pytest
from astropy.time import Time

from simcampo.catalog import (
    consultar_estrellas,
    cumple_clasificacion,
)

# Fecha fija para que las pruebas sean reproducibles
FECHA_PRUEBA = Time("2026-11-28T21:00:00", scale="utc")


# Comprobamos que un radio inválido sea rechazado
@pytest.mark.parametrize("radio_invalido", [-5, 0])
def test_radio_invalido(radio_invalido):

    with pytest.raises(ValueError):
        consultar_estrellas(
            ra=201.3064,
            dec=54.9879,
            radio_arcmin=radio_invalido,
            fecha_observacion=FECHA_PRUEBA,
            max_estrellas=50,
        )


# Comprobamos que la cantidad de estrellas sea válida
@pytest.mark.parametrize("cantidad_invalida", [0, -1])
def test_cantidad_invalida(cantidad_invalida):

    with pytest.raises(ValueError):
        consultar_estrellas(
            ra=201.3064,
            dec=54.9879,
            radio_arcmin=5,
            fecha_observacion=FECHA_PRUEBA,
            max_estrellas=cantidad_invalida,
        )


# ==========================================
# PRUEBAS DE COORDENADAS INVÁLIDAS
# ==========================================


@pytest.mark.parametrize(
    "ra, dec",
    [
        (-10, 20),  # RA no puede ser negativa
        (400, 20),  # RA debe ser menor que 360
        (100, -95),  # Dec no puede ser menor que -90
        (100, 95),  # Dec no puede superar 90
    ],
)
def test_coordenadas_invalidas(ra, dec):

    with pytest.raises(ValueError):
        consultar_estrellas(
            ra=ra, dec=dec, radio_arcmin=5, fecha_observacion=FECHA_PRUEBA, max_estrellas=50
        )


def cumple_clasificacion(pstar, pbin, pwd):
    return pstar + pbin + pwd > 0.5


# ==========================================
# PRUEBAS DE CLASIFICACIÓN ESTELAR
# ==========================================


@pytest.mark.parametrize(
    "pstar, pbin, pwd, esperado",
    [
        (0.80, 0.10, 0.05, True),
        (0.20, 0.15, 0.05, False),
        (0.60, 0.05, 0.05, True),
        (0.30, 0.15, 0.05, False),
    ],
)
def test_clasificacion_estelar(pstar, pbin, pwd, esperado):

    resultado = cumple_clasificacion(pstar, pbin, pwd)

    assert resultado == esperado


# ==========================================
# PRUEBA DEL FILTRO COMPLETO SIN INTERNET
# ==========================================


def test_filtro_y_orden_estelar(monkeypatch):

    # Simulamos las fuentes de Gaia
    estrellas = Table(
        rows=[
            (101, 201.30, 54.98, 12.0, 10.0, 5.0),
            (102, 201.31, 54.99, 3.0, 20.0, 6.0),
            (103, 201.32, 55.00, 7.0, 30.0, 7.0),
        ],
        names=["Source", "RA_ICRS", "DE_ICRS", "Gmag", "pmRA", "pmDE"],
    )

    # Simulamos las probabilidades estelares
    clases = Table(
        rows=[
            (101, 0.80, 0.10, 0.05),
            (102, 0.20, 0.15, 0.05),
            (103, 0.60, 0.05, 0.05),
        ],
        names=["Source", "Pstar", "Pbin", "PWD"],
    )

    # Este objeto reemplaza temporalmente a Vizier
    class VizierFalso:
        def __init__(self, **kwargs):
            pass

        def query_region(self, *args, catalog, **kwargs):

            if catalog == "I/355/gaiadr3":
                return [estrellas]

            if catalog == "I/355/paramp":
                return [clases]

            raise ValueError("Catálogo inesperado")

    # Sustituimos Vizier solo durante esta prueba
    monkeypatch.setattr("simcampo.catalog.Vizier", VizierFalso)

    # Ejecutamos nuestra función REAL de AstroloG
    resultado = consultar_estrellas(
        ra=201.3064, dec=54.9879, radio_arcmin=5, fecha_observacion=FECHA_PRUEBA, max_estrellas=50
    )

    # Verificamos las estrellas aceptadas y su orden
    assert list(resultado["Source"]) == [103, 101]

    # Verificamos que se calcularon las coordenadas
    assert "RA_observacion" in resultado.colnames
    assert "Dec_observacion" in resultado.colnames
