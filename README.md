# 🎤 Asistente de Voz Offline en Español

Sistema completo de asistente de voz que funciona **100% offline** con capacidades de:
- **Detección de wake word** ultra-rápida (~80ms) usando OpenWakeWord
- **Reconocimiento de voz** en español con Whisper AI
- **Síntesis de voz** de alta calidad con Piper TTS

## 🌟 Características

- ✅ **Completamente offline** - No requiere conexión a internet
- ✅ **Voz natural en español** - Múltiples acentos disponibles (México, España, Argentina)
- ✅ **Detección rápida** - Responde en menos de 100ms al wake word
- ✅ **Sistema anti-feedback** - No se escucha a sí mismo durante la reproducción
- ✅ **Multiplataforma** - Compatible con Windows, Linux y macOS

## 📋 Requisitos del Sistema

- **Python 3.8+** (recomendado 3.10 o superior)
- **Sistema operativo**: Windows 10/11, Linux, o macOS
- **Micrófono** funcional
- **Altavoces/Audífonos**
- **Espacio en disco**: ~500 MB (modelos + voces)
- **RAM**: Mínimo 4 GB (recomendado 8 GB)

## 🚀 Instalación

### 1. Clonar el Repositorio

```bash
git clone <repository-url>
cd whisper
```

### 2. Crear Entorno Virtual

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar Dependencias

```bash
pip install -r requirements.txt
```

**Dependencias principales:**
- `openai-whisper` - Reconocimiento de voz
- `piper-tts` - Síntesis de voz
- `openwakeword` - Detección de wake word
- `sounddevice` - Captura de audio
- `pygame` - Reproducción de audio
- `numpy` - Procesamiento numérico

### 4. Descargar Voces de Piper TTS

```bash
python download_piper_voices.py
```

**Voces disponibles:**
1. **Español Argentina** - Daniela (Alta Calidad, 114 MB) - Recomendada
2. **Español México** - Claude (Alta Calidad, 63 MB) - Recomendada
3. **Español México** - Ald (Calidad Media, 63 MB)
4. **Español España** - Sharvard (Calidad Media, 77 MB)
5. **Español España** - Davefx (Calidad Media, 63 MB)

Selecciona una voz o descarga todas con la opción "todas".

> 💡 **Tip**: Recomendamos la voz 2 (México - Claude) por mejor balance entre calidad y tamaño.

## ▶️ Ejecución

### Iniciar el Asistente

```bash
python STT_voice_interface.py
```

### Flujo de Uso

1. **Activación**: Di "**Hey Jarvis**" para activar
2. **Espera**: El sistema confirmará con un sonido
3. **Comando**: Di tu comando en español
4. **Respuesta**: El asistente repetirá tu comando con voz natural
5. **Listo**: El sistema queda listo para un nuevo comando

**Ejemplo:**
```
Usuario: "Hey Jarvis"
Sistema: 🚨 JARVIS DETECTADO!
Sistema: 👂 Escuchando comando...
Usuario: "Hola, buenos días"
Sistema: 🤖 COMANDO COMPLETO: Hola, buenos días
Sistema: 🔊 [Reproduce con voz natural]
Sistema: ✅ Listo para nueva wake word
```

### Detener el Asistente

Presiona `Ctrl+C` en la terminal.

## ⚙️ Configuración

### Cambiar Voz del TTS

Edita `speak_piper.py` línea 23:

```python
# Voz actual (España - Davefx):
DEFAULT_VOICE = "es_ES-davefx-medium.onnx"

# Opciones disponibles:
# DEFAULT_VOICE = "es_MX-claude-high.onnx"      # México (alta calidad)
# DEFAULT_VOICE = "es_AR-daniela-high.onnx"     # Argentina (alta calidad)
# DEFAULT_VOICE = "es_ES-sharvard-medium.onnx"  # España (alternativa)
# DEFAULT_VOICE = "es_MX-ald-medium.onnx"       # México (alternativa)
```

### Ajustar Sensibilidad del Wake Word

Edita `STT_voice_interface.py` línea 48:

```python
# Valor actual (0.3 = sensibilidad media):
threshold=0.3

# Más sensible (detecta más fácil, más falsos positivos):
threshold=0.2

# Menos sensible (requiere pronunciación clara):
threshold=0.4
```

### Cambiar Modelo de Whisper

Edita la última línea de `STT_voice_interface.py`:

```python
# Modelo actual (base = equilibrado):
whisper_live = LiveWhisper("base")

# Opciones disponibles:
# whisper_live = LiveWhisper("tiny")    # Más rápido, menos preciso
# whisper_live = LiveWhisper("small")   # Buena precisión
# whisper_live = LiveWhisper("medium")  # Alta precisión (requiere más RAM)
# whisper_live = LiveWhisper("large")   # Máxima precisión (muy lento)
```

### Ajustar Tiempo de Silencio

Edita `STT_voice_interface.py` línea 63:

```python
# Tiempo actual (2 segundos de silencio para finalizar):
self.silence_threshold = 2.0

# Más rápido (finaliza antes):
self.silence_threshold = 1.5

# Más lento (espera más silencio):
self.silence_threshold = 3.0
```

## 📁 Estructura del Proyecto

```
whisper/
├── STT_voice_interface.py      # Asistente principal
├── speak_piper.py              # Motor TTS con Piper
├── speak.py                    # Motor TTS con pyttsx3 (backup)
├── speak_auto.py               # Selector automático de TTS
├── download_piper_voices.py    # Script para descargar voces
├── wake_word_detector.py       # Detector de wake word
├── requirements.txt            # Dependencias Python
├── README.md                   # Este archivo
├── INSTRUCCIONES_TTS_ESPAÑOL.md # Guía detallada de TTS
├── .gitignore                  # Archivos ignorados por git
├── piper_voices/               # Voces de Piper (no en git)
│   ├── es_MX-claude-high.onnx
│   └── es_MX-claude-high.onnx.json
└── utils/                      # Sonidos de confirmación
    ├── start.mp3
    └── finish.mp3
```

## 🏗️ Arquitectura del Sistema

```
┌─────────────────────────────────────────────────┐
│           Usuario dice "Hey Jarvis"             │
└──────────────────┬──────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│  OpenWakeWord Detector (~80ms)                  │
│  • Detección continua en tiempo real            │
│  • No usa Whisper para wake word                │
└──────────────────┬──────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│  ✅ Wake Word Detectado                         │
│  • Reproduce sonido de confirmación             │
│  • Activa modo escucha                          │
└──────────────────┬──────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│  Whisper AI (Speech-to-Text)                    │
│  • Transcribe comando en español                │
│  • Detecta fin por silencio (2 segundos)        │
└──────────────────┬──────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│  Piper TTS (Text-to-Speech)                     │
│  • Reproduce comando con voz natural            │
│  • Sistema anti-feedback activo                 │
└──────────────────┬──────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│  ✅ Listo para nuevo comando                    │
└─────────────────────────────────────────────────┘
```

## 🔧 Solución de Problemas

### Error: "No module named 'piper'"

**Solución:**
```bash
pip install piper-tts
```

### Error: "No se encontró la voz de Piper"

**Solución:**
```bash
python download_piper_voices.py
```
Asegúrate de descargar al menos una voz.

### El sistema detecta "Jarvis" cuando no hablo

**Causa**: Feedback de audio (el micrófono capta los altavoces)

**Soluciones:**
1. Usa audífonos en lugar de altavoces
2. Baja el volumen de los altavoces
3. Aleja el micrófono de los altavoces
4. El sistema ya tiene anti-feedback implementado, pero depende de la configuración física

### El wake word no se detecta

**Soluciones:**
1. Pronuncia claramente: "**Hey Jar-vis**" (con separación)
2. Ajusta el threshold en `STT_voice_interface.py` (línea 48) a `0.2`
3. Verifica que el micrófono funcione: `python -c "import sounddevice; print(sounddevice.query_devices())"`

### Whisper es muy lento

**Soluciones:**
1. Usa un modelo más pequeño: `LiveWhisper("tiny")` o `LiveWhisper("base")`
2. Cierra otras aplicaciones para liberar RAM
3. Considera usar GPU si está disponible

### La voz suena robótica o en inglés

**Causa**: Está usando pyttsx3 en lugar de Piper

**Solución:**
Verifica que `STT_voice_interface.py` línea 10 diga:
```python
import speak_piper as tts  # No "import speak as tts"
```

## 📚 Recursos Adicionales

- **Whisper AI**: [github.com/openai/whisper](https://github.com/openai/whisper)
- **Piper TTS**: [github.com/rhasspy/piper](https://github.com/rhasspy/piper)
- **OpenWakeWord**: [github.com/dscripka/openWakeWord](https://github.com/dscripka/openWakeWord)
- **Guía TTS Completa**: Ver `INSTRUCCIONES_TTS_ESPAÑOL.md`

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Haz fork del proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto utiliza múltiples componentes con diferentes licencias:
- **Whisper**: MIT License
- **Piper TTS**: MIT License
- **OpenWakeWord**: Apache 2.0 License

Consulta los repositorios originales para más detalles.

## 🙏 Créditos

- **OpenAI** - Whisper AI
- **Rhasspy Community** - Piper TTS
- **David Scripka** - OpenWakeWord
- Todas las voces de Piper TTS son contribuciones de la comunidad

## 💡 Próximas Mejoras

- [ ] Integración con APIs de IA (ChatGPT, Claude)
- [ ] Control de dispositivos domésticos
- [ ] Recordatorios y alarmas por voz
- [ ] Traducción en tiempo real
- [ ] Soporte para más idiomas

---

**¿Necesitas ayuda?** Abre un issue en GitHub o consulta la documentación completa en `INSTRUCCIONES_TTS_ESPAÑOL.md`.

¡Disfruta de tu asistente de voz en español! 🎉🎤🤖
