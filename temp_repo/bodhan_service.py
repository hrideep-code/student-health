
import os
import json
from pathlib import Path

import requests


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

# BODHAN TEXT TO SPEECH
def bodhan_text_to_speech(text, language_code="en"):
    import io
    import wave
    import re

    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    api_key = os.environ.get("BODHAN_API_KEY")

    if not api_key:
        try:
            import streamlit as st
            api_key = st.secrets.get("BODHAN_API_KEY")
        except Exception:
            pass

    if not api_key:
        raise ValueError("BODHAN_API_KEY is missing.")

    voices = {
        "en": "Arun",
        "as": "Ankur"
    }

    if language_code not in voices:
        raise ValueError("Only English and Assamese are supported.")

    # Split text into manageable chunks at sentence boundaries.
    sentences = re.split(r'(?<=[.!?।])\s+', text.strip())
    chunks = []
    current_chunk = ""

    for sentence in sentences:
        if len(sentence) > 1000:
            words = sentence.split()
            for word in words:
                if len(current_chunk) + len(word) + 1 > 1000:
                    chunks.append(current_chunk.strip())
                    current_chunk = word
                else:
                    current_chunk += " " + word
            continue

        if len(current_chunk) + len(sentence) + 1 > 1000:
            chunks.append(current_chunk.strip())
            current_chunk = sentence
        else:
            current_chunk += " " + sentence

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    audio_parts = []

    url = "https://api.bodhan.ai/v1/audio/speech"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    for chunk in chunks:
        payload = {
            "model": "indic-speak",
            "input": chunk,
            "voice": voices[language_code],
            "instructions": json.dumps({"lang": language_code})
        }

        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=90
        )

        if response.status_code != 200:
            raise RuntimeError(
                f"Bodhan TTS failed: {response.status_code} - "
                f"{response.text}"
            )

        audio_parts.append(response.content)

    # Combine WAV chunks into one WAV file.
    combined_audio = io.BytesIO()

    with wave.open(combined_audio, "wb") as output:
        for index, audio_data in enumerate(audio_parts):
            with wave.open(io.BytesIO(audio_data), "rb") as source:
                if index == 0:
                    output.setparams(source.getparams())
                elif source.getparams()[:3] != output.getparams()[:3]:
                    raise RuntimeError("Audio chunks have incompatible formats.")

                output.writeframes(source.readframes(source.getnframes()))

    return combined_audio.getvalue()