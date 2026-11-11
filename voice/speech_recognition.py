
import os
import time
from collections import deque

import numpy as np
import sounddevice as sd
from vosk import Model, KaldiRecognizer


# ==========================================
# AURA MICROPHONE CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "vosk-model-small-en-us-0.15"
)

MICROPHONE_DEVICE = 5
MIC_SAMPLE_RATE = 44100
VOSK_SAMPLE_RATE = 16000

CHANNELS = 1
CHUNK_DURATION = 0.25

SILENCE_DURATION = 1.2
CALIBRATION_DURATION = 0.75
MIN_SPEECH_DURATION = 0.4
MAX_UTTERANCE_DURATION = 30

MIN_RMS_THRESHOLD = 300

_speech_model = None


# ==========================================
# LOAD VOSK MODEL
# ==========================================

def load_speech_model():

    global _speech_model

    if _speech_model is None:

        print("AURA: Loading speech recognition model...")

        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"Vosk model not found: {MODEL_PATH}"
            )

        _speech_model = Model(MODEL_PATH)

        print("AURA: Speech recognition ready.")

    return _speech_model


# ==========================================
# CAPTURE AUDIO USING sd.rec()
# ==========================================

def capture_audio_chunk():

    samples = int(MIC_SAMPLE_RATE * CHUNK_DURATION)

    audio = sd.rec(
        samples,
        samplerate=MIC_SAMPLE_RATE,
        channels=CHANNELS,
        dtype="int16",
        device=MICROPHONE_DEVICE
    )

    sd.wait()

    return audio.reshape(-1)


# ==========================================
# CALCULATE AUDIO VOLUME
# ==========================================

def calculate_rms(audio):

    if len(audio) == 0:
        return 0

    audio_float = audio.astype(np.float64)

    return float(np.sqrt(np.mean(audio_float ** 2)))


# ==========================================
# CONVERT 44100 Hz TO 16000 Hz
# ==========================================

def convert_audio_for_vosk(audio):

    if audio is None or len(audio) == 0:
        return b""

    audio = np.asarray(audio, dtype=np.int16)

    source_positions = np.arange(len(audio))

    target_length = int(
        len(audio) * VOSK_SAMPLE_RATE / MIC_SAMPLE_RATE
    )

    target_positions = np.linspace(
        0,
        len(audio) - 1,
        target_length
    )

    resampled = np.interp(
        target_positions,
        source_positions,
        audio.astype(np.float32)
    )

    resampled = np.clip(
        resampled,
        -32768,
        32767
    ).astype(np.int16)

    return resampled.tobytes()


# ==========================================
# TRANSCRIBE AUDIO
# ==========================================

def transcribe_audio(model, audio):

    try:

        audio_data = convert_audio_for_vosk(audio)

        if not audio_data:
            return ""

        recognizer = KaldiRecognizer(
            model,
            VOSK_SAMPLE_RATE
        )

        recognizer.AcceptWaveform(audio_data)

        import json

        result = json.loads(recognizer.FinalResult())

        return result.get("text", "").strip()

    except Exception as error:

        print("AURA transcription error:", error)

        return ""


# ==========================================
# CALIBRATE MICROPHONE
# ==========================================

def calibrate_microphone():

    print("AURA: Calibrating microphone...")
    print("Please remain quiet for a moment.")

    noise_levels = []

    number_of_chunks = int(
        CALIBRATION_DURATION / CHUNK_DURATION
    )

    for _ in range(number_of_chunks):

        audio = capture_audio_chunk()

        noise_levels.append(
            calculate_rms(audio)
        )

    average_noise = float(np.mean(noise_levels))

    threshold = max(
        MIN_RMS_THRESHOLD,
        average_noise * 2.0
    )

    print(
        f"AURA: Microphone calibrated. "
        f"Detection threshold: {threshold:.0f}"
    )

    return threshold


# ==========================================
# DETECT AND RECORD COMPLETE UTTERANCE
# ==========================================

def record_utterance():

    threshold = calibrate_microphone()

    print("\nAURA is listening... Speak naturally.")

    pre_roll = deque(maxlen=2)

    recorded_chunks = []

    speech_started = False

    silence_time = 0.0
    speech_time = 0.0
    utterance_time = 0.0

    while True:

        audio = capture_audio_chunk()

        volume = calculate_rms(audio)

        utterance_time += CHUNK_DURATION

        if not speech_started:

            pre_roll.append(audio)

            if volume >= threshold:

                speech_started = True

                recorded_chunks.extend(pre_roll)

                speech_time = CHUNK_DURATION

                print("AURA: Speech detected...")

            continue

        recorded_chunks.append(audio)

        if volume >= threshold:

            speech_time += CHUNK_DURATION
            silence_time = 0.0

        else:

            silence_time += CHUNK_DURATION

        if silence_time >= SILENCE_DURATION:

            break

        if utterance_time >= MAX_UTTERANCE_DURATION:

            print("AURA: Maximum recording duration reached.")

            break

    if not speech_started or speech_time < MIN_SPEECH_DURATION:

        print("AURA: I didn't catch that. Please try again.")

        return ""

    complete_audio = np.concatenate(recorded_chunks)

    print("AURA: Processing your speech...")

    return complete_audio


# ==========================================
# PUBLIC SPEECH RECOGNITION FUNCTION
# ==========================================

def listen_for_speech():

    try:

        model = load_speech_model()

        audio = record_utterance()

        if audio is None or len(audio) == 0:
            return ""

        recognised_text = transcribe_audio(
            model,
            audio
        )

        if recognised_text:

            print(f"\nYOU: {recognised_text}\n")

        else:

            print("AURA: I couldn't understand that. Please repeat.")

        return recognised_text

    except KeyboardInterrupt:

        print("\nAURA: Listening stopped.")

        return ""

    except Exception as error:

        print("\nAURA Speech Recognition Error:", error)

        return ""


# ==========================================
# STANDALONE TEST
# ==========================================

if __name__ == "__main__":

    print("\n====================================")
    print("       AURA VOICE TEST")
    print("====================================")

    while True:

        print("\nSay something to AURA.")

        text = listen_for_speech()

        if text:
            print("Recognised:", text)

        print("\nPress Ctrl+C to stop.")
