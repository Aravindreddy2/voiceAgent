import whisper
import tempfile

# Load model once (fast enough for demo)
model = whisper.load_model("tiny")

def speech_to_text(audio_bytes: bytes) -> dict:
    """
    Converts speech audio to text.
    Returns text + detected language.
    """
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(audio_bytes)
        audio_path = f.name

    result = model.transcribe(audio_path)

    return {
        "text": result["text"].strip(),
        "language": result["language"]
    }
