
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence
from .DopplerCooling import DopplerCooling 
from .StateDetection import StateDetection 
from .DeshelvingSub import DeshelvingSub 
from .StatePrep import StatePrep 
from .SidebandCooling import SidebandCooling 
from .RamanSidebandCooling import RamanSidebandCooling 

class CabinetShelving(pulse_sequence):

    required_parameters = [
                      ('CabinetShelving', 'Pulse_Duration'),
                      ('CabinetShelving', 'Pulse_Duration_2'),
                      ('CabinetShelving', 'Pulse_Duration_3'),
                      ('CabinetShelving', 'Pulse_Duration_4'),
                      ('CabinetShelving', 'Pulse_Duration_5'),
                      ('CabinetShelving', 'Shelving_Power'),
                      ('CabinetShelving', 'Shelving_Power_2'),
                      ('CabinetShelving', 'Shelving_Power_3'),
                      ('CabinetShelving', 'Shelving_Power_4'),
                      ('CabinetShelving', 'Shelving_Power_5'),
                      ('CabinetShelving', 'Frequency'),
                      ('CabinetShelving', 'Frequency_2'),
                      ('CabinetShelving', 'Frequency_3'),
                      ('CabinetShelving', 'Frequency_4'),
                      ('CabinetShelving', 'Frequency_5')

                          ]

    required_subsequences = [DopplerCooling,StateDetection,DeshelvingSub,RamanSidebandCooling,StatePrep,SidebandCooling]
