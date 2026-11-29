import json
from typing import cast

import streamlit as st
import streamlit.components.v1 as components
from astropy.time import Time

from simcampo.catalog import consultar_estrellas

st.set_page_config(page_title="AstroloG | WorldWide Telescope", layout="wide")
st.title("🌌 AstroloG - WorldWide Telescope")
st.write("Cielo estelar con las fuentes seleccionadas de Gaia DR3")


@st.cache_data(ttl=3600)
def obtener_fuentes(ra, dec, radio_arcmin, fecha_texto):
    fecha = Time(fecha_texto, scale="utc")
    estrellas = consultar_estrellas(
        ra=ra,
        dec=dec,
        radio_arcmin=radio_arcmin,
        fecha_observacion=fecha,
        max_estrellas=50,
    )
    return [
        {
            "ra": float(cast(float, fila["RA_observacion"])),
            "dec": float(cast(float, fila["Dec_observacion"])),
            "source": str(fila["Source"]),
            "mag": float(cast(float, fila["Gmag"])),
        }
        for fila in estrellas
    ]


with st.form("configuracion_wwt"):
    col1, col2, col3 = st.columns(3)
    with col1:
        ra = st.number_input(
            "RA (grados)", min_value=0.0, max_value=359.9999, value=201.3064, format="%.4f"
        )
    with col2:
        dec = st.number_input(
            "Dec (grados)", min_value=-90.0, max_value=90.0, value=54.9879, format="%.4f"
        )
    with col3:
        radio = st.number_input("Radio de Gaia (arcmin)", min_value=1.0, max_value=15.0, value=5.0)
    fecha_texto = st.text_input("Fecha UTC", value="2026-11-28T21:00:00")
    fondo = st.selectbox(
        "Imagen de fondo WWT",
        ["Digitized Sky Survey (Color)", "PanSTARRS"],
        index=1,
    )
    ejecutar = st.form_submit_button("Mostrar estrellas filtradas", type="primary")

if ejecutar:
    try:
        with st.spinner("Consultando fuentes Gaia DR3..."):
            fuentes = obtener_fuentes(ra, dec, radio, fecha_texto)
    except Exception as exc:
        st.error(f"No se pudo consultar Gaia DR3: {exc}")
    else:
        st.success(f"Fuentes seleccionadas por AstroloG: {len(fuentes)}")
        fov = max(0.35, radio * 2.4 / 60.0)
        html = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<style>
    html, body { margin: 0; height: 100%; background: #050915; }
    #contenedor { position: relative; height: 610px; width: 100%; }
    #wwt { width: 100%; height: 100%; border: 0; }
    #estado { position: absolute; bottom: 12px; left: 12px;
        z-index: 10; background: #101b30; color: white;
        border: 1px solid #00ffcc; border-radius: 6px;
        padding: 10px 12px; font: 13px Arial, sans-serif; }
</style>
</head>
<body>
<div id="contenedor">
    <iframe id="wwt" allowfullscreen></iframe>
    <div id="estado">Iniciando WWT...</div>
</div>
<script>
const ORIGEN_WWT = "https://web.wwtassets.org";
const visor = document.getElementById("wwt");
const estado = document.getElementById("estado");
const fuentes = __FUENTES__;
const raObjetivo = __RA__;
const decObjetivo = __DEC__;
const fov = __FOV__;
const fondoWWT = __FONDO__;
const identificador = "astrolog-wwt";
let conectado = false;
let marcadoresEnviados = false;
let intentos = 0;
let comprobacion = null;
let fondoSolicitado = false;

function enviar(mensaje) {
    if (visor.contentWindow) {
        visor.contentWindow.postMessage(mensaje, ORIGEN_WWT);
    }
}

function mostrarMarcadores() {
    if (marcadoresEnviados) return;
    marcadoresEnviados = true;

    for (const f of fuentes) {
        const id = "gaia-" + f.source;
        enviar({event: "annotation_create", shape: "circle", id: id});
        enviar({event: "circle_set_center", id: id, ra: f.ra, dec: f.dec});
        enviar({event: "annotation_set", id: id, setting: "skyRelative", value: true});
        enviar({event: "annotation_set", id: id, setting: "radius", value: 0.004});
        enviar({event: "annotation_set", id: id, setting: "lineColor", value: "#00ffcc"});
        enviar({event: "annotation_set", id: id, setting: "fill", value: false});
        enviar({event: "annotation_set", id: id, setting: "opacity", value: 1});
        enviar({event: "annotation_set", id: id, setting: "label",
               value: "Gaia " + f.source + " | G=" + f.mag.toFixed(2)});
        enviar({event: "annotation_set", id: id, setting: "showHoverLabel", value: true});
    }
    estado.textContent = "WWT conectado. " + fuentes.length + " marcadores enviados.";
}

function seleccionarFondoFinal() {
    if (fondoSolicitado) return;
    fondoSolicitado = true;
    if (fondoWWT === "PanSTARRS") {
        // WWT recomienda cambiar a PanSTARRS tras llegar al objetivo.
        enviar({event: "set_background_by_name", name: "PanSTARRS"});
        estado.textContent = "PanSTARRS solicitado | " + fuentes.length +
            " marcadores Gaia. Si el fondo sigue negro, usa DSS y revisa F12 > Network.";
    } else {
        estado.textContent = "DSS activo | " + fuentes.length + " marcadores Gaia.";
    }
}

function configurarCielo() {
    // Empezar siempre con el relevamiento DSS que ya hemos comprobado.
    enviar({event: "set_background_by_name", name: "Digitized Sky Survey (Color)"});
    enviar({event: "set_foreground_opacity", value: 0});

    // Primero navegar hacia Alcor; después pedir el fondo alternativo.
    enviar({
        event: "center_on_coordinates",
        ra: raObjetivo, dec: decObjetivo, fov: fov, instant: false
    });
    mostrarMarcadores();
    estado.textContent = "Centrando Alcor sobre DSS...";

    // Plan de respaldo si WWT no emite una actualización de vista al llegar.
    setTimeout(seleccionarFondoFinal, 7000);
}

window.addEventListener("message", (evento) => {
    if (evento.origin !== ORIGEN_WWT || evento.source !== visor.contentWindow) return;
    let datos = evento.data;
    if (typeof datos === "string") {
        try { datos = JSON.parse(datos); } catch { return; }
    }
    if (datos?.type === "wwt_ping_pong" &&
        datos.threadId === identificador && !conectado) {
        conectado = true;
        clearInterval(comprobacion);
        configurarCielo();
    }
    if (datos?.type === "wwt_view_state" && conectado && marcadoresEnviados) {
        const raVista = datos.raRad * 180 / Math.PI;
        const decVista = datos.decRad * 180 / Math.PI;
        if (Number.isFinite(raVista) && Number.isFinite(decVista)) {
            const difRa = Math.abs(raVista - raObjetivo);
            const raCorta = Math.min(difRa, 360 - difRa);
            const separacion = Math.hypot(
                raCorta * Math.cos(decObjetivo * Math.PI / 180),
                decVista - decObjetivo
            );
            if (separacion < 0.04) {
                seleccionarFondoFinal();
            } else if (!fondoSolicitado) {
                estado.textContent = "WWT activo; ajustando vista a Alcor... | " +
                    fuentes.length + " marcadores enviados";
            }
        }
    }
});

visor.addEventListener("load", () => {
    estado.textContent = "WWT cargado. Comprobando conexión...";
    comprobacion = setInterval(() => {
        if (conectado) { clearInterval(comprobacion); return; }
        intentos++;
        if (intentos > 30) {
            clearInterval(comprobacion);
            estado.textContent = "WWT no respondió. Revisa la consola (F12).";
            return;
        }
        enviar({type: "wwt_ping_pong", threadId: identificador});
    }, 1000);
});

const origenAstroloG = window.origin;
if (!origenAstroloG || origenAstroloG === "null") {
    estado.textContent = "Origen del componente inválido.";
} else {
    const url = new URL("/research/latest/", ORIGEN_WWT);
    url.searchParams.set("origin", origenAstroloG);
    visor.src = url.toString();
}
</script>
</body>
</html>"""
        html = html.replace("__FUENTES__", json.dumps(fuentes))
        html = html.replace("__RA__", json.dumps(ra))
        html = html.replace("__DEC__", json.dumps(dec))
        html = html.replace("__FOV__", json.dumps(fov))
        html = html.replace("__FONDO__", json.dumps(fondo))
        components.html(html, height=630, scrolling=False)
        st.caption(
            "Círculos turquesas: fuentes Gaia DR3 filtradas y propagadas a la fecha seleccionada."
        )
