"""
Módulo para generación de archivos .lrc (Lyric) sincronizados.
Compatible: Windows, macOS, Linux
"""

import os
import logging
from typing import List, Dict

from .utils import format_timestamp

logger = logging.getLogger(__name__)


class LRCGenerator:
    """
    Generador de archivos .lrc (Lyric) sincronizados para karaokes.
    
    El formato .lrc es compatible con la mayoría de reproductores de música.
    
    Ejemplo de formato .lrc:
        [00:00.50]Hola
        [00:01.20]mundo
        [00:02.00]de
        [00:02.80]la
        [00:03.50]música
        
    Reproducción:
        - Reproductor: Musixmatch, MusicBee, Lyrics, etc.
        - VLC: Instalar extensión de letras
        - Cualquier reproductor moderno soporta .lrc
    """

    @staticmethod
    def generate(words: List[Dict]) -> str:
        """
        Convierte lista de palabras con timestamps en formato LRC.
        
        Args:
            words (list): Lista de dicts [{
                "word": "palabra",
                "start": 0.5,
                "end": 1.2
            }, ...]
            
        Returns:
            str: Contenido en formato .lrc (una línea por palabra con timestamp).
            
        Raises:
            ValueError: Si la lista de palabras está vacía.
            
        Example:
            words = [
                {"word": "Hola", "start": 0.5, "end": 1.0},
                {"word": "mundo", "start": 1.2, "end": 1.8}
            ]
            lrc = LRCGenerator.generate(words)
            print(lrc)
            # Output:
            # [00:00.50]Hola
            # [00:01.20]mundo
        """
        if not words:
            raise ValueError("❌ Lista de palabras vacía")
        
        lrc_lines = []
        
        for idx, w in enumerate(words):
            try:
                ts = format_timestamp(float(w.get("start", 0)))
                word = w.get("word", "").strip()
                
                if word:  # Solo si hay contenido
                    lrc_lines.append(f"[{ts}]{word}")
                    
            except (KeyError, ValueError, TypeError) as e:
                logger.warning(f"Ignorando palabra malformada #{idx}: {w}, error: {e}")
                continue
        
        if not lrc_lines:
            raise ValueError("❌ No se generaron líneas LRC válidas")
        
        lrc_content = "\n".join(lrc_lines)
        logger.info(f"✅ LRC generado ({len(lrc_lines)} líneas)")
        return lrc_content

    @staticmethod
    def save(lrc_text: str, output_path: str) -> None:
        """
        Guarda contenido LRC en archivo.
        
        Args:
            lrc_text (str): Contenido en formato .lrc.
            output_path (str): Ruta del archivo a guardar.
            
        Raises:
            IOError: Si no puede escribir el archivo.
            
        Example:
            LRCGenerator.save(lrc_content, "mi_cancion.lrc")
        """
        try:
            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(lrc_text)
            
            logger.info(f"✅ Archivo .lrc guardado: {output_path}")
            
        except IOError as e:
            logger.error(f"❌ Error guardando .lrc: {str(e)}")
            raise

    @staticmethod
    def load(lrc_path: str) -> str:
        """
        Carga contenido de archivo .lrc.
        
        Args:
            lrc_path (str): Ruta al archivo .lrc.
            
        Returns:
            str: Contenido del archivo.
            
        Raises:
            FileNotFoundError: Si el archivo no existe.
        """
        if not os.path.exists(lrc_path):
            raise FileNotFoundError(f"❌ Archivo .lrc no encontrado: {lrc_path}")
        
        try:
            with open(lrc_path, "r", encoding="utf-8") as f:
                return f.read()
        except IOError as e:
            logger.error(f"Error leyendo .lrc: {e}")
            raise
