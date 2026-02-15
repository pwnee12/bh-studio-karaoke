"""
Interfaz principal Gradio - BH studio Karaoke (Versión Offline)
Compatible: Windows, macOS, Linux
"""

import gradio as gr
import os
import json
import logging
import platform
from datetime import datetime
from typing import Optional, Tuple

from .separator import Separator
from .transcriber import Transcriber
from .lrc_generator import LRCGenerator
from .sentiment import SentimentAnalyzer  # ← ANÁLISIS OFFLINE (sin API)
from .database import KaraokeDB
from .utils import log, format_timestamp, ensure_dir
from slugify import slugify

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Inicializar componentes
separator = Separator(gpu=True)
transcriber = Transcriber(model_name="base")
sentiment_analyzer = SentimentAnalyzer(use_gpu=False)  # ← OFFLINE
karaoke_db = KaraokeDB()

# Estado global
current_speed = 1.0
current_theme = "dark"
system_info = platform.system()  # Windows, Darwin (macOS), Linux


def get_system_info() -> str:
    """Obtiene información del sistema."""
    return f"{platform.system()} {platform.release()} - Python {platform.python_version()}"


def get_theme_css(theme: str) -> str:
    """Genera CSS dinámico según el tema."""
    if theme == "dark":
        return """
        body {
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #e0e0e0;
        }
        """
    else:
        return """
        body {
            background: linear-gradient(135deg, #f5f5f5 0%, #e0e0e0 100%);
            color: #333;
        }
        """


def get_synchronized_lyrics_html(words: list, speed: float = 1.0, theme: str = "dark") -> str:
    """
    Genera HTML+JS para sincronización de letra en tiempo real.
    100% offline, sin dependencias externas.
    """
    if not words:
        return "<p style='color: #999; text-align: center;'>No hay palabras para sincronizar.</p>"

    html_chunks = []
    for i, w in enumerate(words):
        html_chunks.append(f'<span id="lyric-{i}" class="lyric-word">{w["word"]}</span>')
    
    # Ajustar tiempos según velocidad
    adjusted_words = [{
        "start": float(w["start"]) / speed,
        "end": float(w["end"]) / speed
    } for w in words]
    
    words_json = json.dumps(adjusted_words)
    bg_color = '#2a2a3a' if theme == 'dark' else '#ffffff'
    text_color = '#e0e0e0' if theme == 'dark' else '#333'
    
    html_content = f'''
<div style="padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px;">
    <div id="lyrics-container" style="font-size: 1.8em; line-height: 1.8em; 
                                       text-align: center; font-weight: 500; 
                                       padding: 20px; background: {bg_color}; 
                                       border-radius: 8px; min-height: 120px;
                                       color: {text_color};
                                       overflow-y: auto; max-height: 300px;
                                       scroll-behavior: smooth;">
        {' '.join(html_chunks)}
    </div>
</div>

<style>
.lyric-word {{
    padding: 0 4px;
    transition: all 0.1s ease;
    cursor: pointer;
    border-radius: 4px;
    display: inline-block;
    white-space: nowrap;
}}

.lyric-word.active {{
    color: #ff1744;
    font-weight: bold;
    background-color: {'rgba(255,255,255,0.1)' if theme == 'dark' else '#fff9e6'};
    transform: scale(1.15);
    text-shadow: 0 0 10px rgba(255,23,68,0.5);
    padding: 4px 8px;
}}

.lyric-word.inactive {{
    color: {'#999' if theme == 'dark' else '#ccc'};
}}

#lyrics-container {{
    -webkit-user-select: none;
    -moz-user-select: none;
    user-select: none;
}}
</style>

<script>
(function() {{
    const words = {words_json};
    let syncTimer = null;
    let currentAudio = null;

    function syncLyrics() {{
        if (!currentAudio) return;
        
        const currentTime = currentAudio.currentTime;
        const allWords = document.querySelectorAll('.lyric-word');
        
        allWords.forEach((el, idx) => {{
            el.classList.remove('active', 'inactive');
            if (idx < words.length) {{
                const w = words[idx];
                if (currentTime >= w.start && currentTime < w.end) {{
                    el.classList.add('active');
                    el.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
                }} else {{
                    el.classList.add('inactive');
                }}
            }}
        }});
    }}

    function attachAudio() {{
        const audioElement = document.querySelector('audio');
        if (!audioElement || audioElement === currentAudio) return;
        
        currentAudio = audioElement;
        clearInterval(syncTimer);
        
        audioElement.addEventListener('play', () => {{
            syncTimer = setInterval(syncLyrics, 50);
            syncLyrics(); // Sincronizar inmediatamente
        }});
        
        audioElement.addEventListener('pause', () => {{
            clearInterval(syncTimer);
        }});
        
        audioElement.addEventListener('ended', () => {{
            clearInterval(syncTimer);
        }});
        
        // Actualizar cada vez que se cambie el tiempo
        audioElement.addEventListener('timeupdate', syncLyrics);
    }}

    const checkInterval = setInterval(() => {{
        attachAudio();
        if (currentAudio) clearInterval(checkInterval);
    }}, 200);
}})();
</script>
'''
    return html_content


def process_karaoke(audio_file, analyze_sentiment: bool) -> Tuple[str, Optional[str], str, Optional[str]]:
    """
    Pipeline completo OFFLINE: separación → transcripción → análisis local → BD.
    """
    global current_speed, current_theme
    
    temp_dir = "tmp_processing"
    ensure_dir(temp_dir)
    
    filename = "input_" + slugify(audio_file.orig_name.split('.')[0]) + ".wav"
    audio_path = os.path.join(temp_dir, filename)
    audio_file.save(audio_path)
    log(f"✅ Archivo cargado: {filename}")

    try:
        # 1. SEPARACIÓN
        log("🔊 Separando voces e instrumental...")
        parts = separator.separate(audio_path, temp_dir)
        log("✅ Separación completada.")
        
        # 2. TRANSCRIPCIÓN
        log("📝 Transcribiendo letra...")
        words = transcriber.transcribe(parts["vocals"])
        log(f"✅ Transcripción completada ({len(words)} palabras).")
        
        if not words:
            raise ValueError("No se detectaron palabras en el audio")
        
        # 3. GENERACIÓN LRC
        lrc_text = LRCGenerator.generate(words)
        lrc_filename = "lyrics_" + slugify(audio_file.orig_name.split('.')[0]) + ".lrc"
        lrc_path = os.path.join(temp_dir, lrc_filename)
        LRCGenerator.save(lrc_text, lrc_path)
        
        # 4. GUARDAR EN BD
        lyrics_full = " ".join([w["word"] for w in words])
        song_id = karaoke_db.add_song(
            title=audio_file.orig_name.split('.')[0],
            filename=filename,
            duration=words[-1]["end"] if words else 0,
            word_count=len(words)
        )
        
        # 5. ANÁLISIS DE SENTIMIENTO OFFLINE
        sentiment_html = ""
        sentiment_info = ""
        if analyze_sentiment:
            log("🤖 Analizando sentimiento (OFFLINE)...")
            sentiment_result = sentiment_analyzer.analyze_lyrics(lyrics_full, audio_file.orig_name)
            
            emotions_str = ", ".join([f"{k}: {v:.0%}" for k, v in sentiment_result.get('emotions', {}).items()])
            intensity_bars = "🔥" * int(sentiment_result.get('intensity', 0.5) * 5)
            
            sentiment_html = f"""
<div style="background: #2a2a3a; padding: 15px; border-radius: 8px; margin: 10px 0; border-left: 4px solid #667eea;">
    <h3 style="color: #667eea;">🤖 Análisis de Sentimiento (Offline)</h3>
    <p><strong>Sentimiento:</strong> {sentiment_result.get('sentiment', 'NEUTRAL')} ({sentiment_result.get('confidence_sentiment', 0.5):.0%})</p>
    <p><strong>Emociones:</strong> {emotions_str if emotions_str else 'No detectadas'}</p>
    <p><strong>Intensidad:</strong> {intensity_bars}</p>
    <p style="font-style: italic; color: #aaa;">"{sentiment_result.get('analysis_summary', '')}"</p>
</div>
"""
            
            sentiment_info = f"""
✨ Sentimiento: {sentiment_result.get('sentiment', 'NEUTRAL')} ({sentiment_result.get('confidence_sentiment', 0.5):.0%})
🎭 Emociones: {emotions_str if emotions_str else 'N/A'}
🔥 Intensidad: {sentiment_result.get('intensity', 0.5):.1f}/1.0
"""
        
        # 6. GENERAR HTML SINCRONIZADO
        lyrics_html = get_synchronized_lyrics_html(words, current_speed, current_theme)
        
        final_message = f"""
🎉 ¡Karaoke listo!

📊 Estadísticas:
   • Palabras: {len(words)}
   • Duración: {words[-1]['end']:.1f}s
   • Guardado en histórico ✅
   • Sistema: {get_system_info()}

{sentiment_info}

🎤 Instrucciones:
   1. Usa el control de velocidad abajo
   2. Presiona PLAY en el instrumental
   3. ¡Mira cómo fluye la letra!
   4. Canta junto a la música
   5. Descarga el .lrc si quieres
   
⚡ Nota: Todo ocurre OFFLINE en tu dispositivo
"""
        
        return (final_message, parts["instrumental"], lyrics_html + sentiment_html, lrc_path)
        
    except Exception as e:
        error_msg = f"❌ Error: {str(e)}"
        log(error_msg, "error")
        return (error_msg, None, "", None)


def load_song_history() -> str:
    """Carga el histórico de canciones."""
    history = karaoke_db.get_song_history(limit=50)
    
    if not history:
        return "<p style='color: #999; text-align: center;'>No hay canciones en el histórico.</p>"
    
    html = '<div style="overflow-y: auto; max-height: 400px;">'
    for song in history:
        try:
            date = datetime.fromisoformat(song['processed_date']).strftime("%d/%m/%Y %H:%M")
        except:
            date = str(song['processed_date'])[:10]
            
        html += f"""
<div style="background: #2a2a3a; padding: 10px; margin: 5px 0; border-radius: 5px; border-left: 3px solid #667eea;">
    <strong>{song['title']}</strong><br>
    <small>⏱️ {song['duration']:.1f}s | 📝 {song['word_count']} palabras | 🎤 {song.get('play_count', 1)} reproducción(es) | 📅 {date}</small>
</div>
"""
    html += '</div>'
    return html


def toggle_theme(current_theme_val: str) -> str:
    """Cambia entre tema oscuro y claro."""
    global current_theme
    current_theme = "light" if current_theme_val == "dark" else "dark"
    karaoke_db.save_preferences({
        "theme": current_theme,
        "default_speed": current_speed
    })
    return f"🎨 Tema cambiado a {current_theme.upper()}"


def update_speed(speed_val: float) -> str:
    """Actualiza velocidad de reproducción."""
    global current_speed
    current_speed = speed_val
    return f"⚡ Velocidad: {speed_val:.1f}x"


def get_stats() -> str:
    """Obtiene estadísticas de uso."""
    stats = karaoke_db.get_statistics()
    return f"""
📊 **Estadísticas Generales:**
   • Canciones procesadas: {stats['total_songs']}
   • Reproducciones totales: {stats['total_plays']}
   • Duración total: {stats['total_duration_minutes']:.1f} minutos
   • Sistema: {get_system_info()}
   • Estado: ✅ Offline (sin dependencia de internet)
"""


# INTERFAZ GRADIO
with gr.Blocks(
    theme=gr.themes.Soft(),
    css=get_theme_css("dark"),
    analytics_enabled=False
) as demo:
    
    gr.Markdown('<h1 style="text-align: center; color: #667eea;">🎤 BH studio Karaoke</h1>')
    gr.Markdown('<p style="text-align: center; color: #999;">⚡ Funciona 100% OFFLINE • Compatible Windows/macOS/Linux 🖥️<br/>*Un regalo especial para quien amas* 💍✨</p>')
    
    with gr.Tabs():
        # TAB 1: CREAR KARAOKE
        with gr.TabItem("🎵 Crear Karaoke", id="create"):
            with gr.Group():
                gr.Markdown("### 📤 Sube tu canción")
                audio_in = gr.Audio(
                    type="file",
                    label="Selecciona tu canción (MP3, WAV, etc)",
                    interactive=True,
                    file_count="single"
                )
                
                with gr.Row():
                    btn_process = gr.Button("🚀 Procesar", variant="primary", scale=2, size="lg")
                    sentiment_checkbox = gr.Checkbox(
                        label="🤖 Análisis local",
                        value=True,
                        scale=1
                    )
            
            with gr.Group():
                gr.Markdown("### ⚙️ Controles")
                with gr.Row():
                    speed_slider = gr.Slider(
                        0.5, 2.0, value=1.0, step=0.1,
                        label="⚡ Velocidad"
                    )
                    theme_btn = gr.Button("🎨 Cambiar tema", scale=1)
            
            gr.Markdown("### 📊 Resultados")
            with gr.Group():
                output_txt = gr.Textbox(
                    label="📝 Estado del proceso",
                    interactive=False,
                    lines=10
                )
                
                output_audio = gr.Audio(
                    label="🎵 Instrumental (Descarga)",
                    interactive=False
                )
                
                output_lyrics = gr.HTML(
                    label="✨ Letra sincronizada",
                    value="<p style='color: #999; text-align: center;'>La letra aparecerá aquí...</p>"
                )
                
                output_lrc = gr.File(
                    label="💾 Descargar .lrc",
                    interactive=False
                )
            
            # Event handlers
            btn_process.click(
                fn=process_karaoke,
                inputs=[audio_in, sentiment_checkbox],
                outputs=[output_txt, output_audio, output_lyrics, output_lrc]
            )
            
            speed_slider.change(fn=update_speed, inputs=[speed_slider])
            theme_btn.click(fn=toggle_theme, inputs=[gr.Textbox(value="dark", visible=False)])
        
        # TAB 2: HISTÓRICO
        with gr.TabItem("📚 Histórico", id="history"):
            gr.Markdown("### Tu colección de karaokes")
            history_html = gr.HTML()
            refresh_btn = gr.Button("🔄 Actualizar")
            refresh_btn.click(fn=load_song_history, outputs=[history_html])
            
            demo.load(fn=load_song_history, outputs=[history_html])
        
        # TAB 3: ESTADÍSTICAS
        with gr.TabItem("📈 Estadísticas", id="stats"):
            gr.Markdown("### Tus estadísticas")
            stats_txt = gr.Textbox(interactive=False, label="Estadísticas", lines=8)
            refresh_stats_btn = gr.Button("🔄 Actualizar")
            refresh_stats_btn.click(fn=get_stats, outputs=[stats_txt])
            
            demo.load(fn=get_stats, outputs=[stats_txt])
        
        # TAB 4: INFORMACIÓN
        with gr.TabItem("ℹ️ Información", id="info"):
            gr.Markdown(f"""
### 🖥️ Sistema: {get_system_info()}

### ⚡ Estado: ✅ OFFLINE
**Todo funciona localmente en tu dispositivo sin necesidad de internet**

### 🔧 Tecnologías
- **Spleeter** (Deezer) - Separación de voces
- **OpenAI Whisper** - Transcripción offline
- **Hugging Face Transformers** - Análisis sentimiento offline
- **Gradio** - Interfaz web
- **SQLite** - Histórico local

### 💾 Almacenamiento Local
- Base de datos: `karaoke_history.db`
- Archivos temporales: `tmp_processing/`
- Modelos: `~/.cache/` (descargados automáticamente)

### 📱 Compatibilidad
✅ Windows 11+
✅ macOS 10.14+
✅ Linux (Debian, Ubuntu, Kali, etc)

### 🚀 Uso
1. Sube una canción (MP3, WAV, M4A, etc)
2. Espera a que se procese
3. ¡Canta con la letra sincronizada!

**Creado con ❤️ para quien amas** 💍
            """)


def main():
    """Punto de entrada de la aplicación."""
    logger.info(f"🚀 Iniciando BH studio en {get_system_info()}")
    logger.info("⚡ Modo OFFLINE - Sin dependencia de internet")
    
    demo.launch(
        share=False,
        server_name="127.0.0.1",
        server_port=7860,
        show_error=True,
        inbrowser=True  # Abrir navegador automáticamente
    )


if __name__ == "__main__":
    main()
