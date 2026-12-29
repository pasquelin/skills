---
name: publish-store-review
description: Finds what can make Apple or Google refuse a mobile application, before the submission, with proof and correction - App Review, Google Play policies, permissions, privacy, account deletion, payments, Data safety, target API, built IPA or AAB, listing, reviewer access. Use it before each release on App Store or Google Play, after a refusal, or to audit a mobile SDK ("prêt pour les stores", "éviter un refus", "soumission App Store", "Apple a refusé l'app", "audit Play Store"). For store images, see publish-screenshots. For store texts, see publish-marketing. For privacy law, see project-legal.
---

# publish-store-review

Say what can cause a refusal, prove it, and say how to correct it. Nobody can promise an acceptance.

Fixed: the limits, the four states, an official rule and a proof for each defect. The rest is a tested default, not a ceiling.
A small question gets a small answer: read only the reference that it needs.

## Limits

- **Audit** is the default: change nothing in the project. **Correct** only after agreement.
- Never submit, upload, answer a reviewer or change a store console without agreement.
- Never print a key, a password or the content of a `.env` file. Give its place.
- Send no build and no code to an external service. Install no tool without agreement.
- Never hide a function from the reviewer, and never write a false declaration. Both can close the developer account.

## 1. Frame

`<skill>` is the folder of this file. On Windows, use `py -3`, and Git Bash for the `.sh` files.

```
python3 <skill>/scripts/scan_app.py <project>
```

It prints the permissions **with the library that adds each one**, the purpose strings and the background modes. It also prints the
sensitive functions and the lengths of the store texts. Each line is a lead: read the code before you judge.

Then read the store documents of the project: declarations, notes for the reviewer, listing, privacy policy. Find:

- the version to release: the branch, and the production configuration. A working copy can be old;
- the stores, the countries, the age of the users, the price, a watch or a tablet version;
- the functions that a user really sees. They decide which rules apply.

## 2. Read the rules of today

Rules change several times each year. Each reference gives its last check. At each audit, open the pages of
`references/dates.md` and look for a newer change. If you cannot open them, say it in the report. If a rule changed, use the new one, and
propose to correct the reference with agent-skills-update.

| Subject | File in `references/` |
|---|---|
| Dates and minimum versions, both stores | `dates.md`, always |
| Apple: functions, payments, design, privacy | `apple-rules.md` |
| Apple: binary, privacy manifest, App Store Connect | `apple-build.md` |
| Google: permissions and their declarations | `google-permissions.md` |
| Google: Console forms, data, deletion, build, tests | `google-console.md` |
| A refusal, or the notes for the reviewer | `reviewer.md` |
| The project is an SDK, or contains one of yours | `sdk.md` |

## 3. Inspect the real build

The source does not show all: the build adds the permissions and the code of the libraries. Ask for the release file, or for the
agreement to build it. Without a build, each check of the binary is UNVERIFIED.

```
bash <skill>/scripts/inspect-ios-build.sh <file.ipa | file.xcarchive | file.app>
bash <skill>/scripts/inspect-android-build.sh <file.aab | file.apk>
```

They read only, without network. `POSSIBLE` and `WARN` are leads. `SKIPPED` is a check that did not run: put it in the report.
For an `.aab`, `bundletool` gives the exact manifest.

If the project or the machine has these tools, use them too. Do not copy their work by hand:

- `xcodebuild -exportArchive` with validation, or Transporter: the checks of Apple at upload;
- `./gradlew :app:lintRelease`, and the Google Play pre-launch report on an internal track: real devices;
- `npx expo-doctor` for Expo; `greenlight preflight` (RevylAI, MIT) for a second reading of both stores;
- `asc` or `fastlane` to read the state of a listing.

## 4. Try as a reviewer

Many refusals come from what the reviewer sees. With a simulator or a device, on the release configuration, from an empty install:

1. Sign in with the demonstration account of the notes. Do the notes give all the steps?
2. Refuse each permission. The application must continue, or explain why it cannot.
3. Cut the network, then put it back. Look for an empty screen, a crash or a button without effect.
4. Follow the path of account deletion to its end, with a test account.
5. Open the privacy policy, the terms, the support page and the web page of deletion. Each one must answer without a login.
6. If the application supports iPad or tablet, repeat the main path there. Try the largest text size.

If you cannot run it, mark these checks UNVERIFIED and give the list to a person.

## 5. Compare five sources

One row for each type of data and each sensitive permission. One column for each source: **code and libraries, text shown to
the user, privacy policy, declaration in the store, listing**. A difference between two columns is a defect.

## 6. Judge

Give each check that applies one state:

- **PASS**: a proof shows that it is correct. "I found nothing" is not a proof.
- **FAIL**: a proof shows the defect. Give `file:line`, or the page and its answer.
- **UNVERIFIED**: it needs a build, a device, a console or a person. Say who, and how.
- **NOT_APPLICABLE**: the function does not exist. Say how you know.

Give each FAIL one level. **BLOCKER**: the upload fails, or a refusal is almost certain. **HIGH**: a frequent cause of refusal.
**MEDIUM**: a reviewer can ask a question. A rule that starts later is **LATER**, with its date.

Read each BLOCKER again before the report, and look for what cancels it: `tools:node="remove"`, a blocked permission, a screen in
another module. Do not report these false friends:

- `Platform.OS === 'android'` in the code: only the texts that users see count;
- a payment outside the store for a physical product or a real service;
- no "Sign in with Apple" when the application has only its own accounts, or the accounts of an employer or a school;
- a debug log, a `TODO` or a test address that the release does not contain.

For a large application, one agent can read each store at the same time. Give it this file and the output of step 1.

## 7. Report

```
VERDICT: NOT READY - 2 blockers, 3 high, 5 to verify, 1 later     Version 2.4.0, commit 1a2b3c4
1. [BLOCKER] [Google] The microphone permission has no function - android/app/src/main/AndroidManifest.xml:12
   Rule: Permissions, https://support.google.com/googleplay/android-developer/answer/9888170
   Proof: `RECORD_AUDIO` comes from the library camera-x. No call in the code records sound.
   Correct: remove it with `tools:node="remove"`.
   Verify: inspect the new .aab. The permission must not appear.
```

The verdict is **NOT READY** (one FAIL that is BLOCKER or HIGH), **TO VERIFY** (no such FAIL, but an UNVERIFIED that can block),
or **READY**. Then give:

- the declarations to fill in each console, with the proposed answers, and the notes for the reviewer;
- the UNVERIFIED list, with a role for each line, and the LATER list;
- the number of PASS and NOT_APPLICABLE.

## 8. Correct

After agreement, correct one defect at a time, blockers first. Correct the cause in the source (`app.config`, plugin, manifest), not in
a generated file. A permission that no function needs is removed, not explained. Use publish-marketing for the texts,
publish-screenshots for the images and project-legal for the policy, if they are installed.

Then build again and repeat the checks that the correction touches. A defect is closed only when its "Verify" line passes.
