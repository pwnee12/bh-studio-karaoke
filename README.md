# 🎤 BH studio Karaoke - Versión Offline

**Generador automático de karaokes con IA 100% OFFLINE.**
- ✨ Funciona **sin Internet** (excepto primera descarga de modelos)
- 🖥️ Compatible: **Windows 11, macOS, Linux**
- 🤖 Análisis de sentimiento local con `transformers`
- 🎵 Letra sincronizada en tiempo real
- 📚 Histórico persistente
- 🎨 Tema oscuro/claro
- ⚡ Control de velocidad

**Un regalo especial para quien amas** 💍

---

## 📋 Requisitos Previos

### Windows 11
- **Python 3.10+** → Descargar desde [python.org](https://www.python.org/downloads/windows/)
  - ☑️ Marcar "Add Python to PATH" durante instalación
- **FFmpeg** → Descargar [ffmpeg.org](https://ffmpeg.org/download.html) o:
  ```powershell
  # Con Chocolatey (si tienes)
  choco install ffmpeg -y
  # O con Windows Package Manager (Windows 11+)
  winget install ffmpeg
  ```
- **Git** → [git-scm.com](https://git-scm.com/download/win)

**Verificar instalación:**
```powershell
python --version
ffmpeg -version
git --version
```

### macOS
- **Python 3.10+** → `brew install python@3.11`
- **FFmpeg** → `brew install ffmpeg`
- **Git** → `brew install git` (o descargar de [git-scm.com](https://git-scm.com/))

**Verificar:**
```bash
python3 --version
ffmpeg -version
git --version
```

### Linux (Kali/Debian/Ubuntu)
```bash
# Instalar herramientas
sudo apt update
sudo apt install -y python3.10 python3.10-venv python3.10-dev ffmpeg git build-essential

# Verificar
python3 --version
ffmpeg -version
git --version
```

---

## 🚀 Instalación

### **Opción 1: Instalación Manual (Recomendado para desarrollo)**

#### Windows 11
```powershell
# 1. Clonar repositorio
git clone https://github.com/pwnee12/bh-studio-karaoke.git
cd bh-studio-karaoke

# 2. Crear entorno virtual
python -m venv venv
.\venv\Scripts\activate

# 3. Actualizar pip
python -m pip install --upgrade pip

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Listo para ejecutar
python -m src.app
```

#### macOS / Linux
```bash
# 1. Clonar repositorio
git clone https://github.com/pwnee12/bh-studio-karaoke.git
cd bh-studio-karaoke

# 2. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# 3. Actualizar pip
python3 -m pip install --upgrade pip

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Listo para ejecutar
python3 -m src.app
```

---

### **Opción 2: Script de instalación automática**

#### **Windows** - Crear `install.bat`

```batch name=install.bat
@echo off
REM Script de instalación automática para Windows
REM

echo.
echo ================================
echo BH studio Karaoke - Windows Setup
echo ================================
echo.

REM Verificar Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python no está instalado o no está en PATH
    echo Descarga desde: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Verificar FFmpeg
ffmpeg -version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: FFmpeg no está instalado
    echo Descarga desde: https://ffmpeg.org/download.html
    pause
    exit /b 1
)

echo ✓ Python y FFmpeg detectados

REM Crear entorno virtual
if not exist venv (
    echo Creando entorno virtual...
    python -m venv venv
)

REM Activar entorno
echo Activando entorno virtual...
call venv\Scripts\activate.bat

REM Instalar dependencias
echo Instalando dependencias... (esto puede tardar 5-10 minutos)
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ================================
echo ✓ Instalación completada!
echo ================================
echo.
echo Para ejecutar la app:
echo   1. Abre PowerShell
echo   2. Ve a esta carpeta
echo   3. Ejecuta: .\venv\Scripts\activate
echo   4. Ejecuta: python -m src.app
echo.
pause
```

#### **macOS/Linux** - Crear `install.sh`

```bash name=install.sh
#!/bin/bash
# Script de instalación automática para macOS/Linux

echo ""
echo "================================"
echo "BH studio Karaoke - Setup"
echo "================================"
echo ""

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "Error: Python3 no está instalado"
    echo "Instala con: brew install python3 (macOS) o sudo apt install python3 (Linux)"
    exit 1
fi

# Verificar FFmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo "Error: FFmpeg no está instalado"
    echo "Instala con: brew install ffmpeg (macOS) o sudo apt install ffmpeg (Linux)"
    exit 1
fi

echo "✓ Python y FFmpeg detectados"

# Crear entorno virtual
if [ ! -d "venv" ]; then
    echo "Creando entorno virtual..."
    python3 -m venv venv
fi

# Activar entorno
echo "Activando entorno virtual..."
source venv/bin/activate

# Instalar dependencias
echo "Instalando dependencias... (esto puede tardar 5-10 minutos)"
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "================================"
echo "✓ Instalación completada!"
echo "================================"
echo ""
echo "Para ejecutar la app:"
echo "  1. Abre terminal"
echo "  2. Ve a esta carpeta"
echo "  3. Ejecuta: source venv/bin/activate"
echo "  4. Ejecuta: python3 -m src.app"
echo ""
```

**Hacer ejecutable en macOS/Linux:**
```bash
chmod +x install.sh
./install.sh
```

---

## 🎯 Uso Rápido

### Windows
```powershell
# Primera vez
.\install.bat

# Después (solo ejecutar app)
.\venv\Scripts\activate
python -m src.app
```

### macOS/Linux
```bash
# Primera vez
bash install.sh

# Después (solo ejecutar app)
source venv/bin/activate
python3 -m src.app
```

### Acceso Web
Abre en navegador: **http://127.0.0.1:7860**

---

## 🔧 Características Offline

✅ **Separación de voces** - Spleeter (local)
✅ **Transcripción** - Whisper (local, descarga modelos)
✅ **Análisis de sentimiento** - Transformers (local, sin API)
✅ **Sincronización** - 100% local
✅ **Histórico** - SQLite local
✅ **Sin dependencia de API** - Funciona completamente offline

**Primera ejecución:** Descarga automáticamente modelos (~2-3 GB)
**Ejecuciones posteriores:** Completamente offline

---

## 📊 Requisitos Sistema

| Componente | Mínimo | Recomendado |
|-----------|--------|-------------|
| RAM | 4 GB | 8 GB |
| Almacenamiento | 5 GB | 10+ GB |
| Procesador | CPU moderna | CPU multi-core |
| GPU | Opcional | NVIDIA (CUDA) |

**Tiempos de procesamiento (con CPU):**
- Canción 3 min: ~2-5 minutos
- Con GPU: ~30-60 segundos

---

## 🐛 Troubleshooting

### "Python not found"
```powershell
# Windows - reinstala Python y marca "Add to PATH"
# O añade manualmente al PATH:
# C:\Users\TuUsuario\AppData\Local\Programs\Python\Python310\
```

### "FFmpeg not found"
```powershell
# Windows
winget install ffmpeg
# O descarga desde https://ffmpeg.org/download.html

# macOS
brew install ffmpeg

# Linux
sudo apt install ffmpeg
```

### "ModuleNotFoundError"
```bash
# Asegúrate de que el venv está activado
# Windows: .\venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Luego instala dependencias
pip install -r requirements.txt
```

### "Puerto 7860 ocupado"
```python
# En src/app.py, línea final de main():
demo.launch(server_port=7861)  # Cambiar puerto
```

### "Muy lento en CPU"
1. Instala GPU drivers (NVIDIA CUDA)
2. En `src/app.py`:
   ```python
   separator = Separator(gpu=True)  # Activar GPU
   ```

### "Modelo Whisper muy grande"
```python
# En src/transcriber.py, usar modelo más pequeño:
transcriber = Transcriber(model_name="tiny")  # Más rápido, menos preciso
```

---

## 📁 Estructura del Proyecto

```
bh-studio-karaoke/
├── .gitignore
├── requirements.txt         # Dependencias (offline)
├── pyproject.toml          # Metadata
├── README.md               # Este archivo
├── install.bat             # Script Windows
├── install.sh              # Script macOS/Linux
│
├── src/                    # Código principal
│   ├── __init__.py
│   ├── app.py              # Interfaz Gradio
│   ├── separator.py        # Spleeter (separación)
│   ├── transcriber.py      # Whisper (transcripción)
│   ├── lrc_generator.py    # Generación .lrc
│   ├── sentiment.py        # Análisis sentimiento (local)
│   ├── database.py         # SQLite histórico
│   └── utils.py            # Utilidades
│
├── tests/                  # Tests unitarios
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_separator.py
│   ├── test_transcriber.py
│   ├── test_lrc_generator.py
│   └── test_sentiment.py
│
├── docs/                   # Documentación
│   ├── DEPLOYMENT.md       # Guía deployment
│   ├── ARCHITECTURE.md     # Arquitectura técnica
│   └── CONTRIBUTING.md     # Guía contribución
│
└── karaoke_history.db      # BD local (auto-creada)
```

---

## 🚀 Deployment

### Docker (Multi-plataforma)
```bash
docker build -t bh-studio .
docker run -p 7860:7860 bh-studio
```

### Hugging Face Spaces (Gratuito)
1. Crea cuenta en https://huggingface.co
2. Crea nuevo Space → Gradio
3. Conecta tu GitHub
4. ¡Automático!

---

## 📝 Licencia

MIT License - Libre para usar y modificar

---

## 👨‍💻 Autor

Creado por **pwnee12** con ❤️

### Créditos
- **Spleeter** - Separación de voces (Deezer)
- **OpenAI Whisper** - Transcripción
- **Hugging Face Transformers** - Análisis sentimiento
- **Gradio** - UI web

---

**¿Preguntas o sugerencias?** Abre un [issue](https://github.com/pwnee12/bh-studio-karaoke/issues)

**Disfruta tu karaoke** 🎤✨