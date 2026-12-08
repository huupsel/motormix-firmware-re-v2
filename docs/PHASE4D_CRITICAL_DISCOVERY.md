# Phase 4D: Critical Discovery - Code vs Data Ambiguity

**Date:** December 8, 2026  
**Status:** Major finding requires Ghidra for proper resolution  
**Issue:** ROM table at 0x9c0d may actually contain CODE not DATA  

---

## The Mystery

The fader scanning wrapper function at 0x27ac uses:

```asm
0x27ad: 90 0d 9c    MOV DPTR, #0x9c0d   ; Load ROM address
0x27b0: 93          MOVC A, @A+DPTR     ; Read from code space
0x27b1: f5 f0       MOV 0xf0, A         ; Store result
```

This reads from address 0x9c0d using **MOVC** (Move from Code memory).

**But what's at 0x9c0d?**

```
0x9c0d: 12 9d 09 40 59 54 0f 45 f0 f5 59 12 9d 09 40 4e
        |
        └─ 0x12 = LCALL opcode!
```

The data at 0x9c0d starts with **0x12 (LCALL)**, which is an 8051 instruction!

---

## Two Possible Interpretations

### Interpretation 1: Data Table (Less Likely)
- 0x9c0d contains 8 bytes of configuration data
- Each byte is a parameter (channel, offset, etc.)
- MOVC reads these for fader configuration
- But why would the first byte be 0x12?

### Interpretation 2: Code Dispatch (More Likely)  
- 0x9c0d contains handler code, not data!
- MOVC reads an instruction from 0x9c0d
- This creates a **jump-table-like dispatch**
- Fader number determines which code to execute

---

## The Jump Table Hypothesis

8051 supports creating dispatch tables by:
1. Loading address base (0x9c0d)
2. Using MOVC to read instruction bytes
3. Executing them as code

This is a classic **ROM-based lookup** pattern!

**Possible scenario:**
```
If fader 0 → execute instruction at 0x9c0d
If fader 1 → execute instruction at 0x9c0e
If fader 2 → execute instruction at 0x9c11
...
If fader 7 → execute instruction at 0x9c28
```

Each location in the table contains an instruction that handles that fader.

---

## Critical Questions for Phase 4E

1. **Is 0x9c0d really code or data?**
   - Ghidra should identify it correctly

2. **What does register R7 contain?**
   - Is it a fader index (0-7)?
   - Or some other counter?

3. **What about the 3 LCALL instructions after RET in 0x27ac?**
   - 0x27c6: LCALL 0x7218
   - 0x27c9: LCALL 0x5519
   - Are these unreachable or is there missing code?

4. **What is register 0x73's purpose?**
   - Bit flags for which faders to scan?
   - Mode/state indicator?

---

## Blocking Issues

We cannot proceed accurately without:

1. **Ghidra IDA analysis** to properly identify code vs data boundaries
2. **Function 0x9b18 disassembly** - the actual fader handler
3. **Interrupt vector analysis** - to understand timing
4. **ADC peripheral documentation** for the DS80C320

---

## Next Session Requirements

### Must Do:
- [ ] Launch Ghidra with proper 8051 processor module
- [ ] Import motormix_v2.02.bin firmware
- [ ] Analyze 0x27ac wrapper function
- [ ] Analyze 0x9b18 handler function
- [ ] Identify all interrupt handlers

### Recommended Reading:
- Atmel/Maxim DS80C320 datasheet (ADC section)
- 8051 instruction set manual
- 8051 optimization techniques

---

## Sessions Summary - What We Know

| Discovery | Location | Status |
|-----------|----------|--------|
| Bootloader exists | 0x0000 | Confirmed ✓ |
| Interrupt table | 0x0000-0x0030 | Needs analysis |
| Demo mode triggers | SHIFT button | ✓ Found |
| Demo loop | 0xB2FF | ✓ Disassembled |
| Fader wrapper | 0x27ac | ✓ Found (22 bytes) |
| Fader handler | 0x9b18 | ⚠️ NOT YET |
| ROM table/code | 0x9c0d | ❓ Ambiguous |
| UART transmit | Unknown | ❌ To find |
| ADC setup | Unknown | ❌ To find |
| MIDI CC mapping | Unknown | ❌ To find |

---

## Why This Matters

If we can understand:
1. How fader values are read
2. How they're converted to MIDI CC
3. How they're sent over serial

Then we can:
- **Modify CC assignments** (use different channels)
- **Change response curves** (logarithmic, exponential)
- **Add custom functionality** (mute buttons, mode switching)
- **Remap hardware** (use buttons as faders, faders as buttons)

---

**Status**: PHASE 4D AWAITS GHIDRA  
**Next Step**: Session with Ghidra GUI for proper analysis  
**Estimated Time**: 1-2 hours for Ghidra analysis of key functions
