
import sys
from PyQt5 import QtGui, QtCore

from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import *
import sys
from common.lib.clients.qtui.q_custom_text_changing_button import TextChangingButton 
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class MatplotlibCanvas(FigureCanvas):
    def __init__(self, parent=None):
        # Create a Matplotlib figure
        self.fig = Figure()
        self.ax = self.fig.add_subplot(111)  # Add a single subplot

        super().__init__(self.fig)  # Initialize the canvas with the figure
        self.setParent(parent)
        # Initial plot data
        (self.line,) = self.ax.plot([], [], lw=5)
        self.ax.set_ylim(-.25,.25)
        self.ax.set_xlim(-.025,.025)


    def update_plot(self, x_data,y_data):
        #self.y_data = self.y_data[1:] + [new_value]  # Shift data
        self.line.set_data(x_data,y_data)
        self.draw()

        
class TextChangingButton(TextChangingButton):
    def __init__(self, button_text=None, parent=None):
       super(TextChangingButton, self).__init__(button_text, parent)
       self.setMaximumHeight(50)

       
class StretchedLabel(QLabel):
    def __init__(self, *args, **kwargs):
        QLabel.__init__(self, *args, **kwargs)
        self.setMinimumSize(QSize(350, 100))

    def resizeEvent(self, evt):

        font = self.font()
        font.setPixelSize(self.width() * 0.14 - 14)
        self.setFont(font)

        
class CavityLockGui(QFrame):
    """
    GUI for a single AD5372 DAC channel (Zotino).
    """

    def __init__(self, name=None, parent=None):
        QWidget.__init__(self, parent)
        self.name = name
        self.setFrameStyle(0x0001 | 0x0030)
        self.setMaximumSize(1200, 2000)
        self.makeLayout()
        self.setGeometry(0,0, 600,800)

    def makeLayout(self):
        layout = QGridLayout(self)
        
        self.canvas = MatplotlibCanvas(self)
        self.canvas.setMinimumHeight(400)
        layout.addWidget(self.canvas)
        
        shell_font = 'MS Shell Dlg 2'

        # frequency
        self.Amp = QLabel('amplitude')
        self.Amp.setFont(QFont(shell_font,pointSize=64))
        self.Amp.setAlignment(QtCore.Qt.AlignCenter)
        self.Amp.setStyleSheet('color: blue')

        # voltage
        self.voltage = QLabel('voltage')
        self.voltage.setFont(QFont(shell_font,pointSize=48))
        self.voltage.setAlignment(QtCore.Qt.AlignCenter)
        self.voltage.setStyleSheet('color: black')
        
        # buttons
        #dac voltage  label
        setDacVoltage = QLabel(' Set Dac Voltage')
        setDacVoltage.setFont(QtGui.QFont(shell_font, pointSize=12))
        setDacVoltage.setAlignment(QtCore.Qt.AlignCenter)

        # set dac voltage
        self.spinDacVoltage = QDoubleSpinBox()
        self.spinDacVoltage.setMinimumHeight(50)
        self.spinDacVoltage.setFont(QFont(shell_font, pointSize=12))
        self.spinDacVoltage.setDecimals(3)
        self.spinDacVoltage.setSingleStep(.001)
        self.spinDacVoltage.setRange(0 , 100)
        self.spinDacVoltage.setKeyboardTracking(False)



        #rails  label
        lowRail = QLabel('Low Rail')
        lowRail.setFont(QFont(shell_font, pointSize=12))
        lowRail.setAlignment(QtCore.Qt.AlignCenter)


        # low rail
        self.spinLowRail = QDoubleSpinBox()
        self.spinLowRail.setFont(QFont(shell_font, pointSize=12))
        self.spinLowRail.setDecimals(3)
        self.spinLowRail.setSingleStep(.001)
        self.spinLowRail.setRange(0 , 100)
        self.spinLowRail.setKeyboardTracking(False)

        #high rails  label
        highRail = QLabel('High Rail')
        highRail.setFont(QFont(shell_font, pointSize=12))
        highRail.setAlignment(QtCore.Qt.AlignCenter)


        # high rail
        self.spinHighRail = QDoubleSpinBox()
        self.spinHighRail.setFont(QFont(shell_font, pointSize=12))
        self.spinHighRail.setDecimals(3)
        self.spinHighRail.setSingleStep(.001)
        self.spinHighRail.setRange(0 , 100)
        self.spinHighRail.setKeyboardTracking(False)


        #high rails  label
        step = QLabel('Step Size')
        step.setFont(QFont(shell_font, pointSize=12))
        step.setAlignment(QtCore.Qt.AlignCenter)


        # high rail
        self.spinStep = QDoubleSpinBox()
        self.spinStep.setFont(QFont(shell_font, pointSize=12))
        self.spinStep.setDecimals(3)
        self.spinStep.setSingleStep(.001)
        self.spinStep.setRange(0 , 100)
        self.spinStep.setKeyboardTracking(False)

        
        self.lock_switch = TextChangingButton(('locked','unlocked'))
        self.lock_switch.setFont(QFont('MS Shell Dlg 2', pointSize=10))
        self.lock_switch.setMinimumHeight(50)

        
        # add widgets to layout
        layout.addWidget(self.Amp, 1, 0)
        layout.addWidget(setDacVoltage, 3,0)
        layout.addWidget(self.spinDacVoltage, 4,0)
        layout.addWidget(self.voltage, 5,0)
        layout.addWidget(self.lock_switch, 6,0)
        layout.addWidget(highRail, 7,0)
        layout.addWidget(self.spinHighRail, 8,0)
        layout.addWidget(lowRail, 9,0)
        layout.addWidget(self.spinLowRail, 10,0)
        layout.addWidget(step, 11,0)        
        layout.addWidget(self.spinStep, 12,0)
        layout.addWidget(self.lock_switch, 13,0)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    icon = CavityLockGui()
    icon.show()
    app.exec_()
