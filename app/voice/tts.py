import edge_tts
from io import BytesIO

VOICE_MAP = {
    "en": "en-IN-NeerjaNeural",
    "hi": "hi-IN-SwaraNeural"
}

def normalize_language(lang: str) -> str:
    if lang and lang.lower().startswith("hi"):
        return "hi"
    return "en"

async def text_to_speech_async(text: str, language: str) -> bytes:
    if not text.strip():
        raise ValueError("Empty TTS input")

    lang = normalize_language(language)
    voice = VOICE_MAP[lang]

    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate="+0%",
        volume="+0%"
    )

    audio_stream = BytesIO()

    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_stream.write(chunk["data"])

    return audio_stream.getvalue()
