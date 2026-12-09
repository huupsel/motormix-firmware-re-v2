# Motor Mix Hardware Layout

## Front Panel Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  ┌─────────────────── LCD Display (40×2) ───────────────────┐  │
│  │                                                           │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────── BUTTON GRID ────────────────────────┐   │
│  │  VIEW  │  1   │  2   │  3   │  4   │  5   │  6   │  7   │ 8 │  ROTARY
│  │  ◀─  ▶──┤  □  │  □  │  □  │  □  │  □  │  □  │  □  │  □  │  □  5-4
│  │ BANK   │      │      │      │      │      │      │      │    │
│  │ GROUP  │  A  │  B  │  C  │  D  │  E  │  F  │  G  │  H  │    │
│  │ REC&T  │  □  │  □  │  □  │  □  │  □  │  □  │  □  │  □  │    │
│  │ WRITE  │      │      │      │      │      │      │      │    │
│  │ BURN D │  I  │  J  │  K  │  L  │  M  │  N  │  O  │  P  │    │
│  │        │  □  │  □  │  □  │  □  │  □  │  □  │  □  │  □  │    │
│  │        │      │      │      │      │      │      │      │    │
│  │        │  Q  │  R  │  S  │  T  │  U  │  V  │  W  │  X  │    │
│  │        │  □  │  □  │  □  │  □  │  □  │  □  │  □  │  □  │    │
│  │        │  SOLO    │  SOLO    │  SOLO    │  SOLO    │    │ FX  │
│  │        │          │          │          │          │    │ off-1
│  │        │  REC     │  REC     │  REC     │  REC     │    │ off-2
│  │        │          │          │          │          │    │ off-3
│  │        │  MUTE    │  MUTE    │  MUTE    │  MUTE    │    │ off-4
│  │        │  PAN/SEL │  PAN/SEL │  PAN/SEL │  PAN/SEL │    │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌────────────────── FADER SECTION ──────────────────────────┐  │
│  │  Fader 1  Fader 2  Fader 3  Fader 4  Fader 5  Fader 6  Fader 7  Fader 8  │
│  │   ◀──┐    ◀──┐     ◀──┐     ◀──┐     ◀──┐     ◀──┐     ◀──┐    ◀──┐  │
│  │   ├──┤    ├──┤     ├──┤     ├──┤     ├──┤     ├──┤     ├──┤    ├──┤  │
│  │   │  │    │  │     │  │     │  │     │  │     │  │     │  │    │  │  │
│  │   ├──┤    ├──┤     ├──┤     ├──┤     ├──┤     ├──┤     ├──┤    ├──┤  │
│  │   │  │    │  │     │  │     │  │     │  │     │  │     │  │    │  │  │
│  │   ├──┤    ├──┤     ├──┤     ├──┤     ├──┤     ├──┤     ├──┤    ├──┤  │
│  │   ▶──┘    ▶──┘     ▶──┘     ▶──┘     ▶──┘     ▶──┘     ▶──┘    ▶──┘  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌────────────────── LEFT BUTTONS ──────┐                       │
│  │ AUTO ENBL                             │                       │
│  │ MODE                                  │                       │
│  │ SUSPEND                               │  ┌─────── RIGHT ─────┐│
│  │ CREATE                                │  │ PLAY   │ TRANSPORT ││
│  │ PLUG-IN                               │  │ STOP   │           ││
│  │ COMPARE                               │  │        │ LOCATE    ││
│  │ WINDOW                                │  │ F-FWD  │ MONITOR   ││
│  │ TOOLS                                 │  │        │           ││
│  │ ALL                                   │  │ REWIND │ STATUS    ││
│  │ ALL/FINE                              │  │        │ NEXT      ││
│  │ DEFAULT                               │  │        │ CONFIGURE ││
│  │ BYPASS                                │  │ LAST   │ UTILITY   ││
│  │ UNDO                                  │  │        │ ENTER     ││
│  │ SAVE                                  │  │ ESCAPE │           ││
│  │ SHIFT                                 │  └───────────────────┘│
│  └────────────────────────────────────┘                       │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Panel Sections

### Top: Display Area
- **LCD Display:** 40 × 2 character HD44780-compatible
- **Rotary Encoder:** 1 push-encoder with 7-segment display (5-4)
- **Purpose:** Text labels, graphics, menu navigation

### Upper: Button Grid

#### Channel Strip Buttons (40 buttons, 8 channels × 5 rows)
```
Row 1: Pad numbers (1-8, A-H)
Row 2: Buttons with labels
Row 3: Pad numbers (I-P, Q-X, Y-Z, 0, *, /)
Row 4: SOLO buttons
Row 5: REC buttons
Row 6: PAN/SELECT buttons
Row 7: MUTE buttons
```

Each channel has 5 buttons in this grid:
- **Function Row 1:** Pad/Category selection
- **Function Row 2:** Alternative pad selection
- **SOLO:** Solo/mute channel
- **REC:** Record enable
- **PAN/SELECT:** Pan control or select

#### Top-Left Control Buttons
```
VIEW         [◀─ ▶─] (Navigation)
BANK         (Select bank)
GROUP        (Select group)
RECORD&TRKS  (Recording control)
WRITE        (Write function)
BURN DIRECT  (Burn/Save)
```

### Middle: Fader Section
- **8 Rotary/Motorized Faders** arranged horizontally
- Each fader has:
  - **Top connector:** Motor feedback input (for motorized movement)
  - **Bottom connector:** Touch sensor (capacitive touch detection)
  - **Slider range:** Full travel from bottom to top
- **Touch sensing:** Capacitive touch at base of each fader

### Bottom-Left: Left Control Buttons
```
AUTO ENBL    (Auto enable mode)
MODE         (Mode selection)
SUSPEND      (Suspend function)
CREATE       (Create new)
PLUG-IN      (Plug-in management)
COMPARE      (Compare modes)
WINDOW       (Window management)
TOOLS        (Tools menu)
ALL          (Select all)
ALL/FINE     (Fine adjustments)
DEFAULT      (Reset to default)
BYPASS       (Bypass function)
UNDO         (Undo last action)
SAVE         (Save configuration)
SHIFT        (Shift modifier)
```

### Bottom-Right: Right Control Buttons
```
PLAY         (Transport play)
TRANSPORT    (Transport control)
STOP         (Transport stop)
LOCATE       (Locate function)
F-FWD        (Fast forward)
MONITOR      (Monitor mode)
REWIND       (Rewind)
STATUS       (Status display)
NEXT         (Next item)
CONFIGURE    (Configuration)
LAST         (Last item)
UTILITY      (Utility functions)
ENTER        (Enter/confirm)
ESCAPE       (Escape/cancel)
```

---

## Electrical Connections

### Main Power
- **Connector:** USB Type-B (for power and MIDI data)
- **Voltage:** 5V DC (from USB)
- **Current:** Typical ~500mA (USB-compliant)

### MIDI Connectors (Optional Hardware MIDI)
- **5-pin DIN:** MIDI IN (receive from DAW)
- **5-pin DIN:** MIDI OUT (send to DAW)
- Note: USB MIDI is primary interface

### Internal Connections

#### Fader Motors (8×)
- **Connector:** 2-pin connector per fader motor
- **Voltage:** ±12V DC (for bidirectional motor control)
- **Purpose:** Motorized fader feedback (DAW-driven movement)

#### Touch Sensors (8×)
- **Connector:** 1 capacitive touch sense line per fader
- **Purpose:** Detect when user touches fader slider

#### Button Sense Matrix
- **Rows:** 8 (for button scanning)
- **Columns:** 8 (for multiplexed sensing)
- **Total:** 72 buttons on 64-line matrix

#### LED Drivers (72 LEDs)
- **Control:** GPIO P0 and P1 (8-bit parallel output)
- **Driver:** Likely NPN transistor arrays or dedicated LED driver IC
- **Brightness:** On/Off or PWM-dimmable (0x40-0x47 encoding suggests PWM)

#### LCD Display
- **Interface:** 8-bit parallel (D0-D7)
- **Control:** RS, RW, E pins via PORT 0xA0
- **Power:** +5V

---

## Microcontroller Pinout

### 8051-compatible MCU (40-pin DIP or PLCC)

**Key Pins:**

```
Port 0 (P0.0-P0.7):
  P0.0 - P0.7: LCD data bus or GPIO function

Port 1 (P1.0-P1.7):
  P1.0 - P1.7: LED control outputs (P0, P1 writes found in firmware)

Port 2 (P2.0-P2.7):
  P2.0 - P2.7: Address bus (high byte) or GPIO

Port 3 (P3.0-P3.7):
  P3.0: RXD (Serial RX - MIDI in)
  P3.1: TXD (Serial TX - MIDI out)
  P3.2: INT0 (External interrupt 0)
  P3.3: INT1 (External interrupt 1)
  P3.4: T0  (Timer 0 input)
  P3.5: T1  (Timer 1 input)
  P3.6: WR  (Write strobe)
  P3.7: RD  (Read strobe)

XTAL1, XTAL2:
  Crystal oscillator (11.0592 MHz typical)

RST:
  Reset line (pulled high via resistor)

ALE:
  Address Latch Enable (for external memory)

PSEN:
  Program Store Enable (ROM read)

EA:
  External Access (selects internal or external program memory)
```

---

## GPIO Port Mapping (Firmware-Based)

Based on firmware analysis:

### Port 0 (P0 - 8 bits)
- **P0 Output:** 55 × MOV P0, A instructions found
- **Purpose:** Likely LED bank 1 control (8 channels or regions)
- **Control:** Part of LED feedback system (CC 0x0C handler)

### Port 1 (P1 - 8 bits)
- **P1 Output:** 42 × MOV P1, A instructions found
- **Purpose:** Likely LED bank 2 control (additional LEDs, global controls)
- **Control:** Part of LED feedback system (CC 0x0C handler)

### Port 2 (P2 - 8 bits)
- **Purpose:** Likely fader scanning matrix rows or ADC channel selection
- **Used for:** Fader input scanning (0x27ac - fader scanning function)

### Port 3 (P3 - 8 bits)
- **P3.0 (RXD):** MIDI serial input (31250 baud)
- **P3.1 (TXD):** MIDI serial output
- **Other pins:** Timer inputs, interrupts, control signals

---

## Component Locations (from photo analysis)

### Top Section
- **LCD Display:** Center top, 40×2 character display
- **Rotary Encoder:** Right side, 7-segment display (menu selection)

### Middle Section
- **Button Grid:** 8 columns × 7 rows of buttons
- **Faders:** Center strip, 8 motorized faders

### Bottom Section
- **Left Panel:** 15 control buttons (mode, functions)
- **Right Panel:** 14 control buttons (transport, navigation)

---

## Power Distribution

```
USB 5V Input
    │
    ├─→ 5V Rail (logic, MCU, LCD)
    │
    ├─→ 12V Reg ──→ ±12V Rails (fader motors)
    │
    ├─→ 3.3V Reg ──→ 3.3V Rail (optional sensors)
    │
    └─→ Ground plane
```

---

## Summary

| Component | Count | Interface | Notes |
|-----------|-------|-----------|-------|
| **Buttons** | 72 | GPIO matrix 8×8 | Pad/function row + control |
| **Button LEDs** | 72 | GPIO P0, P1 (PWM?) | Feedback via CC 0x0C |
| **Faders** | 8 | Motorized + touch | Motor ±12V, touch sense |
| **Display** | 1 | LCD 40×2 HD44780 | Via PORT 0xA0 |
| **Rotary Encoder** | 1 | CC 0x48, 0x49 | Menu selection |
| **7-Segment Display** | 2 | GPIO + multiplexing | Menu number |
| **MIDI Connectors** | 2 | 5-pin DIN | Hardware MIDI (optional) |
| **USB** | 1 | USB Type-B | Power + MIDI data |

---

**Status:** ✅ Analyzed from photo  
**Last Updated:** 2026-12-09  
**Contributor:** @huupsel
