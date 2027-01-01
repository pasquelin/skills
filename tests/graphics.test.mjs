// Tests of the tools of graphics-testing, on images made here. node --test tests/
import assert from 'node:assert/strict'
import { spawn, spawnSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { after, test } from 'node:test'
import { decodePng, encodePng } from '../skills/graphics-testing/scripts/png.mjs'

const tools = new URL('../skills/graphics-testing/scripts/', import.meta.url)
const box = mkdtempSync(join(tmpdir(), 'graphics-'))
after(() => rmSync(box, { recursive: true, force: true }))
const env = { ...process.env, GPU_QUEUE: join(box, 'queue') }
const path = (tool) => decodeURIComponent(new URL(tool, tools).pathname).replace(/^\/([A-Za-z]:)/, '$1')
const run = (tool, ...args) => {
  const done = spawnSync(process.execPath, [path(tool), ...args], { encoding: 'utf8', env })
  return { code: done.status, out: done.stdout + done.stderr }
}

const [W, H, N, STOP] = [160, 96, 24, 15]
/** A disc that moves on a grid, with the defect asked. */
function sequence(name, bad) {
  const folder = join(box, name)
  mkdirSync(folder)
  let kept
  for (let i = 0; i < N; i++) {
    const t = Math.min(i, STOP),
      rgba = new Uint8Array(W * H * 4).fill(255),
      x0 = 30 + t * 4
    for (let y = 0; y < H; y++)
      for (let x = 0; x < W; x++) {
        const p = (y * W + x) * 4,
          ground = 110 + 60 * (((x >> 4) + (y >> 4)) & 1),
          far = Math.hypot(x - x0, y - 48),
          radius = bad === 'jump' && t >= 8 ? 21 : 14
        let edge = 120 + (bad === 'shadow' ? (t * 5) % 4 : 0)
        let value = far < radius ? 235 : x > edge && x < edge + 20 ? ground * 0.4 : ground
        if (bad === 'black' && i === 10) value = 0
        if (bad === 'flicker' && i % 2 && x < 40 && y < 40) value += 30
        rgba.set([value, value * 0.9, value * 0.8], p)
      }
    if (bad === 'ghost' && kept) for (let p = 0; p < rgba.length; p++) rgba[p] = kept[p] * 0.8 + rgba[p] * 0.2
    kept = rgba
    writeFileSync(join(folder, `f${i}.png`), encodePng({ width: W, height: H, rgba }))
  }
  return folder
}
const good = sequence('good'),
  again = sequence('again')

test('a PNG file stays the same', () => {
  const rgba = Uint8Array.from({ length: 5 * 3 * 4 }, (_, i) => (i * 37) & 255)
  assert.deepEqual(decodePng(encodePng({ width: 5, height: 3, rgba })), { width: 5, height: 3, rgba })
})
test('the same code gives PASS', () => {
  const { code, out } = run('compare.mjs', 'sequence', good, again, '--noise', again)
  assert.equal(code, 0, out)
})
for (const bad of ['ghost', 'jump', 'shadow', 'black'])
  test(`${bad}: seen in motion, with the frame and the sheet`, () => {
    const folder = sequence(bad, bad),
      sheets = join(box, `sheet-${bad}`)
    const { code, out } = run('compare.mjs', 'sequence', good, folder, '--noise', again, '--stop', String(STOP), '--out', sheets)
    assert.equal(code, 1, out)
    assert.match(out, /first over the limit: f\d+\.png/)
    assert.equal(readdirSync(sheets).length, 1)
    assert.equal(run('compare.mjs', 'image', join(good, 'f0.png'), join(folder, 'f0.png'), '--max', '0.02').code, 0, 'the first image is right')
  })
test('without a reference: a jump is found, and nothing found is not PASS', () => {
  assert.match(run('compare.mjs', 'motion', join(box, 'jump')).out, /JUMP at f8\.png/)
  assert.equal(run('compare.mjs', 'motion', good).code, 3)
})
test('no noise and no limit: INCONCLUSIVE', () => assert.equal(run('compare.mjs', 'sequence', good, again).code, 3))
test('a large image with grain is read, and two empty images are reported', () => {
  const image = (name, width, height, value) => {
    const file = join(box, name),
      rgba = Uint8Array.from({ length: width * height * 4 }, (_, i) => value(i))
    writeFileSync(file, encodePng({ width, height, rgba }))
    return file
  }
  // 2300 x 400 x 4 / 28: more than 131,000 samples, each with its own colour.
  const grain = image('grain.png', 2300, 400, (i) => ((i >> 2) >> (8 * (i & 3))) & 255)
  assert.equal(run('compare.mjs', 'image', grain, grain, '--max', '0.02').code, 0)
  const empty = image('empty.png', 64, 64, () => 0)
  assert.match(run('compare.mjs', 'image', empty, empty, '--max', '0.02').out, /CHECK: all the images have one colour/)
})
test('a missing frame is an error', () => {
  const folder = sequence('short')
  rmSync(join(folder, 'f3.png'))
  assert.equal(run('compare.mjs', 'sequence', good, folder, '--max', '0.1').code, 2)
})
test('flicker of a view where nothing moves', () => {
  const still = (name, from) => {
    const folder = join(box, name)
    mkdirSync(folder)
    for (let i = STOP; i < N; i++) writeFileSync(join(folder, `f${i}.png`), Buffer.from(from(i)))
    return folder
  }
  const flat = (light) => encodePng({ width: 64, height: 64, rgba: new Uint8Array(64 * 64 * 4).fill(light) })
  assert.equal(run('compare.mjs', 'still', still('calm', () => flat(90))).code, 0)
  assert.equal(run('compare.mjs', 'still', still('nervous', (i) => flat(90 + 40 * (i % 2)))).code, 1)
})

test('frame times: same, slower, hitches, and too few runs', () => {
  let seed = 7
  const chance = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  const times = (name, factor, hitch) => {
    const file = join(box, name)
    writeFileSync(file, Array.from({ length: 300 }, (_, i) => 8 * factor + chance() * 0.5 + (hitch && i % 24 === 23 ? 28 : 0)).join('\n'))
    return file
  }
  const set = (name, ...how) => [1, 2, 3].map((i) => times(`${name}${i}`, ...how))
  const before = set('a', 1)
  const against = (files) => run('frames.mjs', '--before', ...before, '--after', ...files)
  assert.equal(against(set('b', 1)).code, 0)
  assert.equal(against(set('c', 1.12)).code, 1)
  assert.match(against(set('d', 1, true)).out, /HITCHES/)
  assert.equal(run('frames.mjs', '--before', before[0], '--after', before[1]).code, 3)
  const zero = set('z', 0).map((file) => (writeFileSync(file, '0\n'.repeat(90)), file))
  assert.equal(run('frames.mjs', '--before', ...zero, '--after', ...zero).code, 3, 'a timer that gives 0 proves nothing')
  const noisy = [2.5, 2.75, 3].map((factor) => times(`n${factor}`, factor))
  assert.equal(run('frames.mjs', '--before', ...noisy, '--after', ...before).code, 0, 'much faster is not a loss')
})

const job = (name, ...options) => {
  const code = `const t=()=>Date.now();const a=t();setTimeout(()=>{console.log(JSON.stringify({name:${JSON.stringify(name)},from:a,to:t()}))},600)`
  const child = spawn(process.execPath, [path('gpu.mjs'), 'run', '--label', name, ...options, '--', process.execPath, '-e', code], { env, stdio: ['ignore', 'pipe', 'ignore'] })
  return new Promise((resolve) => child.stdout.on('data', (data) => resolve(JSON.parse(data))))
}
test('the queue: a measurement is alone, images share the card', async () => {
  const jobs = await Promise.all([job('a'), job('b'), job('c'), job('m', '--measure'), job('d')])
  const m = jobs[3]
  const over = (x, y) => x.from < y.to && y.from < x.to
  for (const other of jobs) if (other !== m) assert.ok(!over(m, other), `${other.name} ran during the measurement`)
  for (const x of jobs) assert.ok(jobs.filter((y) => y !== x && over(x, y)).length <= 2)
})
test('the queue: exit code, time limit, dead job', () => {
  assert.equal(run('gpu.mjs', 'run', '--', process.execPath, '-e', 'process.exit(7)').code, 7)
  assert.equal(run('gpu.mjs', 'run', '--limit', '0.01', '--', process.execPath, '-e', 'setTimeout(()=>{},9000)').code, 124)
  writeFileSync(join(env.GPU_QUEUE, 'old.job'), JSON.stringify({ id: 'old', pid: 999999, at: 1, started: 1, measure: true, label: 'dead' }))
  assert.equal(run('gpu.mjs', 'run', '--wait', '0.2', '--', process.execPath, '-e', '').code, 0)
})
