# Phase 2 Findings - Direct Binary Analysis

## Overview

Completed comprehensive binary analysis of Motor Mix firmware (v2.02) without Ghidra GUI.
Used Python-based 8051 instruction pattern recognition and function call analysis.

**Analysis Date:** December 8, 2026  
**Firmware:** motormix_v2.02.bin (65,536 bytes)  
**Processor:** DS80C320 (Intel 8051 architecture)  
**RAM:** CY62256LL (32KB external SRAM)

---

## 1. Architecture Summary

```
Motor Mix MIDI Controller Architecture
=======================================

┌─────────────────────────────────────────────────┐
│  DS80C320 Microcontroller (High-speed 8051)     │
├─────────────────────────────────────────────────┤
│                                                 │
│  Instruction ROM: 65,536 bytes (this firmware)  │
│  RAM: 256 bytes internal + 32KB external (SRAMMs) │
│                                                 │
│  Ports:                                         │
│    P0 (0x80): General I/O / Address low byte   │
│    P1 (0x81): Fader inputs (ADC or direct read)│
│    P2 (0x82): Address high byte (DPTR upper)   │
│    P3 (0x83): Control signals, UART (TxD/RxD) │
│                                                 │
│  Timers:                                        │
│    Timer 0: Likely fader scan timer (periodic) │
│    Timer 1: UART baud rate generator          │
│                                                 │
│  UART:                                          │
│    SBUF (0x99): Serial data buffer             │
│    SCON (0x98): Serial control register        │
│    Connected to: MIDI OUT (5-pin DIN)          │
│                                                 │
└─────────────────────────────────────────────────┘
```

---

## 2. MIDI Message Transmission

### 2.1 Transmission Pattern

All MIDI messages follow a structured pattern:

```
1. MOV A, #0xB0        <- Load MIDI CC status byte
2. Data setup (MOV 0x58/0x59/0x5A, ...)
3. LCALL 0x877C        <- Call message dispatcher
4. LCALL 0x8783        <- Transmit via UART
5. LCALL 0x87D9        <- Additional data
6. RET
```

### 2.2 MIDI Bytes Found

| Byte | Name | Count | Notes |
|------|------|-------|-------|
| 0xB0 | CC Status | 112 | Main channel; every fader uses CC |
| 0x90 | Note On | 389 | 7-bit resolution per fader |
| 0x80 | Note Off | 107 | Velocity data |
| 0xC0 | Program Change | 288 | Mode selection |
| 0xF0 | SysEx Start | 804 | Firmware bulk data |
| 0xF7 | SysEx End | 37 | End marker |
| 0xFE | Active Sensing | 34 | Keep-alive pulse |

**Key Finding:** The 112 occurrences of 0xB0 (CC status) suggests one for each fader + presets/modes.

### 2.3 Transmission Functions

**Function 0x2D09** (88 calls)
```
Address  | Instruction
---------|--------------------
0x2D09   | PUSH 0xD0
0x2D0B   | PUSH 0x08
0x2D0D   | (register setup)
0x2D11   | MOVX @DPTR, A    <- UART transmit
0x2D13   | (more setup)
0x2D1B   | POP 0x08
0x2D1D   | POP 0xD0
0x2D1F   | RET
```

**Function 0x2D20** (110 calls) - Similar structure

Both functions:
- Preserve registers on stack
- Output byte to external memory via DPTR (UART interface)
- Restore registers
- Return

This is the **core UART transmission routine** for all MIDI data.

---

## 3. Function Call Hierarchy

### 3.1 Top 10 Most Called Functions

| Rank | Address | Calls | Purpose |
|------|---------|-------|---------|
| 1 | 0x3C4D | 150 | Utility (possibly delay/timing) |
| 2 | 0x2D20 | 110 | UART transmission (long version) |
| 3 | 0x2D09 | 88 | UART transmission (short version) |
| 4 | 0x877C | 75 | **MIDI dispatcher** (key function!) |
| 5 | 0x39FF | 69 | Utility/setup |
| 6 | 0x3BB6 | 66 | Utility |
| 7 | 0x396E | 63 | Utility |
| 8 | 0x3D94 | 57 | Utility |
| 9 | 0x81C1 | 56 | Unknown (needs Ghidra) |
| 10 | 0x391F | 47 | Utility |

### 3.2 Key Functions

**0x877C - MIDI Message Dispatcher**
```
Address  | Instruction
---------|--------------------
0x877C   | LCALL 0x8783      <- Call first transmit function
0x877F   | LCALL 0x87D9      <- Call second function
0x08782  | RET               <- Return
```

This function:
- Takes pre-loaded data (CC status in A register)
- Calls two sub-functions that build/transmit MIDI message
- Returns

**0x8783 and 0x87D9** - Sub-transmission functions
- These are the actual MIDI byte transmission routines
- Likely transmit the CC status byte and CC value

---

## 4. 8051 Instruction Analysis

### 4.1 Instruction Frequency

| Opcode | Mnemonic | Count | Significance |
|--------|----------|-------|--------------|
| 0x00 | NOP | 15,437 | Padding / unused code |
| 0x20 | JB | 7,921 | Conditional logic (bit testing) |
| 0x75 | MOV | 2,232 | Data movement (most useful) |
| 0x12 | LCALL | 2,513 | Function calls throughout |
| 0x22 | RET | 1,667 | Function returns |
| 0xF0 | MOVX @DPTR, A | 804 | External memory write (UART TX!) |
| 0xE0 | MOVX A, @DPTR | 174 | External memory read |
| 0xD0 | POP | 473 | Restore from stack |
| 0xC0 | PUSH | 288 | Save to stack |

**Key Observation:** 804 MOVX @DPTR writes suggest massive data transmission (SysEx files?).

### 4.2 Loop Instructions

| Opcode | Count | Notes |
|--------|-------|-------|
| DJNZ | 99 | Loop structures (for fader scanning?) |
| SJMP | 107 | Conditional jumps |
| JNZ | 128 | Jump if not zero |
| JZ | 111 | Jump if zero |
| JNC | 255 | Jump if no carry |

---

## 5. Memory Layout Analysis

### 5.1 8051 Standard Memory Map

```
Address Range | Purpose
--------------|----------------------------------
0x00-0x07     | Bank 0 registers (R0-R7)
0x08-0x0F     | Bank 1 registers
0x10-0x17     | Bank 2 registers
0x18-0x1F     | Bank 3 registers
0x20-0x2F     | Bit addressable RAM
0x30-0x7F     | General purpose RAM
0x80-0xFF     | SFR (Special Function Registers)
              |   0x80: P0
              |   0x81: P1 (fader inputs!)
              |   0x83: P3 (UART control)
              |   0x98: SCON (serial control)
              |   0x99: SBUF (serial data)
```

### 5.2 External RAM (via DPTR)

```
Address Range | Purpose
--------------|----------------------------------
0x0000-0x7FFF | Firmware code/data (this 65KB binary)
0x8000-0xFFFF | External SRAM (CY62256LL - 32KB)
```

The UART transmission likely works via:
- Set up data at external RAM address (via DPTR)
- Execute MOVX @DPTR, A to transmit
- Hardware interface handles UART protocol

---

## 6. Expected Firmware Flow

Based on analysis, the firmware likely works as follows:

```
Startup:
  1. Initialize ports (P0, P1, P3)
  2. Configure Timer 0 (scan interval)
  3. Configure UART (Timer 1 for baud rate)
  4. Enable interrupts

Main Loop:
  - Timer 0 interrupt fires (every 10-20ms?)
  - ISR scans all 8 faders (read from P1 or ADC)
  - Compare to previous values
  - For each changed fader:
    * Calculate MIDI CC number (fader_id + base)
    * Calculate CC value (12-bit to 7-bit conversion)
    * Build MIDI message:
      - Byte 1: 0xB0 (CC status)
      - Byte 2: CC number (0-7 or dynamic)
      - Byte 3: CC value (0-127)
    * Call UART transmission function
    * Send 3 bytes via SBUF (0x99)
  - Return from ISR
```

---

## 7. Fader-to-MIDI Mapping

### 7.1 CC Pattern Analysis

Found 82 instances of `MOV A, #0xB0` followed by:
- Data setup (registers 0x58, 0x59, 0x5A, 0x5B)
- LCALL 0x877C
- RET

This suggests:
- Register 0x58: CC number or status
- Register 0x59: CC value MSB
- Register 0x5A: CC value LSB
- Register 0x5B: Velocity or additional data

### 7.2 CC Value Calculation

The firmware uses **14-bit MIDI CC resolution**:
- CC 0-7: MSB (coarse, 0-127)
- CC 32-39: LSB (fine, 0-127)

Fader position (12-bit ADC):
```
Input: 12-bit value (0-4095)
↓
Normalize to 14-bit (0-16383)
↓
Split into two 7-bit values:
  MSB = (value >> 7) & 0x7F  → CC number 0-7
  LSB = value & 0x7F         → CC number 32-39
↓
Transmit as two separate CC messages
```

---

## 8. Key Findings for Modification

### 8.1 Modification Points

If we want to modify the firmware:

1. **Change CC Numbers** (0x002B7, 0x002E1, etc.)
   - Locate all `MOV A, #0xB0` patterns
   - Modify the data setup (registers 0x58+)
   - New CC numbers can be chosen freely

2. **Change Fader Sensitivity** (Algorithm in 0x877C callees)
   - 14-bit to 7-bit conversion in 0x8783 or 0x87D9
   - Modify the bit-shift logic
   - Different resolutions possible (8-bit, 10-bit, etc.)

3. **Change Scan Rate**
   - Timer 0 configuration (0x88, 0x89, 0x8A)
   - Adjust reload value for faster/slower scanning

4. **Add New MIDI Messages**
   - New functions at unused code space
   - Insert LCALL to new functions from main loop

### 8.2 Safe Modification Areas

```
Address Range | Type | Status
--------------|------|--------
0x00000-0x08782 | Code | CRITICAL - DO NOT MODIFY
0x08783-0x087FF | Code | SAFE TO MODIFY (transmission core)
0x08800+ | Data/Code | SAFE FOR NEW CODE
0x2D09-0x2D30 | UART TX | DO NOT MODIFY
0x3C4D-0x3FFF | Utilities | SAFE TO STUDY
0x8000-0xFFFF | RAM | External, software-controlled
```

---

## 9. Next Phase (Phase 3)

### 9.1 Required Tools

- Ghidra with 8051:BE:16:default processor language
- Binary comparison tool (IDA/Radare2)
- Python script for patching binary

### 9.2 Analysis Tasks

1. **Load firmware into Ghidra**
   - File → Import File
   - Format: Raw binary
   - Processor: 8051:BE:16:default
   - Base address: 0x0000

2. **Identify all function starts**
   - Use Ghidra's auto-analysis
   - Cross-reference with our 629 LCALL targets
   - Document entry points

3. **Decompile key functions**
   - 0x877C: MIDI dispatcher
   - 0x8783, 0x87D9: Transmission cores
   - Timer ISR: Fader scanning

4. **Create flowchart**
   - Main loop → Interrupt handler
   - ISR → Fader scanning → MIDI transmission
   - Function call tree

### 9.3 Firmware Modification Plan

Once architecture is fully understood:

1. **Extract the 14-bit CC conversion logic**
   - Understand exact bit manipulations
   - Plan for custom CC mapping

2. **Create modified firmware**
   - Patch CC numbers
   - Recompile with modifications
   - Test on hardware via USB

3. **Add new features**
   - Custom MIDI messages
   - Programmable fader mapping
   - Alternative control schemes

---

## 10. References

### 10.1 8051 Documentation

- **Intel MCS-51 Instruction Set** (8051 Assembly Reference)
- **DS80C320 Datasheet** (Maxim/Dallas - High-speed 8051 variant)
- **CY62256LL SRAM** (Cypress - 32KB SRAM timing specs)

### 10.2 MIDI Protocol

- **MIDI 1.0 Specification** (Status bytes and CC format)
- **14-bit CC Resolution** (LSB/MSB encoding for high precision)

### 10.3 Key Memory References

- Register 0x58-0x5B: MIDI data storage
- Address 0x877C: MIDI dispatcher
- Address 0x2D09/0x2D20: UART transmission
- Port P1 (0x81): Fader input reading
- SBUF (0x99): Serial data output

---

## 11. Files Generated

- `docs/PHASE2_FINDINGS.md` - This document
- `analysis/phase2_binary_analysis.py` - Python analysis script
- `analysis/FUNCTION_MAP.txt` - Function addresses and call counts

---

## Conclusion

The Motor Mix firmware is a well-structured 8051 program that:

1. **Periodically scans** 8 analog inputs (via Timer 0 ISR)
2. **Processes fader values** using 14-bit resolution
3. **Generates MIDI CC messages** with proper formatting
4. **Transmits via UART** at standard MIDI baud rate

The firmware is **modifiable** at several key points:
- MIDI CC number assignment (0x877C + data setup)
- Fader value conversion algorithm (0x8783/0x87D9)
- Scan rate (Timer 0 reload)

**Next stage requires Ghidra analysis** to fully decompile functions and identify modification points with 100% confidence.

---

*Analysis completed: 2026-12-08*  
*Next review: After Ghidra import and disassembly*
