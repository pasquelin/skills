[All the skills](README.md) · [Français](../fr/publish-store-review.md)

# publish-store-review

**Find what Apple or Google can refuse, before you submit.**

## Why

A refusal costs days. The cause is often small: a permission added by a library, a dead link, a demonstration account that does not work.

## When to use it

- Before each release on the App Store or Google Play.
- After a refusal, to find the cause and prepare the answer.
- To audit an SDK that your clients put in their applications.

## What it will do

1. Reads the project: permissions, the library that adds each one, sensitive functions, store texts.
2. Reads the official rules and dates again.
3. Inspects the built file, if you give it.
4. Tries the application as a reviewer does.
5. Compares the code, the privacy policy, the store declarations and the listing.
6. Gives a verdict. It corrects after your agreement, then checks again.

## Examples

| You say | What happens |
|---|---|
| "Is my application ready for the stores?" | A verdict for each store, with the blockers first. |
| "Apple refused the application, here is the message" | The cause, the correction and an answer to send. |
| "Audit our mobile SDK" | What it adds to the applications of your clients, and the page to give them. |

## What you receive

A list of defects. Each one has its rule, its place, its proof, its correction and the way to verify it. Then the answers for the two
consoles, the notes for the reviewer, and what nobody could verify.

## Limits

- It does not promise an acceptance.
- It changes nothing and sends nothing without your agreement.
- Without the built file, a part of the checks stays "unverified".

## What it needs

Python 3.8 and bash. For an `.aab`: `bundletool` or the Android SDK. For an iOS build: the Xcode command line tools.

[Installation](install.md) · [Instructions read by the agent](../../skills/publish-store-review/SKILL.md)
