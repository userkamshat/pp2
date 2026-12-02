import json
import os

ROOT = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(ROOT, "data")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
LEADERBOARD_FILE = os.path.join(DATA_DIR, "leaderboard.json")

DEFAULT_SETTINGS = {"sound": True, "car_color": "blue", "difficulty": "normal"}

def _ensure_data_folder():
    os.makedirs(DATA_DIR, exist_ok=True)

def load_settings():
    _ensure_data_folder()
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        for key, value in DEFAULT_SETTINGS.items():
            data.setdefault(key, value)
        return data
    except (OSError, json.JSONDecodeError):
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()

def save_settings(settings):
    _ensure_data_folder()
    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)

def load_leaderboard():
    _ensure_data_folder()
    try:
        with open(LEADERBOARD_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []

def save_score(username, score, distance):
    scores = load_leaderboard()
    scores.append({"name": username, "score": int(score), "distance": int(distance)})
    scores.sort(key=lambda item: item.get("score", 0), reverse=True)
    with open(LEADERBOARD_FILE, "w", encoding="utf-8") as file:
        json.dump(scores[:10], file, indent=4)
