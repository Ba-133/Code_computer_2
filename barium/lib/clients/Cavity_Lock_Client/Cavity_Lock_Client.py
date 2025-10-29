import threading
import sys
import time
import socket
import os
import numpy as np 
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
from CavityLockGui import CavityLockGui

SIGNALID1 = 501912

class Cavity_Lock_Client(QWidget):

    name = 'Cavity Lock Client'

    def __init__(self, reactor, parent=None):
        super(Cavity_Lock_Client, self).__init__()
        self.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        self.reactor = reactor
        self.connect()

    @inlineCallbacks
    def connect(self):
        from labrad.wrappers import connectAsync
        self.password = os.environ['LABRADPASSWORD']
        self.cxn = yield connectAsync('localhost', name = \
                                      'PMT GUI', password=self.password)
        self.rigol = self.cxn.rigol_scope_server
        self.rigol.select_device()
        self.piezo = self.cxn.piezo_controller2
        self.lock_server = self.cxn.cavity_lock_server
        self.c_record = self.cxn.context()
        self.amplitudes = [0] * 50
        self.count = 0
        self.lock_state = False

        self.initializeGUI()

    @inlineCallbacks
    def initializeGUI(self):
        layout = QGridLayout()
        qBox = QGroupBox('PMT')
        subLayout = QGridLayout()
        qBox.setLayout(subLayout)
        layout.addWidget(qBox, 0, 0), returnValue
        self.gui = CavityLockGui()



        init_state = yield self.lock_server.get_lock_state()
        self.gui.lock_switch.setChecked(init_state)
        self.gui.lock_switch.toggled.connect(lambda status: self.set_lock(status))


        init_voltage = yield self.lock_server.get_dac_voltage()
        self.gui.spinDacVoltage.setValue(init_voltage)        
        self.gui.spinDacVoltage.valueChanged.connect(lambda voltage = self.gui.spinDacVoltage.value(), \
                                                    chan = 3 : self.voltageChanged(voltage, chan))

        
        init_rails = yield self.lock_server.get_rails()
        self.gui.spinLowRail.setValue(init_rails[1])
        self.gui.spinLowRail.valueChanged.connect(lambda lowrail = self.gui.spinLowRail.value(), \
                                               chan = 3  : self.lowRailChanged(lowrail))

        self.gui.spinHighRail.setValue(init_rails[0])
        self.gui.spinHighRail.valueChanged.connect(lambda highrail = self.gui.spinHighRail.value(), \
                                                chan = 3 : self.highRailChanged(highrail))

        init_step = yield self.lock_server.get_step()
        self.gui.spinStep.setValue(init_step)
        self.gui.spinStep.valueChanged.connect(lambda step = self.gui.spinStep.value(), \
                                               chan = 3  : self.stepChanged(step))
        
        subLayout.addWidget(self.gui, 1, 1)
        self.setLayout(layout)
        self.show()

        
        self.set_signal_listeners()





    @inlineCallbacks
    def set_signal_listeners(self):
        yield self.lock_server.signal__voltage_changed(SIGNALID1)
        yield self.lock_server.addListener(listener = self.updateAmplitude, source = None, ID = SIGNALID1)

    @inlineCallbacks
    def updateAmplitude(self, c, signal):
        formatted_text = f"{signal[2]:.5f}" 
        self.gui.Amp.setText(formatted_text)
        self.gui.canvas.update_plot(signal[0],signal[1])
        voltage = yield self.lock_server.get_dac_voltage()
        self.gui.voltage.setText(str(voltage)[0:5])

            
    @inlineCallbacks
    def voltageChanged(self, voltage,chan):
        yield self.lock_server.set_dac_voltage(float(voltage))
        
    @inlineCallbacks
    def lowRailChanged(self, value):
        yield self.lock_server.set_low_rail(value)

    @inlineCallbacks
    def highRailChanged(self, value):
        yield self.lock_server.set_high_rail(value)

    @inlineCallbacks
    def stepChanged(self, value):
        yield self.lock_server.set_step(value)
        
    @inlineCallbacks
    def set_lock(self, state):
        yield self.lock_server.lock_channel(state)




if __name__ == "__main__":
    a = QApplication( sys.argv )
    import qt5reactor
    qt5reactor.install()
    from twisted.internet import reactor  
    client_inst = Cavity_Lock_Client(reactor)
    client_inst.show()
    reactor.run()
