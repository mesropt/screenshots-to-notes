# /// script
# requires-python = ">=3.9"
# dependencies = ["pypandoc_binary"]
# ///
"""Convert the notes from Markdown to Word or plain text; pandoc comes bundled in pypandoc_binary.

    uv run convert.py <notes.md> docx|txt
    # or: pip install pypandoc_binary && python3 convert.py ...

Writes <notes>.docx / <notes>.txt next to the .md. Slides are embedded in .docx, dropped in .txt.
"""
import re
import sys
from pathlib import Path

import pypandoc

PANDOC_FORMATS = {"docx": "docx", "txt": "plain"}
IMG_TAG = re.compile(r'<img src="([^"]+)" alt="([^"]*)" width="(\d+)">')


def convert_img_tags_to_pandoc(markdown: str) -> str:
    # pandoc drops raw HTML <img> when writing docx; its own syntax keeps the image and its width.
    return IMG_TAG.sub(r"![\2](\1){width=\3px}", markdown)


def main() -> None:
    source, target_format = Path(sys.argv[1]).resolve(), sys.argv[2]
    markdown = convert_img_tags_to_pandoc(source.read_text(encoding="utf-8"))
    output = source.with_suffix(f".{target_format}")
    pypandoc.convert_text(markdown, PANDOC_FORMATS[target_format], format="markdown",
                          outputfile=str(output), extra_args=[f"--resource-path={source.parent}"])
    print(output)


if __name__ == "__main__":
    main()
