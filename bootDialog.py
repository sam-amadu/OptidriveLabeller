# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'bootDialog.ui'
#
# Created by: PyQt5 UI code generator 5.13.0
#
# WARNING! All changes made in this file will be lost!


from PyQt5 import QtCore, QtGui, QtWidgets

from CustomDialog import CustomDialog


class Ui_Dialog(object):
    def setupUi(self, Dialog):
        Dialog.setObjectName("Dialog")
        Dialog.resize(481, 250)
        sizePolicy = QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Minimum)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(Dialog.sizePolicy().hasHeightForWidth())
        Dialog.setSizePolicy(sizePolicy)
        self.verticalLayout = QtWidgets.QVBoxLayout(Dialog)
        self.verticalLayout.setObjectName("verticalLayout")
        self.InfoText = QtWidgets.QLabel(Dialog)
        sizePolicy = QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Preferred, QtWidgets.QSizePolicy.MinimumExpanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.InfoText.sizePolicy().hasHeightForWidth())
        self.InfoText.setSizePolicy(sizePolicy)
        self.InfoText.setWordWrap(True)
        self.InfoText.setObjectName("InfoText")
        self.verticalLayout.addWidget(self.InfoText)
        self.sourceLayout = QtWidgets.QHBoxLayout()
        self.sourceLayout.setObjectName("sourceLayout")
        self.sourceLabel = QtWidgets.QLabel(Dialog)
        self.sourceLabel.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
        self.sourceLabel.setObjectName("sourceLabel")
        self.sourceLayout.addWidget(self.sourceLabel)
        self.sourcePath = QtWidgets.QTextEdit(Dialog)
        sizePolicy = QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Preferred, QtWidgets.QSizePolicy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.sourcePath.sizePolicy().hasHeightForWidth())
        self.sourcePath.setSizePolicy(sizePolicy)
        self.sourcePath.setMaximumSize(QtCore.QSize(16777215, 30))
        self.sourcePath.setObjectName("sourcePath")
        self.sourceLayout.addWidget(self.sourcePath)
        self.selectSource = QtWidgets.QPushButton(Dialog)
        self.selectSource.setObjectName("selectSource")
        self.sourceLayout.addWidget(self.selectSource)
        self.verticalLayout.addLayout(self.sourceLayout)
        self.targetLayout = QtWidgets.QHBoxLayout()
        self.targetLayout.setObjectName("targetLayout")
        self.targetLabel = QtWidgets.QLabel(Dialog)
        self.targetLabel.setObjectName("targetLabel")
        self.targetLayout.addWidget(self.targetLabel)
        self.targetPath = QtWidgets.QTextEdit(Dialog)
        sizePolicy = QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Preferred, QtWidgets.QSizePolicy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.targetPath.sizePolicy().hasHeightForWidth())
        self.targetPath.setSizePolicy(sizePolicy)
        self.targetPath.setMaximumSize(QtCore.QSize(16777215, 30))
        self.targetPath.setObjectName("targetPath")
        self.targetLayout.addWidget(self.targetPath)
        self.selectTarget = QtWidgets.QPushButton(Dialog)
        self.selectTarget.setObjectName("selectTarget")
        self.targetLayout.addWidget(self.selectTarget)
        self.verticalLayout.addLayout(self.targetLayout)
        self.buttonBox = QtWidgets.QDialogButtonBox(Dialog)
        self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
        self.buttonBox.setStandardButtons(QtWidgets.QDialogButtonBox.Cancel|QtWidgets.QDialogButtonBox.Ok)
        self.buttonBox.setObjectName("buttonBox")
        self.verticalLayout.addWidget(self.buttonBox)

        self.retranslateUi(Dialog)
        self.buttonBox.accepted.connect(Dialog.submit)
        self.buttonBox.rejected.connect(Dialog.reject)
        self.selectSource.clicked.connect(Dialog.openFile)
        self.selectTarget.clicked.connect(Dialog.openFile)
        QtCore.QMetaObject.connectSlotsByName(Dialog)

    def retranslateUi(self, Dialog):
        _translate = QtCore.QCoreApplication.translate
        Dialog.setWindowTitle(_translate("Dialog", "Starting.."))
        self.InfoText.setText(_translate("Dialog", "Please select your source and target directory to start the application."))
        self.sourceLabel.setText(_translate("Dialog", "Source directory"))
        self.selectSource.setText(_translate("Dialog", "Select..."))
        self.targetLabel.setText(_translate("Dialog", "Target directory"))
        self.selectTarget.setText(_translate("Dialog", "Select..."))


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    ui = Ui_Dialog()
    Dialog = CustomDialog(ui)
    Dialog.show()
    sys.exit(app.exec_())
