
import sys
from PyQt5 import QtGui, QtCore

from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import *
import sys
from common.lib.clients.qtui.q_custom_text_changing_button import TextChangingButton 


class StretchedLabel(QLabel):
    def __init__(self, *args, **kwargs):
        QLabel.__init__(self, *args, **kwargs)
        self.setMinimumSize(QSize(350, 100))

    def resizeEvent(self, evt):

        font = self.font()
        font.setPixelSize(self.width() * 0.14 - 14)
        self.setFont(font)


class QSRSGui(QFrame):
    def __init__(self, parent=None):
        QWidget.__init__(self, parent)
        self.setFrameStyle(0x0001 | 0x0030)
        self.makeLayout()

    def makeLayout(self):
        layout = QGridLayout()

        shell_font = 'MS Shell Dlg 2'
        title = QLabel('SRS 1762 Oscillator')
        title.setFont(QFont(shell_font, pointSize=16))
        title.setAlignment(QtCore.Qt.AlignCenter)
        freqName = QLabel('Frequency (MHz)')
        freqName.setFont(QFont(shell_font, pointSize=16))
        freqName.setAlignment(QtCore.Qt.AlignCenter)

       
        ampName = QLabel('RF Amp (dB) (Max of 10 dbm)')
        ampName.setFont(QFont(shell_font, pointSize=16))
        ampName.setAlignment(QtCore.Qt.AlignCenter)

                # frequency
        self.spinFreq = QDoubleSpinBox()
        self.spinFreq.setFont(QFont(shell_font, pointSize=16))
        self.spinFreq.setDecimals(8)
        self.spinFreq.setSingleStep(.01)
        self.spinFreq.setValue(5649)

        self.spinFreq.setRange(950, 6000)

        self.spinFreq.setKeyboardTracking(False)


        
        # Amplitude
        self.spinAmp = QDoubleSpinBox()
        self.spinAmp.setFont(QFont(shell_font, pointSize=16))
        self.spinAmp.setDecimals(0)
        self.spinAmp.setSingleStep(1)
        self.spinAmp.setRange(-60, 10)
        self.spinAmp.setValue(-60)
        self.spinAmp.setKeyboardTracking(False)


        #make on off switch
        self.rf_switch = QPushButton('RF on/off')
        self.rf_switch.setMinimumHeight(30)
        self.rf_switch.setMinimumWidth(100)
        self.rf_switch.setMaximumWidth(100)
        self.rf_switch.setCheckable(True)




        #layout 1 row at a time
        layout.addWidget(title,0,1)
        layout.addWidget(freqName,             1, 2)
        layout.addWidget(ampName,              1, 3)
        layout.addWidget(self.spinFreq,             2, 2)
        layout.addWidget(self.spinAmp,              2, 3)


        
        layout.addWidget(self.rf_switch, 1,4)





        #layout.minimumSize()

        self.setLayout(layout)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    icon = QSRSGui()
    icon.show()
    app.exec_()
