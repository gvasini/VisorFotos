import os
from pathlib import Path
from datetime import datetime, timedelta

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QFileDialog, QVBoxLayout, QHBoxLayout,
    QMessageBox, QPushButton, QListView, QApplication
)
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt

from src.core.config import (
    ensure_config_dir, load_json, save_json,
    CONFIG_FILE, FECHAS_MEM_FILE
)
from src.core.utils import is_image
from src.core.exif_tools import actualizar_exif
from src.core.thumbnails import ThumbnailWorker
from src.core.file_ops import move_with_rename
from src.ui.dialogs import pedir_fecha

from src.ui.thumbnail_model import ThumbnailModel
from src.ui.thumbnail_delegate import ThumbnailDelegate


class Visor(QMainWindow):
    def __init__(self):
        super().__init__()

        # Tamaño fijo al 90% de la pantalla
        screen = QApplication.primaryScreen().availableGeometry()
        w = int(screen.width() * 0.90)
        h = int(screen.height() * 0.90)
        self.resize(w, h)
        self.setFixedSize(w, h)

        self.setWindowTitle("Visor de Fotos PySide6")

        ensure_config_dir()
        self.cfg = load_json(CONFIG_FILE, {"origen": None, "destino": None})
        self.fechas_mem = load_json(FECHAS_MEM_FILE, {})

        self.origen = self.validate_folder(self.cfg.get("origen"))
        self.destino = self.validate_folder(self.cfg.get("destino"))

        self.model = None
        self.worker = None

        self.init_ui()

        if self.origen:
            self.load_folder(self.origen)

    def validate_folder(self, path):
        if path and os.path.isdir(path):
            return path
        return None

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # ----------------------------------------------------
        # Botonera con iconos PNG
        # ----------------------------------------------------
        btn_bar = QHBoxLayout()

        btn_origen = QPushButton("Origen")
        btn_origen.setIcon(QIcon("assets/icons/folder-blue.png"))
        btn_origen.clicked.connect(self.choose_origen)
        btn_bar.addWidget(btn_origen)

        btn_destino = QPushButton("Destino")
        btn_destino.setIcon(QIcon("assets/icons/download-green.png"))
        btn_destino.clicked.connect(self.choose_destino)
        btn_bar.addWidget(btn_destino)

        btn_bar.addSpacing(20)

        btn_procesar = QPushButton("Procesar")
        btn_procesar.setIcon(QIcon("assets/icons/save-orange.png"))
        btn_procesar.clicked.connect(self.process_selection)
        btn_bar.addWidget(btn_procesar)

        btn_eliminar = QPushButton("Eliminar")
        btn_eliminar.setIcon(QIcon("assets/icons/trash-red.png"))
        btn_eliminar.clicked.connect(self.delete_photos)
        btn_bar.addWidget(btn_eliminar)

        btn_bar.addSpacing(20)

        btn_refrescar = QPushButton("Refrescar")
        btn_refrescar.setIcon(QIcon("assets/icons/refresh-cyan.png"))
        btn_refrescar.clicked.connect(lambda: self.load_folder(self.origen) if self.origen else None)
        btn_bar.addWidget(btn_refrescar)

        btn_bar.addStretch(1)

        btn_salir = QPushButton("Salir")
        btn_salir.setIcon(QIcon("assets/icons/exit-purple.png"))
        btn_salir.clicked.connect(self.close)
        btn_bar.addWidget(btn_salir)

        layout.addLayout(btn_bar)

        # ----------------------------------------------------
        # QListView sin temblor
        # ----------------------------------------------------
        self.view = QListView()
        self.view.setViewMode(QListView.ViewMode.IconMode)
        self.view.setResizeMode(QListView.ResizeMode.Adjust)
        self.view.setSpacing(10)
        self.view.setSelectionMode(QListView.SelectionMode.ExtendedSelection)
        self.view.setMovement(QListView.Movement.Static)
        self.view.setUniformItemSizes(True)

        layout.addWidget(self.view)

        # Barra de estado
        self.status = self.statusBar()
        self.status.showMessage("Listo")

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
        files = [
            str(Path(folder) / f)
            for f in os.listdir(folder)
            if is_image(str(Path(folder) / f))
        ]

        self.model = ThumbnailModel(files)
        self.view.setModel(self.model)
        self.view.setItemDelegate(ThumbnailDelegate())

        # Worker
        self.worker = ThumbnailWorker(files)
        self.worker.thumbnail_ready.connect(self.on_thumb_ready)
        self.worker.start()

        self.status.showMessage("Cargando miniaturas…")

    def on_thumb_ready(self, path, img):
        self.model.set_thumbnail(path, img)
        self.status.showMessage(f"{len(self.model.thumbs)} miniaturas cargadas")

    def process_selection(self):
        if not self.destino:
            return

        indexes = self.view.selectedIndexes()
        if not indexes:
            return

        selected_paths = [self.model.paths[i.row()] for i in indexes]

        fecha_str = pedir_fecha(self)
        if not fecha_str:
            return

        base_dt = datetime.strptime(fecha_str, "%Y-%m-%d")
        base_dt = base_dt.replace(hour=0, minute=0, second=0)

        segundos_previos = self.fechas_mem.get(fecha_str, 0)

        for i, path in enumerate(selected_paths):
            fecha_final = base_dt + timedelta(seconds=segundos_previos + i * 10)

            actualizar_exif(path, fecha_final)

            ts = fecha_final.timestamp()
            os.utime(path, (ts, ts))

            move_with_rename(path, self.destino)

        self.fechas_mem[fecha_str] = segundos_previos + len(selected_paths) * 10
        save_json(FECHAS_MEM_FILE, self.fechas_mem)

        self.load_folder(self.origen)
        self.status.showMessage("Procesado completado")

    def delete_photos(self):
        indexes = self.view.selectedIndexes()
        if not indexes:
            return

        selected_paths = [self.model.paths[i.row()] for i in indexes]

        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setWindowTitle("Eliminar fotos")
        msg.setText(f"¿Deseas eliminar {len(selected_paths)} foto(s)?")
        msg.setStandardButtons(
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if msg.exec() != QMessageBox.StandardButton.Yes:
            return

        for path in selected_paths:
            try:
                os.remove(path)
            except:
                pass

        self.load_folder(self.origen)
        self.status.showMessage("Fotos eliminadas")
