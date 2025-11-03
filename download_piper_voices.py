"""
Script para descargar voces de Piper TTS en español desde Hugging Face
"""

import os
import urllib.request
from pathlib import Path

# Crear directorio para las voces
VOICES_DIR = Path("piper_voices")
VOICES_DIR.mkdir(exist_ok=True)

print("=" * 70)
print("DESCARGANDO VOCES DE PIPER TTS PARA ESPAÑOL")
print("=" * 70)

# Voces disponibles en español
VOICES = {
    "es_AR-daniela-high": {
        "name": "Español Argentina - Daniela (Alta Calidad)",
        "model": "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_AR/daniela/high/es_AR-daniela-high.onnx",
        "config": "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_AR/daniela/high/es_AR-daniela-high.onnx.json",
        "size": "~114 MB"
    },
    "es_MX-claude-high": {
        "name": "Español México - Claude (Alta Calidad)",
        "model": "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_MX/claude/high/es_MX-claude-high.onnx",
        "config": "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_MX/claude/high/es_MX-claude-high.onnx.json",
        "size": "~63 MB"
    },
    "es_MX-ald-medium": {
        "name": "Español México - Ald (Calidad Media)",
        "model": "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_MX/ald/medium/es_MX-ald-medium.onnx",
        "config": "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_MX/ald/medium/es_MX-ald-medium.onnx.json",
        "size": "~63 MB"
    },
    "es_ES-sharvard-medium": {
        "name": "Español España - Sharvard (Calidad Media)",
        "model": "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/sharvard/medium/es_ES-sharvard-medium.onnx",
        "config": "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/sharvard/medium/es_ES-sharvard-medium.onnx.json",
        "size": "~77 MB"
    },
    "es_ES-davefx-medium": {
        "name": "Español España - Davefx (Calidad Media)",
        "model": "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/davefx/medium/es_ES-davefx-medium.onnx",
        "config": "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/davefx/medium/es_ES-davefx-medium.onnx.json",
        "size": "~63 MB"
    }
}

def download_file(url, destination):
    """Descarga un archivo con barra de progreso"""
    print(f"\n📥 Descargando: {os.path.basename(destination)}")
    print(f"   URL: {url}")

    def show_progress(block_num, block_size, total_size):
        downloaded = block_num * block_size
        percent = min(downloaded * 100 / total_size, 100)
        bar_length = 50
        filled = int(bar_length * downloaded / total_size)
        bar = '█' * filled + '░' * (bar_length - filled)

        mb_downloaded = downloaded / (1024 * 1024)
        mb_total = total_size / (1024 * 1024)

        print(f'\r   [{bar}] {percent:.1f}% ({mb_downloaded:.1f}/{mb_total:.1f} MB)', end='', flush=True)

    try:
        urllib.request.urlretrieve(url, destination, show_progress)
        print()  # Nueva línea después de la barra de progreso
        print(f"   ✅ Descargado: {destination}")
        return True
    except Exception as e:
        print(f"\n   ❌ Error: {e}")
        return False

def main():
    print("\nVoces disponibles:")
    print()
    for i, (voice_id, info) in enumerate(VOICES.items(), 1):
        print(f"{i}. {info['name']} ({info['size']})")

    print("\n" + "=" * 70)
    choice = input("\n¿Qué voz deseas descargar? (1-5, o 'todas' para todas): ").strip().lower()

    if choice == "todas" or choice == "all":
        voices_to_download = list(VOICES.keys())
    else:
        try:
            idx = int(choice) - 1
            voices_to_download = [list(VOICES.keys())[idx]]
        except (ValueError, IndexError):
            print("❌ Opción inválida")
            return

    print("\n" + "=" * 70)
    print("INICIANDO DESCARGA")
    print("=" * 70)

    for voice_id in voices_to_download:
        info = VOICES[voice_id]
        print(f"\n🎤 Descargando: {info['name']}")
        print("-" * 70)

        # Descargar modelo (.onnx)
        model_path = VOICES_DIR / f"{voice_id}.onnx"
        if not download_file(info['model'], model_path):
            continue

        # Descargar configuración (.onnx.json)
        config_path = VOICES_DIR / f"{voice_id}.onnx.json"
        if not download_file(info['config'], config_path):
            continue

        print(f"\n✅ Voz instalada correctamente: {info['name']}")

    print("\n" + "=" * 70)
    print("DESCARGA COMPLETADA")
    print("=" * 70)
    print(f"\n📁 Voces guardadas en: {VOICES_DIR.absolute()}")
    print("\n💡 Ahora puedes usar estas voces con Piper TTS en tu proyecto")
    print()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Descarga cancelada por el usuario")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")