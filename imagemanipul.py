import os.path

from PyQt5.QtCore import Qt, QRect, QSize, pyqtSignal
from PyQt5.QtGui import QPalette, QImage, QPixmap, QPainter, QKeySequence
from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
from PyQt5.QtWidgets import QWidget, QSizePolicy, QScrollArea, QUndoStack, QMenu, QFileDialog, QMessageBox, \
    QAction, QLabel, QRubberBand, QUndoCommand, QVBoxLayout


class ImageViewer(QWidget):
    def __init__(self, parent):
        super().__init__()

        self.parent = parent
        self.printer = QPrinter()
        self.scaleFactor = 1.0
        self.imgWidgRatio = 1.0
        self.currentFilename = None

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)
        self.imageLabel = ImageCropLabel(self)

        self.imageLabel.setBackgroundRole(QPalette.Base)
        self.imageLabel.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.imageLabel.setScaledContents(True)

        self.scrollArea = QScrollArea()
        self.scrollArea.setBackgroundRole(QPalette.Light)
        self.scrollArea.setWidget(self.imageLabel)
        self.scrollArea.setAlignment(Qt.AlignHCenter | Qt.AlignVCenter)
        self.scrollArea.setVisible(False)
        self.scrollArea.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.scrollArea.setWidgetResizable(False)
        self.layout.addWidget(self.scrollArea)

        self.coords = QLabel('(x, y)')
        self.coords.setAlignment(Qt.AlignRight)
        self.coords.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Maximum)
        self.layout.addWidget(self.coords)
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
            self.saveImg(toSave, fileName)

    def saveImg(self, img, fileName):
        toSave = img.toImage()
        toSave.save(str(fileName))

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
        self.imageLabel.hasRubberBand(lambda: self.imageLabel.currentQRubberBand.hide()) # TODO: maybe also resize here

    def fitToWindow(self):
        fitToWindow = self.fitToWindowAct.isChecked()
        self.scrollArea.setWidgetResizable(fitToWindow)
        self.imgWidgRatio = self.imageLabel.pixmap().size().height() / self.imageLabel.size().height()
        if not fitToWindow:
            self.normalSize()

        self.updateActions()

    def createActions(self):
        self.openAct = QAction("&Open...", self, shortcut="Ctrl+O", triggered=self.open)
        self.saveAct = QAction("&Save As...", self, shortcut="Ctrl+S", triggered=self.save)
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
        self.imageLabel.hasRubberBand(lambda: self.imageLabel.currentQRubberBand.setGeometry(
            factor * self.imageLabel.currentQRubberBand.x(),
            factor * self.imageLabel.currentQRubberBand.y(),
            factor * self.imageLabel.currentQRubberBand.width(),
            factor * self.imageLabel.currentQRubberBand.height()))
        self.imgWidgRatio = self.imageLabel.size().height() / self.imageLabel.pixmap().size().height()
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
    mouse_changed = pyqtSignal(int, int, str, name='mouseChanged')

    def __init__(self, parentQWidget = None):
        super(ImageCropLabel, self).__init__(parentQWidget)
        self.parent = parentQWidget
        self.mouse_changed.connect(self.parent.parent.updateCoords)
        self.oldPixmap = QPixmap(self.pixmap())
        self.setMouseTracking(1)

    def mousePressEvent(self, eventQMouseEvent):
        if eventQMouseEvent.buttons() == Qt.LeftButton:
            self.oldPixmap = QPixmap(self.pixmap())
            self.hasRubberBand(lambda: self.currentQRubberBand.hide())
            self.originQPoint = eventQMouseEvent.pos()

            self.mouse_changed.emit(self.originQPoint.x(), self.originQPoint.y(), 'origin')
            self.currentQRubberBand = QRubberBand(QRubberBand.Rectangle, self)
            self.currentQRubberBand.setGeometry(QRect(self.originQPoint, QSize()))
            self.currentQRubberBand.show()

    def mouseMoveEvent(self, eventQMouseEvent):
        self.parent.coords.setText('( %d , %d )' % (eventQMouseEvent.x(), eventQMouseEvent.y()))
        if eventQMouseEvent.buttons() == Qt.LeftButton:
            self.hasRubberBand(lambda: self.currentQRubberBand.setGeometry(QRect(self.originQPoint, eventQMouseEvent.pos()).normalized()))

    def hasRubberBand(self, fun):
        try:
            getattr(self, 'currentQRubberBand')
        except AttributeError:
            pass  # No attribute currentQRubberBand, but that's expected.
        else:
            fun()

    def mouseReleaseEvent(self, eventQMouseEvent):
        if eventQMouseEvent.button() == Qt.LeftButton:
            self.mouse_changed.emit(self.currentQRubberBand.width(), self.currentQRubberBand.height(), 'size')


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
