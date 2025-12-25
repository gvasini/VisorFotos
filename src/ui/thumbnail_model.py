from PyQt5.QtCore import Qt, QAbstractListModel, QModelIndex, QVariant

class ThumbnailModel(QAbstractListModel):
    def __init__(self, paths):
        super().__init__()
        self.paths = paths
        self.thumbs = {}  # path → QImage

    def rowCount(self, parent=QModelIndex()):
        return len(self.paths)

    def data(self, index, role):
        if not index.isValid():
            return QVariant()

        path = self.paths[index.row()]

        if role == Qt.DisplayRole:
            return path

        if role == Qt.DecorationRole:
            if path in self.thumbs:
                return self.thumbs[path]
            return None

        return QVariant()

    def set_thumbnail(self, path, image):
        if path in self.paths:
            row = self.paths.index(path)
            self.thumbs[path] = image
            idx = self.index(row)
            self.dataChanged.emit(idx, idx, [Qt.DecorationRole])
