# /// script
# requires-python = ">=3.9"
# dependencies = ["pillow>=10.1"]
# ///
"""Build contact sheets: the folder's images as labelled thumbnails, 20 per sheet, so that the
agent can pick the real slides cheaply before reading only those at full size.

    uv run sheets.py <screenshots folder>
    # or: pip install pillow && python3 sheets.py ...

Sheets are written to a new temporary folder (never into the screenshots folder); each sheet's
path is printed with the file names it shows, in order.
"""
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
COLUMNS, ROWS = 5, 4
THUMB_W, THUMB_H = 320, 180
LABEL_H = 28


def build_sheet_from_images(paths: list, font) -> Image.Image:
    sheet = Image.new("RGB", (COLUMNS * THUMB_W, ROWS * (THUMB_H + LABEL_H)), "white")
    draw = ImageDraw.Draw(sheet)
    for i, path in enumerate(paths):
        x, y = (i % COLUMNS) * THUMB_W, (i // COLUMNS) * (THUMB_H + LABEL_H)
        with Image.open(path) as image:
            thumb = image.convert("RGB")
            thumb.thumbnail((THUMB_W - 4, THUMB_H - 4))
        sheet.paste(thumb, (x + (THUMB_W - thumb.width) // 2, y + LABEL_H + (THUMB_H - thumb.height) // 2))
        draw.text((x + 6, y + 2), path.stem[:24], fill="black", font=font)
        draw.rectangle((x, y, x + THUMB_W - 1, y + THUMB_H + LABEL_H - 1), outline="gray")
    return sheet


def main() -> None:
    folder = Path(sys.argv[1])
    paths = sorted(p for p in folder.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES)
    out_dir = Path(tempfile.mkdtemp(prefix="stn-sheets-"))
    font = ImageFont.load_default(size=20)
    per_sheet = COLUMNS * ROWS
    for n, start in enumerate(range(0, len(paths), per_sheet), start=1):
        chunk = paths[start:start + per_sheet]
        sheet_path = out_dir / f"sheet_{n:02d}.png"
        build_sheet_from_images(chunk, font).save(sheet_path)
        print(f"{sheet_path}: {', '.join(p.name for p in chunk)}")


if __name__ == "__main__":
    main()
