# AstroloG

Simulador web de planificación de observaciones astronómicas para el CIDATA.

---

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

---

## 🧩 Configuración automática en Visual Studio Code

El repositorio incluye la carpeta `.vscode/` preconfigurada para que **cualquier miembro del equipo que clone el repositorio tenga todo listo de inmediato**:

### 1. Extensiones del proyecto

Al abrir la carpeta en VS Code, el editor te recomendará instalar las extensiones del proyecto (o puedes verlas en la pestaña de Extensiones buscando `@recommended`):

- **Basedpyright** (`detachhead.basedpyright`): Type checking estático avanzado, autocompletado y análisis semántico (reemplaza a Pylance).
- **Ruff** (`charliermarsh.ruff`): Linter de código ultrarrápido y formateador al guardar (PEP 8, orden de imports).
- **Python Debugger** (`ms-python.debugpy`): Depurador oficial para puntos de interrupción.
- **Python** (`ms-python.python`): Soporte base para Python en el editor.

### 2. Detección automática del entorno e intérprete

`.vscode/settings.json` viene preconfigurado con:
- Intérprete predeterminado apuntando a `${workspaceFolder}/.venv/Scripts/python.exe`.
- `python.languageServer` configurado en `"None"` para ceder el control total a **Basedpyright** sin conflictos con Pylance.
- Resolución de rutas de `src/` en Basedpyright para evitar falsos errores de importación de `simcampo`.
- Formateo automático de código y ordenamiento de imports al guardar con **Ruff**.
- Descubrimiento de pruebas de **pytest** en el panel de pruebas.

Si necesitas seleccionar el intérprete manualmente:
1. `Ctrl + Shift + P` $\rightarrow$ **`Python: Select Interpreter`**.
2. Selecciona la opción que apunta a `.\.venv\Scripts\python.exe` (`('.venv': uv)`).

### 3. Debugger listo para usar

El archivo `.vscode/launch.json` incluye dos perfiles de depuración:
- **Python: Archivo actual**: Abre cualquier script (por ejemplo en `scripts/` o `src/`), coloca un breakpoint en el margen izquierdo y presiona **`F5`**.
- **Python: Pytest (Depurar pruebas)**: Permite depurar la suite de pruebas paso a paso con inspección de variables.

### 4. Explorador de pruebas visual (Test Explorer)

Haz clic en el icono del **matraz de laboratorio** en la barra lateral izquierda de VS Code para correr o depurar individualmente cada test de `pytest` con un clic.

---

## ⚡ Comandos frecuentes desde la terminal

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
uv run ruff check          # Inspeccionar errores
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

## 🔌 (Opcional) Activar el entorno virtual manualmente en Windows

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
