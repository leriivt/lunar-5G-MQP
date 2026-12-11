The code within this directory deals with communication with the KeySight PropSim via SCPI

Two possible ways for editing channel model of an emulation when performing mass tests:
    1. Select a bunch of concurrent channel models when setting the emulation and switch between them when performing the mass tests
    2. Have one emulation with one channel model, and edit the channel model file
        - this might not work, might need to rebuild the emulation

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
RUNNING         Emulation is being run 
EDITING         Emulation is being edited
CLOSING         Emulation is closing (simultaneous use of ATE and GUI)   
   


# Data Logging
The Propsim can send emulation data to a target UDP port and address.
We'll need a way to read this in from a port

- See User Guide 18.4.2.21 for setting up data logging with ATE commands
- User Guide Ch 8 deals with data logging

Can also store the log data locally, which can be turned on from the Live Data View accessible via the GUI. (Section 5.3)


State machine states:
