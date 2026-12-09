# LED Feedback System

**Firmware Location:** `firmware/original/motormix_v2.02.bin`  
**Handler Address:** 0x0C29  
**LED Feedback Channel:** MIDI CC 0x0C  
**Dispatcher:** 0x0147-0x0160

---

## Overview

The Motormix firmware handles LED feedback through a dedicated MIDI CC handler at address 0x0C29. The system is symmetric to the button input system (CC 0x0F), receiving LED control commands and driving GPIO ports P0 and P1 to illuminate button LEDs.

**Key Characteristics:**
- **Input:** MIDI CC 0x0C messages with LED state values
- **Output:** GPIO P0 (55 writes) and P1 (42 writes)
- **Bank Select Register:** 0xA0 (values: 0x89, 0x8E, 0x90)
- **Sub-handlers:** 0x0C5C (LED processing), 0x0C70 (GPIO output)

---

## MIDI Message Format

LED feedback is sent using **MIDI Control Change (CC) messages**:

```
Byte 0: 0xB0           (CC message, channel 0)
Byte 1: 0x0C           (Controller Number - LED Feedback)
Byte 2: [Button_ID]    (Button identifier, 0x00-0x0B)
Byte 3: 0x2C           (Status byte - constant)
Byte 4: [LED_State]    (LED state value)
```

---

## LED State Values

| State | Value Range | Example |
|-------|-------------|---------|
| **OFF** | 0x00-0x07 | 0x00 (button 0 off) |
| **ON** | 0x40-0x47 | 0x40 (button 0 on steady) |
| **BLINK** | 0x50-0x57 | 0x50 (button 0 blinking) |

**Formula:**
- OFF = Button Index (0x00-0x07)
- ON = 0x40 + Button Index
- BLINK = 0x50 + Button Index

---

## Channel Strip LEDs (Channels 1-8)

Each channel has 5 LEDs. Button IDs: 0x00-0x07 (one per channel)

| LED Type | OFF | ON | BLINK |
|----------|-----|----|----|
| **MUTE** | B0 0C (00-07) 2C 02 | B0 0C (00-07) 2C 42 | B0 0C (00-07) 2C 52 |
| **SOLO** | B0 0C (00-07) 2C 03 | B0 0C (00-07) 2C 43 | B0 0C (00-07) 2C 53 |
| **REC** | B0 0C (00-07) 2C 05 | B0 0C (00-07) 2C 45 | B0 0C (00-07) 2C 55 |
| **SELECT** | B0 0C (00-07) 2C 01 | B0 0C (00-07) 2C 41 | B0 0C (00-07) 2C 51 |
| **PAN** | B0 0C (00-07) 2C 04 | B0 0C (00-07) 2C 44 | B0 0C (00-07) 2C 54 |

---

## Left-Side LEDs (Button ID: 0x08)

| Button | OFF | ON | BLINK |
|--------|-----|----|----|
| SHIFT | B0 0C 08 2C 00 | B0 0C 08 2C 40 | B0 0C 08 2C 50 |
| UNDO | B0 0C 08 2C 01 | B0 0C 08 2C 41 | B0 0C 08 2C 51 |
| DEFAULT | B0 0C 08 2C 02 | B0 0C 08 2C 42 | B0 0C 08 2C 52 |
| ALL | B0 0C 08 2C 03 | B0 0C 08 2C 43 | B0 0C 08 2C 53 |
| WINDOW | B0 0C 08 2C 04 | B0 0C 08 2C 44 | B0 0C 08 2C 54 |
| PLUG IN | B0 0C 08 2C 05 | B0 0C 08 2C 45 | B0 0C 08 2C 55 |
| SUSPEND | B0 0C 08 2C 06 | B0 0C 08 2C 46 | B0 0C 08 2C 56 |
| AUTO | B0 0C 08 2C 07 | B0 0C 08 2C 47 | B0 0C 08 2C 57 |

---

## Right-Side LEDs (Button ID: 0x09)

| Button | OFF | ON | BLINK |
|--------|-----|----|----|
| ESCAPE | B0 0C 09 2C 00 | B0 0C 09 2C 40 | B0 0C 09 2C 50 |
| ENTER | B0 0C 09 2C 01 | B0 0C 09 2C 41 | B0 0C 09 2C 51 |
| LAST | B0 0C 09 2C 02 | B0 0C 09 2C 42 | B0 0C 09 2C 52 |
| NEXT | B0 0C 09 2C 03 | B0 0C 09 2C 43 | B0 0C 09 2C 53 |
| REWIND | B0 0C 09 2C 04 | B0 0C 09 2C 44 | B0 0C 09 2C 54 |
| F-FWD | B0 0C 09 2C 05 | B0 0C 09 2C 45 | B0 0C 09 2C 55 |
| STOP | B0 0C 09 2C 06 | B0 0C 09 2C 46 | B0 0C 09 2C 56 |
| PLAY | B0 0C 09 2C 07 | B0 0C 09 2C 47 | B0 0C 09 2C 57 |

---

## Global-Left LEDs (Button ID: 0x0A)

| Button | OFF | ON | BLINK |
|--------|-----|----|----|
| BANK | B0 0C 0A 2C 00 | B0 0C 0A 2C 40 | B0 0C 0A 2C 50 |
| GROUP | B0 0C 0A 2C 01 | B0 0C 0A 2C 41 | B0 0C 0A 2C 51 |
| REC/RDY | B0 0C 0A 2C 02 | B0 0C 0A 2C 42 | B0 0C 0A 2C 52 |
| FUNCTA | B0 0C 0A 2C 03 | B0 0C 0A 2C 43 | B0 0C 0A 2C 53 |
| WRITE | B0 0C 0A 2C 04 | B0 0C 0A 2C 44 | B0 0C 0A 2C 54 |
| FUNCTB | B0 0C 0A 2C 05 | B0 0C 0A 2C 45 | B0 0C 0A 2C 55 |
| OTHER | B0 0C 0A 2C 06 | B0 0C 0A 2C 46 | B0 0C 0A 2C 56 |
| FUNCTC | B0 0C 0A 2C 07 | B0 0C 0A 2C 47 | B0 0C 0A 2C 57 |

---

## Global-Right LEDs (Button ID: 0x0B)

| Button | OFF | ON | BLINK |
|--------|-----|----|----|
| FX-BYPASS | B0 0C 0B 2C 00 | B0 0C 0B 2C 40 | B0 0C 0B 2C 50 |
| EFF1 | B0 0C 0B 2C 01 | B0 0C 0B 2C 41 | B0 0C 0B 2C 51 |
| SEND MUTE | B0 0C 0B 2C 02 | B0 0C 0B 2C 42 | B0 0C 0B 2C 52 |
| EFF2 | B0 0C 0B 2C 03 | B0 0C 0B 2C 43 | B0 0C 0B 2C 53 |
| PRE/POST | B0 0C 0B 2C 04 | B0 0C 0B 2C 44 | B0 0C 0B 2C 54 |
| EFF3 | B0 0C 0B 2C 05 | B0 0C 0B 2C 45 | B0 0C 0B 2C 55 |
| SELECT | B0 0C 0B 2C 06 | B0 0C 0B 2C 46 | B0 0C 0B 2C 56 |
| EFF4 | B0 0C 0B 2C 07 | B0 0C 0B 2C 47 | B0 0C 0B 2C 57 |

---

## Firmware Architecture

### Handler Entry Point (0x0C29)

```
0x0C29  MOV 0x5E, 0x57       Copy LED status
0x0C2C  MOV 0x5F, 0x4A       Copy LED data
0x0C2F  LCALL 0x0C5C         Process LED ID
0x0C32  MOV 0x1D, #0x00      Clear control flag
0x0C35  CLR 0xD3             Clear LED mode
0x0C37  SETB 0xD4            Set LED mode
0x0C41  MOV 0xA0, #0x89      Select LED bank
0x0C4C  LCALL 0x0C70         Output to GPIO
0x0C5B  RET
```

### Key Registers

| Register | Purpose |
|----------|---------|
| 0x57 | LED status source |
| 0x4A | LED data source |
| 0x5C | LED feedback value 1 |
| 0x5D | LED feedback value 2 |
| 0xA0 | Bank select (0x89, 0x8E, 0x90) |
| 0xAF | Interrupt enable flag |

### Sub-handlers

| Address | Function |
|---------|----------|
| 0x0C5C | LED ID and state processing |
| 0x0C70 | GPIO port output (P0/P1) |

---

## Symmetric Design with Button Handler

The LED feedback system mirrors the button input system (CC 0x0F):

| Component | Buttons (CC 0x0F) | LEDs (CC 0x0C) |
|-----------|-------------------|----------------|
| Handler | 0x1426 | 0x0C29 |
| Dispatcher Position | 0x0147 | 0x014A |
| Input Source | GPIO P0/P1 | MIDI CC |
| Output Destination | UART TX | GPIO P0/P1 |
| Status Registers | 0x53 | 0x57/0x4A |

---

## Related Documentation

- **BUTTONS.md** - Button input system and complete mapping
- **FIRMWARE_ANALYSIS_MASTER.md** - Firmware component index
- **PORT_READER_1_0x1551.md** - GPIO input handling

---

**Status:** ✅ Analyzed and verified  
**Last Updated:** 2026-12-09
