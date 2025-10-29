class config(object):

    """
    scriptscanner config object for the barium experiment.
    """
    # Folder names within the experiments folder that holder experiments
    exps = 'barium.lib.scripts.experiments.'

    # list in the format (import_path, class_name)
    scripts = [(exps + 'optical_pumping.optical_pumping', 'optical_pumping'),
               (exps + 'deshelving.deshelving','deshelving'),
               (exps + 'shelving.shelving','shelving'),
               (exps + 'flourescence_detection.flourescence_detection','flourescence_detection'),
               (exps + 'tickle_sweep.tickle_sweep','tickle_sweep'),
               (exps + 'e2_laser_sweep.e2_laser_sweep','e2_laser_sweep'),
               (exps + 'e2_rabi_flop.e2_rabi_flop','e2_rabi_flop'),
               (exps + 'sampler.sampler','sampler'),
               (exps + 'line_scan.line_scan','line_scan'),
               (exps + 'raman_sweep.raman_sweep','raman_sweep'),
               (exps + 'laser_stability_monitor.laser_stability_monitor','laser_stability_monitor'),
               (exps + 'raman_rabi_flop.raman_rabi_flop','raman_rabi_flop'),
               (exps + 'photon_correlation.photon_correlation','photon_correlation'),
               (exps + 'parametric_excitation.parametric_excitation','parametric_excitation'),
               (exps + 'micromotion_compensation_parametric.micromotion_compensation_parametric','micromotion_compensation_parametric'),
               (exps + 'ramsey.ramsey','ramsey'),
               (exps + 'microwave_rabi_flop.microwave_rabi_flop','microwave_rabi_flop'),
               (exps + 'auto_loader.auto_loader','auto_loader')

               ]

    # This allows running multiple experiments at the same time. Use the name defined
    # below the class definition i.e. name = "exp name"
    allowed_concurrent = {}
    allowed_concurrent['Laser Monitor'] = ['Laser Monitor', 'Probe Line Scan']


launch_history = 1000
