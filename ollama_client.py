"""
Cliente para interactuar con Ollama
Usar después de procesar comandos de voz
"""
import requests
import json

class OllamaClient:
    def __init__(self, base_url="http://localhost:11434"):
        """
        Inicializa el cliente de Ollama

        Args:
            base_url: URL base del servidor Ollama (default: http://localhost:11434)
        """
        self.base_url = base_url
        self.model = "llama3.2:3b"

    def generate(self, prompt, stream=False):
        """
        Genera una respuesta usando Llama 3.2

        Args:
            prompt: El texto de entrada/comando
            stream: Si True, retorna respuesta en streaming

        Returns:
            La respuesta generada por el modelo
        """
        url = f"{self.base_url}/api/generate"

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": stream
        }

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()

            if stream:
                # Streaming response
                for line in response.iter_lines():
                    if line:
                        json_response = json.loads(line)
                        if not json_response.get('done', False):
                            yield json_response.get('response', '')
            else:
                # Single response
                result = response.json()
                return result.get('response', '')

        except requests.exceptions.RequestException as e:
            print(f"❌ Error conectando con Ollama: {e}")
            return None

    def chat(self, messages):
        """
        Modo chat con historial de conversación

        Args:
            messages: Lista de mensajes en formato [{"role": "user", "content": "..."}]

        Returns:
            La respuesta del modelo
        """
        url = f"{self.base_url}/api/chat"

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            result = response.json()
            return result.get('message', {}).get('content', '')
        except requests.exceptions.RequestException as e:
            print(f"❌ Error en chat con Ollama: {e}")
            return None


# Ejemplo de uso
if __name__ == "__main__":
    client = OllamaClient()

    # Ejemplo 1: Generación simple
    print("🤖 Ejemplo de generación simple:")
    response = client.generate("¿Qué es Python?")
    print(f"Respuesta: {response}\n")

    # Ejemplo 2: Streaming
    print("🤖 Ejemplo de streaming:")
    print("Respuesta: ", end="")
    for chunk in client.generate("Explica qué es un asistente de voz", stream=True):
        print(chunk, end="", flush=True)
    print("\n")

    # Ejemplo 3: Chat con contexto
    print("🤖 Ejemplo de chat con contexto:")
    messages = [
        {"role": "user", "content": "Mi nombre es Jarvis"},
        {"role": "assistant", "content": "Mucho gusto, Jarvis. ¿En qué puedo ayudarte?"},
        {"role": "user", "content": "¿Cuál es mi nombre?"}
    ]
    response = client.chat(messages)
    print(f"Respuesta: {response}")