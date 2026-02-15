"""
Configuración y fixtures para pytest.
Compatible: Windows, macOS, Linux
"""

import pytest
import os
import tempfile
from pathlib import Path


@pytest.fixture
def temp_dir():
    """
    Crea directorio temporal para tests.
    Auto-cleanup después de cada test.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def test_audio_path(temp_dir):
    """
    Proporciona ruta a archivo de audio de prueba.
    En producción, usar un archivo de audio real.
    """
    audio_file = os.path.join(temp_dir, "test_audio.wav")
    Path(audio_file).touch()
    return audio_file


@pytest.fixture
def sample_lyrics():
    """
    Proporciona datos de prueba de palabras con timestamps.
    """
    return [
        {"word": "Hola", "start": 0.5, "end": 1.0},
        {"word": "mundo", "start": 1.2, "end": 1.8},
        {"word": "de", "start": 2.0, "end": 2.3},
        {"word": "la", "start": 2.5, "end": 2.8},
        {"word": "música", "start": 3.0, "end": 3.8},
    ]
