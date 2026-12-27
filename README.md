# screenshots-to-notes

A [Claude Code](https://code.claude.com) skill that turns screenshots of an online lecture into
textbook-style notes (Markdown, Word or text), with the slides embedded.

1. **Capture** (Windows, macOS, Linux): the capture script screenshots one monitor every second and keeps a frame only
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

> **Start a few minutes before the lecture.** `/stn start` takes about 2 minutes: Claude finds the
> monitors, asks its questions and launches the recording. Run it before the lecture begins, or
> run it with all flags set (no questions).

In Claude Code:

```
/stn start [flags]          # starts recording; asks what flags do not set: language, monitor, format and slide size, content, folders, auto-stop (folders can be picked in a system folder window)
/stn stop [folder]          # stops recording and writes the notes with the settings chosen at start
/stn regen [notes.md] [flags]  # writes a new version (v2, v3, ...; the old one stays); asks what to change and which model writes it
```

**Stops by itself after 59 minutes without a new slide** (stn assumes you left) and then writes
the notes. At start you choose this time; 60 minutes and more is the "turn on and leave" mode,
e.g. for a recording you watch unattended. As a flag: `/stn start idle=<minutes>` (`idle=0`: never).

If the recording runs on into the next lecture, stn notices it (new title slide, topic or speaker)
and writes separate notes for each lecture, each with its own screenshots folder. Long lectures
are split into equal parts (part 1, part 2, ...) so that quality does not drop: stn first looks
at all screenshots as cheap thumbnail sheets, picks the real slides and reads only those at full
size; the limit is about 100 slides per part for a 200k-token context window, more for larger windows, and
up to 20% over it still stays one part. You can set your own limit in the preferences file.

`start` also takes `screens=<path>` and `screen=N`. Monitors are numbered by stn from 1, left to
right (then top to bottom), so the numbers stay the same after reboots while the display layout
is unchanged (they are not the numbers of the OS display settings); while you choose, each number is shown in the top left corner of its
monitor; with no answer for 5 minutes stn does not start. "stn records this screen" and "stn
stopped" appear in the top left corner of the recorded monitor. Keep the Claude Code session open
while recording. Images you put into the screenshots folder yourself always go into the notes.
To run the capture script by hand instead:

Any OS (Python 3.9+; [uv](https://docs.astral.sh/uv/) installs the dependencies itself, or
`pip install mss pillow` and run with `python3`):

```
uv run skills/screenshots-to-notes/capture.py [--screen N] [--interval-sec 1] [--min-changed-pct 2] [--screens-dir <path>] [--idle-stop-min 59] [--identify]
```

Windows without Python, same options:

```
powershell -ExecutionPolicy Bypass -File skills\screenshots-to-notes\capture.ps1 [-Screen N] [-IntervalSec 1] [-MinChangedPct 2] [-ScreensDir <path>] [-IdleStopMin 59] [-Identify]
```

macOS: allow Screen Recording for your terminal (System Settings -> Privacy & Security), otherwise
only the wallpaper is captured. Linux: works under X11; under Wayland it does not (log in with an
X11 session).

Stop it with Ctrl+C after the lecture. Then, in Claude Code (also builds notes from any folder of screenshots):

```
/stn [folder] [out=<path>] [format=md|docx|txt] [img|img=<px>|noimg] [explain] [language]
```

| Argument | Meaning | Default |
| --- | --- | --- |
| folder | screenshots folder, or a folder of them (its newest subfolder is taken) | newest folder in `<Desktop>/lecture_screenshots` (created if missing) |
| `out=<path>` | folder for the notes | `<Desktop>/generated_notes` |
| `format=md` / `docx` / `txt` | notes file; .docx and .txt are converted from the .md (kept for regen); .txt has no slides | `md` |
| `img` / `img=<px>` / `noimg` | embed the slides at this width, or not | `img=600` |
| `explain` | add Claude's explanations beyond the slides, marked as additions | slides only |
| language code | language of the notes; English terms are kept | `ru` |

Screenshots go to `<ScreensDir>/<date_time>/`, renamed to `<date_time>_<topic>` when the notes
are written. Each lecture's notes get one folder, `<out>/<date>_<topic>/`, with
`<date>_<topic>.md` first and the slides after it.

## Tokens and cost

When stn has written the notes, it adds one line: how many tokens the whole run took (`start`
through `stop` and the notes, or one `regen`) and what that costs at Anthropic API list prices (on a Claude subscription this is the API equivalent, not a bill). Counted from
the Claude Code session log by `usage.py`.

## Personal preferences

Write your own wishes into `~/.stn/preferences.md` (Windows: `%USERPROFILE%\.stn\preferences.md`),
in free text, e.g.:

```
Default language: en. Always docx.
Use tables for comparisons. Explain terms for a beginner.
```

stn reads it on every run; flags and `regen` wishes win over it. `regen` can add wishes to it for
you ("Remember for all").

Known limitations: [`limitations.md`](skills/screenshots-to-notes/limitations.md).

## License

MIT
