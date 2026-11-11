import os
from dotenv import load_dotenv

# Load AURA environment settings.
load_dotenv()

# Professional international English voice.
AURA_VOICE = os.getenv(
    "AURA_TTS_VOICE",
    "en-US-JennyNeural"
)

# Normal speaking speed.
AURA_SPEECH_RATE = os.getenv(
    "AURA_SPEECH_RATE",
    "+0%"
)

# Normal speaking volume.
AURA_SPEECH_VOLUME = os.getenv(
    "AURA_SPEECH_VOLUME",
    "+0%"
)