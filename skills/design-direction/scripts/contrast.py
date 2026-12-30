#!/usr/bin/env python3
"""Contrast of colour pairs, as WCAG 2.2 defines it. Exit 1 if a pair is too low.

contrast.py "#111/#fff" "#767676/#fff:large" "#ccc/#fff:ui"      text/surface, 4.5:1; :large and :ui, 3:1
"""
import re
import sys

LIMITS = {"": 4.5, "text": 4.5, "large": 3.0, "ui": 3.0}


def channels(colour):
    digits = colour.strip().lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{3}|[0-9a-fA-F]{6}", digits):
        raise ValueError("%r: write an opaque colour as #rgb or #rrggbb" % colour)
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    return [int(digits[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def luminance(colour):
    red, green, blue = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels(colour))
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def ratio(one, two):
    low, high = sorted((luminance(one), luminance(two)))
    return (high + 0.05) / (low + 0.05)


def main(pairs):
    if not pairs or pairs[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if pairs else 2
    failed = 0
    for pair in pairs:
        colours, _, kind = pair.partition(":")
        try:
            text, surface = colours.split("/")
            limit, value = LIMITS[kind], ratio(text, surface)
        except (ValueError, KeyError) as error:
            print("cannot read %s (%s)" % (pair, error), file=sys.stderr)
            return 2
        good = value >= limit
        failed += not good
        # Cut, not rounded: 4.499 is not 4.5.
        print("%s  %.2f:1  %s  (minimum %.1f)" % ("ok  " if good else "FAIL", int(value * 100) / 100, pair, limit))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
