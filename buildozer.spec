[app]
title = HZ Alert
package.name = hz_alert
package.domain = org.hzalert
source.dir = .
source.include_exts = py,json,txt
version = 1.0.0
requirements = python3,kivy,pyjnius
orientation = portrait
fullscreen = 0
android.api = 35
android.minapi = 26
android.archs = arm64-v8a
android.permissions = INTERNET,FOREGROUND_SERVICE,FOREGROUND_SERVICE_DATA_SYNC,POST_NOTIFICATIONS,RECEIVE_BOOT_COMPLETED
services = HZAlert:service.py:foreground:sticky:foregroundServiceType=dataSync

[buildozer]
log_level = 2
