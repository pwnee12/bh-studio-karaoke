"""
Análisis de sentimiento y emociones 100% LOCAL sin dependencia de API.
Usa transformers (Hugging Face) para análisis offline.
"""

import logging
from typing import Dict, List
import warnings

logger = logging.getLogger(__name__)
warnings.filterwarnings("ignore")

try:
    from transformers import pipeline
except ImportError:
    logger.error("transformers no instalado. Instala: pip install transformers")
    pipeline = None


class SentimentAnalyzer:
    """
    Analizador de sentimiento y emociones 100% offline.
    
    Modelos disponibles (descarga automáticamente en primera ejecución):
    - distilbert-base-uncased-finetuned-sst-2-english: Sentimiento
    - j-hartmann/emotion-english-distilroberta-base: Emociones
    """

    def __init__(self, use_gpu: bool = False):
        """
        Inicializa analizador de sentimiento.
        
        Args:
            use_gpu (bool): Usar GPU si está disponible.
        """
        self.use_gpu = use_gpu
        self.sentiment_pipeline = None
        self.emotion_pipeline = None
        self._init_models()

    def _init_models(self):
        """Inicializa modelos transformers locales."""
        if not pipeline:
            logger.warning("Transformers no disponible. Análisis deshabilitado.")
            return

        try:
            logger.info("Cargando modelo de sentimiento (primera vez descarga ~350MB)...")
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english",
                device=0 if self.use_gpu else -1
            )
            logger.info("✅ Modelo sentimiento cargado")
        except Exception as e:
            logger.warning(f"Error cargando sentimiento: {e}")

        try:
            logger.info("Cargando modelo de emociones (primera vez descarga ~350MB)...")
            self.emotion_pipeline = pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                device=0 if self.use_gpu else -1,
                top_k=None  # Devolver todas las emociones
            )
            logger.info("✅ Modelo emociones cargado")
        except Exception as e:
            logger.warning(f"Error cargando emociones: {e}")

    def analyze_lyrics(self, lyrics_text: str, song_title: str = "Canción") -> Dict:
        """
        Analiza la letra completa para extraer sentimiento y emociones.
        
        Args:
            lyrics_text (str): Texto completo de la letra.
            song_title (str): Título de la canción.
            
        Returns:
            dict: {
                'sentiment': 'POSITIVE|NEGATIVE',
                'confidence_sentiment': 0.0-1.0,
                'emotions': {'joy': 0.8, 'sadness': 0.1, ...},
                'intensity': 0.0-1.0,
                'analysis_summary': 'Resumen'
            }
        """
        if not self.sentiment_pipeline:
            return self._mock_analysis()

        result = {
            "sentiment": "NEUTRAL",
            "confidence_sentiment": 0.5,
            "emotions": {},
            "intensity": 0.5,
            "analysis_summary": "Análisis completado"
        }

        # Analizar sentimiento
        try:
            # Truncar si texto es muy largo
            text_to_analyze = lyrics_text[:512] if len(lyrics_text) > 512 else lyrics_text
            
            sentiment_result = self.sentiment_pipeline(text_to_analyze)
            if sentiment_result:
                result["sentiment"] = sentiment_result[0]["label"]
                result["confidence_sentiment"] = sentiment_result[0]["score"]
                logger.info(f"Sentimiento: {result['sentiment']} ({result['confidence_sentiment']:.0%})")
        except Exception as e:
            logger.warning(f"Error analizando sentimiento: {e}")

        # Analizar emociones
        try:
            emotion_result = self.emotion_pipeline(text_to_analyze, top_k=None)
            if emotion_result:
                # emotion_result es lista de dicts: [{"label": "joy", "score": 0.8}, ...]
                for item in emotion_result[0]:  # Primer resultado
                    emotion = item.get("label", "").lower()
                    score = item.get("score", 0)
                    if emotion:
                        result["emotions"][emotion] = round(score, 3)
                
                # Calcular intensidad (máxima confianza de emociones)
                if result["emotions"]:
                    result["intensity"] = max(result["emotions"].values())
                
                logger.info(f"Emociones detectadas: {result['emotions']}")
        except Exception as e:
            logger.warning(f"Error analizando emociones: {e}")

        # Generar resumen
        top_emotion = max(result["emotions"], key=result["emotions"].get) if result["emotions"] else "neutral"
        result["analysis_summary"] = f"Canción con sentimiento {result['sentiment'].lower()} dominado por '{top_emotion}'."

        return result

    def analyze_sections(self, words: List[Dict], section_duration: float = 15.0) -> List[Dict]:
        """
        Analiza emociones por secciones de la canción.
        
        Args:
            words (list): Lista de palabras con timestamps.
            section_duration (float): Duración de cada sección en segundos.
            
        Returns:
            list: [{
                'section': 'Sección 1',
                'time_range': '0:00-0:15',
                'emotion': 'joy',
                'intensity': 0.8
            }, ...]
        """
        if not self.emotion_pipeline or len(words) < 5:
            return []

        # Agrupar palabras por secciones
        sections = []
        current_section = []
        current_time = 0

        for word in words:
            if word["start"] >= current_time + section_duration:
                if current_section:
                    sections.append(current_section)
                current_section = [word]
                current_time = word["start"]
            else:
                current_section.append(word)

        if current_section:
            sections.append(current_section)

        # Analizar cada sección
        section_analyses = []
        for idx, section in enumerate(sections, 1):
            section_text = " ".join([w["word"] for w in section])
            start_time = section[0]["start"]
            end_time = section[-1]["end"]

            try:
                emotion_result = self.emotion_pipeline(section_text[:512], top_k=1)
                if emotion_result and emotion_result[0]:
                    emotion = emotion_result[0][0].get("label", "neutral")
                    intensity = emotion_result[0][0].get("score", 0.5)

                    section_analyses.append({
                        "section": f"Sección {idx}",
                        "time_range": f"{int(start_time//60)}:{int(start_time%60):02d}-{int(end_time//60)}:{int(end_time%60):02d}",
                        "emotion": emotion,
                        "intensity": round(intensity, 3)
                    })
            except Exception as e:
                logger.warning(f"Error analizando sección {idx}: {e}")

        return section_analyses

    @staticmethod
    def _mock_analysis() -> Dict:
        """Retorna análisis mock cuando modelos no están disponibles."""
        return {
            "sentiment": "NEUTRAL",
            "confidence_sentiment": 0.5,
            "emotions": {"neutral": 0.5},
            "intensity": 0.5,
            "analysis_summary": "Análisis no disponible (transformers no instalado)."
        }
