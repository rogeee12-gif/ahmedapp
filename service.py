import time
from settings import load_settings
from engine import MatchEngine
from storage import Storage
from notifications import NotificationManager


def main():
    storage = Storage("/data/data/org.hzalert.app/files/hz_alert.db")
    settings = load_settings()
    notification = NotificationManager(language=settings.get("language", "en"))
    engine = MatchEngine(
        storage=storage,
        settings=settings,
        notification=notification,
    )
    engine.start()
    while True:
        time.sleep(60)
