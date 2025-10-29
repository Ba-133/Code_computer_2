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
from SRS_gui import QSRSGui



SIGNALID1 = 445567

class SRS_client(QWidget):
    def __init__(self, reactor, parent=None):
        super(SRS_client, self).__init__()
        self.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        self.reactor = reactor
        self.channel = {}
        self.channel_GUIs = {}
        self.connect()

    @inlineCallbacks
    def connect(self):
        """Creates an Asynchronous connection to the wavemeter computer and
        connects incoming signals to relavent function
        """
        from labrad.wrappers import connectAsync
        self.password = os.environ['LABRADPASSWORD']
        self.cxn = yield connectAsync('flexo', name = socket.gethostname()\
                            + 'SRS Gui', password=self.password)
        self.reg = self.cxn.registry
        self.server = self.cxn.srs_server

        #self.set_up_channels()
        self.initializeGUI()

       
    @inlineCallbacks
    def initializeGUI(self):
        layout = QGridLayout()
        qBox = QGroupBox('SRS Gui')
        subLayout = QGridLayout()
        qBox.setLayout(subLayout)
        layout.addWidget(qBox, 0, 0), returnValue



        gui = QSRSGui()
        init_freq = yield self.server.get_freq()
        print(init_freq)
        gui.spinFreq.setValue(float(init_freq)/1e6)


        gui.spinFreq.valueChanged.connect(lambda freqA = gui.spinFreq.value()\
                                               : self.rf_freq_A(freqA))

        init_state = yield self.server.is_rf_on()
        print(init_state)
        gui.rf_switch.setChecked(bool(int(init_state)))
        gui.rf_switch.clicked.connect(lambda stateA = gui.rf_switch.isDown()\
                                           : self.rf_output_A(stateA))
        
        init_amp = yield self.server.get_power()
        gui.spinAmp.setValue(float(init_amp))
        gui.spinAmp.valueChanged.connect(lambda powerA = gui.spinAmp.value()\
                                               : self.rf_pow_A(powerA))
                   

        subLayout.addWidget(gui, 1, 1)
        self.setLayout(layout)
        self.show()

    @inlineCallbacks
    def rf_pow_A(self, num):
        yield self.server.set_power(num)

    @inlineCallbacks
    def rf_freq_A(self, num):
        yield self.server.set_freq(num)

    @inlineCallbacks
    def rf_output_A(self,state):
        yield self.server.rf_output(bool(state))

    @inlineCallbacks
    def is_rf_A_on(self):
        state= yield self.server.is_rf_on()
        returnValue(state)




        
    
    


if __name__ == "__main__":
    a = QApplication( [] )
    import qt5reactor
    qt5reactor.install()
    from twisted.internet import reactor  
    client_inst = SRS_client(reactor)
    client_inst.show()
    reactor.run()
