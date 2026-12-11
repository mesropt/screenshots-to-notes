# Known limitations of the capture scripts

Found with `capture.ps1`; `capture.py` uses the same algorithm, so the same applies to it.

Found on a test run with a YouTube lecture (2026-12-11, 19 frames, with deliberate interference).

## Handled

| What happened | Effect | Handling |
| --- | --- | --- |
| Win+Shift+S dims the screen | dimmed duplicate frame | script: saves only a frame that stayed the same for one more capture; a selection held longer than `-IntervalSec` is still saved, the skill skips it |
| Player controls, "Press Esc to exit full screen" banner | duplicate of the same slide | script: same as above |
| Leaving full screen, YouTube page with recommendations, another window over the slide | 6 extra frames of one slide | skill: reads each slide from its cleanest frame, never takes text from other windows |
| Ad or end screen after the lecture | non-lecture frames at the end | skill: skips non-lecture frames; user: stop with Ctrl+C, turn off autoplay |
| Speaker webcam inset | none at `-MinChangedPct 3` (about 3 minutes on one slide gave no extra frame); not tested at the current default 2 | if it saves too often, raise `-MinChangedPct` |
| A slide that builds up item by item | each added bullet changed only 3.2-5% of the screen (measured on a real lecture), so at the old default 3 a short line could be missed; a larger comparison thumbnail did not help (the share of the screen stays the same) | default lowered to 2; the extra frames are filtered on the thumbnail sheets |

## Not fixable in the script

- **Small text is blurry.** The slide fills only part of the video, and the video itself is
  compressed: titles and bullets are readable, small labels in diagrams often are not. The skill
  marks them `[неразборчиво]`. Mitigation: set the YouTube quality to the highest by hand (not Auto),
  watch full screen, and take a manual screenshot of a dense slide with the slide zoomed.
- **Whatever is on the monitor is captured.** The script cannot tell the lecture from anything else
  on that monitor; keep it free of other windows while capturing.
- **Slides shown for less than two captures are missed** (under about 2 s at the default
  `-IntervalSec 1`). The flip side: an overlay that stays more than about 2 s (player controls,
  a selection) is saved too; the skill skips such frames.
- **Skipped parts of the video are not captured.** Rewinding or jumping ahead leaves gaps or
  out-of-order frames; the notes follow the frame order.
- **Speech is not captured.** The notes contain only what is on the slides; with `explain` the
  additions are the agent's own, not the speaker's words.
