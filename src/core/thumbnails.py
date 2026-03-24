# src/core/thumbnails.py

import os
from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtGui import QImage


class ThumbnailWorker(QThread):
    thumbnail_ready = Signal(str, QImage)

    def __init__(self, files, size=200):
        super().__init__()
        self.files = files
        self.size = size
        self.cancelled = False
        self.paused = False

    def run(self):
        for path in self.files:
            if self.cancelled:
                return

            while self.paused:
                if self.cancelled:
                    return
                self.msleep(100)

            if not os.path.isfile(path):
                continue

            img = QImage(path)
            if img.isNull():
                continue

            try:
                img = img.scaled(
                    self.size,
                    self.size,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            except Exception:
                continue

            self.thumbnail_ready.emit(path, img)
            self.msleep(10)
