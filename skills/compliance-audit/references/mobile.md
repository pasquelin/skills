# Mobile applications

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| MOB-1 | Permissions in `AndroidManifest.xml`, `Info.plist`, entitlements | Each permission has a function that needs it. Ask in context, not at first start. Remove those added by SDKs | MUST (minimise) / SHOULD; art. 5, 25; [C-MOB] |
| MOB-2 | System permission used as consent | The permission is technical. It is not GDPR or tracker consent, except in limited cases (one processing, one purpose, one recipient) | SHOULD (FR); [C-PER] |
| MOB-3 | App works if a permission is refused | Other functions stay available; manual alternative (type a city) | PRACTICE; (no exact passage checked) |
| MOB-4 | Location | Coarse if enough, only during use, no background without need. Consent if not strictly necessary for the requested service. No long history for advertising or resale | MUST / SHOULD; art. 5; ePrivacy 5(3); [C-GEO] |
| MOB-5 | SDK start (`Application.onCreate`, `didFinishLaunching`, content providers) | No SDK start, read or network call that needs consent before the choice. The SDK must allow this configuration | MUST; [C-MOB][C-SDK] |
| MOB-6 | SDK inventory | An SDK has all the rights of the app. Audit data and recipients at each update | SHOULD (FR); [C-SDK] |
| MOB-7 | Advertising ID (AAID, IDFA) | Read = tracker = consent. The Apple ATT prompt alone does not prove valid consent (general knowledge, see MOB-2) | MUST (consent) / SHOULD; [E-53][C-MOB] |
| MOB-8 | Store declarations (Apple, Google) | They must match the real traffic and the notice. Store rules are contracts, not the GDPR | PRACTICE |
