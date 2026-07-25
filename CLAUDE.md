# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

Not a traditional application - it's a Claude Code skill project that generates show
posters for the Seattle improv troupe "They Might Be Ghosts." There is no build, lint,
or test suite; the only "code" is the poster generator script inside the skill.

## Commands

Generate a poster from a JSON config:

```bash
/usr/bin/python3 .claude/skills/improv-poster/scripts/generate_poster.py CONFIG.json OUTPUT.png --size print_11x17
```

Sizes: `print_11x17` (2200x3400, default), `instagram_4x5` (2160x2700), `instagram_1x1` (2160x2160).

Use `/usr/bin/python3` explicitly, not a bare `python3`. Pillow is installed system-wide
via the `python3-pillow` dnf package under `/usr/bin/python3`; a pyenv-shimmed `python3`
on `PATH` will not have it and there's no project venv.

Run the bundled example to sanity-check the generator:

```bash
/usr/bin/python3 .claude/skills/improv-poster/scripts/generate_poster.py .claude/skills/improv-poster/assets/example-config.json out.png --size instagram_4x5
```

## Architecture

**The skill (`.claude/skills/improv-poster/`) is the actual product of this repo.**
Everything else in the tree is data it consumes or produces.

- `SKILL.md` - when/how to use the skill, the full config schema, and the workflow for
  keeping the sibling Jekyll site in sync (see below). Read this first for any poster task.
- `scripts/generate_poster.py` - the renderer. Single-pass Pillow script: measure every
  element first (title font size, logo box size, section heights), shrink title/logos if
  the content overflows the canvas, then distribute leftover vertical space into three
  flexible gaps so the layout balances regardless of act count or title length. All sizes
  are ratios of canvas width, which is why new size presets need no other code changes.
  Logos more than 1.4:1 off-square are auto-cropped to fill their slot (`cover`) instead
  of letterboxing (`contain`); override per-act with `"fit"` in the config.
- `scripts/pick_accent.py` - derives a show's accent color from a seed string (e.g. its
  `work/<slug>` name): deterministic per seed (same input always gives the same color),
  hue varies but saturation and relative luminance are held in the band the default coral
  falls in, so every show gets a distinct-but-related, legible accent. Run once per show;
  the result is saved into that show's `config.json`, not re-derived on later edits.
- `references/design-system.md` - the design tokens (colors, type ratios, layout order)
  behind the house style, with the rationale. Read before changing the look.
- `assets/fonts/`, `assets/example-config.json`, `assets/example-logos/` - bundled
  Liberation Sans fonts and a runnable reference example.

**Data directories at the repo root:**

- `logos/` - real act logos reused across posters (e.g. `they-might-be-ghosts.webp`).
- `work/<slug>/` - the working-directory convention for an in-progress or previously-made
  show: `config.json` (the editable source of truth) plus the rendered sizes
  (`poster.png`, `poster-instagram-4x5.png`, etc). `<slug>` matches the date+venue naming
  used for the site image, so a show's working files and its published image can be
  correlated. Always save configs here, not as loose files in the repo root - it's the
  only way to revise a show later without reconstructing the config from scratch.
- `out/` - flat output directory predating the `work/` convention; left as-is, not used
  for new posters.

**Cross-repo relationship:** every show poster also needs to appear on the live Jekyll
site at `../theymightbeghosts` (a separate git repo, deployed at theymightbeghosts.com).
Creating or updating a poster means also copying the rendered image into
`../theymightbeghosts/assets/img/` and adding/editing the matching entry in
`../theymightbeghosts/_data/events.yml`. The full field mapping (poster config ->
events.yml fields) is documented in SKILL.md under "Syncing to the live site" - do not
`git add`/`commit`/`push` in that repo; that's left to the user.

This repo itself is not a git repository; `../theymightbeghosts` is.

## After finishing a poster with the full lineup

Once a poster's config is final (full lineup locked, including any magic/special
guests), remind Ron to do these three things - they are manual and not something
Claude does automatically:

1. Post to social media (Instagram/Bluesky).
2. Send Jules the poster.
3. Update the live site (see "Cross-repo relationship" above).
