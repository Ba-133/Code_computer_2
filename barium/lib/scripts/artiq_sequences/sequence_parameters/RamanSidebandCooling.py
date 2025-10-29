
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence


class RamanSidebandCooling(pulse_sequence):

    required_parameters = [
                      ('RamanSidebandCooling', 'Duration'),
                      ('RamanSidebandCooling', 'RF_Scan_Amp'),
                      ('RamanSidebandCooling', 'RF_Static_Amp'),
                      ('RamanSidebandCooling', 'Scan_AOM_Frequency'),
                      ('RamanSidebandCooling', 'Static_AOM_Frequency'),
                      ('RamanSidebandCooling', 'StatePrepPower'),
                      ('RamanSidebandCooling', 'RepumpPower'),
                      ('RamanSidebandCooling', 'UseSidebandCooling'),
                      ('RamanSidebandCooling', 'Pulsed'),
                      ('RamanSidebandCooling', 'Pulse_Duration'),
                      ('RamanSidebandCooling', 'OP_Duration'),
                      ('RamanSidebandCooling', 'Pulse_Cycles')
                    ]

