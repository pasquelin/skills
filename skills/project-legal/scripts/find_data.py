#!/usr/bin/env python3
"""Finds where a project collects, copies, sends, keeps and erases personal data.

  find_data.py [folder]                 summary: each signal, its count, its first places
  find_data.py [folder] --detail NAME   every place of one signal
  find_data.py [folder] --json          everything, for another tool

Reads only. Prints names of fields and places, never a value. A signal is a lead, not a defect:
open the place. "Not found" means that this search found nothing, not that the project has nothing.
Exit code: 0, or 2 for an error of use.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

SKIP = {"node_modules", "vendor", ".git", "dist", "build", ".venv", "venv", "target", ".next", ".nuxt", "coverage",
        ".github", ".circleci", "Pods", "DerivedData", ".gradle", ".dart_tool", "bower_components", "__pycache__", ".terraform"}
CODE = {".py", ".js", ".mjs", ".cjs", ".ts", ".jsx", ".tsx", ".vue", ".svelte", ".astro", ".java", ".kt", ".kts", ".go",
        ".rb", ".php", ".cs", ".swift", ".m", ".dart", ".rs", ".ex", ".exs", ".scala", ".c", ".cpp", ".sql", ".html",
        ".erb", ".haml", ".twig", ".ejs", ".hbs", ".cshtml", ".prisma", ".graphql", ".proto"}
SETTINGS = {".yml", ".yaml", ".toml", ".json", ".xml", ".plist", ".xcprivacy", ".gradle", ".tf", ".conf", ".ini",
            ".properties", ".lock", ".mod", ".csproj", ".podspec", ".txt"}
MANIFEST = re.compile(r"(^|/)(package\.json|requirements[^/]*\.txt|pyproject\.toml|Pipfile|composer\.json|Gemfile|go\.mod|"
                      r"Cargo\.toml|pubspec\.yaml|Podfile|Package\.swift|build\.gradle(\.kts)?|libs\.versions\.toml|pom\.xml|"
                      r"[^/]+\.csproj|mix\.exs)$")
TEXTS = re.compile(r"(^|/)(locales?|lang|i18n|l10n|translations?)(/|$)|\.(arb|po|strings|resx)$", re.I)
TEST = re.compile(r"(^|/)(tests?|specs?|__tests__|fixtures?|e2e|mocks?|factories|fabricators|seed(er)?s?|examples?)(/|$)|"
                  r"[._-](test|spec)\.|(^|/)test_[^/]+$", re.I)
SCHEMA = re.compile(r"migrat|schema|models?(/|\.)|entit|\.prisma$|\.sql$|/domain/|structs?/|/dto/|tables?(/|\.)", re.I)
DOCUMENT = {
    "privacy text": r"privacy|confidentialit|datenschutz|privacidad|donnees[-_]personnelles|legal[-_.]|mentions[-_]legales",
    "record of processing": r"registre|(?<!cash)register|processing[-_]?(record|register|activit)|record[-_]of[-_]processing|ropa|verzeichnis",
    "impact assessment": r"dpia|aipd|\bpia\b|impact[-_]assessment",
    "retention rules": r"retention|conservation|purge",
    "breach procedure": r"breach|violation[-_]de[-_]donnees|incident",
    "store declaration": r"PrivacyInfo\.xcprivacy|data[-_]safety|app[-_]privacy",
    "erasure or restore": r"erasure|effacement|restore|restauration|backup|sauvegarde",
}
# The words of the fields, in English and in the usual European project languages.
FIELD = (r"e_?mails?(?:_?address)?|courriel|(?:tele)?phone(?:_?number)?|telefon\w*|telefono|mobile_?(?:number|phone)|"
         r"first_?names?|last_?names?|full_?name|sur_?name|maiden_?name|prenom|nom_?(?:famille|complet|naissance)|vorname|"
         r"nachname|apellidos?|birth_?(?:date|day|place)|date_?(?:of_?birth|naissance)|dob|geburtsdatum|passport\w*|"
         r"national_?id|ssn|nir|num_?secu|tax_?id|iban|(?:postal|street|billing|shipping|home)_?address|address_?line_?\d?|"
         r"adresse(?:_?postale)?|post_?code|postal_?code|zip_?code|code_?postal|ip|ip_?addr(?:ess)?|adresse_?ip|"
         r"(?:remote|client|sign_?in|sign_?up|user|last|current)_?ip|user_?agent|latitude|longitude|geo_?location|"
         r"device_?id|advertising_?id|idfa|gender|sexe|civilite|salary|salaire|licen[cs]e_?plate|immatriculation|"
         r"avatar_?url|photo_?url")
SENSITIVE = (r"diagnos[ie]s|medical_?\w+|health_?(?:record|data|condition)\w*|donnees?_?sante|blood_?type|groupe_?sanguin|"
             r"disabilit(?:y|ies)|handicap|pregnan\w+|religio\w+|ethnicity|ethnic_?origin|sexual_?\w+|political_?\w+|"
             r"trade_?union\w*|syndicat|biometric\w*|face_?(?:embedding|encoding|descriptor|template)\w*|voice_?print|"
             r"genetic\w*|criminal_?\w+|allerg(?:y|ies)|dietary\w*")


def hints(expression):
    """The longest plain word of each alternative: a file without any of them is not searched."""
    parts, depth, part = [], 0, ""
    for place, letter in enumerate(expression):
        if letter in "([" and expression[place - 1:place] != "\\":
            depth += 1
        if letter == "|" and not depth:
            parts.append(part)
            part = ""
        elif not depth:
            part += letter
        else:
            part += " "
        if letter in ")]" and expression[place - 1:place] != "\\":
            depth -= 1
    words = []
    for one in parts + [part]:
        plain = re.sub(r"\\[a-zA-Z]|.[?*]|\{[^}]*\}", " ", one).replace("\\.", ".")
        found = max(re.findall(r"[a-z0-9@./_-]+", plain.lower()) or [""], key=len)
        if len(found) < 2:
            return ()
        words.append(found)
    return tuple(words)


def word(expression):
    """A name in snake_case, camelCase or alone, never a part of a longer word."""
    return re.compile(r"(?<![A-Za-z])(?:[A-Za-z]\w*?_)?(" + expression + r")(?![A-Za-z(])", re.I)


FIELDS, SENSITIVES = word(FIELD), word(SENSITIVE)
PERSON = re.compile("mail|courriel|phone|telefon|name|nom|birth|naissance|dob|geburt|passport|national|ssn|nir|secu|tax|iban|address|"
                    "adresse|post|zip|ip|agent|itude|location|device|idfa|gender|sexe|civilite|salar|plate|immat|avatar|photo|user|"
                    "customer|patient|member|contact|profile|employee|body|request|req|" + "|".join(
                        ["diagnos", "medical", "health", "sante", "blood", "sanguin", "disab", "handicap", "pregnan", "religio", "ethnic",
                         "sexual", "political", "union", "syndicat", "biometric", "face", "voice", "genetic", "criminal", "allerg", "dietary"]))
NOT_PERSON = re.compile(r"mail_?(template|subject|driver|host|port|from|server|queue|type|body)|_?ip_?(range|pool|version|allow)|"
                        r"(is|has|send|show|enable|use)_?(email|phone|address)|health_?(check|status|url)", re.I)
CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
COLUMN = re.compile(r"string|text|char|inet|date|time|uuid|json|int|double|decimal|float|number|\bt\.|\$table|field|column|"
                    r":\s*\w|`|\bpublic\b|\bvar\b|\bval\b|\blet\b|option<", re.I)
LOG = re.compile(r"(?:(?<![\w.])console\.(?:log|info|warn|error|debug|table|dir)|"
                 r"(?<![A-Za-z])(?:\w*[_.])?(?:log|logger|logging|slog|zap|winston|pino)\s*\.\s*"
                 r"(?:trace|debug|info|warn(?:ing)?|error|exception|critical|fatal|log|print(?:f|ln)?)\w*|"
                 r"(?<!\w)Log(?:::|\.)(?:[deivw]|debug|info|error|warning)|Rails\.logger\.\w+|(?<!\w)error_log|"
                 r"(?<!\w)(?:e?println!?|eprint!?|debugPrint|NSLog|os_log|print|printf)|Timber\.\w|"
                 r"(?<![\w.])(?:trace|debug|info|warn|error)!)\s*(?=\()|(?:Rails\.)?logger\.(?:debug|info|warn|error)\s+(?=[\"\w{])", re.I)
INSIDE = re.compile(r"\$\{([^}]*)\}|#\{([^}]*)\}|(?<!\$)\{\$?([A-Za-z_][^}]*)\}|\\\(([^)]*)\)|\$([A-Za-z_]\w*(?:->\w+|\.\w+)?)")
LITERAL = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|`(?:\\.|[^`\\])*`')
WHOLE = re.compile(r"\breq(?:uest)?\.(?:body|headers|cookies|query|params)\b|\brequest\.(?:data|POST|all\(\))|\$request->all|"
                   r"[,({\s]\$?(?:current_?)?(?:user|customer|patient|member|contact|profile|employee)\s*[,)}]", re.I)
GETTER = re.compile(r"\bget(?:Email|Phone|FirstName|LastName|FullName|Address|Ip)\w*\(", re.I)
CALLS = {
    "error tool with personal data": re.compile(
        r"sendDefaultPii\s*[:=]\s*true|send_default_pii\s*[:=]\s*true|mask(?:AllText|AllInputs)\s*[:=]\s*false|"
        r"(?:Sentry|scope|Bugsnag|Crashlytics|datadogRum|LogRocket|posthog|mixpanel|amplitude|analytics)\w*(?:\(\))?(?:\.|::)"
        r"(?:\w+\.)?(?:setUser|set_user|identify|setUserId|setUserIdentifier)\s*\(", re.I),
    "personal data in URL": re.compile(
        r"[?&](?:e-?mail|phone|first_?name|last_?name|name|dob|ssn|token)=(?:\$|\{|%[sv]|[\"']\s*[+.]|#\{)", re.I),
    "consent on by default": re.compile(
        r"(?:consent|opt_?in|newsletter|marketing|allow_?(?:email|notif|track|analytic)\w*|tracking)\w*[\"']?"
        r"[^\n;]{0,60}?(?:default[^\n]{0,12}true|:\s*true\b|=\s*true\b)|"
        r"(?:consent|newsletter|marketing|opt_?in)[^>\n]{0,80}\b(?:default)?checked\b(?!\s*=\s*\{)", re.I),
    "erasure of a person": re.compile(
        r"(?:delete|destroy|erase|remove|purge|anonymi[sz]e|supprimer|effacer)_?(?:my_?)?"
        r"(?:user|account|profile|customer|member|person|compte|personne)\w*", re.I),
    "soft delete": re.compile(r"\bdeleted_?at\b|\bis_?deleted\b|SoftDeletes?\b|acts_as_paranoid|discarded_at|@SQLDelete|"
                              r"DeleteDateColumn|paranoid\s*:\s*true", re.I),
    "export for a person": re.compile(
        r"\b(?:export|download|takeout|exporter)_?(?:my_?|user_?|account_?|personal_?|mes_?)(?:data|donnees|account|user|info)?\w*", re.I),
    "deletion by age": re.compile(
        r"expireAfterSeconds|retention_?(?:in_?)?(?:days|period|months)?\b|\bpurge\w*|\bprun(?:e|able)\w*|expiration_?days|"
        r"DELETE\s+FROM[^;]{0,160}(?:interval|_at\s*<|date)", re.I),
    "scheduled job": re.compile(
        r"@Scheduled|@Cron\b|cron\.schedule|\bcrontab\b|celery\.?beat|beat_schedule|sidekiq-cron|node-cron|"
        r"repeat\s*:\s*\{|schedule\s*:\s*[\"']?[\d*]|Schedule::|\$schedule->|CREATE\s+EVENT|CronJob\b", re.I),
    "storage on the device": re.compile(
        r"localStorage\.setItem|sessionStorage\.setItem|indexedDB\.open|document\.cookie\s*=|\bsetCookie\(|\bset_cookie\(|"
        r"AsyncStorage\.setItem|UserDefaults\.|SharedPreferences|cookies\(\)\.set", re.I),
    "mobile permission": re.compile(
        r"NS\w+UsageDescription|ATTrackingManager|permission\.(?:AD_ID|ACCESS_(?:FINE|COARSE|BACKGROUND)_LOCATION|READ_CONTACTS|"
        r"CAMERA|RECORD_AUDIO|READ_\w+|BODY_SENSORS)"),
    "automatic decision or profile": re.compile(
        r"\b(?:credit|risk|fraud|trust|lead|candidate)_?scor(?:e|ing)\w*|auto_?(?:reject|ban|approve)\w*|profiling", re.I),
    "US opt-out signal or link": re.compile(
        r"sec-gpc|globalPrivacyControl|do[-_ ]?not[-_ ]?sell|your privacy choices|opt[-_ ]?out[-_ ]?(?:of[-_ ]?)?(?:sale|sharing)", re.I),
    "tags allowed by default": re.compile(
        r"gtag\(\s*[\"']consent[\"']\s*,\s*[\"']default[\"'][^)]{0,300}granted", re.I),
    "health record": re.compile(
        r"(?<![A-Za-z])(?:\w*_)?(?:mrn|medical_?record_?(?:number|no|id)|fhir|hl7|icd_?(?:9|10)\w*|health_?plan_?(?:id|number)|ephi)\b", re.I),
    "AI content mark": re.compile(r"c2pa|contentcredentials|synthid|digitalSourceType|trainedAlgorithmicMedia", re.I),
    "age or minors": re.compile(r"\b(?:min(?:imum)?_?age|age_?(?:limit|gate|check|verif)\w*|parental\w*|is_?minor|majorit[ey]\w*)\b", re.I),
}
HINTS = {
    "error tool with personal data": ("pii", "mask", "setuser", "set_user", "identify"),
    "personal data in URL": ("=$", "={", "=%", "=#", "=\"", "='"),
    "consent on by default": ("consent", "opt", "newsletter", "marketing", "allow", "tracking", "default"),
    "erasure of a person": ("delete", "destroy", "erase", "remove", "purge", "anonymi", "supprimer", "effacer"),
    "soft delete": ("deleted", "softdelete", "paranoid", "discarded_at", "sqldelete", "deletedate"),
    "export for a person": ("export", "download", "takeout"),
    "deletion by age": ("expireafter", "retention", "purge", "prun", "expiration", "delete"),
    "scheduled job": ("sched", "cron", "beat", "repeat", "event"),
    "storage on the device": ("storage", "indexeddb", "cookie", "userdefaults", "sharedpreferences"),
    "mobile permission": ("usagedescription", "attracking", "permission."),
    "automatic decision or profile": ("scor", "auto", "profiling"),
    "US opt-out signal or link": ("gpc", "globalprivacycontrol", "sell", "privacy choices", "opt"),
    "tags allowed by default": ("granted",),
    "health record": ("mrn", "medical", "fhir", "hl7", "icd", "plan", "ephi"),
    "AI content mark": ("c2pa", "contentcredentials", "synthid", "digitalsource", "trainedalgo"),
    "age or minors": ("age", "parental", "minor", "majorit"),
}
TOKEN = re.compile(r"(?:jwt\.(?:sign|encode)|JWT\.encode|JWT::encode|jsonwebtoken::encode|SignedString|NewWithClaims|\.claim|SignJWT)\s*(?=\()", re.I)
CONSENT_TOOL = re.compile(r"tarteaucitron|axeptio|didomi|onetrust|cookiebot|klaro|orejime|usercentrics|tcfapi|quantcast|iubenda|"
                          r"cookie-?consent|consent-?(?:banner|manager|mode)|gtag\(\s*[\"']consent|ATTrackingManager|"
                          r"UserMessagingPlatform", re.I)
# Services: name, what it does, signs in code or in a manifest. Our own list, from public package names and hosts.
SERVICES = [
    ("Google Analytics or Tag Manager", "audience", r"googletagmanager\.com|google-analytics|\bgtag\(|react-ga4?\b|firebase[-_/.]analytics|FirebaseAnalytics"),
    ("Google Ads or AdMob", "ads", r"googleadservices|doubleclick\.net|admob|google[-_]mobile[-_]ads"),
    ("Meta pixel or SDK", "ads", r"connect\.facebook\.net|\bfbq\(|facebook-(?:android|ios)?-?sdk|FBSDK|react-native-fbsdk"),
    ("TikTok, X, LinkedIn or Snap tag", "ads", r"analytics\.tiktok|static\.ads-twitter|snap\.licdn|sc-static\.net"),
    ("Attribution SDK", "ads", r"appsflyer|\badjust[-_]sdk|@adjust|\bbranch[-_]sdk|react-native-branch|singular-sdk"),
    ("Matomo", "audience", r"\bmatomo\b|_paq\.push|piwik"),
    ("Plausible, Umami or Fathom", "audience", r"plausible\.io|plausible-tracker|\bumami\b|usefathom"),
    ("PostHog", "audience", r"\bposthog\b"),
    ("Mixpanel, Amplitude or Segment", "audience", r"\bmixpanel\b|@amplitude|amplitude-|\bsegment\.(?:com|io)|@segment/"),
    ("Hotjar, Clarity, FullStory or LogRocket", "session replay", r"hotjar|clarity\.ms|fullstory|logrocket|smartlook|mouseflow"),
    ("Sentry", "errors", r"@sentry/|\bsentry[-_](?:sdk|rails|ruby|go|flutter|android|laravel|cocoa)|sentry\.io|io\.sentry|\bsentry\s*=\s*[\"{]"),
    ("Crashlytics, Bugsnag, Rollbar or Datadog", "errors", r"crashlytics|bugsnag|rollbar|dd-trace|datadoghq|@datadog/|newrelic"),
    ("Email service", "email", r"sendgrid|mailgun|postmark|mailjet|\bbrevo\b|sendinblue|mailchimp|\bresend\b|amazonses|@aws-sdk/client-ses|klaviyo|customer\.io"),
    ("SMS, call or push", "messages", r"\btwilio\b|vonage|nexmo|messagebird|onesignal|firebase[-_/.]messaging|\bovh\w*sms|expo-notifications|pusher"),
    ("Chat or support", "support", r"intercom|zendesk|\bcrisp\.chat|crisp-sdk|\btawk\.to|freshchat|stream-chat|getstream|hubspot"),
    ("Payment", "payment", r"\bstripe\b|\bpaypal\b|\bmollie\b|\badyen\b|braintree|revenuecat|\blemonsqueezy\b"),
    ("Sign-in service", "identity", r"\bauth0\b|\bclerk\b|@clerk/|\bokta\b|firebase[-_/.]auth|\bcognito\b|\bkeycloak\b|\bsupabase\b|google-signin|appleid\.apple"),
    ("AI service", "AI", r"api\.openai\.com|[\"'@/]openai\b|\bopenai\s*[=~>]|\banthropic\b|mistralai|\bcohere\b|generativelanguage|google-generativeai|@google/genai|vertexai|bedrock-?runtime|\breplicate\b|huggingface|\bgroq\b|openrouter|elevenlabs|deepgram|assemblyai"),
    ("Vector store", "AI", r"\bpinecone\b|\bqdrant\b|\bweaviate\b|\bpgvector\b|\bchromadb\b|\bmilvus\b"),
    ("Search service", "search", r"\balgolia\b|algoliasearch|\bmeilisearch\b|\btypesense\b|elasticsearch|opensearch"),
    ("Files or images", "storage", r"cloudinary|@aws-sdk/client-s3|\bboto3\b|aws-sdk-s3|google-cloud-storage|@google-cloud/storage|azure-storage|uploadthing"),
    ("Google Fonts, Maps or reCAPTCHA", "content", r"fonts\.(?:googleapis|gstatic)\.com|maps\.googleapis\.com|google\.com/recaptcha|recaptcha/api"),
    ("Embedded video or avatar", "content", r"youtube\.com/embed|player\.vimeo\.com|gravatar\.com"),
    ("Map tiles", "content", r"api\.mapbox\.com|mapbox-gl|tile\.openstreetmap\.org|maptiler"),
]
SERVICES = [(name, kind, re.compile(expression, re.I), hints(expression)) for name, kind, expression in SERVICES]
REGION = re.compile(r"\b(?:us|eu|ca|ap|sa|me|af)-(?:east|west|north|south|central|northeast|southeast)-?\d\b|\b(?:eu|us)\.(?:i\.)?posthog\.com|"
                    r"\b(?:europe|us|asia|northamerica)-(?:west|east|north|south|central)\d+\b", re.I)
DURATION = re.compile(r"\b\d{1,4}\s*(?:days?|weeks?|months?|years?|jours?|semaines?|mois|ans?|ann[ée]es?|tage|monate|jahre|d[ií]as|meses|a[ñn]os)\b", re.I)
DUMP = re.compile(r"\.(sql|dump|bak|csv|tsv|xlsx?|sqlite3?|db|mdb|rdb)(\.(gz|zip|bz2|xz))?$", re.I)
MAIL_VALUE = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
FAKE = re.compile(r"(^|\.)(example|test|invalid|localhost|local)(\.|$)|^(example|test)\w*\.", re.I)
PRISMA_ENV = re.compile(r"(^|/)\.env(\.\w+)*$")
COMMENT = re.compile(r"\s*(//|#(?!\{)|\*|/\*|--|<!--)")
MOST = 500_000


def files_of(root):
    try:
        done = subprocess.run(["git", "-C", root, "ls-files", "-z", "-co", "--exclude-standard"], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, check=True)
        names = done.stdout.decode("utf-8", "replace").split("\0")
    except (OSError, subprocess.CalledProcessError):
        names = []
        for folder, inside, found in os.walk(root):
            inside[:] = [name for name in inside if name not in SKIP]
            names += [os.path.relpath(os.path.join(folder, name), root).replace(os.sep, "/") for name in found]
    return sorted({name for name in names if name and not SKIP.intersection(name.split("/")[:-1])
                   and os.path.isfile(os.path.join(root, name))})


def argument(text, start, most=700):
    """The text of a call from its opening bracket to the closing one, over several lines."""
    if start >= len(text) or text[start] != "(":
        end = text.find("\n", start)
        return text[start:end if end > 0 else start + 300]
    depth = 0
    for place in range(start, min(len(text), start + most)):
        depth += {"(": 1, ")": -1}.get(text[place], 0)
        if depth == 0:
            return text[start:place + 1]
    return text[start:start + most]


def without_literals(text):
    return LITERAL.sub(lambda found: " " + " , ".join(part for group in INSIDE.findall(found[0]) for part in group if part) + " ", text)


def names_in(expression, text):
    split = CAMEL.sub("_", text)
    for found in expression.finditer(split):
        around = split[max(0, found.start() - 8):found.end() + 12]
        if not NOT_PERSON.search(around):
            yield found[1].lower()


def person_in(text):
    code = without_literals(text)
    name = next(names_in(FIELDS, code), None)
    if name:
        return name
    if GETTER.search(code):
        return "getter"
    return "whole object" if WHOLE.search(" " + code + " ") else None


def scan(root):
    signals, notes, documents = defaultdict(list), defaultdict(Counter), defaultdict(list)
    regions, dumps = Counter(), []
    names = files_of(root)
    read = 0
    for name in names:
        path, end = os.path.join(root, name), os.path.splitext(name)[1].lower()
        size = os.path.getsize(path)
        test = bool(TEST.search(name))
        if DUMP.search(name) and not (end == ".sql" and re.search(r"migrat|schema", name, re.I)):
            dumps.append(dump(path, name, size))
        if PRISMA_ENV.search(name) and not re.search(r"example|sample|template|dist", name.rsplit("/", 1)[-1]):
            signals["env file, not opened"].append((name, 0, ""))
            continue
        base = name.rsplit("/", 1)[-1]
        written = end in {".md", ".mdx", ".pdf", ".docx", ".odt", ".xlsx", ".html", ".xcprivacy"}
        kinds = [kind for kind, expression in DOCUMENT.items() if written and re.search(expression, name, re.I)]
        if end not in {".sql"} and not test:
            for kind in kinds:
                documents[kind].append(name)
        words = end in {".md", ".mdx", ".html", ".txt", ".json"} and "privacy text" in kinds
        manifest = bool(MANIFEST.search(name))
        if not (end in CODE or end in SETTINGS or manifest or words or ".env" in base) or size > MOST:
            continue
        if end in {".lock"} or base in {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "composer.lock"} or ".min." in base:
            continue
        try:
            with open(path, encoding="utf-8", errors="replace") as stream:
                text = stream.read()
        except OSError:
            continue
        read += 1

        def place(position):
            return text.count("\n", 0, position)

        def comment(position):
            return bool(COMMENT.match(text, text.rfind("\n", 0, position) + 1))

        def add(signal, position, what=""):
            signals[signal].append((name, place(position) + 1, what))

        if words:
            for found in DURATION.finditer(text):
                add("duration announced in a text", found.start(), " ".join(found[0].split()))
        if TEXTS.search(name) or test:
            continue
        low_text = text.lower()

        def may_hold(words):
            return not words or any(one in low_text for one in words)

        for service, kind, expression, words_of in SERVICES:
            if not may_hold(words_of):
                continue
            found = next((one for one in expression.finditer(text) if not comment(one.start())), None)
            if found:
                signals["service: " + service + " (" + kind + ")"].append((name, place(found.start()) + 1, ""))
        found = CONSENT_TOOL.search(text)
        if found:
            add("consent tool", found.start(), found[0][:24])
        for found in REGION.finditer(text):
            regions[found[0].lower()] += 1
        for signal, expression in CALLS.items():
            if (manifest and signal != "mobile permission") or not may_hold(HINTS[signal]):
                continue
            seen = set()
            for found in expression.finditer(text):
                line = place(found.start())
                if line not in seen and not comment(found.start()):
                    seen.add(line)
                    what = re.match(r"\W*([\w.@:-]{0,40})", found[0])[1] if signal != "personal data in URL" else ""
                    add(signal, found.start(), what)
        if end not in CODE or not PERSON.search(low_text):
            continue
        for found in LOG.finditer(text):
            if not comment(found.start()):
                what = person_in(argument(text, found.end()))
                if what:
                    add("personal data in a log", found.start(), what)
        for found in TOKEN.finditer(text):
            what = next(names_in(FIELDS, argument(text, found.end())), None)
            if what:
                add("personal data in a token", found.start(), what)
        if SCHEMA.search(name):
            for line, content in enumerate(text.split("\n")):
                if len(content) > 1000 or not PERSON.search(content.lower()) or COMMENT.match(content) or not COLUMN.search(content):
                    continue
                for label, expression in (("sensitive field, to read", SENSITIVES), ("personal field in a schema", FIELDS)):
                    found = list(dict.fromkeys(names_in(expression, content)))
                    if found:
                        signals[label].append((name, line + 1, ", ".join(found[:8])))
                        notes[label].update(found)
    return {"files": len(names), "read": read, "signals": signals, "notes": notes, "documents": documents,
            "regions": regions, "data files": [one for one in dumps if one]}


def dump(path, name, size):
    """Counts only: the content of a data file is never printed."""
    line = {"file": name, "bytes": size}
    if re.search(r"\.(sql|csv|tsv|dump)$", name, re.I):
        with open(path, encoding="utf-8", errors="replace") as stream:
            text = stream.read(20_000_000)
        domains = [found[1] for found in MAIL_VALUE.finditer(text)]
        line["e-mails"] = len(domains)
        line["e-mails not of a test domain"] = sum(1 for domain in domains if not FAKE.search(domain))
        line["tables with rows"] = len(set(re.findall(r"(?:INSERT INTO|COPY)\s+([\w.\"`]+)", text)))
        line["password hashes"] = len(re.findall(r"\$2[abxy]\$\d\d\$|\$argon2", text))
        if name.lower().endswith(".sql") and not line["tables with rows"]:
            return None
    return line


EXPECTED = ["erasure of a person", "export for a person", "deletion by age", "scheduled job", "consent tool"]


def report(result, first):
    signals, out = result["signals"], []
    out.append("{} files, {} read. Signals are leads: open the place before you conclude.".format(result["files"], result["read"]))
    fields = result["notes"]["personal field in a schema"]
    if fields:
        out.append("fields in schemas: " + ", ".join("{} {}".format(name, count) for name, count in fields.most_common(18)))
    by_kind = sorted(signals, key=lambda name: (name.startswith("service"), name))
    for signal in by_kind:
        places = signals[signal]
        shown = []
        for name, line, what in places:
            if len(shown) == first:
                break
            if not any(one.startswith(name + ":") for one in shown):
                shown.append("{}:{}{}".format(name, line, " " + what if what else ""))
        rest = "" if len(places) <= len(shown) else " …"
        out.append("- {} [{} in {} files]: {}{}".format(signal, len(places), len({one[0] for one in places}), "; ".join(shown), rest))
    for line in result["data files"][:8]:
        out.append("- data file: " + ", ".join("{} {}".format(value, key) if key != "file" else str(value) for key, value in line.items()))
    if len(result["data files"]) > 8:
        out.append("- data files: {} more (--detail data)".format(len(result["data files"]) - 8))
    if result["regions"]:
        out.append("regions named: " + ", ".join(name for name, _ in result["regions"].most_common(6)))
    for kind, names in result["documents"].items():
        out.append("document, {}: {}{}".format(kind, "; ".join(names[:3]), " … {}".format(len(names)) if len(names) > 3 else ""))
    missing = [name for name in EXPECTED if not signals.get(name)] + [name for name in DOCUMENT if not result["documents"].get(name)]
    if fields and missing:
        out.append("not found by this search: " + ", ".join(missing))
    return "\n".join(out)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", nargs="?", default=".")
    parser.add_argument("--detail", metavar="NAME", help="every place of the signals whose name holds NAME")
    parser.add_argument("--first", type=int, default=3, help="places shown for each signal (3)")
    parser.add_argument("--json", action="store_true")
    options = parser.parse_args()
    if not os.path.isdir(options.folder):
        parser.error("not a folder: " + options.folder)
    result = scan(options.folder)
    if options.json:
        print(json.dumps(result, ensure_ascii=False))
    elif options.detail:
        wanted, shown = options.detail.lower(), 0
        for signal, places in sorted(result["signals"].items()):
            if wanted in signal.lower():
                for name, line, what in places:
                    print("{}:{} {} {}".format(name, line, signal, what).rstrip())
                    shown += 1
        for line in result["data files"] if "data" in wanted else []:
            print(json.dumps(line, ensure_ascii=False))
            shown += 1
        if not shown:
            print("no place for: " + options.detail + ". Signals: " + ", ".join(sorted(result["signals"])))
    else:
        print(report(result, options.first))


if __name__ == "__main__":
    main()
