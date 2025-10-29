import labrad
from twisted.internet.defer import inlineCallbacks, returnValue
from common.lib.servers.script_scanner.experiment import experiment
from barium.lib.scripts.artiq_sequences.sequence_parameters.LineScanSub import LineScanSub as main_sequence

from labrad.units import WithUnit
import numpy as np
from config.multiplexerclient_config2 import multiplexer_config
import time
import socket
import os
import datetime as datetime


class laser_stability_monitor(experiment):

    name = 'Laser Monitor'
    exp_parameters = [('LaserMonitor', 'WM_Channel'),
                      ('LaserMonitor', 'Measure_Time'),
                      ]


    try:
        exp_parameters.extend(main_sequence.all_required_parameters())
    except:
        pass

    @classmethod
    def all_required_parameters(cls):
        return cls.exp_parameters


    def initialize(self, cxn, context, ident):

        self.ident = ident
        self.wm_p = multiplexer_config.info
        self.ip = multiplexer_config.ip
        self.password = os.environ['LABRADPASSWORD']
        self.cxnwlm = labrad.connect(self.ip,
                                     name=socket.gethostname() + " Laser Monitor",
                                     password=os.environ['LABRADPASSWORD'])
        self.cxn = labrad.connect(name = 'Laser Monitor')
        self.wlm = self.cxnwlm.multiplexerserver

        self.grapher = self.cxn.real_simple_grapher
        self.dv = self.cxn.data_vault
        self.pv = self.cxn.parametervault
        # Define variables to be used
        self.p = self.parameters

        # Get contexts for saving the data sets
        self.c_prob = self.cxn.context()
        self.c_hist = self.cxn.context()
        self.set_up_datavault()
        self.chan = self.p['LaserMonitor.WM_Channel']
        self.time = self.p['LaserMonitor.Measure_Time']

        self.laser = int(self.chan)


    def run(self, cxn, context):

        '''
        Main loop ------ the old pulser calls program pulse sequence with the pulse sequence file which
        then pull the required parameters from parameter vault ---- we now retrieve the parameter vault paramaters in
        the experiment file and pass them as arguments to the artiq server and the artiq experiment sequence
        '''




        
        self.inittime = time.time()
        self.initfreq = self.wlm.get_frequency(self.laser)
        
        self.dv.add_parameter('Initial Frequency',self.initfreq)
        self.dv.add_parameter('WM Channel',self.laser)
        while (time.time() - self.inittime) <= self.time:
            should_stop = self.pause_or_stop()
            if should_stop:
                break
            freq = self.wlm.get_frequency(self.laser)
            
            try:
                self.dv.add(time.time() - self.inittime, 1e6*(self.initfreq - freq))
            except:
                pass
            #progress = float(time.time() - self.inittime)/self.p.LaserMonitor.measuretime['s']
            #self.sc.script_set_progress(self.ident, progress)

        


    def set_up_datavault(self):
        # set up folder
        date = datetime.datetime.now()
        year  = str(date.year)
        month = '%02d' % date.month  # Padded with a zero if one digit
        day   = '%02d' % date.day    # Padded with a zero if one digit
        trunk = year + '_' + str(month) + '_' + str(day)

        # Open new data sets for prob and saving histogram data
        self.dv.cd(['',year,month,trunk],True, context = self.c_prob)
        dataset = self.dv.new('Laser Monitor',[('Time', 's')], [('Frequency Deviation', 'Frequency', 'MHz')])
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter])

        # Set live plotting
        self.grapher.plot(dataset, 'Laser Monitor', False)


    def finalize(self, cxn, context):
        self.cxnwlm.disconnect()




        
if __name__ == '__main__':
    cxn = labrad.connect()
    scanner = cxn.scriptscanner
    exprt = laser_stability_monitor(cxn=cxn)
    ident = scanner.register_external_launch(exprt.name)
    exprt.execute(ident)
