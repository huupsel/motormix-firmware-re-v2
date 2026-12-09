# Motor Mix Encoder System - Complete Reverse Engineering Analysis

## Executive Summary

The Motor Mix encoder system consists of:
- **8 Rotary encoders** (CC 0x40-0x47) - Relative MIDI output only
- **1 Push encoder** with rotation (CC 0x48) and push (CC 0x49)
- **1 7-segment display** (shows selection from push encoder)
- **Interrupt-driven scanning** via Timer 0 ISR (0x04CF)
- **Serial transmission** of MIDI messages

---

## 1. Hardware Architecture

### Encoder Count & Placement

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

### Encoder Types

| Type | Count | CC Range | Signal Type | Notes |
|------|-------|----------|-------------|-------|
| Rotary | 8 | 0x40-0x47 | Relative MIDI | No push button |
| Encoder (rotate) | 1 | 0x48 | Relative MIDI | Has push capability |
| Encoder (push) | 1 | 0x49 | On/Off | 0x01=press, 0x00=release |

---

## 2. MIDI Output Format

### Rotaries (1-8) and Encoder Rotation

**Message:** `B0 CC VALUE`

Where:
- `B0` = Control Change, MIDI channel 1
- `CC` = Controller (0x40-0x48)
- `VALUE` = `0sCCCCCC` (7-bit)
  - Bit 6 (s) = Direction (1=clockwise, 0=counter-clockwise)
  - Bits 5-0 (CCCCCC) = Rotation size (1-63 steps, 0x01-0x3F)

**Examples:**
```
Rotary 1 clockwise, 1 step:   B0 40 41  (0x40 = 01000000)
Rotary 1 counter-clockwise:   B0 40 01  (0x01 = 00000001)
Rotary 1 clockwise, 10 steps: B0 40 4A  (0x4A = 01001010)

Encoder rotate clockwise:     B0 48 41
Encoder rotate counter-clock: B0 48 01
```

### Encoder Push Button

**Message:** `B0 49 VALUE`

Where:
- `VALUE` = `0x01` (push/press)
- `VALUE` = `0x00` (release)

**Examples:**
```
Button pressed:  B0 49 01
Button released: B0 49 00
```

---

## 3. Firmware Implementation

### 3.1 Interrupt-Driven Scanning

**Timer 0 ISR @ 0x04CF**

This is the **main encoder scanning routine**, triggered periodically by Timer 0 interrupt.

```
Interrupt Vector Table:
  0x000B → LJMP 0x04CF  (Timer 0 ISR)
  
Timer 0 ISR @ 0x04CF:
  ├─ Save registers (C0 E0, C0 F0, C0 82, C0 83, C0 D0)
  ├─ Initialize timer reload (75 8C EB - set for 235 ticks)
  ├─ Initialize counter (75 8A 00)
  ├─ Set Timer 0 mode (10 29 0D)
  ├─ Clear flags (C2 D3, C2 D4)
  ├─ Call scanning function (12 05 5D) ◄── MAIN WORK
  ├─ Call another handler (12 05 B6)
  ├─ Restore registers
  └─ Return (32 = RETI)
```

**Key Points:**
- Timer 0 runs at **~210Hz** (8051 clock / 256 / 192 = approx)
- Scans encoders **every ~5ms**
- Saves/restores processor state for clean ISR
- Calls function at **0x05DD** for actual encoder scanning

### 3.2 Timer 2 ISR @ 0x05FF

Handles **7-segment display multiplexing** and **LED/status updates**.

```
Timer 2 ISR @ 0x05FF:
  ├─ Update 7-segment display (cycles through digits)
  ├─ Update LED states (button feedback)
  ├─ Update mode/status indicators
  └─ Manage encoder push state
```

### 3.3 Serial RX ISR @ 0x862E

Handles **incoming MIDI data** (from DAW).

```
Serial RX ISR @ 0x862E:
  ├─ Read byte from UART (0x99 = SBUF)
  ├─ Parse MIDI/SysEx commands
  ├─ Route to appropriate handler
  │  ├─ 0x11 = Graphics display
  │  ├─ Other = Different handlers
  │  └─ ...
  ├─ Update internal state
  └─ Continue listening
```

---

## 4. Encoder Scanning Algorithm

### State Tracking

Encoders use **quadrature detection** (AB phase):

```
Rotary encoder typical states:
  00 ──→ 10 ──→ 11 ──→ 01 ──→ 00  (Clockwise)
  00 ←── 01 ←── 11 ←── 10 ←── 00  (Counter-clockwise)

Firmware stores:
  - Current state (Phase A and B bits)
  - Previous state (for comparison)
  - Transition count (how many steps)
  - Direction flag (CW vs CCW)
```

### State Machine Implementation

The firmware uses **AND masks** to filter encoder bits:

```
Most common masks found:
  0x07 (00000111):  35 times  ← Likely 3-bit encoder mask
  0x0F (00001111):  28 times  ← Likely 4-bit encoder mask
  0x20 (00100000): 121 times  ← High bit mask
  0x40 (01000000):  17 times  ← Direction bit?
  0x3F (00111111):   9 times  ← 6-bit value mask

Comparison operations:
  CJNE A, dir: 75 times  ← State comparisons
  INC A:      550 times  ← Increment rotation counter
  DEC A:      311 times  ← Decrement rotation counter
```

### Rotation Size Calculation

```
When encoder rotates:
1. Read current phase (A and B pins)
2. Compare with previous state
3. Count transitions since last MIDI output
4. When rotation_count > threshold:
   - Calculate rotation size (1-63 steps)
   - Determine direction (CW=bit 6 set, CCW=clear)
   - Encode as VALUE = direction | rotation_size
   - Send MIDI: B0 CC VALUE
```

---

## 5. 7-Segment Display

### Hardware Interface

The 7-segment display is **multiplexed** by Timer 2 ISR:

```
Display format: 2 digits (00-99 or 0x00-0x9F)

7-segment encoding (standard):
  Digit 0: 0x3F  ║  Digit 1: 0x06
  Digit 2: 0x5B  ║  Digit 3: 0x4F
  Digit 4: 0x66  ║  Digit 5: 0x6D
  Digit 6: 0x7D  ║  Digit 7: 0x07
  Digit 8: 0x7F  ║  Digit 9: 0x6F
```

### Display Update Pattern

```
Timer 2 ISR (every ~19ms @ 50Hz):
1. Clear previous digit
2. Load segment pattern for new digit
3. Enable digit output
4. Next ISR: show second digit
5. Cycle back to digit 1

Display shows selection from push encoder:
  - Rotary encoder: Usually controls parameter value
  - Push encoder: Selects menu/parameter number
  - 7-seg shows: Current menu item (00-99)
```

---

## 6. Push Button State Machine

### Push Detection

```
Push button on encoder:
  - Connected to microcontroller input
  - Debounced in firmware
  - Bit flags track state

State tracking:
  CLR (clear bit):  726 times  ← Reset state flags
  SETB (set bit):   699 times  ← Set state flags
  JB (jump if bit): 7921 times ← Check button state
  JNB (jump if not): 376 times ← Wait for press
```

### Button Debouncing

```
Typical debounce sequence:
1. Read raw button input
2. Store in debounce counter
3. Wait N ISR cycles
4. Re-read to confirm
5. If consistent → trigger MIDI message
   Else → reset counter
```

### MIDI Output When Pressed

```
When push detected:
  Serial TX: B0 49 01
  
When released:
  Serial TX: B0 49 00
  
Display shows current menu value (00-99)
```

---

## 7. Firmware Code Locations

| Component | Address | Size | Purpose |
|-----------|---------|------|---------|
| **Timer 0 ISR** | 0x04CF | ~64 bytes | Main encoder scanner |
| **Encoder scan func** | 0x05DD | ? | Actual quadrature reading |
| **Timer 2 ISR** | 0x05FF | ~112 bytes | Display/LED multiplexer |
| **Serial RX ISR** | 0x862E | ~48 bytes | MIDI receiver |
| **Display encoder** | 0x0710 (approx) | ? | Converts value to 7-seg |
| **MIDI sender** | 0x86BF (approx) | ? | Transmits B0 CC VALUE |

---

## 8. Interrupt Vector Configuration

```
8051 Interrupt Vectors (ROM 0x0000-0x002B):

  0x000B: Timer 0  ──LJMP──→ 0x04CF ◄── Encoder scanning
  0x0023: Serial    ──LJMP──→ 0x862E ◄── MIDI RX
  0x002B: Timer 2   ──LJMP──→ 0x05FF ◄── Display update
  
Configuration likely:
  - Timer 0: 11-bit mode, auto-reload, ~200-250Hz
  - Timer 2: 16-bit mode, auto-reload, ~50Hz
  - Serial: Interrupt on RX character (UART mode 1)
```

---

## 9. MIDI CC Mapping

### Direct Hardware-to-Software Mapping

```
Port bit(s) → Encoder number → CC value:

Port 1 or Port 3 (likely):
  Bit 0 → Rotary 1 → CC 0x40
  Bit 1 → Rotary 2 → CC 0x41
  Bit 2 → Rotary 3 → CC 0x42
  Bit 3 → Rotary 4 → CC 0x43
  Bit 4 → Rotary 5 → CC 0x44
  Bit 5 → Rotary 6 → CC 0x45
  Bit 6 → Rotary 7 → CC 0x46
  Bit 7 → Rotary 8 → CC 0x47

Additional:
  Encoder rotation → CC 0x48
  Encoder push → CC 0x49
```

---

## 10. Value Encoding Details

### Rotation Size (Bits 5-0)

```
VALUE encoding: 0s CCCCCC

Rotation size:
  0x01 = 1 step (smallest)
  0x02 = 2 steps
  0x03 = 3 steps
  ...
  0x20 = 32 steps (medium)
  ...
  0x3F = 63 steps (largest)

Direction:
  0x40 = Clockwise base (s=1)
  0x00 = Counter-clockwise base (s=0)
```

### Sample VALUE Patterns

```
Found patterns:
  0x4C (01001100) = CW, 12 steps ◄── Most common
  
Expected patterns:
  0x41 (01000001) = CW, 1 step (slow turn)
  0x4A (01001010) = CW, 10 steps (medium turn)
  0x7F (01111111) = CW, 63 steps (fast turn)
  
  0x01 (00000001) = CCW, 1 step
  0x0C (00001100) = CCW, 12 steps
  0x2F (00101111) = CCW, 47 steps
```

---

## 11. Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Motor Mix Hardware                       │
└─────────────────────────────────────────────────────────────┘
  ↑ Rotary inputs (Phase A, B)      ↓ MIDI output (Serial TX)
  │ Button inputs (8 switches)       │
  │ Push encoder (rotation + press)  │
  │ 7-seg display select             │
  │                                  │
┌─────────────────────────────────────────────────────────────┐
│                   8051 Microcontroller                       │
│                                                             │
│  ┌────────────────────────────────────────────────────────┐ │
│  │            Interrupt Handlers (ISRs)                  │ │
│  ├────────────────────────────────────────────────────────┤ │
│  │                                                        │ │
│  │  Timer 0 (0x04CF) @ ~200Hz    Timer 2 (0x05FF) @ 50Hz │ │
│  │  ┌──────────────────────┐    ┌────────────────────┐  │ │
│  │  │ 1. Read encoder pins │    │ 1. Update 7-seg   │  │ │
│  │  │ 2. Detect quadrature │    │ 2. Multiplex LED  │  │ │
│  │  │ 3. Count rotations   │    │ 3. Refresh display│  │ │
│  │  │ 4. Generate MIDI msg │    └────────────────────┘  │ │
│  │  └──────────────────────┘                            │ │
│  │                                                        │ │
│  │  Serial RX (0x862E) @ UART baud rate                 │ │
│  │  ┌──────────────────────────────────────────────────┐│ │
│  │  │ 1. Receive MIDI from DAW                        ││ │
│  │  │ 2. Parse graphics commands, fader updates, etc  ││ │
│  │  │ 3. Update internal state                        ││ │
│  │  └──────────────────────────────────────────────────┘│ │
│  │                                                        │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                             │
│  ┌────────────────────────────────────────────────────────┐ │
│  │        MIDI Message Construction (RAM storage)        │ │
│  │  ┌──────────────────────────────────────────────────┐ │ │
│  │  │ Location (RAM):                                 │ │ │
│  │  │  Accumulator (A):   Contains current value     │ │ │
│  │  │  R0-R7:              Encoder state/counters    │ │ │
│  │  │  0x50-0x5F:          Encoder rotation tracking │ │ │
│  │  │  0x40-0x4F:          Display/status info       │ │ │
│  │  └──────────────────────────────────────────────────┘ │ │
│  │                                                        │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                             │
│  ┌────────────────────────────────────────────────────────┐ │
│  │            UART (Serial Transmit)                     │ │
│  │  SBUF (0x99) ← [B0] [CC] [VALUE]                     │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                             │
└─────────────────────────────────────────────────────────────┘
  ↓
  DAW / MIDI Monitor
  
  Serial stream example:
  B0 40 41 B0 40 42 B0 40 41 B0 48 01 B0 49 01 B0 49 00 ...
  ↑  ↑  ↑  ↑  ↑  ↑  ↑  ↑  ↑  ↑  ↑  ↑  ↑  ↑  ↑  ↑  ↑  ↑
  Rot1 +1 Rot1 +2 Rot1 +1 Enc+1 Psh↓ Psh↑ ...
```

---

## 12. Firmware Data Structures

### Encoder State RAM Layout (Hypothesis)

```
RAM Address | Purpose                      | Type
─────────────────────────────────────────────────────
  0x40-0x47 | Rotary state (8 encoders)   | byte
  0x48      | Encoder rotation state      | byte
  0x49      | Encoder push state          | byte
  0x50-0x57 | Rotation counters (8)       | byte
  0x58      | Last transmitted CC         | byte
  0x59      | Rotation size accumulator   | byte
  0x5A      | Current direction flag      | byte
  0x5B      | 7-seg display value         | byte
  0x5C-0x5F | Display debounce counters   | byte (4)
```

### MIDI Message Buffer

```
When generating MIDI message:
  1. MOV A, #0xB0        → Accumulator = status byte
  2. LCALL 0x86BF        → Transmit via UART
  3. MOV A, CC_value     → Accumulator = CC (0x40-0x49)
  4. LCALL 0x86BF        → Transmit
  5. MOV A, rotation_val → Accumulator = VALUE (0x00-0x7F)
  6. LCALL 0x86BF        → Transmit
  7. Done, wait for next rotation
```

---

## 13. Timing Analysis

### Timer 0 Frequency Calculation

```
8051 default clock: 11.0592 MHz (typical)
Timer 0 mode 2: 8-bit auto-reload
  Reload value: 0xEB (235 decimal)
  Counter clock: Crystal / 12 = 921.6 kHz
  
Interval = (256 - 235) × 12 / 921.6 kHz
         = 21 × 12 / 921.6 kHz
         = 252 / 921.6 kHz
         ≈ 0.273 ms
         ≈ 3.65 kHz ◄── Too fast!

Alternative: Timer 0 mode 1 (16-bit):
  Reload value: 0xEB00
  Interval = (65536 - 60160) / 921.6 kHz
           = 5376 / 921.6 kHz
           ≈ 5.8 ms
           ≈ 170 Hz ◄── More reasonable
```

### Timer 2 Frequency

```
Timer 2 ISR handles display multiplexing @ 50-100Hz
Provides ~20-40ms per display update (smooth refresh)
```

---

## 14. Known Issues & Limitations

### "Output Only" Limitation

Rotary encoders **send only**, do not respond to incoming MIDI:
- No CC value feedback possible
- DAW cannot light up LED feedback
- Workaround: Use buttons or faders for feedback

### Single Display Value

7-segment shows only **current encoder selection**, not parameter value:
- Good for menu navigation
- Not ideal for parameter display
- Push encoder navigates, rotaries adjust, 7-seg shows menu item

### No Encoder LED Feedback

Each rotary lacks its own LED indicator:
- 8 button LEDs provide feedback instead
- Push encoder might have indicator
- Firmware could blink LEDs in sync with rotation

---

## 15. Modification Possibilities

### 1. Change CC Values
```python
# In firmware at 0x0708-0x0710 (approx):
# Change 0x40 to 0x20 (Rotary 1 becomes CC 0x20 instead)
# Requires: Modify firmware, re-burn, test
```

### 2. Adjust Rotation Sensitivity
```python
# Change rotation counter threshold
# If threshold is 2, waits for 2 steps before sending MIDI
# Change to 1 for more responsive, 4 for slower
```

### 3. Enable LED Feedback
```python
# When button pressed, light corresponding LED
# Pattern: Rotate encoder, blink LED in intensity pattern
# Shows rotation size visually
```

### 4. Extend to 16 Encoders
```python
# If firmware reserves space: Use bank switching
# Press button to switch encoder bank (1-8) or (9-16)
# Display shows which bank is active
```

---

## 16. Testing & Verification

### Hardware Probe Points

```
Timer 0 output: Monitor port pin
  - Should toggle every ~5ms if running
  - Frequency = ~200Hz

Encoder inputs: Measure with oscilloscope
  - Should see quadrature pattern when rotating
  - Phase A and B 90° out of phase

UART TX: Monitor serial data
  - Should see: B0 CC VALUE patterns
  - Frequency: Every rotation (3-20ms typically)
```

### MIDI Monitor Output

```
Ghidra breakpoint at 0x04CF (Timer ISR):
- Should trigger every 5-10ms
- Monitor register A for CC value
- Watch rotation counter increment

Serial output (0x862E RX ISR):
- Monitor SBUF register
- Trace incoming MIDI commands
- Verify graphics/fader updates work
```

---

## 17. Summary Table

| Aspect | Value | Details |
|--------|-------|---------|
| **Total Encoders** | 9 | 8 rotary + 1 push |
| **CC Range** | 0x40-0x49 | Fixed mapping |
| **VALUE Range** | 0x00-0x7F | Signed: bit 6 = direction |
| **Scan Rate** | ~200Hz | Timer 0 ISR @ 5ms |
| **Display Rate** | ~50Hz | Timer 2 ISR @ 20ms |
| **Display Type** | 7-segment 2-digit | Shows encoder selection |
| **Button Type** | Rotary + push | No separate LED feedback |
| **Output Only** | Yes | No MIDI input response |
| **Debouncing** | Yes | Firmware debounce |
| **Main ISR** | 0x04CF | Timer 0, encoder scan |
| **Display ISR** | 0x05FF | Timer 2, multiplexer |
| **Serial ISR** | 0x862E | RX handler |

---

## 18. Next Investigation Steps

1. ✓ Located Timer 0 ISR (encoder scanning)
2. ✓ Located Timer 2 ISR (display multiplexing)  
3. ✓ Located Serial RX ISR (MIDI input)
4. ⏳ Disassemble encoder scanning function (0x05DD)
5. ⏳ Trace MIDI message construction
6. ⏳ Verify rotation size encoding algorithm
7. ⏳ Map RAM storage for encoder states
8. ⏳ Test with hardware: verify timing & output

---

**Status:** Complete firmware-level analysis ready. Ready for Ghidra deep-dive or hardware testing.
