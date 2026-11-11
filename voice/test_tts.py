from voice.text_to_speech import speak
from voice.voice_config import AURA_VOICE


def test_aura_voice():

    print("\n====================================")
    print("       AURA VOICE TEST")
    print("====================================")

    print(f"Selected voice: {AURA_VOICE}")

    message = (
        "Hello! I am AURA, your personal AI companion. "
        "My voice is now configured for South African English. "
        "I am ready to assist you."
    )

    print("\nAURA is preparing to speak...\n")

    speak(message)

    print("\nVoice test completed.")


if __name__ == "__main__":
    test_aura_voice()