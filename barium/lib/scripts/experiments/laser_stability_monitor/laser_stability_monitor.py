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
   #493nm is channel 4 and 650nm is channel 10
    name = 'Laser Monitor'
    exp_parameters = [('LaserMonitor', 'WM_Channel_1'),
                      ('LaserMonitor', 'WM_Channel_2'),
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
        self.ip = multiplexer_config.ip_1
        self.ip_new = multiplexer_config.ip_2
        self.password = os.environ['LABRADPASSWORD']

        # Connections to WLM 1
        self.cxnwlm = labrad.connect(
            self.ip,
            name=socket.gethostname() + " Laser Monitor",
            password=self.password
        )
        self.cxn = labrad.connect(name='Laser Monitor')
        self.wlm = self.cxnwlm.multiplexerserver
        self.grapher = self.cxn.real_simple_grapher

        # Connections to WLM 2
        self.cxnwlm_new = labrad.connect(
            self.ip_new,
            name=socket.gethostname() + " Laser Monitor",
            password=self.password
        )
        self.cxn_new = labrad.connect(name='Laser Monitor')
        self.wlm_new = self.cxnwlm_new.multiplexerserver
        self.grapher_new = self.cxn_new.real_simple_grapher

        # Servers
        self.dv = self.cxn.data_vault
        self.dv2 = self.cxn_new.data_vault
        self.pv = self.cxn.parametervault

        # Experiment parameters
        self.p = self.parameters

        # Contexts for DataVault
        self.c_prob = self.cxn.context()
        self.c_hist = self.cxn.context()
        
        self.c_prob_new = self.cxn_new.context()
        self.c_hist_new = self.cxn_new.context()
        # Set up dataset (uses self.p and self.c_prob)
        self.set_up_datavault()

        # Read parameters
        self.laser1 = int(self.p['LaserMonitor.WM_Channel_1'])
        self.laser2 = int(self.p['LaserMonitor.WM_Channel_2'])

        # If Measure_Time is a WithUnit, use ['s']
        self.time = self.p['LaserMonitor.Measure_Time']  # or drop ['s'] if already plain seconds



    def run(self, cxn, context):

        '''
        Main loop ------ the old pulser calls program pulse sequence with the pulse sequence file which
        then pull the required parameters from parameter vault ---- we now retrieve the parameter vault paramaters in
        the experiment file and pass them as arguments to the artiq server and the artiq experiment sequence
        '''




        
        self.inittime = time.time()
        self.initfreq1 = self.wlm.get_frequency(self.laser1)
        self.initfreq2 = self.wlm_new.get_frequency(self.laser2)
        self.dv.add_parameter('Initial Frequency 1',self.initfreq1)
        self.dv.add_parameter('Initial Frequency 2',self.initfreq2)
        self.dv.add_parameter('WM Channel 1',self.laser1)
        self.dv.add_parameter('WM Channel 2',self.laser2)
        while (time.time() - self.inittime) <= self.time:
            should_stop = self.pause_or_stop()
            if should_stop:
                break
            freq1 = self.wlm.get_frequency(self.laser1)
            freq2 = self.wlm_new.get_frequency(self.laser2)
            #print("freq1 =", freq1, "   freq2 =", freq2)
            
            try:
                self.dv.add(time.time() - self.inittime, 1e6*(self.initfreq1 - freq1))
                self.dv2.add(time.time() - self.inittime, 1e6*(self.initfreq2 - freq2))
                #self.dv.add(time.time() - self.inittime,[1e6*(self.initfreq1 - freq1),1e6*(self.initfreq2 - freq2)],context=self.c_prob)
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
        print(dataset)
        self.grapher.plot(dataset, 'Laser Monitor', False)
        
        self.dv2.cd(['',year,month,trunk],True, context = self.c_prob)
        dataset2 = self.dv2.new('Laser Monitor',[('Time', 's')], [('Frequency Deviation', 'Frequency', 'MHz')])
        print(dataset2)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter])

        # Set live plotting
        self.grapher.plot(dataset2, 'Laser Monitor', False)


    def finalize(self, cxn, context):
        self.cxnwlm.disconnect()




        
if __name__ == '__main__':
    cxn = labrad.connect()
    scanner = cxn.scriptscanner
    exprt = laser_stability_monitor(cxn=cxn)
    ident = scanner.register_external_launch(exprt.name)
    exprt.execute(ident)

