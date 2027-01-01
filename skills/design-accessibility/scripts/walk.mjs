#!/usr/bin/env node
/*
 * Walks a web page as a person without a mouse, with zoom or with reduced motion, then runs axe.
 *   node walk.mjs <url> [--state login.json] [--tree]
 * Needs playwright (and @axe-core/playwright) in the current folder. Changes nothing in the page's project.
 */
import { createRequire } from 'node:module';
import { join } from 'node:path';

const args = process.argv.slice(2);
const at = args.indexOf('--state');
const state = at < 0 ? undefined : args.splice(at, 2)[1];
const tree = args.includes('--tree');
const url = args.find((a) => !a.startsWith('--'));
if (!url || (at >= 0 && !state)) {
  console.error('usage: node walk.mjs <url> [--state login.json] [--tree]');
  process.exit(2);
}
const need = createRequire(join(process.cwd(), 'x.js'));
const load = (name) => { try { return need(name); } catch { return null; } };
const pw = load('playwright') ?? load('@playwright/test');
if (!pw) {
  console.error('playwright is absent here: npm i playwright @axe-core/playwright, in a temporary folder');
  process.exit(2);
}
const axe = load('@axe-core/playwright');

// Runs in the page: names an element, and remembers how it looks without the focus.
const helpers = () => {
  const look = (e) => {
    const s = getComputedStyle(e);
    return [s.outlineStyle === 'none' ? '' : s.outlineStyle + s.outlineWidth + s.outlineColor, s.boxShadow,
      s.borderColor, s.borderWidth, s.backgroundColor, s.color, s.textDecorationLine].join('|');
  };
  const name = (e) => {
    const text = e.getAttribute('aria-label') || e.labels?.[0]?.innerText || e.innerText || e.title || e.placeholder || '';
    const id = e.id ? '#' + e.id : e.classList[0] ? '.' + e.classList[0] : '';
    return `${e.localName}${id} "${text.trim().replace(/\s+/g, ' ').slice(0, 40)}"`;
  };
  const still = document.createElement('style');
  still.textContent = '*{transition:none!important}';
  document.head.append(still);
  const all = [];
  const visit = (root) => root.querySelectorAll('*').forEach((e) => { all.push(e); if (e.shadowRoot) visit(e.shadowRoot); });
  visit(document);
  window.__walk = { look, name, all, before: new Map(all.map((e) => [e, look(e)])), seen: [] };
};

const mouseOnly = () => {
  const { all, name } = window.__walk;
  const ok = 'a[href],button,input,select,textarea,summary,label,option,[tabindex],[contenteditable],iframe,video,audio';
  return all.filter((e) => {
    if (e.closest(ok) || e.querySelector(ok) || !e.getClientRects().length) return false;
    const pointer = getComputedStyle(e).cursor === 'pointer';
    const inherited = e.parentElement && getComputedStyle(e.parentElement).cursor === 'pointer';
    return e.hasAttribute('onclick') || (pointer && !inherited);
  }).map(name);
};

const stop = () => {
  const w = window.__walk;
  let e = document.activeElement;
  while (e?.shadowRoot?.activeElement) e = e.shadowRoot.activeElement;
  if (!e || e === document.body || e === document.documentElement) return { end: true };
  const same = w.seen.at(-1) === e;
  // The order ends on the body. A return to an earlier element is a loop, which only an open dialog may do.
  if (!same && w.seen.includes(e)) return { end: true, loop: !e.closest('dialog,[role=dialog],[role=alertdialog],[aria-modal=true]') && w.name(e) };
  w.seen.push(e);
  const r = e.getBoundingClientRect();
  const root = e.getRootNode();
  const top = root.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
  const own = !top || e.contains(top) || top.contains(e) || [...(e.labels ?? [])].some((l) => l.contains(top));
  return { same, frame: e.localName === 'iframe', name: w.name(e), invisible: w.before.get(e) === w.look(e),
    covered: r.width > 0 && !own, box: [r.x, r.y, r.right, r.bottom] };
};

// The style of the element did not change: its parent, its neighbour or a pseudo-element can show the focus. Compare two images.
const unseen = async (page, [x, y, right, bottom]) => {
  const left = Math.max(0, x - 24), top = Math.max(0, y - 24);
  const width = Math.min(1280, right + 24) - left, height = Math.min(900, bottom + 24) - top;
  if (width < 1 || height < 1) return true;
  const image = () => page.screenshot({ clip: { x: left, y: top, width, height }, animations: 'disabled' });
  const focused = await image();
  await page.evaluate(() => window.__walk.seen.at(-1).blur());
  const without = await image();
  await page.evaluate(() => window.__walk.seen.at(-1).focus({ preventScroll: true }));
  return focused.equals(without);
};

const show = (title, list, none = 'none') =>
  console.log(`${title}: ${list.length ? `${list.length}\n` + list.slice(0, 15).map((l) => '  ' + l).join('\n')
    + (list.length > 15 ? `\n  … ${list.length - 15} more` : '') : none}`);

let browser;
try {
  browser = await pw.chromium.launch().catch(() => pw.chromium.launch({ channel: 'chrome' }));
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, reducedMotion: 'reduce', storageState: state });
  const page = await context.newPage();
  const answer = await page.goto(url, { waitUntil: 'load' });
  if (answer && answer.status() >= 400) throw new Error(`the page answers ${answer.status()}`);
  await page.waitForTimeout(1000);
  console.log(`page: ${await page.title() || '(no title)'} · ${page.url()}`);

  if (axe) {
    const AxeBuilder = axe.AxeBuilder ?? axe.default;
    const result = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']).analyze();
    const line = (v) => `${v.impact} ${v.id} ×${v.nodes.length}: ${v.nodes.slice(0, 3).map((n) => n.target.join(' ')).join(' , ')}`;
    show('axe', result.violations.map(line));
    show('review', result.incomplete.map(line));
  } else console.log('axe: NOT RUN, @axe-core/playwright is absent');

  const moving = await page.evaluate(() => document.getAnimations()
    .filter((a) => a.playState === 'running' && a.effect?.getComputedTiming().duration > 0)
    .map((a) => `${a.effect.target?.localName ?? '?'}.${a.effect.target?.classList?.[0] ?? ''} ${a.animationName ?? ''}`));
  show('motion', moving, 'none (CSS only: look at video, canvas and scripts)');

  await page.evaluate(helpers);
  show('mouse only', await page.evaluate(mouseOnly), 'none found (by cursor and onclick)');

  const stops = [], bad = [];
  let repeat = 0, finished = false;
  while (stops.length < 200) {
    await page.keyboard.press('Tab');
    const s = await page.evaluate(stop);
    if (s.end) {
      if (s.loop) bad.push(`trap, back to ${s.loop}`);
      finished = true;
      break;
    }
    if (s.same) {
      if (++repeat < (s.frame ? 50 : 4)) continue;
      bad.push(`trap ${s.name}`);
      finished = true;
      break;
    }
    repeat = 0;
    stops.push(s.name);
    if (s.invisible && await unseen(page, s.box)) bad.push(`invisible ${s.name}`);
    if (s.covered) bad.push(`covered ${s.name}`);
  }
  console.log(`tab order: ${stops.length} stops${finished ? '' : ', stopped at the limit'}\n  ${stops.slice(0, 40).join(' → ')}`);
  show('focus', bad);

  if (tree) console.log(`tree:\n${await page.locator('body').ariaSnapshot()}`);

  await page.setViewportSize({ width: 320, height: 256 });
  await page.waitForTimeout(300);
  const wide = await page.evaluate(() => {
    const d = document.documentElement;
    const over = d.scrollWidth - d.clientWidth;
    if (over < 1) return [];
    const parts = window.__walk.all.filter((e) => e.getBoundingClientRect().right > d.clientWidth + 1 && !e.children.length);
    return [`${over} px too wide`, ...parts.slice(0, 5).map(window.__walk.name)];
  });
  show('zoom', wide);
} catch (error) {
  console.error(`failed: ${error.message.split('\n')[0]}`);
  process.exitCode = 1;
} finally {
  await browser?.close();
}
