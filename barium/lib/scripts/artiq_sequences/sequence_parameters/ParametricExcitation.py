
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence
from .DopplerCooling import DopplerCooling 
from .StateDetection import StateDetection 
from .DeshelvingSub import DeshelvingSub 
from .StatePrep import StatePrep 
from .SidebandCooling import SidebandCooling 
from .RamanSidebandCooling import RamanSidebandCooling 

class ParametricExcitation(pulse_sequence):

    required_parameters = [
                      ('ParametricExcitation', 'Collection_Time'),
                      ('ParametricExcitation', 'Cycles'),
                      ('ParametricExcitation', 'Modulation_Amplitude'),
                          ]

