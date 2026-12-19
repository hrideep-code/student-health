import os
import sys
from pathlib import Path

from sarvamai import SarvamAI


def load_env_file():
    """Load simple KEY=VALUE entries from the project-root .env file."""
    env_path = Path(__file__).resolve().parent / ".env"
    if not env_path.exists():
        raise FileNotFoundError(
            "Missing .env file. Create it in the project root with "
            "SARVAM_API_KEY=your_api_key"
        )

    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def main():
    load_env_file()

    api_key = os.environ.get("SARVAM_API_KEY")
    if not api_key or api_key == "PASTE_YOUR_SARVAM_API_KEY_HERE":
        raise RuntimeError(
            "Set your real SARVAM_API_KEY in the project-root .env file."
        )

    if len(sys.argv) < 2:
        raise SystemExit(
            "Usage: python test_sarvam_stt.py path\\to\\audio.wav"
        )

    audio_path = Path(sys.argv[1])
    if not audio_path.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    client = SarvamAI(api_subscription_key=api_key)

    with audio_path.open("rb") as audio_file:
        response = client.speech_to_text.transcribe(
            file=audio_file,
            model="saaras:v4",
            mode="transcribe",
        )

    print("Transcript:", response.transcript)
    print("Detected language:", response.language_code)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"API test failed: {exc}")
        raise
