
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence
from .DopplerCooling import DopplerCooling 
from .StateDetection import StateDetection 
from .DeshelvingSub import DeshelvingSub 
from .StatePrep import StatePrep 

class LineScanSub(pulse_sequence):

    required_parameters = []                          

    required_subsequences = [DopplerCooling,StateDetection,DeshelvingSub,StatePrep]
