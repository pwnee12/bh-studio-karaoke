"""
Tests para módulo utils.
"""

import pytest
import os
from src.utils import (
    format_timestamp,
    sanitize_filename,
    validate_audio_file,
    get_platform_info,
    get_file_size_mb
)


class TestFormatTimestamp:
    """Tests para format_timestamp."""
    
    def test_format_basic(self):
        """Test formato básico."""
        assert format_timestamp(0) == "00:00.00"
        assert format_timestamp(60) == "01:00.00"
        assert format_timestamp(65.5) == "01:05.50"
    
    def test_format_large(self):
        """Test números grandes."""
        assert format_timestamp(3661) == "61:01.00"
    
    def test_format_negative(self):
        """Test números negativos (deben convertirse a 0)."""
        assert format_timestamp(-5) == "00:00.00"
    
    def test_format_invalid(self):
        """Test entrada inválida."""
        assert format_timestamp("invalid") == "00:00.00"
        assert format_timestamp(None) == "00:00.00"


class TestSanitizeFilename:
    """Tests para sanitize_filename."""
    
    def test_remove_special_chars(self):
        """Test eliminar caracteres especiales."""
        assert sanitize_filename("Mi<canción>.mp3") == "Micanción.mp3"
        assert sanitize_filename('Canción"test.mp3') == "Cancióntest.mp3"
    
    def test_long_filename(self):
        """Test limitación de longitud."""
        long_name = "a" * 300 + ".mp3"
        result = sanitize_filename(long_name)
        assert len(result) <= 250
    
    def test_preserve_valid_chars(self):
        """Test preservar caracteres válidos."""
        result = sanitize_filename("My Song (Remix) 2024.mp3")
        assert "My" in result
        assert "2024" in result


class TestPlatformInfo:
    """Tests para get_platform_info."""
    
    def test_platform_info_keys(self):
        """Test que info contiene claves necesarias."""
        info = get_platform_info()
        assert "system" in info
        assert "python" in info
        assert "machine" in info
    
    def test_platform_info_valid(self):
        """Test que values no estén vacíos."""
        info = get_platform_info()
        assert info["system"] in ["Windows", "Darwin", "Linux"]
        assert len(info["python"]) > 0
