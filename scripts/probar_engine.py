from datetime import datetime, timezone

from simcampo.engine import ejecutar_simulacion


def probar_caso(etiqueta: str, entradas: dict, pos_inicial: tuple[float, float]) -> dict:
    print(f"\n=== {etiqueta} ===")
    res = ejecutar_simulacion(entradas, posicion_actual=pos_inicial)

    print(f"Visible:       {res['visible']}")
    print(f"Estado:        {res['titulo_alerta']} (bloqueado={res['bloqueado']}, sonido={res['alert_sound']})")
    print(f"Motivos:       {res['mensaje_alerta']}")
    print(f"Altitud:       {res['altitud_deg']:.2f}°")
    print(f"Azimut:        {res['azimut_deg']:.2f}°")
    print(f"Ángulo H:      {res['angulo_horario_h']:+.2f} h")
    print(f"Altitud Sol:   {res['sol_altitud_deg']:.2f}°")
    print(f"Duración giro: {res['tiempo_giro_s']} s ({len(res['trayectoria'])} puntos)")
    print(f"Puntos noche:  {len(res['curva_noche'])}")
    return res


def main() -> None:
    base = {
        "lat": 8.79,
        "lon": -70.87,
        "altura": 3600,
        "dt_utc": datetime(2026, 11, 15, 4, 0, tzinfo=timezone.utc),
        "ra_texto": "05h 35m 17s",
        "dec_texto": "-05° 23' 28\"",
        "radio_campo": 1.0,
        "mag_limite": 13.0,
    }

    res_1 = probar_caso("M42 de noche", base, (0.0, 90.0))

    pos_sig = (res_1["azimut_deg"], res_1["altitud_deg"]) if not res_1["bloqueado"] else (0.0, 90.0)
    probar_caso(
        "M42 de día (alerta solar)",
        {**base, "dt_utc": datetime(2026, 11, 15, 16, 0, tzinfo=timezone.utc)},
        pos_sig,
    )

    probar_caso(
        "Objeto bajo horizonte",
        {**base, "ra_texto": "18h 00m 00s", "dec_texto": "-30° 00' 00\""},
        pos_sig,
    )


if __name__ == "__main__":
    main()
