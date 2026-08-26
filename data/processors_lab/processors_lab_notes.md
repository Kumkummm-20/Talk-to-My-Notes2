# Processors Lab Notes (ECPC-311)

## Introduction to 8086 Microprocessor

The 8086 is a 16-bit microprocessor with a 20-bit address bus, allowing it to address 1 MB of memory. It uses segmented memory addressing: a physical address is computed as `Segment * 16 + Offset`. Registers are divided into general-purpose (AX, BX, CX, DX), segment (CS, DS, SS, ES), pointer/index (SP, BP, SI, DI), and the flag register.

## Experiment: Arithmetic Operations in Assembly

Basic addition/subtraction programs use `MOV` to load values into registers, `ADD`/`SUB` for the operation, and store the result back to memory or a register. Flags like Carry (CF), Zero (ZF), and Overflow (OF) are affected by arithmetic instructions and are commonly checked with conditional jumps (`JC`, `JZ`, `JO`) afterward.

**Viva question**: Why does the 8086 use segmented addressing instead of a flat 20-bit address directly? — Because its internal registers and ALU are 16-bit, so addresses are built by combining a 16-bit segment register (shifted left 4 bits) with a 16-bit offset, giving a 20-bit range without needing 20-bit-wide registers.

## Experiment: Sorting Using 8086 Assembly

Bubble sort implemented in assembly typically uses two nested loops with `CMP` and conditional jumps (`JG`/`JL`) to compare adjacent memory locations, and `XCHG` to swap values when out of order. Loop control commonly uses the `LOOP` instruction, which decrements CX and jumps if CX ≠ 0.

**Viva question**: What's the difference between `JMP` and `LOOP`? — `JMP` is an unconditional jump to a label. `LOOP` is a conditional jump specifically tied to the CX register: it decrements CX and jumps only if CX is nonzero, making it convenient for fixed-iteration loops without a separate `DEC`/`CMP`/`JNZ` sequence.

## Experiment: String Operations

The 8086 has dedicated string instructions: `MOVS` (move string), `CMPS` (compare string), `SCAS` (scan string), `LODS`/`STOS` (load/store string), often prefixed with `REP` to repeat based on CX. The `DF` (direction flag) determines whether SI/DI increment or decrement after each operation — controlled by `CLD` (clear, increment) or `STD` (set, decrement).

**Viva question**: What does the `REP` prefix do? — It repeats the following string instruction until CX becomes zero, decrementing CX after each iteration — effectively an automatic loop for string instructions.

## Interrupts

8086 interrupts are triggered via the `INT` instruction, which looks up a handler address in the Interrupt Vector Table (first 1KB of memory, 256 entries of 4 bytes each: offset + segment). `INT 21H` is commonly used in DOS-based lab exercises for I/O operations like reading a character or displaying a string.
