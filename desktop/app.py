
import sys
import re

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from intelligence.brain import stream_to_aura
from voice.text_to_speech import speak


# ==========================================
# AURA AI BACKGROUND WORKER
# ==========================================

class AIWorker(QThread):

    token_received = Signal(str)
    finished_response = Signal()
    error_occurred = Signal(str)

    def __init__(self, message):
        super().__init__()

        self.message = message

    def run(self):

        sentence_buffer = ""

        try:

            for token in stream_to_aura(self.message):

                self.token_received.emit(token)

                sentence_buffer += token

                # Speak completed sentences progressively.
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

            # Speak remaining text.
            if sentence_buffer.strip():
                speak(sentence_buffer.strip())

            self.finished_response.emit()

        except Exception as error:

            self.error_occurred.emit(str(error))


# ==========================================
# AURA DESKTOP APPLICATION
# ==========================================

class AuraWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.worker = None
        self.current_response_label = None

        self.setWindowTitle("AURA AI Companion")
        self.resize(1200, 760)
        self.setMinimumSize(900, 600)

        self.setStyleSheet("""

            QMainWindow, QWidget {
                background-color: #0b1020;
                color: #e8ecf8;
                font-family: Segoe UI;
            }

            QFrame#sidebar {
                background-color: #10172a;
                border-right: 1px solid #202b43;
            }

            QFrame#header {
                background-color: #10172a;
                border-bottom: 1px solid #202b43;
            }

            QLabel#logo {
                color: #8b9cff;
                font-size: 27px;
                font-weight: bold;
                letter-spacing: 4px;
            }

            QLabel#subtitle {
                color: #7886a5;
                font-size: 11px;
            }

            QLabel#status {
                color: #55d6a5;
                font-size: 12px;
            }

            QLabel#welcome {
                font-size: 28px;
                font-weight: bold;
                color: #edf0ff;
            }

            QLabel#description {
                color: #8b97b4;
                font-size: 14px;
            }

            QPushButton {
                background-color: #18233b;
                color: #dce4ff;
                border: 1px solid #263653;
                border-radius: 9px;
                padding: 11px;
                text-align: left;
            }

            QPushButton:hover {
                background-color: #26385d;
                border-color: #7288ff;
            }

            QPushButton:disabled {
                color: #68738c;
                background-color: #121a2c;
            }

            QPushButton#send {
                background-color: #6579f7;
                color: white;
                font-weight: bold;
                border: none;
                padding: 12px 22px;
            }

            QPushButton#send:hover {
                background-color: #8090ff;
            }

            QLineEdit {
                background-color: #141e33;
                color: white;
                border: 1px solid #293956;
                border-radius: 12px;
                padding: 15px;
                font-size: 14px;
            }

            QLineEdit:focus {
                border: 1px solid #7185ff;
            }

            QScrollArea {
                border: none;
                background: transparent;
            }

        """)

        self.build_interface()

    # ======================================
    # BUILD INTERFACE
    # ======================================

    def build_interface(self):

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # SIDEBAR
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(235)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(20, 25, 20, 20)
        sidebar_layout.setSpacing(15)

        logo = QLabel("AURA")
        logo.setObjectName("logo")

        subtitle = QLabel("YOUR AI COMPANION")
        subtitle.setObjectName("subtitle")

        sidebar_layout.addWidget(logo)
        sidebar_layout.addWidget(subtitle)
        sidebar_layout.addSpacing(25)

        new_chat = QPushButton("+  New Conversation")
        new_chat.clicked.connect(self.new_conversation)

        sidebar_layout.addWidget(new_chat)

        sidebar_layout.addSpacing(20)

        section = QLabel("WORKSPACE")
        section.setObjectName("subtitle")

        sidebar_layout.addWidget(section)

        for name in [
            "💬  Conversations",
            "🧠  Memory",
            "🎙  Voice",
            "⚙  Settings",
        ]:

            sidebar_layout.addWidget(QPushButton(name))

        sidebar_layout.addStretch()

        version = QLabel("AURA v0.4 DEVELOPMENT")
        version.setObjectName("subtitle")

        sidebar_layout.addWidget(version)

        # MAIN CONTENT
        content = QWidget()

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # HEADER
        header = QFrame()
        header.setObjectName("header")
        header.setFixedHeight(65)

        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(25, 10, 25, 10)

        assistant_name = QLabel("AURA Assistant")

        assistant_name.setStyleSheet(
            "font-size: 15px; font-weight: bold;"
        )

        self.status = QLabel("●  Online")
        self.status.setObjectName("status")

        header_layout.addWidget(assistant_name)
        header_layout.addStretch()
        header_layout.addWidget(self.status)

        content_layout.addWidget(header)

        # CHAT AREA
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)

        self.chat_container = QWidget()

        self.chat_layout = QVBoxLayout(
            self.chat_container
        )

        self.chat_layout.setContentsMargins(
            35, 35, 35, 25
        )

        self.chat_layout.setSpacing(18)

        self.chat_layout.addStretch()

        self.show_welcome()

        self.scroll_area.setWidget(
            self.chat_container
        )

        content_layout.addWidget(self.scroll_area)

        # MESSAGE INPUT
        input_frame = QWidget()

        input_layout = QHBoxLayout(input_frame)

        input_layout.setContentsMargins(
            25, 15, 25, 25
        )

        input_layout.setSpacing(12)

        self.message_input = QLineEdit()

        self.message_input.setPlaceholderText(
            "Message AURA..."
        )

        self.message_input.returnPressed.connect(
            self.send_message
        )

        self.send_button = QPushButton("Send")
        self.send_button.setObjectName("send")

        self.send_button.clicked.connect(
            self.send_message
        )

        input_layout.addWidget(self.message_input)
        input_layout.addWidget(self.send_button)

        content_layout.addWidget(input_frame)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content)

    # ======================================
    # WELCOME MESSAGE
    # ======================================

    def show_welcome(self):

        welcome = QLabel("Hello, I'm AURA.")

        welcome.setObjectName("welcome")

        welcome.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        description = QLabel(
            "Your intelligent companion. "
            "A new way to interact with AI."
        )

        description.setObjectName("description")

        description.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.chat_layout.insertWidget(
            0,
            welcome,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        self.chat_layout.insertWidget(
            1,
            description,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

    # ======================================
    # DISPLAY CHAT MESSAGE
    # ======================================

    def add_message(self, message, sender):

        bubble = QLabel(message)

        bubble.setWordWrap(True)

        bubble.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        bubble.setMaximumWidth(650)

        bubble.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Minimum
        )

        if sender == "YOU":

            bubble.setStyleSheet("""

                QLabel {
                    background-color: #293b70;
                    color: white;
                    padding: 14px;
                    border-radius: 12px;
                    font-size: 14px;
                }

            """)

            alignment = Qt.AlignmentFlag.AlignRight

        else:

            bubble.setStyleSheet("""

                QLabel {
                    background-color: #18233b;
                    color: #e8ecf8;
                    padding: 14px;
                    border-radius: 12px;
                    font-size: 14px;
                }

            """)

            alignment = Qt.AlignmentFlag.AlignLeft

        self.chat_layout.insertWidget(
            self.chat_layout.count() - 1,
            bubble,
            alignment=alignment
        )

        self.scroll_to_bottom()

        return bubble

    # ======================================
    # START AI RESPONSE
    # ======================================

    def start_ai_response(self):

        self.current_response_label = self.add_message(
            "AURA is thinking...",
            "AURA"
        )

    # ======================================
    # RECEIVE STREAMING TOKENS
    # ======================================

    def append_ai_token(self, token):

        if self.current_response_label:

            current_text = (
                self.current_response_label.text()
            )

            if current_text == "AURA is thinking...":
                current_text = ""

            self.current_response_label.setText(
                current_text + token
            )

            self.scroll_to_bottom()

    # ======================================
    # SEND MESSAGE TO AURA
    # ======================================

    def send_message(self):

        message = self.message_input.text().strip()

        if not message:
            return

        if self.worker and self.worker.isRunning():
            return

        self.add_message(message, "YOU")

        self.message_input.clear()

        self.message_input.setDisabled(True)
        self.send_button.setDisabled(True)

        self.status.setText("● AURA is thinking...")

        self.start_ai_response()

        self.worker = AIWorker(message)

        self.worker.token_received.connect(
            self.append_ai_token
        )

        self.worker.finished_response.connect(
            self.response_finished
        )

        self.worker.error_occurred.connect(
            self.response_error
        )

        self.worker.start()

    # ======================================
    # RESPONSE COMPLETED
    # ======================================

    def response_finished(self):

        self.status.setText("● Online")

        self.message_input.setDisabled(False)
        self.send_button.setDisabled(False)

        self.message_input.setFocus()

        self.current_response_label = None

    # ======================================
    # RESPONSE ERROR
    # ======================================

    def response_error(self, error):

        self.status.setText("● Response error")

        if self.current_response_label:

            self.current_response_label.setText(
                "AURA encountered an error: " + error
            )

        self.message_input.setDisabled(False)
        self.send_button.setDisabled(False)

        self.current_response_label = None

    # ======================================
    # NEW CONVERSATION
    # ======================================

    def new_conversation(self):

        if self.worker and self.worker.isRunning():
            return

        # Remove all chat widgets except the stretch.
        while self.chat_layout.count() > 1:

            item = self.chat_layout.takeAt(0)

            widget = item.widget()

            if widget:
                widget.deleteLater()

        self.show_welcome()

        self.status.setText("● New conversation")

    # ======================================
    # AUTO SCROLL
    # ======================================

    def scroll_to_bottom(self):

        scrollbar = (
            self.scroll_area.verticalScrollBar()
        )

        scrollbar.setValue(
            scrollbar.maximum()
        )


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

def main():

    app = QApplication(sys.argv)

    app.setFont(
        QFont("Segoe UI", 10)
    )

    window = AuraWindow()

    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
