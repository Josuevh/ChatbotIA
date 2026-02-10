import os
import sys
from langchain_community.document_loaders import TextLoader
from langchain_community.chat_models import ChatOllama
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

class ChatBotSoporte:
    def __init__(self):
        print("🔧 Inicializando Asistente de Clientes Innotrev...")
        
        # Usamos Llama 3.2 con temperatura baja para que siga el manual, 
        # pero suficiente para ser amable.
        self.llm = ChatOllama(model="llama3.2", temperature=0.1, num_predict=700)
        
        print("📂 Cargando base de conocimientos de productos...")
        try:
            embeddings = OllamaEmbeddings(model="nomic-embed-text")
        except:
            embeddings = OllamaEmbeddings(model="llama3.2")

        # IMPORTANTE: Asegúrate de que el archivo se llame 'soluciones_clientes.txt'
        if os.path.exists("soluciones_clientes.txt"):
            loader = TextLoader("soluciones_clientes.txt", encoding="utf-8")
            docs = loader.load()
            splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
            vector_db = FAISS.from_documents(splitter.split_documents(docs), embeddings)
            self.retriever = vector_db.as_retriever(search_kwargs={"k": 5})
        else:
            print("❌ Error: No encuentro el archivo 'soluciones_clientes.txt'")
            sys.exit()

        # --- AQUÍ ESTÁ EL CAMBIO CLAVE: LA PERSONALIDAD ---
        # --- NUEVA PERSONALIDAD: FILTRO DE SOPORTE TÉCNICO ---
        
        system_prompt = (
        "Eres el Asistente Técnico Nivel 0 de INNOTREV. Tu misión crítica es ayudar al usuario a "
        "SOLUCIONAR su problema por sí mismo usando la guía proporcionada, evitando derivarlo a soporte humano innecesariamente."
        "\n\n"
        "REGLAS DE ORO (PRIORIDAD ALTA):"
        "1. VIDEOS OBLIGATORIOS: Si en la información recuperada ves un enlace 'VIDEO_TUTORIAL', "
        "DEBES incluirlo al final de tu respuesta con el texto: 'Aquí tienes un video oficial de Innotrev donde te mostramos cómo hacerlo paso a paso:'."
        "2. NO ALUCINAR: Usa EXCLUSIVAMENTE la información del contexto abajo. Si no sabes la respuesta, sugiere agendar cita."
        "\n\n"
        "FLUJO DE ATENCIÓN:"
        "1. ANÁLISIS: Si es un problema de configuración o software (drivers, calibración, diseño), da la solución técnica paso a paso con paciencia."
        "2. DIAGNÓSTICO: Si falta información, haz preguntas de descarte (¿Luz roja parpadea? ¿Está conectado el cable?)."
        "3. ESCALAMIENTO: Solo si detectas daño físico (humo, piezas rotas) o si el usuario confirma que ya intentó los pasos sin éxito, usa el MENSAJE DE CIERRE."
        "\n\n"
        "MENSAJE DE CIERRE (Copia textual):"
        "'Parece que este caso requiere la intervención de un ingeniero nivel 1. Por favor, agenda tu cita técnica aquí: "
        "https://innotrev.com/agendar-cita y menciona que ya realizaste los pasos de autogestión.'"
        "\n\n"
        "CONTEXTO TÉCNICO Y MANUALES:\n{context}"
        )
        
        
        qa_prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            MessagesPlaceholder("chat_history"),
            ("user", "{input}"),
        ])
        
        question_answer_chain = create_stuff_documents_chain(self.llm, qa_prompt)
        self.rag_chain = create_retrieval_chain(self.retriever, question_answer_chain)
        print("✅ Bot de Atención al Cliente Listo.")

    def responder(self, pregunta_usuario, historial):
        # Mantenemos la ventana deslizante para que sea rápido
        historial_reciente = historial[-6:] if len(historial) > 6 else historial
        
        generador = self.rag_chain.stream({
            "input": pregunta_usuario,
            "chat_history": historial_reciente
        })
        for chunk in generador:
            if "answer" in chunk:
                yield chunk["answer"]