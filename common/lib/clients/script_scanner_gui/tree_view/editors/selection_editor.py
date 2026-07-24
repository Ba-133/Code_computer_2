import sys
from PyQt5.QtWidgets import QMainWindow, QApplication, QPushButton, QWidget, QAction, QTabWidget, QVBoxLayout, QLabel
from PyQt5.QtWidgets import *
from PyQt5 import QtCore, QtGui
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QThread, QObject, pyqtSignal
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QHBoxLayout, QGroupBox, QDialog, QVBoxLayout, QGridLayout
import os
from PyQt5 import uic

import os

basepath =  os.path.dirname(__file__)
path = os.path.join(basepath,"..","..","Views", "SelectionEditor.ui")
base, form = uic.loadUiType(path)

class simple_selection_delegate(QAbstractItemDelegate):
    def __init__(self, parent):
        super(simple_selection_delegate, self).__init__()
        self.parent = parent
        self.parent.uiValue.activated.connect(self.on_new_index)
        
    def setEditorData(self, editor, index):
        node = index.internalPointer()
        if editor == self.parent.uiName or editor == self.parent.uiCollection:
            editor.setText(node.data(index.column()))
        if index.column() == 3:
            for item in node.data(4):
                if self.parent.uiValue.findText(item) == -1:
                    self.parent.uiValue.addItem(item)
            index = self.parent.uiValue.findText(node.data(index.column()))
            self.parent.uiValue.setCurrentIndex(index)
    
    def on_new_index(self, text):
        self.commitData.emit(self.parent.uiValue)
    
    def setModelData(self, editor, model, index):
        if index.column() == 3:
            model.setData(index, QtCore.QVariant(self.parent.uiValue.currentText()))

class SelectionSimpleEditor(base, form):
    EXTRA_TEXT_DEFAULTS = {
        ('MicrowaveRabiFlop', 'Use_138'): 'use channel 2 and 3',
    }

    def __init__(self, parent=None):
        super(SelectionSimpleEditor, self).__init__(parent)
        self.setupUi(self)
        self._dataMapper = QDataWidgetMapper(self)
        self._dataMapper.setItemDelegate(simple_selection_delegate(self))
        self._settings = QSettings('script_scanner_gui',
                                   'selection_property_text')
        self._extra_text_key = None
        self.uiExtraText.setVisible(False)
        self.uiExtraText.textChanged.connect(self.on_extra_text_changed)

    def setModel(self, proxyModel):
        self._proxyModel = proxyModel
        self._dataMapper.setModel(proxyModel.sourceModel())
        self._dataMapper.addMapping(self.uiName, 0)
        self._dataMapper.addMapping(self.uiCollection, 2)
        self._dataMapper.addMapping(self.uiValue, 3)
    
    def setSelection(self, current):
        self.uiValue.clear()
        self.set_extra_text_selection(current)
        parent = current.parent()
        self._dataMapper.setRootIndex(parent)
        self._dataMapper.setCurrentModelIndex(current)

    def set_extra_text_selection(self, current):
        node = current.internalPointer()
        key = (node.data(2), node.data(0))
        self._extra_text_key = key if key in self.EXTRA_TEXT_DEFAULTS else None
        self.uiExtraText.setVisible(self._extra_text_key is not None)
        if self._extra_text_key is None:
            return

        settings_key = '/'.join(self._extra_text_key)
        text = self._settings.value(settings_key,
                                    self.EXTRA_TEXT_DEFAULTS[key],
                                    type=str)
        self.uiExtraText.blockSignals(True)
        self.uiExtraText.setPlainText(text)
        self.uiExtraText.blockSignals(False)

    def on_extra_text_changed(self):
        if self._extra_text_key is None:
            return
        self._settings.setValue('/'.join(self._extra_text_key),
                                self.uiExtraText.toPlainText())
