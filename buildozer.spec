[app]
title = Work Time Calculator
package.name = worktimecalc
package.domain = org.markzero

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,ttf,xlsx,xls,ico
source.exclude_dirs = venv,.venv,.git,.idea,__pycache__

version = 0.1.0
requirements = python3,kivy,pandas,chinese-calendar,openpyxl,numpy,python-dateutil,pytz

orientation = portrait
fullscreen = 0

android.api = 33
android.minapi = 21
android.ndk = 25b
android.sdk_build_tools_version = 34.0.0
android.accept_sdk_license = True
android.archs = arm64-v8a,armeabi-v7a

log_level = 2
warn_on_root = 0

[buildozer]
log_level = 2
build_dir = .buildozer
