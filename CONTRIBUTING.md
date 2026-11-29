# ¿Cómo ejecutar el proyecto en local?

A continuación, una breve introducción a `uv` y cómo 

## 🚀 ¿Qué es `uv`?

[`uv`](https://docs.astral.sh/uv/) es un gestor de paquetes y proyectos de Python de nueva generación desarrollado en **Rust** por [Astral](https://astral.sh/) (los creadores de Ruff).

### ¿Por qué usar `uv`?
- **Extremadamente rápido:** Es entre 10 y 100 veces más rápido que `pip`, `pip-tools` y `poetry`.
- **Todo en uno:** Reemplaza y unifica `pip`, `virtualenv`, `pip-tools`, `poetry` y `pyenv` en una sola herramienta.
- **Gestión automática de Python:** Si no tienes instalada la versión de Python que requiere el proyecto (ej. Python 3.11+), `uv` la descarga e instala de forma transparente sin configuraciones manuales.
- **Bloqueo determinista (`uv.lock`):** Garantiza que todos los desarrolladores del equipo tengan exactamente las mismas versiones de librerías instaladas en cualquier sistema operativo.

---

## 💻 Instalación de `uv` en Windows

Puedes instalar `uv` en Windows utilizando cualquiera de los siguientes métodos:

### Método 1: PowerShell (Recomendado oficial)

Abre **PowerShell** (no requiere permisos de administrador) y ejecuta:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

> **Nota:** Después de instalarlo, reinicia la terminal de PowerShell o VS Code para que se actualice la variable de entorno `PATH`.

### Método 2: Con administradores de paquetes de Windows

Si utilizas algún gestor de paquetes, puedes instalarlo con un solo comando:

- **Windows Package Manager (winget):**
  ```powershell
  winget install --id=astral-sh.uv -e
  ```

- **Scoop:**
  ```powershell
  scoop install uv
  ```

- **Chocolatey:**
  ```powershell
  choco install uv
  ```

### Método 3: Con `pip` (si ya tienes Python instalado)

```powershell
pip install uv
```

### Verificar la instalación

Para comprobar que `uv` se instaló correctamente:

```powershell
uv --version
```

---

## 🛠️ Cómo iniciar el proyecto en Windows

### 1. Clonar el repositorio
```powershell
git clone https://github.com/GenesisRamiirez/AstroloG.git
cd AstroloG
```

### 2. Sincronizar el entorno y dependencias
Crea el entorno virtual `.venv` e instala automáticamente todas las dependencias (incluyendo herramientas de desarrollo como `basedpyright`, `ruff`, `pytest` y `skyfield`):

```powershell
uv sync
```

> `uv` descargará e instalará automáticamente la versión de Python requerida si no está en tu equipo.

### 3. Ejecutar la aplicación de Streamlit

---

## 🔌 (Opcional) Activar el entorno virtual manualmente en Windows

En caso de que hayas tenido problemas instalando uv, puedes simplemente 

### En PowerShell:
```powershell
.\.venv\Scripts\Activate.ps1
```

> Si PowerShell bloquea la ejecución del script por políticas de seguridad, ejecuta antes:
> ```powershell
> Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
> .\.venv\Scripts\Activate.ps1
> ```

### En CMD (Símbolo del sistema):
```cmd
.\.venv\Scripts\activate.bat
```

Para salir del entorno:
```powershell
deactivate
```

---

## 📋 Resumen de comandos de `uv`

| Acción | Comando |
| :--- | :--- |
| **Instalar / Sincronizar todo el proyecto** | `uv sync` |
| **Agregar una nueva librería** | `uv add <paquete>` |
| **Agregar dependencia de desarrollo** | `uv add --dev <paquete>` |
| **Eliminar una librería** | `uv remove <paquete>` |
| **Actualizar dependencias y lockfile** | `uv lock --upgrade` seguido de `uv sync` |
| **Ejecutar cualquier comando en el entorno** | `uv run <comando>` |

---

## 💻 Comandos frecuentes desde la terminal

Puedes ejecutar comandos directamente dentro del entorno sin activarlo manualmente gracias a `uv run`:

### Correr pruebas unitarias:
```powershell
uv run pytest
```

### Ejecutar verificación de tipos con Basedpyright:
```powershell
uv run basedpyright
```

### Ejecutar linter y formateo con Ruff:
```powershell
uv run ruff check --fix    # Inspeccionar y corregir errores
uv run ruff format         # Formatear archivos
```

### Ejecutar scripts del proyecto:
```powershell
uv run python scripts/prueba_astro.py
uv run python scripts/prueba_models.py
uv run python scripts/prueba_trajectory.py
uv run python scripts/informe_validacion.py
```

---

# Editores de Código

## 🧩 Visual Studio Code: Ejecución desde la GUI y Tasks

El repositorio incluye la carpeta `.vscode/` preconfigurada para que **todo funcione visualmente desde la interfaz gráfica sin configurar nada adicional**:

### 1. Ejecución directa desde la GUI (Out of the box)
- **Botón "Play" (▶) en cualquier archivo:** En la esquina superior derecha de cualquier script `.py`, haz clic en el botón de reproducción ▶ (*Run Python File*). Al tener configurado `python.defaultInterpreterPath`, VS Code ejecutará automáticamente el script usando el Python del entorno `.venv` de `uv`.
- **Explorador de pruebas (Test Explorer):** En la barra lateral izquierda, haz clic en el icono del **matraz de laboratorio** (**Testing**). Detectará automáticamente todas las pruebas de `pytest`. Puedes ejecutar o depurar cada test individualmente con los botones de Play o Debug junto al nombre del test.
- **Depurador visual (F5):** Abre cualquier script, pon un punto de interrupción (clic al lado del número de línea para marcar un punto rojo) y presiona **`F5`** (o ve al panel lateral de *Run and Debug*). Podrás avanzar paso a paso (`F10`/`F11`) e inspeccionar variables.

### 2. Tareas de VS Code (`.vscode/tasks.json`)
También se configuraron tareas integradas en VS Code para quienes prefieran atajos de teclado:
- Presiona **`Ctrl + Shift + P`** $\rightarrow$ **`Tasks: Run Task`** (o presiona **`Ctrl + Shift + B`** para la tarea de compilación/verificación).
- Tareas disponibles:
  - `Python: Run current file`
  - `Pytest: Run all tests`
  - `Typecheck: Basedpyright`
  - `Ruff: Check and Fix`
  - `Ruff: Format code`
  - `uv: Sync dependencies`

### 3. Extensiones recomendadas
Al abrir el proyecto, VS Code sugerirá instalar:
- **Basedpyright** (`detachhead.basedpyright`)
- **Ruff** (`charliermarsh.ruff`)
- **Python Debugger** (`ms-python.debugpy`)
- **Python** (`ms-python.python`)

---

## ⚡ Zed Editor: Tareas y Ejecución (`.zed/tasks.json`)

El repositorio incluye soporte nativo y tareas para **Zed Editor**:

### 1. Ejecutar tareas en Zed
Presiona **`Ctrl + Alt + T`** (o abre la paleta de comandos con `Ctrl + Shift + P` y escribe **`task: spawn`**):
Aparecerá el menú de tareas configuradas en `.zed/tasks.json`:

- **`Python: Run current file`**: Ejecuta el archivo actualmente abierto en el editor usando `uv run python $ZED_FILE`.
- **`Pytest: Run all tests`**: Corre la suite de pruebas unitarias (`uv run pytest`).
- **`Typecheck: Basedpyright`**: Corre la verificación de tipos con Basedpyright.
- **`Ruff: Check and Fix`**: Revisa y corrige automáticamente errores de estilo con Ruff.
- **`Ruff: Format code`**: Formatea el código del proyecto.
- **`uv: Sync dependencies`**: Sincroniza el entorno `.venv`.
- **`AstroloG: Run demo script`**: Ejecuta directamente el script de demostración `scripts/prueba_astro.py`.

### 2. Detección automática de dependencias en Zed
Gracias a los archivos `.zed/settings.json` y `pyrightconfig.json`:
- Basedpyright detecta automáticamente las dependencias instaladas en `.venv`.
- Si necesitas verificar el intérprete, en la barra inferior derecha de Zed haz clic sobre la versión de Python y selecciona el binario de `.venv` (`.venv/Scripts/python.exe`).
