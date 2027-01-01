#!/usr/bin/env node
/* shoot: stable images of web pages, checked before they replace the old ones.
 *
 *   node shoot.mjs shots.json [--only name]
 *
 * Needs Node 18+ and Playwright in the project that you run it from (npx playwright install chromium).
 * shots.json:
 * { "base": "http://localhost:3000", "out": "images/{name}-{lang}-{theme}.png",
 *   "time": "2026-01-15T10:00:00", "zone": "Europe/Paris", "scale": 2, "size": [1280, 800],
 *   "themes": ["light", "dark"], "langs": ["en", "fr"], "storage": "login-state.json",
 *   "hide": [".chat-bubble"],
 *   "shots": [ { "name": "home", "path": "/{lang}/", "ready": "h1", "size": [390, 844], "element": "main",
 *               "steps": [["click", "text=Menu"], ["fill", "#q", "lamp"], ["wait", ".result"]], "full": false } ] }
 */
import { createHash } from 'node:crypto';
import { mkdir, readFile, rename, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';

const [file, ...rest] = process.argv.slice(2);
if (!file || file === '--help') {
  console.log('usage: node shoot.mjs shots.json [--only name]   (format: see the first lines of this file)');
  process.exit(file ? 0 : 2);
}
const only = rest[0] === '--only' ? rest[1] : null;
const plan = JSON.parse(await readFile(file, 'utf8'));

async function loadPlaywright() {
  const require = createRequire(path.join(process.cwd(), 'package.json'));
  for (const name of ['playwright', '@playwright/test', 'playwright-core']) {
    try {
      const module = await import(pathToFileURL(require.resolve(name)).href);
      return module.chromium ?? module.default.chromium;
    } catch { /* try the next name */ }
  }
  console.error('shoot: Playwright is not in this project. Ask the user before you install it.');
  process.exit(2);
}
const chromium = await loadPlaywright();
const fill = (text, values) => text.replace(/\{(\w+)\}/g, (all, key) => values[key] ?? all);
// A time without an offset is the time in "zone", not in the zone of this machine.
const moment = (text, zone) => {
  if (!zone || !/T\d\d:\d\d(:\d\d)?$/.test(text)) return new Date(text);
  const utc = new Date(`${text}Z`);
  return new Date(2 * utc - new Date(`${utc.toLocaleString('en-US', { timeZone: zone })} UTC`));
};
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function take(browser, shot, theme, lang) {
  const [width, height] = shot.size ?? plan.size ?? [1280, 800];
  const context = await browser.newContext({
    viewport: { width, height }, deviceScaleFactor: plan.scale ?? 2, colorScheme: theme, locale: lang,
    timezoneId: plan.zone, reducedMotion: 'reduce', storageState: plan.storage,
  });
  const problems = [];
  try {
    const page = await context.newPage();
    if (plan.time) await page.clock.setFixedTime(moment(plan.time, plan.zone));
    page.on('pageerror', (error) => problems.push(`error in the page: ${error.message.slice(0, 120)}`));
    page.on('response', (answer) => { if (answer.status() >= 400) problems.push(`${answer.status()} ${answer.url().slice(0, 120)}`); });
    const answer = await page.goto(new URL(fill(shot.path, { lang, theme }), plan.base).href, { waitUntil: 'load' });
    if (answer && !answer.ok()) return { problems: [`the page answers ${answer.status()}`] };
    for (const [action, target, value] of shot.steps ?? []) {
      const place = page.locator(target).first();
      if (action === 'click') await place.click();
      else if (action === 'fill') await place.fill(value);
      else if (action === 'wait') await place.waitFor();
      else throw new Error(`unknown step: ${action}`);
    }
    if (shot.ready) await page.locator(shot.ready).first().waitFor();
    if (plan.hide?.length) await page.addStyleTag({ content: `${plan.hide.join(',')}{visibility:hidden!important}` });
    if (shot.full) { // start the images that load only when they become visible
      await page.evaluate(async () => {
        for (let y = 0; y < document.body.scrollHeight; y += innerHeight) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); }
        scrollTo(0, 0);
      });
    }
    await page.evaluate(() => document.fonts.ready);
    const dead = await page.evaluate(async () => {
      const seen = [...document.images].filter((i) => i.currentSrc && i.getBoundingClientRect().width > 1 && (i.loading !== 'lazy' || i.complete));
      await Promise.all(seen.map((i) => i.decode().catch(() => {})));
      return seen.filter((i) => !i.naturalWidth).map((i) => i.currentSrc.slice(0, 120));
    });
    problems.push(...dead.map((url) => `image not loaded: ${url}`));
    const wide = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    if (wide > 1) problems.push(`the page is ${wide} px wider than the screen`);
    // Two equal images in sequence: nothing moves any more.
    const target = shot.element ? page.locator(shot.element).first() : page;
    let last = '', image;
    for (let turn = 0; turn < 12; turn += 1) {
      image = await target.screenshot({ animations: 'disabled', caret: 'hide', ...(shot.element ? {} : { fullPage: Boolean(shot.full) }) });
      const now = createHash('sha256').update(image).digest('hex');
      if (now === last) return { image, problems };
      last = now;
      await sleep(250);
    }
    problems.push('the page never stops moving');
    return { problems };
  } catch (error) {
    return { problems: [...problems, error.message.split('\n')[0].slice(0, 200)] };
  } finally {
    await context.close();
  }
}

async function open() {
  for (const channel of [undefined, 'chrome', 'msedge']) { // the browser of Playwright, or else the one of the machine
    try { return await chromium.launch({ channel }); } catch { /* try the next one */ }
  }
  console.error('shoot: no browser. Ask the user before you run: npx playwright install chromium');
  process.exit(2);
}
const browser = await open();
let written = 0;
let refused = 0;
try {
  for (const shot of plan.shots.filter((s) => !only || s.name === only)) {
    for (const theme of plan.themes ?? ['light']) {
      for (const lang of plan.langs ?? ['en']) {
        const out = path.resolve(fill(plan.out, { name: shot.name, theme, lang }));
        const { image, problems } = await take(browser, shot, theme, lang);
        if (!image || problems.length) {
          refused += 1;
          console.log(`REFUSED ${path.relative(process.cwd(), out)}: ${[...new Set(problems)].slice(0, 3).join(' | ')}`);
          continue; // the old image stays
        }
        await mkdir(path.dirname(out), { recursive: true });
        await writeFile(`${out}.new`, image);
        await rename(`${out}.new`, out);
        written += 1;
      }
    }
  }
} finally {
  await browser.close();
}
console.log(`${written} written, ${refused} refused`);
process.exit(refused || !written ? 1 : 0);
