import labrad
from twisted.internet.defer import inlineCallbacks, returnValue
from common.lib.servers.script_scanner.experiment import experiment

from labrad.units import WithUnit
import numpy as np
from config.multiplexerclient_config import multiplexer_config
import time
import socket
import os
import datetime as datetime


class flourescence_detection(experiment):

    name = 'Flourescence Detection'

    exp_parameters = [('FlourescenceDetection', 'Delay_Time'),
                      ('FlourescenceDetection', 'Collection_Time'),
                      ('FlourescenceDetection', 'Cycles'),
                      ('FlourescenceDetection', 'Num_Pts_to_Avg'),
                      ('FlourescenceDetection', 'Start_Freq'),
                      ('FlourescenceDetection', 'Stop_Freq'),
                      ('FlourescenceDetection', 'Freq_Step')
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
        self.cxn = labrad.connect(name = 'Flourescence Detection')
        self.artiq = self.cxn.artiq_server
        self.laser = self.cxn.software_laser_lock_server2()
        self.grapher = self.cxn.real_simple_grapher
        self.dv = self.cxn.data_vault
        
        # Define variables to be used
        self.p = self.parameters
        self.repeat_num = self.p['FlourescenceDetection.Num_Pts_to_Avg']
        self.col_time = self.p['FlourescenceDetection.Collection_Time']

        self.start_freq = self.p['FlourescenceDetection.Start_Freq']
        self.stop_freq = self.p['FlourescenceDetection.Stop_Freq']
        self.step_freq = self.p['FlourescenceDetection.Freq_Step']
        # Get contexts for saving the data sets
        self.c_prob = self.cxn.context()
        self.set_up_datavault()
       

    def run(self, cxn, context):

        '''
        Main loop ------ the old pulser calls program pulse sequence with the pulse sequence file which
        then pull the required paraemters from parameter vault ---- we now retrieve the parameter vault paramaters in
        the experiment file and pass them as arguments to the artiq server and the artiq experiment sequence
        '''
        freq = np.linspace(float(self.start_freq),float(self.stop_freq),\
                    int((abs(float(self.stop_freq)-float(self.start_freq))/float(self.step_freq)) +1))

        exp_num = 0

        keys_temp = list(self.p.keys())[:-1]
        params_temp = list(self.p.values())[:-1]
        keys = []
        params = []
        num_bins = int(self.col_time*100)

        for k in range(len(params_temp)):
            try:
                params.append(float(params_temp[k]))
                keys.append(keys_temp[k])
            except:
                print(k, keys_temp[k], params_temp[k])
        for f in range(len(freq)):
            #self.laser.set_lock_frequency(float(freq[f]), '450nm')
            time.sleep(3)
            for i in range(int(self.repeat_num)):
                if self.pause_or_stop():
                    return
                mean_pmt_count = 0.0
                self.artiq.program_pulse_sequence("flourescence.py", keys, params)
            
                try:
                    counts = self.artiq.get_exp_counts()
                    pmt_counts = counts[1]

                except:
                    print('failed to get counts')

                try:
                    time_tags = self.artiq.get_exp_time_tags()
                    time_tags=time_tags.tolist()
##                    time_tags = time_tags[:num_bins]
                    while time_tags and time_tags[-1] == 0:
                        time_tags.pop()
                except:
                    print('failed to get counts')
                    
                mean_pmt_count = np.mean(pmt_counts)
            
##            bins = range((num_bins))
            #print(time_tags)
            s = time.time()
            hist, bins = np.histogram(time_tags, bins = num_bins)
            f1 = time.time()
            for i in range(num_bins-1):
                if hist[i] != 0:
                    #if bins[i]> .000193 and bins[i] < .000194:
                    self.dv.add(bins[i], hist[i], context = self.c_prob)
                    exp_num += 1
            f = time.time()
            print(s-f,s-f1,f1-f)
        

    def set_up_datavault(self):
        # set up folder
        date = datetime.datetime.now()
        year  = str(date.year)
        month = '%02d' % date.month  # Padded with a zero if one digit
        day   = '%02d' % date.day    # Padded with a zero if one digit
        trunk = year + '_' + str(month) + '_' + str(day)

        # Open new data sets for prob and saving histogram data
        self.dv.cd(['',year,month,trunk],True, context = self.c_prob)
        dataset = self.dv.new('Flourescence_Detection',[('freq', 'kHz')],[('Counts', 'Counts', 'num')], context = self.c_prob)
        self.grapher.plot(dataset, 'spectrum', False)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_prob)


        # Set live plotting
        self.grapher.plot(dataset, 'bright/dark', False)





if __name__ == '__main__':
    cxn = labrad.connect()
    scanner = cxn.scriptscanner
    exprt = flourescence_detection(cxn=cxn)
    ident = scanner.register_external_launch(exprt.name)
    exprt.execute(ident)
