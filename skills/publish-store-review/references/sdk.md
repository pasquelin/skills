# An SDK in the applications of your clients

The client is refused for what your SDK does. Audit the SDK alone, then in a small application that installs only it.

| Verify | Expected |
|---|---|
| Permissions in the Android manifest of the SDK | Only what all the clients need. The others are optional and documented |
| Permissions that its own dependencies add | Listed, with the version that added them |
| iOS usage texts | The client writes them. The SDK gives a proposed text for each one |
| `PrivacyInfo.xcprivacy` | Present in the package, exact for data, reasons and tracking domains |
| Signature of a binary framework | Signed by the same developer at each version |
| First network call and first read | After the start asked by the client, never at the load of the library |
| Consent | A function to start, to stop and to delete the data |
| Background modes and foreground services | Off by default. The client chooses them |
| Native libraries | 64-bit, aligned on 16 KB pages |
| `minSdk`, `compileSdk`, iOS target | Compatible with the store dates: `dates.md` |
| Remote code | None |
| Account created by the SDK | Deletion possible in the application of the client, and on the web |

## What to give to the clients

One page for each version of the SDK:

- the permissions, why, and how to remove each optional one;
- the answers for the privacy labels of Apple and for Data safety of Google, line by line;
- the declarations and videos that Google will ask for;
- a paragraph for their notes to the reviewer, and one for their privacy policy;
- what changed since the last version. A new permission or a new type of data is a major change.

## Method

1. Make an empty application. Record its merged manifest and its privacy report.
2. Add the SDK. Record them again. The difference is what the SDK really adds.
3. Compare the difference with the page given to the clients.
4. Keep this comparison as an automatic test. It fails when a dependency adds a permission.
