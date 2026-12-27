---
name: screenshots-to-notes
description: Turn a folder of lecture screenshots into textbook-style notes (конспект: Markdown, Word or text) with the slides, saved to generated_notes on the Desktop; can also record the screen and regenerate notes. Use when the user asks for a конспект / lecture notes / summary from screenshots or slides, or runs /screenshots-to-notes [start|stop|regen] [folder] [out=<path>] [format=md|docx|txt] [img|img=<px>|noimg] [explain] [language].
---

# Screenshots to notes

- `/screenshots-to-notes start [flags]`: start recording the screen (asks for the settings when no
  flags are given). `/screenshots-to-notes stop [folder]`: stop it and build the notes. Read
  `start.md` for both.
- `/screenshots-to-notes [folder] [flags]`: build the notes from screenshots already taken.
- `/screenshots-to-notes regen [notes.md] [flags]`: build a new version of the notes (v2, v3, ...; the old one stays), asking what to change and which model writes it;
  see "Regenerate" below.

Flags in any order, all optional. A token that looks like a path is the folder; every other token
is a flag. If the screenshots folder has `stn-settings.json` (written by `start`), its values are
the defaults; flags given now win.

Once the notes' language is known (chosen at `start`, a flag, or the `stn:` line), talk to the user
in that language: questions, progress, answers.

**Tokens and cost.** Counted for one whole stn run and shown once, in the answer of step 7:
`start` through `stop` (or the automatic stop) and the notes; or a build from a folder; or one
`regen`. Mark the beginning with `uv run usage.py --mark` (from this skill's directory; without
`uv`: `python3 usage.py`): `start` marks first thing and keeps the printed JSON as `"usage"` in
`stn-settings.json`; a build from a folder or `regen` marks right before step 1. At step 7 run
`uv run usage.py --since <since> --also <transcript>` (both from the mark; `--also` covers
`start` in another conversation) and add its line: tokens and the price at API list prices (on a
subscription it is the API equivalent, not a bill). It reads
the newest Claude Code session log, so another session running at the same time can mix in.

**Personal preferences.** Each user can keep `~/.stn/preferences.md` (Windows
`%USERPROFILE%\.stn\preferences.md`): free text, e.g. "default language en", "always docx",
"use tables for comparisons", "explain terms for a beginner". Read it at the start of every
command if it exists. It overrides the defaults of this skill and the Format section; flags and
`regen` wishes given now override it. It never overrides the rules on not guessing text and on
marking additions.

| Argument | Meaning | Default |
| --- | --- | --- |
| folder | screenshots folder (Windows, WSL or POSIX path); if it has no images itself, its newest subfolder is taken (so the screens dir of the capture script works too) | newest subfolder of `<Desktop>/lecture_screenshots` |
| `out=<path>` | folder for the notes | `<Desktop>/generated_notes` |
| `format=md` / `docx` / `txt` | file of the notes: Markdown, Word (both with slides) or plain text (no slides) | `md` |
| `img` / `img=<px>` / `noimg` | embed the slides at this width in pixels, or not (the slide files are copied either way) | `img=600` |
| `explain` | also add your own explanations, examples and context, each marked as an addition | only what is on the screenshots |
| language code (`ru`, `en`, `hy`, ...) | language of the notes | `ru` |

An unknown flag: stop and say which flags exist.

`<Desktop>` is needed only for a default: the user's Desktop as the OS reports it: Windows
`[Environment]::GetFolderPath('Desktop')`; WSL the same via `powershell.exe -NoProfile -Command`
and `wslpath -u`; macOS `~/Desktop`; Linux `xdg-user-dir DESKTOP`, else `~/Desktop`. If that fails,
ask the user for the folder. If the default `<Desktop>/lecture_screenshots` does not exist, create it
and stop: say its path and that the user can put screenshots there or run `start`. Use the shell
of the OS for listing and copying files.

## Steps

1. Under WSL convert Windows paths with `wslpath -u`. List the images (`png`, `jpg`, `jpeg`, `webp`) sorted by
   file name (the capture script and Windows screenshots use time-ordered names); fall back to
   modification time if names are not time-ordered.
   **User's own images:** if the folder has capture-script frames (`NNNN_HHMMSS.png`), every other
   image in it was added by the user. Always include each one: never skip it as a duplicate or
   non-lecture frame, use what it shows in the text, and place it where its topic fits (if unclear,
   by its modification time among the frames).
   **Pick the slides first (cheap pass).** Run (from this skill's directory)
   `uv run sheets.py <screenshots folder>` (without `uv`: `pip install pillow`, `python3 sheets.py ...`).
   It writes contact sheets of 20 labelled thumbnails each to a temporary folder and prints each
   sheet's path with its file names. Read the sheets, not the frames, and choose: one frame per
   distinct slide (the cleanest: no player controls or dimming), every user's image;
   **slides that build up step by step** (items appear one by one): take the last state if it
   contains everything the earlier ones showed; if an earlier state shows something the last one
   lacks (an item replaced or removed, a highlight that moves, a step of a process diagram), keep
   those frames too, and in the notes describe the steps in order; drop frames that are not the
   lecture (ads, the desktop or taskbar alone, other windows, the YouTube page or end screen with
   recommendations, a dimmed screen). Note lecture boundaries (below). When a thumbnail is
   unclear, keep the frame for step 2. Delete the temporary folder afterwards.
   **Long lectures:** the part limit `L` counts the chosen frames: your context window in tokens
   × 0.8 / 1600 (a screen image costs about 1600 tokens), rounded down to tens: 100 for a 200k
   window, 500 for 1M; 100 if you do not know your window; a limit in the preferences file wins.
   Up to `L` × 1.2 chosen frames: one part (do not cut off a few extra). More: split into
   `ceil(chosen / L)` parts of equal size, in order (move a cut to a visible section change
   within ~10 frames), and write each part as separate notes,
   "<topic>: part N" in the notes' language, `<name>_part-N`, so the context never holds too many
   images. If the Agent tool is available, run each part in its own subagent (give it this
   skill's path, the part's chosen files and the flags), so each part starts with a fresh context.
2. Read only the chosen frames at full size, in batches of about 10. If a full-size frame turns
   out to be a duplicate or not the lecture after all, skip it. Never take text from frames that
   are not the lecture. When one slide appears in several frames, read it from the cleanest one.
   A slide shown again later (the lecturer goes back, a recap at the end) is the same slide: one
   place in the notes, where it first appeared; if the later frame has something new on it
   (annotations, an extra bullet), add that there and take the fuller frame.
   The known capture problems are in `limitations.md`; read it when frames look wrong.
   **Several lectures in one folder** (recording went on into the next lecture): a new title slide,
   a different course, speaker or topic, or a break screen between talks marks a new lecture.
   Write separate notes for each lecture (steps 3-5 per lecture), never one mixed file. Unsure
   whether it is a new lecture or a new part of the same one: keep one file and say so in step 7.
3. `<name>` = `<YYYY-MM-DD>_<topic-slug>` (date of the oldest screenshot, slug from the lecture
   topic in English, lower-case, hyphens). Everything goes into one lecture folder `<out>/<name>/`
   (create; if it exists, add `-2`, `-3` to `<name>`; `regen` uses `_vN` instead): the notes `<name>.md`
   (starts with a digit, so it sorts before the slides) and the slides.
4. Copy the frame used for each real slide (one per slide) and each user's image into the lecture folder, numbered in the order they
   appear in the notes: `slide_01.png`, `slide_02.png`, ... (three digits if there are more than
   99; keep the source extension). Copy, never rename the source screenshots; move them only to
   split a session in step 6.
5. Write the notes as `<name>.md` whatever the format (it is also the source for `regen`). The
   first line is `<!-- stn: source=<screenshots folder of this lecture>; flags=<all flags used>; wishes=<regen wishes, if any> -->`.
   After each batch append to the file, so a long lecture never has to stay in context at once.
   With `format=docx` / `txt`, convert it (from this skill's directory):
   `uv run convert.py <name>.md docx|txt`, or without `uv`: `pip install pypandoc_binary` and
   `python3 convert.py ...`. It writes `<name>.docx` / `<name>.txt` next to the `.md`.
6. If the screenshots folder is a capture session named only by time (`YYYY-MM-DD_HHMM`), give
   each lecture its own screenshots folder `<YYYY-MM-DD_HHMM>_<topic-slug>` next to it (keep the
   time: several lectures a day): one lecture: rename the session folder; several: create one
   folder per lecture, the time taken from its first frame's name (`NNNN_HHMMSS`), move that
   lecture's frames and user's images into it (names unchanged), then remove the emptied session
   folder. Parts of a long lecture get their own folders the same way, with `_part-N` added. Do this before writing the `stn:` lines, or fix their `source` after. Delete
   `stn-settings.json`: the `stn:` lines now keep the flags.
7. Answer with the lecture folder path, the notes file path, the flags used and one line: number of
   screenshots, number of slides, number of user's images, number skipped (per lecture if several).

## Regenerate

`regen [notes.md | lecture folder] [flags]`: the notes file is the given one, else the newest
lecture folder in `out` (the newest version of it). Take the source folder, flags and wishes from its first-line `stn:`
comment; flags given now win.

Then ask with AskUserQuestion, in the notes' language, what to change: "Rebuild as is" /
"Shorter, main ideas only" / "More detailed, with examples" / the previous wishes if there are
any ("Keep: <wishes>"); the user's own wishes via free text (e.g. "more on topic X", "tables
instead of lists", "simpler words"). In the same call ask "Remember these wishes for all future
notes?" (Only for this lecture / Remember for all): with "Remember for all", append them to the
preferences file (create it if missing) and say its path. Follow the wishes as long as they do not break the rules
in Format (e.g. a wish never makes guessed text allowed); keep them in the `stn:` line.
Also in the same call, the model that writes the new version: "Current model (<its name>)" /
the other ones of Opus, Sonnet, Haiku (one line each on what to expect: Opus most careful,
Sonnet faster and cheaper, Haiku cheapest, may miss details); Fable via free text. With a model
other than the current one, run the steps in a subagent (Agent tool, its `model` set to
`opus` / `sonnet` / `haiku` / `fable`; give it this skill's path, the source folder, the flags,
the wishes and the target folder); without the Agent tool say only the current model is
possible. Write the model into the `stn:` line (`model=<id>`).

Never delete or overwrite an earlier version. The new version is a new lecture folder next to
it: `<base name>_v2`, `_v3`, ... (`<base name>` = the folder name without a `_vN` suffix; take the
next free number), with `<base name>_vN.md` and its own slides inside, by the steps above. New
images the user put into the source folder are picked up by step 1.

## Format

- Everything in the notes is in the notes' language: headings, alt text, markers. With `explain`,
  start every addition with `*(addition)*` in that language (`ru`: `*(дополнение)*`, `en`:
  `*(addition)*`, `hy`: `*(լրացում)*`).
- Write it like a textbook chapter, not a copy of the slides: connected prose in the notes' language
  that explains each idea, how it follows from the previous one and why it matters, with lists and
  tables only where they help. Slide bullets become sentences and paragraphs.
- Keep English technical terms, names, code and formulas as they are; at a term's first mention
  add a short explanation in the notes' language in parentheses (not needed when the notes are in English).
- Without `explain` the prose may connect and explain what is on the slides, but every fact must
  come from them (and from the user's images).
- `# <Lecture topic>`, then a short list of the main ideas (3-7 points), then sections `##` / `###`
  following the lecture's structure, not one section per slide.
- With `img`: embed each slide where the text about it starts, as HTML so the width applies, with
  the slide title as alt text: `<img src="slide_03.png" alt="<slide title>" width="600">`.
- Formulas in LaTeX (`$...$`, `$$...$$`), code in fenced blocks with the language, tables as
  Markdown tables. Diagrams on slides: describe them in words or as a small table/list.
- Text you cannot read with confidence: write `[unreadable]` in the notes' language (`ru`:
  `[неразборчиво]`), never guess.
- No screenshot file names or "slide N" references in the prose.
