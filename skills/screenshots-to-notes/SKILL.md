---
name: screenshots-to-notes
description: Turn a folder of lecture screenshots into textbook-style notes (конспект: Markdown, Word or text) with the slides, saved to generated_notes on the Desktop; can also record the screen and regenerate notes. Use when the user asks for a конспект / lecture notes / summary from screenshots or slides, or runs /screenshots-to-notes [start|stop|regen] [folder] [out=<path>] [format=md|docx|txt] [img|img=<px>|noimg] [explain] [language].
---

# Screenshots to notes

- `/screenshots-to-notes start [flags]`: start recording the screen (asks for the settings when no
  flags are given). `/screenshots-to-notes stop [folder]`: stop it and build the notes. Read
  `start.md` for both.
- `/screenshots-to-notes [folder] [flags]`: build the notes from screenshots already taken.
- `/screenshots-to-notes regen [notes.md] [flags]`: build the notes again, see "Regenerate" below.

Flags in any order, all optional. A token that looks like a path is the folder; every other token
is a flag. If the screenshots folder has `stn-settings.json` (written by `start`), its values are
the defaults; flags given now win.

Once the notes' language is known (chosen at `start`, a flag, or the `stn:` line), talk to the user
in that language: questions, progress, answers.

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
ask the user for the folder. Use the shell of the OS for listing and copying files.

## Steps

1. Under WSL convert Windows paths with `wslpath -u`. List the images (`png`, `jpg`, `jpeg`, `webp`) sorted by
   file name (the capture script and Windows screenshots use time-ordered names); fall back to
   modification time if names are not time-ordered.
   **User's own images:** if the folder has capture-script frames (`NNNN_HHMMSS.png`), every other
   image in it was added by the user. Always include each one: never skip it as a duplicate or
   non-lecture frame, use what it shows in the text, and place it where its topic fits (if unclear,
   by its modification time among the frames).
2. Read the images in batches of about 10. Skip near-duplicates (same slide with a cursor or a
   small webcam change). Note slides that only add a bullet to the previous one: keep the fullest one.
   Skip frames that are not the lecture: ads, the desktop or taskbar alone, other windows, the
   YouTube page or end screen with recommendations, a dimmed screen. Never take text from them.
   When one slide appears in several frames, read it from the cleanest one (no overlay, largest).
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
   (create; if it exists, except in `regen`, add `-2`, `-3` to `<name>`): the notes `<name>.md`
   (starts with a digit, so it sorts before the slides) and the slides.
4. Copy the frame chosen for each real slide (one per slide, the cleanest; no duplicates or
   non-lecture frames) and each user's image into the lecture folder, numbered in the order they
   appear in the notes: `slide_01.png`, `slide_02.png`, ... (three digits if there are more than
   99; keep the source extension). Copy, never move or rename the source screenshots.
5. Write the notes as `<name>.md` whatever the format (it is also the source for `regen`). The
   first line is `<!-- stn: source=<screenshots folder>; frames=<first>-<last>; flags=<all flags used> -->`
   (`frames`: the capture frame numbers of this lecture, so `regen` rebuilds only it).
   After each batch append to the file, so a long lecture never has to stay in context at once.
   With `format=docx` / `txt`, convert it (from this skill's directory):
   `uv run convert.py <name>.md docx|txt`, or without `uv`: `pip install pypandoc_binary` and
   `python3 convert.py ...`. It writes `<name>.docx` / `<name>.txt` next to the `.md`.
6. If the screenshots folder is a capture session named only by time (`YYYY-MM-DD_HHMM`), rename
   it to `<YYYY-MM-DD_HHMM>_<topic-slug>` (keep the time: several lectures a day; with several
   lectures, the first one's slug plus `_and-more`) and use the new path in the `stn:` lines. Delete `stn-settings.json` from it: the `stn:` line now keeps the flags.
7. Answer with the lecture folder path, the notes file path, the flags used and one line: number of
   screenshots, number of slides, number of user's images, number skipped (per lecture if several).

## Regenerate

`regen [notes.md | lecture folder] [flags]`: the notes file is the given one, else the newest
lecture folder in `out`. Take the source folder, frame range and flags from its first-line `stn:`
comment (only those frames, plus user's images that fit this lecture);
flags given now win. Delete the `.md` and the `slide_*` files in that lecture folder, then run the
steps above into the same folder and file name (also delete the old `.docx` / `.txt`).
New images the user put into the source folder are picked up by step 1.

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
