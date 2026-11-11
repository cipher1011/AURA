
import os
import sys
import time
import queue
import threading
import re

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from intelligence.brain import stream_to_aura
from voice.text_to_speech import speak


def generate_response(user_input, output_queue):

    try:
        for token in stream_to_aura(user_input):
            output_queue.put(("token", token))

        output_queue.put(("done", None))

    except Exception as error:
        output_queue.put(("error", str(error)))


def process_message(user_input):

    if not user_input.strip():
        return

    output_queue = queue.Queue()

    worker = threading.Thread(
        target=generate_response,
        args=(user_input, output_queue),
        daemon=True
    )

    print("\nAURA is thinking...\n")

    start_time = time.time()

    worker.start()

    print("AURA: ", end="", flush=True)

    sentence_buffer = ""

    while True:

        message_type, content = output_queue.get()

        if message_type == "token":

            print(content, end="", flush=True)

            sentence_buffer += content

            # Speak completed sentences while generation continues.
            while True:

                match = re.search(
                    r'(?<=[.!?])\s+',
                    sentence_buffer
                )

                if not match:
                    break

                sentence = sentence_buffer[:match.start()].strip()

                sentence_buffer = sentence_buffer[match.end():]

                if sentence:
                    speak(sentence)

        elif message_type == "done":

            if sentence_buffer.strip():
                speak(sentence_buffer.strip())

            break

        elif message_type == "error":

            print("\n\nAURA ERROR:", content)

            if sentence_buffer.strip():
                speak(sentence_buffer.strip())

            break

    worker.join()

    elapsed_time = time.time() - start_time

    print("\n\n====================================")
    print(f"Response completed in {elapsed_time:.2f} seconds")
    print("====================================")


def text_mode():

    print("\n====================================")
    print("       AURA AI COMPANION")
    print("====================================")

    print("AURA: Hello! I'm ready to talk.")
    print("Type 'exit' to close AURA.")
    print("Type 'clear' to clear the terminal.")

    while True:

        try:
            user_input = input("\nYOU: ").strip()

            if user_input.lower() in ["exit", "quit", "goodbye"]:

                print("\nAURA: Goodbye! I'll be here when you return.")
                break

            if user_input.lower() == "clear":

                os.system("cls" if os.name == "nt" else "clear")
                continue

            if user_input:
                process_message(user_input)

        except KeyboardInterrupt:

            print("\n\nAURA: Conversation interrupted. Goodbye!")
            break


if __name__ == "__main__":
    text_mode()
