
import re

from PySide6.QtCore import QThread, Signal

from intelligence.brain import stream_to_aura
from voice.text_to_speech import speak


class AIWorker(QThread):

    token_received = Signal(str)
    finished_response = Signal()
    error_occurred = Signal(str)

    def run(self):

        sentence_buffer = ""

        try:

            for token in stream_to_aura(self.message):

                self.token_received.emit(token)

                sentence_buffer += token

                # Speak complete sentences as they arrive.
                while True:

                    match = re.search(
                        r'(?<=[.!?])\s+',
                        sentence_buffer
                    )

                    if not match:
                        break

                    sentence = sentence_buffer[
                        :match.start()
                    ].strip()

                    sentence_buffer = sentence_buffer[
                        match.end():
                    ]

                    if sentence:
                        speak(sentence)

            # Speak any remaining text.
            if sentence_buffer.strip():
                speak(sentence_buffer.strip())

            self.finished_response.emit()

        except Exception as error:

            self.error_occurred.emit(str(error))

    def __init__(self, message):

        super().__init__()

        self.message = message
