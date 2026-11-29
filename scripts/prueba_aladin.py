import json
from typing import cast

import streamlit as st
import streamlit.components.v1 as components
from astropy.time import Time

from simcampo.catalog import consultar_estrellas

# ==========================================
# 1. CONFIGURACIÓN DE STREAMLIT
# ==========================================

st.set_page_config(page_title="AstroloG | Cielo estelar", layout="wide")

st.title("🌌 AstroloG - Cielo estelar")

st.write("Explorador astronómico con Gaia DR3 y Aladin Lite")


# ==========================================
# 2. CONTROLES DEL USUARIO
# ==========================================

with st.form("configuracion"):
    col1, col2, col3 = st.columns(3)

    with col1:
        ra = st.number_input(
            "Ascensión recta (grados)",
            min_value=0.0,
            max_value=359.9999,
            value=201.3064,
            format="%.4f",
        )

    with col2:
        dec = st.number_input(
            "Declinación (grados)", min_value=-90.0, max_value=90.0, value=54.9879, format="%.4f"
        )

    with col3:
        radio = st.number_input(
            "Radio de búsqueda (arcmin)", min_value=1.0, max_value=15.0, value=5.0
        )

    fecha_texto = st.text_input("Fecha UTC", value="2026-11-28T21:00:00")

    ejecutar = st.form_submit_button("Consultar cielo estelar", type="primary")


# ==========================================
# 3. CONSULTAR GAIA DR3
# ==========================================


@st.cache_data(ttl=3600)
def obtener_estrellas(ra, dec, radio, fecha_texto):

    fecha = Time(fecha_texto, scale="utc")

    estrellas = consultar_estrellas(
        ra=ra, dec=dec, radio_arcmin=radio, fecha_observacion=fecha, max_estrellas=50
    )

    fuentes = []

    for fila in estrellas:
        fuentes.append(
            {
                "ra": float(cast(float, fila["RA_observacion"])),
                "dec": float(cast(float, fila["Dec_observacion"])),
                "source": str(fila["Source"]),
                "mag": float(cast(float, fila["Gmag"])),
            }
        )

    return fuentes


# ==========================================
# 4. MOSTRAR EL CIELO ESTELAR
# ==========================================

if ejecutar:
    try:
        with st.spinner("Consultando Gaia DR3..."):
            fuentes = obtener_estrellas(ra, dec, radio, fecha_texto)

        st.success(f"Se seleccionaron {len(fuentes)} estrellas.")

        # Campo de visión en grados
        fov = radio * 2.4 / 60

        # ==================================
        # 5. HTML DE ALADIN LITE
        # ==================================

        html = """
<!DOCTYPE html>
<html lang="es">

<head>
    <meta charset="utf-8">

    <style>
        html, body {
            margin: 0;
            padding: 0;
            width: 100%;
            height: 100%;
            background: #050915;
            font-family: Arial, sans-serif;
        }

        #contenedor {
            position: relative;
            width: 100%;
            height: 520px;
            background: #050915;
        }

        #aladin {
            width: 100%;
            height: 100%;
        }

        #estado {
            position: absolute;
            top: 12px;
            left: 12px;
            z-index: 9999;

            background: rgba(15, 23, 42, 0.92);
            color: #ffffff;

            padding: 10px 14px;
            border: 1px solid #00ffcc;
            border-radius: 6px;

            font-size: 13px;
            max-width: 80%;
        }

        #estado.error {
            border-color: #ff5555;
            color: #ffcccc;
        }
    </style>

</head>

<body>

    <div id="contenedor">

        <div id="aladin"></div>

        <div id="estado">
            Iniciando Aladin Lite...
        </div>

    </div>

    <script
        src="https://aladin.cds.unistra.fr/AladinLite/api/v3/latest/aladin.js"
        onerror="
            document.getElementById('estado').textContent =
            'ERROR: No se pudo descargar Aladin Lite.';
            document.getElementById('estado').className =
            'error';
        ">
    </script>

    <script>

        // ==============================
        // DATOS QUE LLEGAN DESDE PYTHON
        // ==============================

        const fuentes = __FUENTES__;

        const estado = document.getElementById(
            "estado"
        );

        function mostrarEstado(mensaje, error = false) {

            estado.textContent = mensaje;

            estado.className = error
                ? "error"
                : "";
        }


        // ==============================
        // DETECTAR ERRORES JAVASCRIPT
        // ==============================

        window.addEventListener("error", function(evento) {

            mostrarEstado(
                "Error JavaScript: " + evento.message,
                true
            );

        });

        window.addEventListener(
            "unhandledrejection",
            function(evento) {

                const motivo = evento.reason;

                mostrarEstado(
                    "Error: " +
                    (motivo?.message || String(motivo)),
                    true
                );

            }
        );


        // ==============================
        // INICIALIZAR ALADIN LITE
        // ==============================

        if (typeof A === "undefined") {

            mostrarEstado(
                "ERROR: La biblioteca Aladin Lite no cargó.",
                true
            );

        } else {

            A.init.then(() => {

                // Crear el visor
                const aladin = A.aladin(
                    "#aladin",
                    {
                        survey: "CDS/P/PanSTARRS/DR1/color-i-r-g",

                        fov: __FOV__,

                        cooFrame: "ICRS",

                        pixelateCanvas: false,

                        showLayersControl: true,

                        showReticle: true
                    }
                );

                // Centrar el cielo
                aladin.gotoRaDec(
                    __RA__,
                    __DEC__
                );


                // ==============================
                // CATÁLOGO DE ESTRELLAS GAIA
                // ==============================

                const catalogo = A.catalog({
                    name: "AstroloG - Gaia DR3",
                    color: "#00ffcc",
                    sourceSize: 8,
                    onClick: "showTable"
                });

                aladin.addCatalog(catalogo);


                // Crear marcadores
                const marcadores = fuentes.map(
                    function(f) {

                        return A.source(
                            f.ra,
                            f.dec,
                            {
                                Source: f.source,
                                Gmag: f.mag
                            }
                        );

                    }
                );

                catalogo.addSources(
                    marcadores
                );


                // ==============================
                // CONFIRMAR INICIALIZACIÓN
                // ==============================

                mostrarEstado(
                    "Aladin inicializado. Marcadores: " +
                    marcadores.length
                );

            }).catch((error) => {

                mostrarEstado(
                    "ERROR al iniciar Aladin: " +
                    error.message,
                    true
                );

            });

        }

    </script>

</body>
</html>
"""

        # ==================================
        # 6. ENVIAR LOS DATOS A JAVASCRIPT
        # ==================================

        html = html.replace("__FUENTES__", json.dumps(fuentes))

        html = html.replace("__RA__", json.dumps(ra))

        html = html.replace("__DEC__", json.dumps(dec))

        html = html.replace("__FOV__", json.dumps(fov))

        # ==================================
        # 7. MOSTRAR ALADIN EN STREAMLIT
        # ==================================

        components.html(html, height=550, scrolling=False)

    except Exception as error:
        st.error(f"No se pudo completar la consulta: {error}")
