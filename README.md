# [AstroloG - Simulador Abierto de Campos Estelares](https://astrologsim.streamlit.app/)

[![Demo en vivo](https://img.shields.io/badge/Demo-Streamlit_App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://astrologsim.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Astropy](https://img.shields.io/badge/Astropy-Powered-orange?style=for-the-badge)](https://www.astropy.org/)

> **Antes de mover toneladas de óptica, simula la maniobra.**  
> Desarrollado en el marco del **Reto 11 (CoAfina · Universidad de Los Andes · CIDATA)**.

![Vista general de AstroloG](docs/assets/hero_preview.png)

---

## El problema detrás del simulador

En un observatorio de investigación (como el Observatorio Astronómico Nacional de Llano del Hato, a 3.600 m s. n. m. en Mérida) apuntar un telescopio no consiste solo en ingresar una ascensión recta y una declinación. Cada movimiento involucra límites físicos y operativos estrictos:

1. **Colisión y obstrucción:** Apuntar demasiado cerca del horizonte compromete la estructura de la cúpula, el relieve local y la calidad atmosférica (masa de aire).
2. **Límites de montura:** Superar un ángulo horario de ±4h respecto al meridiano puede forzar los topes mecánicos o exigir un cambio de lado de pilar (*meridian flip*).
3. **Condiciones del cielo:** Iniciar exposiciones fuera de la noche astronómica (cuando el Sol aún no ha descendido por debajo de -18°) arruina el contraste fotométrico y expone sensores sensibles.

**AstroloG** ofrece un entorno interactivo de simulación topocéntrica donde estudiantes, tesistas y operadores pueden planificar una observación, validar enclavamientos de seguridad y reconocer el campo estelar real antes de tocar hardware real.

**Disclaimer** Todos los cálculos y limitaciones estan pensados en condiciones perfectas de cada variable.

👉 **[Probar el simulador en vivo](https://astrologsim.streamlit.app/)**
** Presentación en Youtube: https://youtu.be/TLHPWrl45zQ**

---

## Flujo de trabajo y capacidades

### 1. Cálculo posicional topocéntrico
Convierte coordenadas celestes ecuatoriales (`ICRS / J2000`, RA/Dec) a coordenadas locales horizontales (`Alt/Az`) y ángulo horario aparente (`TETE`), considerando la latitud, longitud, altitud sobre el nivel del mar y marca temporal UTC del observatorio.

### 2. Cinemática de giro y recorrido nocturno
Calcula el perfil de movimiento angular por el camino más corto en azimut (evitando vueltas innecesarias al cruzar el norte 0° / 360°) y compensa la rotación terrestre durante el tiempo que tarda el telescopio en llegar al blanco. Superpone la curva nocturna del objeto en un **domo celeste polar** con zona de exclusión configurable.

### 3. Enclavamientos de seguridad con alertas visuales y sonoras
Evalúa cada apuntamiento antes de autorizar el desplazamiento:
- **Horizonte mínimo (`PELIGRO` / Bloqueo):** Impide maniobras por debajo del umbral operativo configurable (por defecto 20°) o bajo el horizonte matemático.
- **Ángulo horario (`PELIGRO` / Bloqueo):** Bloquea apuntamientos con |H| > 4.0h para proteger la montura.
- **Crepúsculo / Luz solar (`ADVERTENCIA`):** Advierte cuando la altitud del Sol supera -18° (ausencia de noche astronómica completa).

![Alertas de seguridad y trayectoria en el domo](docs/assets/alerta_seguridad.png)

### 4. Inspección de campo estelar (Ocular / CCD)
Consulta catálogos abiertos (**Gaia DR3** vía CDS VizieR, con caché y respaldo local automático para operación offline) y proyecta el campo de visión (`FOV`) centrado en el objetivo. Incluye un selector para alternar entre:
- **Vista esquemática:** Carta limpia de identificación astrométrica.
- **Vista realista:** Escala de brillo proporcional al flujo relativo y coloración estelar derivada del índice fotométrico `BP - RP`.

![Comparación del campo estelar](docs/assets/campo_comparacion.png)

---

## Arquitectura modular

```
AstroloG/
├── app.py                      # Punto de entrada de la aplicación Streamlit
├── src/simcampo/
│   ├── models.py               # Modelos de datos validados con Pydantic y SkyCoord
│   ├── astro.py                # Transformaciones astronómicas y cálculo de efemérides
│   ├── safety.py               # Reglas de seguridad operativa y estados de alarma
│   ├── trajectory.py           # Cinemática, camino más corto y curvas nocturnas
│   ├── catalog.py              # Extracción y filtrado de fuentes fotométricas/astrométricas
│   ├── plots.py                # Visualizaciones interactivas en Plotly (Domo y FOV)
│   ├── engine.py               # Orquestación de estados y validación integrada
│   ├── referencia.py           # Validación cruzada contra Skyfield
│   └── widgets.py              # Contenedores de control e interactividad
└── ui/
    ├── landing.py              # Interfaz de bienvenida y contexto
    ├── sidebar.py              # Configuración de instrumentos y coordenadas
    ├── components.py           # Paneles de monitoreo y componentes de feedback
    └── styles.py               # Estilos e inyección de audio para alarmas
```

---

## Requisitos e instalación

El proyecto requiere Python 3.11+.

```bash
# Clonar el repositorio
git clone https://github.com/GenesisRamiirez/AstroloG
cd AstroloG

# Crear entorno virtual e instalar dependencias
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows
pip install -r requirements.txt
pip install -e .
```

---

## Ejecución

Para iniciar el simulador interactivo:

```bash
streamlit run app.py
```

---

## Validación astronómica

El simulador valida sus cálculos de posición y cinemática contra el motor efemérico de `skyfield` y catálogos estelares abiertos (Gaia DR3 vía Astroquery/VizieR), contrastando la consistencia de coordenadas frente a estándares observacionales como Stellarium.

Los scripts de prueba y validación se ejecutan con:

```bash
pytest
```

---

## Licencia

Distribuido bajo licencia libre para fines académicos, de investigación y formación astronómica.
