# Verification 

These testbenches run on the design in `../src`. The results below are for commit `abb798a`, so rerun them after any design change.

## Result
All 41 tests pass, covering every module, the SPI slave on its own, and the whole chip. Two open issues need a decision from the group. They have their own tests, which fail on purpose until the issues are fixed.

## How to run it
It uses the same setup as the DV lab: cocotb 2.1.0, Verilator and GTKWave. Activate the lab's virtual environment (or run `pip install -r requirements.txt` in a new one), then run these from this folder:

- `make -k all` runs every testbench.
- `make spi_slave` (or any other module name) runs one.
- `make issues` runs the two tests that currently fail.
- `make chip WAVES=1` also saves `dump.fst` for GTKWave.

## What is tested
- **ALU:** every operation with all 65,536 input pairs.
- **Control unit:** all 256 instructions, including the unused opcodes, which must not write a register.
- **Register file:** reset, writing one register without changing the others, no write without enable, both read ports, and 2,000 random cycles.
- **Program counter:** counting, holding, wrapping from 3 to 0, and reset from every value.
- **Instruction memory:** writing, reading back, and no write without enable.
- **FSM:** the load, execute, read-back order, every combination of state, PC and `rx_valid`, and reset from every state.
- **Datapath:** all 256 instructions, results that feed the next instruction, overflow and underflow, and 1,000 random programs. The registers are checked after every instruction.
- **SPI slave:** all 256 byte values in both directions at once, 300 transfers with clocks of unrelated speed and offset, bytes cut off after 1 to 7 bits, traffic while not selected, and reset partway through a byte.
- **Whole chip, through its pins only:** the example from the docs, all 256 instructions, 200 random programs with unrelated clocks, reset during load, execute and read-back, cut-off bytes, traffic while not selected, and the output pins.

The expected register values come from a small Python model of the CPU in `cpu.py`, written from the ISA description in the docs.

## Code coverage
The whole-chip tests alone reach 52 of 53 lines of the design (98.1%, measured with Verilator). The missed line is the FSM's `default` case, which handles a state the design never enters.

## Open issue

### The chip needs a slower SPI clock than the capstone suggests
**What happens:** with SCLK at 1/10 of the chip clock, R0 reads back as `00` instead of `08`. The capstone PDF says the slave must be at least 2x as fast as the master.

**Why:** the chip loads the first reply byte when SCLK falls after the last instruction bit. By then it must have synchronized the bit and run all 4 instructions.

**Measured limits:** I tried 40 random clock offsets at each speed. The whole chip was reliable from 1/12 and slower, and sometimes failed between 1/10.5 and 1/11.5. The SPI slave alone was reliable from 1/6.

**Test:** `test_issues.py`, `test_sclk_at_clk_over_10`

