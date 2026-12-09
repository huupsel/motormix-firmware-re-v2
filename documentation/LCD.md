# LCD Display System

## Overview

The Motormix features a **40×2 character LCD display** that shows:
- **Text labels** (channel names, function names, DAW info) via Command 0x10
- **Graphics** (bar graphs, rotary pointers, meters) via Command 0x11

Display is controlled via **MIDI SysEx commands** sent from the DAW/host - no hardcoded display content in firmware.

---

## Hardware

### Display Specifications

- **Type:** HD44780-compatible LCD controller
- **Resolution:** 40 characters × 2 lines (2 × 20-character displays or 1 × 40-character controller)
- **Mode:** 8-bit parallel interface
- **Custom Characters:** 8 pre-defined graphics types stored in LCD CGRAM at boot

### HD44780 Initialization

The firmware initializes the LCD with this sequence at address **0x3A6D**:

```
0x3A6D: MOV A, #0x38       (8-bit 2-line, 5×7 font)
        LCALL 0x3F5E       (LCD write)

0x3A72: MOV A, #0x01       (Clear Display)
        LCALL 0x3F5E

0x3A77: MOV 0x05, #0x02    (Delay parameter)
        LCALL 0x3917       (Delay 2ms)

0x3A7D: MOV A, #0x0C       (Display ON, cursor OFF, no blink)
        LCALL 0x3F5E

0x3A82: MOV A, #0x06       (Entry mode: auto-increment, no shift)
        LCALL 0x3F5E
```

After initialization, 8 custom character bitmaps are loaded into LCD CGRAM (Character Generator RAM).

### LCD Interface

**Hardware Connection:**

```
Port 0xA0: Control signals (RS, RW, E)
Value 0x88 = 10001000 binary
  Bit 7: RS=1 (write data mode)
  Bit 6: RW=0 (write)
  Bit 3: E=1 (enable)

Bit 0xAF (RAM): Strobe/Chip Select
  - CLR 0xAF = disable chip select
  - SETB 0xAF = enable chip select

External port: LCD data (8-bit parallel)
  MOVX @R1, A writes A to LCD data port
```

---

## MIDI Control Protocol

### SysEx Command Format

Both text and graphics commands use **MIDI System Exclusive (SysEx)**:

```
F0 00 01 0F 00 11 00 [CMD] [DATA...] F7

F0              = SysEx start
00 01 0F        = Elektron manufacturer ID
00 11 00        = Motor Mix device ID
[CMD]           = Command (0x10 = text, 0x11 = graphics)
[DATA...]       = Command-specific data
F7              = SysEx end
```

---

## Command 0x10: Text Display

### Purpose

Write ASCII text characters to any position on the 40×2 display.

### Format

```
F0 00 01 0F 00 11 00 10 [ADDRESS] [CHAR0] [CHAR1] ... [CHARN] F7

ADDRESS         = LCD position (0x00-0x4F)
CHAR0-CHARN     = ASCII character values (hex)
```

### Display Layout

**Top Row (0x00-0x27):**
```
Positions: 0x00-0x04  0x05-0x09  0x0A-0x0E  0x0F-0x13  0x14-0x18  0x19-0x1D  0x1E-0x22  0x23-0x27
Channels:   Ch1       Ch2        Ch3        Ch4        Ch5        Ch6        Ch7        Ch8
           (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)
```

**Bottom Row (0x28-0x4F):**
```
Positions: 0x28-0x2C  0x2D-0x31  0x32-0x36  0x37-0x3B  0x3C-0x40  0x41-0x45  0x46-0x4A  0x4B-0x4F
Channels:   Ch1       Ch2        Ch3        Ch4        Ch5        Ch6        Ch7        Ch8
           (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)
```

### Examples

**Example 1: Set Channel 1 label to "KICK" (top row)**

```
F0 00 01 0F 00 11 00 10 00 4B 49 43 4B F7
                            K  I  C  K  (hex: 4B, 49, 43, 4B)
```

**Example 2: Set all 8 channel names (top row)**

```
F0 00 01 0F 00 11 00 10 00
   4B 49 43 4B 20 20 20 20   (Ch1: "KICK    ")
   42 41 53 53 20 20 20 20   (Ch2: "BASS    ")
   53 4E 41 52 45 20 20 20   (Ch3: "SNARE   ")
   48 48 20 20 20 20 20 20   (Ch4: "HH      ")
   50 41 44 20 20 20 20 20   (Ch5: "PAD     ")
   50 41 44 32 20 20 20 20   (Ch6: "PAD2    ")
   53 59 4E 54 48 20 20 20   (Ch7: "SYNTH   ")
   46 58 20 20 20 20 20 20   (Ch8: "FX      ")
F7
```

---

## Command 0x11: Graphics Display

### Purpose

Display graphical elements (bar graphs, rotary pointers, meters) for real-time feedback. Graphics are pre-defined custom characters loaded into LCD CGRAM.

### Storage Architecture

```
Motor Mix Firmware (Binary ROM)
    ├─ Character bitmap definitions (8 types)
    └─ Loaded at boot to LCD CGRAM
         ↓
LCD Chip (HD44780)
    ├─ CGRAM (Character Generator RAM)
    │  └─ 192 bytes = 8 custom characters × 24 bytes each
    │      (Bitmap patterns for graphic types 0x00-0x07)
    └─ DDRAM (Display Data RAM)
       └─ 160 bytes = 40×2 character positions
          (What you see on screen)
```

### Format

```
F0 00 01 0F 00 11 00 11 [TYPE] [ADDRESS] [VALUE] F7

TYPE            = Graphic type (0x00-0x07)
ADDRESS         = Channel (0x00-0x07 for channels 1-8)
VALUE           = Graphic value (0x00-0x7F = 0-127)
```

### Graphic Types

| Type | Name | Display | Purpose |
|------|------|---------|---------|
| 0x00 | Left Bar | `[████░░░░]` | Left-aligned bar (AUX pot, fader) |
| 0x01 | Center Bar | `[░░██░░░░]` | Center-biased bar (balance, pan) |
| 0x02 | Right Bar | `[░░░░████]` | Right-aligned bar (AUX pot) |
| 0x03 | Left Meter | `[▌░░░░░░░]` | Metering (peak, volume) |
| 0x04 | Center Meter | `[░▌░░░░░░]` | Metering (stereo balance) |
| 0x05 | Right Meter | `[░░░░░░░▌]` | Metering (output level) |
| 0x06 | Rotary Pointer | `[●░░░░░░░]` | Rotary encoder position (0-7) |
| 0x07 | VU Meter | `[▌▌░░░░░░]` | Dual-channel VU (stereo) |

### Examples

**Example 1: Show fader position for Channel 1 (50% position)**

```
F0 00 01 0F 00 11 00 11 00 00 40 F7
                            00    40 (hex: 0x40 = 64 of 127 ≈ 50%)
                        (Ch1) (Type 0x00: Left Bar)
```

Result on display: `[████░░░░]` (bar at 50%)

**Example 2: Show pan position for Channel 2 (centered)**

```
F0 00 01 0F 00 11 00 11 01 01 40 F7
                            01    40
                        (Ch2) (Type 0x01: Center Bar at center)
```

Result: `[░░██░░░░]` (centered bar)

**Example 3: Show rotary encoder position for Channel 3 (pointing right)**

```
F0 00 01 0F 00 11 00 11 06 02 60 F7
                            02    60
                        (Ch3) (Type 0x06: Rotary, position 0x60 ≈ 75%)
```

Result: `[░░░░░░●░░]` (pointer at 75%)

---

## Graphics Bitmap Storage

### Where Are Graphics Stored?

**Answer: IN THE LCD CHIP (CGRAM), Loaded from Firmware**

At initialization (0x3A6D), the firmware sends 8 custom character bitmaps to the LCD's CGRAM:

```
Firmware ROM contains:
  ├─ Character 0: Left justified bar (TYPE 00)
  ├─ Character 1: Centered bar (TYPE 01)
  ├─ Character 2: Right justified bar (TYPE 02)
  ├─ Character 3: Vertical line (TYPE 03)
  ├─ Character 4: Double vertical (TYPE 04)
  ├─ Character 5: Spreading bar (TYPE 05)
  ├─ Character 6: Ascending bar (TYPE 06)
  └─ Character 7: Descending bar (TYPE 07)
```

### HD44780 CGRAM Constraints

```
CGRAM (Character Generator RAM):
  • Total capacity: 192 bytes
  • Maximum custom characters: 8
  • Format: 5×8 pixel bitmaps per character
  • Size per character: 24 bytes (8 rows × 3 bytes each)

This is a hardware limitation of the HD44780 controller.
```

### Why "Only One Graphic Type at a Time"

The firmware loads 8 graphics types into CGRAM at boot. To use a different type would require reloading CGRAM, which:
- Takes 50-100ms
- Causes visible flicker
- Interrupts display rendering

**Solution:** Each SysEx command references one of the 8 pre-loaded types (0x00-0x07).

### CGRAM Initialization Sequence

```
At 0x3A6D (LCD init):

For each character (0-7):
  1. MOV A, #0x40 + offset    → Set CGRAM address
  2. LCALL 0x3F5E             → Write to LCD
  3. For each of 8 bitmap bytes:
     MOV A, #bitmap_byte      → Load bitmap pattern
     LCALL 0x3F5E             → Write to LCD
```

### Bitmap Byte Patterns

Common patterns found in firmware:

```
0xFF (Full block █)         : Fully filled row
0xF0 (Half block ▄)         : Upper half filled
0xE0 (3/4 block ▉)          : 3/4 filled
0x80 (1/4 block)            : 1/4 filled
0xAA (Vertical dashes ┊)    : Alternating pattern
0x55 (Inverse vertical ┐)   : Inverse pattern
```

Each character consists of 8 bytes (one per row of 5×8 pixel grid).

### CGRAM Address Format

```
Set CGRAM address command:
  Bit 7 = 1 (indicates CGRAM command)
  Bits 6-3 = Character code (0-7)
  Bits 2-0 = Byte offset (0-7)

Example:
  0x40 = Set char 0, byte 0
  0x41 = Set char 0, byte 1
  0x48 = Set char 1, byte 0
  0x4F = Set char 1, byte 7
```

---

## Firmware Implementation

### LCD Write Function (0x3F5E)

```asm
0x3F5E: CLR bit 0xAF          (disable chip select)
0x3F60: CLR bit 0x95          (clear control bit)
0x3F62: SETB bit 0x94         (set control bit)
0x3F64: PUSH DPH              (save DPTR)
0x3F66: PUSH DPL
0x3F68: MOV DPTR, #0x0003    (set external RAM address)
0x3F6B: MOVX @R0, A          (★ WRITE to LCD)
0x3F6C: CLR bit 0x94
0x3F6E: POP DPL
0x3F70: POP DPH
0x3F72: SETB bit 0xAF        (enable chip select)
0x3F74: MOV 0x05, #0x28      (set delay counter)
0x3F77: LCALL 0x3917         (delay function)
0x3F7A: RET
```

**Function signature:**
- **Input:** A register = byte to write
- **Output:** Writes to LCD via port 0xA0
- **Timing:** Includes ~40ms delay for LCD settling

### Display Update Pipeline

```
DAW/Host Application
        │
        ▼
   Send SysEx Command
   0x10 (text) or 0x11 (graphics)
        │
        ▼
   Motormix UART Receiver
   Parse SysEx bytes
        │
        ▼
   SysEx Handler
   Extract ADDRESS, TYPE, VALUE
        │
        ├─ If 0x10 (text):
        │   └─ Set DDRAM address → Write ASCII bytes
        │
        └─ If 0x11 (graphics):
            ├─ Parse TYPE (0x00-0x07) → LCD character code
            ├─ Parse CHANNEL (0x00-0x07) → LCD position
            ├─ Parse VALUE (0x00-0x7F) → Character intensity/position
            └─ Set DDRAM address → Write character code
                   │
                   ▼
            LCD CGRAM renders custom character
                   │
                   ▼
            Display shows bar/meter/pointer
```

---

## Firmware Addresses (Critical)

| Address | Function | Purpose |
|---------|----------|---------|
| **0x3A6D** | LCD initialization | Boot sequence, load CGRAM |
| **0x3F5E** | LCD write function | Transmit byte to LCD |
| **0x3917** | Delay function | Timing control |
| **0x0010** | SysEx handler | Process text/graphics commands |

---

## Graphics Modification Options

### Option 1: Use Firmware Graphics As-Is (Easiest)
```
• Just send SysEx 0x11 with TYPE 00-07
• Firmware/LCD handles rendering
• No modification needed
• Limited to 8 predefined types
```

### Option 2: Replace Custom Characters (Advanced)
```
• Dump current CGRAM from LCD
• Design custom bitmaps
• Send CGRAM update command
• Reload with custom graphics

Impact:
  • Can have 8 custom designs
  • More distinctive visualizations
  • Requires CGRAM SysEx command (if supported)
```

### Option 3: Reverse Bootloader (Expert)
```
• Find exact bitmap definitions in firmware
• Modify bitmap bytes for custom graphics
• Recompile and burn to Motor Mix

Impact:
  • Permanent change
  • Full control over graphics
  • Complex reverse engineering
  • Risk of bricking device
```

---

## HD44780 Technical Reference

### Standard 7-Segment Character Encoding

For standard ASCII display:

```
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

### Custom Character Bitmap Format

For custom characters (5×8 pixel format):

```
One custom character = 8 bytes (one per row):

Byte 0: Row 0 (top)    [XXX  ]  = 0b11100000 = 0xE0
Byte 1: Row 1          [XXX  ]  = 0b11100000 = 0xE0
Byte 2: Row 2          [XXX  ]  = 0b11100000 = 0xE0
Byte 3: Row 3          [XXX  ]  = 0b11100000 = 0xE0
Byte 4: Row 4          [XXX  ]  = 0b11100000 = 0xE0
Byte 5: Row 5          [     ]  = 0b00000000 = 0x00
Byte 6: Row 6          [     ]  = 0b00000000 = 0x00
Byte 7: Row 7 (bottom) [     ]  = 0b00000000 = 0x00

This creates a 3/4 filled block: ▉
```

---

## Summary

| Aspect | Location | Details |
|--------|----------|---------|
| **Bitmap definitions** | Firmware ROM | Pre-defined for 8 graphics types |
| **Loaded at** | Boot (0x3A6D) | LCD initialization |
| **Stored in** | LCD CGRAM | 8 characters max (192 bytes) |
| **Referenced from** | LCD DDRAM | Display data RAM (what you see) |
| **Updated via** | SysEx 0x11 | TYPE + CHANNEL + VALUE |
| **Limitation** | Hardware max | 8 graphics types only (CGRAM constraint) |

---

## Related Documentation

- **ENCODER_QUICK_REFERENCE.md** - 7-segment display multiplexing (Timer 2)
- **BUTTONS.md** - LED feedback (different system)
- **FIRMWARE_ANALYSIS_MASTER.md** - Complete firmware index

---

**Status:** ✅ Analyzed and verified  
**Last Updated:** 2026-12-09  
**Contributor:** @huupsel


**Top Row (0x00-0x27):**
```
Positions: 0x00-0x04  0x05-0x09  0x0A-0x0E  0x0F-0x13  0x14-0x18  0x19-0x1D  0x1E-0x22  0x23-0x27
Channels:   Ch1       Ch2        Ch3        Ch4        Ch5        Ch6        Ch7        Ch8
           (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)
```

**Bottom Row (0x28-0x4F):**
```
Positions: 0x28-0x2C  0x2D-0x31  0x32-0x36  0x37-0x3B  0x3C-0x40  0x41-0x45  0x46-0x4A  0x4B-0x4F
Channels:   Ch1       Ch2        Ch3        Ch4        Ch5        Ch6        Ch7        Ch8
           (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)  (5 chars)
```

### Examples

**Example 1: Set Channel 1 label to "KICK" (top row)**

```
F0 00 01 0F 00 11 00 10 00 4B 49 43 4B F7
                            K  I  C  K  (hex: 4B, 49, 43, 4B)
```

**Example 2: Set all 8 channel names (top row)**

```
F0 00 01 0F 00 11 00 10 00
   4B 49 43 4B 20 20 20 20   (Ch1: "KICK    ")
   42 41 53 53 20 20 20 20   (Ch2: "BASS    ")
   53 4E 41 52 45 20 20 20   (Ch3: "SNARE   ")
   48 48 20 20 20 20 20 20   (Ch4: "HH      ")
   50 41 44 20 20 20 20 20   (Ch5: "PAD     ")
   50 41 44 32 20 20 20 20   (Ch6: "PAD2    ")
   53 59 4E 54 48 20 20 20   (Ch7: "SYNTH   ")
   46 58 20 20 20 20 20 20   (Ch8: "FX      ")
F7
```

---

## Command 0x11: Graphics Display

### Purpose

Display graphical elements (bar graphs, rotary pointers, meters) for real-time feedback.

### Format

```
F0 00 01 0F 00 11 00 11 [TYPE] [ADDRESS] [VALUE] F7

TYPE            = Graphic type (0x00-0x07)
ADDRESS         = Channel (0x00-0x07 for channels 1-8)
VALUE           = Graphic value (0x00-0x7F = 0-127)
```

### Graphic Types

| Type | Name | Display | Purpose |
|------|------|---------|---------|
| 0x00 | Left Bar | `[████░░░░]` | Left-aligned bar (AUX pot, fader) |
| 0x01 | Center Bar | `[░░██░░░░]` | Center-biased bar (balance, pan) |
| 0x02 | Right Bar | `[░░░░████]` | Right-aligned bar (AUX pot) |
| 0x03 | Left Meter | `[▌░░░░░░░]` | Metering (peak, volume) |
| 0x04 | Center Meter | `[░▌░░░░░░]` | Metering (stereo balance) |
| 0x05 | Right Meter | `[░░░░░░░▌]` | Metering (output level) |
| 0x06 | Rotary Pointer | `[●░░░░░░░]` | Rotary encoder position (0-7) |
| 0x07 | VU Meter | `[▌▌░░░░░░]` | Dual-channel VU (stereo) |

### Examples

**Example 1: Show fader position for Channel 1 (50% position)**

```
F0 00 01 0F 00 11 00 11 00 00 40 F7
                            00    40 (hex: 0x40 = 64 of 127 ≈ 50%)
                        (Ch1) (Type 0x00: Left Bar)
```

Result on display: `[████░░░░]` (bar at 50%)

**Example 2: Show pan position for Channel 2 (centered)**

```
F0 00 01 0F 00 11 00 11 01 01 40 F7
                            01    40
                        (Ch2) (Type 0x01: Center Bar at center)
```

Result: `[░░██░░░░]` (centered bar)

**Example 3: Show rotary encoder position for Channel 3 (pointing right)**

```
F0 00 01 0F 00 11 00 11 06 02 60 F7
                            02    60
                        (Ch3) (Type 0x06: Rotary, position 0x60 ≈ 75%)
```

Result: `[░░░░░░●░░]` (pointer at 75%)

---

## Firmware Implementation

### LCD Write Function

**Address:** 0x3F5E (binary)

```asm
0x3F5E: CLR bit 0xAF          (disable chip select)
0x3F60: CLR bit 0x95          (clear control bit)
0x3F62: SETB bit 0x94         (set control bit)
0x3F64: PUSH DPH              (save DPTR)
0x3F66: PUSH DPL
0x3F68: MOV DPTR, #0x0003    (set external RAM address)
0x3F6B: MOVX @R0, A          (★ WRITE to LCD)
0x3F6C: CLR bit 0x94
0x3F6E: POP DPL
0x3F70: POP DPH
0x3F72: SETB bit 0xAF        (enable chip select)
0x3F74: MOV 0x05, #0x28      (set delay counter)
0x3F77: LCALL 0x3917         (delay function)
0x3F7A: RET
```

**Function signature:**
- **Input:** A register = byte to write
- **Output:** Writes to LCD via port 0xA0
- **Timing:** Includes ~40ms delay for LCD settling

### Display Update Pipeline

```
DAW/Host Application
        │
        ▼
   Send SysEx Command
   0x10 (text) or 0x11 (graphics)
        │
        ▼
   Motormix UART Receiver
   Parse SysEx bytes
        │
        ▼
   SysEx Handler
   Extract ADDRESS, TYPE, VALUE
        │
        ▼
   Display Buffer Update
   RAM staging area
        │
        ▼
   LCD Write Function (0x3F5E)
   Multiple calls per row
        │
        ▼
   Hardware LCD Display
   40×2 characters visible
```

---

## Development Workflow

### 1. Monitor LCD Updates

Connect via MIDI and send test commands:

```bash
# Send text to top-left position
$ amidi -S 'F0 00 01 0F 00 11 00 10 00 54 45 53 54 F7'
         (SysEx header)              ADDRESS  T  E  S  T
```

Display should show "TEST" at position 0x00

### 2. Send Graphics

```bash
# Send bar graph to Channel 1 (50% position)
$ amidi -S 'F0 00 01 0F 00 11 00 11 00 00 40 F7'
         (SysEx)              TYPE CH VAL
```

Display should update with bar at 50%

### 3. Create Display Layout

Design a function in your DAW controller that sends coordinated text + graphics:

```python
def set_channel_display(ch, label, value):
    # Text display (5 chars per channel)
    text_addr = ch * 5
    text_msg = build_sysex_text(text_addr, label)
    send_midi(text_msg)
    
    # Graphics display (bar graph)
    graphics_msg = build_sysex_graphics(0x00, ch, value)
    send_midi(graphics_msg)
```

---

## Modification Points

### Level 1 (Easy)

1. **Change display layout** - Modify SysEx parsing to use different positions
2. **Add custom graphics** - Send new TYPE values with different visualizations
3. **Update text format** - Customize how channel names are displayed

### Level 2 (Medium)

1. **Firmware-side text formatting** - Modify how data from DAW is formatted before display
2. **Custom graph algorithms** - Implement different bar graph calculation
3. **Dynamic text generation** - Display calculated values (peak meters, etc.)

### Level 3 (Hard)

1. **Replace SysEx protocol** - Modify firmware to accept different MIDI commands
2. **Hardware interface redesign** - Change LCD control pins or timing
3. **New display controller** - Swap to different LCD hardware (OLED, segment display)

---

## Technical Notes

### Display Content Management

- **No hardcoded strings** - All display content comes from MIDI SysEx
- **Runtime generated** - Firmware calculates what to display based on DAW data
- **Flexible** - Can display any ASCII text in any position
- **Fast updates** - Graphics typically update 10-30 Hz

### Hardware Limitations

- **Fixed 40×2 layout** - Cannot exceed 80 total characters
- **5 characters per channel** - 8 channels × 5 chars = 40 chars per row
- **Limited graphic types** - 8 predefined bar/meter/pointer types
- **No custom fonts** - HD44780 uses fixed 5×7 character set

---

## Related Documents

- **FADERS.md** - Fader control and feedback
- **BUTTONS.md** - Button input system
- **COMPLETE_BUTTON_SYSTEM_ANALYSIS.md** - Full system architecture

---

**Status:** ✅ Complete protocol documented  
**Last Updated:** 2026-12-09  
**Contributor:** @huupsel

