import sys
from PyQt5.QtWidgets import QMainWindow, QApplication, QPushButton, QWidget, QAction, QTabWidget, QVBoxLayout, QLabel
from PyQt5.QtWidgets import *
from PyQt5 import QtCore, QtGui
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QThread, QObject, pyqtSignal
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QHBoxLayout, QGroupBox, QDialog, QVBoxLayout, QGridLayout
import sys




        
# Creating tab widgets
class Trap_client(QWidget):
    def __init__(self, reactor, parent=None):
            super(Trap_client, self).__init__()
            self.setWindowState(Qt.WindowMaximized)

            self.layout = QGridLayout(self)

            pmtwidget = self.makePMTWidget(reactor)
            pmtwidget.setFixedWidth(500)
            pmtwidget.setFixedHeight(400)
            self.layout.addWidget(pmtwidget,0,0,QtCore.Qt.AlignBottom)


            pmtwidget_2 = self.makePMTWidget_2(reactor)
            pmtwidget_2.setFixedWidth(500)
            pmtwidget_2.setFixedHeight(400)
            self.layout.addWidget(pmtwidget_2,1,0,QtCore.Qt.AlignRight)
            self.layout.addWidget(self.makeRFWidget(reactor),0,0,QtCore.Qt.AlignTop)
            self.layout.addWidget(self.makeDACWidget(reactor),0,1,QtCore.Qt.AlignLeft)
            self.layout.addWidget(self.makeDCElectrodeWidget(reactor),1,1,QtCore.Qt.AlignLeft)



            # Add tabs to widget
            self.setLayout(self.layout)
            self.show()


    def makeDACWidget(self, reactor):
        from artiq_dac_client import DAC_client
        dac = DAC_client(reactor)
        return dac

    def makeRFWidget(self, reactor):
        from RF_client import RF_client 
        rf = RF_client(reactor)
        return rf

    def makePMTWidget(self, reactor):
        from PMT_client import PMT_client 
        pmt = PMT_client(reactor)
        return pmt

    def makePMTWidget_2(self, reactor):
        from PMT_client_2 import PMT_client_2 
        pmt_2 = PMT_client_2(reactor)
        return pmt_2
    
    def makeDCElectrodeWidget(self, reactor):
        from DC_Electrodes_client import DC_Electrodes_Client 
        dc = DC_Electrodes_Client(reactor)
        return dc

    
if __name__ == '__main__':
    a = QApplication( sys.argv )
    import qt5reactor
    qt5reactor.install()
    from twisted.internet import reactor  
    client_inst = Trap_client(reactor)
    client_inst.show()
    reactor.run()
