# Motormix Buttons

## Overview

The Motormix features **72 total buttons** organized into groups:
- **40 channel strip buttons** (5 per channel × 8 channels): MUTE, SOLO, REC, SELECT, PAN
- **8 left-side buttons**: SHIFT, UNDO, DEFAULT, ALL, WINDOW, PLUG IN, SUSPEND, AUTO
- **8 right-side buttons**: ESCAPE, ENTER, LAST, NEXT, REWIND, F-FWD, STOP, PLAY
- **7 global-left buttons** + **8 global-right buttons**: BANK, GROUP, REC/RDY, FUNCTA, WRITE, FUNCTB, OTHER, FUNCTC, FX-BYPASS, EFF1, SEND MUTE, EFF2, PRE/POST, EFF3, SELECT, EFF4

---

## MIDI Input Protocol

### Button Press/Release Format

```
B0 0F [Button_ID] 2F [State]
│  │  │           │  └─ 0x40 = Pressed, 0x00 = Released
│  │  │           └────── Constant 0x2F
│  │  └──────────────────── Button identifier (0x00-0x0B)
│  └────────────────────── CC channel
└───────────────────────── MIDI Channel 1 (B0)
```

**Button ID Mapping:**

| Group | CC Bank | Buttons | Purpose |
|-------|---------|---------|---------|
| **Channel Strips** | 0x00-0x07 | MUTE, SOLO, REC, SELECT, PAN | 5 buttons per channel |
| **Left Side** | 0x08 | SHIFT, UNDO, DEFAULT, etc. | Side control buttons |
| **Right Side** | 0x09 | ESCAPE, ENTER, LAST, etc. | Transport/navigation |
| **Global Left** | 0x0A | BANK, GROUP, REC/RDY, etc. | Global functions |
| **Global Right** | 0x0B | FX-BYPASS, SEND MUTE, PRE/POST | Effect/send controls |

---

## LED Feedback Protocol

### Output Format

```
B0 0C [Button_ID] 2C [LED_State]
│  │  │           │  └─ LED state: OFF/ON/BLINK
│  │  │           └────── Constant 0x2C
│  │  └──────────────────── Button identifier (0x00-0x0B, same as input!)
│  └────────────────────── LED feedback CC channel
└───────────────────────── MIDI Channel 1 (B0)
```

### LED State Values

| State | Formula | Range | Example (Button 0) |
|-------|---------|-------|-------------------|
| **OFF** | `index` | 0x00-0x07 | 0x00 |
| **ON** | `0x40 + index` | 0x40-0x47 | 0x40 |
| **BLINK** | `0x50 + index` | 0x50-0x57 | 0x50 |

---

## Complete Button Map

### Channel Strip Buttons (CC 0x00-0x07, 8 channels × 5 types)

```
Button Type:  MUTE    SOLO    REC     SELECT  PAN
Button Index: 0x00    0x01    0x02    0x03    0x04
```

**Example - Channel 1 MUTE:**
- Pressed: `B0 0F 00 2F 40`
- Released: `B0 0F 00 2F 00`
- LED OFF: `B0 0C 00 2C 00`
- LED ON: `B0 0C 00 2C 40`
- LED BLINK: `B0 0C 00 2C 50`

**Pattern repeats for channels 1-8** with 5-button stride

---

### Left-Side Buttons (CC 0x08, 8 buttons)

| Button | Index | Pressed | Released | LED OFF | LED ON | LED BLINK |
|--------|-------|---------|----------|---------|--------|-----------|
| SHIFT | 0x40 | B0 0F 08 2F 40 | B0 0F 08 2F 00 | B0 0C 08 2C 00 | B0 0C 08 2C 40 | B0 0C 08 2C 50 |
| UNDO | 0x41 | B0 0F 08 2F 41 | B0 0F 08 2F 01 | B0 0C 08 2C 01 | B0 0C 08 2C 41 | B0 0C 08 2C 51 |
| DEFAULT | 0x42 | B0 0F 08 2F 42 | B0 0F 08 2F 02 | B0 0C 08 2C 02 | B0 0C 08 2C 42 | B0 0C 08 2C 52 |
| ALL | 0x43 | B0 0F 08 2F 43 | B0 0F 08 2F 03 | B0 0C 08 2C 03 | B0 0C 08 2C 43 | B0 0C 08 2C 53 |
| WINDOW | 0x44 | B0 0F 08 2F 44 | B0 0F 08 2F 04 | B0 0C 08 2C 04 | B0 0C 08 2C 44 | B0 0C 08 2C 54 |
| PLUG IN | 0x45 | B0 0F 08 2F 45 | B0 0F 08 2F 05 | B0 0C 08 2C 05 | B0 0C 08 2C 45 | B0 0C 08 2C 55 |
| SUSPEND | 0x46 | B0 0F 08 2F 46 | B0 0F 08 2F 06 | B0 0C 08 2C 06 | B0 0C 08 2C 46 | B0 0C 08 2C 56 |
| AUTO | 0x47 | B0 0F 08 2F 47 | B0 0F 08 2F 07 | B0 0C 08 2C 07 | B0 0C 08 2C 47 | B0 0C 08 2C 57 |

---

### Right-Side Buttons (CC 0x09, 8 buttons)

| Button | Index | Pressed | Released | LED OFF | LED ON | LED BLINK |
|--------|-------|---------|----------|---------|--------|-----------|
| ESCAPE | 0x40 | B0 0F 09 2F 40 | B0 0F 09 2F 00 | B0 0C 09 2C 00 | B0 0C 09 2C 40 | B0 0C 09 2C 50 |
| ENTER | 0x41 | B0 0F 09 2F 41 | B0 0F 09 2F 01 | B0 0C 09 2C 01 | B0 0C 09 2C 41 | B0 0C 09 2C 51 |
| LAST | 0x42 | B0 0F 09 2F 42 | B0 0F 09 2F 02 | B0 0C 09 2C 02 | B0 0C 09 2C 42 | B0 0C 09 2C 52 |
| NEXT | 0x43 | B0 0F 09 2F 43 | B0 0F 09 2F 03 | B0 0C 09 2C 03 | B0 0C 09 2C 43 | B0 0C 09 2C 53 |
| REWIND | 0x44 | B0 0F 09 2F 44 | B0 0F 09 2F 04 | B0 0C 09 2C 04 | B0 0C 09 2C 44 | B0 0C 09 2C 54 |
| F-FWD | 0x45 | B0 0F 09 2F 45 | B0 0F 09 2F 05 | B0 0C 09 2C 05 | B0 0C 09 2C 45 | B0 0C 09 2C 55 |
| STOP | 0x46 | B0 0F 09 2F 46 | B0 0F 09 2F 06 | B0 0C 09 2C 06 | B0 0C 09 2C 46 | B0 0C 09 2C 56 |
| PLAY | 0x47 | B0 0F 09 2F 47 | B0 0F 09 2F 07 | B0 0C 09 2C 07 | B0 0C 09 2C 47 | B0 0C 09 2C 57 |

---

### Global-Left Buttons (CC 0x0A, 7-8 buttons)

| Button | Index | Pressed | Released | LED OFF | LED ON | LED BLINK |
|--------|-------|---------|----------|---------|--------|-----------|
| BANK | 0x40 | B0 0F 0A 2F 40 | B0 0F 0A 2F 00 | B0 0C 0A 2C 00 | B0 0C 0A 2C 40 | B0 0C 0A 2C 50 |
| GROUP | 0x41 | B0 0F 0A 2F 41 | B0 0F 0A 2F 01 | B0 0C 0A 2C 01 | B0 0C 0A 2C 41 | B0 0C 0A 2C 51 |
| REC/RDY | 0x42 | B0 0F 0A 2F 42 | B0 0F 0A 2F 02 | B0 0C 0A 2C 02 | B0 0C 0A 2C 42 | B0 0C 0A 2C 52 |
| FUNCTA | 0x43 | — | — | B0 0C 0A 2C 03 | B0 0C 0A 2C 43 | B0 0C 0A 2C 53 |
| WRITE | 0x44 | B0 0F 0A 2F 45 | B0 0F 0A 2F 05 | B0 0C 0A 2C 04 | B0 0C 0A 2C 44 | B0 0C 0A 2C 54 |
| FUNCTB | 0x45 | — | — | B0 0C 0A 2C 05 | B0 0C 0A 2C 45 | B0 0C 0A 2C 55 |
| OTHER | 0x46 | B0 0F 0A 2F 46 | B0 0F 0A 2F 06 | B0 0C 0A 2C 06 | B0 0C 0A 2C 46 | B0 0C 0A 2C 56 |
| FUNCTC | 0x47 | — | — | B0 0C 0A 2C 07 | B0 0C 0A 2C 47 | B0 0C 0A 2C 57 |

---

### Global-Right Buttons (CC 0x0B, 8 buttons)

| Button | Index | Pressed | Released | LED OFF | LED ON | LED BLINK |
|--------|-------|---------|----------|---------|--------|-----------|
| FX-BYPASS | 0x40 | B0 0F 0B 2F 40 | B0 0F 0B 2F 00 | B0 0C 0B 2C 00 | B0 0C 0B 2C 40 | B0 0C 0B 2C 50 |
| EFF1 | 0x41 | — | — | B0 0C 0B 2C 01 | B0 0C 0B 2C 41 | B0 0C 0B 2C 51 |
| SEND MUTE | 0x42 | B0 0F 0B 2F 41 | B0 0F 0B 2F 01 | B0 0C 0B 2C 02 | B0 0C 0B 2C 42 | B0 0C 0B 2C 52 |
| EFF2 | 0x43 | — | — | B0 0C 0B 2C 03 | B0 0C 0B 2C 43 | B0 0C 0B 2C 53 |
| PRE/POST | 0x44 | B0 0F 0B 2F 42 | B0 0F 0B 2F 02 | B0 0C 0B 2C 04 | B0 0C 0B 2C 44 | B0 0C 0B 2C 54 |
| EFF3 | 0x45 | — | — | B0 0C 0B 2C 05 | B0 0C 0B 2C 45 | B0 0C 0B 2C 55 |
| SELECT | 0x46 | B0 0F 0B 2F 43 | B0 0F 0B 2F 03 | B0 0C 0B 2C 06 | B0 0C 0B 2C 46 | B0 0C 0B 2C 56 |
| EFF4 | 0x47 | — | — | B0 0C 0B 2C 07 | B0 0C 0B 2C 47 | B0 0C 0B 2C 57 |

---

## Firmware Architecture

### Key Firmware Locations

| Address | Component | Purpose | Status |
|---------|-----------|---------|--------|
| **0x1426** | Button Handler #1 | Main button processor | ✅ Analyzed |
| **0x1551** | Port Reader (GPIO) | Read button states from hardware | ✅ Analyzed |
| **0x14E5** | Port Reader (Debounce) | Debounce logic + LED control | ✅ Analyzed |
| **0x0147** | MIDI Dispatcher | Main CC output router | ✅ Located |
| **0x877C** | CC Transmitter | Send CC messages via UART | ✅ Located |
| **0x0C29** | LED Handler | Process incoming LED feedback (CC 0x0C) | ✅ Analyzed |
| **0x0C5C** | LED Sub-Handler 1 | LED bank selection | ✅ Analyzed |
| **0x0C70** | LED Sub-Handler 2 | LED output processor | ✅ Analyzed |

### Button Handler #1 (0x1426) - Detailed Flow

**High-level operation:**

```
Button Handler Entry (0x1426)
        │
        ├─→ 0x166C: Pre-processing
        └─→ 0x142D: Main state machine
                │
                ├─→ Read flag at 0x53 (control flag)
                ├─→ Check bit 0x1A (ready flag)
                ├─→ Check bit 0x58 (mode flag)
                ├─→ Check bit 0x13 (secondary flag)
                ├─→ Check bit 0x0D (CRITICAL: button active indicator!)
                │
                ├─→ IF bit 0x0D SET:
                │   ├─→ LCALL 0x1551 (Get button state from hardware)
                │   ├─→ Build MIDI message:
                │   │   ├─ 0x58 ← 0x0F (CC number)
                │   │   ├─ 0x59 ← Button ID
                │   │   ├─ 0x5A ← 0x2F (Status byte)
                │   │   ├─ 0x5B ← Button state (0x40=press, 0x00=release)
                │   │   └─ LCALL 0x877C (Transmit CC!)
                │   └─ CLR 0x1A (clear flag)
                │
                └─→ ELSE: Debounce/validation path
```

**Key discoveries:**

- **Bit 0x0D = "Button activity detected"** - when set, a button changed state
- **Function 0x1551** reads the hardware GPIO and determines which button changed
- **MIDI message staging area** at RAM 0x58-0x5B:
  - 0x58 = CC number (0x0F for buttons)
  - 0x59 = Button ID (0x00-0x0B)
  - 0x5A = Status byte (0x2F)
  - 0x5B = State value (0x40 pressed, 0x00 released)
- **Function 0x877C** transmits the staged MIDI message via UART

### Debounce Mechanism

The firmware implements a **4-state debounce machine** (RAM address 0x6D):

```
State 0x00 → 0x01 → 0x02 → 0x03
(Released)                 (Confirmed Pressed)

Reverse direction on release
```

This prevents false button presses from electrical noise.

### LED Feedback Handler (0x0C29)

When the DAW sends **CC 0x0C** (LED feedback), the firmware:

1. Receives CC message: `B0 0C [button_id] 2C [led_value]`
2. Extracts button_id and led_value
3. Calls LED output routines (0x0C5C, 0x0C70)
4. Drives GPIO pins connected to button LEDs
5. LED state updated on hardware

---

## Modification Examples

### Level 1 (Easy) - Change Button CC Assignment

**Goal:** Remap SHIFT button from bank 0x08 to bank 0x09

```asm
Location 0x142D (Button Handler):
BEFORE: MOV 0x59, 0x08    (Button ID = 0x08)
AFTER:  MOV 0x59, 0x09    (Button ID = 0x09)
```

### Level 2 (Medium) - Swap Button Functionality

**Goal:** Swap SHIFT and ENTER buttons

Requires modifying the GPIO port mapping in 0x1551 to read different pins for each button.

### Level 3 (Hard) - Custom Debounce Algorithm

**Goal:** Reduce debounce time (make buttons more responsive)

Modify the state machine at 0x6D:
- Current: 4 states (slow debounce)
- New: 2 states (fast response)

Requires careful timing analysis to avoid false presses.

---

## Related Documents

- **LED_FEEDBACK_HANDLER.md** - LED control system (CC 0x0C)
- **COMPLETE_BUTTON_SYSTEM_ANALYSIS.md** - Full system architecture
- **FIRMWARE_ANALYSIS_MASTER.md** - Critical locations index

---

**Status:** ✅ Analyzed and verified in firmware  
**Total Buttons:** 72  
**Last Updated:** 2026-12-09  
**Contributor:** @huupsel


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
