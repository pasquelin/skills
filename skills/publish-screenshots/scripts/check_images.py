#!/usr/bin/env python3
"""check_images: whether product images are correct for publication.

  check_images.py FOLDER_OR_FILE ...            blank or cut images, copies, weight, missing variants
  check_images.py FOLDER --store ios|play       also the sizes that the store accepts
  check_images.py FOLDER --shown 640            also images too small for the width they have on screen (CSS pixels)

Variants are found in the names or folders: light/dark, languages (en, fr…), so that login-light.png
without login-dark.png is reported. Exit code 1 if there is an ERROR. Python 3.8+, no dependency.
"""
import argparse
import hashlib
import os
import re
import struct
import sys
import zlib
from collections import defaultdict

KINDS = (".png", ".jpg", ".jpeg", ".webp", ".avif", ".gif")
THEMES = {"light", "dark", "clair", "sombre", "day", "night", "jour", "nuit"}
LANGS = {"en", "fr", "de", "es", "it", "pt", "nl", "ja", "zh", "ko", "pl", "sv", "da", "nb", "fi", "tr", "ar", "ru", "cs", "uk"}
# Portrait sizes, Apple and Google pages read on 2026-12-27. Read them again before a release:
# developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications
# support.google.com/googleplay/android-developer/answer/9866151
IOS = {(1320, 2868), (1290, 2796), (1260, 2736), (1284, 2778), (1242, 2688), (1206, 2622), (1179, 2556), (1170, 2532), (1125, 2436),
       (1080, 2340), (1242, 2208), (750, 1334), (640, 1136), (2064, 2752), (2048, 2732), (1488, 2266), (1668, 2420), (1668, 2388),
       (1640, 2360), (1668, 2224), (1536, 2048)}


def dimensions(data):
    """(width, height, transparent?) or None."""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        width, height, _, colour = struct.unpack(">IIBB", data[16:26])
        return width, height, colour in (4, 6) or b"tRNS" in data[:2000]
    if data[:3] == b"GIF":
        return (*struct.unpack("<HH", data[6:10]), False)
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        if data[12:16] == b"VP8X":
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little"), bool(data[20] & 16)
        if data[12:16] == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, (bits >> 14 & 0x3FFF) + 1, bool(bits >> 28 & 1)
        width, height = struct.unpack("<HH", data[26:30])
        return width & 0x3FFF, height & 0x3FFF, False
    if data[:2] == b"\xff\xd8":
        at = 2
        while at + 9 < len(data) and data[at] == 0xFF:
            if data[at + 1] in (0xC0, 0xC1, 0xC2):
                height, width = struct.unpack(">HH", data[at + 5:at + 9])
                return width, height, False
            at += 2 + struct.unpack(">H", data[at + 2:at + 4])[0]
    if data[4:12] in (b"ftypavif", b"ftypavis"):
        at = data.find(b"ispe")
        if at > 0:
            return (*struct.unpack(">II", data[at + 8:at + 16]), False)
    return None


def rows(data):
    """Some rows of an 8-bit PNG, as lists of pixels. None for the other files."""
    if data[:4] != b"\x89PNG":
        return None
    width, height, depth, colour, _, _, interlaced = struct.unpack(">IIBBBBB", data[16:29])
    size = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[colour]
    if depth != 8 or interlaced:
        return None
    at, parts = 8, []
    while at < len(data):
        length, kind = struct.unpack(">I4s", data[at:at + 8])
        if kind == b"IDAT":
            parts.append(data[at + 8:at + 8 + length])
        at += 12 + length
    raw, line, before, kept = zlib.decompress(b"".join(parts)), width * size, bytearray(width * size), []
    for y in range(height):
        start = y * (line + 1)
        rule, now = raw[start], bytearray(raw[start + 1:start + 1 + line])
        if rule == 1:
            for i in range(size, line):
                now[i] = (now[i] + now[i - size]) & 255
        elif rule == 2:
            now = bytearray((a + b) & 255 for a, b in zip(now, before))
        elif rule == 3:
            for i in range(line):
                now[i] = (now[i] + ((now[i - size] if i >= size else 0) + before[i]) // 2) & 255
        elif rule == 4:
            for i in range(line):
                a, b, c = (now[i - size] if i >= size else 0), before[i], (before[i - size] if i >= size else 0)
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                now[i] = (now[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        before = now
        if y % max(1, height // 60) == 0:
            kept.append([bytes(now[i:i + size]) for i in range(0, line, size * max(1, width // 60))])
    return kept


def look(data):
    """What seems wrong in the picture itself."""
    sample = rows(data)
    if not sample:
        return None
    pixels = [p for row in sample for p in row]
    main = max(set(pixels), key=pixels.count)
    if pixels.count(main) > 0.985 * len(pixels):
        return "almost one colour: blank page, loader or black screen?"
    flat = 0
    for row in reversed(sample):
        if len(set(row)) > 1:
            break
        flat += 1
    if flat > 0.45 * len(sample):
        return f"the last {100 * flat // len(sample)} % are empty: content cut or not loaded?"
    return None


def variant(path):
    """(name without theme and language, theme, language)"""
    theme = lang = ""
    parts = re.split(r"([/\\._@-])", os.path.splitext(path)[0])
    for i, part in enumerate(parts):
        low = part.lower()
        # A language is a folder, or the start or the end of a name: "de" inside a French name is a word.
        edge = i == 0 or i == len(parts) - 1 or parts[i - 1] in "/\\" or parts[i + 1] in "/\\" or parts[i + 2:i + 3] and parts[i + 2].lower() in THEMES
        if low in THEMES:
            theme, parts[i] = low, "*"
        elif low in LANGS and edge:
            lang, parts[i] = low, "*"
    return "".join(parts), theme, lang


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--store", choices=("ios", "play"))
    parser.add_argument("--shown", type=int, metavar="PX", help="largest width on screen, in CSS pixels")
    parser.add_argument("--max-kb", type=int, default=400, help="weight above which a web image is reported (400)")
    args = parser.parse_args()
    files = []
    for path in args.paths:
        if os.path.isfile(path):
            files.append(path)
        elif not os.path.isdir(path):
            parser.error(f"path not found: {path}")
        for folder, dirs, names in os.walk(path):
            dirs[:] = [d for d in dirs if d not in ("node_modules", ".git")]
            files += [os.path.join(folder, n) for n in names if n.lower().endswith(KINDS)]
    found, same, variants, sizes = defaultdict(list), defaultdict(list), defaultdict(dict), defaultdict(int)
    for path in sorted(files):
        with open(path, "rb") as file:
            data = file.read()
        same[hashlib.sha256(data).hexdigest()].append(path)
        size = dimensions(data)
        if not size:
            found["ERROR", "unreadable", "this image cannot be read"].append(path)
            continue
        width, height, clear = size
        sizes[f"{width}x{height}"] += 1
        name, theme, lang = variant(path)
        variants[name][theme, lang] = path
        try:
            problem = look(data)
        except (zlib.error, IndexError, KeyError, struct.error):
            problem = "damaged file"
        if problem:
            found["CHECK", "content", "look at this image"].append(f"{path}: {problem}")
        short, long = sorted((width, height))
        if args.store:
            if clear:
                found["CHECK", "transparency", "the stores refuse transparency in a screenshot"].append(path)
            if args.store == "ios" and (short, long) not in IOS:
                found["ERROR", "store-size", "size that App Store Connect does not list"].append(f"{path}: {width}x{height}")
            if args.store == "play" and (short < 320 or long > 3840 or long > 2.3 * short):
                found["ERROR", "store-size", "Google Play: 320 to 3840 px, and the long side 2.3 times the short one at most"].append(f"{path}: {width}x{height}")
            elif args.store == "play" and short < 1080:
                found["CHECK", "store-small", "Google Play recommends 1080 px at least on the short side"].append(f"{path}: {width}x{height}")
            if not path.lower().endswith((".png", ".jpg", ".jpeg")):
                found["ERROR", "store-format", "the stores accept JPEG and PNG"].append(path)
        elif len(data) > args.max_kb * 1000:
            found["CHECK", "heavy", "heavy for a web page: WebP or AVIF, or a smaller size"].append(f"{path}: {len(data) // 1000} KB")
        if args.shown and width < 2 * args.shown:
            level = "ERROR" if width < args.shown else "CHECK"
            found[level, "blurred", f"too small for {args.shown} px on a precise screen ({2 * args.shown} px are necessary)"].append(f"{path}: {width} px")
    for group in same.values():
        if len(group) > 1:
            found["CHECK", "copy", "identical files: is a theme or a language wrong?"].append(" = ".join(group[:3]))
    # A group is compared with itself: a product that has only one theme is a choice, not a defect.
    axes = defaultdict(set)
    group = lambda name: os.path.dirname(name.split("*")[0])
    for name, kinds in variants.items():
        for theme, lang in kinds:
            axes[group(name), 0].add(theme)
            axes[group(name), 1].add(lang)
    for name, kinds in variants.items():
        for at in (0, 1):
            have = {k[at] for k in kinds}
            lost = axes[group(name), at] - {""} - have
            if lost and have != {""}:
                found["CHECK", "variant", "a theme or a language is missing"].append(f"{name}: no {', '.join(sorted(lost))}")
    print(f"# {len(files)} images: " + ", ".join(f"{s} x{n}" for s, n in sorted(sizes.items(), key=lambda x: -x[1])[:6]))
    for (level, code, message), where in sorted(found.items(), key=lambda x: (x[0][0] != "ERROR", x[0][1])):
        print(f"{level} {code} x{len(where)}: {message}" + "".join(f"\n    {w[:200]}" for w in where[:6]))
    return 1 if any(k[0] == "ERROR" for k in found) else 0 if files else 2


if __name__ == "__main__":
    sys.exit(main())
