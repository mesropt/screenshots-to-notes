# /// script
# requires-python = ">=3.9"
# dependencies = ["mss>=10.2", "pillow"]
# ///
"""Cross-platform (Windows, macOS, Linux X11) version of capture.ps1.

Captures one monitor every few seconds and saves a PNG only when the picture has changed (a new
slide) and then stayed the same for one more capture. Stop with Ctrl+C or by creating a file
named 'stop' in the session folder.

    uv run capture.py [--interval-sec 1] [--min-changed-pct 2] [--screen N] [--screens-dir PATH] [--idle-stop-min 59]
    uv run capture.py --identify   # monitor numbers, 10 s on / 1 s off, up to 5 min
    # or: pip install mss pillow && python3 capture.py ...

Monitors are numbered from 1 (printed at start). Screenshots go to <screens-dir>/<date_time>/;
--screens-dir defaults to lecture_screenshots on the Desktop.
"""
import argparse
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import mss
from PIL import Image

THUMB_SIZE = (64, 36)
PIXEL_THRESHOLD = 25


def resolve_desktop_path() -> Path:
    if sys.platform.startswith("linux"):
        try:
            result = subprocess.run(["xdg-user-dir", "DESKTOP"], capture_output=True, text=True)
        except FileNotFoundError:
            pass
        else:
            if result.returncode == 0 and result.stdout.strip():
                return Path(result.stdout.strip())
    return Path.home() / "Desktop"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Save a screenshot per lecture slide.")
    parser.add_argument("--interval-sec", type=float, default=1)
    parser.add_argument("--min-changed-pct", type=float, default=2)
    parser.add_argument("--screen", type=int, default=0, help="monitor number from 1, left to right; default: primary")
    parser.add_argument("--screens-dir", type=Path, default=resolve_desktop_path() / "lecture_screenshots")
    parser.add_argument("--idle-stop-min", type=float, default=59,
                        help="stop when no new slide for this many minutes; 0 = never")
    parser.add_argument("--identify", action="store_true", help="show monitor numbers, 10 s on / 1 s off, up to 5 min")
    return parser.parse_args()


def show_screen_labels(labels: list, seconds: float) -> None:
    """Show each (monitor, text) label in the top left corner of its monitor."""
    try:
        import tkinter as tk
    except ImportError:
        print("tkinter is not installed: no on-screen labels", flush=True)
        return
    root = tk.Tk()
    root.withdraw()
    for monitor, text in labels:
        window = tk.Toplevel(root)
        window.overrideredirect(True)
        window.attributes("-topmost", True)
        window.attributes("-alpha", 0.8)
        tk.Label(window, text=text, fg="white", bg="black", font=("Helvetica", 28, "bold"),
                 padx=20, pady=10).pack()
        window.geometry(f"+{monitor['left'] + 40}+{monitor['top'] + 40}")
    root.after(int(seconds * 1000), root.destroy)
    root.mainloop()


def compute_changed_pct(a: bytes, b: bytes) -> float:
    changed = sum(1 for x, y in zip(a, b) if abs(x - y) > PIXEL_THRESHOLD)
    return 100.0 * changed / len(a)


def main() -> None:
    args = parse_args()
    with mss.MSS() as sct:
        # sct.monitors[0] is all monitors combined. Numbered by position (left to right, then top to
        # bottom), so the numbers survive reboots as long as the display layout stays the same.
        monitors = sorted(sct.monitors[1:], key=lambda m: (m["left"], m["top"]))
        for i, m in enumerate(monitors, start=1):
            primary = " (primary)" if m["left"] == 0 and m["top"] == 0 else ""
            print(f"  --screen {i}: {m['width']}x{m['height']} at x={m['left']}, y={m['top']}{primary}", flush=True)
        if args.identify:
            # Number in the top left corner of every monitor: 10 s on, 1 s off, for at most 5 minutes.
            labels = [(m, str(i)) for i, m in enumerate(monitors, start=1)]
            deadline = time.monotonic() + 300
            while time.monotonic() < deadline:
                show_screen_labels(labels, 10)
                time.sleep(1)
            print("identify timed out")
            return
        if args.screen >= 1:
            monitor = monitors[args.screen - 1]
        else:
            # The primary monitor has its top left corner at the origin.
            monitor = next((m for m in monitors if m["left"] == 0 and m["top"] == 0), monitors[0])
        show_screen_labels([(monitor, "stn records this screen")], 3)

        out_dir = args.screens_dir / datetime.now().strftime("%Y-%m-%d_%H%M")
        out_dir.mkdir(parents=True, exist_ok=True)
        stop_file = out_dir / "stop"
        print(f"Saving to {out_dir} every {args.interval_sec} s when >= {args.min_changed_pct}% "
              "of the screen changed. Ctrl+C or a file named 'stop' in that folder stops it.", flush=True)
        last_saved = previous = None
        count = 0
        last_saved_at = time.monotonic()
        try:
            while not stop_file.exists():
                if args.idle_stop_min > 0 and time.monotonic() - last_saved_at >= args.idle_stop_min * 60:
                    print(f"No new slide for {args.idle_stop_min} min: stopping", flush=True)
                    break
                shot = sct.grab(monitor)
                image = Image.frombytes("RGB", shot.size, shot.rgb)
                thumb = image.convert("L").resize(THUMB_SIZE).tobytes()
                is_stable = previous is not None and compute_changed_pct(thumb, previous) < args.min_changed_pct
                is_new = last_saved is None or compute_changed_pct(thumb, last_saved) >= args.min_changed_pct
                previous = thumb
                if is_stable and is_new:
                    count += 1
                    path = out_dir / f"{count:04d}_{datetime.now():%H%M%S}.png"
                    image.save(path)
                    last_saved = thumb
                    last_saved_at = time.monotonic()
                    print(f"saved {path}", flush=True)
                time.sleep(args.interval_sec)
        except KeyboardInterrupt:
            pass
        stop_file.unlink(missing_ok=True)
        print(f"Stopped, {count} screenshots in {out_dir}", flush=True)
        show_screen_labels([(monitor, "stn stopped")], 3)


if __name__ == "__main__":
    main()
