# Design System

The tokens behind the improv poster house style. All distances are expressed
as ratios of the canvas width `W` (or height `H`) so the design holds at any
preset size. `scripts/generate_poster.py` is the source of truth; this file
explains the intent.

## Canvas presets

| key             | pixels      | use                          |
|-----------------|-------------|------------------------------|
| print_11x17     | 2200 x 3400 | print (11x17 ratio, ~200dpi) |
| instagram_4x5   | 2160 x 2700 | IG feed portrait (2x 1080)   |
| instagram_1x1   | 2160 x 2160 | IG square                    |

For print, 200 dpi is fine on screen and acceptable for small-run posters.
Bump the print preset to 3300 x 5100 for true 300 dpi if a print shop asks.

## Color

| token    | rgb             | role                                   |
|----------|-----------------|----------------------------------------|
| BG       | 255, 255, 255   | background                             |
| INK      | 20, 20, 20      | primary text                           |
| ACCENT   | 239, 107, 99    | title line 1, rules, badge, placeholder|
| GUEST    | 70, 70, 70      | special-guest italic line              |
| DIVIDER  | 220, 220, 220   | thin lines between lineup rows         |

This is a two-color system: ink + one accent on white. The default accent
`#EF6B63` was sampled from the bandana in the "They Might Be Ghosts" logo.
For a new show, generate a per-show accent with `scripts/pick_accent.py
<slug>` rather than reusing coral or picking one by eye - it derives a hue
deterministically from the slug and holds saturation (~0.78) and relative
luminance (0.24-0.36, the band coral itself falls in) constant, so every
show gets a distinct-but-related color that stays legible as both
accent-on-white text and white-on-accent badge fill. Keep it to a single
accent; adding more colors breaks the
clean look.

## Type

Liberation Sans throughout (Helvetica-like, metric-compatible with Arial):
- Bold: title, act names, kicker, `FEATURING` label, venue, date, badge
- Regular: address, doors/show times
- Italic: the special-guest line only

Size ratios (of `W`):

| element        | ratio   |
|----------------|---------|
| title          | fit to width, capped at 0.20 |
| venue          | 0.043   |
| badge text     | 0.038   |
| act name       | 0.035   |
| guest line     | 0.030   |
| date           | 0.029   |
| address/times  | 0.025   |
| kicker         | 0.021   |
| FEATURING      | 0.018   |

Title line height is 0.84 of the font's ascent+descent (tight stacking).
The kicker and FEATURING labels are letter-spaced (tracking ~8-10 px).

## Layout

Single column, left-aligned to a margin of `0.077 * W`. Top to bottom:

1. Kicker (tracked caps) + full-width accent rule.
2. Title: stacked all-caps lines, first line accent, rest ink.
3. `FEATURING` label.
4. Lineup rows: square logo slot on the left (`0.145 * W`), act name
   (bold caps, wraps if long) vertically centered to its right. Thin gray
   divider between rows, none after the last. A `null` logo renders a dashed
   accent placeholder box.
5. Optional special-guest line: italic, gray, in the name column with no
   logo, so the empty logo slot reads as deliberate mystery.
6. Full-width accent rule, then footer: venue (bold), address, date (bold),
   times, and a solid accent admission badge with white text.

## Auto-fit

The script sizes the title to the width, measures the natural height of all
content, then either shrinks the title and logo slot until it fits (overflow)
or distributes the leftover vertical space into three flexible gaps
(header to title 34%, title to lineup 30%, lineup to footer 36%). This keeps
posters balanced whether there are two acts or six, without manual tuning.

## Extending

- New size: add it to `PRESETS` in the script. Because everything is a ratio
  of `W`, no other change is usually needed.
- Landscape (e.g. 1.91:1): the single-column flow does not suit wide formats.
  A landscape variant wants a two-column split (title left, lineup right) and
  is a separate layout, not a preset.
