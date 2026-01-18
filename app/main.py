from fastapi import (
    FastAPI,
    UploadFile,
    File,
    HTTPException,
    WebSocket,
    WebSocketDisconnect
)
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import io
import uuid

from app.intent.detector import detect_intent
from app.rag.generator import generate_answer
from app.voice.stt import speech_to_text
from app.voice.tts import text_to_speech_async

# -------------------------------
# App
# -------------------------------
app = FastAPI(
    title="QuantixOne Voice & Text Chatbot",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------
# Session memory
# -------------------------------
sessions = {}

# -------------------------------
# Models
# -------------------------------
class TextQueryRequest(BaseModel):
    query: str

# -------------------------------
# Hinglish grammar words
# -------------------------------
HINGLISH_HINTS = [
    "ke", "hai", "kya", "batao", "ka", "ki",
    "mein", "mera", "meri", "tum", "mujhe",
    "wala", "wali", "kyunki", "phir"
]

# -------------------------------
# Language detection (TEXT FIRST)
# -------------------------------
def detect_final_language(text: str, whisper_lang: str | None = None) -> str:
    text_lower = text.lower()

    # Strong English signal
    if all(ord(c) < 128 for c in text):
        return "en"

    # Hinglish / Hindi grammar
    if any(w in text_lower for w in HINGLISH_HINTS):
        return "hi"

    # Whisper fallback
    if whisper_lang and whisper_lang.startswith("hi"):
        return "hi"

    return "en"

# -------------------------------
# Pricing plan detection
# -------------------------------
def detect_pricing_plan(text: str) -> str | None:
    t = text.lower()

    if "starter" in t:
        return "STARTER"
    if "partner" in t:
        return "PARTNER"
    if "ultimate" in t:
        return "ULTIMATE"
    if "enterprise" in t:
        return "ENTERPRISE"

    return None

# -------------------------------
# Noise / garbage filter
# -------------------------------
def is_garbage(text: str) -> bool:
    words = text.split()
    if len(words) < 2:
        return True
    if len(set(words)) == 1 and len(words) > 4:
        return True
    return False

# -------------------------------
# REST
# -------------------------------
@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/text-query")
def text_query(payload: TextQueryRequest):
    language = detect_final_language(payload.query)
    answer = generate_answer(payload.query, language)
    return {"answer": answer}

@app.post("/voice-query")
async def voice_query(file: UploadFile = File(...)):
    audio_bytes = await file.read()

    stt = speech_to_text(audio_bytes)
    user_text = stt.get("text", "").strip()
    whisper_lang = stt.get("language", "en")

    if not user_text:
        raise HTTPException(400, "No speech detected")

    language = detect_final_language(user_text, whisper_lang)
    answer_text = generate_answer(user_text, language)
    audio = await text_to_speech_async(answer_text, language)

    return StreamingResponse(io.BytesIO(audio), media_type="audio/mpeg")

# -------------------------------
# WebSocket Voice Chat
# -------------------------------
@app.websocket("/ws/voice")
async def websocket_voice_chat(websocket: WebSocket):
    await websocket.accept()

    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        "last_text": None
    }

    print(f"[WS CONNECTED] {session_id}")

    try:
        while True:
            audio_chunk = await websocket.receive_bytes()

            try:
                stt = speech_to_text(audio_chunk)
            except Exception as e:
                print("[STT ERROR]", e)
                continue

            user_text = stt.get("text", "").strip()
            whisper_lang = stt.get("language", "en")

            # Silence / noise rejection
            if not user_text or len(user_text) < 3 or is_garbage(user_text):
                continue

            # Duplicate / echo protection
            if sessions[session_id]["last_text"] == user_text:
                continue

            sessions[session_id]["last_text"] = user_text

            language = detect_final_language(user_text, whisper_lang)
            intent = detect_intent(user_text)

            print(f"[USER] ({language}) [{intent}] {user_text}")

            # -------------------------------
            # RESPONSE LOGIC
            # -------------------------------
            if intent == "BOOK_DEMO":
                response_text = (
                    "Please select the date when you want to start the trial or book a demo"
                )

            elif intent == "PRICING":
                plan = detect_pricing_plan(user_text)

                if plan:
                    response_text = generate_answer(
                        f"Explain the QuantixOne {plan.capitalize()} pricing plan in detail.",
                        language
                    )
                else:
                    response_text = generate_answer(
                        "Explain all QuantixOne pricing plans and their differences.",
                        language
                    )

            elif intent == "PRODUCTS":
                response_text = generate_answer(
                    "Explain QuantixOne products and solutions", language
                )

            else:
                response_text = generate_answer(user_text, language)

            if not response_text:
                continue

            audio = await text_to_speech_async(response_text, language)
            await websocket.send_bytes(audio)

    except WebSocketDisconnect:
        print(f"[WS DISCONNECTED] {session_id}")
        sessions.pop(session_id, None)
