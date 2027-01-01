#!/usr/bin/env node
/* frames: compares frame times, in milliseconds, of two versions. For any engine and any source of times.
 *
 *   frames.mjs FILE...                               the numbers of a version (one file for each run)
 *   frames.mjs --before FILE... --after FILE...      the difference, and whether it is real
 *
 *   --skip N       frames to leave out at the start of each run (30): shaders, caches, loading
 *   --max PCT      loss permitted, in percent (5)
 *   --hz N         frequency of the screen, to count the frames that are late
 *
 * A file has one number on each line, or a JSON list, or a JSON object of lists: {"gpu": [...], "cpu": [...]}.
 * Do the runs alternately (before, after, before, after…): heat and other programs then disturb both.
 * Exit code: 0 PASS, 1 FAIL, 2 error of use, 3 INCONCLUSIVE. Node 18+, no dependency.
 */
import { readFileSync } from 'node:fs'
import process from 'node:process'
import { fileURLToPath } from 'node:url'

const rank = (sorted, q) => sorted[Math.max(0, Math.ceil(q * sorted.length) - 1)]
const sort = (values) => [...values].sort((a, b) => a - b)
const median = (values) => {
  const s = sort(values),
    half = s.length >> 1
  return s.length % 2 ? s[half] : (s[half - 1] + s[half]) / 2
}
const show = (v) => (v >= 100 ? v.toFixed(0) : v >= 1 ? v.toFixed(2) : v.toFixed(3))

/** `{ name: [times] }` of a file. */
function load(path, skip) {
  const text = readFileSync(path, 'utf8').trim()
  let data = /^[[{]/.test(text) ? JSON.parse(text) : text.split(/[\s,;]+/).map(Number)
  if (Array.isArray(data)) data = { frame: data }
  for (const [name, list] of Object.entries(data)) {
    if (!Array.isArray(list) || !list.every((v) => typeof v === 'number' && v >= 0))
      throw new Error(`${path}: "${name}" is not a list of times`)
    if (list.length < skip + 30)
      throw new Error(`${path}: "${name}" has ${list.length} frames. ${skip + 30} are necessary`)
    data[name] = list.slice(skip)
  }
  return data
}

/** The numbers of one run. A hitch takes more than twice the median of the frames around, and 2 ms more. */
function numbers(times) {
  const s = sort(times),
    hitches = times.filter((t, i) => {
      const usual = median(times.slice(Math.max(0, i - 15), i + 16))
      return t > 2 * usual && t > usual + 2
    }).length
  return {
    median: rank(s, 0.5),
    p95: rank(s, 0.95),
    p99: rank(s, 0.99),
    worst: s[s.length - 1],
    hitches: (1000 * hitches) / times.length,
  }
}
const KEYS = ['median', 'p95', 'p99', 'worst', 'hitches']
const summary = (runs) => Object.fromEntries(KEYS.map((key) => [key, median(runs.map((r) => r[key]))]))
const text = (n) =>
  `median ${show(n.median)}  p95 ${show(n.p95)}  p99 ${show(n.p99)}  worst ${show(n.worst)} ms, hitches ${n.hitches.toFixed(1)} in 1000`

/** The verdict for one number: the change must be larger than the difference between the runs of one version. */
function judge(before, after, key, max) {
  const [a, b] = [before.map((r) => r[key]), after.map((r) => r[key])],
    from = median(a),
    change = (100 * (median(b) - from)) / from,
    spread = (list) => (100 * (Math.max(...list) - Math.min(...list))) / from,
    noise = Math.max(spread(a), spread(b)),
    apart = change > 0 ? Math.min(...b) > Math.max(...a) : Math.max(...b) < Math.min(...a)
  // A median of 0 is a timer that does not work, or that is too coarse.
  if (!from) return { status: 'INCONCLUSIVE', line: `${key} is 0 before: nothing was measured` }
  const faster = apart && change < -max
  const status =
    change > max && apart ? 'FAIL' : change > max || (noise > 2 * max && !faster) ? 'INCONCLUSIVE' : 'PASS'
  return {
    status,
    line: `${key} ${change >= 0 ? '+' : ''}${change.toFixed(1)} % (noise ${noise.toFixed(1)} %)${faster ? ' faster' : ''}`,
  }
}

function main() {
  const lists = { files: [], before: [], after: [] },
    options = { skip: 30, max: 5, hz: 0 }
  let into = 'files'
  const args = process.argv.slice(2)
  for (let i = 0; i < args.length; i++) {
    const name = args[i].replace(/^--/, '')
    if (!args[i].startsWith('--')) lists[into].push(args[i])
    else if (name in options) {
      options[name] = Number(args[++i])
      if (!(options[name] >= 0)) throw new Error(`--${name} needs a number`)
    } else if (name === 'before' || name === 'after') into = name
    else lists.files.length = lists.before.length = 0
  }
  const { before, after, files } = lists
  if (!files.length && !(before.length && after.length)) {
    const source = readFileSync(fileURLToPath(import.meta.url), 'utf8')
    console.log(source.slice(source.indexOf('/*') + 3, source.indexOf('*/')).replace(/^ \* ?/gm, ''))
    return args.includes('--help') ? 0 : 2
  }
  const read = (paths) => paths.map((p) => load(p, options.skip))
  const late = (runs, name) =>
    options.hz
      ? `, late ${((100 * runs.flatMap((r) => r[name]).filter((t) => t > 1050 / options.hz).length) / runs.flatMap((r) => r[name]).length).toFixed(1)} %`
      : ''
  if (files.length) {
    const runs = read(files)
    for (const name of Object.keys(runs[0]))
      console.log(`${name}: ${text(summary(runs.map((r) => numbers(r[name]))))}${late(runs, name)}`)
    return 0
  }
  const [a, b] = [read(before), read(after)],
    results = []
  for (const name of Object.keys(a[0])) {
    if (![...a, ...b].every((r) => r[name])) throw new Error(`"${name}" is not in all the files`)
    const [x, y] = [a, b].map((runs) => runs.map((r) => numbers(r[name]))),
      parts = ['median', 'p95', 'p99'].map((key) => judge(x, y, key, key === 'median' ? options.max : 2 * options.max)),
      more = median(y.map((r) => r.hitches)) - median(x.map((r) => r.hitches)),
      hitch = more > 5 && Math.min(...y.map((r) => r.hitches)) > Math.max(...x.map((r) => r.hitches))
    // The median and the hitches decide. The high percentiles alone are too noisy to give a verdict.
    const status = parts[0].status === 'FAIL' || hitch ? 'FAIL' : parts[0].status
    results.push(status)
    console.log(
      `${status} ${name}: ${parts.map((p) => p.line).join('; ')}${hitch ? `; HITCHES ${more.toFixed(1)} more in 1000 frames` : ''}`,
    )
    console.log(`  before ${text(summary(x))}${late(a, name)}\n  after  ${text(summary(y))}${late(b, name)}`)
  }
  if (Math.min(before.length, after.length) < 3) {
    console.log('CHECK: give 3 runs or more of each version, alternately. With less, the noise is not known')
    if (!results.includes('FAIL')) return 3
  }
  return results.includes('FAIL') ? 1 : results.includes('INCONCLUSIVE') ? 3 : 0
}

try {
  process.exitCode = main()
} catch (error) {
  console.error(`frames: ${error.message}`)
  process.exitCode = 2
}
