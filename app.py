import streamlit as st
from ia_engine import ChatBotSoporte
from langchain_core.messages import HumanMessage, AIMessage

# --- CONFIGURACIÓN ESTÉTICA ---
st.set_page_config(page_title="Centro de Ayuda Innotrev", page_icon="👋", layout="centered")

st.markdown("""
    <style>
    .stChatMessage { border-radius: 20px; }
    .stButton button { width: 100%; border-radius: 10px; height: 3em; }
    h1 { color: #1e3a8a; }
    </style>
    """, unsafe_allow_html=True)

# --- INICIALIZACIÓN DE ESTADO ---
if "mensajes_ui" not in st.session_state:
    st.session_state.mensajes_ui = [] # Historial visual
    # Mensaje de bienvenida inicial
    st.session_state.mensajes_ui.append({
        "role": "assistant", 
        "content": "¡Hola! Soy el Asistente Virtual de Innotrev. 👋\n\nSelecciona un problema común arriba o escríbeme abajo cómo puedo ayudarte con tus equipos."
    })

if "chat_history" not in st.session_state:
    st.session_state.chat_history = [] # Memoria de la IA

@st.cache_resource
def cargar_bot():
    return ChatBotSoporte()

bot = cargar_bot()

# --- INTERFAZ DE USUARIO ---
st.title("👋 Ayuda Innotrev")
st.markdown("### ¿Con qué equipo tienes problemas hoy?")

# --- BOTONES DE ACCESO RÁPIDO ---
# Capturamos el clic directamente en una variable
# --- BOTONES DE ACCESO RÁPIDO (TOP CASOS DE SOPORTE) ---
# Estos textos coinciden con lo que escribimos en soluciones_clientes.txt
# para asegurar que la IA encuentre la respuesta exacta.

prompt_accion = None

col1, col2 = st.columns(2)
col3, col4 = st.columns(2)

with col1:
    # Caso 1: Instalación/Activación CardStudio
    if st.button("💳 CardStudio: Instalar y Activar"):
        prompt_accion = "Necesito ayuda con la descarga, instalación y activación de la licencia de CardStudio 2.0."

with col2:
    # Caso 2: Zebra ZC100/300 (Hardware)
    if st.button("🖨️ Cargar Zebra ZC100/300"):
        prompt_accion = "Explícame cómo hacer la carga de tarjetas y poner el ribbon en una impresora Zebra ZC100 o ZC300."

with col3:
    # Caso 3: ZebraDesigner (Software Etiquetas)
    if st.button("🏷️ ZebraDesigner: Instalar/Diseñar"):
        prompt_accion = "Ayúdame con la descarga de Zebra Designer 3 Essentials y a diseñar una etiqueta sencilla."

with col4:
    # Caso 4: El clásico de soporte (Calibración)
    if st.button("🔴 Calibrar Impresora (Luz Roja)"):
        prompt_accion = "Mi impresora de escritorio Zebra tiene luz roja o descalibrada. Necesito calibrarla."

st.markdown("---")
st.caption("O escribe sobre: Drivers, Instalación manual, Diseño de credenciales...")

# --- MOSTRAR HISTORIAL PREVIO ---
for m in st.session_state.mensajes_ui:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

# --- CAPTURA DE INPUT (TEXTO O BOTÓN) ---
prompt_escrito = st.chat_input("O describe tu problema específico aquí...")

# Determinamos cuál usar (El botón gana si se presionó, si no, usamos el escrito)
prompt_final = prompt_accion if prompt_accion else prompt_escrito

# --- LÓGICA DE RESPUESTA ---
if prompt_final:
    # 1. Mostrar mensaje del usuario (Visualmente)
    # Solo lo agregamos al historial UI si NO estaba ya ahí (para evitar duplicados visuales raros)
    st.session_state.mensajes_ui.append({"role": "user", "content": prompt_final})
    with st.chat_message("user"):
        st.markdown(prompt_final)

    # 2. Generar respuesta IA
    with st.chat_message("assistant"):
        contenedor = st.empty()
        texto_completo = ""
        
        # Llamamos al cerebro
        flujo = bot.responder(prompt_final, st.session_state.chat_history)
        
        for pedazo in flujo:
            texto_completo += pedazo
            contenedor.markdown(texto_completo + "▌")
            
        contenedor.markdown(texto_completo)
        
        # 3. Guardar respuesta en memoria
        st.session_state.mensajes_ui.append({"role": "assistant", "content": texto_completo})
        st.session_state.chat_history.extend([
            HumanMessage(content=prompt_final),
            AIMessage(content=texto_completo),
        ])
        
        # Opcional: Forzar recarga AL FINAL para que quede limpio el estado, 
        # pero normalmente no es necesario si el usuario sigue interactuando.