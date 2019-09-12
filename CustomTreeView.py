from PyQt5.QtWidgets import QTreeView
from PyQt5.QtCore import *


class CustomTreeView(QTreeView):
    def __init__(self, parentQWidget=None):
        super(CustomTreeView, self).__init__(parentQWidget)

    def mouseReleaseEvent(self, QMouseEvent):
        if QMouseEvent.button() & Qt.RightButton:
            index = self.indexAt(QMouseEvent.pos())
            if index.isValid() & (self.model() is not None):
                indexItem = self.model().index(index.row(), 0, index.parent())
                self.filePath = self.model().filePath(indexItem)
        QMouseEvent.ignore()