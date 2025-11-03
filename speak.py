import pyttsx3

_ENGINE = None

def _select_english_voice(engine):
    voices = engine.getProperty('voices')
    print(len(voices))
    for v in voices:
        langs = []
        try:
            langs = [l.decode('utf-8') if isinstance(l, bytes) else str(l) for l in getattr(v, 'languages', [])]
        except Exception:
            langs = [str(l) for l in getattr(v, 'languages', [])]
        lname = (v.name or "").lower()
        vid = (v.id or "").lower()
        if any('es' in s.lower() for s in langs) or 'spanish' in lname or 'es_' in vid:
            engine.setProperty('voice', v.id)
            return True
    # fallback a la primera voz si no se encuentra ninguna etiquetada en español
    if voices:
        engine.setProperty('voice', voices[1].id)
        return True
    return False

def get_tts_engine():
    """Devuelve un motor pyttsx3 inicializado (singleton)."""
    global _ENGINE
    if _ENGINE is not None:
        return _ENGINE
    engine = pyttsx3.init()
    _select_english_voice(engine)
    engine.setProperty('rate', 150)
    _ENGINE = engine
    return _ENGINE

def speak(text, engine=None):
    """Reproduce texto usando el engine proporcionado o el singleton."""
    eng = engine if engine is not None else get_tts_engine()
    eng.say(text)
    eng.runAndWait()

if __name__ == "__main__":
    # Ejemplo de uso sin re-inicializar desde otros módulos
    speak("aqui se habla español mamapicha")