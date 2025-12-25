# src/ui/dialogs.py

from PyQt5.QtWidgets import QInputDialog

def pedir_fecha(parent):
    fecha_str, ok = QInputDialog.getText(
        parent,
        "Fecha para las fotos",
        "Introduce la fecha (YYYY-MM-DD):"
    )
    if not ok or not fecha_str.strip():
        return None
    return fecha_str.strip()
