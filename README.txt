HZ Alert

Windows setup
1. Install Python 3.11 and dependencies: python -m pip install -r requirements.txt
2. Run: python main.py
3. The app starts in demo mode. Demo mode uses synthetic data and must not be used as the final app.
4. Choose English or Deutsch using the language button on the home screen or in Settings.
   The selected language is saved in settings.json and restored on the next launch.

Real providers
1. Set demo_mode to false in settings.json.
2. Add the API-Football key in api_football_key.
3. Configure a verified OddsPapi-compatible endpoint and key.
4. Tipwin remains Unknown until a reliable and legal live source is verified.
5. Never place real API keys in the APK. Use a secure backend for production.

Android build
1. Install WSL2 Ubuntu on Windows 11.
2. Install Buildozer dependencies.
3. Copy the project into Ubuntu storage.
4. Run: buildozer android debug
5. Install the APK from bin/.

Build automatically with GitHub Actions
1. Push the project to a GitHub repository. The Build Android APK workflow runs on pushes and pull requests.
2. Open the repository's Actions tab and select the completed Build Android APK run.
3. Download the HZ-Alert-debug-apk artifact and extract the ZIP file to obtain the APK.
4. Transfer the APK to the phone using USB, cloud storage, or another trusted method.
5. Open the APK on the phone. If prompted, allow the file manager or browser to install unknown apps,
   then continue with installation. If notifications are disabled, enable them in Android app settings.

The workflow creates a debug APK for arm64-v8a, not a Play Store release. A release build should be
signed separately with a protected keystore; never commit signing keys or passwords to the repository.
The Android build uses Kivy and PyJNIus. sqlite3, json, urllib, and other listed Python modules are
from the Python standard library; this project does not import requests.

Android service
The APK declares the polling service as a sticky dataSync foreground service. Android 8+ requires
a foreground notification, Android 13+ requires notification permission, and Android 14+ requires
the foreground service type permission. Battery optimization and manufacturer restrictions must
be tested on the physical device. A continuously running service is not guaranteed by Android.
