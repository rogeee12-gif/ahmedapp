import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime


class Storage:
    def __init__(self, db_name="hz_alert.db", settings_path=None):
        self.db_name = db_name
        self.settings_path = settings_path or os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "settings.json",
        )
        self._ensure_directory()
        self._initialize()

    def _ensure_directory(self):
        directory = os.path.dirname(os.path.abspath(self.db_name))
        if directory:
            os.makedirs(directory, exist_ok=True)

    @contextmanager
    def _connect(self):
        connection = sqlite3.connect(self.db_name)
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _initialize(self):
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS sent_alerts (
                    match_id TEXT NOT NULL,
                    platform TEXT NOT NULL,
                    status TEXT NOT NULL,
                    sent_at TEXT NOT NULL,
                    PRIMARY KEY (match_id, platform)
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS app_diagnostics (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
                """
            )

    def load_settings(self):
        settings = {
            "api_football_key": "",
            "oddspapi_key": "",
            "odds_api_base_url": "",
            "odds_api_market": "halftime",
            "selected_platforms": ["Tipico", "Tipwin"],
            "poll_interval_seconds": 30,
            "demo_mode": True,
            "show_diagnostics": False,
            "language": "en",
        }
        if os.path.exists(self.settings_path):
            with open(self.settings_path, "r", encoding="utf-8") as settings_file:
                settings.update(json.load(settings_file))
        settings["language"] = "de" if settings.get("language") == "de" else "en"
        return settings

    def save_settings(self, settings):
        with open(self.settings_path, "w", encoding="utf-8") as settings_file:
            json.dump(settings, settings_file, ensure_ascii=False, indent=2)

    def save_diagnostics(self, data):
        with self._connect() as connection:
            for key, value in data.items():
                connection.execute(
                    "INSERT INTO app_diagnostics(key, value) VALUES (?, ?) "
                    "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                    (key, json.dumps(value, ensure_ascii=False)),
                )

    def get_diagnostics(self):
        defaults = {
            "api_football_status": "Not connected",
            "odds_status": "Not connected",
            "tipico_status": "Not connected",
            "tipwin_status": "Not connected",
            "match_count": 0,
            "last_update": "Not available",
            "last_error": "No errors",
            "matches_checked": 0,
            "notification_reasons": "No notification reason recorded",
        }
        with self._connect() as connection:
            rows = connection.execute("SELECT key, value FROM app_diagnostics").fetchall()
        for key, value in rows:
            decoded = json.loads(value)
            if isinstance(decoded, str) and any(
                0x0600 <= ord(character) <= 0x08FF for character in decoded
            ):
                continue
            defaults[key] = decoded
        return defaults

    def has_sent(self, match_id, platform):
        with self._connect() as connection:
            row = connection.execute(
                "SELECT 1 FROM sent_alerts WHERE match_id=? AND platform=?",
                (str(match_id), platform),
            ).fetchone()
        return row is not None

    def mark_sent(self, match_id, platform, status):
        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR IGNORE INTO sent_alerts(match_id, platform, status, sent_at)
                VALUES (?, ?, ?, ?)
                """,
                (str(match_id), platform, status, datetime.now().isoformat()),
            )
