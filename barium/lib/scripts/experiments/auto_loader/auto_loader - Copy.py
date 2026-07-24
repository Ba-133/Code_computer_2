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

class auto_loader(experiment):

    name = 'Auto Loader'

    exp_parameters = []
    

##    try:
##        exp_parameters.extend(main_sequence.all_required_parameters())
##    except:
##        pass


    @classmethod
    def all_required_parameters(cls):
        return cls.exp_parameters
        
    def initialize(self, cxn, context, ident):

        self.ident = ident
        self.wm_p = multiplexer_config.info
        self.cxn = labrad.connect(name = 'Auto Loader')
        self.artiq = self.cxn.artiq_server
        self.windfreak_133 = self.cxn.windfreak_server_1946
        #self.windfreak_138 = self.cxn.windfreak_server_1945
        self.rs =  self.cxn.rs_signal_generator



        self.grapher = self.cxn.real_simple_grapher
        self.dv = self.cxn.data_vault

        self.ion_found = False
        # Define variables to be used
        self.p = []
        self.c_pmt = self.cxn.context()
        self.threshold = -500
        self.set_up_datavault()

    def run(self, cxn, context):

        '''
        Main loop
        '''
        ion_count = 0
        exp_num = 0
        differential_pmt_counts = 0
        while self.ion_found == False:
            
            if self.pause_or_stop():
                break

            try:
                self.sample_time_us = int(50000)
                self.num_samples = int(1)
                count_list = self.artiq.ttl_count_list(self.sample_time_us,self.num_samples)
                start_pmt_counts = np.median(count_list)
            except:
                print('failed to get counts')

            shots = 3
            time.sleep(1)
            for i in range(shots):
                self.artiq.pulse_ttl(8,1000)
                time.sleep(.3)
            time.sleep(0.5)

            self.rs.set_level(-4.0) 
            #time.sleep(2)
            
                        
            try:
                self.sample_time_us = int(50000)
                self.num_samples = int(15)
                count_list = self.artiq.ttl_count_list(self.sample_time_us,self.num_samples)
                baseline_pmt_counts = np.median(count_list)
            except:
                print('failed to get counts')
            

            self.set_windfreak_amplitude(-50)
            time.sleep(1)

            try:
                self.sample_time_us = int(50000)
                self.num_samples = int(15)
                count_list = self.artiq.ttl_count_list(self.sample_time_us,self.num_samples)
                signal_pmt_counts = np.median(count_list)
            except:
                print('failed to get counts')

            ion_check = baseline_pmt_counts-start_pmt_counts
            if ion_check > self.threshold*-1:
                ion_count += 1
            differential_pmt_counts = signal_pmt_counts-baseline_pmt_counts
            print(differential_pmt_counts, ion_count, exp_num)


            self.set_windfreak_amplitude(3)
            time.sleep(.5)

            if differential_pmt_counts < self.threshold:
                print('ion_passed_test_1')
                time.sleep(3)
                try:
                    self.sample_time_us = int(50000)
                    self.num_samples = int(10)
                    count_list = self.artiq.ttl_count_list(self.sample_time_us,self.num_samples)
                    baseline_pmt_counts = np.mean(count_list)
                except:
                    print('failed to get counts')
                

                self.set_windfreak_amplitude(-50)
                time.sleep(1)

                try:
                    self.sample_time_us = int(50000)
                    self.num_samples = int(10)
                    count_list = self.artiq.ttl_count_list(self.sample_time_us,self.num_samples)
                    signal_pmt_counts = np.mean(count_list)
                except:
                    print('failed to get counts')

                differential_pmt_counts = signal_pmt_counts-baseline_pmt_counts
                print(differential_pmt_counts)


                self.set_windfreak_amplitude(3)
                time.sleep(1)
                if differential_pmt_counts < self.threshold:
                    print('ion_passed_test_2')
                    try:
                        self.sample_time_us = int(50000)
                        self.num_samples = int(10)
                        count_list = self.artiq.ttl_count_list(self.sample_time_us,self.num_samples)
                        baseline_pmt_counts = np.mean(count_list)
                    except:
                        print('failed to get counts')
                    

                    self.set_windfreak_amplitude(-50)
                    time.sleep(1)

                    try:
                        self.sample_time_us = int(50000)
                        self.num_samples = int(10)
                        count_list = self.artiq.ttl_count_list(self.sample_time_us,self.num_samples)
                        signal_pmt_counts = np.mean(count_list)
                    except:
                        print('failed to get counts')

                    differential_pmt_counts = signal_pmt_counts-baseline_pmt_counts
                    print(differential_pmt_counts)


                    self.set_windfreak_amplitude(3)
                    time.sleep(1)
                    if differential_pmt_counts < self.threshold:
                        self.ion_found = True
                        print('ion_found')
                        break

            if self.pause_or_stop():
                break
            self.dv.add(exp_num, differential_pmt_counts, context = self.c_pmt)

            #self.rs.set_output(False)
            time.sleep(.3)
            self.rs.set_output(True)
            time.sleep(.3)
            self.rs.set_level(1.0)
            time.sleep(.5)
            # Save freq (kHz) vs counts
            exp_num += 1
            if exp_num > 500:
                break

        self.dv.add(exp_num, differential_pmt_counts, context = self.c_pmt)
        self.set_windfreak_amplitude(3)
        self.rs.set_level(1.0)
        time.sleep(.3)


        
    def set_up_datavault(self):
        # set up folder
        date = datetime.datetime.now()
        year  = str(date.year)
        month = '%02d' % date.month  # Padded with a zero if one digit
        day   = '%02d' % date.day    # Padded with a zero if one digit
        trunk = year + '_' + str(month) + '_' + str(day)

        # Open new data sets for prob and saving histogram data
        self.dv.cd(['',year,month,trunk],True, context = self.c_pmt)
        dataset = self.dv.new('Auto_Loader',[('freq', 'kHz')],[('Counts', 'Counts', 'num')], context = self.c_pmt)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_pmt)


        # Set live plotting
        self.grapher.plot(dataset, 'tickle_sweep', False)


    def set_windfreak_amplitude(self, amp):
        self.windfreak_133.set_power(amp)


if __name__ == '__main__':
    cxn = labrad.connect()
    scanner = cxn.scriptscanner
    exprt = auto_loader(cxn=cxn)
    ident = scanner.register_external_launch(exprt.name)
    exprt.execute(ident)
