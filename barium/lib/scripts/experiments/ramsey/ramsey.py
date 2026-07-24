import labrad
from twisted.internet.defer import inlineCallbacks, returnValue
from common.lib.servers.script_scanner.experiment import experiment
from barium.lib.scripts.artiq_sequences.sequence_parameters.Ramsey import Ramsey as main_sequence

from labrad.units import WithUnit
import numpy as np
from config.multiplexerclient_config import multiplexer_config
import time
import socket
import os
import datetime as datetime
("parameter", [1.0E-6, 1000.0, 1.0])

class ramsey(experiment):

    name = 'Ramsey'
    exp_parameters = [('Ramsey', 'Sequences_Per_Point'),
                      ('Ramsey', 'Start_Time'),
                      ('Ramsey', 'Stop_Time'),
                      ('Ramsey', 'Time_Step'),
                      ('Ramsey', 'dc_threshold'),
                      ('Ramsey', 'RF_Amp'),
                      ('Ramsey', 'RF_Att'),
                      ('Ramsey', 'Frequency'),
                      ('Ramsey', 'exps_to_average'),
                      ('Ramsey', 'Mode'),
                      ('Ramsey', 'Pulse_Duration'),
                      ('Ramsey', 'Type')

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
        self.cxn = labrad.connect(name = 'RamanGates')
        self.password = os.environ['LABRADPASSWORD']
        self.flexo =  labrad.connect('flexo', name = socket.gethostname() + 'srs', password=self.password)
        self.artiq = self.cxn.artiq_server
        self.srs = self.flexo.srs_server
        self.windfreak = self.cxn.windfreak_server3
        self.windfreak2 = self.cxn.windfreak_server4

        self.grapher = self.cxn.real_simple_grapher
        self.dv = self.cxn.data_vault
        self.pv = self.cxn.parametervault
        # Define variables to be used
        self.p = self.parameters
        self.cycles = self.p['Ramsey.Sequences_Per_Point']
        self.averages = self.p['Ramsey.exps_to_average']
        
        self.start_time = self.p['Ramsey.Start_Time']
        self.stop_time = self.p['Ramsey.Stop_Time']
        self.step_time = self.p['Ramsey.Time_Step']

        self.mode = self.p['Ramsey.Mode']
        self.type = self.p['Ramsey.Type']

        self.dc_thresh = self.p['Ramsey.dc_threshold']
        
        if self.type == 'Normal':
            self.p['Ramsey.Type'] = "0"
        elif self.type == 'SpinEcho':
            self.p['Ramsey.Type'] = "1"
        elif self.type == "NormalY":
            self.p['Ramsey.Type'] = "2"


        self.shelve_power = self.p['E2LaserSub.ShelvingPower']
        self.shelve_freq = self.p['E2LaserSub.Frequency']

        self.c_shelve_power = self.p['CabinetShelving.Shelving_Power']
        self.c_shelve_freq = self.p['CabinetShelving.Frequency']
        
        self.c_shelve_power_2 = self.p['CabinetShelving.Shelving_Power_2']
        self.c_shelve_freq_2 = self.p['CabinetShelving.Frequency_2']
        
        self.c_shelve_power_3 = self.p['CabinetShelving.Shelving_Power_3']
        self.c_shelve_freq_3 = self.p['CabinetShelving.Frequency_3']

        self.c_shelve_power_4 = self.p['CabinetShelving.Shelving_Power_4']
        self.c_shelve_freq_4 = self.p['CabinetShelving.Frequency_4']

        self.c_shelve_power_5 = self.p['CabinetShelving.Shelving_Power_5']
        self.c_shelve_freq_5 = self.p['CabinetShelving.Frequency_5']
        
        self.dc_threshold = self.pv.get_parameter('StateDetection','Doppler_Cooling_Threshold')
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


        t = np.linspace(float(self.start_time),float(self.stop_time),
                    int((abs(float(self.stop_time)-float(self.start_time))/float(self.step_time)) +1))


        self.set_srs_frequency(self.c_shelve_freq)
        time.sleep(.3)
        self.set_srs_amplitude(self.c_shelve_power)
        time.sleep(.3)
        self.set_srs_state(True)

        self.set_windfreak_chan(0)
        time.sleep(.3)
        self.set_windfreak_frequency(self.c_shelve_freq_2)
        time.sleep(.3)
        self.set_windfreak_amplitude(self.c_shelve_power_2)
        time.sleep(.3)
        self.set_windfreak_state(True)

        self.set_windfreak_chan(1)
        time.sleep(.3)
        self.set_windfreak_frequency(self.c_shelve_freq_3)
        time.sleep(.3)
        self.set_windfreak_amplitude(self.c_shelve_power_3)
        time.sleep(.3)
        self.set_windfreak_state(True)


        self.set_windfreak_chan_2(0)
        time.sleep(.3)
        self.set_windfreak_frequency_2(self.c_shelve_freq_4)
        time.sleep(.3)
        self.set_windfreak_amplitude_2(self.c_shelve_power_4)
        time.sleep(.3)
        self.set_windfreak_state_2(True)

        self.set_windfreak_chan_2(1)
        time.sleep(.3)
        self.set_windfreak_frequency_2(self.c_shelve_freq_5)
        time.sleep(.3)
        self.set_windfreak_amplitude_2(self.c_shelve_power_5)
        time.sleep(.3)
        self.set_windfreak_state_2(True)
        
        exp_num = 0
        keys_temp = list(self.p.keys())[:-1]
        keys_temp.append('time')
        params_temp = list(self.p.values())[:-1]
        params_temp.append(float(self.start_time))
        keys = []
        params = []
        for k in range(len(params_temp)):
            try:
                params.append(float(params_temp[k]))
                keys.append(keys_temp[k])
            except:
                print(k, keys_temp[k], params_temp[k])

        while True:
            i = exp_num
            if self.pause_or_stop():
                return
            

            
            if self.mode != 'Repeat':               
                params[-1] = t[i]
            mean_pmt_count = 0.0
            self.artiq.program_pulse_sequence("ramsey_exp.py", keys, params)
            counts = self.artiq.get_exp_counts()

            try:
                counts = self.artiq.get_exp_counts()
                sd_counts = counts[1]
                dc_counts = counts[0]
                
            except:
                print('failed to get counts')

            self.ind = np.where(dc_counts < self.dc_threshold)
            counts = np.delete(sd_counts,self.ind[0])
            bright = np.where(counts >= self.disc)

            
            try:
                fid = float(len(bright[0]))/len(counts)
            except:
                fid = 0
                ('print no dc counts')            


            
            # If we are in repeat save the data point and rerun the point in the while loop
            if self.mode == 'Repeat':
                self.dv.add(i , fid, context = self.c_prob)
                data = np.column_stack((np.arange(len(sd_counts)),dc_counts,sd_counts))
                self.dv.add(data, context = self.c_hist)
                self.dv.add_parameter('hist'+str(i) + 'c' + str(int(self.cycles)), \
                              True, context = self.c_hist)
                exp_num += 1
                if exp_num + 1 > len(t):
                    return
                continue


            self.dv.add(t[i], fid, context = self.c_prob)
            data = np.column_stack((np.arange(len(sd_counts)),dc_counts,sd_counts))
            self.dv.add(data, context = self.c_hist)
            self.dv.add_parameter('hist'+str(i) + 'c' + str(int(self.cycles)), True, context = self.c_hist)
            exp_num += 1
            if exp_num + 1 > len(t):
                return
            continue
            

        self.set_srs_state(False)
        
##        self.set_windfreak_state(False)
##        time.sleep(.3)
##        self.set_windfreak_chan(0)
##        time.sleep(.3)
##        self.set_windfreak_state(False)


    def set_up_datavault(self):
        # set up folder
        date = datetime.datetime.now()
        year  = str(date.year)
        month = '%02d' % date.month  # Padded with a zero if one digit
        day   = '%02d' % date.day    # Padded with a zero if one digit
        trunk = year + '_' + str(month) + '_' + str(day)

        # Open new data sets for prob and saving histogram data
        self.dv.cd(['',year,month,trunk],True, context = self.c_prob)
        dataset = self.dv.new('Ramsey_prob',[('freq', 'MHz')], [('Probability', 'Probability', 'num')], context = self.c_prob)
        self.grapher.plot(dataset, 'rabi_flopping', False)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_prob)


        self.dv.cd(['',year,month,trunk],True, context = self.c_hist)
        dataset1 = self.dv.new('Ramsey_hist',[('freq', 'MHz')], [('Counts', 'Counts', 'num'),('Counts', 'Counts', 'num')], context = self.c_hist)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_hist)
        self.dv.add_parameter('Readout Threshold', self.disc, context = self.c_hist)


        
    def set_srs_state(self, state):
        if state:            
            self.srs.turn_on_RF()
        else:
            self.srs.turn_off_RF()
            
                
    def set_srs_amplitude(self, amp):
        self.srs.set_power(amp)
                
    def set_srs_frequency(self, freq):
        self.srs.set_freq(freq)

    def set_windfreak_chan(self, chan):
        ''' takes integer value and         Sets the channel, 0=A, 1=B '''
        self.windfreak.set_channel(chan)
        
    def set_windfreak_state(self, state):
        self.windfreak.set_output(state)
                
    def set_windfreak_amplitude(self, amp):
        self.windfreak.set_power(amp)
                
    def set_windfreak_frequency(self, freq):
        self.windfreak.set_freq(freq)


    def set_windfreak_chan_2(self, chan):
        ''' takes integer value and         Sets the channel, 0=A, 1=B '''
        self.windfreak2.set_channel(chan)
        
    def set_windfreak_state_2(self, state):
        self.windfreak2.set_output(state)
                
    def set_windfreak_amplitude_2(self, amp):
        self.windfreak2.set_power(amp)
                
    def set_windfreak_frequency_2(self, freq):
        self.windfreak2.set_freq(freq)




        
if __name__ == '__main__':
    cxn = labrad.connect()
    scanner = cxn.scriptscanner
    exprt = ramsey(cxn=cxn)
    ident = scanner.register_external_launch(exprt.name)
    exprt.execute(ident)
