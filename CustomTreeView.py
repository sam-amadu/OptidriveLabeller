from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QTreeView
from PyQt5.QtCore import *


class CustomTreeView(QTreeView):
    def __init__(self, parentQWidget=None):
        super(CustomTreeView, self).__init__(parentQWidget)
        self.parent = parentQWidget

    def mouseDoubleClickEvent(self, QMouseEvent):
        if QMouseEvent.button() & Qt.LeftButton:
            index = self.indexAt(QMouseEvent.pos())
            if index.isValid() & (self.model() is not None):
                indexItem = self.model().index(index.row(), 0, index.parent())
                self.filePath = self.model().filePath(indexItem)
                self.parent.imagewidget.openFile(self.filePath)
                self.parent.enableButtons()
        QMouseEvent.ignore()
