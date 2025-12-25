# src/ui/toolbar.py (versión sin íconos para prueba visual)

from PyQt5.QtWidgets import QAction, QToolBar
from PyQt5.QtCore import Qt

def create_toolbar(parent):
    print(">>> create_toolbar() llamado")
    toolbar = QToolBar("Barra principal")
    toolbar.setMovable(False)

    toolbar.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
    parent.addToolBar(toolbar)

    act_origen = QAction("Origen", parent)
    act_origen.triggered.connect(parent.choose_origen)
    toolbar.addAction(act_origen)

    act_destino = QAction("Destino", parent)
    act_destino.triggered.connect(parent.choose_destino)
    toolbar.addAction(act_destino)

    toolbar.addSeparator()

    act_procesar = QAction("Procesar", parent)
    act_procesar.triggered.connect(parent.process_selection)
    toolbar.addAction(act_procesar)

    act_eliminar = QAction("Eliminar", parent)
    act_eliminar.triggered.connect(parent.delete_photos)
    toolbar.addAction(act_eliminar)

    toolbar.addSeparator()

    act_refrescar = QAction("Refrescar", parent)
    act_refrescar.triggered.connect(lambda: parent.load_folder(parent.origen))
    toolbar.addAction(act_refrescar)

    toolbar.addSeparator()

    act_salir = QAction("Salir", parent)
    act_salir.triggered.connect(parent.close)
    toolbar.addAction(act_salir)

    return toolbar
