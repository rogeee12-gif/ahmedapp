import logging

from i18n import translate


class NotificationManager:
    def __init__(self, language="en"):
        self._android = False
        self.set_language(language)
        try:
            from jnius import autoclass

            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            NotificationCompatBuilder = autoclass(
                "androidx.core.app.NotificationCompat$Builder"
            )
            NotificationChannel = autoclass("android.app.NotificationChannel")
            NotificationManagerClass = autoclass("android.app.NotificationManager")
            BuildVersion = autoclass("android.os.Build$VERSION")
            self._android = True
            self._context = PythonActivity.mActivity
            self._builder_class = NotificationCompatBuilder
            self._notification_manager_class = NotificationManagerClass
            self._channel_class = NotificationChannel
            self._build_version = BuildVersion
        except Exception:
            self._android = False

    def set_language(self, language):
        self.language = language if language in ("en", "de") else "en"
        self._channel_id = f"hz_alert_notifications_{self.language}"

    def _ensure_channel(self):
        if not self._android:
            return
        if self._build_version.SDK_INT >= 26:
            channel = self._channel_class(
                self._channel_id,
                translate("notification_channel", self.language),
                self._notification_manager_class.IMPORTANCE_HIGH,
            )
            manager = self._context.getSystemService("notification")
            manager.createNotificationChannel(channel)

    def notify(self, title, text):
        if not self._android:
            logging.info("NOTIFICATION: %s - %s", title, text)
            return

        try:
            from jnius import autoclass

            self._ensure_channel()
            builder = self._builder_class(self._context, self._channel_id)
            builder.setSmallIcon(17301659)
            builder.setContentTitle(title)
            builder.setContentText(text)
            builder.setStyle(
                autoclass("androidx.core.app.NotificationCompat$BigTextStyle").bigText(text)
            )
            builder.setAutoCancel(True)
            manager = self._context.getSystemService("notification")
            manager.notify(1, builder.build())
        except Exception as exc:
            logging.error("Android notification failed: %s", exc)
