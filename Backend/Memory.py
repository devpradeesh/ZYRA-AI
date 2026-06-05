import json

MEMORY_FILE = "Data/Memory.json"


def remember(key, value):
    try:
        with open(MEMORY_FILE, "r") as f:
            data = json.load(f)
    except:
        data = {}

    data[key] = value

    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=4)


def recall(key):
    try:
        with open(MEMORY_FILE, "r") as f:
            data = json.load(f)

        return data.get(key, None)

    except:
        return None


def get_all_memory():
    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)

    except:
        return {}


def forget(key):
    try:
        with open(MEMORY_FILE, "r") as f:
            data = json.load(f)

        if key in data:
            del data[key]

            with open(MEMORY_FILE, "w") as f:
                json.dump(data, f, indent=4)

            return True

        return False

    except:
        return False
