# make alu        run one testbench (alu ctrl_unit rf pc imem fsm datapath spi_slave chip)
# make all        run every testbench (make -k all keeps going after a failure)
# make issues     tests for the open issues, these are SUPPOSED to fail right now
#
# add WAVES=1 to get dump.fst for gtkwave
# tests the design in ../src, use SRC_DIR=/some/other/src to test a different copy

SIM ?= verilator
TOPLEVEL_LANG ?= verilog
SRC_DIR ?= $(CURDIR)/../src

TOP_chip = tt_um_raymondyz_bruin_tapeout_cpu
TOP_issues = $(TOP_chip)
BLOCKS = alu ctrl_unit rf pc imem fsm datapath spi_slave chip

ifdef BLOCK

COCOTB_TOPLEVEL = $(or $(TOP_$(BLOCK)),$(BLOCK))
COCOTB_TEST_MODULES = test_$(BLOCK)
VERILOG_SOURCES = $(wildcard $(SRC_DIR)/*.sv)
SIM_BUILD = sim_build/$(SIM)_$(BLOCK)
export COCOTB_RESULTS_FILE = $(SIM_BUILD)/results.xml
export PYTHONPATH := $(CURDIR):$(PYTHONPATH)
ifeq ($(SIM),verilator)
  COMPILE_ARGS += -Wno-fatal --timescale 1ns/1ps
  # same wave settings as the lab
  ifeq ($(WAVES),1)
    COMPILE_ARGS += --trace-fst --trace-structs
    SIM_ARGS += --trace
    ifeq ($(shell uname),Darwin)
      BREW_PREFIX := $(shell brew --prefix 2>/dev/null || echo /opt/homebrew)
      COMPILE_ARGS += -CFLAGS -I$(BREW_PREFIX)/include -LDFLAGS "-L$(BREW_PREFIX)/lib -llz4"
    endif
  endif
endif
include $(shell cocotb-config --makefiles)/Makefile.sim

else

.PHONY: all issues clean $(BLOCKS)
all: $(BLOCKS)

# always rebuild, otherwise a changed SRC_DIR can silently reuse the old design
$(BLOCKS) issues:
	@rm -rf sim_build/$(SIM)_$@
	@$(MAKE) --no-print-directory BLOCK=$@

clean:
	rm -rf sim_build dump.* __pycache__

endif
