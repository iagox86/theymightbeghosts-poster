#!/usr/bin/env python3
"""
Deterministically pick a show accent color from a seed string (e.g. the
show's work/<slug> name). Stays in the same saturation/luminance family as
the default coral (#EF6B63) - only the hue changes - so posters stay
visually related but each show gets a distinct accent.

Usage:
    python scripts/pick_accent.py SEED
"""
import hashlib
import sys

SATURATION = 0.78
# band the default coral's relative luminance (~0.298) falls in, so any hue
# reads about as legible for accent-on-white text and white-on-accent badges
LUMINANCE_BAND = (0.24, 0.36)


def hsl_to_rgb(h, s, l):
    h = (h % 360) / 360
    if s == 0:
        r = g = b = l
    else:
        q = l * (1 + s) if l < 0.5 else l + s - l * s
        p = 2 * l - q

        def hue_to_rgb(p, q, t):
            t %= 1
            if t < 1 / 6:
                return p + (q - p) * 6 * t
            if t < 1 / 2:
                return q
            if t < 2 / 3:
                return p + (q - p) * (2 / 3 - t) * 6
            return p

        r = hue_to_rgb(p, q, h + 1 / 3)
        g = hue_to_rgb(p, q, h)
        b = hue_to_rgb(p, q, h - 1 / 3)
    return round(r * 255), round(g * 255), round(b * 255)


def relative_luminance(r, g, b):
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def pick_accent(seed):
    hue = int(hashlib.sha256(seed.encode()).hexdigest(), 16) % 360
    lo, hi = LUMINANCE_BAND
    # luminance rises monotonically with l for a fixed hue/saturation, so
    # binary search on l always finds the target band regardless of hue
    l_lo, l_hi = 0.02, 0.98
    for _ in range(25):
        l_mid = (l_lo + l_hi) / 2
        rgb = hsl_to_rgb(hue, SATURATION, l_mid)
        lum = relative_luminance(*rgb)
        if lo <= lum <= hi:
            break
        if lum > hi:
            l_hi = l_mid
        else:
            l_lo = l_mid
    return rgb, hue


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    seed = sys.argv[1]
    (r, g, b), hue = pick_accent(seed)
    print(f'"accent": [{r}, {g}, {b}]  # hue {hue}deg from seed "{seed}" (#{r:02x}{g:02x}{b:02x})')


if __name__ == "__main__":
    main()
