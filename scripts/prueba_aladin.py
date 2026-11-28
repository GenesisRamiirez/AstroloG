import json
from typing import cast

import streamlit as st
import streamlit.components.v1 as components
from astropy.time import Time

from simcampo.catalog import consultar_estrellas

# Región de Alcor
RA = 201.3064
DEC = 54.9879

FECHA = Time("2026-11-28T21:00:00", scale="utc")


@st.cache_data(ttl=3600)
def obtener_fuentes():
    estrellas = consultar_estrellas(
        ra=RA,
        dec=DEC,
        radio_arcmin=5,
        fecha_observacion=FECHA,
        max_estrellas=50,
    )

    # Convertir los datos de Astropy a valores JSON
    return [
        {
            "ra": float(cast(float, fila["RA_observacion"])),
            "dec": float(cast(float, fila["Dec_observacion"])),
            "source": str(fila["Source"]),
            "mag": float(cast(float, fila["Gmag"])),
        }
        for fila in estrellas
    ]


st.set_page_config(
    page_title="AstroloG - Aladin Lite",
    layout="wide",
)

st.title("🌌 AstroloG - Cielo estelar")
st.write("Campo estelar de Alcor con Gaia DR3 y Aladin Lite.")

try:
    fuentes = obtener_fuentes()
    st.success(f"Estrellas seleccionadas: {len(fuentes)}")
except Exception as error:
    fuentes = []
    st.warning("No se pudo consultar Gaia. Se intentará mostrar el cielo.")
    st.error(str(error))


# Visor interactivo Aladin Lite v3
html = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body { margin: 0; background: #050915; }
        #aladin { width: 100%; height: 520px; }
        #mensaje { color: white; font-family: sans-serif; }
    </style>
</head>

<body>
    <div id="aladin"></div>
    <div id="mensaje"></div>

    <script src="https://aladin.cds.unistra.fr/AladinLite/api/v3/latest/aladin.js"></script>

    <script>
        const fuentes = __FUENTES__;

        A.init.then(() => {

            const aladin = A.aladin("#aladin", {
                survey: "P/DSS2/color",
                fov: 0.2,
                cooFrame: "ICRS"
            });

            aladin.gotoRaDec(201.3064, 54.9879);

            // Capa de estrellas seleccionadas por AstroloG
            const catalogo = A.catalog({
                name: "Gaia DR3 - AstroloG",
                color: "#00ffcc",
                sourceSize: 8,
                onClick: "showTable"
            });

            aladin.addCatalog(catalogo);

            const marcadores = fuentes.map(f =>
                A.source(f.ra, f.dec, {
                    Source: f.source,
                    Gmag: f.mag
                })
            );

            catalogo.addSources(marcadores);

        }).catch(error => {
            document.getElementById("mensaje").textContent =
                "Error al cargar Aladin Lite: " + error.message;
        });
    </script>
</body>
</html>
"""

html = html.replace("__FUENTES__", json.dumps(fuentes))

components.html(html, height=550, scrolling=False)
