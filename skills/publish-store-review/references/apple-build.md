# Apple: binary and App Store Connect

Last check: 2026-12-29.

## Binary

| Verify | Defect | Correct |
|---|---|---|
| `NS…UsageDescription` for each protected API, also for the APIs that a library calls | Upload refused (ITMS-90683), or crash at the request | Add the text, or remove the library |
| Text of each permission, in each language | "The app needs the camera" is refused | Say the function and an example |
| `PrivacyInfo.xcprivacy` of the application, of each extension and of the watch | ITMS-91053: API without a reason | Declare the category and an approved reason |
| `PrivacyInfo.xcprivacy` and signature of the listed SDKs | ITMS-91061 | Update the SDK |
| `NSPrivacyTracking` and `NSPrivacyTrackingDomains` | Tracking hidden or declared by error | Same answer as the privacy label and the code |
| `NSAllowsArbitraryLoads` | Question of the reviewer | Exception for one domain, with a reason |
| Entitlements | Right without a function, or not granted by Apple | Remove it, or join the agreement of Apple |
| `aps-environment` is `production`, `get-task-allow` is absent | Debug profile | Sign with the distribution profile |
| `ITSAppUsesNonExemptEncryption` | Question at each upload | Declare the true answer. HTTPS only is usually exempt |
| `UIRequiredDeviceCapabilities`, `UIDeviceFamily` | Devices excluded, iPad not tested | Keep only what is necessary |
| Version and build number | Same number already sent | Increase the build number |

Special agreements of Apple, to ask weeks before: critical alerts, fall detection, CarPlay, HealthKit background delivery, NFC payment, family controls, multicast.

List of SDKs: https://developer.apple.com/support/third-party-SDK-requirements/
Reasons: https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api

## App Store Connect

A person with access gives these answers. Without them, the state is UNVERIFIED.

- **Privacy labels**: the data of the code **and** of the libraries. The report of Xcode (Organizer, "Generate Privacy Report") lists them.
- **Age rating**: the new questions, with messages between persons, content of users and AI.
- **Trader status** for the European Union, with a contact that Apple publishes.
- **Agreements**: paid contract, bank and tax, before the first in-app purchase.
- **Price and countries**: remove the countries where the service does not work.
- **Category, copyright, support address, privacy address**: complete, in each language.
- **What's New**: the important changes, in clear words.
- **Texts**: name 30, subtitle 30, promotional text 170, keywords 100 bytes, description 4,000.
- **Accessibility labels**: declare only what was tested.
- **Release**: manual, to choose the hour. A phased release for an update.
- **Regulated activity** (health, bank, security, gambling): documents joined to the submission, account of the legal entity.
