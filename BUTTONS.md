# Motormix MIDI Button Map & LED Feedback

**Input (Button Presses):** CC 0x0F with Button IDs 0x00-0x0B
**Output (LED Feedback):** CC 0x0C with same Button IDs

## LED Feedback Value Patterns

| State | Formula | Example (Button Index 0) |
|-------|---------|--------------------------|
| **OFF** | `index` (0x00-0x07) | 0x00 |
| **ON** | `0x40 + index` | 0x40 |
| **BLINK** | `0x50 + index` | 0x50 |

**LED Command Format:**
- Status: `B0` (CC, Channel 0)
- CC: `0C` (LED feedback)
- Button ID: `0x00-0x0B` (same as input!)
- Data1: `2C` (always constant!)
- Data2: `0x00-0x07` (OFF), `0x40-0x47` (ON), `0x50-0x57` (BLINK)

---

## Channel Buttons (Button IDs 0x00-0x07, 8 channels × 5 types = 40 buttons)

### MUTE (Channel 1-8) - Button ID 0x00
- **Pressed:** `B0 0F 00 2F 42`
- **Released:** `B0 0F 00 2F 02`
- **LED OFF:** `B0 0C 00 2C 00`
- **LED ON:** `B0 0C 00 2C 40`
- **LED BLINK:** `B0 0C 00 2C 50`

### SOLO (Channel 1-8) - Button ID 0x01
- **Pressed:** `B0 0F 01 2F 42`
- **Released:** `B0 0F 01 2F 02`
- **LED OFF:** `B0 0C 01 2C 01`
- **LED ON:** `B0 0C 01 2C 41`
- **LED BLINK:** `B0 0C 01 2C 51`

### REC (Channel 1-8) - Button ID 0x02
- **Pressed:** `B0 0F 02 2F 42`
- **Released:** `B0 0F 02 2F 02`
- **LED OFF:** `B0 0C 02 2C 02`
- **LED ON:** `B0 0C 02 2C 42`
- **LED BLINK:** `B0 0C 02 2C 52`

### SELECT (Channel 1-8) - Button ID 0x03
- **Pressed:** `B0 0F 03 2F 42`
- **Released:** `B0 0F 03 2F 02`
- **LED OFF:** `B0 0C 03 2C 03`
- **LED ON:** `B0 0C 03 2C 43`
- **LED BLINK:** `B0 0C 03 2C 53`

### PAN (Channel 1-8) - Button ID 0x04
- **Pressed:** `B0 0F 04 2F 42`
- **Released:** `B0 0F 04 2F 02`
- **LED OFF:** `B0 0C 04 2C 04`
- **LED ON:** `B0 0C 04 2C 44`
- **LED BLINK:** `B0 0C 04 2C 54`

---

## Left-Side Buttons (Button ID 0x08, 8 buttons)

### SHIFT - Button ID 0x08, Index 0x40/0x00
- **Pressed:** `B0 0F 08 2F 40`
- **Released:** `B0 0F 08 2F 00`
- **LED OFF:** `B0 0C 08 2C 00`
- **LED ON:** `B0 0C 08 2C 40`
- **LED BLINK:** `B0 0C 08 2C 50`

### UNDO - Button ID 0x08, Index 0x41/0x01
- **Pressed:** `B0 0F 08 2F 41`
- **Released:** `B0 0F 08 2F 01`
- **LED OFF:** `B0 0C 08 2C 01`
- **LED ON:** `B0 0C 08 2C 41`
- **LED BLINK:** `B0 0C 08 2C 51`

### DEFAULT - Button ID 0x08, Index 0x42/0x02
- **Pressed:** `B0 0F 08 2F 42`
- **Released:** `B0 0F 08 2F 02`
- **LED OFF:** `B0 0C 08 2C 02`
- **LED ON:** `B0 0C 08 2C 42`
- **LED BLINK:** `B0 0C 08 2C 52`

### ALL - Button ID 0x08, Index 0x43/0x03
- **Pressed:** `B0 0F 08 2F 43`
- **Released:** `B0 0F 08 2F 03`
- **LED OFF:** `B0 0C 08 2C 03`
- **LED ON:** `B0 0C 08 2C 43`
- **LED BLINK:** `B0 0C 08 2C 53`

### WINDOW - Button ID 0x08, Index 0x44/0x04
- **Pressed:** `B0 0F 08 2F 44`
- **Released:** `B0 0F 08 2F 04`
- **LED OFF:** `B0 0C 08 2C 04`
- **LED ON:** `B0 0C 08 2C 44`
- **LED BLINK:** `B0 0C 08 2C 54`

### PLUG IN - Button ID 0x08, Index 0x45/0x05
- **Pressed:** `B0 0F 08 2F 45`
- **Released:** `B0 0F 08 2F 05`
- **LED OFF:** `B0 0C 08 2C 05`
- **LED ON:** `B0 0C 08 2C 45`
- **LED BLINK:** `B0 0C 08 2C 55`

### SUSPEND - Button ID 0x08, Index 0x46/0x06
- **Pressed:** `B0 0F 08 2F 46`
- **Released:** `B0 0F 08 2F 06`
- **LED OFF:** `B0 0C 08 2C 06`
- **LED ON:** `B0 0C 08 2C 46`
- **LED BLINK:** `B0 0C 08 2C 56`

### AUTO - Button ID 0x08, Index 0x47/0x07
- **Pressed:** `B0 0F 08 2F 47`
- **Released:** `B0 0F 08 2F 07`
- **LED OFF:** `B0 0C 08 2C 07`
- **LED ON:** `B0 0C 08 2C 47`
- **LED BLINK:** `B0 0C 08 2C 57`

---

## Right-Side Buttons (Button ID 0x09, 8 buttons)

### ESCAPE - Button ID 0x09, Index 0x40/0x00
- **Pressed:** `B0 0F 09 2F 40`
- **Released:** `B0 0F 09 2F 00`
- **LED OFF:** `B0 0C 09 2C 00`
- **LED ON:** `B0 0C 09 2C 40`
- **LED BLINK:** `B0 0C 09 2C 50`

### ENTER - Button ID 0x09, Index 0x41/0x01
- **Pressed:** `B0 0F 09 2F 41`
- **Released:** `B0 0F 09 2F 01`
- **LED OFF:** `B0 0C 09 2C 01`
- **LED ON:** `B0 0C 09 2C 41`
- **LED BLINK:** `B0 0C 09 2C 51`

### LAST - Button ID 0x09, Index 0x42/0x02
- **Pressed:** `B0 0F 09 2F 42`
- **Released:** `B0 0F 09 2F 02`
- **LED OFF:** `B0 0C 09 2C 02`
- **LED ON:** `B0 0C 09 2C 42`
- **LED BLINK:** `B0 0C 09 2C 52`

### NEXT - Button ID 0x09, Index 0x43/0x03
- **Pressed:** `B0 0F 09 2F 43`
- **Released:** `B0 0F 09 2F 03`
- **LED OFF:** `B0 0C 09 2C 03`
- **LED ON:** `B0 0C 09 2C 43`
- **LED BLINK:** `B0 0C 09 2C 53`

### REWIND - Button ID 0x09, Index 0x44/0x04
- **Pressed:** `B0 0F 09 2F 44`
- **Released:** `B0 0F 09 2F 04`
- **LED OFF:** `B0 0C 09 2C 04`
- **LED ON:** `B0 0C 09 2C 44`
- **LED BLINK:** `B0 0C 09 2C 54`

### F-FWD - Button ID 0x09, Index 0x45/0x05
- **Pressed:** `B0 0F 09 2F 45`
- **Released:** `B0 0F 09 2F 05`
- **LED OFF:** `B0 0C 09 2C 05`
- **LED ON:** `B0 0C 09 2C 45`
- **LED BLINK:** `B0 0C 09 2C 55`

### STOP - Button ID 0x09, Index 0x46/0x06
- **Pressed:** `B0 0F 09 2F 46`
- **Released:** `B0 0F 09 2F 06`
- **LED OFF:** `B0 0C 09 2C 06`
- **LED ON:** `B0 0C 09 2C 46`
- **LED BLINK:** `B0 0C 09 2C 56`

### PLAY - Button ID 0x09, Index 0x47/0x07
- **Pressed:** `B0 0F 09 2F 47`
- **Released:** `B0 0F 09 2F 07`
- **LED OFF:** `B0 0C 09 2C 07`
- **LED ON:** `B0 0C 09 2C 47`
- **LED BLINK:** `B0 0C 09 2C 57`

---

## Global-Left Buttons (Button ID 0x0A)

### BANK - Button ID 0x0A, Index 0x40/0x00
- **Pressed:** `B0 0F 0A 2F 40`
- **Released:** `B0 0F 0A 2F 00`
- **LED OFF:** `B0 0C 0A 2C 00`
- **LED ON:** `B0 0C 0A 2C 40`
- **LED BLINK:** `B0 0C 0A 2C 50`

### GROUP - Button ID 0x0A, Index 0x41/0x01
- **Pressed:** `B0 0F 0A 2F 41`
- **Released:** `B0 0F 0A 2F 01`
- **LED OFF:** `B0 0C 0A 2C 01`
- **LED ON:** `B0 0C 0A 2C 41`
- **LED BLINK:** `B0 0C 0A 2C 51`

### REC/RDY - Button ID 0x0A, Index 0x42/0x02
- **Pressed:** `B0 0F 0A 2F 42`
- **Released:** `B0 0F 0A 2F 02`
- **LED OFF:** `B0 0C 0A 2C 02`
- **LED ON:** `B0 0C 0A 2C 42`
- **LED BLINK:** `B0 0C 0A 2C 52`

### FUNCTA - Button ID 0x0A, Index 0x43/0x03
- **LED OFF:** `B0 0C 0A 2C 03`
- **LED ON:** `B0 0C 0A 2C 43`
- **LED BLINK:** `B0 0C 0A 2C 53`

### WRITE - Button ID 0x0A, Index 0x44/0x04
- **Pressed:** `B0 0F 0A 2F 45`
- **Released:** `B0 0F 0A 2F 05`
- **LED OFF:** `B0 0C 0A 2C 04`
- **LED ON:** `B0 0C 0A 2C 44`
- **LED BLINK:** `B0 0C 0A 2C 54`

### FUNCTB - Button ID 0x0A, Index 0x45/0x05
- **LED OFF:** `B0 0C 0A 2C 05`
- **LED ON:** `B0 0C 0A 2C 45`
- **LED BLINK:** `B0 0C 0A 2C 55`

### OTHER - Button ID 0x0A, Index 0x46/0x06
- **Pressed:** `B0 0F 0A 2F 46`
- **Released:** `B0 0F 0A 2F 06`
- **LED OFF:** `B0 0C 0A 2C 06`
- **LED ON:** `B0 0C 0A 2C 46`
- **LED BLINK:** `B0 0C 0A 2C 56`

### FUNCTC - Button ID 0x0A, Index 0x47/0x07
- **LED OFF:** `B0 0C 0A 2C 07`
- **LED ON:** `B0 0C 0A 2C 47`
- **LED BLINK:** `B0 0C 0A 2C 57`

---

## Global-Right Buttons (Button ID 0x0B)

### FX-BYPASS - Button ID 0x0B, Index 0x40/0x00
- **Pressed:** `B0 0F 0B 2F 40`
- **Released:** `B0 0F 0B 2F 00`
- **LED OFF:** `B0 0C 0B 2C 00`
- **LED ON:** `B0 0C 0B 2C 40`
- **LED BLINK:** `B0 0C 0B 2C 50`

### EFF1 - Button ID 0x0B, Index 0x41/0x01
- **LED OFF:** `B0 0C 0B 2C 01`
- **LED ON:** `B0 0C 0B 2C 41`
- **LED BLINK:** `B0 0C 0B 2C 51`

### SEND MUTE - Button ID 0x0B, Index 0x42/0x02
- **Pressed:** `B0 0F 0B 2F 41`
- **Released:** `B0 0F 0B 2F 01`
- **LED OFF:** `B0 0C 0B 2C 02`
- **LED ON:** `B0 0C 0B 2C 42`
- **LED BLINK:** `B0 0C 0B 2C 52`

### EFF2 - Button ID 0x0B, Index 0x43/0x03
- **LED OFF:** `B0 0C 0B 2C 03`
- **LED ON:** `B0 0C 0B 2C 43`
- **LED BLINK:** `B0 0C 0B 2C 53`

### PRE/POST - Button ID 0x0B, Index 0x44/0x04
- **Pressed:** `B0 0F 0B 2F 42`
- **Released:** `B0 0F 0B 2F 02`
- **LED OFF:** `B0 0C 0B 2C 04`
- **LED ON:** `B0 0C 0B 2C 44`
- **LED BLINK:** `B0 0C 0B 2C 54`

### EFF3 - Button ID 0x0B, Index 0x45/0x05
- **LED OFF:** `B0 0C 0B 2C 05`
- **LED ON:** `B0 0C 0B 2C 45`
- **LED BLINK:** `B0 0C 0B 2C 55`

### SELECT - Button ID 0x0B, Index 0x46/0x06
- **Pressed:** `B0 0F 0B 2F 43`
- **Released:** `B0 0F 0B 2F 03`
- **LED OFF:** `B0 0C 0B 2C 06`
- **LED ON:** `B0 0C 0B 2C 46`
- **LED BLINK:** `B0 0C 0B 2C 56`

### EFF4 - Button ID 0x0B, Index 0x47/0x07
- **LED OFF:** `B0 0C 0B 2C 07`
- **LED ON:** `B0 0C 0B 2C 47`
- **LED BLINK:** `B0 0C 0B 2C 57`

---

## Firmware Locations

**LED Control Functions:**
- **0x7626** - Main LED control routine
- **0xbadc** - All LEDs ON (button lighting)
- **0x3bb6** - LED sequence/rainbow pattern
- **0xb7c9** - LED/Button shutdown

**Button Input Handlers:**
- **0x04CF** - External interrupt handler (button detection)
- **0x055D** - Button combo validation function
- **0x877C** - CC dispatcher (sends button CC messages via UART)
- **0x0F** - Button input CC channel
- **0x0C** - LED feedback CC channel

---

## Summary

**Total Buttons:** 67
- 40 channel buttons (5 types × 8 channels)
- 8 left-side buttons
- 8 right-side buttons
- 7 global-left buttons (input) / 8 (LED feedback)
- 4 global-right buttons (input) / 8 (LED feedback)

**MIDI Protocol:**
- Input: CC 0x0F, Button IDs 0x00-0x0B, Status 0x2F
- Output (LED): CC 0x0C, Button IDs 0x00-0x0B, Status 0x2C
- Values follow consistent pattern: OFF=index, ON=0x40+index, BLINK=0x50+index
