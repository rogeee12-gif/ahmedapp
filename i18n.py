TRANSLATIONS = {
    "en": {
        "app_description": "Live football monitoring with half-time alerts",
        "switch_language": "Switch to Deutsch",
        "connection_status": "Data connection: {status}",
        "monitoring_running": "Monitoring: Running",
        "monitoring_stopped": "Monitoring: Stopped",
        "matches_monitored": "Matches monitored: {count}",
        "platform_status": "Tipico: {tipico} | Tipwin: {tipwin}",
        "last_updated": "Last updated: {value}",
        "start_monitoring": "Start monitoring",
        "stop_monitoring": "Stop monitoring",
        "test_notification": "Test notification",
        "developer_diagnostics": "Developer diagnostics",
        "settings": "Settings",
        "demo_mode": "Demo mode",
        "update_interval": "Update interval",
        "seconds": "{count} seconds",
        "save_settings": "Save settings",
        "back": "Back",
        "no_errors": "No errors",
        "notification_title": "HZ ALERT",
        "notification_channel": "HZ Alert notifications",
        "notification_body": (
            "Match: {home} vs {away}\n"
            "Status: Half Time (HT)\n"
            "Platform: {platform}\n"
            "Market status: {market_status}"
        ),
        "diagnostics_summary": (
            "API-Football: {api}\n"
            "OddsPapi: {odds}\n"
            "Tipico: {tipico}\n"
            "Tipwin: {tipwin}\n"
            "Last updated: {last_update}\n"
            "Connection errors: {error}\n"
            "Matches checked: {checked}\n"
            "Notification decision: {reason}"
        ),
        "status": {
            "Not connected": "Not connected",
            "Demo data": "Demo data",
            "API-Football key not configured": "API-Football key not configured",
            "OddsPapi not configured": "OddsPapi not configured",
            "Connected": "Connected",
            "No verified source available": "No verified source available",
            "Unknown": "Unknown",
            "Suspended": "Suspended",
            "Closed": "Closed",
            "No errors": "No errors",
            "Not available": "Not available",
            "No notification reason recorded": "No notification reason recorded",
            "Incomplete match data": "Incomplete match data",
            "Match is not at half-time": "Match is not at half-time",
            "Market status is Unknown": "Market status is Unknown",
            "Market is not suspended or closed": "Market is not suspended or closed",
            "An alert was already sent for this match": (
                "An alert was already sent for this match"
            ),
            "Alert sent": "Alert sent",
        },
        "dynamic_status": {
            "Connection error: ": "Connection error: ",
            "Unexpected error: ": "Unexpected error: ",
        },
    },
    "de": {
        "app_description": "Live-Fußballüberwachung mit Halbzeit-Benachrichtigungen",
        "switch_language": "Zu Englisch wechseln",
        "connection_status": "Datenverbindung: {status}",
        "monitoring_running": "Überwachung: Aktiv",
        "monitoring_stopped": "Überwachung: Angehalten",
        "matches_monitored": "Überwachte Spiele: {count}",
        "platform_status": "Tipico: {tipico} | Tipwin: {tipwin}",
        "last_updated": "Zuletzt aktualisiert: {value}",
        "start_monitoring": "Überwachung starten",
        "stop_monitoring": "Überwachung stoppen",
        "test_notification": "Benachrichtigung testen",
        "developer_diagnostics": "Entwicklerdiagnose",
        "settings": "Einstellungen",
        "demo_mode": "Demomodus",
        "update_interval": "Aktualisierungsintervall",
        "seconds": "{count} Sekunden",
        "save_settings": "Einstellungen speichern",
        "back": "Zurück",
        "no_errors": "Keine Fehler",
        "notification_title": "HZ-ALARM",
        "notification_channel": "HZ-Alarm-Benachrichtigungen",
        "notification_body": (
            "Spiel: {home} gegen {away}\n"
            "Spielstatus: Halbzeit (HT)\n"
            "Anbieter: {platform}\n"
            "Marktstatus: {market_status}"
        ),
        "diagnostics_summary": (
            "API-Football: {api}\n"
            "OddsPapi: {odds}\n"
            "Tipico: {tipico}\n"
            "Tipwin: {tipwin}\n"
            "Zuletzt aktualisiert: {last_update}\n"
            "Verbindungsfehler: {error}\n"
            "Geprüfte Spiele: {checked}\n"
            "Benachrichtigungsentscheidung: {reason}"
        ),
        "status": {
            "Not connected": "Nicht verbunden",
            "Demo data": "Demodaten",
            "API-Football key not configured": "API-Football-Schlüssel nicht konfiguriert",
            "OddsPapi not configured": "OddsPapi nicht konfiguriert",
            "Connected": "Verbunden",
            "No verified source available": "Keine verifizierte Datenquelle verfügbar",
            "Unknown": "Unbekannt",
            "Suspended": "Ausgesetzt",
            "Closed": "Geschlossen",
            "No errors": "Keine Fehler",
            "Not available": "Nicht verfügbar",
            "No notification reason recorded": "Kein Benachrichtigungsgrund erfasst",
            "Incomplete match data": "Spieldaten unvollständig",
            "Match is not at half-time": "Das Spiel ist nicht in der Halbzeitpause",
            "Market status is Unknown": "Marktstatus unbekannt",
            "Market is not suspended or closed": "Der Markt ist weder ausgesetzt noch geschlossen",
            "An alert was already sent for this match": (
                "Für dieses Spiel wurde bereits eine Benachrichtigung gesendet"
            ),
            "Alert sent": "Benachrichtigung gesendet",
        },
        "dynamic_status": {
            "Connection error: ": "Verbindungsfehler: ",
            "Unexpected error: ": "Unerwarteter Fehler: ",
        },
    },
}


def translate(key, language="en", **values):
    language = language if language in TRANSLATIONS else "en"
    return TRANSLATIONS[language][key].format(**values)


def translate_status(value, language="en"):
    language = language if language in TRANSLATIONS else "en"
    if not isinstance(value, str):
        return value

    translations = TRANSLATIONS[language]
    if value in translations["status"]:
        return translations["status"][value]

    prefix, separator, detail = value.partition(": ")
    if separator and detail in translations["status"]:
        return f"{prefix}: {translations['status'][detail]}"

    for source_prefix, target_prefix in translations["dynamic_status"].items():
        if value.startswith(source_prefix):
            return target_prefix + value[len(source_prefix):]

    return value
