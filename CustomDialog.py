from pathlib import Path

from PyQt5.QtCore import pyqtSlot, QRegExp
from PyQt5.QtGui import QRegExpValidator, QValidator
from PyQt5.QtWidgets import QDialog, QFileDialog, QPushButton, QMessageBox, QApplication
import sys

class CustomDialog(QDialog):
    def __init__(self, ui):
        super(CustomDialog, self).__init__()
        ui.setupUi(self)
        self.ui = ui
        self.filePath = ''
        self.rootPath = ''
        self.classes = []

        reg_ex = QRegExp("(\\w+)(\\s*,?\\s*\\w+)*")
        self.input_validator = QRegExpValidator(reg_ex, self.ui.classField)
        self.ui.classField.setValidator(self.input_validator)

    def stringToArray(self, string):
        return set([x.strip() for x in string.split(',')])

    @pyqtSlot()
    def submit(self):

        if self.input_validator.validate(self.ui.classField.text(), 0)[0] != QValidator.Acceptable:
            self.createErrorMessageBox('Please enter comma separated list of classes')
            return

        if not self.ui.targetPath.text().strip():
            self.createErrorMessageBox('Please select a target directory')
            return

        self.filePath = Path(self.ui.targetPath.text())
        self.rootPath = Path(self.ui.sourcePath.text())
        self.classes = self.stringToArray(self.ui.classField.text())
        self.accept()

    def createErrorMessageBox(self, msg):
        dlg = QMessageBox(self)
        dlg.setWindowTitle('Error')
        dlg.setIcon(QMessageBox.Warning)
        dlg.setText(msg)
        dlg.exec_()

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

    def reject(self):
        QApplication.instance().exit()
        sys.exit()
