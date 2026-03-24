from PySide6.QtWidgets import QStyledItemDelegate, QStyle
from PySide6.QtGui import QPainter, QColor
from PySide6.QtCore import QSize, Qt

class ThumbnailDelegate(QStyledItemDelegate):
    def __init__(self):
        super().__init__()
        self.thumb_size = 200

    def paint(self, painter, option, index):
        painter.save()

        rect = option.rect
        img = index.data(Qt.ItemDataRole.DecorationRole)

        # Fondo seleccionado (PySide6)
        if option.state & QStyle.StateFlag.State_Selected:
            painter.fillRect(rect, QColor(0, 120, 215, 80))

        # Dibuja thumbnail
        if img:
            scaled = img.scaled(
                self.thumb_size,
                self.thumb_size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            x = rect.x() + (rect.width() - scaled.width()) // 2
            y = rect.y() + (rect.height() - scaled.height()) // 2
            painter.drawImage(x, y, scaled)

        painter.restore()

    def sizeHint(self, option, index):
        return QSize(self.thumb_size + 20, self.thumb_size + 20)
