import labrad
from twisted.internet.defer import inlineCallbacks, returnValue
from common.lib.servers.script_scanner.experiment import experiment
from barium.lib.scripts.artiq_sequences.sequence_parameters.LineScanSub import LineScanSub as main_sequence

from labrad.units import WithUnit
import numpy as np
from config.multiplexerclient_config import multiplexer_config
import time
import socket
import os
import datetime as datetime


class line_scan(experiment):

    name = 'Line Scan'
    exp_parameters = [('LineScan', 'Sequences_Per_Point'),
                      ('LineScan', 'Start_Frequency'),
                      ('LineScan', 'Stop_Frequency'),
                      ('LineScan', 'Frequency_Step'),
                      ('LineScan', 'dc_threshold'),
                      ('LineScan', 'RF_Amplitude'),
                      ('LineScan', 'exps_to_average'),
                      ('LineScan', 'Mode'),
                      ('LineScan', 'Recool_Frequency'),
                      ('LineScan', 'Recool_Power'),
                      ('LineScan', 'Duration'),
                      ('LineScan', 'Wait_Duration')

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
        self.cxn = labrad.connect(name = 'LineScan')
        self.password = os.environ['LABRADPASSWORD']
        self.artiq = self.cxn.artiq_server
        self.windfreak = self.cxn.windfreak_server_1945
        self.windfreak2 = self.cxn.windfreak_server_1946

        self.grapher = self.cxn.real_simple_grapher
        self.dv = self.cxn.data_vault
        self.pv = self.cxn.parametervault
        # Define variables to be used
        self.p = self.parameters
        self.cycles = self.p['LineScan.Sequences_Per_Point']
        self.averages = self.p['LineScan.exps_to_average']
        
        self.start_frequency = self.p['LineScan.Start_Frequency']
        self.stop_frequency = self.p['LineScan.Stop_Frequency']
        self.step_frequency = self.p['LineScan.Frequency_Step']

        self.mode = self.p['LineScan.Mode']

        self.rf_amp = self.p['LineScan.RF_Amplitude']

        self.dc_thresh = self.p['LineScan.dc_threshold']
        
        self.recool_freq = self.p['LineScan.Recool_Frequency']
        self.recool_amp = self.p['LineScan.Recool_Power']


        self.disc = self.pv.get_parameter('StateReadout','state_readout_threshold')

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


        freq = np.linspace(float(self.start_frequency),float(self.stop_frequency),\
                    int((abs(float(self.stop_frequency)-float(self.start_frequency))/float(self.step_frequency)) +1))

        self.set_windfreak_chan(1)
        time.sleep(.3)
        self.set_windfreak_frequency(self.start_frequency)
        time.sleep(.3)
        self.set_windfreak_amplitude(self.rf_amp)
        time.sleep(.3)
        self.set_windfreak_state(True)

        
        self.set_windfreak2_chan(0)
        time.sleep(.3)
        self.set_windfreak2_frequency(self.recool_freq)
        time.sleep(.3)
        self.set_windfreak2_amplitude(self.recool_amp)
        time.sleep(.3)
        self.set_windfreak2_state(True)
        time.sleep(.3)

        
        exp_num = 0
        keys_temp = list(self.p.keys())[:-1]
        keys_temp.append('freq')
        params_temp = list(self.p.values())[:-1]
        params_temp.append(float(self.start_frequency))
        keys = []
        params = []
        for k in range(len(params_temp)):
            try:
                params.append(float(params_temp[k]))
                keys.append(keys_temp[k])
            except:
                print(k, keys_temp[k], params_temp[k])
        for i in range(len(freq)):
            if self.pause_or_stop():
                return
            if self.mode != 'Repeat':               
                self.set_windfreak_frequency(freq[i])
                time.sleep(.3)
            params[-1] = freq[i]
            mean_pmt_count = 0.0
            self.artiq.program_pulse_sequence("line_scan.py", keys, params)
            counts = self.artiq.get_exp_counts()

            try:
                counts = self.artiq.get_exp_counts()
                pmt_counts = counts[1]

            except:
                print('failed to get counts')


            self.disc = self.pv.get_parameter('StateReadout','state_readout_threshold')
            mean_pmt_count = np.mean(pmt_counts)
            bright = np.where(pmt_counts >= self.disc)
            fid = float(len(bright[0]))/len(pmt_counts)
            

            # If we are in repeat save the data point and rerun the point in the while loop
            if self.mode == 'Repeat':
                self.dv.add(i , fid, context = self.c_prob)
                data = np.column_stack((np.arange(len(pmt_counts)),pmt_counts))
                self.dv.add(data, context = self.c_hist)
                print(i)
                self.dv.add_parameter('hist'+str(i) + 'c' + str(int(self.cycles)), \
                              True, context = self.c_hist)
                continue


            self.dv.add(freq[i], mean_pmt_count, context = self.c_prob)
            data = np.column_stack((np.arange(len(pmt_counts)),pmt_counts))
            self.dv.add(data, context = self.c_hist)
            self.dv.add_parameter('hist'+str(i) + 'c' + str(int(self.cycles)), True, context = self.c_hist)
            exp_num += 1
            

        


    def set_up_datavault(self):
        # set up folder
        date = datetime.datetime.now()
        year  = str(date.year)
        month = '%02d' % date.month  # Padded with a zero if one digit
        day   = '%02d' % date.day    # Padded with a zero if one digit
        trunk = year + '_' + str(month) + '_' + str(day)

        # Open new data sets for prob and saving histogram data
        self.dv.cd(['',year,month,trunk],True, context = self.c_prob)
        dataset = self.dv.new('LineScan_prob',[('freq', 'MHz')], [('Probability', 'Probability', 'num')], context = self.c_prob)
        self.grapher.plot(dataset, 'line_scan', False)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_prob)


        self.dv.cd(['',year,month,trunk],True, context = self.c_hist)
        dataset1 = self.dv.new('LineScan_hist',[('freq', 'MHz')], [('Counts', 'Counts', 'num')], context = self.c_hist)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_hist)
        self.dv.add_parameter('Readout Threshold', self.disc, context = self.c_hist)


    def set_windfreak_chan(self, chan):
        self.windfreak.set_channel(chan)
        
    def set_windfreak_state(self, state):
        self.windfreak.set_output(state)
                
    def set_windfreak_amplitude(self, amp):
        self.windfreak.set_power(amp)
                
    def set_windfreak_frequency(self, freq):
        self.windfreak.set_freq(freq)
        
    def set_windfreak2_chan(self, chan):
        self.windfreak2.set_channel(chan)
        
    def set_windfreak2_state(self, state):
        self.windfreak2.set_output(state)
                
    def set_windfreak2_amplitude(self, amp):
        self.windfreak2.set_power(amp)
                
    def set_windfreak2_frequency(self, freq):
        self.windfreak2.set_freq(freq)

        
if __name__ == '__main__':
    cxn = labrad.connect()
    scanner = cxn.scriptscanner
    exprt = line_scan(cxn=cxn)
    ident = scanner.register_external_launch(exprt.name)
    exprt.execute(ident)
