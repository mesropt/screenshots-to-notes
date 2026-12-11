# `start` and `stop`: recording a lecture

Capture script, run from this skill's directory: Windows
`powershell -ExecutionPolicy Bypass -File capture.ps1 [options]`; macOS / Linux
`uv run capture.py [options]`, or `python3 capture.py ...` if there is no `uv` (needs
`pip install mss pillow`). Options below are written for `capture.ps1`; for `capture.py` they are
`--screens-dir`, `--screen`, `--idle-stop-min`, `--identify`.

## `start [flags]`

Flags: everything from the notes table in `SKILL.md` (except the folder) plus:

| Flag | Meaning | Default |
| --- | --- | --- |
| `screens=<path>` | folder for the screenshot sessions | `<Desktop>/lecture_screenshots` |
| `screen=N` | monitor number, from 1, left to right | primary |
| `idle=<min>` | stop by itself when no new slide for this many minutes; `0` = never | `59` |

Steps 1-2 ask only about what the flags do not set (e.g. `/stn start out=D:\notes` still asks
language, monitor, format and content); if the flags set everything, go to step 3.

1. **Monitors first.** Start the script with `-Identify` via Bash
   `run_in_background` and wait for its monitor list (`-Screen N: WxH at x=.., y=..`). It then
   shows each number in the top left corner of its monitor, 10 s on and 1 s off, and exits after
   5 minutes printing `identify timed out`. With one monitor stop it at once: no monitor question.
2. **AskUserQuestion.** The language comes alone in the first call, so that every later question
   is already in the chosen language (questions of one call are shown together and cannot change
   language in between). Then, in the chosen language, the other questions, at most 4 per call:
   one monitor: format, content, folders, auto-stop in one call (2 submits in all); several
   monitors: monitor, format, content, folders, then auto-stop alone (3 submits). Folder dialogs,
   if chosen, open right after the call with the folders question.
   - language of the notes, and of everything stn says afterwards; only the language, nothing
     else in this question, and no option marked Recommended. Options: the language the user
     writes in, English, and the OS display language if it is a third one (Windows
     `(Get-UICulture).Name`, macOS `defaults read -g AppleLanguages`, Linux `$LANG`); others via
     free text.
   - monitor (only with more than one): one option per monitor, primary first, label `N`,
     description "WxH, <position relative to the primary, from the coordinates: e.g. above left,
     to the right>" (mark the primary). At most 4 options: with more monitors show the first 4 and say in the question
     that another number can be typed into the free-text field. Say the numbers are shown in the
     top left corners; stn numbers monitors left to right (then top to bottom), so the numbers stay
     the same after reboots while the display layout is unchanged; they are not those of the OS
     display settings (Windows has no API for those).
   - format and slides: "Markdown, slides 600 px (Recommended: text readable, notes not a
     gallery)" / "Markdown, slides 400 px" / "Word (.docx), slides 600 px" / "Text (.txt), no
     slides"; other combinations (e.g. Markdown 900 px, Markdown without slides) via free text.
   - content: "With explanations (Recommended)": Claude adds its own explanations marked as
     additions (`explain`) / "Only the slides". Do not quote the marker: its wording depends on the
     language chosen.
   - folders, one question: "Default (Recommended)": `<Desktop>/lecture_screenshots` and
     `<Desktop>/generated_notes`, both paths in the description / "Choose in a folder window":
     right after this call (before any other question) open the system folder dialog twice,
     `uv run pick_folder.py "stn: folder for screenshots" "<Desktop>"`, then the same for "stn:
     folder for notes"; each prints the chosen path; on cancel keep that default and say so.
     Without `uv`: `python3 pick_folder.py ...`; on Windows without Python:
     `powershell -STA -NoProfile -Command "Add-Type -A System.Windows.Forms; $d = New-Object System.Windows.Forms.FolderBrowserDialog; $d.Description = '<title>'; if ($d.ShowDialog() -eq 'OK') { $d.SelectedPath }"`.
     Typed paths in the free-text field also work.
   - auto-stop, when no new slide appears: "After 59 minutes (Recommended)" / "Turn on and
     leave: after 2 hours" / "Turn on and leave: after 4 hours" / "Never"; another number of
     minutes via free text (60 and more is the "turn on and leave" mode).

   After the answers: if the identify task has already ended with
   `identify timed out`, do not start; say there was no answer for 5 minutes and stn did not
   start. Otherwise stop the identify task.
3. Start the capture script with Bash `run_in_background`:
   `-ScreensDir <screens> [-Screen N] [-IdleStopMin <idle>]`.
   It first shows "stn records this screen" in the top left corner of the chosen monitor for 3 s,
   then records.
4. Wait until the script prints `Saving to <session folder>`, then write
   `<session folder>/stn-settings.json`:
   `{"out": "<path>", "format": "md", "img": 600, "explain": true, "lang": "ru", "usage": <the JSON of usage.py --mark run at the very beginning of start>}`
   (`"img": 0` for no images). It only carries the settings to `stop` (which may run in another
   conversation) and is deleted when the notes are written.
5. Answer in a few lines, in the notes' language: the session folder and the notes folder; "Stop
   with `/stn stop`; it also stops by itself after <idle> minutes without a new slide; keep this
   Claude Code session open while recording"; "you can drop your own images into the session
   folder, they go into the notes". On macOS mention Screen Recording permission for the terminal
   if the first frame is only the wallpaper.

**Stopped by itself.** When the capture task ends with `No new slide for <N> min: stopping`, tell
the user (stn assumes they left) and build the notes as in `stop` step 3.

## `stop [folder]`

1. Session folder: `folder` if given (or its newest subfolder), else the folder of the `start` in
   this conversation, else the newest subfolder of `<Desktop>/lecture_screenshots`.
2. Create an empty file `stop` in it; the script sees it within one interval, deletes it, shows
   "stn stopped" in the top left corner of the recorded monitor for 3 s and exits.
   Wait for the background task to end (if it is from this conversation).
3. Build the notes from that folder as in `SKILL.md` steps, taking the flags from `stn-settings.json`.
4. Mention `/stn regen` for rebuilding the notes with other flags or after adding images.
