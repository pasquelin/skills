#!/usr/bin/env python3
"""Leads for a store review: what a mobile project asks, contains and declares. Reads only, no network.

usage: scan_app.py <project> [--detail]     --detail: all the places of each signal

Each line is a lead with its place, never a verdict. A value that looks like a secret is never printed.
"""
import argparse
import glob
import os
import plistlib
import re
import sys

SKIP = {"node_modules", "Pods", "build", "dist", ".git", ".gradle", ".expo", ".dart_tool", "DerivedData", "vendor", "coverage",
        "graphify-out", ".worktrees", "secrets", "__pycache__", ".next", "Carthage", ".build"}
CODE = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".swift", ".m", ".mm", ".kt", ".java", ".dart", ".cs")
TEST = re.compile(r"(^|/)(__tests__|__mocks__|tests?|androidTest|e2e)/|\.(test|spec)\.\w+$|Tests?\.(swift|kt|java)$")
CONFIG = re.compile(r"(^|/)(app\.json|app\.config\.\w+|with-[\w-]+\.\w+)$")
MAX = 1_500_000

SENSITIVE = {
    "ACCESS_BACKGROUND_LOCATION", "ACCESS_FINE_LOCATION", "USE_FULL_SCREEN_INTENT", "READ_MEDIA_IMAGES", "READ_MEDIA_VIDEO",
    "READ_CONTACTS", "WRITE_CONTACTS", "MANAGE_CONTACTS", "READ_SMS", "SEND_SMS", "RECEIVE_SMS", "RECEIVE_MMS", "READ_CALL_LOG",
    "WRITE_CALL_LOG", "PROCESS_OUTGOING_CALLS", "MANAGE_EXTERNAL_STORAGE", "QUERY_ALL_PACKAGES", "REQUEST_INSTALL_PACKAGES",
    "USE_EXACT_ALARM", "SCHEDULE_EXACT_ALARM", "BIND_ACCESSIBILITY_SERVICE", "BIND_VPN_SERVICE", "BODY_SENSORS", "AD_ID",
    "SYSTEM_ALERT_WINDOW", "REQUEST_IGNORE_BATTERY_OPTIMIZATIONS", "ACCESS_LOCAL_NETWORK", "RECORD_AUDIO", "CAMERA",
}
SIGNALS = [  # name, pattern, why
    ("in-app purchase", r"react-native-iap|react-native-purchases|expo-iap|in_app_purchase|import StoreKit|billingclient", "3.1.1, Play Billing"),
    ("other payment", r"@stripe/|stripe-react-native|StripePaymentSheet|braintree|paypal", "digital content must use the store payment"),
    ("restore purchase", r"restorePurchases|getAvailablePurchases|restoreCompletedTransactions|currentEntitlements", "3.1.1"),
    ("social login", r"google-signin|GoogleSignIn|react-native-fbsdk|FBSDKLogin|LoginManager\.logIn", "4.8 asks for an equal private login"),
    ("Apple login", r"apple-authentication|expo-apple-authentication|ASAuthorizationAppleID", "revoke the token at deletion"),
    ("account creation", r"\b(signUp|registerUser|createAccount|createUserWithEmail\w*|SignUpScreen|RegisterScreen)\b", "deletion becomes necessary"),
    ("account deletion", r"(delete|remove|close|erase)[-_]?(my)?[-_]?(account|user|profile)\b|\baccount[-_]?(deletion|removal)", "5.1.1(v), and a web page for Google"),
    ("tracking", r"AppTrackingTransparency|expo-tracking-transparency|AdSupport|advertisingIdentifier|google-mobile-ads|react-native-fbsdk", "ATT, AD_ID"),
    ("analytics or errors", r"firebase/analytics|crashlytics|@sentry/|posthog|mixpanel|amplitude|appsflyer|segment/analytics", "privacy labels, Data safety"),
    ("AI service", r"api\.openai\.com|@anthropic-ai/|generativelanguage\.googleapis|generative-ai|replicate\.com", "5.1.2: name the receiver, ask before"),
    ("content of users", r"gifted-chat|sendMessage\b|stream-chat|uploadMedia|postComment", "1.2: filter, report, block"),
    ("report or block", r"\b(reportUser|blockUser|reportMessage|reportContent|reportAbuse)\b", "1.2"),
    ("code over the air", r"expo-updates|react-native-code-push|hot-updater", "2.5.2"),
    ("review detection", r"isTestFlight|sandboxReceipt|isReviewer|isAppReview", "2.5.19: no hidden function"),
    ("custom rating", r"write-review|StoreReview|in-app-review|SKStoreReviewController", "3.2.2, 5.6.1"),
    ("call or VoIP", r"react-native-callkeep|CallKit|PushKit|voip-push|ConnectionService", "2.5.4, full-screen intent"),
    ("clear HTTP", r"NSAllowsArbitraryLoads|usesCleartextTraffic|cleartextTrafficPermitted", "read the value for the release"),
    ("emergency service", r"tel:(112|911|999|15|17|18)\b|emergency.?(call|number|service)", "5.1.5, no real call in review"),
]
LIMITS = {  # fastlane file: characters
    "ios": {"name.txt": 30, "subtitle.txt": 30, "keywords.txt": 100, "promotional_text.txt": 170, "description.txt": 4000, "release_notes.txt": 4000},
    "android": {"title.txt": 30, "short_description.txt": 80, "full_description.txt": 4000},
}


def read(path):
    try:
        if os.path.getsize(path) > MAX:
            return ""
        with open(path, encoding="utf-8", errors="replace") as file:
            return file.read()
    except OSError:
        return ""


def files(top):
    for folder, names, found in os.walk(top):
        names[:] = sorted(n for n in names if n not in SKIP)
        for name in sorted(found):
            path = os.path.join(folder, name)
            yield path, os.path.relpath(path, top).replace(os.sep, "/")


def permissions(text):
    """(asked, removed) in one Android manifest, without its comments."""
    asked, removed = set(), set()
    for tag in re.findall(r"<uses-permission\b[^>]*>", re.sub(r"<!--.*?-->", "", text, flags=re.S)):
        name = re.search(r'android:name\s*=\s*["\'][\w.]*?(\w+)["\']', tag)
        if name:
            (removed if re.search(r'tools:node\s*=\s*["\']remove', tag) else asked).add(name[1])
    return asked, removed


def packages(top):
    """The folder of each installed JavaScript package, once. Handles npm, yarn and pnpm."""
    seen = set()
    for base in ("node_modules", "node_modules/.pnpm/*/node_modules"):
        for scope in ("*", "@*/*"):
            for folder in glob.glob(os.path.join(glob.escape(top), base, scope)):
                real = os.path.realpath(folder)
                if real not in seen and os.path.isdir(os.path.join(real, "android")):
                    seen.add(real)
                    yield re.split(r"[/\\]node_modules[/\\]", real)[-1].replace(os.sep, "/"), real


def library_permissions(top):
    added = {}
    for name, folder in packages(top):
        for manifest in glob.glob(os.path.join(glob.escape(folder), "android", "**", "AndroidManifest.xml"), recursive=True):
            inside = os.path.relpath(manifest, folder).replace(os.sep, "/")
            if re.search(r"/(build|androidTest|test|debug|example)/", inside):
                continue
            for permission in permissions(read(manifest))[0]:
                added.setdefault(permission, set()).add(name)
    return added


def title(text):
    print(f"\n== {text}")


def cut(names, count=4):
    names = sorted(names)
    return ", ".join(names[:count]) + (f" (+{len(names) - count})" if len(names) > count else "")


def android(top, found):
    manifests = [(p, r) for p, r in found if r.endswith("AndroidManifest.xml") and not TEST.search(r) and "/debug/" not in r]
    configs = [(r, read(p)) for p, r in found if CONFIG.search(r)]
    if not manifests and not os.path.isdir(os.path.join(top, "node_modules")):
        return
    title("Android permissions (! = Google asks for a reason or a form)")
    asked, removed = {}, set()
    for path, rel in manifests:
        yes, no = permissions(read(path))
        removed |= no
        for name in yes:
            asked.setdefault(name, set()).add(rel)
    for rel, text in configs:
        blocked = re.search(r"blockedPermissions\s*[\"']?\s*[:=]\s*\[(.*?)\]", text, re.S)
        blocked = set(re.findall(r"[\"'](?:[\w.]*\.)?([A-Z][A-Z_]+)[\"']", blocked[1])) if blocked else set()
        removed |= blocked
        for name in set(re.findall(r"android\.permission\.([A-Z_]+)", text)) - blocked:
            asked.setdefault(name, set()).add(rel)
    added = library_permissions(top)
    for name in sorted(set(asked) | set(added), key=lambda n: (n not in SENSITIVE, n)):
        mark = "!" if name in SENSITIVE or name.startswith("FOREGROUND_SERVICE_") else " "
        source = cut(asked[name]) if name in asked else "NOT IN YOUR SOURCE"
        library = f"; library: {cut(added[name])}" if name in added else ""
        print(f" {mark} {name}: {source}{library}{'; REMOVED in a source' if name in removed else ''}")
    merged = [p for depth in ("*", "*/*") for p in glob.glob(
        os.path.join(glob.escape(top), depth, "build", "intermediates", "merged_manifest*", "**", "AndroidManifest.xml"), recursive=True) if "release" in p.lower()]
    if merged:
        newest = max(merged, key=os.path.getmtime)
        print(f"   merged release manifest, verify its date: {os.path.relpath(newest, top)}")
        print(f"   it asks: {', '.join(sorted(permissions(read(newest))[0]))}")
    else:
        print("   UNVERIFIED: no merged release manifest. Gradle libraries can add more. Inspect the .aab.")
    if '"expo"' in read(os.path.join(top, "package.json")):
        print("   Expo plugins add permissions too. The project can show them: npx expo config --type introspect")
    title("Android versions")
    for path, rel in found:
        if re.search(r"\.gradle(\.kts)?$|gradle\.properties$|libs\.versions\.toml$", rel) or CONFIG.search(rel):
            for number, line in enumerate(read(path).split("\n"), 1):
                if re.search(r"(target|compile|min)_?Sdk(Version)?[\w.\"']*\s*(=|:|\()?\s*[\"']?\d{2}", line, re.I):
                    print(f"   {rel}:{number}: {line.strip()[:110]}")


def ios(top, found):
    plists = [(p, r) for p, r in found if r.endswith(".plist") and "Info" in os.path.basename(r)]
    configs = [(p, r) for p, r in found if CONFIG.search(r)]
    if not plists and not configs:
        return
    title("iOS purpose strings and background modes")
    for path, rel in plists:
        try:
            with open(path, "rb") as file:
                data = plistlib.load(file)
        except Exception:
            print(f"   {rel}: unreadable")
            continue
        if not isinstance(data, dict):
            continue
        for key, value in sorted(data.items()):
            if key.endswith("UsageDescription"):
                weak = " <- short or empty" if len(str(value).strip()) < 25 and "$(" not in str(value) else ""
                print(f"   {rel}: {key}: {str(value)[:110]}{weak}")
        if data.get("UIBackgroundModes"):
            print(f" ! {rel}: UIBackgroundModes: {', '.join(map(str, data['UIBackgroundModes']))}")
        if (data.get("NSAppTransportSecurity") or {}).get("NSAllowsArbitraryLoads"):
            print(f" ! {rel}: NSAllowsArbitraryLoads is true")
    for path, rel in configs:
        for number, line in enumerate(read(path).split("\n"), 1):
            if re.search(r"NS\w+UsageDescription|UIBackgroundModes|UsesNonExemptEncryption", line):
                print(f"   {rel}:{number}: {line.strip()[:110]}")
    title("iOS privacy manifests and entitlements")
    manifests = [r for _, r in found if r.endswith("PrivacyInfo.xcprivacy")]
    print("   " + ("\n   ".join(manifests) or "no PrivacyInfo.xcprivacy in the source (Expo can generate it: ios.privacyManifests)"))
    for path, rel in found:
        if rel.endswith(".entitlements"):
            print(f"   {rel}: {', '.join(re.findall(r'<key>(.*?)</key>', read(path)))}")
    for path, rel in found:
        if rel.endswith("project.pbxproj"):
            text = read(path)
            for key in ("IPHONEOS_DEPLOYMENT_TARGET", "WATCHOS_DEPLOYMENT_TARGET", "TARGETED_DEVICE_FAMILY"):
                values = sorted(set(re.findall(key + r" = \"?([\d.,]+)", text)))
                if values:
                    print(f"   {rel}: {key} = {' | '.join(values)}")


def signals(found, detail):
    title("Sensitive functions (a lead, read the code)")
    places = {name: [] for name, _, _ in SIGNALS}
    rules = [(name, re.compile(pattern, re.I if name in ("account deletion", "emergency service") else 0)) for name, pattern, _ in SIGNALS]
    for path, rel in found:
        base = os.path.basename(rel)
        if TEST.search(rel) or not (rel.endswith(CODE) or base in ("package.json", "pubspec.yaml", "Podfile", "build.gradle", "build.gradle.kts", "AndroidManifest.xml", "Info.plist")):
            continue
        text = read(path)
        for name, rule in rules:
            match = rule.search(text)
            if match:
                places[name].append(f"{rel}:{text.count(chr(10), 0, match.start()) + 1}")
    for name, _, why in SIGNALS:
        hits = places[name]
        if hits:
            print(f"   {name} ({why}): {len(hits)} files: {', '.join(hits if detail else hits[:3])}")
    print("   not found: " + ", ".join(n for n in places if not places[n]))


def listing(found):
    rows = []
    for path, rel in found:
        for store, names in LIMITS.items():
            limit = names.get(os.path.basename(rel))
            if limit and re.search(r"(^|/)metadata/", rel) and (("/android/" in f"/{rel}") == (store == "android")):
                text = read(path).strip()
                size = len(text.encode("utf-8")) if rel.endswith("keywords.txt") else len(text)
                state = "TOO LONG" if size > limit else "EMPTY" if not size else "ok"
                rows.append(f"   {state}: {rel}: {size}/{limit}")
    if rows:
        title("Store texts")
        print("\n".join(rows))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project")
    parser.add_argument("--detail", action="store_true")
    options = parser.parse_args()
    top = os.path.abspath(options.project)
    if not os.path.isdir(top):
        parser.error(f"no such folder: {top}")
    found = list(files(top))
    names = {r for _, r in found}
    package = read(os.path.join(top, "package.json"))
    kinds = [label for label, yes in (
        ("Expo", '"expo"' in package), ("React Native", '"react-native"' in package), ("Capacitor or Cordova", "@capacitor/core" in package or "config.xml" in names),
        ("Flutter", "pubspec.yaml" in names), ("Xcode project", any(".xcodeproj/" in n for n in names)),
        ("Gradle project", any(n.endswith(("build.gradle", "build.gradle.kts")) for n in names)),
        ("Apple Watch", any("WKApplication" in read(p) or "WKWatchKitApp" in read(p) for p, r in found if r.endswith(".plist"))
         or any(re.search(r"type:\s*[\"']watch[\"']", read(p)) for p, r in found if "expo-target.config" in r)),
        ("Wear OS", any("android.hardware.type.watch" in read(p) for p, r in found if r.endswith("AndroidManifest.xml")))) if yes]
    print(f"Project: {top}\nKind: {', '.join(kinds) or 'no mobile project found here'}")
    android(top, found)
    ios(top, found)
    signals(found, options.detail)
    listing(found)


if __name__ == "__main__":
    main()
