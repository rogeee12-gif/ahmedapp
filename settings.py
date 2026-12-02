import json
import os


def load_settings():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")
    settings = {
        "demo_mode": True,
        "selected_platforms": ["Tipico", "Tipwin"],
        "poll_interval_seconds": 30,
        "show_diagnostics": False,
        "language": "en",
    }
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as settings_file:
            settings.update(json.load(settings_file))
    settings["language"] = "de" if settings.get("language") == "de" else "en"
    return settings
