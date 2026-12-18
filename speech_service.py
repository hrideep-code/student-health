import os
import io
import base64
from pathlib import Path

from sarvamai import SarvamAI

# LOAD API KEY FROM .env
def load_env_file():
    env_path = (
        Path(__file__).resolve().parent
        / "smartvitals_sarvam_setup"
        / ".env"
    )

    if not env_path.exists():
        return

    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(
            key.strip(),
            value.strip().strip('"').strip("'")
        )


load_env_file()


# SARVAM CLIENT
def get_sarvam_client():
    api_key = os.environ.get("SARVAM_API_KEY")

    if not api_key:
        raise ValueError("SARVAM_API_KEY is missing from .env.")

    return SarvamAI(api_subscription_key=api_key)


# SPEECH TO TEXT
def transcribe_audio(audio_file, language_code=None):

    client = get_sarvam_client()

    if hasattr(audio_file, "getvalue"):
        audio_bytes = audio_file.getvalue()
    elif isinstance(audio_file, bytes):
        audio_bytes = audio_file
    else:
        audio_file.seek(0)
        audio_bytes = audio_file.read()

    audio_stream = io.BytesIO(audio_bytes)

    options = {
        "file": audio_stream,
        "model": "saaras:v4",
        "mode": "transcribe"
    }

    if language_code:
        options["language_code"] = language_code

    response = client.speech_to_text.transcribe(**options)

    return {
        "transcript": response.transcript,
        "language_code": response.language_code
    }


# TEXT TO SPEECH
def text_to_speech(text, language_code="en-IN"):

    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    if language_code != "en-IN":
        raise ValueError(
            "Sarvam Bulbul TTS currently does not document Assamese support."
        )

    if len(text) > 2500:
        raise ValueError("Text exceeds the 2500-character TTS limit.")

    client = get_sarvam_client()

    response = client.text_to_speech.convert(
        text=text,
        language_code=language_code,
        model="bulbul:v4-flash",
        speaker="simran_en_customer"
    )

    if not response.audios:
        raise RuntimeError("Sarvam did not return any audio.")

    return base64.b64decode(response.audios[0])