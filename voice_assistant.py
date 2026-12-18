from speech_service import transcribe_audio, text_to_speech

def process_voice_question(
    audio_file,
    gemini_callback,
    response_language_code="en-IN"
):
    """
    Process a voice question through:
    Speech-to-Text → Gemini → Text-to-Speech
    """

    # 1. Convert audio into text
    transcription = transcribe_audio(audio_file)

    user_text = transcription["transcript"]
    detected_language = transcription["language_code"]

    if not user_text or not user_text.strip():
        raise ValueError("No speech was detected in the recording.")

    # 2. Generate the health assistant response using Gemini
    response_text = gemini_callback(user_text)

    if not response_text:
        raise ValueError("Gemini returned an empty response.")

    # 3. Generate spoken response
    audio_response = None

    if response_language_code == "en-IN":
        audio_response = text_to_speech(
            response_text,
            language_code="en-IN"
        )

    return {
        "user_text": user_text,
        "detected_language": detected_language,
        "response_text": response_text,
        "audio_response": audio_response
    }