#!/usr/bin/env python3
"""
Generate an improv show poster from a JSON config.

Usage:
    python generate_poster.py CONFIG.json OUTPUT.png [--size print_11x17]

Sizes: print_11x17 (default), instagram_4x5, instagram_1x1.

The layout auto-fits: the title scales to the canvas width, then the
remaining vertical space is distributed between sections so the poster
fills the page without overflowing, regardless of how many acts you list
or how long the title is. See references/design-system.md for the tokens.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUNDLED_FONTS = os.path.join(SKILL_DIR, "assets", "fonts")
SYSTEM_FONTS = "/usr/share/fonts/truetype/liberation"


def font_path(name):
    for base in (BUNDLED_FONTS, SYSTEM_FONTS):
        p = os.path.join(base, name)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(
        f"{name} not found. Install Liberation Sans (Fedora: "
        f"dnf install liberation-sans-fonts) or keep assets/fonts populated."
    )


FB = font_path("LiberationSans-Bold.ttf")      # titles, names, labels, venue
FR = font_path("LiberationSans-Regular.ttf")   # address, times
FI = font_path("LiberationSans-Italic.ttf")    # special guest line

# ---- design tokens (see references/design-system.md) ----
BG = (255, 255, 255)
INK = (20, 20, 20)
ACCENT = (239, 107, 99)        # coral sampled from a logo; override per show
GUEST_GRAY = (70, 70, 70)
DIVIDER = (220, 220, 220)

PRESETS = {
    "print_11x17": (2200, 3400),
    "instagram_4x5": (2160, 2700),
    "instagram_1x1": (2160, 2160),
}


def font(path, size):
    return ImageFont.truetype(path, max(8, int(size)))


def text_w(d, s, f):
    return d.textbbox((0, 0), s, font=f)[2]


def fit_font(d, s, path, target_w, start):
    size = int(start)
    while size > 12:
        f = font(path, size)
        if text_w(d, s, f) <= target_w:
            return f, size
        size -= 4
    return font(path, 12), 12


def tracked(d, xy, s, f, fill, tracking):
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += text_w(d, ch, f) + tracking
    return x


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


def cover(im, box):
    """Scale to fill a square box, then center-crop the overflow."""
    w, h = im.size
    scale = max(box / w, box / h)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    im = im.resize((nw, nh), Image.LANCZOS)
    left, top = (nw - box) // 2, (nh - box) // 2
    return im.crop((left, top, left + box, top + box))


AUTO_FIT_ASPECT_THRESHOLD = 1.4


def auto_fit(im):
    """Logos far from square would letterbox into a thin strip under
    "contain" - default those to "cover" (center-crop to square) instead."""
    w, h = im.size
    aspect = max(w, h) / max(1, min(w, h))
    return "cover" if aspect > AUTO_FIT_ASPECT_THRESHOLD else "contain"


def line_height(f, factor=1.0):
    asc, desc = f.getmetrics()
    return int((asc + desc) * factor)


def wrap(d, text, f, max_w):
    words, lines, cur = text.split(" "), [], ""
    for w_ in words:
        test = (cur + " " + w_).strip()
        if text_w(d, test, f) <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def load_logo(path):
    im = Image.open(path)
    # trim white only for logos that sit on a white field (png/webp);
    # leave bordered raster art (jpeg memes etc.) as-is.
    if path.lower().endswith((".png", ".webp", ".gif")):
        return trim_white(im)
    return im.convert("RGB")


def render(cfg, size_key):
    W, H = PRESETS[size_key]
    MARGIN = round(W * 0.077)
    USABLE = W - 2 * MARGIN
    img = Image.new("RGB", (W, H), cfg.get("bg", BG))
    d = ImageDraw.Draw(img)
    accent = tuple(cfg["accent"]) if "accent" in cfg else ACCENT

    # ----- size every element first, then justify vertically -----
    title_lines = [t.upper() for t in cfg["title_lines"]]
    widest = max(title_lines, key=lambda s: text_w(d, s, font(FB, 100)))
    title_cap = round(W * 0.20)
    f_title, _ = fit_font(d, widest, FB, USABLE, start=title_cap)
    title_lh = line_height(f_title, 0.84)

    f_kicker = font(FB, round(W * 0.021))
    f_section = font(FB, round(W * 0.018))
    f_name = font(FB, round(W * 0.035))
    f_guest = font(FI, round(W * 0.030))
    f_venue = font(FB, round(W * 0.043))
    f_addr = font(FR, round(W * 0.025))
    f_when = font(FB, round(W * 0.029))
    f_times = font(FR, round(W * 0.025))
    f_free = font(FB, round(W * 0.038))

    f_banner = font(FB, round(W * 0.044))
    f_banner_sub = font(FR, round(W * 0.021))
    banner = cfg.get("magic_banner")
    bpad_y = round(H * 0.016)
    if banner:
        banner_h = bpad_y * 2 + line_height(f_banner)
        if banner.get("sub"):
            banner_h += round(H * 0.004) + line_height(f_banner_sub)
    else:
        banner_h = 0

    box = round(W * 0.145)
    acts = cfg["acts"]
    name_x = MARGIN + box + round(W * 0.030)
    name_w = W - MARGIN - name_x
    logos = []
    for a in acts:
        logos.append(load_logo(a["logo"]) if a.get("logo") else None)

    gmin = round(H * 0.012)

    def heights(title_lh_, box_):
        row_h = box_ + round(box_ * 0.20)
        h = round(H * 0.044)                         # top margin
        h += line_height(f_kicker) + gmin + 8        # kicker + rule
        h += title_lh_ * len(title_lines)            # title
        if banner:
            h += round(H * 0.018) + banner_h + gmin   # magic banner
        h += line_height(f_section) + gmin           # featuring label
        h += row_h * len(acts)                       # lineup rows
        if cfg.get("special_guest"):
            h += gmin + line_height(f_guest) + gmin
        h += 8 + gmin                                # footer accent rule
        h += line_height(f_venue, 1.08)
        h += line_height(f_addr, 1.1)
        h += line_height(f_when, 1.05)
        h += line_height(f_times, 1.1)
        h += line_height(f_free) + round(H * 0.018) * 2  # badge
        h += round(H * 0.044)                        # bottom margin
        return h, row_h

    # shrink title + logos until content fits the canvas
    total, row_h = heights(title_lh, box)
    while total > H and (f_title.size > 40 or box > 80):
        if f_title.size > 40:
            f_title = font(FB, f_title.size - 6)
            title_lh = line_height(f_title, 0.84)
        if box > 80:
            box -= 14
            name_x = MARGIN + box + round(W * 0.030)
            name_w = W - MARGIN - name_x
        total, row_h = heights(title_lh, box)

    slack = max(0, H - total)
    # distribute slack into three flexible gaps
    gap_a = gmin + round(slack * 0.34)   # header -> title
    gap_b = gmin + round(slack * 0.30)   # title -> featuring
    gap_c = gmin + round(slack * 0.36)   # lineup -> footer

    # ----- draw -----
    y = round(H * 0.044)
    tracked(d, (MARGIN, y), cfg.get("kicker", ""), f_kicker, INK, 8)
    y += line_height(f_kicker) + gmin
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=accent, width=8)
    y += gap_a

    sup = cfg.get("title_superscript")
    last_idx = len(title_lines) - 1
    for i, ln in enumerate(title_lines):
        d.text((MARGIN, y), ln, font=f_title, fill=accent if i == 0 else INK)
        if sup and i == last_idx:
            f_sup = font(FB, max(14, int(f_title.size * 0.45)))
            sx = MARGIN + text_w(d, ln, f_title) + int(f_title.size * 0.06)
            d.text((sx, y - int(f_title.size * 0.03)), str(sup), font=f_sup, fill=accent)
        y += title_lh
    y += gap_b

    if banner:
        by0 = y + round(H * 0.018)
        by1 = by0 + banner_h
        d.rectangle([MARGIN, by0, W - MARGIN, by1], fill=accent)
        line_txt = banner["line"]
        lw = text_w(d, line_txt, f_banner)
        ty = by0 + bpad_y
        d.text(((W - lw) / 2, ty), line_txt, font=f_banner, fill=(255, 255, 255))
        if banner.get("sub"):
            ty += line_height(f_banner) + round(H * 0.004)
            sw = text_w(d, banner["sub"], f_banner_sub)
            d.text(((W - sw) / 2, ty), banner["sub"], font=f_banner_sub, fill=(255, 255, 255))
        y = by1 + gmin

    tracked(d, (MARGIN, y), cfg.get("featuring_label", "FEATURING"), f_section, INK, 10)
    y += line_height(f_section) + gmin

    for idx, (a, logo) in enumerate(zip(acts, logos)):
        top, bottom = y, y + row_h
        cy = (top + bottom) / 2
        if logo is not None:
            if a.get("fit", auto_fit(logo)) == "cover":
                fitted = cover(logo, box)
                img.paste(fitted, (MARGIN, int(cy - box / 2)))
            else:
                fitted = contain(logo, box, box)
                lw, lh = fitted.size
                img.paste(fitted, (int(MARGIN + box / 2 - lw / 2), int(cy - lh / 2)))
        else:
            x0, y0 = MARGIN, int(cy - box / 2)
            x1, y1 = MARGIN + box, int(cy + box / 2)
            dash = max(12, box // 12)
            for x in range(x0, x1, dash * 2):
                d.line([(x, y0), (min(x + dash, x1), y0)], fill=accent, width=6)
                d.line([(x, y1), (min(x + dash, x1), y1)], fill=accent, width=6)
            for yy in range(y0, y1, dash * 2):
                d.line([(x0, yy), (x0, min(yy + dash, y1))], fill=accent, width=6)
                d.line([(x1, yy), (x1, min(yy + dash, y1))], fill=accent, width=6)
        nm_lines = wrap(d, a["name"].upper(), f_name, name_w)
        nm_lh = line_height(f_name, 1.02)
        ty = cy - nm_lh * len(nm_lines) / 2
        for nl in nm_lines:
            d.text((name_x, ty), nl, font=f_name, fill=INK)
            ty += nm_lh
        y = bottom
        if idx != len(acts) - 1:
            d.line([(MARGIN, y), (W - MARGIN, y)], fill=DIVIDER, width=4)

    if cfg.get("special_guest"):
        y += gmin
        d.text((name_x, y), cfg["special_guest"], font=f_guest, fill=GUEST_GRAY)
        y += line_height(f_guest) + gmin

    y += gap_c
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=accent, width=8)
    y += gmin

    d.text((MARGIN, y), cfg["venue"], font=f_venue, fill=INK)
    y += line_height(f_venue, 1.08)
    if cfg.get("address"):
        d.text((MARGIN, y), cfg["address"], font=f_addr, fill=INK)
        y += line_height(f_addr, 1.1)
    if cfg.get("date"):
        d.text((MARGIN, y), cfg["date"], font=f_when, fill=INK)
        y += line_height(f_when, 1.05)
    if cfg.get("times"):
        d.text((MARGIN, y), cfg["times"], font=f_times, fill=INK)
        y += line_height(f_times, 1.1)

    if cfg.get("admission"):
        pad_x = round(W * 0.020)
        pad_y = round(H * 0.018)
        txt = cfg["admission"]
        fw = text_w(d, txt, f_free)
        d.rectangle([MARGIN, y, MARGIN + fw + pad_x * 2,
                     y + line_height(f_free) + pad_y * 2], fill=accent)
        d.text((MARGIN + pad_x, y + pad_y - 4), txt, font=f_free, fill=(255, 255, 255))

    return img


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    cfg_path, out_path = sys.argv[1], sys.argv[2]
    size_key = "print_11x17"
    if "--size" in sys.argv:
        size_key = sys.argv[sys.argv.index("--size") + 1]
    if size_key not in PRESETS:
        print(f"Unknown size '{size_key}'. Options: {', '.join(PRESETS)}")
        sys.exit(1)
    with open(cfg_path) as fh:
        cfg = json.load(fh)
    # resolve relative logo paths against the config file's directory
    base = os.path.dirname(os.path.abspath(cfg_path))
    for a in cfg.get("acts", []):
        if a.get("logo") and not os.path.isabs(a["logo"]):
            a["logo"] = os.path.join(base, a["logo"])
    img = render(cfg, size_key)
    img.save(out_path)
    print(f"saved {out_path} {img.size} ({size_key})")


if __name__ == "__main__":
    main()
