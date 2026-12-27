# App stores

Last check: 2026-12-27. Read the official page again before you send: a refusal costs days.

| Field | Apple | Google Play |
|---|---|---|
| Name | 30 | 30 |
| Subtitle / short description | 30 | 80 |
| Promotional text | 170 | - |
| Description | 4,000 | 4,000 |
| Keywords | 100 bytes, with commas and no spaces | - (the description is searched) |

`claims.py` checks these lengths in the files of fastlane (`name.txt`, `title.txt`, `short_description.txt`…).

- Apple: texts and images show the real use of the current version. Screens show the application in use, not only a logo, a
  login or a splash screen (2.3.3). https://developer.apple.com/app-store/review/guidelines/
- Apple lengths: https://developer.apple.com/help/app-store-connect/reference/app-information/app-information/
- Google Play: no "best", "number 1", "free", "new", price, promotion, award or emoji in the title, icon and images. No
  "install now". No anonymous testimonial. https://support.google.com/googleplay/android-developer/answer/9898842
- The first lines and the first images do the work: most people do not open the full text.
- Do not name a competitor or use its brand in the keywords.
- Write the "What's new" text for the user: what they can do now. "Bug fixes" tells nothing.
- Say the honest limits (battery, coverage, account necessary). They prevent bad reviews.
- Never buy, filter or exchange reviews. Ask for one after a success, with the function of the system.
