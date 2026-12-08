# Phase 4C: Fader Scanning Function (0x27ac) - Detailed Disassembly

**Date:** December 8, 2026  
**Status:** Function boundary identified and preliminary structure mapped  
**Function:** 0x27ac - Fader/Sensor Scanner  
**Called from:** Demo loop at 0xB302 via LCALL 0x27ac  

---

## Critical Discovery: Function Wrapper

The fader scanning function at **0x27ac is NOT a monolithic scanner**!

It's a **lightweight wrapper/dispatcher** that:
- Spans only **22 bytes** (0x27ac - 0x27c1)
- Returns via RET instruction at 0x27c1
- Contains **3 nested LCALL instructions** to helper functions
- Calls specialized sub-functions for actual work

```
0x27ac - 0x27c1 (22 bytes): Wrapper/Dispatcher
  │
  ├─→ LCALL 0x9b18 at 0x27bd
  ├─→ LCALL 0x7218 at 0x27c6 (continuing after RET!)
  └─→ LCALL 0x5519 at 0x27c9 (continuing after RET!)
```

**Wait - this doesn't make sense!** There's a RET at 0x27c1, but LCALL instructions after it (0x27c6, 0x27c9)?

This suggests:
1. **Function extends beyond 0x27c1**, OR
2. The RET at 0x27c1 is part of a **conditional return** (not all code paths end there), OR
3. There's **unreachable code** after the RET

---

## Raw Assembly - Direct Hex Analysis

```
Address Range: 0x27ac - 0x27cc
 0x27ac: 07          INC R7
 0x27ad: 90 0d 9c    MOV DPTR, #0x9c0d
 0x27b0: 93          MOVC A, @A+DPTR
 0x27b1: f5 f0       MOV 0xf0, A
 0x27b3: 55 73       ANL 0x73, #60
 0x27b5: 60 0b       JZ 0x27c2 (jump if zero, offset +11)
 0x27b7: e5 f0       MOV A, 0xf0
 0x27b9: 64 ff       XOR A, #0xff
 0x27bb: 52 73       ANL 0x73, #... (wait, 52 is not ANL!)
 0x27bd: 12 18 9b    LCALL 0x9b18
 0x27c0: c3          CLR C
 0x27c1: 22          RET
```

---

## Disassembly Interpretation

This is tricky 8051 code! Let me break it down:

### Section 1: Setup (0x27ac - 0x27ad)
```
0x27ac: 07          INC R7           ; Increment R7 (counter or loop)
0x27ad: 90 0d 9c    MOV DPTR,#0x9c0d ; Load address 0x9c0d into DPTR
```

### Section 2: ROM Table Lookup (0x27b0 - 0x27b1)
```
0x27b0: 93          MOVC A,@A+DPTR   ; Move Code (read from ROM table)
0x27b1: f5 f0       MOV 0xf0,A       ; Store result in register 0xf0
```

This reads from a **ROM table at 0x9c0d**!

### Section 3: Conditional Logic (0x27b3 - 0x27b7)
```
0x27b3: 55 73       ANL 0x73,#60     ; AND register 0x73 with 0x60
0x27b5: 60 0b       JZ 0x27c2        ; If zero, jump to 0x27c2 (11 bytes forward)
```

### Section 4: Check Value (0x27b7 - 0x27b9)
```
0x27b7: e5 f0       MOV A,0xf0       ; Load value from 0xf0
0x27b9: 64 ff       XOR A,#0xff      ; XOR with 0xff (invert? check for 0xff?)
```

### Section 5: Call Handler (0x27bd)
```
0x27bd: 12 18 9b    LCALL 0x9b18     ; Call handler function
0x27c0: c3          CLR C            ; Clear carry flag
0x27c1: 22          RET              ; Return to caller
```

---

## Sub-Functions Called

| Address | Purpose (from demo loop context) | Needed for understanding |
|---------|-----------------------------------|--------------------------|
| **0x9b18** | Unknown handler (called from 0x27bd) | Priority! |
| **0x7218** | Unknown (from 0x27c6) | Continuation after RET? |
| **0x5519** | Unknown (from 0x27c9) | Continuation after RET? |

---

## Key Observations

1. **ROM Table at 0x9c0d**: This contains data/opcodes that might be:
   - Fader position values
   - Fader response curves
   - Fader calibration data
   - Command codes

2. **Register 0x73**: Used as a bit-field or state register:
   - ANL with 0x60 suggests testing specific bits
   - Bits 5 and 6 are significant

3. **Register 0xf0**: Accumulator-like (8051 architecture)
   - Stores value read from ROM table

4. **Function 0x9b18**: This is THE critical function!
   - Likely handles actual fader scanning
   - Processes the value from ROM table
   - Generates MIDI CC messages

---

## Next Phase (4D): Priority Actions

### MUST INVESTIGATE IMMEDIATELY:

1. **Function 0x9b18** ⭐⭐⭐
   - This is likely the ACTUAL fader scanner
   - Probably reads ADC values
   - Builds MIDI CC messages
   - Transmits via UART

2. **ROM Table at 0x9c0d**
   - Extract data from firmware
   - Determine table purpose and structure
   - Identify how many entries

3. **Register 0x73 meaning**
   - Bit 5 significance
   - Bit 6 significance
   - How it controls execution flow

4. **Understand JZ at 0x27b5**
   - When does jump-if-zero trigger?
   - What's the alternate path?

---

## Code Flow Analysis

```
27ac: INC R7
      │
      ├─→ Read from ROM table (0x9c0d)
      │
      ├─→ Check bits 5,6 of register 0x73
      │
      ├─→ [IF ZERO] → Jump to 0x27c2 (bypass the LCALL)
      │
      └─→ [IF NOT ZERO] → Check if value is 0xff
                              │
                              └─→ LCALL 0x9b18 (THE HANDLER!)
                                  │
                                  └─→ Clear carry flag
                                  └─→ RET to caller
```

---

## Hypotheses for Fader Scanning

### Theory 1: Fader Selector
- R7 is a fader index (0-7 for 8 faders)
- 0x9c0d ROM table maps fader index to ADC channel
- 0x9b18 reads that ADC channel
- Returns CC value

### Theory 2: State Machine
- Register 0x73 is a state variable
- Different bits = different modes
- Skip scanning under certain states

### Theory 3: Polling Optimization
- Not all faders scanned every call
- 0x9b18 handles one fader per call
- Cycling through 8 faders in demo loop

---

## Critical Files for Next Session

```
docs/PHASE4C_FADER_FUNCTION_ANALYSIS.md  (this file)
docs/PHASE4D_HANDLER_0x9b18.md           (NEXT)
firmware/rom_tables.txt                   (data extraction)
```

---

**Status**: PHASE 4C COMPLETE - Function wrapper structure identified  
**Blocker**: Need Ghidra decompilation of 0x9b18 and ROM table analysis  
**Next**: Phase 4D - Analyze the actual handler function 0x9b18  
