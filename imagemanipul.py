import os.path
import math

from PyQt5.QtCore import Qt, QRect, QSize, pyqtSignal
from PyQt5.QtGui import QPalette, QImage, QPixmap, QKeySequence
from PyQt5.QtWidgets import QWidget, QSizePolicy, QScrollArea, QUndoStack, QMenu, QFileDialog, QMessageBox, \
    QAction, QLabel, QRubberBand, QVBoxLayout


class ImageViewer(QWidget):
    def __init__(self, parent):
        super().__init__()

        self.parent = parent
        self.scaleFactor = 1.0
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

    def zoomIn(self):
        self.scaleImage(1.25)

    def zoomOut(self):
        self.scaleImage(0.8)

    def normalSize(self):
        self.imageLabel.adjustSize()
        self.scaleFactor = 1.0
        self.imageLabel.hasRubberBand(lambda: self.imageLabel.currentQRubberBand.hide())  # TODO: maybe also resize here

    def fitToWindow(self):
        fitToWindow = self.fitToWindowAct.isChecked()
        oldSize = self.imageLabel.size()
        self.scrollArea.setWidgetResizable(fitToWindow)
        if not fitToWindow:
            self.normalSize()

        self.updateActions()

    def createActions(self):
        self.openAct = QAction("&Open...", self, shortcut="Ctrl+O", triggered=self.open)
        self.saveAct = QAction("&Save As...", self, shortcut="Ctrl+Shift+S", triggered=self.save)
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
        self.adjustScrollBar(self.scrollArea.horizontalScrollBar(), factor)
        self.adjustScrollBar(self.scrollArea.verticalScrollBar(), factor)

        self.zoomInAct.setEnabled(self.scaleFactor < 3.0)
        self.zoomOutAct.setEnabled(self.scaleFactor > 0.333)

    def adjustScrollBar(self, scrollBar, factor):
        scrollBar.setValue(int(factor * scrollBar.value()
                               + ((factor - 1) * scrollBar.pageStep() / 2)))

    def adjustScrollBars(self, scrollArea, x, y):
        horiz = scrollArea.horizontalScrollBar()
        vert = scrollArea.verticalScrollBar()
        horiz.setValue(horiz.value() + x)
        vert.setValue(vert.value() + y)


class ImageCropLabel(QLabel):
    mouse_changed = pyqtSignal(int, int, str, name='mouseChanged')

    def __init__(self, parentQWidget = None):
        super(ImageCropLabel, self).__init__(parentQWidget)
        self.parent = parentQWidget
        self.mouse_changed.connect(self.parent.parent.updateCoords)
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
            oldSize = self.currentQRubberBand.size()
            self.hasRubberBand(lambda: self.currentQRubberBand.setGeometry(QRect(self.originQPoint, eventQMouseEvent.pos()).normalized()))
            newSize = self.currentQRubberBand.size()
            deltaSize = newSize - oldSize

            if not self.insideViewport(eventQMouseEvent, self.parent.scrollArea):
                signx = -1 if eventQMouseEvent.x() < self.originQPoint.x() else 1
                signy = -1 if eventQMouseEvent.y() < self.originQPoint.y() else 1
                self.parent.adjustScrollBars(self.parent.scrollArea, signx * deltaSize.width(), signy * deltaSize.height())

    def insideViewport(self, mouse, scrollArea):
        x = mouse.x()
        y = mouse.y()
        viewport = scrollArea.viewport()
        maxx = viewport.x() + viewport.size().width()
        maxy = viewport.y() + viewport.size().height()

        return (viewport.x() <= x <= maxx) and (viewport.y() <= y <= maxy)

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




