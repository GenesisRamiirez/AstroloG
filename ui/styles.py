import streamlit as st
import streamlit.components.v1 as components


def aplicar_estilos():
    """Inyecta el CSS para tarjetas, píldoras de estado y banners de alerta."""
    st.markdown("""
    <style>
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #111a2c;
            border: 1px solid #22304a;
            border-radius: 12px;
            padding: 12px;
        }
        .pill-ok {
            display: inline-block;
            background-color: rgba(34, 197, 94, 0.15);
            color: #4ade80;
            border: 1px solid rgba(74, 222, 128, 0.4);
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
        }
        .pill-error {
            display: inline-block;
            background-color: rgba(239, 68, 68, 0.15);
            color: #f87171;
            border: 1px solid rgba(248, 113, 113, 0.4);
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
        }
        .alert-amber {
            background-color: rgba(245, 158, 11, 0.12);
            border: 1px solid rgba(245, 158, 11, 0.5);
            border-radius: 10px;
            padding: 14px 18px;
            margin: 12px 0;
        }
        .alert-red {
            background-color: rgba(239, 68, 68, 0.12);
            border: 1px solid rgba(239, 68, 68, 0.55);
            border-radius: 10px;
            padding: 14px 18px;
            margin: 12px 0;
        }
    </style>
    """, unsafe_allow_html=True)


def reproducir_alerta_sonora(nivel: str = "advertencia"):
    """
    Emite pitidos según la gravedad:
    - 'advertencia': 1 pitido medio (cerca del límite de ángulo horario).
    - 'peligro': 2 pitidos agudos (bajo el horizonte o límite superado).
    """
    if nivel == "peligro":
        frecuencia = 980
        pitidos_js = """
            tocar(0, 0.2);
            tocar(0.28, 0.25);
        """
    else:
        frecuencia = 660
        pitidos_js = "tocar(0, 0.25);"

    audio_js = f"""
    <script>
        try {{
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            function tocar(inicio, duracion) {{
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = 'triangle';
                osc.frequency.setValueAtTime({frecuencia}, ctx.currentTime + inicio);
                gain.gain.setValueAtTime(0.15, ctx.currentTime + inicio);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start(ctx.currentTime + inicio);
                osc.stop(ctx.currentTime + inicio + duracion);
            }}
            {pitidos_js}
        }} catch (e) {{}}
    </script>
    """
    components.html(audio_js, height=0)