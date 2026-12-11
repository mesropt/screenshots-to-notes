# `start` and `stop`: recording a lecture

## `start [flags]`

Flags: everything from the notes table in `SKILL.md` (except the folder) plus:

| Flag | Meaning | Default |
| --- | --- | --- |
| `screens=<path>` | folder for the screenshot sessions | `<Desktop>/lecture_screenshots` |
| `screen=N` | monitor number (as listed in step 1) | primary |

1. List the monitors with their numbers, as the capture script numbers them: Windows
   `powershell -NoProfile -Command "Add-Type -A System.Windows.Forms; $i=0; [System.Windows.Forms.Screen]::AllScreens | % { '{0}: {1}x{2} at {3},{4} primary={5}' -f $i++, $_.Bounds.Width, $_.Bounds.Height, $_.Bounds.X, $_.Bounds.Y, $_.Primary }"`;
   macOS / Linux `uv run --with mss python -c "import mss; [print(i, m) for i, m in enumerate(mss.MSS().monitors[1:])]"`
   (`0` is the default).
2. **No flags given:** ask with AskUserQuestion, in one call:
   - paths: default (`<Desktop>/lecture_screenshots`, `<Desktop>/generated_notes`) or custom (the
     user types them via "Other");
   - slides in the notes: `img` or `noimg`;
   - language of the notes: `ru`, `en` or other;
   - `ext`: only what is on the slides, or with your own additions.

   Then, only if there is more than one monitor, ask which one to record, each option naming its
   number, resolution and position (e.g. "1: 2560x1600, right of the main"), the primary first.
   **Flags given:** ask nothing, use defaults for the rest.
3. Start the capture script with Bash `run_in_background` (from this skill's directory): Windows
   `powershell -ExecutionPolicy Bypass -File capture.ps1 -ScreensDir <screens> [-Screen N]`; macOS /
   Linux `uv run capture.py --screens-dir <screens> [--screen N]`, or `python3 capture.py ...` if
   there is no `uv` (needs `pip install mss pillow`).
4. Wait until the script prints `Saving to <session folder>`, then write
   `<session folder>/stn-settings.json`: `{"out": "<path>", "img": true, "ext": false, "lang": "ru"}`.
5. Answer in two lines: the session folder and "Stop with `/stn stop`; keep this Claude Code
   session open while recording". On macOS mention Screen Recording permission for the terminal if
   the first frame is only the wallpaper.

## `stop [folder]`

1. Session folder: `folder` if given (or its newest subfolder), else the folder of the `start` in
   this conversation, else the newest subfolder of `<Desktop>/lecture_screenshots`.
2. Create an empty file `stop` in it; the script sees it within one interval, deletes it and exits.
   Wait for the background task to end (if it is from this conversation).
3. Build the notes from that folder as in `SKILL.md` steps, taking the flags from `stn-settings.json`.
