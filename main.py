from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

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

    def on_valuechange(self):
        self.imagewidget.imageLabel.resize(self.widthBox.value(), self.heightBox.value())

class ImageViewer(QWidget):
    def __init__(self, parent):
        super().__init__()

        self.parent = parent
        self.printer = QPrinter()
        self.scaleFactor = 0.0

        self.layout = QHBoxLayout()
        self.setLayout(self.layout)
        self.imageLabel = ImageCropLabel(self)

        self.imageLabel.setBackgroundRole(QPalette.Base)
        self.imageLabel.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.imageLabel.setScaledContents(True)

        self.scrollArea = QScrollArea()
        self.scrollArea.setBackgroundRole(QPalette.Dark)
        self.scrollArea.setWidget(self.imageLabel)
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
            image = QImage(fileName)
            if image.isNull():
                QMessageBox.information(self, "Image Viewer", "Cannot load %s." % fileName)
                return

            self.imageLabel.setPixmap(QPixmap.fromImage(image))
            self.scaleFactor = 1.0

            self.parent.setWidth(image.width())
            self.parent.setHeight(image.height())
            self.scrollArea.setVisible(True)
            self.printAct.setEnabled(True)
            self.fitToWindowAct.setEnabled(True)
            self.updateActions()

            if not self.fitToWindowAct.isChecked():
                self.imageLabel.adjustSize()

    def save(self):
        options = QFileDialog.Options()
        fileName, _ = QFileDialog.getSaveFileName(self, 'QFileDialog.getSaveFileName()', '',
                                                  'Images (*.tiff *.tif *.png *.jpeg *.jpg *.bmp *.gif)', options=options)
        if self.imageLabel.pixmap():
            toSave = self.imageLabel.pixmap().scaled(self.imageLabel.width(), self.imageLabel.height())
            toSave = toSave.toImage()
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
            print(self.parent.undoStack.count())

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



# You need one (and only one) QApplication instance per application.
# Pass in sys.argv to allow command line arguments for your app.
# If you know you won't use command line arguments QApplication([]) works too.
app = QApplication(sys.argv)

window = MainWindow()
window.show()  # IMPORTANT!!!!! Windows are hidden by default.

# Start the event loop.
app.exec_()

# Your application won't reach here until you exit and the event
# loop has stopped.