import os
import json
import shutil
from pathlib import Path
from datetime import datetime, timedelta

import piexif
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QFileDialog,
    QGridLayout, QScrollArea, QVBoxLayout, QFrame, QInputDialog
)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt, QThread, pyqtSignal

# ---------------------------------------------------------
#   RUTAS DE CONFIGURACIÓN
# ---------------------------------------------------------

CONFIG_DIR = "config"
CONFIG_FILE = os.path.join(CONFIG_DIR, "visor_config.json")
FECHAS_MEM_FILE = os.path.join(CONFIG_DIR, "fechas_memoria.json")

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tiff"}


# ---------------------------------------------------------
#   UTILIDADES DE CONFIGURACIÓN
# ---------------------------------------------------------

def ensure_config_dir():
    if not os.path.exists(CONFIG_DIR):
        os.makedirs(CONFIG_DIR)


def load_json(path, default):
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r") as f:
            return json.load(f)
    except:
        return default


def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=4)


def is_image(path):
    return Path(path).suffix.lower() in IMAGE_EXT


# ---------------------------------------------------------
#   ACTUALIZACIÓN EXIF
# ---------------------------------------------------------

def actualizar_exif(path, fecha_dt):
    """
    fecha_dt es un datetime con la hora ya ajustada.
    """
    fecha_str = fecha_dt.strftime("%Y:%m:%d %H:%M:%S")

    try:
        exif_dict = piexif.load(path)
    except:
        return  # si falla, no interrumpimos el flujo

    # Campos EXIF típicos
    campos_exif = {
        "DateTimeOriginal": piexif.ExifIFD.DateTimeOriginal,
        "DateTimeDigitized": piexif.ExifIFD.DateTimeDigitized,
    }

    for campo, tag in campos_exif.items():
        exif_dict["Exif"][tag] = fecha_str.encode()

    # Campos en 0th IFD
    exif_dict["0th"][piexif.ImageIFD.DateTime] = fecha_str.encode()

    # Guardar cambios
    try:
        exif_bytes = piexif.dump(exif_dict)
        piexif.insert(exif_bytes, path)
    except:
        pass


# ---------------------------------------------------------
#   HILO DE MINIATURAS
# ---------------------------------------------------------

class ThumbnailWorker(QThread):
    thumbnail_ready = pyqtSignal(str, QPixmap)

    def __init__(self, files):
        super().__init__()
        self.files = files
        self.paused = False
        self.cancelled = False

    def run(self):
        for f in self.files:
            if self.cancelled:
                return
            while self.paused:
                self.msleep(50)
            pix = QPixmap(f)
            if not pix.isNull():
                thumb = pix.scaled(200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.thumbnail_ready.emit(f, thumb)


# ---------------------------------------------------------
#   WIDGET PRINCIPAL
# ---------------------------------------------------------

class Visor(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Visor de Fotos PyQt")
        self.resize(900, 700)

        ensure_config_dir()

        self.cfg = load_json(CONFIG_FILE, {"origen": None, "destino": None})
        self.fechas_mem = load_json(FECHAS_MEM_FILE, {})

        self.origen = self.validate_folder(self.cfg.get("origen"))
        self.destino = self.validate_folder(self.cfg.get("destino"))

        self.selected = []
        self.focus = None
        self.thumbs = {}
        self.worker = None

        self.init_ui()

        if self.origen:
            self.load_folder(self.origen)

    def validate_folder(self, path):
        if path and os.path.isdir(path):
            return path
        return None

    def init_ui(self):
        layout = QVBoxLayout(self)

        self.btn_origen = QPushButton("Elegir carpeta origen")
        self.btn_origen.clicked.connect(self.choose_origen)

        self.btn_destino = QPushButton("Elegir carpeta destino")
        self.btn_destino.clicked.connect(self.choose_destino)

        self.btn_procesar = QPushButton("Procesar selección")
        self.btn_procesar.clicked.connect(self.process_selection)
        self.btn_procesar.setEnabled(False)

        layout.addWidget(self.btn_origen)
        layout.addWidget(self.btn_destino)
        layout.addWidget(self.btn_procesar)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)

        self.container = QWidget()
        self.grid = QGridLayout(self.container)
        self.grid.setSpacing(10)

        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)

    def choose_origen(self):
        folder = QFileDialog.getExistingDirectory(self, "Carpeta origen")
        if folder:
            self.origen = folder
            self.cfg["origen"] = folder
            save_json(CONFIG_FILE, self.cfg)
            self.load_folder(folder)

    def choose_destino(self):
        folder = QFileDialog.getExistingDirectory(self, "Carpeta destino")
        if folder:
            self.destino = folder
            self.cfg["destino"] = folder
            save_json(CONFIG_FILE, self.cfg)

    def load_folder(self, folder):
        self.clear_state()
        files = [
            str(Path(folder) / f)
            for f in os.listdir(folder)
            if is_image(str(Path(folder) / f))
        ]
        if not files:
            return
        self.start_thumbnail_worker(files)

    def clear_state(self):
        self.selected = []
        self.focus = None
        self.thumbs = {}
        if self.worker:
            self.worker.cancelled = True
        for i in reversed(range(self.grid.count())):
            w = self.grid.itemAt(i).widget()
            if w:
                w.deleteLater()
        self.btn_procesar.setEnabled(False)

    def start_thumbnail_worker(self, files):
        self.worker = ThumbnailWorker(files)
        self.worker.thumbnail_ready.connect(self.add_thumbnail)
        self.worker.start()

    def add_thumbnail(self, path, pix):
        row = len(self.thumbs) // 4
        col = len(self.thumbs) % 4
        lbl = QLabel()
        lbl.setPixmap(pix)
        lbl.setFrameStyle(QFrame.Panel | QFrame.Raised)
        lbl.setLineWidth(2)
        lbl.mousePressEvent = lambda e, p=path: self.toggle_select(p)
        self.grid.addWidget(lbl, row, col)
        self.thumbs[path] = lbl
        self.btn_procesar.setEnabled(True)

    def toggle_select(self, path):
        if path in self.selected:
            self.selected.remove(path)
            self.thumbs[path].setStyleSheet("")
        else:
            self.selected.append(path)
            self.thumbs[path].setStyleSheet("border: 3px solid yellow")

    def process_selection(self):
        if not self.destino or not self.selected:
            return

        # Pedir fecha (solo YYYY-MM-DD)
        fecha_str, ok = QInputDialog.getText(
            self,
            "Fecha para las fotos",
            "Introduce la fecha (YYYY-MM-DD):"
        )
        if not ok or not fecha_str.strip():
            return

        fecha_str = fecha_str.strip()

        # Hora base fija
        base_dt = datetime.strptime(fecha_str, "%Y-%m-%d")
        base_dt = base_dt.replace(hour=0, minute=0, second=0)

        # Recuperar segundos previos para esta fecha
        segundos_previos = self.fechas_mem.get(fecha_str, 0)

        # Orden visual del mosaico
        orden_visual = list(self.thumbs.keys())
        seleccion_ordenada = [p for p in orden_visual if p in self.selected]

        if self.worker:
            self.worker.paused = True

        last_index = -1
        paths = orden_visual

        for i, sel in enumerate(seleccion_ordenada):
            fecha_final = base_dt + timedelta(seconds=segundos_previos + i * 10)

            # Actualizar EXIF
            actualizar_exif(sel, fecha_final)

            # Actualizar fecha de modificación (mtime)
            ts = fecha_final.timestamp()
            os.utime(sel, (ts, ts))
            

            # Mover archivo
            name = Path(sel).name
            dest = Path(self.destino) / name
            if dest.exists():
                base = dest.stem
                ext = dest.suffix
                counter = 1
                while True:
                    new = Path(self.destino) / f"{base}(D{counter}){ext}"
                    if not new.exists():
                        dest = new
                        break
                    counter += 1
            shutil.move(sel, dest)

            # Actualizar UI
            if sel in self.thumbs:
                self.thumbs[sel].deleteLater()
                idx = paths.index(sel)
                last_index = max(last_index, idx)
                del self.thumbs[sel]

        # Guardar segundos usados
        segundos_previos += len(seleccion_ordenada) * 10
        self.fechas_mem[fecha_str] = segundos_previos
        save_json(FECHAS_MEM_FILE, self.fechas_mem)

        # Actualizar foco
        remaining = list(self.thumbs.keys())
        remaining.sort(key=lambda p: paths.index(p))
        next_focus = None
        for p in remaining:
            if paths.index(p) > last_index:
                next_focus = p
                break

        self.selected = []
        if next_focus:
            self.focus = next_focus
            self.thumbs[next_focus].setStyleSheet("border: 3px solid blue")
        else:
            self.focus = None

        if self.worker:
            self.worker.paused = False


# ---------------------------------------------------------
#   BLOQUE PRINCIPAL
# ---------------------------------------------------------

if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    visor = Visor()
    visor.show()
    sys.exit(app.exec_())
