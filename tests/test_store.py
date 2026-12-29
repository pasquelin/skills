"""Tests of the script of publish-store-review, on small seeded projects."""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "publish-store-review", "scripts", "scan_app.py")
MANIFEST = '<manifest xmlns:android="a" xmlns:tools="t">%s</manifest>'
ASK = '<uses-permission android:name="android.permission.%s"%s/>'


class Store(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.top = box.name

    def put(self, name, text):
        path = os.path.join(self.top, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)

    def scan(self):
        done = subprocess.run([sys.executable, SCRIPT, self.top], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(done.returncode, 0, done.stdout)
        return done.stdout.decode("utf-8").replace("\r", "")

    def test_android_permissions_and_their_origin(self):
        self.put("package.json", '{"dependencies": {"expo": "58", "react-native": "1"}}')
        self.put("app.config.ts", "permissions: ['android.permission.CAMERA'],\nblockedPermissions: ['android.permission.READ_SMS'],\ntargetSdkVersion: 34,\n")
        self.put("android/app/src/main/AndroidManifest.xml", MANIFEST % (
            ASK % ("READ_CONTACTS", ' tools:node="remove"') + "<!-- " + ASK % ("READ_CALL_LOG", "") + " -->"))
        self.put("node_modules/@acme/map/android/src/main/AndroidManifest.xml", MANIFEST % (ASK % ("ACCESS_BACKGROUND_LOCATION", "")))
        self.put("node_modules/.pnpm/chat@1/node_modules/chat/android/src/main/AndroidManifest.xml", MANIFEST % (ASK % ("READ_CONTACTS", "") + ASK % ("READ_SMS", "")))
        self.put("node_modules/chat/android/src/debug/AndroidManifest.xml", MANIFEST % (ASK % ("QUERY_ALL_PACKAGES", "")))
        out = self.scan()
        self.assertIn("Kind: Expo, React Native", out)
        self.assertIn("! CAMERA: app.config.ts\n", out)
        self.assertIn("! ACCESS_BACKGROUND_LOCATION: NOT IN YOUR SOURCE; library: @acme/map\n", out)
        self.assertIn("! READ_CONTACTS: NOT IN YOUR SOURCE; library: chat; REMOVED in a source", out)
        self.assertIn("! READ_SMS: NOT IN YOUR SOURCE; library: chat; REMOVED in a source", out)
        self.assertIn("app.config.ts:3: targetSdkVersion: 34", out)
        self.assertIn("UNVERIFIED", out)
        for absent in ("READ_CALL_LOG", "QUERY_ALL_PACKAGES"):
            self.assertNotIn(absent, out)

    def test_ios_signals_and_texts(self):
        self.put("ios/App/Info.plist", '<?xml version="1.0"?><plist version="1.0"><dict><key>NSCameraUsageDescription</key><string>Camera</string>'
                 "<key>UIBackgroundModes</key><array><string>voip</string></array></dict></plist>")
        self.put("src/settings.ts", "// one\nimport { X } from '@/account-deletion/X'\n")
        self.put("src/settings.test.ts", "blockUser()\n")
        self.put("fastlane/metadata/ios/fr/name.txt", "x" * 31)
        self.put("fastlane/metadata/android/fr/title.txt", "Lamp")
        out = self.scan()
        self.assertIn("NSCameraUsageDescription: Camera <- short or empty", out)
        self.assertIn("UIBackgroundModes: voip", out)
        self.assertIn("no PrivacyInfo.xcprivacy", out)
        self.assertRegex(out, r"account deletion .*src/settings\.ts:2")
        self.assertRegex(out, r"not found: .*report or block")
        self.assertIn("TOO LONG: fastlane/metadata/ios/fr/name.txt: 31/30", out)
        self.assertIn("ok: fastlane/metadata/android/fr/title.txt: 4/30", out)


if __name__ == "__main__":
    unittest.main()
