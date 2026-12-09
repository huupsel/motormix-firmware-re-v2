# Encoder System - Quick Reference Guide

## At a Glance

### Hardware
```
8 Rotary encoders (no push)     → CC 0x40-0x47
1 Rotary encoder (with push)    → CC 0x48 (rotation) + 0x49 (push)
1 7-segment display (2 digits)  → Shows selection number
```

### MIDI Output
```
Rotation:  B0 <CC> <VALUE>
  CC:   0x40-0x48 (encoder number)
  VALUE: 0s RRRRRR where
         s = direction (1=CW, 0=CCW)
         RRRRRR = rotation size (1-63)

Push:      B0 49 01    (pressed)
           B0 49 00    (released)

Example:
  Rotary 1 clockwise 5 steps:   B0 40 45
  Rotary 1 counter-clockwise 3: B0 40 03
  Encoder push pressed:          B0 49 01
  Encoder push released:         B0 49 00
```

---

## Firmware Addresses (Critical)

| Address | Function | Trigger |
|---------|----------|---------|
| **0x04CF** | Timer 0 ISR - Main encoder scanner | Every ~5ms |
| **0x05FF** | Timer 2 ISR - Display multiplexer | Every ~20ms |
| **0x862E** | Serial RX ISR - MIDI receiver | Each MIDI byte |
| **0x0515** | Graphics dispatcher | B0 11 ... (LCD output) |

**Root cause diagram:**
```
Timer 0 (200 Hz) ──→ Scan encoders (0x04CF) ──→ Generate MIDI ──→ TX via UART
                  
Timer 2 (50 Hz)  ──→ Update display (0x05FF) ──→ Show menu item on 7-seg

UART RX ────────────→ Parse MIDI (0x862E) ───→ Update state (LCD, faders, etc)
```

---

## Value Encoding Quick Table

### Direction & Size
```
Clockwise rotation:
  0x41 = 1 step
  0x42 = 2 steps
  ...
  0x4C = 12 steps
  ...
  0x7F = 63 steps

Counter-clockwise:
  0x01 = 1 step
  0x02 = 2 steps
  ...
  0x0C = 12 steps
  ...
  0x3F = 63 steps
```

**Formula:** `VALUE = (direction << 6) | rotation_size`

Where:
- `direction` = 1 (clockwise) or 0 (counter-clockwise)
- `rotation_size` = 0x01 to 0x3F (1 to 63 decimal)

---

## State Machine (Hypothesis)

### Encoder Rotation
```
State 0: Reading encoders
  ├─ Read Phase A and B
  ├─ Compare with previous state
  └─ Count transitions
         ↓
State 1: Accumulate rotations
  ├─ Check if rotation_count ≥ threshold
  ├─ If NO: wait next ISR cycle
  └─ If YES: generate MIDI
         ↓
State 2: Send MIDI
  ├─ Calculate direction
  ├─ Calculate rotation size
  ├─ Encode as VALUE
  ├─ Send: B0 CC VALUE
  └─ Reset counter
         ↓
Back to State 0
```

### Push Button
```
State: Waiting
  ├─ Read button pin
  ├─ If pressed: apply debounce
  ├─ Debounce counter++
  │  if counter ≥ threshold:
  │    Send: B0 49 01
  │    Set state = Pressed
  └─ Else: reset counter
         ↓
State: Pressed
  ├─ Check if button released
  ├─ If released:
  │  Apply debounce
  │  counter++
  │  if counter ≥ threshold:
  │    Send: B0 49 00
  │    Back to Waiting
  └─ Else: reset counter
```

---

## Interrupt Timing

```
8051 Clock: 11.0592 MHz (typical)
Prescaler: ÷12 (standard UART/timer clock)

Timer 0 (Encoder scan):
  Reload: 0xEB (235)
  Mode: 16-bit or 11-bit auto-reload
  Period: ~5-10 ms
  Frequency: ~100-200 Hz
  
Timer 2 (Display):
  Reload: 0x???? (not fully decoded)
  Mode: 16-bit auto-reload
  Period: ~20 ms
  Frequency: ~50 Hz
  Purpose: Multiplex 7-segment digits

Serial (RX):
  Baud: 31250 (MIDI standard)
  Mode: 8-bit, 1 start, 1 stop
  Interrupt: On RX complete
```

---

## 7-Segment Display Mapping

### Digit Encoding (Standard 7-segment)

```
Segment layout:
     _A_
   F|   |B
     -G-
   E|   |C
     _D_

Value    Pattern  Display
 0x3F = 11111110 = "0"
 0x06 = 00000110 = "1"
 0x5B = 01011011 = "2"
 0x4F = 01001111 = "3"
 0x66 = 01100110 = "4"
 0x6D = 01101101 = "5"
 0x7D = 01111101 = "6"
 0x07 = 00000111 = "7"
 0x7F = 01111111 = "8"
 0x6F = 01101111 = "9"
```

### Display Multiplexing

```
ISR cycle:
  t=0ms:   Show digit 1 (encoder selection tens)
  t=20ms:  Show digit 2 (encoder selection ones)
  t=40ms:  Show digit 1 (repeat)
  
Persistence of vision hides flicker if >50Hz

Values shown: 00-99 (representing encoder/menu selection)
```

---

## Finding Encoder Code in Ghidra

### Key Search Patterns

**1. Find Timer 0 ISR:**
```
Search: 0x04CF
In Ghidra: Right-click → Go To Address
Expected: PUSH PSW, PUSH ACC, PUSH DPH, PUSH DPL, ...
```

**2. Find encoder scanning function:**
```
Called from 0x04CF around offset +0x20
Expected: MOV A, Pn (read port)
          CJNE A, Rn, ... (compare states)
          INC A / DEC A (count transitions)
```

**3. Find MIDI generation:**
```
Search for: 74 B0 (MOV A, #0xB0)
Followed by: LCALL 0x86BF (or similar TX function)
Pattern: 0xB0 → 0x40-0x49 → 0x00-0x7F
```

**4. Find display update:**
```
Search: 0x05FF (Timer 2 ISR)
Expected: MOV A, digit_pattern (7-seg encoding)
          LCALL display_driver (update display)
```

---

## Debug Breakpoints (Ghidra)

### Must-have breakpoints

```
0x04CF - Timer 0 ISR entry
  │ Monitor: Register A (should change as encoders move)
  │ Monitor: Rotation counter (0x50-0x57 approximately)
  └─ This fires every 5ms, too fast to watch manually

0x05DD - Encoder scan subroutine (called from 0x04CF)
  │ Monitor: Which encoder(s) changed
  │ Monitor: Phase A/B state
  │ Monitor: Transition detection
  └─ This is where the actual work happens

0x86BF - MIDI transmit function (approximate)
  │ Watch: Accumulator before call (should be B0, then CC, then VALUE)
  │ Trace: Confirm 3 bytes sent per rotation
  └─ Verify MIDI message format

0x862E - Serial RX ISR
  │ Watch: Incoming MIDI from DAW
  │ Trace: Where commands are routed
  └─ Understand command processing
```

---

## Common Issues & Solutions

### Problem 1: Encoder Not Generating MIDI
```
Likely causes:
1. Timer 0 ISR not firing (check timer setup)
2. Port read returning 0 (check I/O pins)
3. State comparison failing (check previous state storage)
4. Rotation counter never reaches threshold

Debug: Add breakpoint at 0x04CF, check if it's called
```

### Problem 2: 7-Segment Not Updating
```
Likely causes:
1. Timer 2 ISR not firing
2. Display data not being written
3. Multiplexing sequence broken

Debug: Check if 0x05FF is being called
```

### Problem 3: Push Button Not Working
```
Likely causes:
1. Button input pin not configured
2. Debounce counter wrong threshold
3. MIDI message not being generated

Debug: Monitor bit flags for button state
```

---

## Testing Checklist

- [ ] Connect Motor Mix to MIDI monitor
- [ ] Rotate each encoder individually
  - Verify CC values: 0x40, 0x41, ... 0x48
  - Verify direction bit (0x40-0x7F = CW, 0x00-0x3F = CCW)
  - Verify rotation size encoding
- [ ] Press push encoder
  - Should see: B0 49 01 (press)
  - Should see: B0 49 00 (release)
  - 7-segment should update
- [ ] Check 7-segment display
  - Verify it shows numbers 00-99
  - Verify it updates when push encoder changes value
- [ ] Test with Ghidra
  - Set breakpoints at ISR entries
  - Verify they're firing
  - Trace register values during rotation

---

## Related Documentation

- `ENCODER_SYSTEM_COMPLETE_ANALYSIS.md` - Full technical reference
- `PHASE9_MIDI_LCD_PROTOCOL_COMPLETE.md` - Other MIDI commands
- `LCD_GRAPHICS_HANDLER_ANALYSIS.md` - Display system (SysEx 0x11)

---

**Last Updated:** 2026-12-09  
**Status:** Complete analysis, ready for Ghidra deep-dive
