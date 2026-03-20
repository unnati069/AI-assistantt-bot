import streamlit as st
from groq import Groq
import os
import speech_recognition as sr
import pyttsx3
from pypdf import PdfReader
import chromadb

# ------------------ SETUP ------------------
st.set_page_config(page_title="AI Assistant Pro", page_icon="🤖", layout="wide")

# st.caption(f"🧠 Mode: {response_mode}")

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# Memory DB
chroma_client = chromadb.Client()
collection = chroma_client.get_or_create_collection(name="chat_memory")

# Session
if "messages" not in st.session_state:
    st.session_state.messages = []

# ------------------ SIDEBAR ------------------
st.sidebar.title("⚙️ Features")

model = st.sidebar.selectbox(
    "Model",
    ["llama-3.1-8b-instant", "llama-3.1-70b-versatile"]
)

response_mode = st.sidebar.radio(
    "🧠 Response Mode",
    ["Concise", "Detailed"]
)

enable_voice = st.sidebar.toggle("🎤 Voice Input")
enable_tts = st.sidebar.toggle("🔊 Voice Output")
upload_pdf = st.sidebar.file_uploader("📄 Upload PDF", type="pdf")

# ------------------ FUNCTIONS ------------------

def generate_response(messages):
    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.7,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ {str(e)}"


# 🎤 Voice Input
def voice_to_text():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        st.info("Listening...")
        audio = r.listen(source)
    try:
        return r.recognize_google(audio)
    except:
        return "Could not understand audio"


# 🔊 Text to Speech
def speak(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()


# 📄 PDF Reader
def read_pdf(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text


# 💾 Store memory
def save_memory(user, bot):
    collection.add(
        documents=[f"User: {user}\nBot: {bot}"],
        ids=[str(len(st.session_state.messages))]
    )


# ------------------ UI ------------------

st.title("🤖 AI Assistant PRO")
st.caption("Voice + PDF + Memory + ChatGPT UI")

# Display chat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input
user_input = st.chat_input("Ask anything...")

# 🎤 Voice override
if enable_voice:
    if st.button("🎤 Speak"):
        user_input = voice_to_text()

# 📄 PDF context
pdf_text = ""
if upload_pdf:
    pdf_text = read_pdf(upload_pdf)

# ------------------ MAIN ------------------

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

   # 🎯 Dynamic system prompt based on mode
if response_mode == "⚡ Concise":
    system_prompt = "Give short, clear answers in 3-5 lines."
    max_tokens = 300
else:
    system_prompt = "Give detailed, structured explanations with examples."
    max_tokens = 1200

messages = [
    {"role": "system", "content": system_prompt}
] + st.session_state.messages

    # Add PDF context
if pdf_text:
        messages.append({
            "role": "system",
            "content": f"Use this PDF data if relevant:\n{pdf_text[:3000]}"
        })

with st.chat_message("assistant"):
        with st.spinner("Thinking... 🤖"):
            response = generate_response(messages)
            st.markdown(response)

            # 🔊 Speak response
            if enable_tts:
                speak(response)

st.session_state.messages.append({"role": "assistant", "content": response})

    # 💾 Save memory
save_memory(user_input, response)

    