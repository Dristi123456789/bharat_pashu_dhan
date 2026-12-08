
import streamlit as st
import time
import os
import requests
from groq import Groq
from streamlit_lottie import st_lottie
import json
from PIL import Image
import io
from dotenv import load_dotenv
from pathlib import Path

# Locate the .env file
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Get Groq API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Initialize Groq client
if not GROQ_API_KEY:
    st.error("Groq API key not found. Please check your .env file.")
    st.stop()

groq_client = Groq(api_key=GROQ_API_KEY)

# Model imports
import torch
from model_utils import load_model, predict_breed

# Load model once (at module level)
model, device = load_model("breed_model.pth", num_classes=5)

# ── Groq helper (free, fast, no rate limit issues) ────────────────────────────
@st.cache_data(show_spinner=False)
def ask_groq(question, system_prompt):
    response = groq_client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ],
        max_tokens=300,
        timeout=10
    )
    return response.choices[0].message.content

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;600;700&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #0a1208;
    min-height: 100vh;
}

.stApp::before {
    content: '';
    position: fixed;
    inset: 0;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.04'/%3E%3C/svg%3E");
    pointer-events: none;
    z-index: 0;
    opacity: 0.4;
}

[data-testid="stSidebar"] {
    background: #060d05 !important;
    border-right: 1px solid rgba(134, 179, 70, 0.15) !important;
}
[data-testid="stSidebar"] .stMarkdown h3 {
    color: #86b346 !important;
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    border-bottom: 1px solid rgba(134, 179, 70, 0.2);
    padding-bottom: 10px;
    margin-bottom: 14px;
}
[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    color: #8fa88a !important;
    border: 1px solid rgba(134, 179, 70, 0.18) !important;
    border-radius: 6px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
    padding: 7px 14px !important;
    width: 100% !important;
    margin-bottom: 5px !important;
    text-align: left !important;
    transition: all 0.2s !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(134, 179, 70, 0.12) !important;
    color: #c5e08a !important;
    border-color: rgba(134, 179, 70, 0.4) !important;
}

.hero-eyebrow {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: #86b346;
    background: rgba(134, 179, 70, 0.08);
    border: 1px solid rgba(134, 179, 70, 0.3);
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    margin-bottom: 14px;
}
.hero-title {
    font-family: 'Cormorant Garamond', serif;
    font-size: 3.8rem;
    font-weight: 700;
    color: #e8f0d8;
    margin: 0 0 6px 0;
    line-height: 1.05;
    letter-spacing: -0.02em;
}
.hero-title span { color: #86b346; }
.hero-sub {
    color: #5a7055;
    font-size: 0.95rem;
    font-weight: 300;
    letter-spacing: 0.06em;
    margin-bottom: 36px;
}

.section-heading {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #5a7055;
    border-left: 2px solid #86b346;
    padding-left: 10px;
    margin: 28px 0 14px 0;
}

.result-card {
    background: linear-gradient(160deg, rgba(134, 179, 70, 0.09) 0%, rgba(10, 18, 8, 0.6) 100%);
    border: 1px solid rgba(134, 179, 70, 0.35);
    border-radius: 12px;
    padding: 28px 24px 20px;
    margin: 16px 0;
    text-align: center;
    position: relative;
    overflow: hidden;
}
.result-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, #86b346, transparent);
}
.result-label {
    font-size: 0.62rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #5a7055;
    font-weight: 600;
    margin-bottom: 10px;
}
.result-breed {
    font-family: 'Cormorant Garamond', serif;
    font-size: 2.6rem;
    font-weight: 700;
    color: #b8d878;
    margin: 0 0 4px 0;
    line-height: 1.15;
}
.result-confidence {
    font-size: 0.78rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #6a8a60;
    font-weight: 600;
    margin-bottom: 14px;
}
.conf-track {
    background: rgba(255,255,255,0.06);
    border-radius: 20px;
    height: 6px;
    overflow: hidden;
}
.conf-fill {
    background: linear-gradient(90deg, #86b346 0%, #c5e08a 100%);
    height: 100%;
    border-radius: 20px;
}

.img-frame {
    border: 1px solid rgba(134, 179, 70, 0.25);
    border-radius: 12px;
    overflow: hidden;
    margin: 12px 0;
    background: rgba(255,255,255,0.02);
}

[data-testid="stFileUploader"] {
    background: rgba(134, 179, 70, 0.03) !important;
    border: 1px dashed rgba(134, 179, 70, 0.3) !important;
    border-radius: 10px !important;
    padding: 8px !important;
}
[data-testid="stFileUploader"] label {
    color: #5a7055 !important;
    font-size: 0.88rem !important;
}

.stButton > button {
    background: rgba(134, 179, 70, 0.08) !important;
    color: #86b346 !important;
    border: 1px solid rgba(134, 179, 70, 0.35) !important;
    border-radius: 8px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.04em !important;
    padding: 8px 20px !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: rgba(134, 179, 70, 0.18) !important;
    border-color: #86b346 !important;
    color: #c5e08a !important;
    transform: translateY(-1px) !important;
}

.chat-user {
    background: rgba(20, 35, 15, 0.7);
    border: 1px solid rgba(134, 179, 70, 0.15);
    border-radius: 2px 12px 12px 12px;
    padding: 10px 14px;
    margin: 6px 0;
    color: #8fa88a;
    font-size: 0.88rem;
    max-width: 80%;
}
.chat-app {
    background: rgba(134, 179, 70, 0.06);
    border: 1px solid rgba(134, 179, 70, 0.2);
    border-radius: 12px 12px 12px 2px;
    padding: 10px 14px;
    margin: 6px 0 6px auto;
    color: #c5e08a;
    font-size: 0.88rem;
    max-width: 80%;
}

.stTextInput > div > div > input {
    background: rgba(15, 25, 12, 0.8) !important;
    border: 1px solid rgba(134, 179, 70, 0.25) !important;
    border-radius: 8px !important;
    color: #c5e08a !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.9rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: #86b346 !important;
    box-shadow: 0 0 0 2px rgba(134, 179, 70, 0.12) !important;
}
.stTextInput label {
    color: #5a7055 !important;
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
}

.stSpinner > div { border-top-color: #86b346 !important; }
.stInfo { background: rgba(134, 179, 70, 0.06) !important; border-color: rgba(134, 179, 70, 0.3) !important; color: #c5e08a !important; border-radius: 8px !important; }
div[data-testid="stDeprecationWarning"] { display: none !important; }
hr { border-color: rgba(134, 179, 70, 0.1) !important; margin: 20px 0 !important; }
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(134, 179, 70, 0.2); border-radius: 10px; }

.lang-card {
    background: rgba(134, 179, 70, 0.05);
    border: 1px solid rgba(134, 179, 70, 0.2);
    border-radius: 12px;
    padding: 30px;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# ── Helpers ──────────────────────────────────────────────────────────────────

def load_lottie(file_path: str):
    with open(file_path, "r") as f:
        return json.load(f)

cow_animation = load_lottie("/Users/dristi/Downloads/cow.json")

def render_result_card(breed, confidence, lang):
    label = "Detected Breed" if lang == "English" else "पहचानी गई नस्ल"
    conf_label = "Confidence" if lang == "English" else "विश्वास"
    st.markdown(f"""
    <div class="result-card">
        <div style="font-size:2rem; margin-bottom:8px;">🐄</div>
        <div class="result-label">{label}</div>
        <div class="result-breed">{breed}</div>
        <div class="result-confidence">{conf_label}: {confidence:.1f}%</div>
        <div class="conf-track">
            <div class="conf-fill" style="width:{min(confidence,100):.1f}%"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────

defaults = {
    "phase": 1,
    "language": "English",
    "chat_sessions": [],
    "current_session": None,
    "last_prediction": None,
    "last_image_key": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Phase 1 — Splash ──────────────────────────────────────────────────────────

if st.session_state.phase == 1:
    col1, col2 = st.columns([1, 2])
    with col1:
        st_lottie(cow_animation, height=250, key="cow_splash")
    with col2:
        placeholder = st.empty()
        text = "BHARAT PASUDHAN"
        display_text = ""
        for letter in text:
            display_text += letter
            placeholder.markdown(
                f"<h1 class='hero-title'>{display_text}</h1>",
                unsafe_allow_html=True
            )
            time.sleep(0.12)
        st.markdown("<p class='hero-sub'>Ab Bharat ke pasudhan ko dhundna hua aasaan!</p>",
                    unsafe_allow_html=True)
    time.sleep(0.8)
    st.session_state.phase = 2
    st.rerun()

# ── Phase 2 — Language ────────────────────────────────────────────────────────

elif st.session_state.phase == 2:
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.6, 1])
    with col2:
        st.markdown("""
        <div class='lang-card'>
            <div class='hero-eyebrow'>Welcome · स्वागत</div>
            <h2 class='hero-title' style='font-size:2.4rem; margin-bottom:6px;'>Choose Your<br><span>Language</span></h2>
            <p style='color:#5a7055; font-size:0.9rem; margin-bottom:20px;'>अपनी भाषा चुनें</p>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        language = st.radio("", ["English", "हिन्दी"], index=0, horizontal=True)
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Continue ➡", use_container_width=True):
            st.session_state.language = language
            st.session_state.phase = 3
            st.rerun()

# ── Phase 3 — Main App ────────────────────────────────────────────────────────

elif st.session_state.phase == 3:
    lang = st.session_state.language

    # ── Sidebar ──
    with st.sidebar:
        st.markdown("<br>", unsafe_allow_html=True)
        if lang == "English":
            st.markdown("### 🗂 Previous Chats")
            if st.button("＋  Start New Chat", use_container_width=True):
                new_session = {"title": "New Chat", "messages": []}
                st.session_state.chat_sessions.append(new_session)
                st.session_state.current_session = len(st.session_state.chat_sessions) - 1
                st.session_state.last_prediction = None
                st.session_state.last_image_key = None
            for i, session in enumerate(st.session_state.chat_sessions):
                display_title = session["title"] if session["title"] != "New Chat" else f"Chat {i+1}"
                if st.button(f"💬  {display_title}", key=f"chat_{i}", use_container_width=True):
                    st.session_state.current_session = i
                    st.session_state.last_prediction = None
                    st.session_state.last_image_key = None
        else:
            st.markdown("### 🗂 पिछली चैट")
            if st.button("＋  नई चैट शुरू करें", use_container_width=True):
                new_session = {"title": "नई चैट", "messages": []}
                st.session_state.chat_sessions.append(new_session)
                st.session_state.current_session = len(st.session_state.chat_sessions) - 1
                st.session_state.last_prediction = None
                st.session_state.last_image_key = None
            for i, session in enumerate(st.session_state.chat_sessions):
                display_title = session["title"] if session["title"] != "नई चैट" else f"चैट {i+1}"
                if st.button(f"💬  {display_title}", key=f"chat_{i}", use_container_width=True):
                    st.session_state.current_session = i
                    st.session_state.last_prediction = None
                    st.session_state.last_image_key = None

    # ── Header ──
    st.markdown(f"""
    <div class='hero-eyebrow'>{'AI BREED DETECTOR' if lang=='English' else 'AI नस्ल पहचानकर्ता'}</div>
    <h1 class='hero-title'>🐄 <span>{'BHARAT PASUDHAN' if lang=='English' else 'भारत पशुधन'}</span></h1>
    <p class='hero-sub'>{'Ab Bharat ke pasudhan ko dhundna hua aasaan!' if lang=='English' else 'अब भारत के पशुधन को ढूँढना हुआ आसान!'}</p>
    """, unsafe_allow_html=True)

    current = st.session_state.current_session

    if current is not None:
        session = st.session_state.chat_sessions[current]

        # ── Chat history ──
        if session["messages"]:
            st.markdown(f"<div class='section-heading'>{'Chat History' if lang=='English' else 'चैट इतिहास'}</div>",
                        unsafe_allow_html=True)

            for msg in session["messages"]:
                if msg["role"] == "user":
                    if "image" in msg:
                        image = Image.open(io.BytesIO(msg["image"]))
                        col_img1, col_img2, col_img3 = st.columns([1, 3, 1])
                        with col_img2:
                            st.markdown("<div class='img-frame'>", unsafe_allow_html=True)
                            st.image(image, use_container_width=True)
                            st.markdown("</div>", unsafe_allow_html=True)
                    else:
                        st.markdown(
                            f"<div class='chat-user'>👤 {'You' if lang=='English' else 'आप'}: {msg['content']}</div>",
                            unsafe_allow_html=True
                        )
                else:
                    stored = msg.get("breed_data")
                    if stored:
                        render_result_card(stored["breed"], stored["confidence"], lang)
                    else:
                        st.markdown(f"<div class='chat-app'>{msg['content']}</div>",
                                    unsafe_allow_html=True)

        st.markdown("<hr>", unsafe_allow_html=True)

        # ── Upload Section ──
        st.markdown(f"<div class='section-heading'>{'📷 Upload Cattle Image' if lang=='English' else '📷 पशु की फोटो अपलोड करें'}</div>",
                    unsafe_allow_html=True)

        upload_label = ("Upload a photo or capture from camera"
                        if lang == "English"
                        else "फोटो अपलोड करें या कैमरे से कैप्चर करें")
        uploaded_file = st.file_uploader(upload_label, type=["jpg", "png", "jpeg"],
                                         key=f"file_{current}")

        if uploaded_file is not None:
            image_key = f"{uploaded_file.name}_{uploaded_file.size}"
            image_bytes = uploaded_file.read()
            image = Image.open(io.BytesIO(image_bytes)).convert('RGB')

            col_img1, col_img2, col_img3 = st.columns([1, 3, 1])
            with col_img2:
                st.markdown("<div class='img-frame'>", unsafe_allow_html=True)
                st.image(image, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)

            if st.session_state.last_image_key != image_key:
                with st.spinner("🔍 Analyzing breed..." if lang == "English" else "🔍 नस्ल की पहचान हो रही है..."):
                    prediction = predict_breed(image, model, device)
                    breed = prediction['breed']
                    confidence = prediction['confidence']

                st.session_state.last_prediction = {"breed": breed, "confidence": confidence, "lang": lang}
                st.session_state.last_image_key = image_key

                result_text = (f"Detected Breed: **{breed}** (Confidence: {confidence:.1f}%)"
                               if lang == "English"
                               else f"पहचानी गई नस्ल: **{breed}** (विश्वास: {confidence:.1f}%)")

                session["messages"].append({
                    "role": "user",
                    "content": "Uploaded an image" if lang == "English" else "एक फोटो अपलोड की",
                    "image": image_bytes
                })
                session["messages"].append({
                    "role": "app",
                    "content": result_text,
                    "breed_data": {"breed": breed, "confidence": confidence}
                })
                session["title"] = (f"Breed — {breed}" if lang == "English" else f"नस्ल — {breed}")

            pred = st.session_state.last_prediction
            if pred:
                render_result_card(pred["breed"], pred["confidence"], lang)

        # ── Ask a question ──
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"<div class='section-heading'>{'💬 Ask About Your Breed' if lang=='English' else '💬 नस्ल के बारे में पूछें'}</div>",
                    unsafe_allow_html=True)

        q_label = "Ask anything about your breed..." if lang == "English" else "अपनी नस्ल के बारे में कुछ भी पूछें..."
        col_q1, col_q2 = st.columns([5, 1])
        with col_q1:
            user_question = st.text_input(q_label, key=f"question_{current}", label_visibility="collapsed")
        with col_q2:
            ask_btn = st.button("Ask ➤" if lang == "English" else "पूछें ➤", key=f"ask_{current}", use_container_width=True)

        if ask_btn and user_question:
            # Only call API if this exact question hasn't been asked before
            already_asked = any(
                m["role"] == "user" and m["content"] == user_question
                for m in session["messages"]
            )
            if not already_asked:
                detected = (session['title'].split('—')[1].strip()
                            if '—' in session['title'] else 'Unknown')

                with st.spinner("Thinking..." if lang == "English" else "सोच रहा है..."):
                    try:
                        system_prompt = f"""You are a cattle breed expert assistant helping Indian farmers.
The user's image was detected as the breed: {detected}.
Answer questions about this breed clearly and practically — focus on milk yield, feeding, climate suitability, care, and common diseases.
{"Reply in English. Keep answers to 3-5 sentences." if lang == "English" else "हिंदी में जवाब दें। 3-5 वाक्यों में संक्षिप्त उत्तर दें।"}"""
                        answer_text = ask_groq(user_question, system_prompt)
                    except Exception as e:
                        answer_text = (f"Sorry, couldn't fetch an answer right now. Error: {e}"
                                       if lang == "English"
                                       else f"माफ करें, अभी जवाब नहीं मिल सका। त्रुटि: {e}")

                session["messages"].append({"role": "user", "content": user_question})
                session["messages"].append({"role": "app", "content": answer_text})
            else:
                # Find and show the previous answer
                for i, m in enumerate(session["messages"]):
                    if m["role"] == "user" and m["content"] == user_question:
                        if i + 1 < len(session["messages"]):
                            answer_text = session["messages"][i + 1]["content"]
                            break

            # Always show the last answer
            last_app_msg = next((m["content"] for m in reversed(session["messages"]) if m["role"] == "app" and "breed_data" not in m), None)
            if last_app_msg:
                st.info(last_app_msg)

    else:
        st.markdown(f"""
        <div style='text-align:center; padding:80px 20px; color:#3a5035;'>
            <div style='font-size:3.5rem; margin-bottom:20px; opacity:0.4;'>🐄</div>
            <p style='font-family:"Cormorant Garamond",serif; font-size:1.3rem; font-weight:600; color:#4a6045;'>
                {'Click ➕ "Start New Chat" in the sidebar to begin.' if lang=="English"
                 else 'नई सत्र शुरू करने के लिए साइडबार में ➕ "नई चैट शुरू करें" पर क्लिक करें।'}
            </p>
        </div>
        """, unsafe_allow_html=True)