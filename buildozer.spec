[app]

# (str) Title of your application
title = Pendulum Simulator

# (str) Package name
package.name = pendulum_simulator

# (str) Package domain (needed for android/ios packaging)
package.domain = org.example

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json

# (list) List of inclusions using pattern matching
#source.include_patterns = assets/*,images/*.png

# (list) Source files to exclude (let empty to not exclude anything)
#source.exclude_exts = spec

# (list) List of directory to exclude (let empty to not exclude anything)
#source.exclude_dirs = tests, bin, venv

# (list) List of exclusions using pattern matching
#source.exclude_patterns = license,images/*/*.jpg

# (str) Application versioning (method 1)
version = 1.0.0

# (str) Application versioning (method 2)
# version.regex = __version__ = ['"](.*)['"]
# version.filename = %(source.dir)s/main.py

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy

# (str) Custom source folders for requirements
# Sets custom source for any requirements with recipes
# requirements.source =

# (str) Presplash of the application
presplash.filename = %(source.dir)s/data/presplash.png

# (str) Icon of the application
icon.filename = %(source.dir)s/data/icon.png

# (str) Supported orientation (one of landscape, sensorLandscape, portrait or all)
orientation = portrait

# (list) List of service to declare
#services = NAME:ENTRYPOINT_TO_PY,NAME2:ENTRYPOINT2_TO_PY

#
# OSX Specific
#

# (str) Author of this application
author = User

# (str) Description of the application
description = Simulation de pendule multiple sans frottement avec tracé des articulations

#
# Android specific
#

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 1

# (string) Presplash background color (for android toolchain)
# Supported formats are: #RRGGBB #AARRGGBB or one of the following names:
# red, blue, green, black, white, gray, cyan, magenta, yellow, lightgray,
# darkgray, grey, lightgrey, darkgrey, aqua, fuchsia, lime, maroon, navy,
# olive, purple, silver, teal.
#android.presplash_color = #0D0D1A

# (string) Presplash animation using Lottie format
#android.presplash_lottie = %(source.dir)s/data/presplash.json

# (list) Permissions
android.permissions = INTERNET

# (list) features (adds uses-feature -tags to manifest)
#android.features = android.hardware.touchscreen

# (int) Target Android API, should be as high as possible.
android.api = 33

# (int) Minimum API your APK / AAB will support.
android.minapi = 21

# (int) Android SDK version to use
android.sdk = 33

# (str) Android NDK version to use (use r25c for compatibility with python-for-android)
android.ndk = 25c

# (int) Android NDK API to use. This is the minimum API your app will support, it should usually match android.minapi.
android.ndk_api = 21

# (bool) Use --private data storage (True) or --dir public storage (False)
android.private_storage = True

# (str) Android NDK directory (if empty, it will be automatically downloaded.)
#android.ndk_path =

# (str) Android SDK directory (if empty, it will be automatically downloaded.)
#android.sdk_path =

# (str) ANT directory (if empty, it will be automatically downloaded.)
#android.ant_path =

# (bool) If True, then skip trying to update the Android sdk
# This can be useful to avoid excess Internet downloads or to save time
android.skip_update = False

# (bool) If True, then automatically accept SDK licenses
android.accept_sdk_license = True

# (str) Android arch to build for (arm64-v8a, armeabi-v7a, x86, x86_64)
android.arch = arm64-v8a

# (str) Android entry point, default is ok for Kivy-based app
#android.entrypoint = org.kivy.android.PythonActivity

# (str) Full name including package path of the Java class that implements Android Activity
#android.activity_class_name = org.kivy.android.PythonActivity

# (str) Extra xml to write directly inside the <manifest> element of AndroidManifest.xml
#android.manifest_extra =

# (str) Extra xml to write directly inside the <manifest><application> tag of AndroidManifest.xml
#android.manifest_application_extra =

# (str) Extra xml to write directly inside the <manifest><application><activity> tag of AndroidManifest.xml
#android.manifest_activity_extra =

# (str) Intent filters for the main activity
#android.intent_filters =

# (str) Launch mode for the main activity
#android.launch_mode = standard

# (list) Android additional libraries to copy into libs/armeabi
#android.add_libs_armeabi = libs/android/*.so

# (list) Android additional libraries to copy into libs/armeabi-v7a
#android.add_libs_armeabi_v7a = libs/android7/*.so

# (list) Android additional libraries to copy into libs/arm64-v8a
#android.add_libs_arm64_v8a = libs/android8/*.so

# (list) Android additional libraries to copy into libs/x86
#android.add_libs_x86 = libs/android_x86/*.so

# (list) Android additional libraries to copy into libs/x86_64
#android.add_libs_x86_64 = libs/android_x86_64/*.so

# (bool) Whether to build as a bundle (AAB) instead of APK
android.build_aab = False

# (str) The format used to package the app for release mode (aab or apk).
android.release_artifact = apk

# (str) The python-for-android branch to use (stable, master, develop)
p4a.branch = stable

# (str) OUYA Console specific
# (str) OUYA console category (game, app)
# If you leave this blank, OUYA will set it to "game"
#ouya.category = game

# (str) OUYA console icon filename
#ouya.icon.filename = %(source.dir)s/data/ouya_icon.png

#
# iOS specific
#

# (str) Path to a custom xcodebuild file with your provisioning profiles and signing certificates
#ios.xcodebuild =

# (str) Name of the certificate to use for signing the debug version
#ios.codesign.debug =

# (str) Name of the certificate to use for signing the release version
#ios.codesign.release =

#
# Buildozer specific
#

# (str) Log level (one of debug, info, warning, error, critical)
log_level = debug

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1

# (str) Path to build artifact storage, absolute or relative to spec file
# build_dir = ./.buildozer

# (str) Path to build output (i.e. .apk, .aab, .ipa) storage
# bin_dir = ./bin

#    -----------------------------------------------------------------------------
#    List as sections
#
# You can define multiple "list as" sections. For example:
#
# [build]
# source.files = main.py
# source.files = utils.py
#
# is equivalent to:
#
# source.files = main.py,utils.py
#
#    -----------------------------------------------------------------------------
#
#    PROFILE: RELEASE
#
# [profile:release]
# log_level = error
# android.release_artifact = aab
#
#    -----------------------------------------------------------------------------
#
#    PROFILE: DEBUG
#
# [profile:debug]
# log_level = debug
# android.release_artifact = apk
#
#    -----------------------------------------------------------------------------