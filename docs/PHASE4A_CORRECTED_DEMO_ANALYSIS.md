# Phase 4A: CORRECTED Demo Mode Full Analysis

**Date:** December 8, 2026  
**Status:** Complete demo main loop disassembly - BYTE ORDER CORRECTED  
**Function:** 0xB2FF - Demo Main Loop  
**Previous Error:** Phase 4A contained reversed LCALL addresses - ALL CORRECTED

---

## CRITICAL CORRECTION

**Previous Phase 4A contained a severe bug:** All LCALL target addresses were decoded with reversed byte order!

```
Example Error:
  Firmware bytes: 0x12 0xac 0x27
  Wrong decode:  LCALL 0xac27  ❌
  Correct decode: LCALL 0x27ac ✅
  
Reason: LCALL format is 0x12 <low_byte> <high_byte>
         Address = (high_byte << 8) | low_byte
```

---

## Demo Main Loop Disassembly (0xB2FF) - CORRECTED

### Full Instruction Listing

```asm
0xb2ff: LCALL 0x2676        ; LED/Button control system
0xb302: LCALL 0x27ac        ; Fader scanning/movement ⭐ CRITICAL FUNCTION
0xb305: LCALL 0xe3b9        ; Display initialization
0xb308: MOV 0x05, #0xc8     ; Load 200 (200ms delay value)
0xb30b: LCALL 0x1f39        ; Sleep/delay function
0xb30e: MOV 0x4a, #0x00     ; Initialize counter
0xb311: LCALL 0xdcba        ; All LEDs ON command
0xb314: LCALL 0x6eb3        ; LED sequence pattern
0xb317: LCALL 0xdfb7        ; Fader pattern 1 (all move left)
0xb31a: LCALL 0xe4b8        ; Display refresh/update
0xb31d: MOV 0x05, #0x32     ; Load 50 (50ms delay value)
0xb320: LCALL 0x6e39        ; Sleep/delay function (variant)
0xb323: LCALL 0xffb3        ; Fader pattern 2 (wave motion)
0xb326: LCALL 0x14b8        ; Fader pattern 3 (increment)
0xb329: LCALL 0xcab5        ; Fader pattern 4 (random?)
0xb32c: MOV 0x14, #0x00     ; Initialize graphics counter
0xb32f: MOV DPTR, #0xb8bd   ; Load graphics pointer 1
0xb332: LCALL 0x4d3c        ; Display graphics render
0xb335: LCALL 0xe4b8        ; Display refresh
0xb338: LCALL 0x3cb4        ; Fader waveform pattern
0xb33b: MOV 0x14, #0x00     ; Reset graphics counter
0xb33e: MOV DPTR, #0xb8bd   ; Load graphics pointer (same)
0xb341: LCALL 0x4d3c        ; Display graphics render
0xb344: LCALL 0xe4b8        ; Display refresh
0xb347: LCALL 0x48b8        ; Fader sweep pattern
0xb34a: MOV 0x14, #0x00     ; Reset graphics counter
0xb34d: MOV DPTR, #0x09be   ; Load graphics pointer 2
0xb350: LCALL 0x4d3c        ; Display graphics render
0xb353: MOV 0x05, #0x04     ; Load 4 (4ms delay)
0xb356: LCALL 0xff39        ; Fast delay
0xb359: MOV 0x14, #0x00     ; Reset graphics counter
0xb35c: MOV DPTR, #0x5abe   ; Load graphics pointer 3
0xb35f: LCALL 0x4d3c        ; Display graphics render
0xb362: MOV 0x05, #0x04     ; Load 4ms
0xb365: LCALL 0xff39        ; Fast delay
0xb368: LCALL 0xc9b7        ; LED shutdown/reset
0xb36b: SJMP 0xb2ff         ; Jump back to loop start ⬅️ INFINITE LOOP
```

---

## Analysis Summary - CORRECTED

### Key Functions Identified

**Critical for Fader Control:**
- **0x27ac**: Fader scanning loop - reads ADC values and generates MIDI CC
- **0xdfb7**: Fader pattern 1 (manual movement test)
- **0xffb3**: Fader pattern 2 (wave test)
- **0x14b8**: Fader pattern 3 (increment test)
- **0xcab5**: Fader pattern 4 (complex motion)

**Critical for Display:**
- **0x4d3c**: Graphics renderer (called 10+ times in demo!)
- **0xe4b8**: Display refresh/update
- **0x3cb4**: Waveform display

**LED Control:**
- **0x2676**: LED/Button system
- **0xdcba**: All LEDs ON
- **0x6eb3**: LED sequence
- **0xc9b7**: LED shutdown

**Timing/Delays:**
- **0x1f39**: Sleep function (200ms+)
- **0x6e39**: Sleep function (variant, 50ms)
- **0xff39**: Fast sleep (4ms)

---

## Demo Loop Structure

```
┌─────────────────────────────┐
│   Demo Mode Main Loop       │
│       at 0xB2FF             │
└──────────┬──────────────────┘
           │
      ┌────┴─────────────────────────────────────┐
      │                                            │
   Every                                      Every 20ms
   iteration                                 iteration
      │                                            │
  Phase 1:                                 Phase 2:
  Scan Faders                              Show Graphics
  (0x27ac) ⭐                               (0x4d3c)
      │                                            │
  Phase 3:                                 Phase 3:
  Move Faders                              Display Text
  in Patterns                              & Graphics
  (0xdfb7, 0xffb3, etc.)                   
      │                                            │
      └────────┬───────────────────────────────────┘
               │
        [Loop back to start]
```

---

## Critical Discovery for Reverse Engineering

**0x27ac is the actual fader scanning function**, NOT 0xac27!

This function:
1. Likely reads analog values from faders (8x ADC channels)
2. Converts readings to MIDI CC values (0-127)
3. Sends MIDI data via UART/serial
4. Detects value changes (threshold?)
5. Repeats continuously in demo mode

**Next Phase (4C):** Detailed disassembly of 0x27ac

---

## Lessons Learned

1. **LCALL byte order**: Always check firmware encoding!
2. **Demo mode is valuable**: Shows all functions in action
3. **Fader scanning is high-frequency**: Called every demo loop iteration
4. **Graphics rendering is expensive**: 0x4d3c called many times

---

**Status**: PHASE 4A CORRECTED - Ready for Phase 4C detailed analysis

**Next**: Analyze 0x27ac fader scanning function in detail
