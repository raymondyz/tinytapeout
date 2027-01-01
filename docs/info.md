<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

Bruin Tapeout CPU is an 8-bit CPU with four 8-bit registers (R0 to R3) and room for four instructions. A microcontroller loads a program and reads back the results over SPI.

![Architecture Diagram](architecture-diagram.png)

The CPU repeats three steps:

1. **Load:** receive four instruction bytes over SPI.
2. **Execute:** run the four instructions, one per clock cycle.
3. **Read back:** send R0, R1, R2 and R3 over SPI, then return to step 1.

Registers are cleared on reset and keep their values from one program to the next.

### Instructions

Each instruction is 8 bits. The most significant bit selects the format.

**Register instructions** (`0 ooo dd ss`) compute `Rd = Rd op Rs`. Rd is labelled Register 0 in the figure, and Rs is Register 1.

![Register instruction layout](instruction-0.png)

| Opcode | Operation |
| :-: | :-: |
| 000 | AND |
| 001 | OR |
| 010 | XOR |
| 011 | ADD |
| 100 | SUB |

Opcodes 101 to 111 do nothing.

**Immediate instructions** (`1 e dd cccc`) add the constant to Rd (`e` = 0) or load it into Rd (`e` = 1). The constant is unsigned, from 0 to 15.

![Immediate instruction layout](instruction-1.png)

## How to test

Connect an SPI controller using mode 0, most significant bit first, with SCLK no faster than 1/16 of the project clock (3.125 MHz with a 50 MHz clock).

| Pin | Signal |
| --- | --- |
| `uio[0]` | CS_N |
| `uio[1]` | MOSI |
| `uio[2]` | MISO |
| `uio[3]` | SCLK |

1. Reset the project.
2. Pull CS_N low and send the program `C5 D3 31 A7`. Ignore the bytes received.
3. Send four dummy bytes. The bytes received are R0 to R3, and should be `08 03 07 00`.

| Byte | Instruction |
| :-: | --- |
| `C5` | Load 5 into R0 |
| `D3` | Load 3 into R1 |
| `31` | R0 = R0 + R1 |
| `A7` | Add 7 to R2 |

Always send all four instructions and all four dummy bytes. The CPU counts bytes, and raising CS_N does not restart the count.

## External hardware

An SPI controller, such as the microcontroller on the Tiny Tapeout demo board.
