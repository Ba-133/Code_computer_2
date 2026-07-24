
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence
from .DopplerCooling import DopplerCooling 
from .StateDetection import StateDetection 
from .DeshelvingSub import DeshelvingSub 
from .StatePrep import StatePrep 
from .RamanSidebandCooling import RamanSidebandCooling 
from .E2LaserSub import E2LaserSub 
from .CabinetShelving import CabinetShelving 
from .StatePrep138 import StatePrep138
from .ShelvingSub import ShelvingSub 
from .ShelvingSub import ShelvingSub 
from .MicrowaveAutomaticCalibration import MicrowaveAutomaticCalibration
from .CabinetCalibration import CabinetCalibration
from .MicrowavesSub import MicrowavesSub 

class Microwaves(pulse_sequence):

    required_parameters = []

    required_subsequences = [DopplerCooling,StateDetection,DeshelvingSub,StatePrep,RamanSidebandCooling,E2LaserSub,CabinetShelving,StatePrep138,ShelvingSub,MicrowaveAutomaticCalibrationl, CabinetCalibration,MicrowavesSub]
