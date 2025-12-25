from PyQt5.QtWidgets import QStyledItemDelegate, QStyle
from PyQt5.QtGui import QPainter, QColor
from PyQt5.QtCore import QSize, Qt

class ThumbnailDelegate(QStyledItemDelegate):
    def __init__(self):
        super().__init__()
        self.thumb_size = 200

    def paint(self, painter, option, index):
        painter.save()

        rect = option.rect
        img = index.data(Qt.DecorationRole)

        # Fondo seleccionado (CORREGIDO)
        if option.state & QStyle.State_Selected:
            painter.fillRect(rect, QColor(0, 120, 215, 80))

        # Dibuja thumbnail
        if img:
            scaled = img.scaled(
                self.thumb_size, self.thumb_size,
                Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            x = rect.x() + (rect.width() - scaled.width()) // 2
            y = rect.y() + (rect.height() - scaled.height()) // 2
            painter.drawImage(x, y, scaled)

        painter.restore()

    def sizeHint(self, option, index):
        return QSize(self.thumb_size + 20, self.thumb_size + 20)
