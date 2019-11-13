from PyQt5.QtGui import QIcon, QPixmap, QKeySequence
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *

import sys
from pathlib import Path
import resources

import imagemanipul
from CustomDialog import CustomDialog
from CustomFileSystemModel import CustomFileSystemModel
from CustomTreeView import CustomTreeView
from bootDialog import Ui_Dialog

WINDOW_ICON = ":\\resources\\label.svg"


# Subclass QMainWindow to customise your application's main window
class MainWindow(QMainWindow):

    def __init__(self, *args, **kwargs):
        super(MainWindow, self).__init__()

        self.setWindowIcon(QIcon(WINDOW_ICON))
        self.index = 0
        self.files = []
        self.processed = []
        self.radios = []
        self.csv = True

        if args is None or len(args[0]) == 1:
            startDiag = self.showStartupDialog()
            self.filePath = startDiag.filePath
            self.rootPath = startDiag.rootPath
            self.classes = startDiag.classes
        else:
            argarr = self.getArguments(*args)
            self.filePath = Path(argarr[0]) if len(argarr) > 0 else Path('.').joinpath('target')
            self.rootPath = Path(argarr[1])
            self.classes = [x.strip() for x in argarr[2].split(',')]

        self.newLabel = ''
        self.setWindowTitle("ImageLabeller")
        layout = QHBoxLayout()

        split = QSplitter()
        layout.addWidget(split)

        self.tree = self.createFileTree(split, self.rootPath)
        leftalign = QSizePolicy()
        leftalign.setHorizontalPolicy(QSizePolicy.Minimum)
        leftalign.setVerticalPolicy(QSizePolicy.Expanding)
        self.tree.setSizePolicy(leftalign)

        groupbox = QGroupBox("Image Box")
        split.addWidget(groupbox)
        rightalign = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        groupbox.setSizePolicy(rightalign)
        vbox = QVBoxLayout()
        groupbox.setLayout(vbox)

        self.createSizeManipulators(vbox)

        self.imagewidget = imagemanipul.ImageViewer(self)

        vbox.addWidget(self.imagewidget)

        self.createArrows(vbox)
        self.createLabelField(vbox)

        mainwidget = QWidget()
        mainwidget.setLayout(layout)

        self.imagewidget.createActions()
        self.createActions()
        self.imagewidget.createMenus(self.menuBar())
        self.createMenus()

        self.setCentralWidget(mainwidget)
        self.showMaximized()

    def showStartupDialog(self):
        startDiag = CustomDialog(Ui_Dialog())
        startDiag.setWindowIcon(QIcon(WINDOW_ICON))
        startDiag.exec()

        return startDiag

    def getArguments(self, *args):
        # I assume that the first element in args is the array of sys arguments
        sysargs = args[0]
        if len(sysargs) == 2:
            return [sysargs[1]]
        elif len(sysargs) == 3:
            return [sysargs[1], sysargs[2]]
        else:
            return []

    def createMenus(self):
        self.aboutMenu = QMenu("&About", self)
        self.aboutMenu.addAction(self.helpAct)
        self.aboutMenu.addAction(self.howToAct)

        self.fileMenu = QMenu("&Exit", self)
        self.fileMenu.addAction(self.exitAct)

        self.labelMenu = QMenu("Labelling", self)
        self.labelMenu.addAction(self.setTargetAct)
        self.labelMenu.addAction(self.csvAct)

        self.menuBar().addMenu(self.labelMenu)
        self.menuBar().addMenu(self.fileMenu)
        self.menuBar().addMenu(self.aboutMenu)

    def setWidth(self, value):
        if self.widthBox.isEnabled():
            self.widthBox.setValue(value)

    def setHeight(self, value):
        if self.heightBox.isEnabled():
            self.heightBox.setValue(value)

    def createSizeManipulators(self, layout):
        horizLay = QHBoxLayout()
        horizLay.setAlignment(Qt.AlignTop)

        leftalign = QSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        xCoord = QLabel("X")
        self.xCoordField = QSpinBox()
        self.xCoordField.setMinimum(0)
        self.xCoordField.setMaximum(999999)
        xCoord.setSizePolicy(leftalign)

        yCoord = QLabel("Y")
        self.yCoordField = QSpinBox()
        self.yCoordField.setMinimum(0)
        self.yCoordField.setMaximum(999999)
        yCoord.setSizePolicy(leftalign)

        widthLabel = QLabel("Width")
        self.widthBox = QSpinBox()
        self.widthBox.setMaximum(999999)
        self.widthBox.setMinimum(0)
        widthLabel.setSizePolicy(leftalign)

        heightLabel = QLabel("Height")
        self.heightBox = QSpinBox()
        self.heightBox.setMaximum(999999)
        self.heightBox.setMinimum(0)
        heightLabel.setSizePolicy(leftalign)

        self.cropButton = QPushButton("Crop", self)
        self.cropButton.setShortcut(QKeySequence(Qt.CTRL + Qt.Key_C))
        self.cropButton.setDefault(True)
        self.cropButton.setEnabled(False)
        self.cropButton.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.cropButton.clicked.connect(self.cropImage)

        self.fixCheck = QCheckBox("Fixed")
        self.fixCheck.setChecked(False)
        self.fixCheck.toggled.connect(self.fixSizeFields)
        self.fixCheck.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Minimum)

        horizLay.addWidget(xCoord)
        horizLay.addWidget(self.xCoordField)
        horizLay.addWidget(yCoord)
        horizLay.addWidget(self.yCoordField)
        horizLay.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Minimum))
        horizLay.addWidget(heightLabel)
        horizLay.addWidget(self.heightBox)
        horizLay.addWidget(widthLabel)
        horizLay.addWidget(self.widthBox)
        horizLay.addWidget(self.fixCheck)
        horizLay.addWidget(self.cropButton)

        layout.addLayout(horizLay)

    def fixSizeFields(self):
        self.heightBox.setDisabled(self.fixCheck.isChecked())
        self.widthBox.setDisabled(self.fixCheck.isChecked())

    def createLabelField(self, layout):
        grid = QGridLayout()
        hbox = QHBoxLayout()

        group = QGroupBox('Labelling')
        group.setLayout(hbox)
        group.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Minimum)
        hbox.addLayout(grid)

        cols = 3
        c_index = 0
        r_index = 0
        for cla in self.classes:
            radio = QRadioButton(cla)
            self.radios.append(radio)
            grid.addWidget(radio, r_index, c_index)
            if c_index == cols:
                c_index = 0
            c_index += 1

        self.saveButton = QPushButton("Save", self)
        self.saveButton.setShortcut(QKeySequence(Qt.CTRL + Qt.Key_S))
        self.saveButton.setDefault(True)
        self.saveButton.setEnabled(False)
        self.saveButton.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.saveButton.clicked.connect(self.on_buttonClick)

        hbox.addWidget(self.saveButton)
        layout.addWidget(group)

    def createArrows(self, layout):
        horizLay = QHBoxLayout()
        horizLay.setAlignment(Qt.AlignBottom)

        instructions = QLabel("Press Next / Previous to view the next image.")

        self.previousButton = QPushButton("Previous", self)
        self.previousButton.setShortcut(QKeySequence(Qt.CTRL + Qt.Key_P))
        self.previousButton.setEnabled(False)
        self.previousButton.setMaximumWidth(100)
        self.previousButton.clicked.connect(self.on_prevButtonClick)

        self.nextButton = QPushButton("Next", self)
        self.nextButton.setShortcut(QKeySequence(Qt.CTRL + Qt.Key_N))
        self.nextButton.setEnabled(False)
        self.nextButton.setMaximumWidth(100)
        self.nextButton.clicked.connect(self.on_nextButtonClick)

        horizLay.addWidget(self.previousButton)
        horizLay.addStretch()
        horizLay.addWidget(instructions)
        horizLay.addStretch()
        horizLay.addWidget(self.nextButton)

        layout.addLayout(horizLay)

    def createActions(self):
        self.exitAct = QAction("&Exit", self, shortcut="Ctrl+Q", triggered=self.close)
        self.setTargetAct = QAction("Set Target directory...", self, triggered=self.setFilePath)
        self.csvAct = QAction("Save in CSV", self, shortcut="Ctrl+G", checkable=True, triggered=self.toggleCollateMode)
        self.csvAct.setChecked(True)

        self.helpAct = QAction("&Help", self, shortcut="Ctrl+H", triggered=self.showHelp)
        self.howToAct = QAction("&How to Use", self, triggered=self.showHowTo)

    def toggleCollateMode(self):
        self.csv = self.csvAct.isChecked()

    def showHelp(self):
        dlg = QMessageBox(self)
        dlg.setWindowTitle('Help')
        dlg.setIcon(QMessageBox.Question)

        msg = "<html>" \
              "<h1>Keyboard Shortcuts</h1>" \
              "<p>Next Image <span style=\"font-weight: bold\">Ctrl+N</span></p>" \
              "<p>Crop Image <span style=\"font-weight: bold\">Ctrl+C</span></p>" \
              "<p>Previous Image <span style=\"font-weight: bold\">Ctrl+P</span></p>" \
              "<p>Undo <span style=\"font-weight: bold\">Ctrl+Z</span></p></p>" \
              "<p>Redo <span style=\"font-weight: bold\">Ctrl+R</span></p></p>" \
              "</html>"

        dlg.setText(msg)
        dlg.exec_()

    def showHowTo(self):
        dlg = QMessageBox(self)
        dlg.setWindowTitle('Help')
        dlg.setIcon(QMessageBox.Question)

        msg = "<html>" \
              "<h1>How to use</h1>" \
              "<p>Select Images to edit by double clicking in the tree view. Changing the image can be achieved by " \
              "using the KeyShortcuts Ctrl+N and Ctrl+P or the arrow keys.</p>" \
              "<p>Draw the area to crop to using click and drag. This will set the coordinates and the width/height of " \
              "the crop. You can also change the fields directly. (Note cropping during fit screen mode is currently" \
              "broken.)</p>" \
              "<p>Once the desired area is selected, click the Crop button or Ctrl+C to crop, select the class and Save" \
              "using Ctrl+S or the Save button.</p>" \
              "<p>For uniform cropping the box size can be fixed using the checkbox \"Fixed\" and the new coordinates " \
              "seclected with a click.</p>" \
              "<p>By default the classes are saved into a CSV file to change this use the \"Labelling\" menu.</p>" \
              "</html>"
        dlg.setText(msg)
        dlg.exec_()

    def enableButtons(self):
        self.previousButton.setEnabled(True)
        self.nextButton.setEnabled(True)
        self.saveButton.setEnabled(True)
        self.cropButton.setEnabled(True)

    def createFileTree(self, layout, rootPath=None):
        tree = CustomTreeView(self)

        leftalign = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        leftalign.setHorizontalStretch(1)
        tree.setSizePolicy(leftalign)

        self.model = CustomFileSystemModel(self.processed)
        self.model.setRootPath('')
        tree.setRootIndex(self.model.index(self.model.rootPath()))

        tree.setModel(self.model)
        tree.setAnimated(False)
        tree.setIndentation(20)
        tree.setSortingEnabled(True)
        tree.setContextMenuPolicy(Qt.ActionsContextMenu)

        tree.setRootIndex(self.model.index(str(rootPath) if rootPath is not None else QDir.homePath()))

        layout.addWidget(tree)
        return tree

    def generateFileName(self, origFilename):
        ext = Path(origFilename).suffix

        index = 1
        fileName = 'img'
        while self.filePath.joinpath(fileName + str(index).zfill(4) + ext).is_file():
            index = index + 1

        return self.filePath.joinpath(fileName + str(index).zfill(4) + ext)

    def cropImage(self):
        scale = self.imagewidget.scaleFactor
        oldPixmap = QPixmap(self.imagewidget.imageLabel.pixmap())
        rect = QRect(self.xCoordField.value() / scale, self.yCoordField.value() / scale,
                     self.widthBox.value() / scale, self.heightBox.value() / scale)

        newImg = self.imagewidget.imageLabel.pixmap().copy(rect)
        command = UndoResize(self.imagewidget.imageLabel, newImg, oldPixmap)
        self.imagewidget.undoStack.push(command)

    @pyqtSlot(int, int, str)
    def updateCoords(self, x, y, sigtype='origin'):
        if sigtype == 'origin':
            self.xCoordField.setValue(x)
            self.yCoordField.setValue(y)
        elif sigtype == 'size':
            self.setWidth(x)
            self.setHeight(y)

    @pyqtSlot()
    def on_buttonClick(self):
        selected = next(filter(lambda item: item.isChecked(), self.radios), None)
        if selected is not None:
            label = selected.text()
            img = self.imagewidget.imageLabel.pixmap()
            fileName = self.generateFileName(self.imagewidget.currentFilename)

            try:
                self.imagewidget.saveImg(img, fileName)

                if self.csv:
                    with self.filePath.joinpath('labels.csv').open(mode='a+') as file:
                        file.write(str(fileName.name) + ';' + label + '\n')
                else:
                    name = fileName.name
                    with self.filePath.joinpath(name + '.txt').open(mode='a+') as file:
                        file.write(label + '\n')
                self.processed.append(Path(self.imagewidget.currentFilename))
                modelIndex = self.tree.currentIndex()
                self.tree.model().setData(modelIndex, QIcon(), Qt.DecorationRole)
            except:
                dlg = QMessageBox(self)
                dlg.setWindowTitle('Failed')
                dlg.setIcon(QMessageBox.Warning)
                dlg.setText('Failed to save ' + str(fileName))
                dlg.exec_()
            else:
                # only popup if no error occured
                dlg = QMessageBox(self)
                dlg.setWindowTitle('Success')
                dlg.setIcon(QMessageBox.Information)
                dlg.setText('Successfully saved ' + str(fileName))
                dlg.exec_()
        else:
            dlg = QMessageBox(self)
            dlg.setWindowTitle('Warning')
            dlg.setIcon(QMessageBox.Warning)
            dlg.setText('Please provide a valid label.')
            dlg.exec_()

    @pyqtSlot()
    def setFilePath(self):
        dir = QFileDialog.getExistingDirectory(self, "Open Directory", '',
                                               QFileDialog.ShowDirsOnly)

        self.filePath = Path(dir)

    def getNeighbours(self, fileName):
        path = Path(fileName)
        ext = path.suffix
        dir = path.parent.resolve()
        self.files = sorted(dir.glob("*" + ext))

        self.getCurrentFileIndex(fileName)

    def getCurrentFileIndex(self, fileName):
        index = 0
        for file in self.files:
            name = file.name
            curname = Path(fileName).name

            if name == curname:
                self.index = index
                break
            index = index + 1

    def keyReleaseEvent(self, eventQKeyEvent):
        key = eventQKeyEvent.key()
        if self.imagewidget.scrollArea.hasFocus():
            if key == Qt.Key_Left:
                self.openNextFile(reversed=True)
            elif key == Qt.Key_Right:
                self.openNextFile()
            eventQKeyEvent.accept()

    @pyqtSlot()
    def on_nextButtonClick(self):
        self.openNextFile()

    @pyqtSlot()
    def on_prevButtonClick(self):
        self.openNextFile(reversed=True)

    def openNextFile(self, reversed=False):
        if self.files:
            self.imagewidget.openFile(str(self.getNextFileName(reversed=reversed)))

    def getNextFileName(self, reversed=False):
        if reversed:
            self.index = (self.index - 1) % len(self.files)
        else:
            self.index = (self.index + 1) % len(self.files)

        return self.files[self.index]


class UndoResize(QUndoCommand):
    def __init__(self, imagelabel, newPixmap, oldPixmap):
        QUndoCommand.__init__(self)
        self.imagelabel = imagelabel
        self.newPixmap = newPixmap
        self.oldPixmap = oldPixmap

    def redo(self):
        self.imagelabel.setPixmap(self.newPixmap)
        self.imagelabel.parent.normalSize()
        self.imagelabel.mouse_changed.emit(self.newPixmap.width(), self.newPixmap.height(), 'size')

    def undo(self):
        self.imagelabel.setPixmap(self.oldPixmap)
        self.imagelabel.parent.normalSize()
        self.imagelabel.mouse_changed.emit(self.oldPixmap.width(), self.oldPixmap.height(), 'size')


# You need one (and only one) QApplication instance per application.
# Pass in sys.argv to allow command line arguments for your app.
# If you know you won't use command line arguments QApplication([]) works too.
app = QApplication(sys.argv)

window = MainWindow(sys.argv)
window.show()  # IMPORTANT!!!!! Windows are hidden by default.

# Start the event loop.
app.exec_()

# Your application won't reach here until you exit and the event
# loop has stopped.
