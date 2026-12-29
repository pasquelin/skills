# Google Play: permissions

Last check: 2026-12-29.

Judge the merged manifest, not the source: a library can add each of these permissions.
Sources: https://support.google.com/googleplay/android-developer/answer/9888170 and, for location, `answer/9799150`.

| Permission | Accepted when | Asked by Google |
|---|---|---|
| `ACCESS_BACKGROUND_LOCATION` | A main function, visible to the user, needs it. Never for advertising only | Form for one function, video of 30 seconds or less, text before the system request |
| `ACCESS_FINE_LOCATION` | An approximate position is not sufficient | New limits in 2027: `dates.md` |
| `FOREGROUND_SERVICE_*` | The user started the action or sees it, and it stops at its end | Type declared for each service, description and video |
| `USE_FULL_SCREEN_INTENT` | Call or alarm | Declaration. Other uses: ask the user |
| `READ_MEDIA_IMAGES`, `READ_MEDIA_VIDEO` | Wide access is the main function (gallery, backup) | Declaration. Else use the photo picker, without a permission |
| `READ_CONTACTS` | The contact picker is not sufficient | Declaration, asked since autumn 2026 |
| `READ_SMS`, `SEND_SMS`, `READ_CALL_LOG` and their group | Default SMS, phone or assistant application | Form. To read a code: SMS Retriever |
| `MANAGE_EXTERNAL_STORAGE` | File manager, backup, antivirus | Form |
| `QUERY_ALL_PACKAGES` | The main function handles other applications | Form. Else use `<queries>` |
| `REQUEST_INSTALL_PACKAGES` | The main function sends or receives packages | Form. An application never updates itself alone |
| `USE_EXACT_ALARM` | Alarm, timer, calendar | Else `SCHEDULE_EXACT_ALARM`, accepted by the user |
| Accessibility service | Help for persons with a disability, or a documented use with consent | Form and video |
| `BIND_VPN_SERVICE` | VPN is the main function, or a listed exception | Text in the listing, encrypted traffic |
| `health.*`, Health Connect, `BODY_SENSORS` | An approved health use | Health form |
| `AD_ID` | Advertising or measure of advertising | Declaration. Else remove it: libraries often add it |
| `SYSTEM_ALERT_WINDOW`, `RECEIVE_BOOT_COMPLETED`, `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS` | A function needs it | Reason ready for the reviewer |

## Text before the background location request

All these points, on one screen, **before** the system request:

1. the word "location";
2. the function that uses it;
3. "when the app is closed or not in use", or equal words;
4. a clear action to accept, and a way to refuse.

The text is in the normal use of the application, not only in the policy or the terms.

## Method

1. List the permissions of the merged manifest, with the library that adds each one.
2. For each one, find the call in the code and the screen that asks for it. No call: remove it.
3. In Expo, use `android.blockedPermissions`. In a native project, use `tools:node="remove"`.
4. Compare the rest with the declarations of the Console. One form for each line of the table.
5. Try each function after the removal. A library can fail without a message.
