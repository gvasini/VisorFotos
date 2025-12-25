# src/core/utils.py

from pathlib import Path

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tiff"}

def is_image(path):
    return Path(path).suffix.lower() in IMAGE_EXT
