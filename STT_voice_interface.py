import sounddevice as sd
import numpy as np
import whisper
import queue
import threading
import time
from datetime import datetime
from typing import Callable, Optional, Dict, Any
import pygame
import os
import speak_piper as tts


# Importar ope`nWakeWord detector
try:
    from wake_word_detector import OpenWakeWordDetector
    OPENWAKEWORD_AVAILABLE = True
except ImportError:
    print("⚠️  Warning: openWakeWord no disponible.")
    OPENWAKEWORD_AVAILABLE = False

class LiveWhisper:
    def __init__(
        self,
        whisper_model: str = "base",
        event_callback: Optional[Callable[[str, Dict[str, Any]], None]] = None
    ):
        """
        Sistema simplificado de reconocimiento de voz.

        Args:
            whisper_model: Modelo de Whisper a usar (tiny, base, small, medium, large)
            event_callback: Función callback(stage, data) para enviar eventos (opcional)
        """
        self.whisper_model_name = whisper_model
        self.event_callback = event_callback
        self.current_stage = "idle"
        self.model = None
        self.q = queue.Queue()
        self.samplerate = 16000

        # Pre-cargar Whisper para evitar bloqueos en callback
        print(f"🔄 Pre-cargando modelo Whisper ({whisper_model})...")
        self.load_whisper_model()

        # Wake word detection con openWakeWord
        self.oww_detector = None
        self.oww_buffer = []
        self.oww_chunk_size = 1280  # 80ms at 16kHz

        if OPENWAKEWORD_AVAILABLE:
            try:
                print("🔄 Inicializando openWakeWord (hey_jarvis)...")
                self.oww_detector = OpenWakeWordDetector(
                    models=["hey_jarvis_v0.1"],
                    threshold=0.3,
                    auto_download=True
                )
                print("✅ openWakeWord activado")
            except Exception as e:
                print(f"⚠️  Error inicializando openWakeWord: {e}")
                self.oww_detector = None
        
        # Variables para captura de comando
        self.listening_for_command = False
        self.is_speaking = False  # Flag para pausar detección durante TTS
        self.command_buffer = []
        self.command_text_parts = []
        self.last_speech_time = 0
        self.wake_word_time = 0  # Timestamp cuando se detectó wake word
        self.silence_threshold = 5.0
        
        # Sonido de confirmación
        pygame.mixer.init()
        self.start_sound_path = os.path.join("utils", "start.mp3")
        self.finish_sound_path = os.path.join("utils", "finish.mp3")
        # TTS engine
        self.tts_engine = tts.get_tts_engine()

    def callback(self, indata, frames, time_info, status):
        """Callback de audio - detecta wake word en tiempo real"""
        if status:
            print(f"❌ Error de audio: {status}")

        audio_data = indata.copy()

        # Solo poner en queue si está escuchando comando
        if self.listening_for_command:
            self.q.put(audio_data)

        # Detección de wake word con openWakeWord (solo cuando NO está escuchando ni hablando)
        elif self.oww_detector and not self.is_speaking:
            self.oww_buffer.extend(audio_data.flatten())

            while len(self.oww_buffer) >= self.oww_chunk_size:
                chunk = np.array(self.oww_buffer[:self.oww_chunk_size], dtype=np.float32)

                # Convertir float32 [-1.0, 1.0] a int16 [-32768, 32767] para openWakeWord
                chunk_int16 = (chunk * 32768).astype(np.int16)

                # Obtener scores de confianza
                scores = self.oww_detector.detect_with_confidence(chunk_int16)
                max_score = max(scores.values()) if scores else 0.0

                if max_score >= 0.7:
                    timestamp = self.get_timestamp()
                    print(f"\n[{timestamp}] 🚨 JARVIS DETECTADO! Score: {max_score:.4f}")

                    # Emitir evento wake_word
                    self._emit_event("wake_word", {
                        "confidence": max_score,
                        "scores": scores
                    })

                    # Reproducir sonido en thread separado (no bloquea callback)
                    threading.Thread(target=self.play_start_sound, daemon=True).start()

                    # Configurar modo escucha
                    self.listening_for_command = True
                    self.command_buffer = []
                    self.command_text_parts = []
                    self.last_speech_time = 0  # No setear hasta que haya speech real
                    self.wake_word_time = time.time()  # Marcar cuando empezamos a escuchar
                    self.oww_buffer = []
                    # Limpiar buffers internos de openWakeWord para evitar detecciones fantasma
                    if self.oww_detector:
                        self.oww_detector.reset_buffers()

                    # Emitir evento listening
                    self._emit_event("listening", {})
                    print(f"[{timestamp}] 👂 Escuchando comando...")

                    break
                
                # Sliding window
                self.oww_buffer = self.oww_buffer[int(self.oww_chunk_size * 0.5):]

    def load_whisper_model(self):
        """Carga el modelo Whisper bajo demanda"""
        if self.model is None:
            print(f"🔄 Cargando modelo Whisper ({self.whisper_model_name})...")
            self.model = whisper.load_model(self.whisper_model_name)
            print("✅ Modelo Whisper cargado")

    def get_timestamp(self):
        """Retorna timestamp formateado"""
        return datetime.now().strftime("%H:%M:%S")

    def play_start_sound(self):
        """Reproduce sonido de confirmación"""
        try:
            if os.path.exists(self.start_sound_path):
                pygame.mixer.music.load(self.start_sound_path)
                pygame.mixer.music.play()
        except Exception as e:
            print(f"⚠️  Error reproduciendo audio: {e}")

    def play_finish_sound(self):
        """Reproduce sonido de finalización"""
        try:
            if os.path.exists(self.finish_sound_path):
                pygame.mixer.music.load(self.finish_sound_path)
                pygame.mixer.music.play()
        except Exception as e:
            print(f"⚠️  Error reproduciendo audio: {e}")

    def _emit_event(self, stage: str, data: Optional[Dict[str, Any]] = None):
        """Emite un evento vía callback si está configurado"""
        if not self.event_callback:
            return

        event_data = data or {}
        event_data["timestamp"] = int(time.time() * 1000)
        self.current_stage = stage

        try:
            self.event_callback(stage, event_data)
        except Exception as e:
            print(f"❌ Error en callback: {e}")

    def speak_and_reset(self, text):
        """Reproduce TTS y resetea el flag is_speaking al terminar"""
        try:
            tts.speak(text, self.tts_engine)
            # Pequeño delay adicional de seguridad para asegurar que el audio termine
            time.sleep(0.5)
        except Exception as e:
            print(f"⚠️  Error en TTS: {e}")
        finally:
            # Siempre resetear el flag, incluso si hay error
            self.is_speaking = False

            # Emitir evento complete (solo si hay callback)
            self._emit_event("complete", {})

    def _reset_to_idle(self):
        """Resetea el pipeline a estado idle"""
        # Limpiar buffers internos de openWakeWord
        if self.oww_detector:
            self.oww_detector.reset_buffers()

        self.listening_for_command = False
        self.command_buffer = []
        self.command_text_parts = []
        self.last_speech_time = 0
        self.wake_word_time = 0
        self.q = queue.Queue()

        # Emitir evento idle
        self._emit_event("idle", {})

        print(f"[{self.get_timestamp()}] ✅ Listo para nueva wake word")


    def process_audio_buffer(self):
        """Procesa el buffer de audio continuamente"""
        while True:
            current_time = time.time()

            # Acumular audio de la cola (solo se llena cuando listening_for_command=True)
            while not self.q.empty():
                audio_block = self.q.get()
                self.command_buffer.extend(audio_block.flatten())
            
            # Procesar comando si estamos escuchando
            if self.listening_for_command and len(self.command_buffer) >= self.samplerate * 1.0:
                command_audio = np.array(
                    self.command_buffer[:int(self.samplerate * 1.0)], 
                    dtype=np.float32
                )
                
                # Transcribir (asegurar que el modelo esté cargado y que hay suficiente señal)
                if self.model and np.max(np.abs(command_audio)) > 0.02:
                    command_audio = command_audio / np.max(np.abs(command_audio)) * 0.8

                    try:
                        result = self.model.transcribe(
                            command_audio,
                            fp16=False,
                            language="es",
                            beam_size=5,
                            temperature=0.0
                        )
                        
                        text = result["text"].strip()
                        if text and len(text) > 2:
                            self.command_text_parts.append(text)
                            print(f"[{self.get_timestamp()}] 👂 Escuchando: {text}")

                            # Emitir evento transcribing (parcial)
                            self._emit_event("transcribing", {
                                "text": text,
                                "is_final": False
                            })

                            self.last_speech_time = current_time
                    except Exception as e:
                        print(f"❌ Error transcribiendo: {e}")
                
                # Mantener buffer deslizante
                samples_to_remove = int(self.samplerate * 0.5)
                if len(self.command_buffer) > samples_to_remove:
                    self.command_buffer = self.command_buffer[samples_to_remove:]
                else:
                    self.command_buffer = []
            
            # Verificar silencio para finalizar comando
            if (self.listening_for_command and
                self.last_speech_time > 0 and
                (current_time - self.last_speech_time) >= self.silence_threshold):
                self.finalize_command()

            # # Timeout si no hay comando después de 10 segundos
            # elif (self.listening_for_command and
            #       self.wake_word_time > 0 and
            #       (current_time - self.wake_word_time) >= 10.0):
            #     print(f"[{self.get_timestamp()}] ⏱️  Timeout: tiempo de espera agotado")
            #     self.finalize_command()

            time.sleep(0.02)

    def finalize_command(self):
        """Finaliza la captura y transcribe el comando completo"""
        if not self.command_text_parts:
            print(f"[{self.get_timestamp()}] 🔇 No se capturó ningún comando")
            self._reset_to_idle()
            return

        complete_command = " ".join(self.command_text_parts).strip()

        print("=" * 60)
        print(f"[{self.get_timestamp()}] 🤖 COMANDO COMPLETO:")
        print(f"📝 {complete_command}")
        print("=" * 60)

        # Emitir transcripción final
        self._emit_event("transcribing", {
            "text": complete_command,
            "is_final": True
        })

        # Generar respuesta (echo simple para backend, comando directo para standalone)
        response_text = f"Escuché: {complete_command}" if self.event_callback else complete_command

        # Emitir evento TTS
        self._emit_event("tts_speaking", {
            "text": response_text
        })

        print(f"[{self.get_timestamp()}] 🔊 Repitiendo comando...")
        # Activar flag para pausar detección de wake word durante TTS
        self.is_speaking = True

        # Wrapper que habla y resetea al terminar
        def speak_and_complete():
            self.speak_and_reset(response_text)
            self._reset_to_idle()

        # Ejecutar TTS en thread separado para no bloquear detección
        threading.Thread(target=speak_and_complete, daemon=True).start()
        self.q = queue.Queue()

        threading.Thread(target=self.play_finish_sound, daemon=True).start()

    def start(self):
        """Inicia el sistema de reconocimiento"""
        print("🎤 Iniciando sistema de reconocimiento...")
        print("🎯 Di 'Hey Jarvis' para activar")
        print("⚡ Detección ultra-rápida con openWakeWord (~80ms)")
        print("⏱️  Presiona Ctrl+C para detener")
        print("=" * 60)

        # Emitir evento inicial idle
        self._emit_event("idle", {})

        # Thread para procesar audio
        process_thread = threading.Thread(target=self.process_audio_buffer, daemon=True)
        process_thread.start()
        
        try:
            with sd.InputStream(
                samplerate=self.samplerate,
                channels=1,
                callback=self.callback,
                blocksize=1600,  # 100ms a 16kHz para detección fluida
                dtype=np.float32
            ):
                print(f"[{self.get_timestamp()}] 🔴 Esperando 'Hey Jarvis'...")
                while True:
                    time.sleep(0.1)
                    
        except KeyboardInterrupt:
            print(f"\n[{self.get_timestamp()}] 🛑 Deteniendo sistema...")
        except Exception as e:
            print(f"[{self.get_timestamp()}] ❌ Error: {e}")

if __name__ == "__main__":
    whisper_live = LiveWhisper()
    whisper_live.start()