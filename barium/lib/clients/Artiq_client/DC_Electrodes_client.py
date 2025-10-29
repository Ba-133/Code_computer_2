import threading
import sys
import time
import socket
import os

from PyQt5.QtWidgets import *
from PyQt5 import QtCore, QtGui
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QThread, QObject, pyqtSignal
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QHBoxLayout, QGroupBox, QDialog, QVBoxLayout, QGridLayout

import twisted
from twisted.internet.task import LoopingCall
from twisted.internet import task
from twisted.internet.defer import inlineCallbacks, returnValue

from common.lib.clients.qtui.q_custom_text_changing_button import \
    TextChangingButton
from DC_Electrodes_gui import DACGui





SIGNALID1 = 445572


class DC_Electrodes_Client(QWidget):

    def __init__(self, reactor, parent=None):
        super(DC_Electrodes_Client, self).__init__()
        self.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        self.reactor = reactor
        self.connect()



    @inlineCallbacks
    def connect(self):
        from labrad.wrappers import connectAsync
        self.password = os.environ['LABRADPASSWORD']
        self.cxn = yield connectAsync('localhost', name = \
                                      'DC Electrodes GUI', password=self.password)
        self.piezo1 =  self.cxn.piezo_controller
        self.piezo2 =  self.cxn.piezo_controller3
        self.initializeGUI()

    @inlineCallbacks
    def initializeGUI(self):
        layout = QGridLayout()
        qBox = QGroupBox('DC Electrodes DAC')
        subLayout = QGridLayout()
        qBox.setLayout(subLayout)
        layout.addWidget(qBox, 0, 0), returnValue
        gui = DACGui()



        for i in range(8):
            init_volt = yield self.piezo1.get_voltage(i+1)
            gui.channels[i].dac.setValue(init_volt)
            gui.channels[i].dac.valueChanged.connect(lambda voltage = gui.channels[i].dac.value(), \
                                                     chan = i+1 : self.dacChanged(chan,voltage))

        for i in range(4):
            init_volt = yield self.piezo2.get_voltage(i+1)
            gui.channels[8+i].dac.setValue(init_volt)
            gui.channels[8+i].dac.valueChanged.connect(lambda voltage = gui.channels[8+i].dac.value(), \
                                                         chan = i+1 : self.dacChanged_2(chan,voltage))
          

        for i in range(8):
            init_state = yield self.piezo1.get_output_state(i+1)
            gui.channels[i].on_switch.setChecked(init_state)
            gui.channels[i].on_switch.toggled.connect(lambda state = gui.channels[i].on_switch.isDown(), chan = i+1 \
                        : self.toggleDac(chan, state))


        for i in range(4):
            init_state = yield self.piezo2.get_output_state(i+1)
            gui.channels[8+i].on_switch.setChecked(init_state)
            gui.channels[8+i].on_switch.toggled.connect(lambda state = gui.channels[8+i].on_switch.isDown(), chan = i+1 \
                        : self.toggleDac_2(chan, state))


        
##        gui.reset_switch.clicked.connect(lambda state = gui.reset_switch.isDown() \
##                        : self.resetDac())


        gui.local_switch.toggled.connect(lambda state = gui.local_switch.isDown(), chan = i+1 \
                        : self.setRemote(chan, state))

        gui.local_switch2.toggled.connect(lambda state = gui.local_switch2.isDown(), chan = i+1 \
                        : self.setRemote2(chan, state))
            
        subLayout.addWidget(gui, 1, 1)
        self.setLayout(layout)

        
##        self.show()

        
    @inlineCallbacks
    def dacChanged(self, chan, val):
        yield self.piezo1.set_voltage(chan, val)

    @inlineCallbacks
    def toggleDac(self, chan, state):
        yield self.piezo1.set_output_state(chan, state)

    @inlineCallbacks
    def setRemote(self, chan, state):
        yield self.piezo1.set_remote_state(state)

    @inlineCallbacks
    def dacChanged_2(self, chan, val):
        yield self.piezo2.set_voltage(chan, val)

    @inlineCallbacks
    def toggleDac_2(self, chan, state):
        yield self.piezo2.set_output_state(chan, state)
        
    @inlineCallbacks
    def setRemote2(self, chan, state):
        yield self.piezo2.set_remote_state(state)

        
##    @inlineCallbacks
##    def resetDac(self):
##        yield self.dac.reset_dac()
        
if __name__ == "__main__":
    a = QApplication( sys.argv )
    import qt5reactor
    qt5reactor.install()
    from twisted.internet import reactor  
    client_inst = DC_Electrodes_Client(reactor)
    client_inst.show()
    reactor.run()
