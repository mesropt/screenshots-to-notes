# /// script
# requires-python = ">=3.9"
# ///
"""Open the system folder dialog (Explorer / Finder / GTK) and print the chosen folder.

    uv run pick_folder.py "<dialog title>" [<start folder>]
    # or: python3 pick_folder.py ...

Prints nothing and exits with code 1 when the user cancels.
"""
import sys
import tkinter as tk
from tkinter import filedialog


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)  # otherwise the dialog may open behind the terminal
    initial = sys.argv[2] if len(sys.argv) > 2 else None
    folder = filedialog.askdirectory(title=sys.argv[1], initialdir=initial, mustexist=False, parent=root)
    root.destroy()
    if not folder:
        sys.exit(1)
    print(folder)


if __name__ == "__main__":
    main()
