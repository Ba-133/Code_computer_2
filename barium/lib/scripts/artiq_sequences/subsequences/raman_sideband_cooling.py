from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

class RamanSidebandCooling(HasEnvironment):

    def build(self):
        self.setattr_device("urukul1_ch1")
        self.setattr_device("urukul1_ch2")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")
        self.setattr_device("urukul1_ch0")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("ttl18")


        
    @kernel(flags={"fast-math"})
    def run(self, dur, scan_freq, scan_amp, static_freq, static_amp, sp_power, repump_power, pulsed, pulse_dur, op_dur, pulse_cycles):
        self.urukul1_ch0.set_att(sp_power*dB)
        self.repump_AOM.set_att(repump_power*dB)
        self.urukul1_ch1.set(static_freq*MHz,amplitude=.5)
        self.urukul1_ch2.set(scan_freq*MHz,amplitude=.5)
        self.urukul1_ch1.set_att(static_amp*dB)
        self.urukul1_ch2.set_att(scan_amp*dB)

        
        self.cooling_AOM.sw.off()
        self.repump_AOM.sw.off()
        
        delay(10*us)
        
        self.ttl16.on()
        self.ttl17.off()
        self.ttl18.on()
        
        delay(1*us)

        if pulsed == 1:
            for i in range(pulse_cycles):
                self.urukul1_ch1.sw.on()
                self.urukul1_ch2.sw.on()        
                delay(pulse_dur*us)
                self.urukul1_ch1.sw.off()
                self.urukul1_ch2.sw.off()

                self.repump_AOM.sw.on()
                self.urukul1_ch0.sw.on()
                
                delay(op_dur*us)
                
                self.repump_AOM.sw.off()
                self.urukul1_ch0.sw.off()
               

                
            delay(1*us)        
            self.ttl17.on()
            self.ttl18.off()
            


        else:
            delay(dur*us)
##            self.urukul1_ch0.sw.on()
##            self.urukul1_ch1.sw.on()
##            self.urukul1_ch2.sw.on()        
##            delay(dur*us)
##            self.urukul1_ch1.sw.off()
##            self.urukul1_ch2.sw.off()
##            self.urukul1_ch0.sw.off()
