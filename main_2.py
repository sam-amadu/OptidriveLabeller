from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from image_manip import ImageViewer

# Only needed for access to command line arguments
import sys


# Subclass QMainWindow to customise your application's main window
class MainWindow(QMainWindow):

    def __init__(self, *args, **kwargs):
        super(MainWindow, self).__init__(*args, **kwargs)

        self.filePath = '.'
        self.setWindowTitle("ImageLabeller")
        layout = QHBoxLayout()
        self.createFileTree(layout)

        groupbox = QGroupBox("Image Box")
        rightalign = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        rightalign.setHorizontalStretch(2)
        groupbox.setSizePolicy(rightalign)
        layout.addWidget(groupbox)

        vbox = QVBoxLayout()
        groupbox.setLayout(vbox)

        self.createSizeManipulators(vbox)

        self.imagewidget = ImageViewer(self)
        vbox.addWidget(self.imagewidget)

        mainwidget = QWidget()
        mainwidget.setLayout(layout)

        self.imagewidget.createActions()
        self.createActions()
        self.imagewidget.createMenus(self.menuBar())
        self.createMenus()

        self.setCentralWidget(mainwidget)


    def createMenus(self):
        self.fileMenu = QMenu("&Exit", self)
        self.fileMenu.addAction(self.exitAct)

        self.menuBar().addMenu(self.fileMenu)

    def setWidth(self, value):
        self.widthBox.setValue(value)

    def setHeight(self, value):
        self.heightBox.setValue(value)

    def createSizeManipulators(self, layout):
        horizLay = QHBoxLayout()
        horizLay.setAlignment(Qt.AlignTop)

        widthLabel = QLabel("Width")
        self.widthBox = QDoubleSpinBox()
        self.widthBox.setMaximum(999999)
        self.widthBox.setMinimum(0)

        heightLabel = QLabel("Height")
        self.heightBox = QDoubleSpinBox()
        self.heightBox.setMaximum(999999)
        self.heightBox.setMinimum(0)

        horizLay.addWidget(heightLabel)
        horizLay.addWidget(self.heightBox)
        horizLay.addWidget(widthLabel)
        horizLay.addWidget(self.widthBox)

        layout.addLayout(horizLay)

    def createActions(self):
        self.exitAct = QAction("E&xit", self, shortcut="Ctrl+Q", triggered=self.close)

    def createFileTree(self, layout):
        tree = QTreeView()

        leftalign = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        leftalign.setHorizontalStretch(1)
        tree.setSizePolicy(leftalign)

        self.model = QFileSystemModel()
        self.model.setRootPath('')
        indexRoot = self.model.index(self.model.rootPath())
        tree.setRootIndex(indexRoot)
        tree.clicked.connect(self.on_treeView_clicked)

        tree.setModel(self.model)
        tree.setAnimated(False)
        tree.setIndentation(20)
        tree.setSortingEnabled(True)

        layout.addWidget(tree)

    @pyqtSlot(QModelIndex)
    def on_treeView_clicked(self, index):
        indexItem = self.model.index(index.row(), 0, index.parent())
        self.filePath = self.model.filePath(indexItem)

        if self.imagewidget:
            self.imagewidget.openFile(self.filePath)


app = QApplication(sys.argv)

window = MainWindow()
window.show()  # IMPORTANT!!!!! Windows are hidden by default.

app.exec_()
