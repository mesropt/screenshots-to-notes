# screenshots-to-notes

A [Claude Code](https://code.claude.com) skill that turns screenshots of an online lecture into
textbook-style Markdown notes, with the slides embedded.

1. **Capture** (Windows): `capture.ps1` screenshots one monitor every 3 s and keeps a frame only
   when the slide has changed and stayed on screen, so you get roughly one image per slide.
2. **Write the notes**: `/stn` in Claude Code reads the screenshots, drops duplicates and
   non-lecture frames (ads, other windows), and writes connected prose, not a copy of the bullets,
   plus a folder of clean numbered slides.

## Install

As a plugin:

```
/plugin marketplace add mesropt/screenshots-to-notes
/plugin install screenshots-to-notes@screenshots-to-notes
```

Plugin skills are namespaced: the command is then `/screenshots-to-notes:stn`. For the short
`/stn`, clone the repository and link (or copy) the two folders from `skills/` into
`~/.claude/skills/`.

## Use

```
powershell -ExecutionPolicy Bypass -File skills\screenshots-to-notes\capture.ps1 [-Screen N] [-IntervalSec 3] [-MinChangedPct 3] [-ScreensDir <path>]
```

Stop it with Ctrl+C after the lecture. Then, in Claude Code:

```
/stn [folder] [out=<path>] [img|noimg] [ext] [language]
```

| Argument | Meaning | Default |
| --- | --- | --- |
| folder | screenshots folder, or a folder of them (its newest subfolder is taken) | newest folder in `<Desktop>/lecture_screenshots` |
| `out=<path>` | folder for the notes | `<Desktop>/generated_notes` |
| `img` / `noimg` | embed the slides in the notes | `img` |
| `ext` | add explanations beyond the slides, marked as additions | slides only |
| language code | language of the notes; English terms are kept | `ru` |

Screenshots go to `<ScreensDir>/<date_time>/`, notes to `<out>/<date>_<topic>.md` with the slides
in a folder of the same name.

Known limitations: [`limitations.md`](skills/screenshots-to-notes/limitations.md).

## License

MIT
