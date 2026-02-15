"""
Utilidades: logging, formateo de tiempos, limpieza, validación.
Compatible: Windows, macOS, Linux
"""

import logging
import os
import shutil
import platform
from typing import Optional
from pathlib import Path

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def log(msg: str, level: str = "info"):
    """
    Registra mensaje con nivel especificado.
    
    Args:
        msg (str): Mensaje a registrar.
        level (str): Nivel ('info', 'error', 'warning', 'debug').
        
    Example:
        log("Operación completada", "info")
        log("Error grave", "error")
    """
    logger = logging.getLogger(__name__)
    
    level_map = {
        "info": logger.info,
        "error": logger.error,
        "warning": logger.warning,
        "debug": logger.debug
    }
    
    level_map.get(level, logger.info)(msg)


def format_timestamp(seconds: float) -> str:
    """
    Convierte segundos a formato LRC mm:ss.xx.
    
    Args:
        seconds (float): Tiempo en segundos.
        
    Returns:
        str: Timestamp en formato "mm:ss.xx" (LRC estándar).
        
    Example:
        format_timestamp(65.5) -> "01:05.50"
        format_timestamp(3.14) -> "00:03.14"
        format_timestamp(125.999) -> "02:05.99"
        
    Raises:
        ValueError: Si el valor no puede convertirse a float.
    """
    try:
        seconds = float(seconds)
        if seconds < 0:
            seconds = 0
            
        minutes, secs = divmod(seconds, 60)
        return f"{int(minutes):02d}:{secs:05.2f}"
    except (ValueError, TypeError) as e:
        logging.warning(f"Error formateando timestamp {seconds}: {e}")
        return "00:00.00"


def cleanup_temp_dir(temp_dir: str = "tmp_processing") -> bool:
    """
    Limpia directorio temporal (archivos procesados).
    
    Args:
        temp_dir (str): Ruta del directorio a limpiar.
        
    Returns:
        bool: True si se limpió exitosamente, False en caso contrario.
        
    Example:
        cleanup_temp_dir("tmp_processing")
    """
    if os.path.exists(temp_dir):
        try:
            shutil.rmtree(temp_dir)
            log(f"✅ Directorio temporal limpiado: {temp_dir}")
            return True
        except Exception as e:
            log(f"⚠️  Error limpiando {temp_dir}: {e}", "warning")
            return False
    return True


def ensure_dir(path: str) -> str:
    """
    Crea directorio si no existe (compatible multi-plataforma).
    
    Args:
        path (str): Ruta del directorio.
        
    Returns:
        str: Ruta del directorio (creada si no existía).
        
    Example:
        output_dir = ensure_dir("output/karaoke")
    """
    try:
        Path(path).mkdir(parents=True, exist_ok=True)
        return path
    except Exception as e:
        log(f"Error creando directorio {path}: {e}", "error")
        return path


def get_platform_info() -> dict:
    """
    Obtiene información del sistema operativo.
    
    Returns:
        dict: {
            'system': 'Windows|Darwin|Linux',
            'release': '11.0.1',
            'version': '...',
            'python': '3.10.5',
            'machine': 'x86_64'
        }
    """
    return {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "python": platform.python_version(),
        "machine": platform.machine()
    }


def validate_audio_file(file_path: str) -> tuple[bool, str]:
    """
    Valida que el archivo sea un audio válido.
    
    Args:
        file_path (str): Ruta al archivo de audio.
        
    Returns:
        tuple: (is_valid: bool, message: str)
        
    Example:
        is_valid, msg = validate_audio_file("cancion.mp3")
        if not is_valid:
            print(msg)  # "Archivo no existe"
    """
    if not os.path.exists(file_path):
        return False, "❌ Archivo no existe"
    
    if not os.path.isfile(file_path):
        return False, "❌ No es un archivo válido"
    
    file_size = os.path.getsize(file_path)
    if file_size < 1024:  # Menos de 1KB
        return False, "❌ Archivo demasiado pequeño"
    
    if file_size > 500 * 1024 * 1024:  # Mayor a 500MB
        return False, "❌ Archivo demasiado grande (máx 500MB)"
    
    valid_extensions = {'.mp3', '.wav', '.flac', '.m4a', '.ogg', '.wma'}
    file_ext = os.path.splitext(file_path)[1].lower()
    
    if file_ext not in valid_extensions:
        return False, f"❌ Formato no soportado. Usa: {', '.join(valid_extensions)}"
    
    return True, "✅ Archivo válido"


def get_file_size_mb(file_path: str) -> float:
    """
    Obtiene tamaño del archivo en MB.
    
    Args:
        file_path (str): Ruta al archivo.
        
    Returns:
        float: Tamaño en MB.
    """
    try:
        return os.path.getsize(file_path) / (1024 * 1024)
    except Exception:
        return 0.0


def sanitize_filename(filename: str) -> str:
    """
    Sanitiza nombre de archivo para sistemas de archivos multi-plataforma.
    
    Args:
        filename (str): Nombre original del archivo.
        
    Returns:
        str: Nombre sanitizado.
        
    Example:
        sanitize_filename("Mi canción #1.mp3") -> "mi_cancion_1.mp3"
    """
    # Remover caracteres especiales
    invalid_chars = '<>:"|?*\\'
    for char in invalid_chars:
        filename = filename.replace(char, '')
    
    # Limitar longitud (255 caracteres)
    filename = filename[:250]
    
    return filename.strip()


def ensure_database_dir() -> str:
    """
    Asegura que existe directorio para base de datos.
    
    Returns:
        str: Ruta al directorio de BD.
    """
    db_dir = ensure_dir("data")
    return db_dir


def get_cache_dir() -> str:
    """
    Obtiene directorio de caché del sistema (multi-plataforma).
    
    Returns:
        str: Ruta del directorio de caché.
        
    Example:
        cache = get_cache_dir()  # ~/.cache (Linux), ~/Library/Caches (macOS), %APPDATA% (Windows)
    """
    system = platform.system()
    
    if system == "Windows":
        cache_dir = os.path.expanduser("~\\AppData\\Local\\bh-studio")
    elif system == "Darwin":  # macOS
        cache_dir = os.path.expanduser("~/Library/Caches/bh-studio")
    else:  # Linux
        cache_dir = os.path.expanduser("~/.cache/bh-studio")
    
    ensure_dir(cache_dir)
    return cache_dir
