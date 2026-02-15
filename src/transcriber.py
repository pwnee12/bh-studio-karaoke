"""
Módulo de transcripción de audio a texto con timestamps usando Whisper.
Compatible: Windows, macOS, Linux
Totalmente OFFLINE después de descargar el modelo
"""

import whisper
import logging
from typing import List, Dict
import warnings

logger = logging.getLogger(__name__)
warnings.filterwarnings("ignore")


class Transcriber:
    """
    Transcribe audio a texto usando OpenAI Whisper.
    Captura timestamps palabra por palabra para sincronización precisa.
    100% OFFLINE después de descargar el modelo inicial.
    
    Attributes:
        model: Modelo Whisper cargado en memoria.
        model_name (str): Nombre del modelo usado.
        
    Modelos disponibles (tamaño y velocidad):
        - tiny: 39M, muy rápido (~10s por minuto) ⚡⚡⚡
        - base: 140M, rápido (~30s por minuto) ⚡⚡
        - small: 244M, normal (~1 min por minuto) ⚡
        - medium: 769M, preciso (~3-4 min por minuto)
        - large: 2.9G, muy preciso (~5-10 min por minuto)
    """

    def __init__(self, model_name: str = "base"):
        """
        Inicializa el transcriptor.
        
        Args:
            model_name (str): Modelo a usar (tiny, base, small, medium, large).
                Recomendado: "base" (buen balance)
                
        Example:
            transcriber = Transcriber(model_name="base")
        """
        logger.info(f"Cargando modelo Whisper: {model_name}")
        logger.info("(Primera vez descarga ~300-700MB, después offline)")
        
        try:
            self.model = whisper.load_model(model_name)
            self.model_name = model_name
            logger.info(f"✅ Modelo {model_name} cargado exitosamente")
        except Exception as e:
            logger.error(f"Error cargando modelo Whisper: {e}")
            raise

    def transcribe(self, audio_path: str, language: str = "es") -> List[Dict]:
        """
        Transcribe el audio a texto con timestamps precisos por palabra.
        
        Args:
            audio_path (str): Ruta al archivo de audio (voces).
            language (str): Código de idioma ISO-639-1 (es, en, fr, de, etc).
                Default: "es" (español)
            
        Returns:
            list: Lista de dicts [{
                "word": "palabra",
                "start": 0.5,    # tiempo en segundos
                "end": 1.2
            }, ...]
            
        Raises:
            FileNotFoundError: Si el archivo no existe.
            RuntimeError: Si la transcripción falla.
            
        Example:
            words = transcriber.transcribe("voces.wav", language="es")
            for w in words:
                print(f"{w['word']} ({w['start']:.2f}s - {w['end']:.2f}s)")
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"❌ Archivo no encontrado: {audio_path}")
        
        logger.info(f"Transcribiendo: {audio_path}")
        logger.info(f"Idioma: {language}")
        
        try:
            # Transcribir con timestamps por palabra
            result = self.model.transcribe(
                audio_path,
                word_timestamps=True,
                language=language
            )
            
            # Extraer palabras con timestamps
            words = []
            for segment in result.get("segments", []):
                for w in segment.get("words", []):
                    word_text = w.get("word", "").strip()
                    if word_text:  # Ignorar espacios vacíos
                        words.append({
                            "word": word_text,
                            "start": float(w.get("start", 0)),
                            "end": float(w.get("end", 0))
                        })
            
            logger.info(f"✅ Transcripción completada ({len(words)} palabras)")
            return words
            
        except Exception as e:
            logger.error(f"❌ Error durante transcripción: {str(e)}")
            raise RuntimeError(f"Transcripción fallida: {str(e)}")


import os  # Importación necesaria para os.path.exists
