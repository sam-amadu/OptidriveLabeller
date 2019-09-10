from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *


class ImageViewer(QGraphicsView):
    def __init__(self, parent):
        super().__init__()

        self.released = False
        self.parent = parent
        self.scene = QGraphicsScene()
        self.setScene(self.scene)
        self.setMouseTracking(True)

        self.undoStack = QUndoStack(self)

    def createMenus(self, menubar):
        fileMenu = QMenu("&File", self)
        fileMenu.addAction(self.openAct)
        fileMenu.addAction(self.saveAct)

        editMenu = QMenu("&Edit", self)
        editMenu.addAction(self.undoAction)
        editMenu.addAction(self.redoAction)

        menubar.addMenu(fileMenu)
        menubar.addMenu(editMenu)

    def createActions(self):
        self.openAct = QAction("&Open...", self, shortcut="Ctrl+O", triggered=self.open)
        self.saveAct = QAction("&Save...", self, shortcut="Ctrl+S", triggered=self.save)

        self.undoAction = self.undoStack.createUndoAction(self, self.tr("&Undo"))
        self.undoAction.setShortcuts(QKeySequence(Qt.CTRL + Qt.Key_Z))
        self.redoAction = self.undoStack.createRedoAction(self, self.tr("&Redo"))
        self.redoAction.setShortcuts(QKeySequence(Qt.CTRL + Qt.Key_Y))

    def open(self):
        options = QFileDialog.Options()
        fileName, _ = QFileDialog.getOpenFileName(self, 'QFileDialog.getOpenFileName()', '',
                                                  'Images (*.tiff *.tif *.png *.jpeg *.jpg *.bmp *.gif)', options=options)
        self.openFile(fileName)

    def openFile(self, fileName):
        if fileName:
            self.scene.clear()
            image = QImage(fileName)
            if image.isNull():
                QMessageBox.information(self, "Image Viewer", "Cannot load %s." % fileName)
                return

            pixmap = QPixmap.fromImage(image)
            self.scene.addPixmap(pixmap)

    def save(self):
        options = QFileDialog.Options()
        fileName, _ = QFileDialog.getSaveFileName(self, 'QFileDialog.getSaveFileName()', '',
                                                  'Images (*.tiff *.tif *.png *.jpeg *.jpg *.bmp *.gif)',
                                                  options=options)
        items = self.scene.items()
        if len(items) != 0:
            for item in items:
                if isinstance(item, QPixmap):
                    toSave = self.imageLabel.pixmap().scaled(self.imageLabel.width(), self.imageLabel.height())
                    toSave = toSave.toImage()
                    toSave.save(fileName)

    def updateActions(self):
        self.zoomInAct.setEnabled(not self.fitToWindowAct.isChecked())
        self.zoomOutAct.setEnabled(not self.fitToWindowAct.isChecked())
        self.normalSizeAct.setEnabled(not self.fitToWindowAct.isChecked())

    def contextMenuEvent(self, event):
        cmenu = QMenu(self)

        cmenu.addAction(self.saveAct)
        cmenu.addAction(self.openAct)
        action = cmenu.exec_(self.mapToGlobal(event.pos()))

    def mousePressEvent(self, eventQMouseEvent):
        if eventQMouseEvent.button() & Qt.LeftButton:
            self.released = False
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
            if not self.released:
                self.currentQRubberBand.setGeometry(QRect(self.originQPoint, eventQMouseEvent.pos()).normalized())

    def mouseReleaseEvent(self, eventQMouseEvent):
        if eventQMouseEvent.button() & Qt.LeftButton:
            item = self.scene.itemAt(eventQMouseEvent.localPos(), QTransform())

            currentQRect = self.currentQRubberBand.geometry()
            self.currentQRubberBand.deleteLater()
            cropQPixmap = self.scene.items()[0].pixmap().copy(currentQRect)

            self.scene.clear()
            self.scene.addPixmap(cropQPixmap)
            self.updateFields(cropQPixmap.width(), cropQPixmap.height())
            self.released = True

    def updateFields(self, width, height):
        self.parent.setHeight(height)
        self.parent.setWidth(width)



