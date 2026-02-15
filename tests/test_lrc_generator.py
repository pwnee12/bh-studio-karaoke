"""
Tests para LRC Generator.
"""

import pytest
import os
from src.lrc_generator import LRCGenerator


class TestLRCGenerator:
    """Tests para LRCGenerator."""
    
    @pytest.fixture
    def sample_words(self):
        """Datos de prueba."""
        return [
            {"word": "Hola", "start": 0.5, "end": 1.0},
            {"word": "mundo", "start": 1.2, "end": 1.8},
        ]
    
    def test_generate_valid(self, sample_words):
        """Test generación válida."""
        lrc = LRCGenerator.generate(sample_words)
        assert "[00:00.50]Hola" in lrc
        assert "[00:01.20]mundo" in lrc
    
    def test_generate_empty(self):
        """Test lista vacía."""
        with pytest.raises(ValueError):
            LRCGenerator.generate([])
    
    def test_save_and_load(self, sample_words, tmp_path):
        """Test guardar y cargar."""
        lrc_text = LRCGenerator.generate(sample_words)
        file_path = os.path.join(tmp_path, "test.lrc")
        
        LRCGenerator.save(lrc_text, file_path)
        assert os.path.exists(file_path)
        
        with open(file_path, 'r') as f:
            content = f.read()
        assert "[00:00.50]Hola" in content
