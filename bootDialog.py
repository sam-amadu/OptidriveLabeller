# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'bootDialog.ui'
#
# Created by: PyQt5 UI code generator 5.13.0
#
# WARNING! All changes made in this file will be lost!


from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_Dialog(object):
    def setupUi(self, Dialog):
        Dialog.setObjectName("Dialog")
        Dialog.resize(489, 260)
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
        self.classLayout = QtWidgets.QHBoxLayout()
        self.classLayout.setContentsMargins(0, -1, -1, -1)
        self.classLayout.setSpacing(7)
        self.classLayout.setObjectName("classLayout")
        self.classLabel = QtWidgets.QLabel(Dialog)
        self.classLabel.setObjectName("classLabel")
        self.classLayout.addWidget(self.classLabel)
        self.classField = QtWidgets.QLineEdit(Dialog)
        self.classField.setObjectName("classField")
        self.classLayout.addWidget(self.classField)
        self.verticalLayout.addLayout(self.classLayout)
        self.sourceLayout = QtWidgets.QHBoxLayout()
        self.sourceLayout.setObjectName("sourceLayout")
        self.sourceLabel = QtWidgets.QLabel(Dialog)
        self.sourceLabel.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
        self.sourceLabel.setObjectName("sourceLabel")
        self.sourceLayout.addWidget(self.sourceLabel)
        self.sourcePath = QtWidgets.QLineEdit(Dialog)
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
        self.targetPath = QtWidgets.QLineEdit(Dialog)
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
        self.InfoText.setText(_translate("Dialog", "Please select your source and target directory as well as your  to start the application."))
        self.classLabel.setText(_translate("Dialog", "Please enter classes (e.g. cls1, cls2, ...)"))
        self.sourceLabel.setText(_translate("Dialog", "Source directory"))
        self.selectSource.setText(_translate("Dialog", "Select..."))
        self.targetLabel.setText(_translate("Dialog", "Target directory"))
        self.selectTarget.setText(_translate("Dialog", "Select..."))


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    Dialog = QtWidgets.QDialog()
    ui = Ui_Dialog()
    ui.setupUi(Dialog)
    Dialog.show()
    sys.exit(app.exec_())
