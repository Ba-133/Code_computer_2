
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence
from .DopplerCooling import DopplerCooling 
from .StateDetection import StateDetection 
from .DeshelvingSub import DeshelvingSub 
from .StatePrep import StatePrep 
from .SidebandCooling import SidebandCooling 
from .RamanSidebandCooling import RamanSidebandCooling 
from .CabinetShelving import CabinetShelving 
from .StatePrep138 import StatePrep138
from .MicrowavesSub import MicrowavesSub 

class E2LaserSub(pulse_sequence):

    required_parameters = [
                      ('E2LaserSub', 'Pulse_Duration'),
                      ('E2LaserSub', 'DeshelvingPower'),
                      ('E2LaserSub', 'ShelvingPower'),
                      ('E2LaserSub', 'Frequency'),
                      ('E2LaserSub', 'DDS_Frequency'),
                      ('E2LaserSub', 'DDS_att'),
                      ('E2LaserSub', 'channel')
                          ]

    required_subsequences = [DopplerCooling,StateDetection,DeshelvingSub,RamanSidebandCooling,StatePrep,SidebandCooling,CabinetShelving,StatePrep138,MicrowavesSub]
