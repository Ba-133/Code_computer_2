
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence


class SidebandCooling(pulse_sequence):

    required_parameters = [
                      ('SidebandCooling', 'duration'),
                      ('SidebandCooling', 'StatePrepCycles'),
                      ('SidebandCooling', 'StatePrepTime'),
                      ('SidebandCooling', 'DeshelvingPower'),
                      ('SidebandCooling', 'DeshelvingTime'),
                      ('SidebandCooling', 'Frequency'),
                      ('SidebandCooling', 'Power'),
                      ('SidebandCooling', 'UseSidebandCooling'),
                      ('SidebandCooling', 'SidebandCycles'),

                          ]

