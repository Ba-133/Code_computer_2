import labrad
from twisted.internet.defer import inlineCallbacks, returnValue
from common.lib.servers.script_scanner.experiment import experiment
from barium.lib.scripts.artiq_sequences.sequence_parameters.E2LaserSub import E2LaserSub as main_sequence

from labrad.units import WithUnit
import numpy as np
from config.multiplexerclient_config import multiplexer_config
import time
import socket
import os
import datetime as datetime


class e2_laser_sweep(experiment):

    name = 'E2 Laser Sweep'
    exp_parameters = [('E2LaserSweep', 'Sequences_Per_Point'),
                      ('E2LaserSweep', 'Start_Frequency'),
                      ('E2LaserSweep', 'Stop_Frequency'),
                      ('E2LaserSweep', 'Frequency_Step'),
                      ('E2LaserSweep', 'dc_threshold'),
                      ('E2LaserSweep', 'RF_Amplitude'),
                      ('E2LaserSweep', 'exps_to_average'),
                      ('E2LaserSweep', 'Mode'),
                      ('E2LaserSweep', 'Use_Cabinet')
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
        self.cxn = labrad.connect(name = 'QuadrupoleShelving')
        self.password = os.environ['LABRADPASSWORD']
        self.flexo =  labrad.connect('flexo', name = socket.gethostname() + 'srs', password=self.password)
        self.artiq = self.cxn.artiq_server
        self.srs = self.flexo.srs_server
        self.windfreak3 = self.cxn.windfreak_server3
        self.windfreak2 = self.cxn.windfreak_server4

        self.grapher = self.cxn.real_simple_grapher
        self.dv = self.cxn.data_vault
        self.pv = self.cxn.parametervault
        # Define variables to be used
        self.p = self.parameters
        self.cycles = self.p['E2LaserSweep.Sequences_Per_Point']
        self.averages = self.p['E2LaserSweep.exps_to_average']
        
        self.start_frequency = self.p['E2LaserSweep.Start_Frequency']
        self.stop_frequency = self.p['E2LaserSweep.Stop_Frequency']
        self.step_frequency = self.p['E2LaserSweep.Frequency_Step']

        self.mode = self.p['E2LaserSweep.Mode']
        
        self.c_shelve_power = self.p['CabinetShelving.Shelving_Power']
        self.c_shelve_freq = self.p['CabinetShelving.Frequency']


        self.channel=self.p['E2LaserSub.channel']
        self.c_shelve_power_2 = self.p['CabinetShelving.Shelving_Power_2']
        self.c_shelve_freq_2 = self.p['CabinetShelving.Frequency_2']

        self.c_shelve_power_3 = self.p['CabinetShelving.Shelving_Power_3']
        self.c_shelve_freq_3 = self.p['CabinetShelving.Frequency_3']

        self.c_shelve_power_4 = self.p['CabinetShelving.Shelving_Power_4']
        self.c_shelve_freq_4 = self.p['CabinetShelving.Frequency_4']

        self.c_shelve_power_5 = self.p['CabinetShelving.Shelving_Power_5']
        self.c_shelve_freq_5 = self.p['CabinetShelving.Frequency_5']

        self.prep_138 = self.p['StatePrep138.Use_1762']
        

        self.rf_amp = self.p['E2LaserSweep.RF_Amplitude']

        self.dc_thresh = self.p['E2LaserSweep.dc_threshold']
        self.sbc_freq = self.p['SidebandCooling.Frequency']
        self.sbc_power = self.p['SidebandCooling.Power']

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

        if self.channel==1:
            self.set_srs_frequency(self.start_frequency)
            time.sleep(.3)
            self.set_srs_amplitude(self.rf_amp)
            time.sleep(.3)
            self.set_srs_state(True)
        

##added 0721
        if self.channel==2:
            self.set_windfreak_chan(0)
            time.sleep(.3)
            self.set_windfreak_frequency(self.start_frequency)
            time.sleep(.3)
            self.set_windfreak_amplitude(self.c_shelve_power_2)
            time.sleep(.3)
            self.set_windfreak_state(True)
        if self.channel==3:
            print("channel 3")
            self.set_windfreak_chan(1)
            time.sleep(.3)
            self.set_windfreak_frequency(self.start_frequency)
            time.sleep(.3)
            self.set_windfreak_amplitude(self.c_shelve_power_3)
            time.sleep(.3)
            self.set_windfreak_state(True)

        if self.channel==4:
            self.set_windfreak_chan_2(0)
            time.sleep(.3)
            self.set_windfreak_frequency_2(self.start_frequency)
            time.sleep(.3)
            self.set_windfreak_amplitude_2(self.c_shelve_power_4)
            time.sleep(.3)
            self.set_windfreak_state_2(True)
        if self.channel==5:
            self.set_windfreak_chan_2(1)
            time.sleep(.3)
            self.set_windfreak_frequency_2(self.start_frequency)
            time.sleep(.3)
            self.set_windfreak_amplitude_2(self.c_shelve_power_5)
            time.sleep(.3)
            self.set_windfreak_state_2(True)
## added 0721


        if int(self.prep_138):
            self.set_windfreak_chan(1)
            time.sleep(.3)
            self.set_windfreak_frequency(self.c_shelve_freq_3)
            time.sleep(.3)
            self.set_windfreak_amplitude(self.c_shelve_power_3)
            time.sleep(.3)
            self.set_windfreak_state(True)

        else:
            self.set_windfreak_chan(0)
            self.set_windfreak_frequency(self.start_frequency)
            time.sleep(.3)
            self.set_windfreak_amplitude(self.rf_amp)
            time.sleep(.3)
            self.set_windfreak_state(True)

        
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
                if self.channel==1:
                    self.set_srs_frequency(freq[i])
                    time.sleep(.3)
                if self.channel==2:
                    self.set_windfreak_chan(0)
                    time.sleep(.3)
                    self.set_windfreak_frequency(freq[i])
                    time.sleep(.3)
                if self.channel==3:
                    self.set_windfreak_chan(1)
                    time.sleep(.3)
                    self.set_windfreak_frequency(freq[i])
                    time.sleep(.3)
                if self.channel==4:
                    self.set_windfreak_chan_2(0)
                    time.sleep(.3)
                    self.set_windfreak_frequency_2(freq[i])
                    time.sleep(.3)
                if self.channel==5:
                    self.set_windfreak_chan_2(1)
                    time.sleep(.3)
                    self.set_windfreak_frequency_2(freq[i])
                    time.sleep(.3)
                if not int(self.prep_138):
                    self.set_windfreak_frequency(freq[i])
                    time.sleep(.3)

                
            params[-1] = freq[i]
            mean_pmt_count = 0.0
            self.artiq.program_pulse_sequence("e2_laser_sweep.py", keys, params)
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


            self.dv.add(freq[i], fid, context = self.c_prob)
            data = np.column_stack((np.arange(len(pmt_counts)),pmt_counts))
            self.dv.add(data, context = self.c_hist)
            self.dv.add_parameter('hist'+str(i) + 'c' + str(int(self.cycles)), True, context = self.c_hist)
            exp_num += 1
            

        self.set_srs_state(False)
        self.set_windfreak_state(False)
        self.set_windfreak_state_2(False)



    def set_up_datavault(self):
        # set up folder
        date = datetime.datetime.now()
        year  = str(date.year)
        month = '%02d' % date.month  # Padded with a zero if one digit
        day   = '%02d' % date.day    # Padded with a zero if one digit
        trunk = year + '_' + str(month) + '_' + str(day)

        # Open new data sets for prob and saving histogram data
        self.dv.cd(['',year,month,trunk],True, context = self.c_prob)
        dataset = self.dv.new('E2LaserSweep_prob',[('freq', 'MHz')], [('Probability', 'Probability', 'num')], context = self.c_prob)
        self.grapher.plot(dataset, 'qubit_freq_sweep', False)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_prob)


        self.dv.cd(['',year,month,trunk],True, context = self.c_hist)
        dataset1 = self.dv.new('E2LaserSweep_hist',[('freq', 'MHz')], [('Counts', 'Counts', 'num')], context = self.c_hist)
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
        self.windfreak3.set_channel(chan)
        
    def set_windfreak_state(self, state):
        self.windfreak3.set_output(state)
                
    def set_windfreak_amplitude(self, amp):
        self.windfreak3.set_power(amp)
                
    def set_windfreak_frequency(self, freq):
        self.windfreak3.set_freq(freq)
        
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
    exprt = e2_laser_sweep(cxn=cxn)
    ident = scanner.register_external_launch(exprt.name)
    exprt.execute(ident)
