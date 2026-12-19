from bodhan_service import bodhan_text_to_speech

audio = bodhan_text_to_speech(
    "নমস্কাৰ! SMARTVITALS লৈ আপোনাক স্বাগতম।",
    language_code="as"
)

with open("bodhan_assamese_test.wav", "wb") as file:
    file.write(audio)

print("Assamese TTS API test successful!")