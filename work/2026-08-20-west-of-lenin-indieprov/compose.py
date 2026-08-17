#!/usr/bin/env python3
"""
One-off composite: take the existing (externally-supplied) indieprov poster
and append a "With... [They Might Be Ghosts logo]" footer band, for the
2026-08-20 Indieprov @ Jet City / West of Lenin show only. Not a
generate_poster.py config-driven poster (the base image isn't ours), so this
lives as its own small script rather than a JSON config.

Usage:
    /usr/bin/python3 compose.py
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SKILL_DIR = "/var/home/ron/projects/theymightbeghosts-poster/.claude/skills/improv-poster"
BUNDLED_FONTS = os.path.join(SKILL_DIR, "assets", "fonts")
SOURCE_POSTER = "/var/home/ron/projects/theymightbeghosts/assets/img/indieprov.png"
LOGO = "/var/home/ron/projects/theymightbeghosts-poster/logos/they-might-be-ghosts.webp"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "poster-instagram-4x5.png")

W, H = 2160, 2700          # matches the skill's instagram_4x5 preset
BAND_H = H - W             # 540px footer band below the (square) source poster

BG = (255, 255, 255)
INK = (20, 20, 20)
GUEST_GRAY = (70, 70, 70)

FI = ImageFont.truetype(os.path.join(BUNDLED_FONTS, "LiberationSans-Italic.ttf"), 88)


def trim_white(im, thresh=245):
    im = im.convert("RGB")
    px = im.load()
    w, h = im.size
    left, top, right, bottom = w, h, 0, 0
    found = False
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if not (r >= thresh and g >= thresh and b >= thresh):
                found = True
                left = min(left, x); right = max(right, x)
                top = min(top, y); bottom = max(bottom, y)
    if not found:
        return im
    pad = 4
    return im.crop((max(0, left - pad), max(0, top - pad),
                    min(w, right + pad), min(h, bottom + pad)))


def contain(im, box_w, box_h):
    w, h = im.size
    scale = min(box_w / w, box_h / h)
    return im.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)


def main():
    canvas = Image.new("RGB", (W, H), BG)

    poster = Image.open(SOURCE_POSTER).convert("RGB")
    poster = poster.resize((W, W), Image.LANCZOS)
    canvas.paste(poster, (0, 0))

    logo = trim_white(Image.open(LOGO))
    logo_box = int(BAND_H * 0.48)
    logo = contain(logo, logo_box, logo_box)

    d = ImageDraw.Draw(canvas)
    text = "With..."
    tb = d.textbbox((0, 0), text, font=FI)
    text_w, text_h = tb[2] - tb[0], tb[3] - tb[1]

    gap = int(BAND_H * 0.06)
    block_h = text_h + gap + logo.height
    block_top = W + (BAND_H - block_h) // 2

    d.text(((W - text_w) // 2 - tb[0], block_top - tb[1]), text, font=FI, fill=GUEST_GRAY)
    logo_top = block_top + text_h + gap
    canvas.paste(logo, ((W - logo.width) // 2, logo_top))

    canvas.save(OUT)
    print(f"wrote {OUT} ({canvas.size[0]}x{canvas.size[1]})")


if __name__ == "__main__":
    main()
