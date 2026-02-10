import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# 1. Cargar las variables de entorno
load_dotenv()

# Verificación de seguridad (para saber si lee el archivo .env)
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("❌ ERROR CRÍTICO: No se encontró la variable OPENAI_API_KEY.")
    print("Asegúrate de tener el archivo .env creado en la misma carpeta.")
    exit()
else:
    print(f"✅ Llave encontrada (empieza con: {api_key[:5]}...)")

# 2. Intentar la conexión
try:
    print("📡 Enviando mensaje a OpenAI...")
    # Usamos gpt-3.5-turbo que es rápido y barato para pruebas
    chat = ChatOpenAI(model="gpt-3.5-turbo")
    
    # 3. La pregunta
    mensaje = "Hola, soy Josué. Si recibes esto, responde con una frase motivadora corta para un programador."
    respuesta = chat.invoke(mensaje)
    
    # 4. El resultado
    print("\n" + "="*30)
    print(f"🤖 IA Dice: {respuesta.content}")
    print("="*30 + "\n")
    print("✨ ¡PASO 1 COMPLETADO: SISTEMA FUNCIONAL! ✨")

except Exception as e:
    print(f"\n❌ Error al conectar con OpenAI: {e}")
    print("Revisa que tengas saldo en tu cuenta o que la API Key sea correcta.")