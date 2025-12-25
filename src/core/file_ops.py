# src/core/file_ops.py

import os
from pathlib import Path

def move_with_rename(src, dest_folder):
    dest_folder = Path(dest_folder)
    dest_folder.mkdir(parents=True, exist_ok=True)

    base = Path(src).name
    name, ext = os.path.splitext(base)

    new_path = dest_folder / base
    counter = 1

    while new_path.exists():
        new_path = dest_folder / f"{name}_{counter}{ext}"
        counter += 1

    os.rename(src, new_path)
    return str(new_path)
