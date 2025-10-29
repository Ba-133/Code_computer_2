
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence


class StatePrep138(pulse_sequence):

    required_parameters = [
                      ('StatePrep138', 'Use_1762'),
                      ('StatePrep138', 'Shelve_Duration'),
                      ('StatePrep138', 'Deshelve_Duration'),
                      ('StatePrep138', 'Prep_Cycles')        
                          ]

