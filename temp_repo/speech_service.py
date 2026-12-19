import os
import io
from pathlib import Path

from sarvamai import SarvamAI


# LOAD API KEY FROM LOCAL .ENV OR STREAMLIT CLOUD SECRETS
def load_env_file():
    env_path = (
        Path(__file__).resolve().parent
        / "smartvitals_sarvam_setup"
        / ".env"
    )

    if env_path.exists():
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


def get_sarvam_api_key():
    api_key = os.environ.get("SARVAM_API_KEY")

    if not api_key:
        try:
            import streamlit as st
            api_key = st.secrets.get("SARVAM_API_KEY")
        except Exception:
            pass

    if not api_key:
        raise ValueError("SARVAM_API_KEY is missing.")

    return api_key


# SARVAM CLIENT
def get_sarvam_client():
    return SarvamAI(
        api_subscription_key=get_sarvam_api_key()
    )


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