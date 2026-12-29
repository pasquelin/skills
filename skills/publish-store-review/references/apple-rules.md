# Apple: functions, payments, design, privacy

Source: https://developer.apple.com/app-store/review/guidelines/ (version of 2026-10-16).
Last check: 2026-12-29. In an answer to Apple, quote the page.

| Rule | Applies when | Verify |
|---|---|---|
| 1.2 | Users publish, send or generate content | Filter, report with a fast answer, block a user, published contact. No intimate image without consent |
| 1.4.1 | Health or medical measure | Method and data published. No blood pressure, glucose, oxygen or temperature from the phone sensors alone |
| 1.5 | Always | The support page works and gives an easy contact |
| 1.6 | Always | HTTPS, protected storage, no secret in the binary |
| 2.1(a) | Always | Final version, no placeholder, servers open, demonstration account that works |
| 2.1(b) | In-app purchases | Complete, visible to the reviewer, functional |
| 2.3.1, 2.5.19 | Remote flags, code that detects the review | No hidden, sleeping or undocumented function. New functions described in the notes |
| 2.3.3, 2.3.7, 2.3.10 | Always | Images of the real use. Name of 30 characters. No price, no keyword list, no other mobile platform |
| 2.4.1 | iPhone application | It also works on iPad when possible |
| 2.5.1 | Always | Public APIs only, for their intended use |
| 2.5.2 | Code updates over the air | An update does not add or change a main function |
| 2.5.4 | Background modes | Each mode has a real use. VoIP push only for real calls |
| 2.5.14 | Camera, microphone, screen or activity record | Explicit consent, and a clear signal during the record |
| 3.1.1 | Digital content or function sold | In-app purchase. No key or code from outside. Restore function |
| 3.1.2 | Subscription | 7 days at least. Price, period, renewal and terms before the purchase |
| 3.1.3 | Company, reader, physical product, real service | Read which exception applies before you ask for in-app purchase |
| 3.2.2 | Reviews, installs | No reward and no obligation to rate, comment or install |
| 4.1, 4.3 | Several similar applications, white label | No copy. One binary for all clients, or an application submitted by each client |
| 4.2 | Thin application or web view | More than a website in a frame |
| 4.5.4 | Push notifications | Not necessary to use the application. No sensitive data. Marketing: agreement and a way to stop |
| 4.8 | Google, Facebook or other social login | Another login that limits data to name and email, and can hide the email |
| 5.1.1(i) | Always | Privacy policy in the listing and easy to find in the application: data, use, third parties, duration, deletion |
| 5.1.1(ii) | Permissions | The text says the precise use, with an example. No trick to obtain a yes |
| 5.1.1(iii), (iv) | Always | Only necessary data. Another way if the user refuses: type an address |
| 5.1.1(v) | Account creation | Complete deletion, started in the application. No login if the main function does not need it |
| 5.1.2 | Data sent to third parties, AI included | Say who receives it, and ask before. Tracking: App Tracking Transparency |
| 5.1.4 | Children | Special category, almost no third-party analytics or advertising |
| 5.1.5 | Location | Direct use for the function, with consent. **Location APIs should not provide emergency services** |
| 5.4, 5.5 | VPN, device management | Organisation account and the official API |

## Traps

- **Emergency or safety application (5.1.5)**: say what the application does not replace. Do not present it as the emergency service.
  Describe the human operator and the contacts in the notes. Give a test path that calls no real service.
- **Deletion (5.1.1(v))**: to deactivate is not to delete. An email or a call as the only path is refused, except in a regulated sector.
  With Sign in with Apple, revoke the token. Details: https://developer.apple.com/support/offering-account-deletion-in-your-app/
- **Region**: reviewers often work from the United States. A function limited to one country must say it, or have a demonstration.
