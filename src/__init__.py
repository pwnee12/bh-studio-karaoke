"""
BH studio Karaoke - Generador automático de karaokes con IA
Versión Offline Multi-plataforma

Características:
- Separación de voces 100% offline (Spleeter)
- Transcripción 100% offline (Whisper)
- Análisis sentimiento 100% offline (Transformers)
- Compatible: Windows, macOS, Linux
- Histórico persistente (SQLite)
- Interfaz web (Gradio)
"""

__version__ = "0.3.0"
__author__ = "pwnee12"
__description__ = "Generador automático de karaokes offline multi-plataforma"
__license__ = "MIT"

from .separator import Separator
from .transcriber import Transcriber
from .lrc_generator import LRCGenerator
from .sentiment import SentimentAnalyzer
from .database import KaraokeDB

__all__ = [
    "Separator",
    "Transcriber",
    "LRCGenerator",
    "SentimentAnalyzer",
    "KaraokeDB",
    "__version__",
    "__author__",
]
