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