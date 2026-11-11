
import ollama

from intelligence.personality import AURA_PERSONALITY
from intelligence.memory import (
    save_message,
    get_conversation_history
)

MODEL = "llama3.2:1b"

AI_OPTIONS = {
    "num_gpu": 0,
    "num_ctx": 2048,
    "num_predict": 180,
    "num_thread": 4,
    "temperature": 0.7
}


def stream_to_aura(message):

    history = get_conversation_history()

    messages = [
        {
            "role": "system",
            "content": AURA_PERSONALITY
            + "\nKeep responses natural, useful and concise."
        }
    ]

    for item in history[-6:]:
        messages.append({
            "role": item["role"],
            "content": item["message"]
        })

    messages.append({
        "role": "user",
        "content": message
    })

    full_response = ""

    response = ollama.chat(
        model=MODEL,
        messages=messages,
        options=AI_OPTIONS,
        stream=True,
        keep_alive="30m"
    )

    for chunk in response:

        token = chunk["message"]["content"]

        if token:
            full_response += token
            yield token

    # Save conversation after generation finishes.
    save_message("user", message)
    save_message("assistant", full_response.strip())
