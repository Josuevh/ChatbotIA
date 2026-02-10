from langchain_community.chat_models import ChatOllama
import time

print("⏳ Conectando con tu Llama 3 local... (esto usa tu CPU/GPU)")

# 1. En lugar de OpenAI, usamos Ollama
# No hace falta API KEY porque corre en tu máquina
try:
    chat = ChatOllama(model="llama3")

    # 2. La pregunta
    mensaje = "Hola Llama, soy un programador. Dame un consejo de una sola frase."
    
    print("🤔 Pensando...")
    inicio = time.time()
    
    # 3. Invocar
    respuesta = chat.invoke(mensaje)
    
    fin = time.time()
    
    # 4. Resultado
    print("\n" + "="*30)
    print(f"🦙 Llama 3 Dice: {respuesta.content}")
    print("="*30)
    print(f"⏱️ Tiempo de respuesta: {round(fin - inicio, 2)} segundos")

except Exception as e:
    print(f"❌ Error: {e}")
    print("Asegúrate de que la aplicación de Ollama (la llamita) esté abierta en segundo plano.")