
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence
from .DopplerCooling import DopplerCooling 
from .StateDetection import StateDetection 
from .StatePrep import StatePrep 
from .ShelvingSub import ShelvingSub 
from .DeshelvingSub import DeshelvingSub 
from .CabinetShelving import CabinetShelving 

class OpticalPumping(pulse_sequence):

    required_parameters = []

    required_subsequences = [DopplerCooling,StateDetection,StatePrep,ShelvingSub,DeshelvingSub,CabinetShelving]
