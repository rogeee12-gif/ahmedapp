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
android.accept_sdk_license = True
android.permissions = INTERNET,FOREGROUND_SERVICE,POST_NOTIFICATIONS,RECEIVE_BOOT_COMPLETED
services = HZAlert:service.py:foreground
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
