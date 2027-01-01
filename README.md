# Tiny Tapeout Project

An 8-bit single-cycle CPU for Tiny Tapeout with four 8-bit registers and a 4 instruction memory.

## Instruction Set Architecture

Instructions are 8 bits. The most significant bit is for immediate selection. This selects whether immediate constants are used or not.

For non immediate instructions (first bit 0), the next 3 bits select the operation, followed by 2 bits for each operand register. The output is stored in the first operand register (`R0 = R0 op R1`)

**Operations:**

| Op Code | Op |
| :-: | :-: |
| 000 | AND |
| 001 | OR  |
| 010 | XOR |
| 011 | ADD |
| 100 | SUB |

![Instruction Layout](images/instruction-0.png)


For immediate instructions (first bit 1), the next bit selects whether to add to the register (0), or to load into the register (1). The next 2 bits are the register address and the last 4 bits are the constant to load/add.


![Instruction Layout](images/instruction-1.png)

## Architecture

![Architecture Diagram](images/architecture-diagram.png)

## Physical Design Results

Results are from the TinyTapeout GitHub Actions a 50 MHz (20 ns) clock. The design fits in a Tiny Tapeout tile and passes DRC, LVS, antenna checks, and the Tiny Tapeout tests.

### Timing

There are no setup or hold violations.

| Metric | Setup | Hold |
| --- | :-: | :-: |
| Worst slack | +10.44 ns | +0.109 ns |


| Corner | Setup slack | Hold slack | Max clock |
| --- | :-: | :-: | :-: |
| Slow (SS, 100 °C, 1.60 V) | +10.44 ns | +0.875 ns | 104.6 MHz |
| Typical (TT, 25 °C, 1.80 V) | +12.87 ns | +0.313 ns | 204.1 MHz |
| Fast (FF, -40 °C, 1.95 V) | +13.83 ns | +0.109 ns | 310.0 MHz |

- Maximum clock: ~about 104.6 MHz, set by the slow corner: 1 / (20 ns - 10.44 ns)
- Critical path: pc[0] -> instruction memory -> register read -> ALU -> R0[3]
- Max slew: 66 pins cross the flow's 0.75 ns limit in the slow corner by up to 0.115 ns. Timing still passes with these slews included.

### Hold Buffers

The flow inserted 33 hold buffers mostly in places with little logic between flip flops.

| Location | Buffers |
| --- | :-: |
| SPI receive byte to instruction memory | 10 |
| SPI transmit shift register | 9 |
| SPI synchronizers | 6 |
| Register file | 4 |
| SPI bit counter | 2 |
| FSM state | 1 |
| MISO | 1 |

### Area

| Metric | Value |
| --- | :-: |
| Tile size | 161 × 111.52 µm |
| Utilization | 43.7% |
| Flip-flops | 97 |

### Power

Estimated power consumption is 0.52 mW at 50 MHz in the typical corner.

| Group | Power | Share |
| --- | :-: | :-: |
| Clock network | 0.239 mW | 46.2% |
| Flip-flops | 0.228 mW | 44.0% |
| Combinational logic | 0.051 mW | 9.8% |

### Layout

https://gds-viewer.tinytapeout.com/?pdk=sky130A&model=https%3A%2F%2Fraymondyz.github.io%2Ftinytapeout%2F%2Ftinytapeout.oas


**Instruction Memory:**

![Instruction Memory](/images/imem.png)

**ALU:**

![ALU](/images/alu.png)
