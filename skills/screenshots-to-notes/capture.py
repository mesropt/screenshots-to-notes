# /// script
# requires-python = ">=3.9"
# dependencies = ["mss>=10.2", "pillow"]
# ///
"""Cross-platform (Windows, macOS, Linux X11) version of capture.ps1.

Captures one monitor every few seconds and saves a PNG only when the picture has changed (a new
slide) and then stayed the same for one more capture. Stop with Ctrl+C.

    uv run capture.py [--interval-sec 3] [--min-changed-pct 3] [--screen N] [--screens-dir PATH]
    # or: pip install mss pillow && python3 capture.py ...

Screenshots go to <screens-dir>/<date_time>/; --screens-dir defaults to lecture_screenshots on the Desktop.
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
    parser.add_argument("--interval-sec", type=float, default=3)
    parser.add_argument("--min-changed-pct", type=float, default=3)
    parser.add_argument("--screen", type=int, default=-1, help="monitor number; default: the first (usually primary)")
    parser.add_argument("--screens-dir", type=Path, default=resolve_desktop_path() / "lecture_screenshots")
    return parser.parse_args()


def compute_changed_pct(a: bytes, b: bytes) -> float:
    changed = sum(1 for x, y in zip(a, b) if abs(x - y) > PIXEL_THRESHOLD)
    return 100.0 * changed / len(a)


def main() -> None:
    args = parse_args()
    out_dir = args.screens_dir / datetime.now().strftime("%Y-%m-%d_%H%M")
    out_dir.mkdir(parents=True, exist_ok=True)
    with mss.MSS() as sct:
        # sct.monitors[0] is all monitors combined; [1] is usually the primary one.
        for i, m in enumerate(sct.monitors[1:]):
            default = " (default)" if i == 0 else ""
            print(f"  --screen {i}: {m['width']}x{m['height']} at x={m['left']}, y={m['top']}{default}")
        monitor = sct.monitors[args.screen + 1 if args.screen >= 0 else 1]
        stop_file = out_dir / "stop"
        print(f"Saving to {out_dir} every {args.interval_sec} s when >= {args.min_changed_pct}% "
              "of the screen changed. Ctrl+C or a file named 'stop' in that folder stops it.", flush=True)
        last_saved = previous = None
        count = 0
        try:
            while not stop_file.exists():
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
                    print(f"saved {path}", flush=True)
                time.sleep(args.interval_sec)
        except KeyboardInterrupt:
            pass
        stop_file.unlink(missing_ok=True)
        print(f"Stopped, {count} screenshots in {out_dir}")


if __name__ == "__main__":
    main()
