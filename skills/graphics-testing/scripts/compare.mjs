#!/usr/bin/env node
/* compare: what a person would see change between images or sequences of images, for any engine.
 *
 *   compare.mjs image REFERENCE TEST                 two PNG files
 *   compare.mjs sequence REFERENCE_DIR TEST_DIR      PNG files with the same names, in the order of the names
 *   compare.mjs motion DIR                           no reference: a jump, a frozen or a black frame in a smooth motion
 *   compare.mjs still DIR                            no reference: flicker of a view where nothing moves
 *
 *   --noise PATH    a second run of the reference code: gives the normal difference. Recommended.
 *   --max N         the largest error permitted in a tile, 0 to 1, if there is no --noise
 *   --stop N        sequence: frame where all the motion stops. Tells how long a trail remains
 *   --out DIR       writes one sheet of the worst frames: reference | test | error
 *   --json          all the numbers of all the frames
 *
 * Exit code: 0 PASS, 1 FAIL, 2 error of use, 3 INCONCLUSIVE. Node 18+, no dependency. Nothing is updated.
 */
import { mkdirSync, readdirSync, readFileSync, realpathSync, writeFileSync } from 'node:fs'
import { availableParallelism, cpus } from 'node:os'
import { basename, join } from 'node:path'
import process from 'node:process'
import { fileURLToPath } from 'node:url'
import { parseArgs } from 'node:util'
import { isMainThread, parentPort, Worker, workerData } from 'node:worker_threads'
import { flipMap, mapQuantile, mean } from './flip.mjs'
import { decodePng, encodePng } from './png.mjs'

/** Side of a tile, in pixels: a small defect disappears in the mean of a whole image, not in a tile. */
const TILE = 32
const load = (path) => decodePng(readFileSync(path), path)
const round = (v) => Math.round(v * 1e4) / 1e4

/** The tile of a map with the largest mean: `{ error, x, y }`. */
export function worstTile(map, width, height, all) {
  let worst = { error: -1, x: 0, y: 0 }
  for (let y = 0; y < height; y += TILE)
    for (let x = 0; x < width; x += TILE) {
      const right = Math.min(x + TILE, width),
        bottom = Math.min(y + TILE, height)
      if ((right - x) * (bottom - y) < (TILE * TILE) / 2 && width > TILE && height > TILE) continue
      let total = 0
      for (let v = y; v < bottom; v++) for (let u = x; u < right; u++) total += map[v * width + u]
      const error = total / ((right - x) * (bottom - y))
      all?.push([x, y, round(error)])
      if (error > worst.error) worst = { error, x, y }
    }
  return worst
}

/** The share of the most frequent colour: near 1 for a black or empty image. */
function plain({ rgba }) {
  const counts = new Map()
  for (let i = 0; i < rgba.length; i += 4 * 7) {
    const key = (rgba[i] << 16) | (rgba[i + 1] << 8) | rgba[i + 2]
    counts.set(key, (counts.get(key) ?? 0) + 1)
  }
  // No spread: a large image with grain has more colours than a call accepts arguments.
  let most = 0
  for (const count of counts.values()) most = Math.max(most, count)
  return most / Math.ceil(rgba.length / 28)
}

/** The numbers of one pair of files. `tiles` gives also each tile. */
function judge([before, after, tiles]) {
  const same = readFileSync(before).equals(readFileSync(after))
  const a = load(before),
    b = same ? a : load(after),
    shades = { plain: round(plain(b)), plainBefore: round(plain(a)) }
  if (a.width !== b.width || a.height !== b.height)
    throw new Error(`${after} is ${b.width}x${b.height} and ${before} is ${a.width}x${a.height}`)
  if (same) return { mean: 0, p95: 0, tile: 0, x: 0, y: 0, ...shades, tiles: [] }
  const map = flipMap(a.rgba, b.rgba, a.width, a.height),
    all = tiles && [],
    tile = worstTile(map, a.width, a.height, all)
  return {
    mean: round(mean(map)),
    p95: round(mapQuantile(map, 0.95)),
    tile: round(tile.error),
    x: tile.x,
    y: tile.y,
    ...shades,
    tiles: all,
  }
}

/** `judge` for each pair, on a part of the cores: the machine stays usable. */
async function judgeAll(pairs) {
  const count = Math.min(pairs.length, 6, Math.max(1, (availableParallelism?.() ?? cpus().length) >> 1))
  if (count < 2) return pairs.map(judge)
  const out = new Array(pairs.length)
  let next = 0
  await Promise.all(
    Array.from(
      { length: count },
      () =>
        new Promise((resolve, reject) => {
          const worker = new Worker(fileURLToPath(import.meta.url), { workerData: 'compare' })
          const feed = () =>
            next < pairs.length ? worker.postMessage([next, pairs[next++]]) : worker.terminate().then(resolve)
          worker.on('message', ([at, result, error]) => {
            if (error) return worker.terminate().then(() => reject(new Error(error)))
            out[at] = result
            feed()
          })
          worker.on('error', reject)
          feed()
        }),
    ),
  )
  return out
}

/** Flicker of a view where nothing moves: the second difference of three frames is 0 for a pixel that is stable or that
 *  changes regularly, and double for a pixel that goes and comes back. */
function flicker(files) {
  let a = load(files[0]),
    b = load(files[1])
  const { width, height } = a,
    map = new Float32Array(width * height)
  for (const file of files.slice(2)) {
    const c = load(file)
    if (c.width !== width || c.height !== height) throw new Error(`${file} has another size`)
    for (let p = 0; p < map.length; p++) {
      let most = 0
      for (let k = p * 4; k < p * 4 + 3; k++) most = Math.max(most, Math.abs(a.rgba[k] - 2 * b.rgba[k] + c.rgba[k]))
      if (most > 10) map[p] += 1 / (files.length - 2)
    }
    ;[a, b] = [b, c]
  }
  const tile = worstTile(map, width, height)
  return { share: round(mean(map)), tile: round(tile.error), x: tile.x, y: tile.y }
}

/** Black, red, yellow, white: the same colour for the same error in each sheet. */
function errorPicture(map, width, height) {
  const rgba = new Uint8Array(map.length * 4).fill(255)
  map.forEach((e, i) => [0, 1, 2].forEach((k) => (rgba[i * 4 + k] = Math.max(0, Math.min(255, 255 * (3 * e - k))))))
  return { width, height, rgba }
}

/** One image: a row for each pair, reference | test | error. Around the worst tile if the images are large. */
function sheet(out, name, rows) {
  const cells = rows.map(([before, after, result]) => {
    const a = load(before),
      b = load(after),
      e = errorPicture(flipMap(a.rgba, b.rgba, a.width, a.height), a.width, a.height)
    const w = Math.min(480, a.width),
      h = Math.min(320, a.height),
      x = Math.max(0, Math.min(result.x + TILE / 2 - (w >> 1), a.width - w)),
      y = Math.max(0, Math.min(result.y + TILE / 2 - (h >> 1), a.height - h))
    return { images: [a, b, e], w, h, x, y }
  })
  const gap = 6,
    width = 3 * cells[0].w + 2 * gap,
    height = cells.reduce((total, c) => total + c.h + gap, -gap),
    rgba = new Uint8Array(width * height * 4).fill(255)
  let top = 0
  for (const { images, w, h, x, y } of cells) {
    images.forEach((image, column) => {
      for (let v = 0; v < h; v++) {
        const from = ((y + v) * image.width + x) * 4
        rgba.set(image.rgba.subarray(from, from + w * 4), ((top + v) * width + column * (w + gap)) * 4)
      }
    })
    top += h + gap
  }
  mkdirSync(out, { recursive: true })
  const path = join(out, `${name}.png`)
  writeFileSync(path, encodePng({ width, height, rgba }))
  return path
}

const frames = (folder) => {
  const found = readdirSync(folder).filter((f) => f.toLowerCase().endsWith('.png'))
  return found.sort(new Intl.Collator('en', { numeric: true }).compare).map((f) => join(folder, f))
}

/** Pairs of the files that have the same name. A frame that is missing is an error, not a detail. */
function paired(reference, test) {
  const a = frames(reference),
    b = new Map(frames(test).map((f) => [basename(f), f])),
    lost = a.filter((f) => !b.has(basename(f)))
  if (!a.length) throw new Error(`no PNG file in ${reference}`)
  if (lost.length || b.size !== a.length)
    throw new Error(
      `the folders do not have the same frames: ${a.length} and ${b.size}${lost.length ? `, first missing: ${basename(lost[0])}` : ''}`,
    )
  return a.map((f) => [f, b.get(basename(f))])
}

/** Largest error permitted: 1.5 times the noise and a margin that nobody sees. */
const LIMIT = (noise) => round(noise * 1.5 + 0.01)

function verdict(limit, over, total, lines) {
  const status = limit === null ? 'INCONCLUSIVE' : over ? 'FAIL' : 'PASS'
  console.log(
    `${status}${limit === null ? ': give --noise (a second run of the reference) or --max' : `: ${over} of ${total} over the limit ${limit}`}`,
  )
  for (const line of lines) if (line) console.log(line)
  return { PASS: 0, FAIL: 1, INCONCLUSIVE: 3 }[status]
}
const describe = (name, r) => `${name}: worst tile ${r.tile} at ${r.x},${r.y}, mean ${r.mean}`

async function compared(pairs, options) {
  const noise =
    options.noise &&
    (await judgeAll(
      pairs.length === 1 && options.single ? [[pairs[0][0], options.noise]] : paired(options.reference, options.noise),
    ))
  const results = await judgeAll(pairs),
    level = noise && Math.max(...noise.map((r) => r.tile)),
    limit = noise ? LIMIT(level) : (options.max ?? null),
    order = results.map((_, i) => i).sort((i, j) => results[j].tile - results[i].tile),
    over = results.filter((r) => limit !== null && r.tile > limit).length,
    empty = results.findIndex((r) => r.plain > 0.995 && r.plainBefore < 0.98),
    stop = options.stop
  const trail =
    stop !== undefined &&
    `after the stop: ${[0, 1, 2, 4, 8, 16, 32]
      .filter((k) => stop + k < results.length)
      .map((k) => `+${k}: ${results[stop + k].tile}`)
      .join('  ')}` + (limit === null ? '' : `\nsettled ${settled(results.slice(stop), limit)}`)
  const rows = order.slice(0, 3).map((i) => [...pairs[i], results[i]])
  const status = verdict(limit, over, results.length, [
    ...rows.map(([, test, r]) => describe(basename(test), r)),
    over &&
      results.length > 1 &&
      `first over the limit: ${basename(pairs[results.findIndex((r) => r.tile > limit)][1])}`,
    noise && `noise of the reference: ${round(level)}`,
    level > 0.1 && 'CHECK: the reference itself is not repeatable. Fix time, chance and camera before you conclude',
    results.every((r) => r.plain > 0.995 && r.plainBefore > 0.995) &&
      'CHECK: all the images have one colour, the reference too. Is the capture right?',
    empty >= 0 && `EMPTY IMAGE: ${basename(pairs[empty][1])}`,
    trail,
    options.out && `sheet: ${sheet(options.out, `worst-${basename(pairs[order[0]][1], '.png')}`, rows)}`,
    options.json && JSON.stringify(results.map(({ tiles, ...r }, i) => ({ frame: basename(pairs[i][1]), ...r }))),
  ])
  return empty >= 0 ? 1 : status
}
const settled = (results, limit) => {
  const last = results.map((r) => r.tile > limit).lastIndexOf(true)
  return last === results.length - 1 ? 'never in this sequence' : `${last + 1} frames after the stop`
}

/** A smooth motion changes each place by almost the same quantity as in the frames around. A tile that changes much more
 *  is a jump: a level of detail, a shadow, an object that appears. Nothing found is not a proof: a trail is smooth. */
async function motion(folder, options) {
  const files = frames(folder)
  if (files.length < 8) throw new Error('give 8 frames or more')
  const steps = await judgeAll(files.slice(1).map((f, i) => [files[i], f, true])),
    maps = steps.map((s) => new Map(s.tiles.map(([x, y, e]) => [`${x},${y}`, e]))),
    limit = options.max ?? 0.03
  // What a place and the places that touch it do in a frame: an object that moves goes from tile to tile.
  const near = (map, x, y) => {
    let most = 0
    for (const v of [y - TILE, y, y + TILE])
      for (const u of [x - TILE, x, x + TILE]) most = Math.max(most, map.get(`${u},${v}`) ?? 0)
    return most
  }
  const jumps = []
  steps.forEach((step, i) => {
    let best
    for (const [x, y, error] of step.tiles) {
      if (error < limit * 2) continue
      const others = [i - 3, i - 2, i - 1, i + 1, i + 2, i + 3].filter((k) => maps[k]).map((k) => near(maps[k], x, y)),
        by = error - Math.max(...others)
      if (by > limit && (!best || by > best.by)) best = { i, x, y, error, by: round(by) }
    }
    if (best) jumps.push(best)
  })
  jumps.sort((a, b) => b.by - a.by)
  const same = steps
    .map((_, i) => i)
    .filter((i) => !steps[i].tile && steps[i - 1]?.tile > 0.01 && steps[i + 1]?.tile > 0.01)
  const empty = steps.filter((s) => s.plain > 0.995 && s.plainBefore < 0.98).length,
    wrong = jumps.length + same.length + empty
  console.log(
    wrong
      ? `FAIL: ${wrong} suspect frames of ${files.length}`
      : 'INCONCLUSIVE: no jump, no frozen and no empty frame. Trails, late reflections and trembling need a reference',
  )
  for (const { i, x, y, error, by } of jumps.slice(0, 5))
    console.log(
      `JUMP at ${basename(files[i + 1])}: tile ${x},${y} changes ${error}, ${by} more than in the frames around`,
    )
  if (same.length)
    console.log(
      `FROZEN x${same.length}: ${same
        .slice(0, 5)
        .map((i) => basename(files[i + 1]))
        .join(', ')}`,
    )
  if (empty) console.log(`EMPTY x${empty}`)
  if (steps.every((s) => !s.tile))
    console.log('CHECK: all the frames are equal. Did the scene move? Is the capture right?')
  if (jumps.length && options.out)
    console.log(
      `sheet: ${sheet(
        options.out,
        'jumps',
        jumps.slice(0, 3).map(({ i, x, y }) => [files[i], files[i + 1], { x, y }]),
      )}`,
    )
  return wrong ? 1 : 3
}

async function main() {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: {
      noise: { type: 'string' },
      max: { type: 'string' },
      stop: { type: 'string' },
      out: { type: 'string' },
      json: { type: 'boolean' },
      help: { type: 'boolean' },
    },
  })
  const [mode, first, second] = positionals,
    options = { ...values, max: values.max && Number(values.max), stop: values.stop && Number(values.stop) }
  if (options.max === '' || Number.isNaN(options.max) || Number.isNaN(options.stop))
    throw new Error('--max and --stop need a number')
  if (mode === 'image' && second) return compared([[first, second]], { ...options, single: true })
  if (mode === 'sequence' && second) return compared(paired(first, second), { ...options, reference: first })
  if (mode === 'motion' && first) return motion(first, options)
  if (mode === 'still' && first) {
    const files = frames(first)
    if (files.length < 5) throw new Error('give 5 frames or more')
    const found = flicker(files),
      limit = options.noise ? LIMIT(flicker(frames(options.noise)).tile) : (options.max ?? 0.05)
    return verdict(limit, Number(found.tile > limit), 1, [
      `flicker: worst tile ${found.tile} at ${found.x},${found.y}, whole image ${found.share} (share of the pixels that go and come back)`,
    ])
  }
  const text = readFileSync(fileURLToPath(import.meta.url), 'utf8')
  console.log(text.slice(text.indexOf('/*') + 3, text.indexOf('*/')).replace(/^ \* ?/gm, ''))
  return values.help ? 0 : 2
}

if (!isMainThread && workerData === 'compare')
  parentPort.on('message', ([at, pair]) => {
    try {
      parentPort.postMessage([at, judge(pair)])
    } catch (error) {
      parentPort.postMessage([at, null, error.message])
    }
  })
else if (process.argv[1] && fileURLToPath(import.meta.url) === realpathSync(process.argv[1]))
  main().then(
    (code) => (process.exitCode = code),
    (error) => {
      console.error(`compare: ${error.message}`)
      process.exitCode = 2
    },
  )
