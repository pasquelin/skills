# Google Play: Console, data and build

Last check: 2026-12-29.

Source: https://support.google.com/googleplay/android-developer/answer/9859455

## Forms of "App content"

| Form | Verify |
|---|---|
| Privacy policy | Public page: no PDF, no login, no country limit. It names the application or the developer. Link in the listing **and** in the application |
| Sign-in details | An account that works, without a code sent to a telephone. All the steps, in English |
| Ads | The true answer, libraries included |
| Content rating | Complete. An application without a rating can be removed |
| Target audience | An age under 13 starts the Families rules |
| Data safety | See below |
| Sensitive permissions, foreground services, full-screen intent | One answer for each: `google-permissions.md` |
| Health, finance, news, government, child safety | Only if the function exists. Social applications publish child safety standards |

## Data safety

Source: https://support.google.com/googleplay/android-developer/answer/10787469

- Declare what **all** the published versions collect, and what each library sends.
- A supplier that works only for you is usually not "sharing". A library that makes profiles for its own use is.
- Data that stays on the device is not "collected".
- Also answer: necessary or optional, encrypted on the network, deletion possible.
- Compare with the labels of Apple. Two different answers for the same code show an error.

## Account deletion

Source: https://support.google.com/googleplay/android-developer/answer/13327111

Two paths are necessary if the application creates accounts:

1. in the application, easy to find;
2. on a web page that works without the application. It names the application, gives the steps, and says what is kept and how long.

## Listing

- Title 30, short description 80, full description 4,000 characters.
- No "best", "number 1", "free", price, emoji or call to install in the title, the icon or the developer name.
- No name of a competitor, no review of a user, no function that does not exist.
- Developer contact and trader information complete.

## Build

- Format `.aab`, signed with the upload key. `versionCode` higher than the last one.
- `targetSdk` of the day: `dates.md`. `debuggable` and clear network traffic off.
- 64-bit libraries, aligned on 16 KB pages: https://developer.android.com/guide/practices/page-sizes
- Exported components: only those that another application must call.
- Mapping file sent, to read the crashes.

## Tests before production

- A **personal** account created after 13 November 2023 needs a closed test: 12 testers, 14 days without a break. Plan three weeks.
- Send the build to the internal track first, and read the pre-launch report: crashes, slow start, accessibility.
  Give it a login, or it stops at the first screen.
- After the release, watch Android vitals. Too many crashes or freezes reduce the visibility.
- Start with a part of the users, then increase.
