---
name: product-screenshots
description: Takes, checks and prepares images of a real product for a website, App Store, Google Play, documentation or a launch - web, desktop and mobile applications, light and dark themes, several languages, device frames and captions. Finds images that are blank, cut, blurred, out of date, or with the wrong theme, language or size. Use it when the user asks for screenshots, store images, product visuals, or says that an image is old or wrong ("captures d'écran", "images du store", "visuels produit"). Not for texts - see marketing.
---

# product-screenshots

Each image shows the real product of today, clean, complete and sharp. A wrong image never replaces a good one.

## What is fixed, and what is not

Fixed: the limits, and a look at each final image. The steps and the scripts are a tested default, not a ceiling. Use
your own judgment, and the tool of the project if it has one. If you know a better way, use it and tell it.

## 1. List

Find where the images are shown (page, store, documentation), and their size there. Then list: screens, themes, languages,
sizes. Take only what is used. Give each image one idea: what will the viewer understand? The first image does most of the
work: show the main result, not the login.

If the project already has a capture tool, repair it and use it. Do not make a second one.

## 2. Prepare the state

The image is as good as the data on the screen:

- invented, credible data, in the language of the image: names, places, amounts, dates that agree with each other;
- no real person, customer, email address, key, map position or internal address;
- fixed time, time zone and network. No notification, cursor, debug bar, test banner or half-loaded map;
- full lists, and no error, unless the error is the subject.

Use the test data or the demonstration mode of the project. Never fill a production account with false data.

## 3. Take

`<skill>` is the folder of this file.

**Web, or an application in a browser.** `scripts/shoot.mjs` waits for the fonts and the images, stops time and motion, and
compares two images in sequence. It refuses a page with an error and keeps the old file. The first lines of the script give
the format of `shots.json`. Run it from a project that has Playwright:

```
node <skill>/scripts/shoot.mjs shots.json [--only home]
```

**iOS, Android, desktop, video.** Read `references/devices.md`.

## 4. Check

```
python3 <skill>/scripts/check_images.py <folder> [--store ios|play] [--shown 640]
```

It finds blank, cut, copied, heavy, small and missing images. It cannot see everything: **open the images yourself**. If you
cannot see images, say it. Look for a wrong theme or language, cut text, an element on top of another, personal data, a
function that does not exist. For many images, look first at one sheet of small images, then open the doubtful ones.

## 5. Prepare for the place

- Keep the original without loss. Make the published files from it with the tools of the project (WebP or AVIF for a page;
  PNG or JPEG for the stores).
- Give the page the width, the height, a useful alt text, and a file two times larger than its size on screen.
- Frame and caption are separate layers: the capture stays intact. Caption: one idea, a few words, readable on a phone,
  translated. The claims of a caption obey the same proof as a text.
- For store sizes and rules, read `references/stores.md`.
- Search the old image in the whole project (pages, documentation, store, share images) and replace all its copies.

## Limits

- Do not draw, generate or retouch a function that the product does not have. Say when an image is a montage.
- Take no image of a production account without agreement. Publish nothing without agreement.
- Close only the simulators, browsers and servers that you started.
- Write no notes file. The list `shots.json` belongs to the project if the user wants to repeat the capture.

## Report

Number taken, refused with the reason, replaced and removed. Where they are. What was not looked at.
