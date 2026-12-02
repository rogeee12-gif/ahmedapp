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
android.api = 33
android.minapi = 26
android.ndk = 25b
android.archs = arm64-v8a
android.permissions = INTERNET,FOREGROUND_SERVICE,POST_NOTIFICATIONS,RECEIVE_BOOT_COMPLETED
services = HZAlert:service.py:foreground

[buildozer]
log_level = 1
