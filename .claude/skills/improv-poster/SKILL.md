---
name: improv-poster
description: >-
  Generate clean, high-contrast improv/comedy show posters from a JSON config,
  in print (11x17) and Instagram (4:5, 1:1) sizes. Use this skill whenever the
  user wants to make, lay out, or update a show poster, gig flyer, lineup
  graphic, or event poster for a live show, especially improv or comedy, or
  references the "Ghosts Made Me Do It" house style. It bundles the fonts,
  colors, and layout system so posters stay visually consistent across shows.
  Trigger it even if the user just uploads act logos and show details and asks
  for "a poster" without naming the style.
---

# Improv Poster

A reusable generator for a clean / minimal, high-contrast two-color show
poster. Content lives in a JSON config; the script handles fonts, color,
logo placement, and an auto-fitting vertical layout so the poster fills the
page without overflow regardless of how many acts or how long the title is.

## When to use

Producing or updating a poster for a live show (improv, comedy, music open
mic, variety night). The house style: a big stacked all-caps title with the
first line in an accent color, a `FEATURING` lineup of acts (logo + name),
an optional understated italic "special guest" line, and a footer with venue,
date, times, and an admission badge.

## Quick start

```bash
python scripts/generate_poster.py CONFIG.json OUTPUT.png --size print_11x17
```

Sizes: `print_11x17` (default, 2200x3400), `instagram_4x5` (2160x2700),
`instagram_1x1` (2160x2160). Generate one config into several sizes by
re-running with different `--size` values; the layout re-flows, it does not
crop.

A working example is in `assets/example-config.json` (with logos in
`assets/example-logos/`). Run it to see the reference output:

```bash
python scripts/generate_poster.py assets/example-config.json out.png --size instagram_4x5
```

## Working directory

Keep each show's interim files together under `work/<slug>/`, where `<slug>`
matches the date + venue naming used for the site image (e.g.
`2026-08-10-vermillion`):

```
work/2026-08-10-vermillion/
  config.json               # the JSON config - the only editable source of truth
  poster.png                # print_11x17
  poster-instagram-4x5.png
  poster-instagram-1x1.png  # only the sizes actually generated
```

Save `config.json` there, not as a loose file in the project root - it's what
lets you revise a show later (new lineup, corrected time) without
reconstructing the config from scratch. When updating an existing show,
open and edit that folder's `config.json` and regenerate, rather than
starting a new one - including its `accent`, which was picked once for this
show and should stay put across edits (see `pick_accent.py` in Config
schema below).

The copy pushed to `../theymightbeghosts/assets/img/` (see "Syncing to the
live site" below) is a plain copy of `work/<slug>/poster.png`, not a link -
after editing the config, regenerate and re-copy it there.

`out/` holds older posters made before this convention; leave it as-is.

## Config schema

```json
{
  "kicker": "LIVE IMPROV  /  FREE SHOW",
  "title_lines": ["Ghosts", "Made Me", "Do It"],
  "title_superscript": "3",
  "accent": [239, 107, 99],
  "featuring_label": "FEATURING",
  "magic_banner": { "line": "PLUS LIVE MAGIC", "sub": "optional smaller line" },
  "acts": [
    { "name": "They Might Be Ghosts", "logo": "logos/ghosts.webp" },
    { "name": "Jazz Hands and Panic", "logo": null }
  ],
  "special_guest": "plus a special magical guest . . .",
  "venue": "THE VERMILLION",
  "address": "1508 11th Ave, Seattle, WA 98122",
  "date": "WEDNESDAY, JUNE 24, 2026",
  "times": "Doors 6:30 PM  /  Show 7:00 PM",
  "admission": "FREE ADMISSION"
}
```

Field notes:
- `title_lines`: each entry is one line; the script upper-cases them and
  colors the first line with the accent. Keep to 2-4 short lines.
- `title_superscript`: optional. A small raised character drawn in the accent
  color after the last title line, e.g. `"3"` to mark a third edition of a
  recurring show. Omit to drop it.
- `accent`: optional `[r, g, b]`. Omit to use the default coral
  `[239, 107, 99]`. For a new show, generate one instead of reusing coral or
  guessing by eye: `python scripts/pick_accent.py <slug>` (same `<slug>` as
  the show's working directory, below) prints a deterministic `"accent": [...]`
  line - same hue every time for that slug, different hue for a different
  slug, always in the same saturation/luminance family as the default so
  posters stay visually related but distinct. Paste its output into the
  config and leave it there; don't re-run it on later edits to the same show
  unless the user explicitly wants a new color.
- `acts[].logo`: path relative to the config file, or `null` for a dashed
  "logo TBD" placeholder box. `.png` / `.webp` logos get their white
  background trimmed automatically; `.jpg` art is placed as-is. If an act
  doesn't have a logo yet, set this to `null` rather than guessing, inventing
  one, or leaving the act out of the lineup.
- `acts[].fit`: optional, `"contain"` fits the whole logo inside the square
  slot, `"cover"` scales it to fill the slot and center-crops the overflow.
  Default is auto: the script crops to square (`"cover"`) any logo whose
  aspect ratio is more than 1.4:1, since those would otherwise letterbox
  into a thin strip; near-square logos are left uncropped (`"contain"`). Set
  this explicitly to `"contain"` to force letterboxing instead, e.g. when
  cropping a logo would cut off its edges/text.
- `special_guest`, `address`, `date`, `times`, `admission`: all optional.
  Omit any to drop that element.
- `magic_banner`: optional. A full-width filled accent bar (white centered
  text) placed between the title and the lineup, for prominently featuring
  something that is not part of the lineup (e.g. live magic acts). `line` is
  required, `sub` is an optional smaller second line. Omit the whole object
  to drop the banner.
- A poster needs a `date`. If the user has not given one, insert a visible
  `[DATE]` placeholder and flag it rather than guessing.

## Design system

Tokens (fonts, colors, sizing ratios, layout order) are documented in
`references/design-system.md`. Read it before changing the look or porting
the style to a different layout. Summary: Liberation Sans (Bold / Regular /
Italic), white background, near-black ink `#141414`, one accent color, gray
dividers. All sizes are ratios of the canvas width, so the look holds across
presets.

## Dependencies

Python 3 with Pillow (`pip install Pillow`). Fonts are bundled in
`assets/fonts/`; if missing, the script falls back to system Liberation Sans
(Fedora: `dnf install liberation-sans-fonts`). The pipeline is Python because
it depends on Pillow's font metrics and image compositing; there is no benefit
to rewriting it in another language.

## Note on logos

Use whatever logo the troupe supplies for an act, including photos or meme
templates - that's their call to make for their own bits, not something to
flag on every poster.

## Syncing to the live site

The show also lives on the Jekyll site at `../theymightbeghosts` (sibling of
this repo, deployed at theymightbeghosts.com). Whenever you create a poster
for a new show, or update one for a show that's already listed, keep two
things there in sync: the poster image and its `_data/events.yml` entry.
Do this automatically as part of finishing the poster, don't wait to be
asked separately - but don't `git add`/`commit`/`push` in that repo; leave
version control to the user.

### Poster image

Copy `work/<slug>/poster.png` into `../theymightbeghosts/assets/img/`, named
`YYYY-MM-DD-slug.ext` (date = show date, slug = a few words from the show or
venue), e.g. `2026-06-24-show-poster-vermillion.jpeg` - reuse the same slug
you used for the working directory so the two are easy to correlate. Any
common image extension is fine (png/jpg/jpeg/webp all appear in that
directory already), but the print_11x17 render is what's actually used on
the live site. That repo's `make-thumbnails.sh` is unrelated - it only
thumbnails the photo gallery, not show posters - so there's no separate
resize step.

### `_data/events.yml` entry

A flat list under `shows:`. Existing entries look like:

```yaml
- title: Ghosts Made Me Do It @ The Vermillion (with Jazz Hands, Stay Silly, and special magic guests!)
  date: "2026-07-23T19:00:00-07:00"
  doors: "6:30pm"
  venue: The Vermillion
  venue_url: https://maps.app.goo.gl/sNMJPF7gPK3NLnQFA
  # url: https://.../ticket-link-once-there-is-one
  image: 2026-07-23-show-poster-vermillion.png
```

Map from the poster config:
- `title` here is a full descriptive title, NOT the poster's `title_lines` -
  build it as `<show name> @ <venue> (with <act1>, <act2>, ...)` from
  `cfg.venue` and `cfg.acts[].name`.
- `date`: the show date plus the "Show" time (not doors) from `times`, as ISO
  8601 with the Pacific offset for that time of year (`-07:00` PDT roughly
  Mar-Nov, `-08:00` PST otherwise).
- `doors`: the "Doors" time from `times`, lowercase (e.g. `"6:30pm"`). Omit
  the field if there's no separate doors time.
- `image`: the filename you just copied into `assets/img/`.
- `venue_url`, `url`: ask the user rather than guessing or inventing a map or
  ticket link. Comment out `url:` (as above) if there isn't one yet.
- `details`: optional freeform line shown beyond the poster's admission
  badge - only add it if the user gives you something worth surfacing.

List order isn't load-bearing (the site re-sorts by `date`), but the file is
kept newest-first by convention, so insert new entries there. When updating
an existing show (new poster, lineup change, date moved), find its entry by
matching `venue` + approximate `date`/title and edit it in place instead of
appending a duplicate.
