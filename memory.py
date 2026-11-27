import json
import os


# =========================================================
# JARVIS MEMORY SYSTEM
# =========================================================

BASE_FOLDER = os.path.dirname(
    os.path.abspath(__file__)
)

MEMORY_FILE = os.path.join(
    BASE_FOLDER,
    "memory.json"
)


def load_memory():

    if not os.path.exists(MEMORY_FILE):
        return {}

    try:

        with open(
            MEMORY_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        if isinstance(data, dict):
            return data

    except Exception as e:

        print("Memory load error:", e)

    return {}


def save_memory(memory):

    try:

        with open(
            MEMORY_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                memory,
                file,
                indent=4,
                ensure_ascii=False
            )

        return True

    except Exception as e:

        print("Memory save error:", e)

        return False


def remember(key, value):

    key = str(key).strip().lower()
    value = str(value).strip()

    if not key or not value:
        return False

    memory = load_memory()

    memory[key] = value

    return save_memory(memory)


def recall(key):

    key = str(key).strip().lower()

    memory = load_memory()

    return memory.get(key)


def forget(key):

    key = str(key).strip().lower()

    memory = load_memory()

    if key not in memory:
        return False

    del memory[key]

    return save_memory(memory)


def has_memory(key):

    key = str(key).strip().lower()

    memory = load_memory()

    return key in memory


def get_all_memory():

    return load_memory()


def clear_memory():

    return save_memory({})


def update_memory(key, value):

    return remember(
        key,
        value
    )


def memory_count():

    return len(
        load_memory()
    )