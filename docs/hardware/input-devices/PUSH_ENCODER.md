# Push Encoder (Select Encoder)

## Hardware

- **Type:** 1 rotary encoder with integrated push button
- **Location:** Next to the 2-digit 7-segment display (front panel)
- **Input:** Physical rotation (CW/CCW) and button press
- **Output:** MIDI CC messages (relative values)
- **Behavior:** Send-only; does not respond to incoming MIDI data

## MIDI Behavior

The encoder sends **relative MIDI CC data** for rotation:

- **CC Controller:** Variable (see firmware analysis)
- **Value Range:** Relative increments/decrements
- **Button Press:** Sends separate MIDI message
- **Button Type:** Momentary (press to select)

### Rotation Output

```
Clockwise rotation:   sends MIDI CC with positive offset
Counter-clockwise:    sends MIDI CC with negative offset
```

## Firmware Implementation

### Storage

- **Current Position:** RAM 0x50
  - Holds the absolute position (0-99 likely, or 0-127)
  - Updated each time the encoder rotates
  - Used to display the value on the 7-segment display

- **Previous Position:** RAM 0xF0
  - Backup of previous encoder position
  - Used for change detection

- **Display Representation:** RAM 0x5C, 0x59, 0x5B
  - Digit representations for the 7-segment display
  - Derived from the main encoder position

### How It Works

1. **User rotates the encoder**
   - Firmware receives MIDI CC message
   - Extracts relative value from MIDI data

2. **Update position**
   - New position calculated and stored in RAM 0x50
   - Previous value saved to RAM 0xF0 for comparison

3. **Display update**
   - Timer 2 ISR reads the new position from RAM 0x50
   - Converts to tens and ones digits
   - Sends 7-segment patterns to the display hardware

4. **Send MIDI out**
   - Firmware sends MIDI CC message via MIDI OUT to the DAW
   - Contains the relative change or absolute position

## Code Analysis

### RAM Access Pattern

| RAM Address | Reads | Writes | Purpose |
|------------|-------|--------|---------|
| 0x50 | 5 | 0 | Current encoder position |
| 0xF0 | Variable | - | Previous position (compare) |
| 0x5C | 40 | 24 | Display tens digit |
| 0x59 | 64 | 16 | Display ones digit |
| 0x5B | 38 | 13 | Display auxiliary/mode |
| 0x58 | 36 | 37 | Display control/state |

### Reading Encoder Position

The encoder position is read **exactly 5 times** at specific locations:

Instruction pattern: `0xE5 0x50` (MOV A, 0x50)

These reads occur in:
1. Display handler A (0x064A) - Compares encoder with 0x01
2. Display handler B (0x0679) - Compares encoder with 0x05
3. Display handler C (0x06A4) - Compares encoder with 0x04
4. Display handler D (0x06CF) - Compares encoder with 0x00
5. Additional comparison logic elsewhere

Each handler is a **state-dependent display updater** that checks the current encoder value and executes different display logic.

### MIDI Input Handler

The firmware receives MIDI CC messages via:
- UART/serial interrupt handler
- Processes relative encoder values
- Updates RAM 0x50 with new position

## Display Integration

The 7-segment display (see [7-SEGMENT_DISPLAY.md](../display/7-SEGMENT_DISPLAY.md)) shows the current encoder position:

- **Display Source:** RAM 0x50
- **Refresh Rate:** Every Timer 2 ISR tick (approximately 1-20ms)
- **Format:** 2-digit decimal (00-99)

## Notes

- The encoder is **input-only** from MIDI perspective
- It does **NOT** respond to incoming MIDI data
- The position value needs to be synchronized with the DAW's current parameter
- The 7-segment display provides visual feedback of the selected value
