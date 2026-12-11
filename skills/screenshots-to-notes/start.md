# `start` and `stop`: recording a lecture

Capture script, run from this skill's directory: Windows
`powershell -ExecutionPolicy Bypass -File capture.ps1 [options]`; macOS / Linux
`uv run capture.py [options]`, or `python3 capture.py ...` if there is no `uv` (needs
`pip install mss pillow`). Options below are written for `capture.ps1`; for `capture.py` they are
`--screens-dir`, `--screen`, `--identify`.

## `start [flags]`

Flags: everything from the notes table in `SKILL.md` (except the folder) plus:

| Flag | Meaning | Default |
| --- | --- | --- |
| `screens=<path>` | folder for the screenshot sessions | `<Desktop>/lecture_screenshots` |
| `screen=N` | monitor number, from 1 | primary |

1. **No flags given:** ask with AskUserQuestion, in one call:
   - paths: default (`<Desktop>/lecture_screenshots`, `<Desktop>/generated_notes`) or custom (the
     user types them via "Other");
   - slides in the notes and their width: no images / small, 400 px / medium, 600 px
     (Recommended: slide text stays readable and the notes do not turn into a gallery) / large, 900 px;
   - language of the notes: `ru`, `en` or other;
   - additions: only what is on the slides, or with Claude's own explanations (`explain`).
   **Flags given:** ask nothing, use defaults for the rest, go to step 3.
2. **Monitor.** Start the script with `-Identify` via Bash `run_in_background`: it prints the
   monitors (`-Screen N: WxH at x=.., y=..`) and shows a big number on each for 60 s. If there is
   one monitor, skip this step. Otherwise ask which one to record, listing **every** monitor as
   "N: WxH, <position relative to the primary, from the coordinates: e.g. above left, to the right>",
   and say the numbers are shown on the screens now. With up to 4 monitors use AskUserQuestion,
   one option per monitor, primary first; with more, ask in plain text (AskUserQuestion allows only
   4 options). Stop the identify task after the answer.
3. Start the capture script with Bash `run_in_background`: `-ScreensDir <screens> [-Screen N]`.
   It first shows "stn records this screen" on the chosen monitor for 3 s, then records.
4. Wait until the script prints `Saving to <session folder>`, then write
   `<session folder>/stn-settings.json`: `{"out": "<path>", "img": 600, "explain": false, "lang": "ru"}`
   (`"img": 0` for no images).
5. Answer in a few lines: the session folder; "Stop with `/stn stop`; keep this Claude Code session
   open while recording"; "you can drop your own images into the session folder, they go into the
   notes". On macOS mention Screen Recording permission for the terminal if the first frame is
   only the wallpaper.

## `stop [folder]`

1. Session folder: `folder` if given (or its newest subfolder), else the folder of the `start` in
   this conversation, else the newest subfolder of `<Desktop>/lecture_screenshots`.
2. Create an empty file `stop` in it; the script sees it within one interval, deletes it and exits.
   Wait for the background task to end (if it is from this conversation).
3. Build the notes from that folder as in `SKILL.md` steps, taking the flags from `stn-settings.json`.
4. Mention `/stn regen` for rebuilding the notes with other flags or after adding images.
