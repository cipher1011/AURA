
import asyncio
import os
import tempfile
import time

import edge_tts
import pygame


VOICE = "en-US-AriaNeural"

_mixer_ready = False


def initialise_audio():
    global _mixer_ready

    if not _mixer_ready:
        pygame.mixer.init()
        _mixer_ready = True


async def generate_speech(text, output_file):
    communication = edge_tts.Communicate(
        text,
        VOICE
    )

    await communication.save(output_file)


def speak(text):

    if not text:
        return

    output_file = None

    try:
        initialise_audio()

        with tempfile.NamedTemporaryFile(
            suffix=".mp3",
            delete=False
        ) as audio_file:
            output_file = audio_file.name

        asyncio.run(
            generate_speech(text, output_file)
        )

        pygame.mixer.music.load(output_file)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            time.sleep(0.1)

        pygame.mixer.music.unload()

    except Exception as error:
        print(f"AURA SPEECH ERROR: {error}")

    finally:
        if output_file and os.path.exists(output_file):
            try:
                os.remove(output_file)
            except OSError:
                pass
