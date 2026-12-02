import json
import os
import urllib.request
from datetime import datetime


class APIFootballProvider:
    def __init__(self, settings):
        self.settings = settings
        self.status = "Not connected"

    def fetch_live_matches(self):
        if self.settings.get("demo_mode", True):
            self.status = "Demo data"
            return [{
                "id": "demo-1",
                "home": "Team A",
                "away": "Team B",
                "status": "HT",
                "timestamp": datetime.now().timestamp(),
            }], self.status

        key = self.settings.get("api_football_key", "")
        if not key:
            self.status = "API-Football key not configured"
            return [], self.status

        url = "https://v3.football.api-sports.io/fixtures?live=all"
        request = urllib.request.Request(url, headers={"x-apisports-key": key})
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            self.status = f"Connection error: {exc}"
            return [], self.status

        matches = []
        for fixture in payload.get("response", []):
            teams = fixture.get("teams", {})
            match_status = fixture.get("fixture", {}).get("status", {})
            matches.append({
                "id": str(fixture.get("fixture", {}).get("id", "")),
                "home": teams.get("home", {}).get("name", ""),
                "away": teams.get("away", {}).get("name", ""),
                "status": match_status.get("short", ""),
                "timestamp": fixture.get("fixture", {}).get("timestamp"),
            })
        self.status = "Connected"
        return matches, self.status


class OddsPapiProvider:
    def __init__(self, settings):
        self.settings = settings
        self.status = "Not connected"

    def fetch_statuses(self):
        if self.settings.get("demo_mode", True):
            self.status = "Demo data"
            return [{
                "home": "Team A",
                "away": "Team B",
                "status": "Suspended",
                "provider": "OddsPapi",
            }]

        base_url = self.settings.get("odds_api_base_url", "")
        key = self.settings.get("oddspapi_key", "")
        if not base_url or not key:
            self.status = "OddsPapi not configured"
            return []

        url = base_url.rstrip("/") + "?market=halftime"
        request = urllib.request.Request(url, headers={"Authorization": f"Bearer {key}"})
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            self.status = f"Connection error: {exc}"
            return []

        statuses = []
        for item in payload.get("data", payload if isinstance(payload, list) else []):
            statuses.append({
                "home": item.get("home_team") or item.get("home"),
                "away": item.get("away_team") or item.get("away"),
                "status": item.get("status") or item.get("market_status") or "Unknown",
            })
        self.status = "Connected"
        return statuses


class TipwinStatusProvider:
    def __init__(self, settings):
        self.settings = settings
        self.status = "No verified source available"

    def fetch_statuses(self):
        if self.settings.get("demo_mode", True):
            self.status = "Demo data"
            return [{
                "home": "Team A",
                "away": "Team B",
                "status": "Suspended",
                "provider": "Tipwin",
            }]

        # No Tipwin endpoint is assumed. Unknown until a verified legal feed is configured.
        self.status = "No verified source available"
        return []
