from pathlib import Path

from PyQt5 import QtCore
from PyQt5.QtCore import *
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QFileSystemModel

OK_ICON = ":\\resources\\ok.svg"


class CustomFileSystemModel(QFileSystemModel):
    def __init__(self, processed=[]):
        super(CustomFileSystemModel, self).__init__()
        self.processed = processed

    def columnCount(self, parent=None, *args, **kwargs):
        return super(CustomFileSystemModel, self).columnCount()+1

    def data(self, index, role=None):
        if not index.isValid():
            return super(CustomFileSystemModel, self).data(index, role)
        if index.column() == self.columnCount()-1:
            if role == Qt.DisplayRole:
                return ""

            if role == Qt.DecorationRole and Path(self.filePath(index)) in self.processed:
                return QIcon(OK_ICON)

        return super(CustomFileSystemModel, self).data(index, role)

    def headerData(self, p_int, Qt_Orientation, role=None):
        if p_int == self.columnCount()-1 and role == Qt.DisplayRole:
            return "Status"
        else:
            return super(CustomFileSystemModel, self).headerData(p_int, Qt_Orientation, role)

    def setData(self, index, value, role=None):
        if role == Qt.DecorationRole:
            if Path(self.filePath(index)) in self.processed:
                self.data(index, Qt.DecorationRole)
                return True
        return super(CustomFileSystemModel, self).setData(index, value, role)
