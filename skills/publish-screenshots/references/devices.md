# Phones, watch, desktop, video

Last check: 2026-12-27. Read the help of the tool if a command changed. The simulators of Apple need macOS.

## iOS simulator

```
xcrun simctl list devices booted
xcrun simctl ui <id> appearance dark            # or light
xcrun simctl status_bar <id> override --time 9:41 --batteryState charged --batteryLevel 100 --wifiBars 3 --cellularBars 4
xcrun simctl launch <id> <bundle> -AppleLanguages "(fr)" -AppleLocale fr_FR
xcrun simctl io <id> screenshot home.png
xcrun simctl status_bar <id> clear               # at the end
```

## Android emulator or device

```
adb devices
adb shell "cmd uimode night yes"                 # or no
adb shell settings put global sysui_demo_allowed 1
adb shell am broadcast -a com.android.systemui.demo -e command clock -e hhmm 1000
adb shell am broadcast -a com.android.systemui.demo -e command notifications -e visible false
adb exec-out screencap -p > home.png             # in PowerShell, use: adb shell screencap, then adb pull
adb shell am broadcast -a com.android.systemui.demo -e command exit
```

Then put back the theme that you found.

## Move in the application

Use the test tool of the project (Maestro, Detox, XCUITest, Espresso, Playwright for Electron). A deep link is more stable
than a sequence of touches. Wait for an element, not for a number of seconds.

## Traps seen in real projects

- A system window ("application does not respond", permission) covers the screen. Look for it before each image.
- The theme changes, but the open screen keeps the old one. Start the screen again.
- The status bar resets after a restart.
- A long page made of several images: a fixed bar appears more than one time, or the end is missing.
- A frozen clock blocks an animation or a wait. Freeze the date only, and let the timers run.
- A small image stretched on the page. Take it at the real density of the device.
- Two captures on the same device at the same time. Use one device for each capture.

## Video

Real speed, one action, 15 to 30 seconds, understandable without sound, with captions. Start on the result, not on a logo.
Give the page a fixed image, and no automatic start with sound.
