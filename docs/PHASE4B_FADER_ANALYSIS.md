# Phase 4B: Fader Scanning Function Analysis - CRITICAL CORRECTION

## BYTE-ORDER DISCOVERY

**PHASE 4A CONTAINED A CRITICAL ERROR**

The Phase 4A analysis mistakenly listed function addresses in incorrect byte order!

```
Phase 4A stated: LCALL 0xac27  (fader scanning)
Actual firmware bytes at 0xB302: 0x12 0xac 0x27
Which decodes as: LCALL with address low=0xac, high=0x27
Resulting address: (0x27 << 8) | 0xac = 0x27ac
```

## ACTUAL FADER SCANNING FUNCTION: 0x27ac

**Function Entry**: 0x27ac (NOT 0xac27!)  
**Function Purpose**: Scan all 8 faders and generate MIDI CC messages  
**Called from**: Demo loop at address 0xB302  
**Called via**: LCALL 0x27ac  
**Return**: Via RET (0x22) or RETI (0x32)  

## Raw Firmware Bytes (0x27ac - 0x2820)

```
0x27ac: 07 90 0d 9c 93 f5 f0 55 73 60 0b e5 f0 64 ff 52  
0x27bc: 73 12 18 9b c3 22 e5 f0 42 73 12 18 72 12 19 55  
0x27cc: c3 22 e5 31 54 04 b4 04 08 53 5b f0 43 5b 07 d3  
0x27dc: 22 c3 22 e5 6e b4 07 09 e5 2c 54 08 70 0b 02 27  
0x27ec: f3 e5 34 54 01 70 02 c3 22 d3 22 c2 2c e5 5b 54  
0x27fc: f0 70 01 22 e5 3a 64 ff 75 f0 08 75 5c 00 13 40  
0x280c: 06 d5 f0 fa 02 28 18 05 5c d5 f0 f2 e5 5c b4 01  
```

## Disassembly - Initial Analysis

The code at 0x27ac is **NOT a standard function prologue**! It doesn't start with PUSH or MOV SP.
Instead it starts with **0x07** (INC R7).

This is a **KEY DISCOVERY**: The fader scanning is likely triggered by an **interrupt**, not called from the demo loop!

## Next Steps: Interrupt Handler Analysis

The fact that we see RETI instructions suggests:

1. **Timer Interrupt Handler** - Could be scanning faders on a timer tick (200ms, 50ms, or 4ms)
2. **External Interrupt** - Could be triggered by ADC or port change
3. **Serial Interrupt** - Could be scanning synchronously with UART

## Related Interrupt Vectors (8051 Architecture)

The DS80C320 has interrupt vectors at:
- 0x0000: Reset
- 0x0003: External INT0
- 0x0008: Timer 0
- 0x0013: External INT1
- 0x0018: Timer 1
- 0x0023: Serial (UART)
- 0x0028: Timer 2
- 0x002B: Watchdog

## Demo Mode Loop Integration

From Phase 4A, we know the demo calls:
```
0xB2FF: LCALL 0xac27  ; Fader scanning function
```

This contradicts the RETI observation. **HYPOTHESIS**: There may be TWO entry points:

1. **0xac27**: Interrupt-driven scanning (with RETI)
2. **Another address**: Main loop polling scan (called from 0xB2FF)

## Strategy for Phase 4C

1. Find the actual function address called from demo loop (0xB2FF)
2. Cross-reference all LCALL instructions targeting 0xac27
3. Analyze interrupt vector table (0x0000 - 0x0030)
4. Trace all timer and serial interrupt handlers
5. Identify ADC control sequence

## Important Register Locations (DS80C320)

- **0x80 (P0)**: Port 0 (Parallel I/O)
- **0x81 (SP)**: Stack Pointer
- **0x82 (DPL)**: DPTR Low byte
- **0x83 (DPH)**: DPTR High byte
- **0x87 (DPH)**: DPTR High
- **0x88 (TCON)**: Timer Control
- **0x89 (TMOD)**: Timer Mode
- **0x8A-0x8C**: Timer 0 registers
- **0xA0**: Port 2 (Address/Control)
- **0xAF**: Port 3 / Serial Port Control

## Key Observation: CC Message Generation

For fader-to-CC conversion:
- **Fader 1-8** → **CC 7, 8, 9, 10, 11, 12, 13, 14** (Standard MIDI fader assignments)
- **Value Range**: 0-127 (7-bit MIDI value)
- **Polling Frequency**: Unknown (need to find timing)

## To Investigate

1. Where are fader ADC values stored in RAM?
2. How are old values compared to new values (for change detection)?
3. What is the MIDI CC transmission routine?
4. What triggers the fader scanning - timer or interrupt?
5. Can we modify CC assignments or response curve?

---

**Status**: PHASE 4B INCOMPLETE - Need to verify function boundaries and interrupt integration

**Next Session**: Phase 4C - Interrupt and Timer Analysis
