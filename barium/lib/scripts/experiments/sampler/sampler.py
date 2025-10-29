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


class sampler(experiment):

    name = 'Sampler'

    exp_parameters = [('Sampler', 'Cycles'),
                      ('Sampler', 'Measure_Time'),
                      ('Sampler', 'Sequences_Per_Point'),
                      ]
    @classmethod
    def all_required_parameters(cls):
        return cls.exp_parameters
    
    def initialize(self, cxn, context, ident):

        self.ident = ident
        self.cxn = labrad.connect(name = 'sampler')
        self.password = os.environ['LABRADPASSWORD']
        self.artiq = self.cxn.artiq_server

        self.grapher = self.cxn.real_simple_grapher
        self.dv = self.cxn.data_vault
        self.pv = self.cxn.parametervault
        # Define variables to be used
        self.p = self.parameters


        self.time = self.p['Sampler.Measure_Time']
        self.cycles = self.p['Sampler.Cycles']


        # Get contexts for saving the data sets
        self.c_prob = self.cxn.context()
        self.c_hist = self.cxn.context()
        self.set_up_datavault()
       

    def run(self, cxn, context):

        '''
        Main loop ------ the old pulser calls program pulse sequence with the pulse sequence file which
        then pull the required parameters from parameter vault ---- we now retrieve the parameter vault paramaters in
        the experiment file and pass them as arguments to the artiq server and the artiq experiment sequence
        '''

        self.inittime = time.time()
        keys_temp = list(self.p.keys())[:-1]
        params_temp = list(self.p.values())[:-1]
        keys = []
        params = []
        for k in range(len(params_temp)):
            try:
                params.append(float(params_temp[k]))
                keys.append(keys_temp[k])
            except:
                print(k, keys_temp[k], params_temp[k])
        i = 0
        new_start = self.inittime
        total_count = 0
        while (time.time() - self.inittime) <= self.time:
            if self.pause_or_stop():
                break
            mean_pmt_count = 0.0
            self.artiq.program_pulse_sequence("sampler.py", keys, params)

            try:
                counts = self.artiq.get_exp_counts()
                samples = counts[1]

            except:
                print('failed to get voltages')

            

            # If we are in repeat save the data point and rerun the point in the while loop

            for c in range(int(self.cycles)):
                self.dv.add(total_count, samples[c])
                total_count = total_count+1
            new_start =  time.time()
            print('time', time.time() - self.inittime)

            


        


    def set_up_datavault(self):
        # set up folder
        date = datetime.datetime.now()
        year  = str(date.year)
        month = '%02d' % date.month  # Padded with a zero if one digit
        day   = '%02d' % date.day    # Padded with a zero if one digit
        trunk = year + '_' + month + '_' + day
        self.dv.cd(['',year,month,trunk],True)
        dataset = self.dv.new('Sampler',[('Time', 's')], [('Voltage', 'Voltage', 'V')])
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter])

        # Set live plotting
        self.grapher.plot(dataset, 'Laser Monitor', False)



        

if __name__ == '__main__':
    cxn = labrad.connect()
    scanner = cxn.scriptscanner
    exprt = sampler(cxn=cxn)
    ident = scanner.register_external_launch(exprt.name)
    exprt.execute(ident)
