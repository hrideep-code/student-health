from speech_service import transcribe_audio
from bodhan_service import bodhan_text_to_speech

def process_voice_question(
    audio_file,
    gemini_callback,
    response_language_code="en-IN"
):
    # 1. Speech-to-Text
    transcription = transcribe_audio(audio_file)

    user_text = transcription["transcript"]
    detected_language = transcription["language_code"]

    if not user_text or not user_text.strip():
        raise ValueError("No speech was detected.")

    # 2. Gemini response
    response_text = gemini_callback(user_text)

    if not response_text or not response_text.strip():
        raise ValueError("Gemini returned an empty response.")

    # 3. Bodhan Text-to-Speech
    language_map = {
        "en-IN": "en",
        "as-IN": "as"
    }

    language_code = language_map.get(response_language_code)

    if not language_code:
        raise ValueError("Unsupported response language.")

    audio_response = bodhan_text_to_speech(
        response_text,
        language_code=language_code
    )

    return {
        "user_text": user_text,
        "detected_language": detected_language,
        "response_text": response_text,
        "audio_response": audio_response
    }