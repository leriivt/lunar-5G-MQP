# PROPSim generated makefile. Do not edit!

WINSYSDIR = $(SystemRoot)
ifeq ($(WINSYSDIR),)
WINSYSDIR = $(SYSTEMROOT)
endif
WINSUBDIR = system32
ifneq ($(WINSYSDIR),)
SHELL=$(subst \,/,$(WINSYSDIR)/$(WINSUBDIR))/cmd.exe
endif

all: NoModel_R1_0_F.sim NoModel_R2_1_F.sim
	@echo SIM-file generation done

NoModel_R1_0.ir: NoModel.tap
	TapToIrCompiler.exe -s  -rand 1 -i "NoModel.tap" -o "NoModel_R1_0" -pid "9164"

NoModel_R1_0_F.sim: NoModel_R1_0.ir
	IrToSimCompiler.exe -hw "C:\PROPSIM\default.hw" -hwi -i "NoModel_R1_0.ir" -o "NoModel_R1_0_F.sim" -pid "9164"

NoModel_R2_1.ir: NoModel.tap
	TapToIrCompiler.exe -s  -rand 2 -i "NoModel.tap" -o "NoModel_R2_1" -pid "9164"

NoModel_R2_1_F.sim: NoModel_R2_1.ir
	IrToSimCompiler.exe -hw "C:\PROPSIM\default.hw" -hwi -i "NoModel_R2_1.ir" -o "NoModel_R2_1_F.sim" -pid "9164"

