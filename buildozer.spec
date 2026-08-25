[app]

title = PulseMeter
package.name = pulsemeter
package.domain = org.pulse
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
main.filename = pulse_app.py
version = 0.1
requirements = python3,kivy
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 34
android.minapi = 24
android.ndk = 25b
android.accept_sdk_license = True
log_level = 2
warn_on_root = 1

[buildozer]

log_level = 2
warn_on_root = 1
