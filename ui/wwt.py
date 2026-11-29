"""Visor WorldWide Telescope para la tarjeta «Campo estelar» de AstroloG.

La vista WWT se carga aunque VizieR no esté disponible. Las fuentes Gaia
se solicitan desde app.py cuando el usuario pulsa «Calcular».
"""

import json
from typing import cast

import astropy.units as u
import streamlit as st
import streamlit.components.v1 as components
from astropy.coordinates import SkyCoord
from astropy.time import Time

from simcampo.catalog import consultar_estrellas


@st.cache_data(ttl=3600, show_spinner=False)
def _fuentes_gaia(
    ra_deg: float,
    dec_deg: float,
    fecha_utc: str,
    radio_arcmin: float,
    magnitud_limite: float,
) -> list[dict]:
    """Consulta el catálogo existente y convierte las filas a datos de WWT."""
    tabla = consultar_estrellas(
        ra=ra_deg,
        dec=dec_deg,
        radio_arcmin=radio_arcmin,
        fecha_observacion=Time(fecha_utc, scale="utc"),
        max_estrellas=50,
    )
    return [
        {
            "ra": float(cast(float, fila["RA_observacion"])),
            "dec": float(cast(float, fila["Dec_observacion"])),
            "source": str(fila["Source"]),
            "mag": float(cast(float, fila["Gmag"])),
        }
        for fila in tabla
        if float(cast(float, fila["Gmag"])) <= magnitud_limite
    ]


def _html_wwt(ra: float, dec: float, fov: float, fondo: str, fuentes: list[dict]) -> str:
    """Reutiliza el protocolo WWT probado: origen autorizado, DSS y PanSTARRS."""
    html = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<style>
    html, body { margin: 0; height: 100%; background: #050811; }
    #contenedor {
        position: relative; height: 420px; width: 100%;
        border-radius: 11px; overflow: hidden; background: #050811;
    }
    #wwt { height: 100%; width: 100%; border: 0; display: block; }
    #estado {
        position: absolute; left: 10px; bottom: 10px; z-index: 10;
        background: rgba(9, 17, 32, .83); color: #cbd5e1;
        border: 1px solid rgba(56, 189, 248, .45);
        border-radius: 6px; padding: 6px 9px;
        font: 11px Arial, sans-serif; pointer-events: none;
        max-width: calc(100% - 40px);
    }
</style>
</head>
<body>
<div id="contenedor">
    <iframe id="wwt" allowfullscreen></iframe>
    <div id="estado">Cargando cielo estelar...</div>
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
const identificador = "astrolog-campo-estelar";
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
    // El radio de las anotaciones se escala al campo visual para no tapar las estrellas.
    const radioMarca = Math.max(0.001, Math.min(0.015, fov * 0.007));
    for (const f of fuentes) {
        const id = "gaia-" + f.source;
        enviar({event: "annotation_create", shape: "circle", id: id});
        enviar({event: "circle_set_center", id: id, ra: f.ra, dec: f.dec});
        enviar({event: "annotation_set", id: id, setting: "skyRelative", value: true});
        enviar({event: "annotation_set", id: id, setting: "radius", value: radioMarca});
        enviar({event: "annotation_set", id: id, setting: "lineColor", value: "#00ffcc"});
        enviar({event: "annotation_set", id: id, setting: "fill", value: false});
        enviar({event: "annotation_set", id: id, setting: "opacity", value: 1});
        enviar({event: "annotation_set", id: id, setting: "label",
               value: "Gaia " + f.source + " | G=" + f.mag.toFixed(2)});
        enviar({event: "annotation_set", id: id, setting: "showHoverLabel", value: true});
    }
    estado.textContent = "Gaia DR3: " + fuentes.length + " fuentes marcadas";
}

function seleccionarFondoFinal() {
    if (fondoSolicitado) return;
    fondoSolicitado = true;
    if (fondoWWT === "PanSTARRS") {
        // Orden probado en el prototipo: DSS primero; PanSTARRS después de centrar.
        enviar({event: "set_background_by_name", name: "PanSTARRS"});
        estado.textContent = "PanSTARRS · " + fuentes.length + " fuentes Gaia";
    } else {
        estado.textContent = "DSS color · " + fuentes.length + " fuentes Gaia";
    }
}

function configurarCielo() {
    enviar({event: "set_background_by_name", name: "Digitized Sky Survey (Color)"});
    enviar({event: "set_foreground_opacity", value: 0});
    enviar({event: "center_on_coordinates",
           ra: raObjetivo, dec: decObjetivo, fov: fov, instant: false});
    mostrarMarcadores();
    estado.textContent = "Centrando vista... · " + fuentes.length + " fuentes Gaia";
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
            if (separacion < 0.04) seleccionarFondoFinal();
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
            estado.textContent = "WWT no respondió. Revisa F12 > Consola.";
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
    for clave, valor in {
        "__FUENTES__": fuentes,
        "__RA__": ra,
        "__DEC__": dec,
        "__FOV__": fov,
        "__FONDO__": fondo,
    }.items():
        html = html.replace(clave, json.dumps(valor))
    return html


def render_campo_wwt(entradas: dict, consultar_gaia: bool) -> None:
    """Dibuja el interior del rectángulo «Campo estelar» de app.py."""
    try:
        objetivo = SkyCoord(
            ra=entradas["ra_texto"].strip(),
            dec=entradas["dec_texto"].strip(),
            unit=(u.hourangle, u.deg),
            frame="icrs",
        )
        ra_deg = float(cast(float, objetivo.ra.deg))
        dec_deg = float(cast(float, objetivo.dec.deg))
    except (ValueError, TypeError) as exc:
        st.error(f"Revisa las coordenadas RA/Dec del objetivo: {exc}")
        return

    radio_campo = float(entradas["radio_campo"])
    magnitud_limite = float(entradas["mag_limite"])
    fecha_utc = entradas["dt_utc"].isoformat(timespec="seconds")
    # Para este primer acoplamiento conservamos la búsqueda de Gaia de 5' que
    # ya se verificó. Es una muestra central; el visor cubre el campo elegido.
    radio_gaia_arcmin = min(radio_campo * 60.0, 5.0)
    fov = max(0.35, 2.0 * radio_campo)

    cabecera, selector = st.columns([2.1, 1.2], vertical_alignment="center")
    with cabecera:
        st.markdown("**Campo estelar**")
        st.caption(f"Radio visual {radio_campo:g}° · Gaia DR3 · G ≤ {magnitud_limite:g}")
    with selector:
        fondo = st.selectbox(
            "Imágenes del cielo",
            ["Digitized Sky Survey (Color)", "PanSTARRS"],
            index=1,
            key="campo_wwt_fondo",
            label_visibility="collapsed",
        )

    fuentes: list[dict] = []
    if consultar_gaia:
        try:
            with st.spinner("Consultando Gaia DR3..."):
                fuentes = _fuentes_gaia(
                    ra_deg, dec_deg, fecha_utc, radio_gaia_arcmin, magnitud_limite
                )
        except Exception as exc:
            st.warning(f"No se pudo consultar Gaia; se mostrará el cielo sin marcadores. {exc}")

    # El iframe funciona incluso sin conexión a VizieR: WWT tiene su propio fondo.
    components.html(
        _html_wwt(ra_deg, dec_deg, fov, fondo, fuentes),
        height=428,
        scrolling=False,
    )
    if consultar_gaia:
        st.caption(
            f"{len(fuentes)} fuentes marcadas · búsqueda Gaia de {radio_gaia_arcmin:g}′ "
            "en el centro del campo (muestra inicial)"
        )
    else:
        st.caption("Pulsa Calcular para superponer las estrellas filtradas de Gaia.")
