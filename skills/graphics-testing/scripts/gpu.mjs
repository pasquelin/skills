#!/usr/bin/env node
/* gpu: one queue for the graphics card of a machine, shared by all the agents, projects and tools.
 *
 *   gpu.mjs run [options] -- COMMAND ARG...    waits its turn, runs the command, gives its exit code
 *   gpu.mjs status                             who runs, who waits, load of the card
 *   gpu.mjs cancel ID                          removes a job that waits. It never stops a job that runs
 *
 *   --measure        alone on the card, for a time measurement. Default: shared with other image jobs
 *   --urgent         a short job that blocks an agent: goes before the others
 *   --label TEXT     what it is and for whom. The others see it
 *   --limit MIN      stops the job after this time (10; 30 with --measure)
 *   --wait MIN       gives up if the turn did not come (30). Exit code 75: do other work, then try again
 *   --slots N        image jobs at the same time (2, or GPU_SLOTS)
 *
 * The queue is a folder of the user, not of a project. A job whose process is dead leaves the queue alone.
 * Node 18+, no dependency. macOS, Linux, Windows.
 */
import { execFile, spawn, spawnSync } from 'node:child_process'
import { linkSync, mkdirSync, readdirSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs'
import { homedir, platform } from 'node:os'
import { join } from 'node:path'
import process from 'node:process'
import { fileURLToPath } from 'node:url'
import { parseArgs } from 'node:util'

const FOLDER = process.env.GPU_QUEUE ?? join(homedir(), '.cache', 'gpu-queue')
const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms))
const read = (path) => {
  try {
    return JSON.parse(readFileSync(path, 'utf8'))
  } catch {
    return null
  }
}
/** A process of another user is alive too (EPERM). */
const alive = (pid) => {
  try {
    process.kill(pid, 0)
    return true
  } catch (error) {
    return error.code === 'EPERM'
  }
}
/** Writes a whole file at once: nobody reads half of it. */
const put = (path, value) => {
  const own = `${path}.${process.pid}.new`
  writeFileSync(own, JSON.stringify(value))
  renameSync(own, path)
}

/** Runs `work` while no other process changes the queue. The record is linked in: a link never replaces a lock. */
async function alone(work) {
  const lock = join(FOLDER, 'lock'),
    own = join(FOLDER, `lock.${process.pid}.new`)
  for (let turn = 0; turn < 400; turn++) {
    writeFileSync(own, JSON.stringify({ pid: process.pid, at: Date.now() }))
    try {
      linkSync(own, lock)
    } catch (error) {
      if (error.code !== 'EEXIST') throw error
      // The holder is dead: move its lock away. Only one process succeeds, and it checks what it moved.
      const holder = read(lock)
      if (holder && !alive(holder.pid)) {
        const old = join(FOLDER, `lock.${holder.pid}.${holder.at}.old`)
        try {
          linkSync(lock, old)
          if (read(old)?.pid === holder.pid && read(lock)?.at === holder.at) rmSync(lock, { force: true })
        } catch {
          /* another process does it */
        }
        rmSync(old, { force: true })
      }
      await pause(20 + Math.random() * 40)
      continue
    } finally {
      rmSync(own, { force: true })
    }
    try {
      return await work()
    } finally {
      rmSync(lock, { force: true })
    }
  }
  throw new Error(`the queue ${FOLDER} is blocked`)
}

const place = (id) => join(FOLDER, `${id}.job`)
/** The jobs of living processes. The others leave the queue. */
function jobs() {
  const found = []
  for (const name of readdirSync(FOLDER)) {
    if (!name.endsWith('.job')) continue
    const job = read(join(FOLDER, name))
    if (job && alive(job.pid)) found.push(job)
    else if (job) rmSync(join(FOLDER, name), { force: true })
  }
  return found
}
/** Urgent jobs first, then the order of arrival. After 5 minutes, a job is urgent: nobody waits for ever. */
const order = (now) => (a, b) => {
  const rank = (job) => (job.urgent || now - job.at > 300_000 ? 0 : 1)
  return rank(a) - rank(b) || a.at - b.at || (a.id < b.id ? -1 : 1)
}
/** Whether `job` can start. A measurement starts alone. While one waits at the head, no image job passes in front. */
function canStart(job, all, slots, now = Date.now()) {
  const running = all.filter((j) => j.started),
    waiting = all.filter((j) => !j.started).sort(order(now)),
    at = waiting.findIndex((j) => j.id === job.id)
  if (running.some((j) => j.measure)) return false
  if (job.measure) return at === 0 && !running.length
  return !waiting.slice(0, at).some((j) => j.measure) && running.length + at < slots
}

/** Load of the card in percent, or null if the system does not tell it. */
function load() {
  const ask = (command, args) =>
    new Promise((resolve) =>
      execFile(command, args, { timeout: 8000, windowsHide: true }, (error, out) => resolve(error ? '' : out)),
    )
  const most = (values) => (values.length ? Math.round(Math.max(...values)) : null)
  const numbers = (text, pattern) => [...text.matchAll(pattern)].map((m) => Number(m[1]))
  const nvidia = () =>
    ask('nvidia-smi', ['--query-gpu=utilization.gpu', '--format=csv,noheader,nounits']).then((t) =>
      most(numbers(t, /(\d+)/g)),
    )
  if (platform() === 'darwin')
    return ask('ioreg', ['-r', '-d', '1', '-w', '0', '-c', 'IOAccelerator']).then((t) =>
      most(numbers(t, /"Device Utilization %"=(\d+)/g)),
    )
  if (platform() === 'win32')
    return ask('powershell', [
      '-NoProfile',
      '-Command',
      "((Get-Counter '\\GPU Engine(*engtype_3D)\\Utilization Percentage').CounterSamples | Measure-Object CookedValue -Sum).Sum.ToString([cultureinfo]::InvariantCulture)",
    ]).then((t) => most(numbers(t, /([\d.]+)/g)))
  return nvidia().then((value) => {
    if (value !== null) return value
    try {
      const cards = readdirSync('/sys/class/drm').map((c) => `/sys/class/drm/${c}/device/gpu_busy_percent`)
      return most(cards.map((c) => read(c)).filter((v) => typeof v === 'number'))
    } catch {
      return null
    }
  })
}

/** Stops a job and the processes that it started. */
function stop(child) {
  if (platform() === 'win32')
    return spawnSync('taskkill', ['/pid', String(child.pid), '/t', '/f'], { windowsHide: true })
  const send = (signal) => {
    try {
      process.kill(-child.pid, signal)
    } catch {
      /* already finished */
    }
  }
  send('SIGTERM')
  setTimeout(() => send('SIGKILL'), 5000).unref()
}

const minutes = (ms) => (ms < 90_000 ? `${Math.round(ms / 1000)} s` : `${Math.round(ms / 60_000)} min`)
const line = (job, now) =>
  `${job.id}  ${job.started ? `runs since ${minutes(now - job.started)}` : `waits since ${minutes(now - job.at)}`}, ${job.measure ? 'measurement, alone' : 'images'}${job.urgent ? ', urgent' : ''}: ${job.label}`

async function run(command, options) {
  const number = (value, usual, name) => {
    const n = value === undefined ? usual : Number(value)
    if (!(n > 0)) throw new Error(`--${name} needs a number above 0`)
    return n
  }
  const measure = Boolean(options.measure),
    limit = number(options.limit, measure ? 30 : 10, 'limit') * 60_000,
    patience = number(options.wait, 30, 'wait') * 60_000,
    slots = number(options.slots ?? process.env.GPU_SLOTS, 2, 'slots')
  // A job started from a job that has the card uses the same turn. If not, it would wait for its parent for ever.
  const inside = process.env.GPU_JOB && read(place(process.env.GPU_JOB))?.started
  const job = {
    id: `${Date.now().toString(36)}-${process.pid}`,
    pid: process.pid,
    at: Date.now(),
    measure,
    urgent: Boolean(options.urgent),
    label: options.label ?? command.join(' ').slice(0, 80),
  }
  const leave = () => rmSync(place(job.id), { force: true })
  let child
  for (const signal of ['SIGINT', 'SIGTERM', 'SIGHUP'])
    process.on(signal, () => {
      if (child) stop(child)
      else {
        leave()
        process.exit(130)
      }
    })
  if (!inside) {
    await alone(() => put(place(job.id), job))
    for (let told = ''; ;) {
      const state = await alone(() => {
        const all = jobs()
        if (!all.some((j) => j.id === job.id)) return 'cancelled'
        if (!canStart(job, all, slots))
          return (
            all
              .filter((j) => j.started)
              .map((j) => j.label)
              .join(' + ') || 'an earlier job'
          )
        job.started = Date.now()
        put(place(job.id), job)
        return null
      })
      if (state === null) break
      if (state === 'cancelled') throw new Error('this job was cancelled')
      if (Date.now() - job.at > patience) {
        leave()
        console.error(`gpu: no turn after ${minutes(patience)}. The card is used by: ${state}`)
        return 75
      }
      if (state !== told) console.error(`gpu: waits for ${(told = state)}`)
      await pause(400 + Math.random() * 300)
    }
  }
  try {
    if (measure) {
      // The card must be quiet: a program outside the queue changes the result.
      let busy = await load()
      for (let turn = 0; busy > 15 && turn < 10; turn++) {
        await pause(2000)
        busy = await load()
      }
      console.error(
        busy === null
          ? 'gpu: load of the card unknown on this system'
          : busy > 15
            ? `gpu: DISTURBED, the card is at ${busy} % before the start. The result is INCONCLUSIVE`
            : `gpu: card quiet (${busy} %)`,
      )
    }
    const windows = platform() === 'win32'
    child = spawn(command[0], command.slice(1), {
      stdio: 'inherit',
      detached: !windows,
      shell: windows && !/\.(exe|com)$/i.test(command[0]),
      env: { ...process.env, GPU_JOB: inside ? process.env.GPU_JOB : job.id },
    })
    let late = false
    const timer = setTimeout(() => {
      late = true
      console.error(`gpu: stopped after ${minutes(limit)} (--limit)`)
      stop(child)
    }, limit)
    const code = await new Promise((resolve, reject) => {
      child.on('error', reject)
      child.on('exit', (value, signal) => resolve(value ?? (signal ? 130 : 1)))
    })
    clearTimeout(timer)
    return late ? 124 : code
  } finally {
    if (!inside) leave()
  }
}

async function main() {
  const cut = process.argv.indexOf('--'),
    own = process.argv.slice(2, cut < 0 ? undefined : cut),
    command = cut < 0 ? [] : process.argv.slice(cut + 1)
  const { values, positionals } = parseArgs({
    args: own,
    allowPositionals: true,
    options: {
      measure: { type: 'boolean' },
      urgent: { type: 'boolean' },
      label: { type: 'string' },
      limit: { type: 'string' },
      wait: { type: 'string' },
      slots: { type: 'string' },
      help: { type: 'boolean' },
    },
  })
  mkdirSync(FOLDER, { recursive: true })
  const [mode, id] = positionals
  if (mode === 'run' && command.length) return run(command, values)
  if (mode === 'status') {
    const now = Date.now(),
      all = await alone(jobs),
      busy = await load()
    console.log(`card: ${busy === null ? 'load unknown' : `${busy} %`}, ${all.length} jobs`)
    for (const job of [...all.filter((j) => j.started), ...all.filter((j) => !j.started).sort(order(now))])
      console.log(line(job, now))
    return 0
  }
  if (mode === 'cancel' && id)
    return alone(() => {
      const job = jobs().find((j) => j.id === id)
      if (!job || job.started) {
        console.error(job ? 'gpu: this job runs. Ask its owner' : 'gpu: no such job')
        return 1
      }
      rmSync(place(id), { force: true })
      return 0
    })
  const text = readFileSync(fileURLToPath(import.meta.url), 'utf8')
  console.log(text.slice(text.indexOf('/*') + 3, text.indexOf('*/')).replace(/^ \* ?/gm, ''))
  return values.help ? 0 : 2
}

main().then(
  (code) => process.exit(code),
  (error) => {
    console.error(`gpu: ${error.message}`)
    process.exit(2)
  },
)
