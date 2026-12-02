from kivy.app import App
from kivy.clock import Clock, mainthread
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.switch import Switch

from engine import MatchEngine
from i18n import translate, translate_status
from notifications import NotificationManager
from storage import Storage


class HZAlertApp(App):
    title = "HZ Alert"

    def build(self):
        Window.clearcolor = (0.06, 0.08, 0.12, 1)
        self.storage = Storage("hz_alert.db")
        self.settings = self.storage.load_settings()
        self.language = self.settings["language"]
        self.notification = NotificationManager(language=self.language)
        self.engine = MatchEngine(
            storage=self.storage,
            settings=self.settings,
            on_update=self.update_ui,
            notification=self.notification,
        )

        self.manager = ScreenManager()
        self._build_screens()
        Clock.schedule_once(lambda dt: self.refresh_ui(), 0.2)
        return self.manager

    def t(self, key, **values):
        return translate(key, self.language, **values)

    def _build_screens(self):
        self.manager.add_widget(self.build_main_screen())
        self.manager.add_widget(self.build_settings_screen())
        self.manager.add_widget(self.build_diagnostics_screen())

    def _add_language_button(self, layout):
        button = Button(text=self.t("switch_language"), size_hint_y=None, height=44)
        button.bind(on_press=lambda *_: self.toggle_language())
        layout.add_widget(button)

    def build_main_screen(self):
        screen = Screen(name="main")
        root = BoxLayout(orientation="vertical", padding=16, spacing=8)

        root.add_widget(Label(
            text="[b]HZ Alert[/b]",
            markup=True,
            font_size="24sp",
            size_hint_y=None,
            height=48,
        ))
        root.add_widget(Label(
            text=self.t("app_description"),
            size_hint_y=None,
            height=42,
        ))
        self._add_language_button(root)

        self.connection_label = Label(text="", size_hint_y=None, height=32)
        self.monitor_label = Label(text="", size_hint_y=None, height=32)
        self.count_label = Label(text="", size_hint_y=None, height=32)
        self.platform_label = Label(text="", size_hint_y=None, height=32)
        self.update_label = Label(text="", size_hint_y=None, height=32)

        for widget in (
            self.connection_label,
            self.monitor_label,
            self.count_label,
            self.platform_label,
            self.update_label,
        ):
            root.add_widget(widget)

        buttons = BoxLayout(size_hint_y=None, height=52, spacing=10)
        start = Button(
            text=self.t("start_monitoring"),
            background_color=(0.12, 0.65, 0.36, 1),
        )
        stop = Button(
            text=self.t("stop_monitoring"),
            background_color=(0.75, 0.25, 0.25, 1),
        )
        start.bind(on_press=lambda *_: self.start_monitoring())
        stop.bind(on_press=lambda *_: self.stop_monitoring())
        buttons.add_widget(start)
        buttons.add_widget(stop)
        root.add_widget(buttons)

        test_button = Button(
            text=self.t("test_notification"),
            size_hint_y=None,
            height=44,
        )
        test_button.bind(on_press=lambda *_: self.test_notification())
        root.add_widget(test_button)

        if self.settings.get("show_diagnostics", False):
            diagnostics = Button(
                text=self.t("developer_diagnostics"),
                size_hint_y=None,
                height=44,
            )
            diagnostics.bind(
                on_press=lambda *_: setattr(self.manager, "current", "diagnostics")
            )
            root.add_widget(diagnostics)

        settings_button = Button(
            text=self.t("settings"),
            size_hint_y=None,
            height=44,
        )
        settings_button.bind(
            on_press=lambda *_: setattr(self.manager, "current", "settings")
        )
        root.add_widget(settings_button)
        screen.add_widget(root)
        return screen

    def build_settings_screen(self):
        screen = Screen(name="settings")
        root = BoxLayout(orientation="vertical", padding=16, spacing=10)
        root.add_widget(Label(
            text=f"[b]{self.t('settings')}[/b]",
            markup=True,
            size_hint_y=None,
            height=40,
        ))
        self._add_language_button(root)

        tipico_row = BoxLayout(size_hint_y=None, height=44)
        tipico_row.add_widget(Label(text="Tipico"))
        self.tipico_switch = Switch(
            active="Tipico" in self.settings["selected_platforms"]
        )
        tipico_row.add_widget(self.tipico_switch)
        root.add_widget(tipico_row)

        tipwin_row = BoxLayout(size_hint_y=None, height=44)
        tipwin_row.add_widget(Label(text="Tipwin"))
        self.tipwin_switch = Switch(
            active="Tipwin" in self.settings["selected_platforms"]
        )
        tipwin_row.add_widget(self.tipwin_switch)
        root.add_widget(tipwin_row)

        demo_row = BoxLayout(size_hint_y=None, height=44)
        demo_row.add_widget(Label(text=self.t("demo_mode")))
        self.demo_switch = Switch(active=self.settings.get("demo_mode", True))
        demo_row.add_widget(self.demo_switch)
        root.add_widget(demo_row)

        interval_row = BoxLayout(size_hint_y=None, height=44)
        interval_row.add_widget(Label(text=self.t("update_interval")))
        self.interval_button = Button(
            text=self.t(
                "seconds",
                count=self.settings.get("poll_interval_seconds", 30),
            ),
            size_hint_x=0.5,
        )
        self.intervals = [15, 30, 60]
        self.interval_button.bind(on_press=self.cycle_interval)
        interval_row.add_widget(self.interval_button)
        root.add_widget(interval_row)

        test_button = Button(
            text=self.t("test_notification"),
            size_hint_y=None,
            height=44,
        )
        test_button.bind(on_press=lambda *_: self.test_notification())
        root.add_widget(test_button)

        save_button = Button(
            text=self.t("save_settings"),
            size_hint_y=None,
            height=44,
        )
        save_button.bind(on_press=lambda *_: self.save_settings())
        root.add_widget(save_button)

        back = Button(text=self.t("back"), size_hint_y=None, height=44)
        back.bind(on_press=lambda *_: setattr(self.manager, "current", "main"))
        root.add_widget(back)
        screen.add_widget(root)
        return screen

    def build_diagnostics_screen(self):
        screen = Screen(name="diagnostics")
        root = BoxLayout(orientation="vertical", padding=16, spacing=8)
        root.add_widget(Label(
            text=f"[b]{self.t('developer_diagnostics')}[/b]",
            markup=True,
            size_hint_y=None,
            height=40,
        ))
        self._add_language_button(root)
        self.diagnostics_label = Label(
            text=self.t("no_errors"),
            halign="left",
            valign="top",
        )
        self.diagnostics_label.bind(
            size=lambda label, size: setattr(label, "text_size", size)
        )
        scroll = ScrollView()
        scroll.add_widget(self.diagnostics_label)
        root.add_widget(scroll)
        back = Button(text=self.t("back"), size_hint_y=None, height=44)
        back.bind(on_press=lambda *_: setattr(self.manager, "current", "main"))
        root.add_widget(back)
        screen.add_widget(root)
        return screen

    def toggle_language(self):
        if self.manager.current == "settings":
            self.save_settings()
        self.language = "de" if self.language == "en" else "en"
        self.settings["language"] = self.language
        self.storage.save_settings(self.settings)
        self.notification.set_language(self.language)
        current_screen = self.manager.current
        self.manager.clear_widgets()
        self._build_screens()
        self.manager.current = current_screen
        self.refresh_ui()

    def cycle_interval(self, *_args):
        current = int(self.settings.get("poll_interval_seconds", 30))
        index = self.intervals.index(current) if current in self.intervals else 0
        next_value = self.intervals[(index + 1) % len(self.intervals)]
        self.settings["poll_interval_seconds"] = next_value
        self.interval_button.text = self.t("seconds", count=next_value)

    def save_settings(self):
        platforms = []
        if self.tipico_switch.active:
            platforms.append("Tipico")
        if self.tipwin_switch.active:
            platforms.append("Tipwin")
        self.settings["selected_platforms"] = platforms
        self.settings["demo_mode"] = self.demo_switch.active
        self.settings["language"] = self.language
        self.storage.save_settings(self.settings)
        self.engine.settings = self.settings

    def start_monitoring(self):
        self.engine.start()
        self.monitor_label.text = self.t("monitoring_running")

    def stop_monitoring(self):
        self.engine.stop()
        self.monitor_label.text = self.t("monitoring_stopped")

    def test_notification(self):
        self.notification.notify(
            self.t("notification_title"),
            self.t(
                "notification_body",
                home="Team A",
                away="Team B",
                platform="Tipico",
                market_status=translate_status("Suspended", self.language),
            ),
        )

    def refresh_ui(self):
        self.update_ui(self.storage.get_diagnostics())

    @mainthread
    def update_ui(self, data):
        if not isinstance(data, dict):
            return
        api = translate_status(data.get("api_football_status", "Not connected"), self.language)
        odds = translate_status(data.get("odds_status", "Not connected"), self.language)
        tipico = translate_status(data.get("tipico_status", "Not connected"), self.language)
        tipwin = translate_status(data.get("tipwin_status", "Not connected"), self.language)
        error = translate_status(data.get("last_error", "No errors"), self.language)
        reason = translate_status(
            data.get("notification_reasons", "No notification reason recorded"),
            self.language,
        )
        count = data.get("match_count", 0)
        last_update = translate_status(
            data.get("last_update", "Not available"),
            self.language,
        )
        checked = data.get("matches_checked", 0)

        self.connection_label.text = self.t("connection_status", status=api)
        self.monitor_label.text = self.t(
            "monitoring_running" if self.engine.running else "monitoring_stopped"
        )
        self.count_label.text = self.t("matches_monitored", count=count)
        self.platform_label.text = self.t(
            "platform_status",
            tipico=tipico,
            tipwin=tipwin,
        )
        self.update_label.text = self.t("last_updated", value=last_update)
        self.diagnostics_label.text = self.t(
            "diagnostics_summary",
            api=api,
            odds=odds,
            tipico=tipico,
            tipwin=tipwin,
            last_update=last_update,
            error=error,
            checked=checked,
            reason=reason,
        )


if __name__ == "__main__":
    HZAlertApp().run()
