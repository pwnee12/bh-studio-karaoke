"""
Módulo de separación de audio en voces e instrumental usando Spleeter.
Compatible: Windows, macOS, Linux
"""

import audio_separator
import os
import logging
from typing import Dict

logger = logging.getLogger(__name__)


class Separator:
    """
    Separa el audio en pistas de voces e instrumental usando Spleeter.
    
    Attributes:
        gpu (bool): Habilitar aceleración GPU si está disponible.
        
    Example:
        sep = Separator(gpu=True)
        result = sep.separate("cancion.mp3", "output/")
        print(result["instrumental"])
    """

    def __init__(self, gpu: bool = True):
        """
        Inicializa el separador.
        
        Args:
            gpu (bool): Usar GPU si está disponible. Default: True
        """
        self.gpu = gpu
        logger.info(f"Separator inicializado (GPU: {self.gpu})")

    def separate(self, audio_path: str, output_dir: str) -> Dict[str, str]:
        """
        Separa el audio en componentes vocal e instrumental.
        
        Args:
            audio_path (str): Ruta al archivo de audio (MP3, WAV, etc).
            output_dir (str): Directorio para guardar archivos separados.
            
        Returns:
            dict: {
                "vocals": "ruta/a/vocals.wav",
                "instrumental": "ruta/a/accompaniment.wav"
            }
            
        Raises:
            FileNotFoundError: Si el archivo no existe.
            RuntimeError: Si la separación falla.
            
        Example:
            result = sep.separate("mi_cancion.mp3", "output/")
            instrumental_path = result["instrumental"]
        """
        # Validación
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"❌ Archivo no encontrado: {audio_path}")
        
        os.makedirs(output_dir, exist_ok=True)
        logger.info(f"Separando: {audio_path}")
        logger.info(f"GPU activado: {self.gpu}")
        
        try:
            # Usar Spleeter como backend
            audio_separator.separate(
                audio_path,
                output_dir=output_dir,
                stem_names=["vocals", "accompaniment"],
                backend="spleeter",
                use_gpu=self.gpu
            )
            
            # Verificar archivos generados
            vocals = os.path.join(output_dir, "vocals.wav")
            instrumental = os.path.join(output_dir, "accompaniment.wav")
            
            if not (os.path.exists(vocals) and os.path.exists(instrumental)):
                raise RuntimeError("❌ Archivos no generados durante separación")
            
            logger.info(f"✅ Separación completada exitosamente")
            return {
                "vocals": vocals,
                "instrumental": instrumental
            }
            
        except Exception as e:
            logger.error(f"❌ Error durante separación: {str(e)}")
            raise RuntimeError(f"Separación fallida: {str(e)}")
