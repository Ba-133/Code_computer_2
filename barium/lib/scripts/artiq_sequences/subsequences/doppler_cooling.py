from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

class DopplerCooling(HasEnvironment):

    def build(self):
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")

        
    @kernel(flags={"fast-math"})
    def run(self, dur, cool_power, repump_power,use_sb = False):
        self.repump_AOM.sw.on()
        self.cooling_AOM.set_att(cool_power*dB)
        self.repump_AOM.set_att(repump_power*dB)

    def set_params(self, dur):
        self.dc_duration = dur



