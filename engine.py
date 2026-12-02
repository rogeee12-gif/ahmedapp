import threading
import time
import unicodedata
from datetime import datetime

from i18n import translate, translate_status
from providers import APIFootballProvider, OddsPapiProvider, TipwinStatusProvider


def normalize_team_name(value):
    if not value:
        return ""
    value = unicodedata.normalize("NFKC", str(value)).strip().lower()
    replacements = {
        " fc": "",
        " afc": "",
        " club": "",
        " youth": " under",
    }
    for source, target in replacements.items():
        value = value.replace(source, target)
    return " ".join(value.split())


class MatchEngine:
    def __init__(self, storage, settings, on_update=None, notification=None):
        self.storage = storage
        self.settings = settings
        self.on_update = on_update
        self.notification = notification
        self.running = False
        self.thread = None
        self.matches_checked = 0
        self.last_error = "No errors"
        self.notification_reasons = "No notification reason recorded"

        self.api_provider = APIFootballProvider(settings)
        self.odds_provider = OddsPapiProvider(settings)
        self.tipwin_provider = TipwinStatusProvider(settings)

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False

    def _run(self):
        interval = max(5, int(self.settings.get("poll_interval_seconds", 30)))
        while self.running:
            try:
                self._poll_once()
            except Exception as exc:
                self.last_error = f"Unexpected error: {exc}"
                self._publish()
            time.sleep(interval)

    def _poll_once(self):
        matches, api_status = self.api_provider.fetch_live_matches()
        odds_statuses = self.odds_provider.fetch_statuses()
        tipwin_statuses = self.tipwin_provider.fetch_statuses()
        tipico_statuses = odds_statuses

        selected = set(self.settings.get("selected_platforms", ["Tipico", "Tipwin"]))
        eligible_count = 0

        for match in matches:
            self.matches_checked += 1
            if not self._is_complete_match(match):
                self.notification_reasons = "Incomplete match data"
                continue

            if not self._is_halftime(match):
                self.notification_reasons = "Match is not at half-time"
                continue

            eligible_count += 1
            match_id = str(match["id"])
            home = normalize_team_name(match["home"])
            away = normalize_team_name(match["away"])

            for platform in ("Tipico", "Tipwin"):
                if platform not in selected:
                    continue
                statuses = tipico_statuses if platform == "Tipico" else tipwin_statuses
                market_status = self._find_market_status(statuses, home, away)

                if not market_status or market_status == "Unknown":
                    self.notification_reasons = f"{platform}: Market status is Unknown"
                    continue
                if market_status not in ("Suspended", "Closed"):
                    self.notification_reasons = (
                        f"{platform}: Market is not suspended or closed"
                    )
                    continue
                if self.storage.has_sent(match_id, platform):
                    self.notification_reasons = (
                        f"{platform}: An alert was already sent for this match"
                    )
                    continue

                if self.notification:
                    language = self.settings.get("language", "en")
                    title = translate("notification_title", language)
                    text = translate(
                        "notification_body",
                        language,
                        home=match["home"],
                        away=match["away"],
                        platform=platform,
                        market_status=translate_status(market_status, language),
                    )
                    self.notification.notify(title, text)
                self.storage.mark_sent(
                    match_id,
                    platform,
                    market_status,
                )
                self.notification_reasons = f"{platform}: Alert sent"

        data = {
            "api_football_status": api_status,
            "odds_status": self.odds_provider.status,
            "tipico_status": self.odds_provider.status,
            "tipwin_status": self.tipwin_provider.status,
            "match_count": eligible_count,
            "last_update": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "last_error": self.last_error,
            "matches_checked": self.matches_checked,
            "notification_reasons": self.notification_reasons,
        }
        self.storage.save_diagnostics(data)
        self._publish(data)

    def _publish(self, data=None):
        if data is None:
            data = self.storage.get_diagnostics()
            data["last_error"] = self.last_error
            data["matches_checked"] = self.matches_checked
            data["notification_reasons"] = self.notification_reasons
        if self.on_update:
            self.on_update(data)

    @staticmethod
    def _is_complete_match(match):
        return all(match.get(key) for key in ("id", "home", "away", "status"))

    @staticmethod
    def _is_halftime(match):
        status = str(match.get("status", "")).upper()
        return status in ("HT", "HZ", "HALFTIME", "HALF_TIME")

    @staticmethod
    def _find_market_status(statuses, home, away):
        if not isinstance(statuses, list):
            return "Unknown"
        for item in statuses:
            item_home = normalize_team_name(item.get("home"))
            item_away = normalize_team_name(item.get("away"))
            if item_home == home and item_away == away:
                return item.get("status", "Unknown")
        return "Unknown"
