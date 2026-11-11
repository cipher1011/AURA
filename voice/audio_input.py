
import sounddevice as sd
import numpy as np


# AURA microphone configuration.
MICROPHONE_DEVICE = 5
SAMPLE_RATE = 44100
CHANNELS = 1
RECORDING_DURATION = 5


def record_audio(duration=RECORDING_DURATION):
    """Record audio from AURA's selected microphone."""

    print("\nAURA: Listening...")
    print("Speak now!")

    audio = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="float32",
        device=MICROPHONE_DEVICE
    )

    sd.wait()

    print("AURA: Recording completed.")

    return audio.flatten()


def test_microphone():
    """Test microphone recording and calculate audio volume."""

    try:
        audio = record_audio()

        # Convert float32 samples to float64 to prevent overflow.
        audio_64 = audio.astype(np.float64)

        # Check that the recording contains valid audio values.
        if not np.all(np.isfinite(audio_64)):
            print("Error: Recording contains invalid audio values.")
            return

        # Calculate the RMS volume safely.
        volume = np.sqrt(np.mean(np.square(audio_64)))

        # Measure the loudest recorded sample.
        peak = np.max(np.abs(audio_64))

        print("\n========== MICROPHONE TEST ==========")
        print(f"Samples recorded: {len(audio)}")
        print(f"Recording duration: {RECORDING_DURATION} seconds")
        print(f"Audio volume (RMS): {volume:.6f}")
        print(f"Peak volume: {peak:.6f}")

        if volume < 0.001:
            print("Warning: Very low microphone volume.")
        else:
            print("Microphone is working!")

        print("=====================================")

    except Exception as error:
        print(f"\nAURA Microphone Error: {error}")


if __name__ == "__main__":
    test_microphone()
