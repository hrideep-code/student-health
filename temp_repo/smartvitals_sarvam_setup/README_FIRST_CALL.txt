SARVAM SPEECH-TO-TEXT: FIRST API CALL

1. Copy test_sarvam_stt.py and .env into your SMARTVITALS project root
   (the folder containing requirements.txt).
2. Merge the .gitignore entries into your existing .gitignore.
   Do not replace other existing ignore rules.
3. Add this line to requirements.txt:
   sarvamai
4. Open .env and replace the placeholder with your Sarvam API key:
   SARVAM_API_KEY=your_real_key
   Do not share or commit this file.
5. Activate your project's virtual environment.
6. Install the SDK:
   pip install sarvamai
7. Record or place a short WAV/MP3 file (30 seconds or less) in the project.
8. Run:
   python test_sarvam_stt.py sample.wav

The script uses Saaras v4 in transcribe mode. It prints the transcript
and detected language code. Assamese is supported as as-IN.

NOTE:
A real API result cannot be produced until your API key is entered and
an audio file is available. Never paste the API key into this chat.
