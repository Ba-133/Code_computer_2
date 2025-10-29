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
from PMT_gui import PMTGui


class PMT_client(QWidget):

    name = 'PMT Client'

    def __init__(self, reactor, parent=None):
        super(PMT_client, self).__init__()
        self.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        self.reactor = reactor
        self.connect()

    @inlineCallbacks
    def connect(self):
        from labrad.wrappers import connectAsync
        self.password = os.environ['LABRADPASSWORD']
        self.cxn = yield connectAsync('localhost', name = \
                                      'PMT GUI', password=self.password)
        self.artiq = self.cxn.artiq_server
        self.dv = self.cxn.data_vault
        self.c_record = self.cxn.context()

        self.saveFolder = ['', 'zPMT2']
        self.dataSetName = 'PMT Counts'
        self.openDataSet = None
        yield self.connect_data_vault()


        self.differential_mode = False
        self.protection_mode = False
        self.pb_level = 0

        
        self.recording = False
        self.starttime = 0
        # create polling loop
        self.refresher = LoopingCall(self.update_counts)
        self._sample_time_us = 0
        self._num_samples = 10
        self._time_per_data = 0
        yield self.artiq.set_sample_num(self._num_samples)
        yield self.artiq.precompile_pmt()
        yield self.artiq.precompile_differential_mode()

        self.initializeGUI()

    def initializeGUI(self):
        layout = QGridLayout()
        qBox = QGroupBox('PMT')
        subLayout = QGridLayout()
        qBox.setLayout(subLayout)
        layout.addWidget(qBox, 0, 0), returnValue
        self.gui = PMTGui()

        self.gui.count_display.display("OFF")
        init_state = False
        self.gui.on_switch.setChecked(init_state)
        self.gui.on_switch.toggled.connect(lambda status: self.toggle_polling(status))

        init_state = False
        self.gui.record.setChecked(init_state)
        self.gui.record.toggled.connect(lambda status: self.record(status))

        init_state = False
        self.gui.differential.setChecked(init_state)
        self.gui.differential.toggled.connect(lambda status: self.record_differential(status))



        init_state = False
        self.gui.protection_switch.setChecked(init_state)
        self.gui.protection_switch.toggled.connect(lambda status: self.protection(status))


        self.gui.pb_val.setValue(0.0)
        self.gui.pb_val.valueChanged.connect(lambda pb_val = self.gui.pb_val.value() \
                                                 : self.pb_level_changed(pb_val))
        
        subLayout.addWidget(self.gui, 1, 1)
        self.setLayout(layout)
        self.show()





    def pb_level_changed(self, val):
        self.pb_level = val

    @inlineCallbacks
    def protection(self, status):
        self.protection_mode = status
        if status:
            yield self.artiq.set_ttl(18,True)
            yield self.artiq.toggle_dds('urukul1_ch0',True)
        else:
            yield self.artiq.set_ttl(18,False)
            yield self.artiq.toggle_dds('urukul1_ch0',False)
        
    @inlineCallbacks
    def connect_data_vault(self):
        try:
            # reconnect to data vault and navigate to the directory
            yield self.dv.cd(self.saveFolder, True)
            print('Connected: Data Vault')
        except AttributeError:
            self.dv = None
            print('Not Connected: Data Vault')
            
    @inlineCallbacks
    def makeNewDataSet(self, folder, name):
        yield self.dv.cd(folder, True)
        ds = yield self.dv.new('PMT_Counts', [('Elapsed time', 't')], [('PMT Counts', 'Counts', 'Number')])
        
        self.startTime = time.time()
        
        try:
            self.grapher = yield self.client.real_simple_grapher
            self.grapher.plot(ds, 'pmt', False)
        except AttributeError:
            self.grapher = None
            print("no grapher")
        returnValue(name)
            
    @inlineCallbacks
    def update_counts(self):
        """
        Main function that actually gets counts from artiq.
        """
        # get counts
        #import time

        self.sample_time_us = int(1000)
        self.num_samples = int(1)
        #start = time.time()
        #count_list = yield self.artiq.ttl_count_list(self.sample_time_us,self.num_samples)
        count_list = yield self.artiq.ttl_count_list_fast()
        #end = time.time()
        #print('t1',end - start)

        # update display
        mean_counts = np.mean(count_list)
        self.gui.count_display.display(mean_counts)
        #check if protection beam should be enabled
        if mean_counts < self.pb_level and self.protection_mode == False:
            self.protection(True)
        # store data if recording
        if self.recording and not self.differential_mode:
            yield self.dv.add(time.time()-self.starttime, np.mean(count_list))



        if self.differential_mode and not self.recording:
            ttl_name = 17 # Replace with correct TTL line name


            dark_counts_list = yield self.artiq.ttl_count_list_fast_differential_mode()

            # Save to datavault
            total = np.mean(count_list)
            dark = np.mean(dark_counts_list)
            bright = total-dark
            yield self.dv.add(time.time()-self.starttime, total, dark,bright)

    def toggle_polling(self, status):
        if status and (not self.refresher.running):
            # get timing values
            #we sample for 1 ms intervals so this is in counts/ms or kilocounts/sec and average over 10 samples not sure why we average
            poll_interval_s = .001
            self.sample_time_us = int(1000)
            self.num_samples = int(1)
            time_per_data = self.sample_time_us * self.num_samples * 1e-7
            # ensure valid timing
            if (time_per_data > poll_interval_s) or (time_per_data > 1):
                raise Exception("Error: invalid timing.")
            # set up display and start polling
            ###OVERHEAD IS HERE - SET LOWER POLL INTERVAL TO MAKE IT FASTER
            
            self.refresher.start(poll_interval_s, now=True)
        # stop if running
        elif (not status) and (self.refresher.running):
            self.refresher.stop()
            self.gui.count_display.display("OFF")

        


    @inlineCallbacks
    def record(self, status):
        """
        Creates a new dataset to record counts
        tells polling loop to add data to data vault.
        """
        self.recording = status
        # set up datavault
        if self.recording:
            self.starttime = time.time()
            ds = yield self.dv.new('PMT_Counts', [('Elapsed time', 't')], [('PMT Counts', 'Counts', 'Number')])
            try:
                self.grapher = self.cxn.real_simple_grapher
                self.grapher.plot(ds, 'pmt', False)
            except AttributeError:
                self.grapher = None
                print("no grapher")


    @inlineCallbacks
    def record_differential(self, status):
        self.differential_mode = status
        if self.differential_mode:
            self.starttime = time.time()
            
            # Step 2: Set up three plots
            ds = yield self.dv.new('PMT_Differential', [('t', 'num')],[('KiloCounts/sec', 'Total Signal', 'num'),
                                                         ('KiloCounts/sec', 'Background Signal', 'num'),
                                                         ('KiloCounts/sec', 'Differential Signal', 'num')])
            try:
                self.grapher = self.cxn.real_simple_grapher
                # don't know what 'diff' does 
                self.grapher.plot(ds, 'pmt', False)
            except AttributeError:
                self.grapher = None
                print("no grapher")




                
if __name__ == "__main__":
    a = QApplication( sys.argv )
    import qt5reactor
    qt5reactor.install()
    from twisted.internet import reactor  
    client_inst = PMT_client(reactor)
    client_inst.show()
    reactor.run()
