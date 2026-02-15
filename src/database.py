"""
Gestión de base de datos SQLite para histórico y preferencias.
Compatible: Windows, macOS, Linux
100% local, sin dependencia de servidores externos
"""

import sqlite3
import json
import logging
import os
from datetime import datetime
from typing import List, Dict, Optional

from .utils import ensure_database_dir

logger = logging.getLogger(__name__)


class KaraokeDB:
    """
    Base de datos SQLite para:
    - Canciones procesadas
    - Análisis de sentimiento
    - Preferencias del usuario
    - Historial de reproducción
    
    Almacenamiento: Directorio local (data/karaoke_history.db)
    """

    def __init__(self, db_path: str = "karaoke_history.db"):
        """
        Inicializa conexión a BD.
        
        Args:
            db_path (str): Ruta al archivo SQLite.
            
        Example:
            db = KaraokeDB()  # Usa default data/karaoke_history.db
            db = KaraokeDB("mi_bd.db")
        """
        # Usar directorio 'data' por default
        if not os.path.isabs(db_path):
            db_dir = ensure_database_dir()
            self.db_path = os.path.join(db_dir, db_path)
        else:
            self.db_path = db_path
        
        self._init_db()
        logger.info(f"✅ Base de datos inicializada: {self.db_path}")

    def _init_db(self):
        """Crea tablas si no existen (idempotente)."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Tabla: canciones
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS songs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL UNIQUE,
                filename TEXT,
                duration REAL,
                word_count INTEGER,
                processed_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                notes TEXT
            )
        """)

        # Tabla: análisis de sentimiento
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sentiment_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                song_id INTEGER NOT NULL,
                sentiment TEXT,
                confidence REAL,
                emotions TEXT,
                intensity REAL,
                analysis_text TEXT,
                analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(song_id) REFERENCES songs(id) ON DELETE CASCADE
            )
        """)

        # Tabla: preferencias
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS preferences (
                id INTEGER PRIMARY KEY,
                theme TEXT DEFAULT 'dark',
                default_speed REAL DEFAULT 1.0,
                auto_play BOOLEAN DEFAULT 0,
                sentiment_enabled BOOLEAN DEFAULT 1
            )
        """)

        # Tabla: sesiones (histórico de reproducción)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                song_id INTEGER,
                play_count INTEGER DEFAULT 1,
                last_played TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                playback_duration REAL,
                FOREIGN KEY(song_id) REFERENCES songs(id) ON DELETE CASCADE
            )
        """)

        # Crear índices para búsquedas rápidas
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_songs_title ON songs(title)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_songs_date ON songs(processed_date)
        """)

        conn.commit()
        conn.close()

    def add_song(self, title: str, filename: str, duration: float, 
                 word_count: int, notes: str = "") -> int:
        """
        Añade canción al histórico.
        
        Args:
            title (str): Título de la canción.
            filename (str): Nombre del archivo.
            duration (float): Duración en segundos.
            word_count (int): Cantidad de palabras.
            notes (str): Notas adicionales.
            
        Returns:
            int: ID de la canción en BD.
            
        Example:
            song_id = db.add_song("Mi Canción", "cancion.mp3", 180.5, 245)
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO songs (title, filename, duration, word_count, notes)
                VALUES (?, ?, ?, ?, ?)
            """, (title, filename, duration, word_count, notes))
            song_id = cursor.lastrowid
            conn.commit()
            logger.info(f"✅ Canción añadida: {title} (ID: {song_id})")
            return song_id
        except sqlite3.IntegrityError:
            logger.info(f"Canción ya existe: {title}")
            cursor.execute("SELECT id FROM songs WHERE title = ?", (title,))
            return cursor.fetchone()[0]
        finally:
            conn.close()

    def save_sentiment_analysis(self, song_id: int, analysis: Dict):
        """
        Guarda análisis de sentimiento.
        
        Args:
            song_id (int): ID de la canción.
            analysis (dict): Resultado del análisis.
            
        Example:
            db.save_sentiment_analysis(1, {
                'sentiment': 'POSITIVE',
                'confidence_sentiment': 0.95,
                'emotions': {'joy': 0.8},
                'intensity': 0.8
            })
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        emotions_json = json.dumps(analysis.get("emotions", {}))

        cursor.execute("""
            INSERT INTO sentiment_analysis 
            (song_id, sentiment, confidence, emotions, intensity, analysis_text)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            song_id,
            analysis.get("sentiment", "NEUTRAL"),
            analysis.get("confidence_sentiment", 0.5),
            emotions_json,
            analysis.get("intensity", 0.5),
            analysis.get("analysis_summary", "")
        ))

        conn.commit()
        conn.close()
        logger.info(f"✅ Análisis guardado (canción ID: {song_id})")

    def get_song_history(self, limit: int = 50) -> List[Dict]:
        """
        Obtiene histórico de canciones.
        
        Args:
            limit (int): Cantidad máxima de registros.
            
        Returns:
            list: Lista de canciones con metadata.
            
        Example:
            songs = db.get_song_history(limit=20)
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT s.id, s.title, s.duration, s.word_count, s.processed_date,
                   COUNT(se.id) as play_count
            FROM songs s
            LEFT JOIN sessions se ON s.id = se.song_id
            GROUP BY s.id
            ORDER BY s.processed_date DESC
            LIMIT ?
        """, (limit,))

        songs = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return songs

    def get_sentiment_analysis(self, song_id: int) -> Optional[Dict]:
        """
        Obtiene análisis de sentimiento para una canción.
        
        Args:
            song_id (int): ID de la canción.
            
        Returns:
            dict: Análisis, o None si no existe.
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT sentiment, confidence, emotions, intensity, analysis_text
            FROM sentiment_analysis
            WHERE song_id = ?
            ORDER BY analysis_date DESC
            LIMIT 1
        """, (song_id,))

        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return {
            "sentiment": row["sentiment"],
            "confidence_sentiment": row["confidence"],
            "emotions": json.loads(row["emotions"]),
            "intensity": row["intensity"],
            "analysis_summary": row["analysis_text"]
        }

    def get_statistics(self) -> Dict:
        """
        Obtiene estadísticas de uso.
        
        Returns:
            dict: Estadísticas globales.
            
        Example:
            stats = db.get_statistics()
            print(stats['total_songs'])
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM songs")
        total_songs = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM sessions")
        total_plays = cursor.fetchone()[0]

        cursor.execute("SELECT SUM(duration) FROM songs")
        total_duration = cursor.fetchone()[0] or 0

        conn.close()

        return {
            "total_songs": total_songs,
            "total_plays": total_plays,
            "total_duration_minutes": round(total_duration / 60, 2)
        }

    def search_songs(self, query: str) -> List[Dict]:
        """
        Busca canciones por título.
        
        Args:
            query (str): Texto de búsqueda.
            
        Returns:
            list: Canciones encontradas.
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM songs 
            WHERE title LIKE ? 
            ORDER BY processed_date DESC
        """, (f"%{query}%",))

        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return results

    def delete_song(self, song_id: int) -> bool:
        """
        Elimina una canción del histórico.
        
        Args:
            song_id (int): ID de la canción.
            
        Returns:
            bool: True si se eliminó, False en caso contrario.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute("DELETE FROM songs WHERE id = ?", (song_id,))
            conn.commit()
            logger.info(f"✅ Canción {song_id} eliminada")
            return True
        except Exception as e:
            logger.error(f"Error eliminando canción: {e}")
            return False
        finally:
            conn.close()
