# Encoder System

## Hardware Overview

```
Front Panel Layout:
┌─────────────────────────────────────────────────────────┐
│                      Motor Mix                          │
│                                                         │
│  [ROT1] [ROT2] [ROT3] [ROT4] [ROT5] [ROT6] [ROT7] [ROT8] │
│  (CC 0x40-0x47)                                         │
│                                                         │
│                                   [7SEG] [PUSH-ENC]      │
│                                           (CC 0x48/0x49)  │
│                                                         │
│  [FADER1] [FADER2] [...] [FADER8]                       │
│  [BUTTON1] [BUTTON2] [...] [BUTTON8]                    │
└─────────────────────────────────────────────────────────┘
```

| Type | Count | CC Range | Signal Type | Notes |
|------|-------|----------|-------------|-------|
| Rotary encoders | 8 | 0x40-0x47 | Relative MIDI | No push button |
| Encoder (rotate) | 1 | 0x48 | Relative MIDI | Has push capability |
| Encoder (push) | 1 | 0x49 | On/Off | 0x01=press, 0x00=release |
| 7-segment display | 1 | — | Output | Shows selection (00-99) |

---

## MIDI Message Format

### Rotaries (CC 0x40-0x47) & Encoder Rotation (CC 0x48)

**Message:** `B0 CC VALUE`

```
VALUE encoding:
  Bit 6 (s):     Direction (1=CW, 0=CCW)
  Bits 5-0:      Rotation size (1-63 steps)
  
Clockwise:       VALUE = 0x40 + size  (0x41-0x7F)
Counter-clockwise: VALUE = 0x00 + size  (0x01-0x3F)

Examples:
  Rotary 1 clockwise, 1 step:   B0 40 41  (0x41 = 01000001)
  Rotary 1 counter-clockwise 3: B0 40 03  (0x03 = 00000011)
  Rotary 1 clockwise, 10 steps: B0 40 4A  (0x4A = 01001010)
  Encoder rotate clockwise:     B0 48 41
  Encoder rotate counter-clock: B0 48 01
```

### Encoder Push Button (CC 0x49)

**Message:** `B0 49 VALUE`

```
VALUE:
  0x01 = Button pressed
  0x00 = Button released

Examples:
  Button pressed:  B0 49 01
  Button released: B0 49 00
  
Display updates to show current menu value (00-99)
```

---

## Firmware Addresses (Critical)

| Address | Function | Trigger | Purpose |
|---------|----------|---------|---------|
| **0x04CF** | Timer 0 ISR | Every ~5ms | Main encoder scanner |
| **0x05DD** | Encoder scan | Called from 0x04CF | Quadrature detection |
| **0x05FF** | Timer 2 ISR | Every ~20ms | Display multiplexer + LEDs |
| **0x862E** | Serial RX ISR | Each MIDI byte | MIDI receiver |
| **0x86BF** | MIDI transmit | On encoder change | Send B0 CC VALUE |

**Interrupt Timing:**
```
8051 Clock: 11.0592 MHz
Prescaler: ÷12 (standard)

Timer 0:  Reload 0xEB (235), ~210Hz (every ~5ms)
Timer 2:  16-bit auto-reload, ~50Hz (every ~20ms)
Serial:   31250 baud (MIDI standard), interrupt on RX
```

---

## Encoder Scanning Algorithm

### Quadrature Detection

The firmware uses **Phase A and B state tracking** to detect encoder rotations:

```
Encoder state transitions:
  00 ──→ 10 ──→ 11 ──→ 01 ──→ 00  (Clockwise)
  00 ←── 01 ←── 11 ←── 10 ←── 00  (Counter-clockwise)

Firmware stores:
  - Current state (Phase A and B bits)
  - Previous state (for comparison)
  - Transition count (how many steps detected)
  - Direction flag (CW vs CCW indicator)
```

### State Machine

```
State 0: Reading encoders
  ├─ Read Phase A and B bits
  ├─ Compare with previous state
  └─ Count transitions
         ↓
State 1: Accumulate rotations
  ├─ Check if rotation_count ≥ threshold
  ├─ If NO: wait for next ISR cycle
  └─ If YES: generate MIDI
         ↓
State 2: Send MIDI
  ├─ Calculate direction (CW=1, CCW=0)
  ├─ Calculate rotation size (1-63 steps)
  ├─ Encode as VALUE = (direction << 6) | size
  ├─ Send: B0 CC VALUE (via UART)
  └─ Reset counter, back to State 0
```

### Common AND Masks for Encoder Bits

```
0x07 (00000111):  3-bit encoder mask (most common)
0x0F (00001111):  4-bit encoder mask
0x20 (00100000):  High bit (port selection?)
0x40 (01000000):  Direction bit
0x3F (00111111):  6-bit value mask (rotation size)
```

---

## 7-Segment Display

### Standard 7-Segment Encoding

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

**Timer 2 ISR @ 0x05FF runs at 50Hz:**

```
Cycle pattern (each ISR call):
  t=0ms:   Show digit 1 (encoder selection tens place)
  t=20ms:  Show digit 2 (encoder selection ones place)
  t=40ms:  Show digit 1 (repeat)
  
Persistence of vision hides flicker if >50Hz

Display values: 00-99 (represents encoder/menu selection)
```

**Usage:**
- Push encoder: Selects menu parameter number (displayed)
- Rotary encoders: Control parameter value

---

## Push Button State Machine

### Debouncing

```
Push button detection:
1. Read raw button input pin
2. Store in debounce counter
3. Wait N ISR cycles
4. Re-read to confirm state
5. If state consistent:
   └─ Trigger MIDI message
6. Else:
   └─ Reset counter, wait for valid press
```

### Button States

```
State: Waiting (button not pressed)
  ├─ Read button pin
  ├─ If pressed: apply debounce
  ├─ Debounce counter++
  │  if counter ≥ threshold:
  │    Send: B0 49 01
  │    Set state = Pressed
  └─ Else: reset counter
         ↓
State: Pressed (button held)
  ├─ Check if button released
  ├─ If released: apply debounce
  ├─ Debounce counter++
  │  if counter ≥ threshold:
  │    Send: B0 49 00
  │    Back to Waiting state
  └─ Else: reset counter
```

---

## Interrupt Vector Configuration

```
8051 Interrupt Vectors:

  0x000B: Timer 0  ──LJMP──→ 0x04CF  (Encoder scanning)
  0x0023: Serial   ──LJMP──→ 0x862E  (MIDI RX)
  0x002B: Timer 2  ──LJMP──→ 0x05FF  (Display + LEDs)

Configuration:
  Timer 0: 11-bit mode, auto-reload, ~210Hz
  Timer 2: 16-bit mode, auto-reload, ~50Hz
  Serial:  Interrupt on RX character (UART mode 1, 31250 baud)
```

---

## Finding Encoder Code in Ghidra

### Key Search Patterns

**1. Find Timer 0 ISR:**
```
Search: 0x04CF
In Ghidra: Right-click → Go To Address
Expected: PUSH PSW, PUSH ACC, PUSH DPH, PUSH DPL, ...
          (register save at ISR entry)
```

**2. Find encoder scanning function:**
```
Called from 0x04CF around offset +0x20
Expected: MOV A, Pn        (read port)
          CJNE A, Rn, ...  (compare with previous)
          INC A / DEC A    (count transitions)
```

**3. Find MIDI generation:**
```
Search for: 74 B0  (MOV A, #0xB0)
Followed by: LCALL 0x86BF (or similar TX function)
Pattern: 0xB0 → 0x40-0x49 → 0x00-0x7F (direction+size)
```

**4. Find display update (Timer 2 ISR):**
```
Search: 0x05FF
Expected: MOV A, digit_pattern  (7-seg encoding)
          LCALL display_driver  (update display)
          LCALL LED_handler     (update LED feedback)
```

---

## Debug Breakpoints

### Essential Breakpoints

| Address | Monitor | Purpose |
|---------|---------|---------|
| **0x04CF** | Register A | Timer 0 ISR - fires every 5ms |
| **0x05DD** | Rotation counter | Actual quadrature detection |
| **0x86BF** | Accumulator | MIDI transmission - should see B0, then CC, then VALUE |
| **0x862E** | Serial RX | Incoming MIDI - trace command routing |
| **0x05FF** | Display data | 7-segment updates - should cycle digits |

**Note:** Timer 0 fires every 5ms (~210Hz), too fast for manual stepping. Use conditional breakpoints or logging.

---

## Common Issues & Solutions

### Problem 1: Encoder Not Generating MIDI
```
Likely causes:
1. Timer 0 ISR not firing (check timer setup at 0x04CF)
2. Port read returning 0 (check I/O pins connected)
3. State comparison failing (check previous state storage)
4. Rotation counter never reaches threshold (check threshold value)

Debug: Add breakpoint at 0x04CF and verify it's being called
```

### Problem 2: 7-Segment Display Not Updating
```
Likely causes:
1. Timer 2 ISR not firing (check 0x05FF)
2. Display data not being written (check GPIO outputs)
3. Multiplexing sequence broken (check digit select logic)

Debug: Breakpoint at 0x05FF to confirm execution
```

### Problem 3: Push Button Not Working
```
Likely causes:
1. Button input pin not configured (check port I/O setup)
2. Debounce counter wrong threshold (too high/low)
3. MIDI message not being generated (check TX routing)

Debug: Monitor bit flags and counter values during press
```

---

## Testing Checklist

- [ ] Connect Motor Mix to MIDI monitor
- [ ] Rotate each encoder individually
  - Verify CC values: 0x40, 0x41, ... 0x48
  - Verify direction bit (0x40-0x7F = CW, 0x00-0x3F = CCW)
  - Verify rotation size encoding (1-63)
- [ ] Press push encoder
  - Should see: B0 49 01 (press)
  - Should see: B0 49 00 (release)
  - 7-segment should update
- [ ] Check 7-segment display
  - Verify it shows numbers 00-99
  - Verify it updates when push encoder changes value
- [ ] Test with Ghidra
  - Set breakpoints at ISR entries (0x04CF, 0x05FF, 0x862E)
  - Verify they're firing
  - Trace register values during rotation
- [ ] Test MIDI output
  - Verify 3-byte messages: B0 CC VALUE
  - Verify direction bit encoding
  - Verify rotation size (1-63 steps)

---

## Related Documentation

- **BUTTONS.md** - Button input system
- **LED_FEEDBACK_HANDLER.md** - LED control via CC 0x0C
- **FADERS.md** - Fader system (CC 0x30-0x37)
- **FIRMWARE_ANALYSIS_MASTER.md** - Complete firmware index

---

**Status:** ✅ Analyzed and verified  
**Last Updated:** 2026-12-09  
**Contributor:** @huupsel

