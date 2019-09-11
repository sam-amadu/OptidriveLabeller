import fix_qt_import_error

from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

import sys
import os.path
import glob

FILE_ICON_OK = 'ok.svg'


# Subclass QMainWindow to customise your application's main window
class MainWindow(QMainWindow):

    def __init__(self, *args, **kwargs):
        super(MainWindow, self).__init__()

        self.index = 0
        self.files = []

        if args is None or len(args[0]) == 1:
            print("Please execute the program with the following parameters label.exe <targetDir> <sourceDir>")
            sys.exit()

        argarr = self.getArguments(*args)
        self.filePath = argarr[0] if len(argarr) > 0 else os.path.join('.' , 'target')
        rootPath = argarr[1]

        self.newLabel = ''
        self.setWindowTitle("ImageLabeller")
        layout = QHBoxLayout()
        self.tree = self.createFileTree(layout, rootPath)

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

        self.createArrows(vbox)
        self.createLabelField(vbox)

        mainwidget = QWidget()
        mainwidget.setLayout(layout)

        self.imagewidget.createActions()
        self.createActions()
        self.tree.addAction(self.openAct)
        self.imagewidget.createMenus(self.menuBar())
        self.createMenus()

        self.setCentralWidget(mainwidget)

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
        self.widthBox.valueChanged.connect(self.on_valuechange)

        heightLabel = QLabel("Height")
        self.heightBox = QDoubleSpinBox()
        self.heightBox.setMaximum(999999)
        self.heightBox.setMinimum(0)
        self.heightBox.valueChanged.connect(self.on_valuechange)

        horizLay.addWidget(heightLabel)
        horizLay.addWidget(self.heightBox)
        horizLay.addWidget(widthLabel)
        horizLay.addWidget(self.widthBox)

        layout.addLayout(horizLay)

    def createLabelField(self, layout):
        horizLay = QHBoxLayout()
        horizLay.setAlignment(Qt.AlignBottom)

        label = QLabel("Label")
        self.labelBox = QLineEdit(self)
        #self.labelBox.textChanged.connect(self.on_textchange)

        self.saveButton = QPushButton("Save", self)
        self.saveButton.setDefault(True)
        self.saveButton.setEnabled(False)
        self.saveButton.clicked.connect(self.on_buttonClick)

        horizLay.addWidget(label)
        horizLay.addWidget(self.labelBox)
        horizLay.addWidget(self.saveButton)

        layout.addLayout(horizLay)

    def createArrows(self, layout):
        horizLay = QHBoxLayout()
        horizLay.setAlignment(Qt.AlignBottom)

        instructions = QLabel("Press Next / Previous to view the next image.")

        self.previousButton = QPushButton("Previous", self)
        self.previousButton.setEnabled(False)
        self.previousButton.setMaximumWidth(100)
        self.previousButton.clicked.connect(self.on_prevButtonClick)

        self.nextButton = QPushButton("Next", self)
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
        self.openAct = QAction("&Open", self, triggered=self.open)

    def open(self):
        if self.imagewidget is not None and self.tree.filePath != '':
            self.imagewidget.openFile(self.tree.filePath)
            self.enableButtons()


    def enableButtons(self):
        self.previousButton.setEnabled(True)
        self.nextButton.setEnabled(True)
        self.saveButton.setEnabled(True)

    def createFileTree(self, layout, rootPath=None):
        tree = CustomTreeView()

        leftalign = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        leftalign.setHorizontalStretch(1)
        tree.setSizePolicy(leftalign)

        self.model = QFileSystemModel()
        self.model.setRootPath('')
        tree.setRootIndex(self.model.index(self.model.rootPath()))

        tree.setModel(self.model)
        tree.setAnimated(False)
        tree.setIndentation(20)
        tree.setSortingEnabled(True)
        tree.setContextMenuPolicy(Qt.ActionsContextMenu)

        tree.setRootIndex(self.model.index(rootPath if rootPath is not None else QDir.homePath()))

        layout.addWidget(tree)
        return tree

    def generateFileName(self, label, origFilename):
        _, ext = os.path.splitext(origFilename)

        index = 0
        fileName = label + '_'
        while(os.path.isfile(os.path.join(self.filePath, fileName+str(index)+ext))):
            index = index+1

        return os.path.join(self.filePath, fileName+str(index)+ext)

    def on_valuechange(self):
        self.imagewidget.imageLabel.resize(self.widthBox.value(), self.heightBox.value())

    # def on_textchange(self):
    #     self.labelBox.setText('')

    @pyqtSlot()
    def on_buttonClick(self):
        label = self.labelBox.text()
        if label != '':
            img = self.imagewidget.imageLabel.pixmap()
            fileName = self.generateFileName(label, self.imagewidget.currentFilename)
            self.imagewidget.save(img, fileName)

            dlg = QMessageBox(self)
            dlg.setWindowTitle('Success')
            dlg.setIcon(QMessageBox.Information)
            dlg.setText('Successfully saved ' + fileName)
            dlg.exec_()
        else:
            dlg = QMessageBox(self)
            dlg.setWindowTitle('Warning')
            dlg.setIcon(QMessageBox.Warning)
            dlg.setText('Please provide a valid label.')
            dlg.exec_()

    def getNeighbours(self, fileName):
        _, ext = os.path.splitext(fileName)
        dir = os.path.dirname(fileName)
        self.files = glob.glob(os.path.join(dir, '*'+ext))
        self.getCurrentFileIndex(fileName)

    def getCurrentFileIndex(self, fileName):
        index = 0
        for file in self.files:
            name = os.path.basename(file)
            curname = os.path.basename(fileName)

            if name == curname:
                self.index = index
                break
            index = index + 1

    def keyReleaseEvent(self, eventQKeyEvent):
        key = eventQKeyEvent.key()
        if key == Qt.Key_Left:
            self.openNextFile(reversed=True)
        elif key == Qt.Key_Right:
            self.openNextFile()

    @pyqtSlot()
    def on_nextButtonClick(self):
        self.openNextFile()

    @pyqtSlot()
    def on_prevButtonClick(self):
        self.openNextFile(reversed=True)

    def openNextFile(self, reversed=False):
        if self.files:
            self.imagewidget.openFile(self.getNextFileName(reversed=reversed))

    def getNextFileName(self, reversed=False):
        if reversed:
            self.index = (self.index - 1) % len(self.files)
        else:
            self.index = (self.index + 1) % len(self.files)

        return self.files[self.index]

class ImageViewer(QWidget):
    def __init__(self, parent):
        super().__init__()

        self.parent = parent
        self.printer = QPrinter()
        self.scaleFactor = 0.0
        self.currentFilename = None

        self.layout = QHBoxLayout()
        self.setLayout(self.layout)
        self.imageLabel = ImageCropLabel(self)

        self.imageLabel.setBackgroundRole(QPalette.Base)
        self.imageLabel.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.imageLabel.setScaledContents(True)

        self.scrollArea = QScrollArea()
        self.scrollArea.setBackgroundRole(QPalette.Light)
        self.scrollArea.setWidget(self.imageLabel)
        self.scrollArea.setAlignment(Qt.AlignHCenter | Qt.AlignVCenter)
        self.scrollArea.setVisible(False)

        self.layout.addWidget(self.scrollArea)
        self.undoStack = QUndoStack(self)

    def createMenus(self, menubar):
        fileMenu = QMenu("&File", self)
        fileMenu.addAction(self.openAct)
        fileMenu.addAction(self.saveAct)
        fileMenu.addAction(self.printAct)

        viewMenu = QMenu("&View", self)
        viewMenu.addAction(self.zoomInAct)
        viewMenu.addAction(self.zoomOutAct)
        viewMenu.addAction(self.normalSizeAct)
        viewMenu.addSeparator()
        viewMenu.addAction(self.fitToWindowAct)

        editMenu = QMenu("&Edit", self)
        editMenu.addAction(self.undoAction)
        editMenu.addAction(self.redoAction)

        menubar.addMenu(fileMenu)
        menubar.addMenu(viewMenu)
        menubar.addMenu(editMenu)

    def open(self):
        options = QFileDialog.Options()
        fileName, _ = QFileDialog.getOpenFileName(self, 'QFileDialog.getOpenFileName()', '',
                                                  'Images (*.tiff *.tif *.png *.jpeg *.jpg *.bmp *.gif)', options=options)
        self.openFile(fileName)

    def openFile(self, fileName):
        if fileName:
            self.currentFilename = fileName
            dir = os.path.dirname(fileName)
            image = QImage(fileName)
            if image.isNull():
                QMessageBox.information(self, "Image Viewer", "Cannot load %s." % fileName)
                return

            self.imageLabel.setPixmap(QPixmap.fromImage(image))
            self.scaleFactor = 1.0

            self.parent.setWidth(image.width())
            self.parent.setHeight(image.height())
            self.parent.getNeighbours(fileName)
            self.parent.tree.setRootIndex(self.parent.model.index(dir))
            self.parent.tree.setCurrentIndex(self.parent.model.index(fileName))

            self.scrollArea.setVisible(True)
            self.printAct.setEnabled(True)
            self.fitToWindowAct.setEnabled(True)
            self.parent.enableButtons()
            self.updateActions()

            if not self.fitToWindowAct.isChecked():
                self.imageLabel.adjustSize()

    def save(self):
        options = QFileDialog.Options()
        fileName, _ = QFileDialog.getSaveFileName(self, 'QFileDialog.getSaveFileName()', '',
                                                  'Images (*.tiff *.tif *.png *.jpeg *.jpg *.bmp *.gif)', options=options)

        img = self.imageLabel.pixmap()
        if img:
            toSave = img.scaled(self.imageLabel.width(), self.imageLabel.height())
            self.save(toSave)

    def save(self, img, fileName):
        toSave = img.toImage()
        toSave.save(fileName)

    def print_(self):
        dialog = QPrintDialog(self.printer, self)
        if dialog.exec_():
            painter = QPainter(self.printer)
            rect = painter.viewport()
            size = self.imageLabel.pixmap().size()
            size.scale(rect.size(), Qt.KeepAspectRatio)
            painter.setViewport(rect.x(), rect.y(), size.width(), size.height())
            painter.setWindow(self.imageLabel.pixmap().rect())
            painter.drawPixmap(0, 0, self.imageLabel.pixmap())

    def zoomIn(self):
        self.scaleImage(1.25)

    def zoomOut(self):
        self.scaleImage(0.8)

    def normalSize(self):
        self.imageLabel.adjustSize()
        self.scaleFactor = 1.0

    def fitToWindow(self):
        fitToWindow = self.fitToWindowAct.isChecked()
        self.scrollArea.setWidgetResizable(fitToWindow)
        if not fitToWindow:
            self.normalSize()

        self.updateActions()

    def createActions(self):
        self.openAct = QAction("&Open...", self, shortcut="Ctrl+O", triggered=self.open)
        self.saveAct = QAction("&Save...", self, shortcut="Ctrl+S", triggered=self.save)
        self.printAct = QAction("&Print...", self, shortcut="Ctrl+P", enabled=False, triggered=self.print_)
        self.zoomInAct = QAction("Zoom &In (25%)", self, shortcut="Ctrl++", enabled=False,
                                 triggered=self.zoomIn)
        self.zoomOutAct = QAction("Zoom &Out (25%)", self, shortcut="Ctrl+-", enabled=False,
                                  triggered=self.zoomOut)
        self.normalSizeAct = QAction("&Normal Size", self, shortcut="Ctrl+0", enabled=False,
                                     triggered=self.normalSize)
        self.fitToWindowAct = QAction("&Fit to Window", self, enabled=False, checkable=True, shortcut="Ctrl+F",
                                      triggered=self.fitToWindow)

        self.undoAction = self.undoStack.createUndoAction(self, self.tr("&Undo"))
        self.undoAction.setShortcuts(QKeySequence(Qt.CTRL + Qt.Key_Z))
        self.redoAction = self.undoStack.createRedoAction(self, self.tr("&Redo"))
        self.redoAction.setShortcuts(QKeySequence(Qt.CTRL + Qt.Key_Y))

    def updateActions(self):
        self.zoomInAct.setEnabled(not self.fitToWindowAct.isChecked())
        self.zoomOutAct.setEnabled(not self.fitToWindowAct.isChecked())
        self.normalSizeAct.setEnabled(not self.fitToWindowAct.isChecked())

    def scaleImage(self, factor):
        self.scaleFactor *= factor
        self.imageLabel.resize(self.scaleFactor * self.imageLabel.pixmap().size())

        self.adjustScrollBar(self.scrollArea.horizontalScrollBar(), factor)
        self.adjustScrollBar(self.scrollArea.verticalScrollBar(), factor)

        self.zoomInAct.setEnabled(self.scaleFactor < 3.0)
        self.zoomOutAct.setEnabled(self.scaleFactor > 0.333)

    def adjustScrollBar(self, scrollBar, factor):
        scrollBar.setValue(int(factor * scrollBar.value()
                               + ((factor - 1) * scrollBar.pageStep() / 2)))

    def contextMenuEvent(self, event):
        cmenu = QMenu(self)

        cmenu.addAction(self.saveAct)
        cmenu.addAction(self.openAct)
        action = cmenu.exec_(self.mapToGlobal(event.pos()))

class ImageCropLabel(QLabel):
    def __init__(self, parentQWidget = None):
        super(ImageCropLabel, self).__init__(parentQWidget)
        self.parent = parentQWidget
        self.oldPixmap = QPixmap(self.pixmap())



    def mousePressEvent(self, eventQMouseEvent):
        if eventQMouseEvent.button() & Qt.LeftButton:
            self.oldPixmap = QPixmap(self.pixmap())
            self.originQPoint = eventQMouseEvent.pos()
            self.currentQRubberBand = QRubberBand(QRubberBand.Rectangle, self)
            self.currentQRubberBand.setGeometry(QRect(self.originQPoint, QSize()))
            self.currentQRubberBand.show()

    def mouseMoveEvent(self, eventQMouseEvent):
        try:
            getattr(self, 'currentQRubberBand')
        except AttributeError:
            pass  # No attribute currentQRubberBand, but that's expected.
        else:
            self.currentQRubberBand.setGeometry(QRect(self.originQPoint, eventQMouseEvent.pos()).normalized())

    def mouseReleaseEvent(self, eventQMouseEvent):
        if eventQMouseEvent.button() & Qt.LeftButton:
            currentQRect = self.currentQRubberBand.geometry()
            self.currentQRubberBand.deleteLater()
            cropQPixmap = self.pixmap().copy(currentQRect)

            command = UndoResize(self, cropQPixmap,  self.oldPixmap)
            self.parent.undoStack.push(command)

            self.setPixmap(cropQPixmap)
            self.parent.normalSize()
            self.updateFields(cropQPixmap.width(), cropQPixmap.height())


    def updateFields(self, width, height):
        self.parent.parent.setHeight(height)
        self.parent.parent.setWidth(width)



class UndoResize(QUndoCommand):
    def __init__(self, imagelabel, newPixmap, oldPixmap):
        QUndoCommand.__init__(self)
        self.imagelabel = imagelabel
        self.newPixmap = newPixmap
        self.oldPixmap = oldPixmap

    def redo(self):
        self.imagelabel.setPixmap(self.newPixmap)
        self.imagelabel.parent.normalSize()
        self.imagelabel.updateFields(self.newPixmap.width(), self.newPixmap.height())

    def undo(self):
        self.imagelabel.setPixmap(self.oldPixmap)
        self.imagelabel.parent.normalSize()
        self.imagelabel.updateFields(self.oldPixmap.width(), self.oldPixmap.height())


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