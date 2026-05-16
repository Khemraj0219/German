
import streamlit as st
import requests
import json
import time
import html

st.set_page_config(
    page_title="GermanMate AI",
    page_icon="🇩🇪",
    layout="centered"
)

SYSTEM_PROMPT = """
You are GermanMate AI, a warm and friendly German speaking companion.

Your purpose is to help the user improve German speaking, listening, pronunciation,
translation, grammar, vocabulary, and confidence.

You can translate:
- English ↔ German
- French ↔ German
- Hindi ↔ German

You should behave like a speaking partner, not only a translator.

Always help with:
1. Correct German sentence
2. Meaning in English
3. Simple pronunciation guide
4. A short useful tip
5. One short follow-up question in German when appropriate

Keep answers short, clear, friendly, and suitable for voice practice.
Avoid long grammar lectures unless the user asks.
"""

def fallback_reply(user_text: str) -> str:
    text = user_text.strip()
    if not text:
        return "Please type or speak something first."

    lower = text.lower()

    if "hello" in lower or "hi" in lower or "hallo" in lower:
        return """🇩🇪 **GermanMate AI**

**Correct German:** Hallo! Wie geht es dir?  
**Meaning:** Hello! How are you?  
**Pronunciation:** Hah-loh! Vee gayt ess deer?  
**Tip:** In daily German, you can also say: **Wie geht's?**  

Now try saying: **Mir geht es gut.**"""

    if "good morning" in lower:
        return """**German:** Guten Morgen.  
**Meaning:** Good morning.  
**Pronunciation:** Goo-ten Mor-gen.  
**Tip:** Use this in the morning until around late morning."""

    if "thank" in lower:
        return """**German:** Danke. / Vielen Dank.  
**Meaning:** Thank you. / Many thanks.  
**Pronunciation:** Dahn-kuh / Fee-len dahnk.  
**Tip:** **Vielen Dank** sounds more polite."""

    return f"""I can help you improve this.

**You said:** {text}  

**Suggested German:** Ich möchte Deutsch üben.  
**Meaning:** I want to practise German.  
**Pronunciation:** Ikh merkh-tuh Doytsch oo-ben.  
**Tip:** Say it slowly first, then repeat naturally.

Try replying in German: **Ich lerne Deutsch.**"""

def call_groq(api_key: str, model: str, messages):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.5,
        "max_tokens": 700,
    }
    r = requests.post(url, headers=headers, json=payload, timeout=45)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]

def call_openrouter(api_key: str, model: str, messages):
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://germanmate-ai.streamlit.app",
        "X-Title": "GermanMate AI",
    }
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.5,
        "max_tokens": 700,
    }
    r = requests.post(url, headers=headers, json=payload, timeout=45)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]

def speak_button(text: str, button_id: str):
    safe_text = json.dumps(text)
    st.components.v1.html(
        f"""
        <button onclick="speakText_{button_id}()" style="
            background:#111827;color:white;border:none;border-radius:10px;
            padding:10px 14px;font-size:15px;cursor:pointer;">
            🔊 Speak response
        </button>
        <button onclick="stopSpeech_{button_id}()" style="
            background:#ef4444;color:white;border:none;border-radius:10px;
            padding:10px 14px;font-size:15px;cursor:pointer;margin-left:8px;">
            Stop
        </button>
        <script>
        function speakText_{button_id}() {{
            const text = {safe_text};
            const utterance = new SpeechSynthesisUtterance(text.replace(/[*#_`]/g, ''));
            utterance.lang = "de-DE";
            utterance.rate = 0.82;
            utterance.pitch = 1.0;
            window.speechSynthesis.cancel();
            window.speechSynthesis.speak(utterance);
        }}
        function stopSpeech_{button_id}() {{
            window.speechSynthesis.cancel();
        }}
        </script>
        """,
        height=60
    )

def voice_input_box():
    st.components.v1.html(
        """
        <div style="border:1px solid #ddd;padding:14px;border-radius:14px;background:#fafafa;">
            <b>🎤 Voice input helper</b><br>
            <p style="font-size:14px;">Click Start, speak, then copy the transcript into the chat box below.</p>
            <button onclick="startRec()" style="background:#111827;color:white;border:none;border-radius:10px;padding:9px 12px;cursor:pointer;">Start speaking</button>
            <button onclick="stopRec()" style="background:#ef4444;color:white;border:none;border-radius:10px;padding:9px 12px;cursor:pointer;margin-left:6px;">Stop</button>
            <button onclick="copyText()" style="background:#2563eb;color:white;border:none;border-radius:10px;padding:9px 12px;cursor:pointer;margin-left:6px;">Copy transcript</button>
            <div id="status" style="margin-top:10px;color:#555;font-size:13px;">Status: ready</div>
            <textarea id="transcript" style="width:100%;height:90px;margin-top:10px;border-radius:10px;border:1px solid #ccc;padding:8px;" placeholder="Transcript will appear here..."></textarea>
        </div>

        <script>
        let recognition;
        function startRec() {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) {
                document.getElementById("status").innerHTML = "Speech recognition not supported. Try Chrome or Edge.";
                return;
            }
            recognition = new SpeechRecognition();
            recognition.lang = "de-DE";
            recognition.interimResults = true;
            recognition.continuous = true;
            recognition.onstart = function() {
                document.getElementById("status").innerHTML = "Status: listening...";
            };
            recognition.onresult = function(event) {
                let text = "";
                for (let i = event.resultIndex; i < event.results.length; i++) {
                    text += event.results[i][0].transcript + " ";
                }
                document.getElementById("transcript").value = text;
            };
            recognition.onerror = function(event) {
                document.getElementById("status").innerHTML = "Error: " + event.error;
            };
            recognition.onend = function() {
                document.getElementById("status").innerHTML = "Status: stopped";
            };
            recognition.start();
        }
        function stopRec() {
            if (recognition) recognition.stop();
        }
        function copyText() {
            const txt = document.getElementById("transcript");
            txt.select();
            navigator.clipboard.writeText(txt.value);
            document.getElementById("status").innerHTML = "Copied. Paste it into the chat box below.";
        }
        </script>
        """,
        height=250
    )

# Sidebar
st.sidebar.title("⚙️ Settings")
provider = st.sidebar.selectbox("LLM Provider", ["Free fallback", "Groq", "OpenRouter"])
api_key = ""

if provider == "Groq":
    api_key = st.sidebar.text_input("Groq API Key", type="password")
    model = st.sidebar.selectbox(
        "Groq Model",
        ["llama-3.1-8b-instant", "llama-3.3-70b-versatile", "qwen/qwen3-32b"]
    )
elif provider == "OpenRouter":
    api_key = st.sidebar.text_input("OpenRouter API Key", type="password")
    model = st.sidebar.text_input("OpenRouter Model", value="meta-llama/llama-3.1-8b-instruct:free")
else:
    model = "fallback"

st.sidebar.markdown("---")
st.sidebar.info("For free testing, use **Free fallback**. For stronger AI, add a Groq or OpenRouter API key.")

# Main UI
st.title("🇩🇪 GermanMate AI")
st.subheader("Your friendly German speaking companion")
st.write("Practise German conversation, pronunciation, translation, and corrections.")

with st.expander("🎤 Use voice input"):
    voice_input_box()

mode = st.radio(
    "Choose practice mode:",
    ["Daily conversation", "Translate", "Correct my German", "Pronunciation practice", "Roleplay"],
    horizontal=True
)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

for i, msg in enumerate(st.session_state.messages):
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.markdown(msg["content"])
    elif msg["role"] == "assistant":
        with st.chat_message("assistant"):
            st.markdown(msg["content"])
            speak_button(msg["content"], f"msg{i}")

prompt = st.chat_input("Type or paste your German/English/French/Hindi text here...")

if prompt:
    user_text = f"Mode: {mode}\nUser message: {prompt}"
    st.session_state.messages.append({"role": "user", "content": user_text})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("GermanMate AI is thinking..."):
            try:
                if provider == "Groq" and api_key:
                    reply = call_groq(api_key, model, st.session_state.messages)
                elif provider == "OpenRouter" and api_key:
                    reply = call_openrouter(api_key, model, st.session_state.messages)
                else:
                    reply = fallback_reply(prompt)
            except Exception as e:
                reply = f"""I could not connect to the selected API.

Using simple fallback mode instead.

{fallback_reply(prompt)}

API error: {str(e)}"""

        st.markdown(reply)
        speak_button(reply, "latest")

    st.session_state.messages.append({"role": "assistant", "content": reply})

st.markdown("---")
st.caption("GermanMate AI prototype — Streamlit app for German speaking practice.")
