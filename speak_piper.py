"""
Text-to-Speech usando Piper TTS (Offline, Alta Calidad)
Reemplazo drop-in para speak.py con pyttsx3
"""

import os
import sys
from pathlib import Path
import tempfile
import pygame
import wave

# Verificar si piper está instalado
try:
    from piper import PiperVoice
    PIPER_AVAILABLE = True
except ImportError:
    PIPER_AVAILABLE = False
    print("⚠️  Piper TTS no está instalado. Instala con: pip install piper-tts")

# Configuración
VOICES_DIR = Path(__file__).parent / "piper_voices"
DEFAULT_VOICE = "es_ES-davefx-medium.onnx"  # Voz por defecto (España, media calidad)
SPEECH = "Cualquier persona que esté viendo este directo lo va a ver en la máxima calidad posible que se puede ver en Twitch. Estoy codificando con microprocesador X264, slower, 8.000 de bitrate constante, doble intervalo... no se puede más"

# Engine singleton
_ENGINE = None
_PYGAME_INITIALIZED = False

class PiperEngine:
    """Motor de TTS usando Piper (compatible con interfaz de pyttsx3)"""

    def __init__(self, voice_path=None):
        """
        Inicializa el motor Piper

        Args:
            voice_path: Ruta al archivo .onnx de la voz, o None para usar default
        """
        if not PIPER_AVAILABLE:
            raise ImportError("Piper TTS no está instalado")

        # Buscar voz
        if voice_path is None:
            voice_path = self._find_voice()

        if voice_path is None or not os.path.exists(voice_path):
            raise FileNotFoundError(
                f"No se encontró la voz de Piper.\n"
                f"Ejecuta 'python download_piper_voices.py' para descargar voces."
            )

        print(f"🎤 Cargando voz de Piper: {os.path.basename(voice_path)}")
        self.voice = PiperVoice.load(voice_path)
        self.voice_path = voice_path

        # Inicializar pygame para reproducción
        global _PYGAME_INITIALIZED
        if not _PYGAME_INITIALIZED:
            pygame.mixer.init(frequency=22050, size=-16, channels=1)
            _PYGAME_INITIALIZED = True

        print("✅ Piper TTS inicializado")

    def _find_voice(self):
        """Busca una voz disponible en el directorio de voces"""
        if not VOICES_DIR.exists():
            return None

        # Buscar voz por defecto
        default_path = VOICES_DIR / DEFAULT_VOICE
        if default_path.exists():
            return str(default_path)

        # Buscar cualquier voz .onnx
        onnx_files = list(VOICES_DIR.glob("*.onnx"))
        if onnx_files:
            return str(onnx_files[0])

        return None

    def say(self, text):
        """
        Agrega texto a la cola de speech (compatible con pyttsx3)
        En Piper, simplemente guardamos el texto para procesarlo en runAndWait()
        """
        self._pending_text = text

    def runAndWait(self):
        """
        Procesa y reproduce el texto pendiente (compatible con pyttsx3)
        """
        if not hasattr(self, '_pending_text') or not self._pending_text:
            return

        text = self._pending_text
        self._pending_text = None

        # Generar audio en archivo temporal
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
            temp_path = f.name

        try:
            # Generar archivo WAV usando Piper (synthesize_wav maneja todo automáticamente)
            with wave.open(temp_path, 'wb') as wav_file:
                self.voice.synthesize_wav(text, wav_file)

            # Reproducir con pygame
            pygame.mixer.music.load(temp_path)
            pygame.mixer.music.play()

            # Esperar a que termine
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)

        finally:
            # Limpiar archivo temporal
            pygame.mixer.music.stop()
            try:
                os.unlink(temp_path)
            except:
                pass

def get_tts_engine(voice_path=None):
    """
    Devuelve motor Piper TTS inicializado (singleton)
    Compatible con interfaz de speak.py original
    """
    global _ENGINE
    if _ENGINE is not None:
        return _ENGINE

    try:
        _ENGINE = PiperEngine(voice_path)
        return _ENGINE
    except Exception as e:
        print(f"❌ Error inicializando Piper TTS: {e}")
        print("\n💡 Soluciones:")
        print("   1. Instala Piper: pip install piper-tts")
        print("   2. Descarga voces: python download_piper_voices.py")
        raise

def speak(text, engine=None):
    """
    Reproduce texto usando Piper TTS (compatible con speak.py original)

    Args:
        text: Texto a reproducir
        engine: Motor TTS (opcional, usa singleton si es None)
    """
    eng = engine if engine is not None else get_tts_engine()
    eng.say(text)
    eng.runAndWait()

# Información de voces disponibles
def list_available_voices():
    """Lista todas las voces de Piper disponibles"""
    if not VOICES_DIR.exists():
        print(f"❌ No se encontró el directorio de voces: {VOICES_DIR}")
        print("   Ejecuta: python download_piper_voices.py")
        return []

    voices = list(VOICES_DIR.glob("*.onnx"))

    if not voices:
        print("❌ No hay voces descargadas")
        print("   Ejecuta: python download_piper_voices.py")
        return []

    print(f"\n📢 Voces de Piper disponibles ({len(voices)}):\n")
    for i, voice in enumerate(voices, 1):
        print(f"   {i}. {voice.name}")

    return voices

if __name__ == "__main__":
    # Prueba del sistema
    print("=" * 70)
    print("PRUEBA DE PIPER TTS")
    print("=" * 70)

    # Listar voces disponibles
    voices = list_available_voices()

    if not voices:
        print("\n⚠️  No hay voces disponibles. Ejecuta download_piper_voices.py primero")
        sys.exit(1)

    print("\n" + "=" * 70)
    print("Probando voz...")
    print("=" * 70)

    try:
        speak(SPEECH)
        print("\n✅ ¡Piper TTS funciona correctamente!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()