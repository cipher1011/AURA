
import json
from datetime import datetime, timezone
from pathlib import Path

# Store memory in the main AURA project directory.
MEMORY_FILE = Path(__file__).resolve().parent.parent / "aura_memory.json"

MAX_MESSAGES = 100


def load_memory():
    if not MEMORY_FILE.exists():
        return []

    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        return []


def save_message(role, message):
    memory = load_memory()

    entry = {
        "role": role,
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    memory.append(entry)
    memory = memory[-MAX_MESSAGES:]

    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(memory, file, indent=4, ensure_ascii=False)


def get_conversation_history():
    return load_memory()


def clear_memory():
    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump([], file, indent=4)
