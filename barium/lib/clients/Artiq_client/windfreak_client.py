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
from windfreak_gui import WindFreakGui





SIGNALID1 = 445572


class WindFreak_client(QWidget):

    def __init__(self, reactor, parent=None):
        super(WindFreak_client, self).__init__()
        self.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        self.reactor = reactor
        self.connect()



    @inlineCallbacks
    def connect(self):
        from labrad.wrappers import connectAsync
        self.password = os.environ['LABRADPASSWORD']
        self.cxn = yield connectAsync('localhost', name = \
                                      'WindFreak', password=self.password)
        self.wf =  self.cxn.windfreak_server
        self.channel =  0
        self.setup()
        self.initializeGUI()

        
    @inlineCallbacks
    def setup(self):
        yield self.wf.set_reference()
        yield self.wf.set_reference_freq()
        
    @inlineCallbacks
    def initializeGUI(self):
        layout = QGridLayout()
        qBox = QGroupBox('Windfreak')
        subLayout = QGridLayout()
        qBox.setLayout(subLayout)
        layout.addWidget(qBox, 0, 0), returnValue
        gui = WindFreakGui()


        yield self.wf.set_channel(0)
        self.channel = 0
        init_freqA = yield self.wf.read_freq()
        gui.channels[0].freq.setValue(float(init_freqA))
        gui.channels[0].freq.valueChanged.connect(lambda freq = gui.channels[0].freq.value() \
                                                     : self.wfFreqChangedA(freq))

        init_ampA = yield self.wf.read_power()
        gui.channels[0].amp.setValue(float(init_ampA))
        gui.channels[0].amp.valueChanged.connect(lambda amp = gui.channels[0].amp.value() \
                                                 : self.wfAmpChangedA(amp))


        init_stateA = yield self.wf.read_output()
        gui.channels[0].on_switch.setChecked(bool(int(init_stateA)))
        gui.channels[0].on_switch.toggled.connect(lambda state = gui.channels[0].on_switch.isDown() \
                 : self.toggleRFA(state))

        yield self.wf.set_channel(1)
        self.channel = 1
        init_freqB = yield self.wf.read_freq()
        gui.channels[1].freq.setValue(float(init_freqB))
        gui.channels[1].freq.valueChanged.connect(lambda freq = gui.channels[1].freq.value() \
                                                     : self.wfFreqChangedB(freq))

        init_ampB = yield self.wf.read_power()
        gui.channels[1].amp.setValue(float(init_ampB))
        gui.channels[1].amp.valueChanged.connect(lambda amp = gui.channels[1].amp.value() \
                                                 : self.wfAmpChangedB(amp))


        init_stateB = yield self.wf.read_output()
        gui.channels[1].on_switch.setChecked(bool(int(init_stateB)))
        gui.channels[1].on_switch.toggled.connect(lambda state = gui.channels[1].on_switch.isDown() \
                 : self.toggleRFB(state))       


        subLayout.addWidget(gui, 1, 1)
        self.setLayout(layout)
        self.show()

    @inlineCallbacks
    def wfFreqChangedA(self, val):
        if self.channel == 0:
            yield self.wf.set_freq(val)
        else:
            yield self.wf.set_channel(0)
            yield self.wf.set_freq(val)
            self.channel=0
        
    @inlineCallbacks
    def wfAmpChangedA(self, val):
        if self.channel == 0:
            yield self.wf.set_power(val)
        else:
            yield self.wf.set_channel(0)
            yield self.wf.set_power(val)
            self.channel=0

        
    @inlineCallbacks
    def toggleRFA(self, state):
        if self.channel == 0:
            yield self.wf.set_output(state)
        else:
            yield self.wf.set_channel(0)
            yield self.wf.set_output(state)
            self.channel=0


    @inlineCallbacks
    def wfFreqChangedB(self, val):
        if self.channel == 1:
            yield self.wf.set_freq(val)
        else:
            yield self.wf.set_channel(1)
            yield self.wf.set_freq(val)
            self.channel=1
        
    @inlineCallbacks
    def wfAmpChangedB(self, val):
        if self.channel == 1:
            yield self.wf.set_power(val)
        else:
            yield self.wf.set_channel(1)
            yield self.wf.set_power(val)
            self.channel=1

        
    @inlineCallbacks
    def toggleRFB(self, state):
        if self.channel == 1:
            yield self.wf.set_output(state)
        else:
            yield self.wf.set_channel(1)
            yield self.wf.set_output(state)
            self.channel=1

            
if __name__ == "__main__":
    a = QApplication( sys.argv )
    import qt5reactor
    qt5reactor.install()
    from twisted.internet import reactor  
    client_inst = WindFreak_client(reactor)
    client_inst.show()
    reactor.run()
