# They Might Be Ghosts - Poster Generator

Generates show posters for the Seattle improv troupe "They Might Be Ghosts": a clean,
high-contrast, two-color layout (big stacked title, a `FEATURING` lineup of act logos
and names, a footer with venue/date/times and an admission badge), in print (11x17) and
Instagram (4:5, 1:1) sizes. Content lives in a JSON config; the layout auto-fits so it
looks right whether there are two acts or six, without manual tuning per show.

This is a [Claude Code](https://claude.ai/code) skill project - the generator is meant
to be driven by Claude (see `.claude/skills/improv-poster/SKILL.md`), but the underlying
script also runs standalone.

## Generating a poster by hand

```bash
/usr/bin/python3 .claude/skills/improv-poster/scripts/generate_poster.py CONFIG.json OUTPUT.png --size print_11x17
```

Sizes: `print_11x17` (2200x3400, default), `instagram_4x5` (2160x2700), `instagram_1x1`
(2160x2160).

Requires Python 3 with [Pillow](https://python-pillow.org/). On Fedora, `dnf install
python3-pillow` puts it under `/usr/bin/python3` - use that interpreter explicitly if
your default `python3` (e.g. via pyenv) doesn't have Pillow installed.

Try the bundled example:

```bash
/usr/bin/python3 .claude/skills/improv-poster/scripts/generate_poster.py .claude/skills/improv-poster/assets/example-config.json out.png --size instagram_4x5
```

See `SKILL.md` for the full JSON config schema.

## Picking an accent color

Each show gets its own accent color rather than reusing the same coral every time:

```bash
/usr/bin/python3 .claude/skills/improv-poster/scripts/pick_accent.py SLUG
```

Prints a ready-to-paste `"accent": [r, g, b]` line. It's deterministic (the same
`SLUG` always gives the same color) and stays in the same saturation/legibility
range as the default, so posters look related to each other but distinct show
to show.

## Logos

A logo far from square (e.g. a wide banner) is automatically center-cropped to
fill its slot instead of shrinking into a thin strip - no config needed. An act
without a logo yet should use a `null` logo, which renders as a dashed
placeholder box rather than being left out of the lineup.

## Layout

- `logos/` - real act logos reused across posters.
- `work/<slug>/` - working files for a given show (its `config.json` plus rendered
  images), named to match the show's date and venue.
- `out/` - older poster renders from before the `work/` convention.

## Keeping the website in sync

Every poster also needs to show up on the live site,
[theymightbeghosts.com](https://theymightbeghosts.com), which lives in the sibling
`theymightbeghosts` repo (a Jekyll site). Making or updating a poster means also copying
the image into that repo's `assets/img/` and updating its `_data/events.yml` with the
show details - see `SKILL.md` for the exact mapping.
