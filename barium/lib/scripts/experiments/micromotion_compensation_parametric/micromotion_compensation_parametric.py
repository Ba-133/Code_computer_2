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
import cmath
from barium.lib.scripts.artiq_sequences.sequence_parameters.ParametricExcitation import ParametricExcitation as main_sequence

class micromotion_compensation_parametric(experiment):

    name = 'Micromotion Compensation Parametric '

    exp_parameters = [
                      ('MicromotionCompensationParametric', 'Collection_Time'),
                      ('MicromotionCompensationParametric', 'Cycles'),
                      ('MicromotionCompensationParametric', 'Modulation_Amplitude'),
                      ('MicromotionCompensationParametric', 'Voltage_Start'),
                      ('MicromotionCompensationParametric', 'Voltage_Stop'),
                      ('MicromotionCompensationParametric', 'Voltage_Step'),
                      ('MicromotionCompensationParametric', 'Mode'),
                      ('MicromotionCompensationParametric', 'Frequency_Jump'),
                      ('MicromotionCompensationParametric', 'Frequency_Start'),
                      ('MicromotionCompensationParametric', 'Frequency_Stop'),
                      ('MicromotionCompensationParametric', 'Frequency_Step'),
                      ('MicromotionCompensationParametric', 'Frequency_Jump_Change')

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
        self.cxn = labrad.connect(name = 'Parametric Excitation')
        self.artiq = self.cxn.artiq_server
        self.laser = self.cxn.software_laser_lock_server2()
        self.grapher = self.cxn.real_simple_grapher
        self.dv = self.cxn.data_vault
        self.piezo =  self.cxn.piezo_controller

        # Define variables to be used
        self.p = self.parameters
        self.col_time = self.p['MicromotionCompensationParametric.Collection_Time']
        self.repeat_num = self.p['MicromotionCompensationParametric.Cycles']
        
        self.start_voltage = self.p['MicromotionCompensationParametric.Voltage_Start']
        self.stop_voltage = self.p['MicromotionCompensationParametric.Voltage_Stop']
        self.step_voltage = self.p['MicromotionCompensationParametric.Voltage_Step']
        self.mode = self.p['MicromotionCompensationParametric.Mode']

        
        self.frequency_jump = self.p['MicromotionCompensationParametric.Frequency_Jump']
        self.frequency_jump_change = self.p['MicromotionCompensationParametric.Frequency_Jump_Change']


        
        self.start_frequency = self.p['MicromotionCompensationParametric.Frequency_Start']
        self.stop_frequency = self.p['MicromotionCompensationParametric.Frequency_Stop']
        self.step_frequency = self.p['MicromotionCompensationParametric.Frequency_Step']

        # Get contexts for saving the data sets
        self.c_prob = self.cxn.context()
        self.c_arg = self.cxn.context()

        self.set_up_datavault()
       

    def run(self, cxn, context):

        '''
        Main loop ------ the old pulser calls program pulse sequence with the pulse sequence file which
        then pull the required paraemters from parameter vault ---- we now retrieve the parameter vault paramaters in
        the experiment file and pass them as arguments to the artiq server and the artiq experiment sequence
        '''

        num = int((float(self.stop_voltage)-float(self.start_voltage))/float(self.step_voltage))
        voltage = float(self.start_voltage) + np.arange(0, num) * float(self.step_voltage)
        print(voltage)
        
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


                


                
        for j in range(len(voltage)):

            if self.pause_or_stop():
                return


            if self.mode == 'axial1':
                self.piezo.set_voltage(3,voltage[j])
                self.piezo.set_voltage(4,voltage[j])
                time.sleep(.5)
            if self.mode == 'axial2':
                self.piezo.set_voltage(1,abs(voltage[j]))
                self.piezo.set_voltage(6,abs(voltage[j]))
                time.sleep(.5)
            elif self.mode == 'radial1':
                self.piezo.set_voltage(5,voltage[j])
                time.sleep(.5)    
            elif self.mode == 'radial1_b':
                self.piezo.set_voltage(2,voltage[j])
                time.sleep(.5)
            elif self.mode == 'radial2':
                self.piezo.set_voltage(7,voltage[j])
                time.sleep(.5)    
            elif self.mode == 'radial2_b':
                self.piezo.set_voltage(8,voltage[j])
                time.sleep(.5)
                
    
            start = self.start_frequency + (self.frequency_jump-self.frequency_jump_change*j)*j
            stop = self.stop_frequency + self.frequency_jump*j
            freq = np.linspace(float(start),float(stop),\
                    int((abs(float(start)-float(stop))/float(self.step_frequency)) +1))

            for i in range(len(freq)):
                if self.pause_or_stop():
                    return
                mean_pmt_count = 0.0
                s = time.time()
                params[-1] = freq[i]
                self.artiq.program_pulse_sequence("parametric_excitation.py", keys, params)

                try:
                    counts = self.artiq.get_exp_counts()
                    pmt_counts = counts[1]

                except:
                    print('failed to get counts')
                
                s3 = time.time()
                try:
                    time_tags = self.artiq.get_exp_time_tags()
                    time_tags=time_tags.tolist()
                    while time_tags and time_tags[-1] == 0:
                        time_tags.pop()
                except:
                    print('failed to get counts')
                    
                mean_pmt_count = np.mean(pmt_counts)
            
                s2 = time.time()
                f1 = time.time()
                low= 0

                demod = demodulate(time_tags,freq[i],self.col_time)
                self.dv.add(freq[i], abs(demod), context = self.c_prob)
                self.dv.add(freq[i],voltage[j], abs(demod), cmath.phase(demod), context = self.c_arg)

                
        

    def set_up_datavault(self):
        # set up folder
        date = datetime.datetime.now()
        year  = str(date.year)
        month = '%02d' % date.month  # Padded with a zero if one digit
        day   = '%02d' % date.day    # Padded with a zero if one digit
        trunk = year + '_' + str(month) + '_' + str(day)

        # Open new data sets for prob and saving histogram data
        self.dv.cd(['',year,month,trunk],True, context = self.c_prob)
        dataset = self.dv.new('Micromotion_Compensation_Parametric',[('time', 's')],[('Counts', 'Counts', 'num')], context = self.c_prob)
        self.grapher.plot(dataset, 'spectrum', False)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_prob)


        self.dv.cd(['',year,month,trunk],True, context = self.c_arg)
        dataset1 = self.dv.new('Micromotion_Compensation_Voltage',[('freq', 'MHz')],[('Counts', 'Counts', 'num'),('Counts', 'Counts', 'num'),('Counts', 'Counts', 'num')], context = self.c_arg)
        # add dv params
        #for parameter in self.p:
            #self.dv.add_parameter(parameter, self.p[parameter], context = self.c_arg)
        
        # Set live plotting
        self.grapher.plot(dataset1, 'mm_compensation', False)


def demodulate(t_tags,freq,ct):
    h = 0
    for i in range(len(t_tags)):
         h = h+cmath.exp(1j*freq*1e6*2*np.pi*t_tags[i])
    #h = abs(h)
    return h


if __name__ == '__main__':
    cxn = labrad.connect()
    scanner = cxn.scriptscanner
    exprt = micromotion_compensation_parametric(cxn=cxn)
    ident = scanner.register_external_launch(exprt.name)
    exprt.execute(ident)
