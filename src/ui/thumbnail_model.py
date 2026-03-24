from PySide6.QtCore import Qt, QAbstractListModel, QModelIndex

class ThumbnailModel(QAbstractListModel):
    def __init__(self, paths):
        super().__init__()
        self.paths = paths
        self.thumbs = {}  # path → QImage

    def rowCount(self, parent=QModelIndex()):
        return len(self.paths)

    def data(self, index, role):
        if not index.isValid():
            return None

        path = self.paths[index.row()]

        if role == Qt.ItemDataRole.DisplayRole:
            return path

        if role == Qt.ItemDataRole.DecorationRole:
            return self.thumbs.get(path, None)

        return None

    def set_thumbnail(self, path, image):
        if path in self.paths:
            row = self.paths.index(path)
            self.thumbs[path] = image
            idx = self.index(row)
            self.dataChanged.emit(idx, idx, [Qt.ItemDataRole.DecorationRole])
