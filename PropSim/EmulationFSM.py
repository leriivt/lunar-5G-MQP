

@dataclass
class Ctx: #context class for the emulation finite state machine
    propsim: Propsim
    emulation_path: str
    config: dict
    channels: list
    num_iterations: int
    num_models: int = 0
    model_idx: int = 0
    iteration: int = 0

import time
from enum import Enum, auto
from Propsim import Propsim

#enum for the states of the emulation finite state machine
class S(Enum):
    OPENING = auto(); CONFIGURING = auto(); SETTING_MODEL = auto()
    CONNECTING = auto(); RUNNING = auto(); REWINDING = auto()
    STOPPING = auto(); INCREMENTING = auto()
    CLEANING_UP = auto(); DONE = auto(); FAILED = auto()

RUNNING_STATES = {"RUNNING"}   # replace with what DIAGnostic:SIMUlation:STATE? returns
POLL_INTERVAL = 0.5

class EmulationFSM:
    def __init__(self, ctx: Ctx):
        self.ctx = ctx
        self.state = S.OPENING
        self.handlers = {
            S.OPENING:       self.opening,
            S.CONFIGURING:   self.configuring,
            S.SETTING_MODEL: self.setting_model,
            S.CONNECTING:    self.connecting,
            S.RUNNING:       self.running,
            S.REWINDING:     self.rewinding,
            S.STOPPING:      self.stopping,
            S.INCREMENTING:  self.incrementing,
            S.CLEANING_UP:   self.cleaning_up,
        }

    def run(self):
        error = None
        while self.state not in (S.DONE, S.FAILED):
            try:
                self.state = self.handlers[self.state]()
            except Exception as e:
                error = e
                self.state = S.CLEANING_UP
        if error:
            raise error

    def _check_errors(self):
        err = self.ctx.propsim.errors()
        if err:
            raise RuntimeError(err)

    def opening(self):
        c = self.ctx
        c.propsim.edit(c.emulation_path)
        c.num_models = c.propsim.get_channel_model_count()
        return S.CONFIGURING

    def configuring(self):
        c = self.ctx
        for ch, dbm in c.config.get("input_levels", {}).items():
            c.propsim.set_input_level(ch, dbm)
        for ch, db in c.config.get("output_gains", {}).items():
            c.propsim.set_output_gain(ch, db)
        c.propsim.wait()
        self._check_errors()
        return S.SETTING_MODEL

    def setting_model(self):
        c = self.ctx
        for ch in c.channels:
            c.propsim.set_channel_model_index(ch, c.model_idx)
        c.propsim.wait()
        self._check_errors()
        return S.CONNECTING

    def connecting(self):
        c = self.ctx
        c.propsim.clear_status()
        c.propsim.connect()
        c.propsim.wait(timeout=300)
        self._check_errors()
        c.iteration = 0
        return S.RUNNING

    def running(self):
        c = self.ctx
        c.propsim.run()
        c.iteration += 1
        while c.propsim.state() in RUNNING_STATES:
            time.sleep(POLL_INTERVAL)
        return S.REWINDING

    def rewinding(self):
        c = self.ctx
        c.propsim.rewind()
        c.propsim.wait()
        return S.RUNNING if c.iteration < c.num_iterations else S.STOPPING

    def stopping(self):
        c = self.ctx
        c.propsim.stop()
        c.propsim.wait()
        return S.INCREMENTING if c.model_idx + 1 < c.num_models else S.DONE

    def incrementing(self):
        c = self.ctx
        for ch in c.channels:
            c.propsim.increment_channel_model_index(ch)
        c.model_idx += 1
        c.propsim.wait()
        self._check_errors()
        return S.CONNECTING

    def cleaning_up(self):
        for fn in (self.ctx.propsim.stop, self.ctx.propsim.close):
            try: fn()
            except Exception: pass
        return S.FAILED


emu = Propsim(host="192.168.1.50")
try:
    ctx = Ctx(propsim=emu, emulation_path="/path/to/my.smu", config=config,
              channels=[1, 2], num_iterations=5)
    EmulationFSM(ctx).run()
finally:
    emu.disconnect()