import numpy as np
import pytest
from astropy.table import Table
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


@pytest.mark.parametrize(
    "pstar, pbin, pwd, esperado",
    [
        (0.80, 0.10, 0.05, True),
        (0.20, 0.15, 0.05, False),
        (0.60, 0.05, 0.05, True),
        (0.30, 0.15, 0.05, False),
        (0.25, 0.25, 0.00, False),  # Exactamente 50 %
    ],
)
def test_clasificacion_estelar(pstar, pbin, pwd, esperado) -> None:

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


# ==========================================
# PRUEBA DE CLASIFICACIÓN, BRILLO Y LÍMITE
# ==========================================


@pytest.mark.parametrize(
    "max_estrellas, esperados",
    [
        (50, [103, 101]),
        (1, [103]),
    ],
)
def test_filtro_y_orden_estelar(monkeypatch, max_estrellas, esperados):

    # Fuentes ficticias con datos de Gaia
    estrellas = Table(
        rows=[
            (101, 201.30, 54.98, 12.0, 10.0, 5.0),
            (102, 201.31, 54.99, 3.0, 20.0, 6.0),
            (103, 201.32, 55.00, 7.0, 30.0, 7.0),
        ],
        names=["Source", "RA_ICRS", "DE_ICRS", "Gmag", "pmRA", "pmDE"],
    )

    # Clasificaciones ficticias
    clases = Table(
        rows=[
            (101, 0.80, 0.10, 0.05),
            (102, 0.20, 0.15, 0.05),
            (103, 0.60, 0.05, 0.05),
        ],
        names=["Source", "Pstar", "Pbin", "PWD"],
    )

    # Simulamos el servicio VizieR
    class VizierFalso:
        def __init__(self, **kwargs):
            pass

        def query_region(self, *args, catalog, **kwargs):

            if catalog == "I/355/gaiadr3":
                return [estrellas]

            if catalog == "I/355/paramp":
                return [clases]

            raise ValueError("Catálogo inesperado")

    # Reemplazo temporal durante la prueba
    monkeypatch.setattr("simcampo.catalog.Vizier", VizierFalso)

    # Ejecutar la función real de AstroloG
    resultado = consultar_estrellas(
        ra=201.3064,
        dec=54.9879,
        radio_arcmin=5,
        fecha_observacion=FECHA_PRUEBA,
        max_estrellas=max_estrellas,
    )

    # Verificar fuentes aceptadas y orden
    assert list(resultado["Source"]) == esperados

    # Verificar que existen coordenadas corregidas
    assert "RA_observacion" in resultado.colnames
    assert "Dec_observacion" in resultado.colnames


# ==========================================
# PRUEBA DE DATOS FALTANTES DE GAIA DR3
# ==========================================


def test_descarta_datos_faltantes(monkeypatch):

    # Tabla principal simulada
    estrellas = Table(
        rows=[
            (201, 201.30, 54.98, 12.0, 10.0, 5.0),
            (202, 201.31, 54.99, 3.0, 10.0, 5.0),
            (203, 201.32, 55.00, 4.0, 10.0, 5.0),
            (204, 201.33, 55.01, np.nan, 10.0, 5.0),
            (205, 201.34, 55.02, 5.0, 10.0, 5.0),
            (206, 201.35, 55.03, 2.0, 10.0, 5.0),
            (207, 201.36, 55.04, 8.0, 10.0, 5.0),
        ],
        names=["Source", "RA_ICRS", "DE_ICRS", "Gmag", "pmRA", "pmDE"],
        masked=True,
    )

    # La fuente 205 no tiene pmRA disponible
    estrellas["pmRA"].mask[4] = True

    # Tabla de clasificaciones simuladas
    clases = Table(
        rows=[
            (201, 0.80, 0.10, 0.05),
            (202, np.nan, 0.10, 0.05),
            (203, 0.80, 0.10, 0.05),
            (204, 0.80, 0.10, 0.05),
            (205, 0.80, 0.10, 0.05),
            (207, 0.60, 0.10, 0.05),
        ],
        names=["Source", "Pstar", "Pbin", "PWD"],
        masked=True,
    )

    # La fuente 203 tiene Pstar enmascarado
    clases["Pstar"].mask[2] = True

    # La fuente 206 no aparece en clasificaciones

    class VizierFalso:
        def __init__(self, **kwargs):
            pass

        def query_region(self, *args, catalog, **kwargs):

            if catalog == "I/355/gaiadr3":
                return [estrellas]

            if catalog == "I/355/paramp":
                return [clases]

            raise ValueError("Catálogo inesperado")

    # Reemplazar temporalmente VizieR
    monkeypatch.setattr("simcampo.catalog.Vizier", VizierFalso)

    # Ejecutar nuestro catálogo real con datos simulados
    resultado = consultar_estrellas(
        ra=201.3064, dec=54.9879, radio_arcmin=5, fecha_observacion=FECHA_PRUEBA, max_estrellas=50
    )

    # Solo deben quedar las fuentes válidas
    assert list(resultado["Source"]) == [207, 201]

    # Deben tener coordenadas de observación
    assert "RA_observacion" in resultado.colnames
    assert "Dec_observacion" in resultado.colnames


# ==========================================
# PRUEBA DEL MOVIMIENTO PROPIO
# ==========================================


def test_movimiento_propio(monkeypatch):

    estrellas = Table(
        rows=[
            (
                301,
                201.30,  # RA original
                54.98,  # Dec original
                10.0,  # Magnitud G
                5000.0,  # pmRA positivo
                -3000.0,  # pmDE negativo
            )
        ],
        names=["Source", "RA_ICRS", "DE_ICRS", "Gmag", "pmRA", "pmDE"],
    )

    clases = Table(rows=[(301, 0.80, 0.10, 0.05)], names=["Source", "Pstar", "Pbin", "PWD"])

    class VizierFalso:
        def __init__(self, **kwargs):
            pass

        def query_region(self, *args, catalog, **kwargs):
            if catalog == "I/355/gaiadr3":
                return [estrellas]

            if catalog == "I/355/paramp":
                return [clases]

            raise ValueError("Catálogo inesperado")

    monkeypatch.setattr("simcampo.catalog.Vizier", VizierFalso)

    resultado = consultar_estrellas(
        ra=201.3064, dec=54.9879, radio_arcmin=5, fecha_observacion=FECHA_PRUEBA, max_estrellas=50
    )

    assert len(resultado) == 1

    # Con pmRA positivo, RA debe aumentar
    assert resultado["RA_observacion"][0] > 201.30

    # Con pmDE negativo, Dec debe disminuir
    assert resultado["Dec_observacion"][0] < 54.98
