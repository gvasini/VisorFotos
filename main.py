# main.py

import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(BASE_DIR, "src")

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from PySide6.QtWidgets import QApplication
from src.ui.main_window import Visor

if __name__ == "__main__":
    app = QApplication(sys.argv)
    visor = Visor()
    visor.show()
    sys.exit(app.exec())
