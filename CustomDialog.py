from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import pyqtSlot, QObject
from PyQt5.QtWidgets import QDialog, QFileDialog, QTextEdit, QPushButton


class CustomDialog(QDialog):
    def __init__(self, ui):
        super(CustomDialog, self).__init__()
        ui.setupUi(self)
        self.ui = ui

    @pyqtSlot()
    def submit(self):
        self.filePath = self.ui.targetPath.toPlainText()
        self.rootPath = self.ui.sourcePath.toPlainText()
        self.close()

    @pyqtSlot()
    def openFile(self):
        dir = QFileDialog.getExistingDirectory(self, "Open Directory", '',
                                                  QFileDialog.ShowDirsOnly)

        sender = self.sender()
        if isinstance(sender, QPushButton):
            buttonname = sender.objectName()
            if buttonname == 'selectSource':
                self.ui.sourcePath.setText(dir)
            elif buttonname == 'selectTarget':
                self.ui.targetPath.setText(dir)
