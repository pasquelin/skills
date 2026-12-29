# Dates and minimum versions

Last check: 2026-12-29. Open these pages at each audit.

- Apple requirements: https://developer.apple.com/news/upcoming-requirements/ and https://developer.apple.com/ios/submit/
- Apple rules: https://developer.apple.com/app-store/review/guidelines/ and https://developer.apple.com/news/
- Google deadlines: https://support.google.com/googleplay/android-developer/table/12921780
- Google target API: https://developer.android.com/google/play/requirements/target-sdk

## Apple

| In force since | Rule |
|---|---|
| 2024-05-01 | Approved reason for each "required reason" API, libraries included |
| 2025-02-17 | Trader status declared, or no distribution in the European Union |
| 2026-01-31 | New age rating questions answered in App Store Connect |
| 2026-04-28 | Build with Xcode 26 and the 26 SDK (iOS, iPadOS, tvOS, visionOS, watchOS) |
| 2026-09-09 | iOS and iPadOS applications target iOS 13 or later |
| 2026-10-16 | New rules: 2.5.19 (hidden functions), 2.3.14 (creative assets), 1.2 (intimate images, also made by AI), 3.1.1(a) (purchase links) |

| Later | Rule |
|---|---|
| April 2027, day not given | Build with the 27 SDK. iOS and iPadOS target iOS 15 or later |

## Google

| In force since | Rule |
|---|---|
| 2025-05-28 | No `READ_MEDIA_IMAGES` or `READ_MEDIA_VIDEO` without a central need for wide access |
| 2026-08-31 | New applications and updates target API 36. Wear OS and Automotive: 35. TV and XR: 34 |
| 2026-08-31 | An existing application that targets API 34 or less is hidden from new users on newer Android |
| 2026-09-30 | Each application is registered for developer verification in Play Console |

| Later | Rule |
|---|---|
| 2027-01-27 | `READ_CONTACTS` only if the contact picker is not sufficient. Limits by target API: read the page |
| 2027-01-27 | Location button for a single position. Limits by target API: read the page |
| 2027-01-27 | Geofencing is no longer an approved use of a foreground service |
| 2027-01-27 | `READ_CALL_LOG` is no longer accepted to verify an account by a call |
| 2027-01-27 | Subscriptions with a conditional discount show who can have it, and the price after |
| 2027-02-01 | An update without support of 16 KB memory pages cannot be released |
| 2027-02-15 | Memory limits, and code optimisation (R8) above 10 MB of DEX |
| 2027-08-25 | Declaration for `ACCESS_LOCAL_NETWORK` and `MANAGE_CONTACTS` |

A date in the past is a FAIL. A date in the next 90 days is LATER, at the top of its list: the next update will meet it.
