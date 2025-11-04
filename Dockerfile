# Dockerfile para Ollama con Llama 3.2
FROM ollama/ollama:latest

# Exponer el puerto por defecto de Ollama
EXPOSE 11434

# Crear un script de inicialización para descargar el modelo
RUN echo '#!/bin/bash\n\
# Iniciar Ollama en segundo plano\n\
ollama serve &\n\
\n\
# Esperar a que Ollama esté listo\n\
echo "Esperando a que Ollama inicie..."\n\
sleep 5\n\
\n\
# Descargar el modelo Llama 3.2:3b\n\
echo "Descargando modelo llama3.2:3b..."\n\
ollama pull llama3.2:3b\n\
\n\
echo "Modelo descargado. Ollama listo para usar."\n\
\n\
# Mantener el contenedor ejecutándose\n\
wait' > /usr/local/bin/start-ollama.sh && \
    chmod +x /usr/local/bin/start-ollama.sh

# Sobrescribir el ENTRYPOINT y CMD para ejecutar nuestro script
ENTRYPOINT ["/bin/bash"]
CMD ["/usr/local/bin/start-ollama.sh"]
