from common.lib.servers.script_scanner.experiment import experiment
     
class single(experiment):
    '''
    runs a single epxeriment
    '''
    def __init__(self, script_cls):
        """
        script_cls: the experiment class
        """
        self.script_cls = script_cls
        super(single,self).__init__(self.script_cls.name)
    
    def initialize(self, cxn, context, ident):
        #print("aaaaaaaaaa")
        #print("parameters in single initialize:", self.parameters)
        self.script = self.make_experiment(self.script_cls)
        if self.queued_parameter_snapshot is not None:
            self.script.set_parameter_snapshot(self.queued_parameter_snapshot)
        self.script.initialize(cxn, context, ident)
    
    def run(self, cxn, context, replacement_parameters = {}):
        #print("parameters in single:", self.parameters)
        self.script.run(cxn, context)
        #print("rrrrrrrrrrrr")
        # print("parameters in single:", self.parameters)
        # parameters_used=self.parameters
        # self.run(cxn, context,parameters_used)
    
    def finalize(self, cxn, context):
        self.script.finalize(cxn, context)

