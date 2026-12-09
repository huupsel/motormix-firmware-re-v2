# 8 Rotary Encoders (Without Push Button)

## Hardware

- **Type:** 8 rotary encoders (rotation only, no push button)
- **Location:** Front panel, arranged horizontally
- **Input:** Physical rotation (CW/CCW) only
- **Output:** MIDI CC messages with relative values
- **Behavior:** Send-only; transmit relative encoder movements to DAW
- **Display Feedback:** None (output only, no visual feedback on device)

## MIDI Behavior

Each rotary encoder sends **relative MIDI CC data**:

- **CC Controllers:** CC 61 through CC 68 (one per encoder)
  - Rotary 1: CC 61
  - Rotary 2: CC 62
  - Rotary 3: CC 63
  - Rotary 4: CC 64
  - Rotary 5: CC 65
  - Rotary 6: CC 66
  - Rotary 7: CC 67
  - Rotary 8: CC 68

- **Value Range:** Relative increments/decrements
  - 0x01-0x3F = Clockwise (CW) increment
  - 0x41-0x7F = Counter-Clockwise (CCW) decrement
  - 0x40 = No change (or reserved)

- **Behavior:** Sends continuous relative values as long as rotated
- **No MIDI Input:** Rotary encoders do NOT respond to incoming MIDI data

## Firmware Implementation

### Incoming Data Storage

- **UART Input Buffer:** RAM 0x4D
  - Receives raw MIDI bytes from serial port
  - Single byte buffer (overwrite on each receive)
  - Populated by UART ISR @ 0x862E

### UART Interrupt Service Routine (ISR)

**Location:** 0x862E

**Function:** Handle serial port data reception

**Operations (bytecode):**
```
0x862E: C2 AC        CLR bit 0xAC       ; Disable interrupts
0x8630: C0 D0        PUSH 0xD0          ; Save DPTR (DPL)
0x8632: C0 E0        PUSH 0xE0          ; Save DPTR (DPH)
0x8634: 30 98 20     JNB bit 0x98, +20h ; Check RX flag
0x8637: 30 19 0C     JNB bit 0x19, +0Ch ; Check mode flag
0x863A: 85 99 4D     MOV 0x4D, 0x99     ; Read SBUF → RAM 0x4D
0x863D: C2 98        CLR bit 0x98       ; Clear RX flag
0x863F: D0 E0        POP 0xE0           ; Restore DPH
0x8641: D0 D0        POP 0xD0           ; Restore DPL
0x8643: D2 AC        SETB bit 0xAC      ; Enable interrupts
0x8645: 32           RETI               ; Return from ISR
```

**Flow:**
1. Clears interrupt enable bit (critical section)
2. Saves processor state (DPTR registers)
3. Checks if data was received on UART (bit 0x98)
4. Checks mode/status (bit 0x19)
5. Reads SBUF (Serial Buffer = 0x99) into RAM 0x4D
6. Clears the RX flag
7. Restores processor state
8. Returns from interrupt

**Trigger:** Serial data arrives on UART RX line

**Frequency:** Every MIDI CC message (varies with user rotation speed)

### CC Comparison Locations

The firmware identifies which encoder was turned by comparing the MIDI CC number:

```
Comparisons found in firmware:
  CC 63: 63 occurrences (most frequent)
  CC 64: 14 occurrences
  CC 65:  5 occurrences
  CC 66:  2 occurrences
  CC 67:  3 occurrences
  CC 68:  3 occurrences
```

**Note:** CC 63 (Rotary 3) has the most code associated with it, possibly because it's the focus encoder or has special functionality.

### Expected Encoder Position Storage

Rotary encoder positions likely stored in consecutive RAM addresses:

- **Option 1:** RAM 0x48-0x4F (8 bytes)
  - Each byte holds current position for one encoder
  - Total accesses: ~29

- **Option 2:** RAM 0x51-0x58 (8 bytes)
  - Offset from push encoder (0x50)
  - Total accesses: ~93

**Most likely:** RAM 0x48-0x4F or individually scattered based on usage

## Data Flow

```
User rotates encoder
       ↓
Encoder IC detects rotation (quadrature pulses)
       ↓
Microcontroller counts pulses → generates MIDI CC
       ↓
UART TX sends MIDI CC message
       ↓
DAW receives MIDI CC (61-68)
       ↓
DAW updates parameter (volume, pan, etc.)
       ↓
(No feedback to Motormix display)
```

## Interrupt Vector

**Serial/UART Interrupt Vector:** 0x0023
- **Interrupt Type:** UART RX/TX
- **Handler Address:** 0x862E (LJMP @ 0x0023)
- **Priority:** Shared with other UART operations

## Characteristics

- **Send-Only MIDI:** Each rotation generates MIDI CC output
- **Relative Values:** Always relative changes, not absolute positions
- **No Feedback:** No display, no LED feedback, no MIDI input response
- **Continuous:** Can send multiple CC values per second while rotating
- **Independent:** Each encoder operates independently
- **Resolution:** Depends on encoder hardware and firmware pulse counting

## Notes

- These 8 encoders are **different from the push encoder**
  - Push encoder (1): CC with absolute values + 7-segment display
  - Rotary encoders (8): CC with relative values, no display
  
- The firmware must maintain 8 separate counters to track velocity/speed for each encoder

- MIDI CC 61-68 are non-standard for some DAWs; support depends on DAW and device profile

- Rotation speed affects MIDI CC values (faster rotation → larger increments)

## To Modify

To change rotary encoder behavior:
1. Modify UART ISR @ 0x862E to filter/remap CC numbers
2. Change CC 61-68 to different values (need 8 unique CCs)
3. Adjust relative value scaling (resolution/sensitivity)
4. Add velocity sensitivity if desired
5. Recompile and test on hardware

## References

- **UART ISR:** 0x862E (main encoder input handler)
- **Interrupt Vector:** 0x0023 (UART trigger point)
- **Input Buffer:** RAM 0x4D (MIDI byte from serial)
- **MIDI Standard:** CC 61-68 for knobs/faders (relative mode)
- **8051 Serial:** SBUF register (0x99)
