# Encoders Overview - 2 Types

Complete comparison of the **2 encoder types** in the Motormix (input devices only).

**Display feedback is documented separately:** See [7-SEGMENT_DISPLAY.md](../display/7-SEGMENT_DISPLAY.md)

---

## Quick Comparison

| Feature | 8 Rotary Encoders | 1 Push Encoder |
|---------|------------------|----------------|
| **Count** | 8 | 1 |
| **Button** | NO | YES |
| **Input Type** | Rotation only | Rotation + push button |
| **MIDI Output** | Relative CC | Absolute CC |
| **MIDI Channels** | CC 61-68 (fixed) | Variable |
| **Value Range** | 0x01-0x3F (CW), 0x41-0x7F (CCW) | 0-127 (absolute) |
| **Storage** | RAM 0x48-0x4F | RAM 0x50 |
| **Interrupt** | UART ISR @ 0x862E | Timer 2 ISR @ 0x05FF |
| **Update Trigger** | On rotation (async) | Every timer tick (periodic) |
| **Purpose** | Parameter fading/control | Parameter selection |

---

## Encoder Type 1: 8 Rotary Encoders

**Documentation:** [8-ROTARY-ENCODERS.md](./input-devices/8-ROTARY-ENCODERS.md)

### Hardware
- **Count:** 8 independent rotary encoders
- **Button:** None (rotation only)
- **Location:** Front panel, horizontal layout
- **Input:** Physical rotation (CW/CCW)
- **Output:** MIDI CC messages with relative values

### MIDI Behavior
- **Controllers:** CC 61 through CC 68 (one per encoder)
- **Values:**
  - 0x01-0x3F = Clockwise (CW) increment
  - 0x41-0x7F = Counter-Clockwise (CCW) decrement
- **Behavior:** Relative movements (not absolute positions)
- **No MIDI Input:** Rotation-only, no MIDI in response

### Firmware Implementation
- **Interrupt Source:** UART Serial @ 0x0023
- **ISR Address:** 0x862E
- **Input Buffer:** RAM 0x4D (MIDI byte from serial)
- **Storage:** RAM 0x48-0x4F (estimated, 1 byte per encoder)
- **CC Comparisons:** Most frequent at CC 63 (63 occurrences)

### Characteristics
- **Asynchronous:** Triggered when rotation detected
- **Independent:** Each encoder operates separately
- **No Feedback:** No display, no LED feedback
- **Continuous:** Can send multiple CC values per second
- **Relative Values:** Rotation speed determines increment size
- **Speed Sensitive:** Faster rotation = larger values

### Use Case
Direct parameter control in DAW:
- Volume fading
- Panning adjustment
- Effect parameters
- EQ adjustments
- etc.

---

## Encoder Type 2: 1 Push Encoder (Select Encoder)

**Documentation:** [PUSH_ENCODER.md](./input-devices/PUSH_ENCODER.md)

### Hardware
- **Count:** 1 unit
- **Button:** YES (integrated push button)
- **Location:** Next to 7-segment display (front panel)
- **Input:** Rotation (fine adjust) + push (confirm)
- **Output:** MIDI CC messages

### MIDI Behavior
- **Controllers:** Variable (depends on firmware mode)
- **Values:** 0-127 (absolute position)
- **Behavior:** Absolute position tracking
- **No MIDI Input:** Send-only

### Firmware Implementation
- **Interrupt Source:** Timer 2 @ 0x002B
- **ISR Address:** 0x05FF
- **Storage:** RAM 0x50 (encoder position)
- **Display Output:** RAM 0x5C (tens), RAM 0x59 (ones)
- **State Handlers:** 4 handlers @ 0x064A, 0x0679, 0x06A4, 0x06CF

### Characteristics
- **Synchronous:** Updates every timer 2 tick (periodic)
- **Button Aware:** Responds to push button press
- **Display Feedback:** Shows position on 7-segment LED (00-99)
- **Absolute Values:** Always knows current position
- **User Visible:** Display confirms selection to user
- **State Aware:** 4 different state handlers for different modes

### Use Case
Menu navigation with visual feedback:
- Select preset/template
- Navigate settings
- Choose parameters
- Confirm selection with button
- 7-segment display shows selection (00-99)

---

## Key Differences Summary

### Operating Principle
- **Rotary (8×):** "Spin encoder to change parameter value"
- **Push (1×):** "Spin encoder to select item, press button to confirm"

### MIDI Value Types
- **Rotary (8×):** Relative increments/decrements
  ```
  "Turn right 2 steps" → Send CC 0x02
  "Turn left 3 steps"  → Send CC 0x7D
  ```
  
- **Push (1×):** Absolute positions
  ```
  "Current position" → Send CC value matching position
  ```

### Interrupt Handling
- **Rotary (8×):** UART-driven (async)
  - Triggered when serial data arrives
  - Runs on demand
  - Variable frequency (depends on rotation speed)

- **Push (1×):** Timer 2-driven (periodic)
  - Triggered by hardware timer
  - Runs every timer tick
  - Constant frequency (~10-50 Hz estimated)

### Display Feedback
- **Rotary (8×):** None - purely output MIDI
- **Push (1×):** 7-segment LED shows position 00-99

---

## Interrupt Architecture

**8051 Interrupt Vectors for Encoders:**

```
0x0023: UART/Serial → 0x862E
        └─ Rotary encoder input (CC 61-68)
        └─ Triggered on serial data receive
        └─ Asynchronous (event-driven)

0x002B: Timer 2 → 0x05FF
        └─ Push encoder update + display refresh
        └─ Triggered on timer overflow
        └─ Synchronous (periodic)
```

---

## RAM Storage

**User RAM (0x40-0x7F):**

```
Push Encoder:
  0x50: Position (0-99)
  0x5C: Display tens digit (derived from 0x50)
  0x59: Display ones digit (derived from 0x50)
  0x5B: Display auxiliary/mode
  0x58: Display control/state

Rotary Encoders:
  0x4D: UART input buffer (incoming MIDI byte)
  0x48-0x4F: Position storage (estimated, 1 byte each)

Shared:
  0x5A: High-activity variable
  0x5D-0x5F: Display related
```

---

## Code Statistics

**Firmware Space:**

| Component | Bytes | Purpose |
|-----------|-------|---------|
| Rotary UART ISR | ~100-200 | Serial data handling |
| Rotary handlers | ~400-800 | Per-encoder logic (8×) |
| Push ISR | ~50-100 | Timer 2 management |
| Push handlers | ~300-500 | State logic + 4 handlers |
| Display logic | ~200-300 | Pattern lookup + refresh |
| **Total** | **~1500-2500** | Estimated |

**Instruction Usage:**

| Instruction | Count | Purpose |
|------------|-------|---------|
| DIV A, B | 67 | Digit conversion (push encoder only) |
| MOVC A, @A+DPTR | 87 | 7-segment patterns (push encoder only) |
| RETI | 173 | Total interrupt returns |
| MOV A, 0x50 | 5 | Read push encoder |
| Comparisons (CC61-68) | ~93 | Rotary encoder routing |

---

## To Modify

### Rotary Encoders (8×)
1. Change CC numbers from 61-68 to other values
2. Adjust relative value resolution (sensitivity)
3. Modify encoder position storage location
4. Add velocity acceleration
5. Remap encoder order
6. Add combining/grouping logic

**See:** [8-ROTARY-ENCODERS.md](./input-devices/8-ROTARY-ENCODERS.md)

### Push Encoder (1×)
1. Change position range (0-99 to something else)
2. Modify CC controller number
3. Adjust button sensitivity
4. Add long-press detection
5. Change state handlers (the 4 handlers at 0x064A, etc.)

**See:** [PUSH_ENCODER.md](./input-devices/PUSH_ENCODER.md)

---

## References

- **8 Rotary Encoders Details:** [8-ROTARY-ENCODERS.md](./input-devices/8-ROTARY-ENCODERS.md)
- **Push Encoder Details:** [PUSH_ENCODER.md](./input-devices/PUSH_ENCODER.md)
- **Display Component (Separate):** [7-SEGMENT_DISPLAY.md](../display/7-SEGMENT_DISPLAY.md)
- **8051 Architecture:** Microcontroller interrupt vectors
- **MIDI Standard:** CC 61-68 for knobs (relative mode)
