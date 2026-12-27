// PNG files of 8 bits for each channel (grey, RGB, RGBA, palette), read and written with Node only.
import { deflateSync, inflateSync } from 'node:zlib'

const SIGNATURE = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10])
const TABLE = Uint32Array.from({ length: 256 }, (_, n) => {
  for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1
  return n >>> 0
})
const crc = (bytes) => {
  let c = 0xffffffff
  for (const b of bytes) c = TABLE[(c ^ b) & 255] ^ (c >>> 8)
  return (c ^ 0xffffffff) >>> 0
}

/** `{ width, height, rgba }`, rows from the top. */
export function decodePng(file, name = 'image') {
  if (!file.subarray(0, 8).equals(SIGNATURE)) throw new Error(`${name} is not a PNG file`)
  const width = file.readUInt32BE(16),
    height = file.readUInt32BE(20),
    [depth, colour, , , interlaced] = file.subarray(24, 29)
  const size = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 }[colour]
  if (depth !== 8 || interlaced || !size)
    throw new Error(`${name}: only PNG files of 8 bits without interlacing are read (found ${depth} bits)`)
  const parts = []
  let palette, clear
  for (let at = 8; at < file.length;) {
    const length = file.readUInt32BE(at),
      kind = file.toString('latin1', at + 4, at + 8),
      data = file.subarray(at + 8, at + 8 + length)
    if (kind === 'IDAT') parts.push(data)
    if (kind === 'PLTE') palette = data
    if (kind === 'tRNS') clear = data
    at += 12 + length
  }
  const raw = inflateSync(Buffer.concat(parts)),
    line = width * size,
    pixels = new Uint8Array(line * height),
    rgba = new Uint8Array(width * height * 4)
  for (let y = 0; y < height; y++) {
    const from = y * (line + 1),
      to = y * line,
      rule = raw[from]
    for (let i = 0; i < line; i++) {
      const a = i >= size ? pixels[to + i - size] : 0,
        b = y ? pixels[to + i - line] : 0,
        c = y && i >= size ? pixels[to + i - line - size] : 0
      let guess = 0
      if (rule === 1) guess = a
      else if (rule === 2) guess = b
      else if (rule === 3) guess = (a + b) >> 1
      else if (rule === 4) {
        const pa = Math.abs(b - c),
          pb = Math.abs(a - c),
          pc = Math.abs(a + b - 2 * c)
        guess = pa <= pb && pa <= pc ? a : pb <= pc ? b : c
      }
      pixels[to + i] = raw[from + 1 + i] + guess
    }
  }
  for (let p = 0, i = 0; p < rgba.length; p += 4, i += size) {
    const grey = colour === 0 || colour === 4
    const source = colour === 3 ? palette : pixels,
      at = colour === 3 ? pixels[i] * 3 : i
    rgba[p] = source[at]
    rgba[p + 1] = source[grey ? at : at + 1]
    rgba[p + 2] = source[grey ? at : at + 2]
    rgba[p + 3] =
      colour === 6 ? pixels[i + 3] : colour === 4 ? pixels[i + 1] : colour === 3 ? (clear?.[pixels[i]] ?? 255) : 255
  }
  return { width, height, rgba }
}

export function encodePng({ width, height, rgba }) {
  const raw = Buffer.alloc((width * 4 + 1) * height)
  for (let y = 0; y < height; y++) raw.set(rgba.subarray(y * width * 4, (y + 1) * width * 4), y * (width * 4 + 1) + 1)
  const chunk = (kind, data) => {
    const out = Buffer.alloc(12 + data.length)
    out.writeUInt32BE(data.length, 0)
    out.write(kind, 4, 'latin1')
    out.set(data, 8)
    out.writeUInt32BE(crc(out.subarray(4, 8 + data.length)), 8 + data.length)
    return out
  }
  const header = Buffer.alloc(13)
  header.writeUInt32BE(width, 0)
  header.writeUInt32BE(height, 4)
  header.set([8, 6, 0, 0, 0], 8)
  return Buffer.concat([
    SIGNATURE,
    chunk('IHDR', header),
    chunk('IDAT', deflateSync(raw, { level: 6 })),
    chunk('IEND', Buffer.alloc(0)),
  ])
}
