# screenshots-to-notes

A [Claude Code](https://code.claude.com) skill that turns screenshots of an online lecture into
textbook-style Markdown notes, with the slides embedded.

1. **Capture** (Windows, macOS, Linux): the capture script screenshots one monitor every 3 s and keeps a frame only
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

In Claude Code:

```
/stn start [flags]          # starts recording; without flags asks: paths, slide size, language, additions, monitor
/stn stop [folder]          # stops recording and writes the notes with the settings chosen at start
/stn regen [notes.md] [flags]  # writes the notes again (other flags, or after adding images)
```

`start` also takes `screens=<path>` and `screen=N` (monitors are numbered from 1; at start the
number is shown on every monitor, then "stn records this screen" on the chosen one). Keep the
Claude Code session open while recording. Images you put into the screenshots folder yourself
always go into the notes. To run the capture script by hand instead:

Any OS (Python 3.9+; [uv](https://docs.astral.sh/uv/) installs the dependencies itself, or
`pip install mss pillow` and run with `python3`):

```
uv run skills/screenshots-to-notes/capture.py [--screen N] [--interval-sec 3] [--min-changed-pct 3] [--screens-dir <path>] [--identify]
```

Windows without Python, same options:

```
powershell -ExecutionPolicy Bypass -File skills\screenshots-to-notes\capture.ps1 [-Screen N] [-IntervalSec 3] [-MinChangedPct 3] [-ScreensDir <path>] [-Identify]
```

macOS: allow Screen Recording for your terminal (System Settings -> Privacy & Security), otherwise
only the wallpaper is captured. Linux: works under X11; under Wayland it does not (log in with an
X11 session).

Stop it with Ctrl+C after the lecture. Then, in Claude Code (also builds notes from any folder of screenshots):

```
/stn [folder] [out=<path>] [img|img=<px>|noimg] [explain] [language]
```

| Argument | Meaning | Default |
| --- | --- | --- |
| folder | screenshots folder, or a folder of them (its newest subfolder is taken) | newest folder in `<Desktop>/lecture_screenshots` |
| `out=<path>` | folder for the notes | `<Desktop>/generated_notes` |
| `img` / `img=<px>` / `noimg` | embed the slides at this width, or not | `img=600` |
| `explain` | add Claude's explanations beyond the slides, marked as additions | slides only |
| language code | language of the notes; English terms are kept | `ru` |

Screenshots go to `<ScreensDir>/<date_time>/`, notes to `<out>/<date>_<topic>.md` with the slides
in a folder of the same name.

Known limitations: [`limitations.md`](skills/screenshots-to-notes/limitations.md).

## License

MIT
