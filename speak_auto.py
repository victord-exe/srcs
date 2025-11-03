"""
TTS Automático: Intenta usar Piper (offline, alta calidad),
fallback a pyttsx3 si Piper no está disponible

Este módulo mantiene la misma interfaz que speak.py original
"""

import sys

# Intentar usar Piper primero
try:
    from speak_piper import speak, get_tts_engine, PIPER_AVAILABLE
    if PIPER_AVAILABLE:
        print("✅ Usando Piper TTS (Offline, Alta Calidad)")
        TTS_ENGINE = "piper"
    else:
        raise ImportError("Piper no disponible")
except (ImportError, FileNotFoundError) as e:
    # Fallback a pyttsx3
    print(f"⚠️  Piper no disponible ({e})")
    print("📢 Usando pyttsx3 como fallback")
    try:
        from speak import speak, get_tts_engine
        TTS_ENGINE = "pyttsx3"
    except ImportError:
        print("❌ Error: No se puede importar ningún motor TTS")
        sys.exit(1)

if __name__ == "__main__":
    print(f"\nMotor TTS activo: {TTS_ENGINE}\n")
    speak("Este es un mensaje de prueba en español")