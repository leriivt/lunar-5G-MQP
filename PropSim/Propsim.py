import socket
default_ip = "X.X.X.PLACEHOLDER"

class Propsim:
    def __init__(self, host=default_ip, port=3334, timeout=10):
        self.timeout = timeout
        self.sock = socket.create_connection((host, port), timeout)
        self.stream = self.sock.makefile("rw", newline="\n")
        self.channel_model_index = 0
        self.num_channel_models = None

    def disconnect(self):
        self.stream.close()
        self.sock.close()

    #sends command to Propsim, does not wait for a reply
    def write(self, cmd):
        self.stream.write(cmd + "\n")
        self.stream.flush()

    #use when sending a command and you expect a reply back
    def query(self, cmd):
        self.write(cmd)
        return self.stream.readline().strip()

    #Block until pending operations finish (*OPC?), using a longer timeout.
    def wait(self, timeout=120): #Use timeout=None if you want to wait indefinitely
        self.sock.settimeout(timeout)
        try:
            self.query("*OPC?") #returns "1" when after no more pending operations
        finally:
            self.sock.settimeout(self.timeout) #reset to original timeout

    #Drain the error queue; returns a list of error strings (empty if none).
    def errors(self):
        out = []
        while True:
            e = self.query("SYSTem:ERRor?") #get first error from queue, or "0,No error" if none
            if e.startswith("0,"):
                return out
            out.append(e)

    #open an existing emulation and load it to hardware
    def open(self, path):
        self.clear_status()  #clear status and error queue
        self.write(f"CALCulate:FILTer:FILE {path}")
        self.wait()
        err = self.errors()
        if err:
            raise RuntimeError(err)

    #opens emulation defined in file <filename> to editing mode,
    #allowing user to change emulation settings before loading emulation to hardware
    #this is useful if you want to edit an emulation while another emulation is running on the hardware
    def edit(self, path):
        self.clear_status()  #clear status and error queue
        self.write(f"CALCulate:FILTer:EDIT {path}")
        self.wait()
        err = self.errors()
        if err:
            raise RuntimeError(err)

    #loads to hardware the emulation opened with CALCulate:FILTer:EDIT
    def connect(self):
        self.write("CALCulate:FILTer:CONNECT")

    def clear_status(self):
        self.write("*CLS")

    #run emulation
    def run(self):
        self.write("DIAGnostic:SIMUlation:GO")

    #pause emulation
    def stop(self):
        self.write("DIAGnostic:SIMUlation:STOP")

    #pause emulation and rewind to beginning
    def rewind(self):
        self.write("DIAGnostic:SIMUlation:GOStart")
    
    #continue paused emulation
    def continue_(self):
        self.write("DIAGnostic:SIMUlation:CONTinue")

    #returns running state of the emulation
    def state(self):
        return self.query("DIAGnostic:SIMUlation:STATE?")

    #closes open emulation
    def close(self):
        self.write("DIAGnostic:SIMUlation:CLOSE")


    '''
    Commands that edit emulation parameters, only use after an emulation has been opened in EDIT mode
    '''
    #This command sets the average input level of the specific channel input in dBm. 
    def set_input_level(self, ch, dbm):
        self.write(f"INPut:LEVel:AMPlitude:CH {ch},{dbm}")

    #This command sets the gain of the specific channel output in dB. 
    def set_output_gain(self, ch, db):
        self.write(f"OUTPut:GAIN:CH {ch},{db}")


    '''
    Commands that deal with concurrent channel models indexing
    '''
    #This command sets concurrent channel model index
    def set_channel_model_index(self, ch, index):
        self.write(f"CHannel:MODel:CMI:CH {ch},{index}")
        self.set_channel_model_index = index
    
    #Get concourrent channel model index
    def get_channel_model_index(self, ch):
        index = int(self.query(f"CHannel:MODel:CMI:CH? {ch}"))
        self.channel_model_index = index
        return index

    #increment concourrent channel model index
    def increment_channel_model_index(self, ch):
        index = self.get_channel_model_index(ch)
        self.set_channel_model_index(ch, index + 1)

    #get the number of channel models in the current emulation
    def get_channel_model_count(self):
        concurrent_models = self.query("CHannel:MODel:FILE:CONCurrent?").split(",") #Split the comma-separated string into a list of CIR file names
        self.num_channel_models = len(concurrent_models)
        return self.num_channel_models



'''
1.  Open the emulation in EDIT mode using the open() or edit() method.
2.  Set emulation settings based on a config file
3.  Set the channel model index using set_channel_model_index() method.
4.  Load the emulation to hardware using the connect() method.
5.  Run the emulation using the run() method.
6.  Rewind the emulation to the beginning using the rewind() method.
7.  Run again for specified number of iterations.
8.  Stop the emulation using the stop() method.
9.  Increment the channel moddel index using the increment_channel_model_index() method.
10. Repeat steps 4-9 for the next channel model index until all channel models have been run.


Possible states:

CLOSED          Emulation has not been loaded 
OPENING         Emulation is loading (simultaneous use of ATE and GUI)
STOPPING        Emulation is stopping (simultaneous use of ATE and GUI)
STOPPED         Emulation is not being run
RUNNING         `Emulation is being run 
EDITING         Emulation is being edited
CLOSING         Emulation is closing (simultaneous use of ATE and GUI) 
 

 

'''
