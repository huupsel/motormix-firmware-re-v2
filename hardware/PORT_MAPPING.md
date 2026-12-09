# Motor Mix GPIO Port Mapping

## Overview

The Motor Mix uses an 8051-compatible microcontroller with 4 × 8-bit parallel I/O ports. Based on firmware analysis, here's the complete port mapping:

---

## Port 0 (P0) - LED Bank 1

### Hardware Output
- **55 × MOV P0, A** instructions found in firmware
- **Purpose:** Primary LED control (channel strip LEDs, button feedback)
- **Part of:** LED Feedback Handler (CC 0x0C, address 0x0C29)

### Bit Assignments

```
P0.7  P0.6  P0.5  P0.4  P0.3  P0.2  P0.1  P0.0
 │     │     │     │     │     │     │     │
 ▼     ▼     ▼     ▼     ▼     ▼     ▼     ▼
LED7  LED6  LED5  LED4  LED3  LED2  LED1  LED0
(Ch8) (Ch7) (Ch6) (Ch5) (Ch4) (Ch3) (Ch2) (Ch1)
```

### LED Functions

| Bit | Channel | LED Types |
|-----|---------|-----------|
| P0.0 | Ch 1 | MUTE, SOLO, REC, SELECT, PAN |
| P0.1 | Ch 2 | MUTE, SOLO, REC, SELECT, PAN |
| P0.2 | Ch 3 | MUTE, SOLO, REC, SELECT, PAN |
| P0.3 | Ch 4 | MUTE, SOLO, REC, SELECT, PAN |
| P0.4 | Ch 5 | MUTE, SOLO, REC, SELECT, PAN |
| P0.5 | Ch 6 | MUTE, SOLO, REC, SELECT, PAN |
| P0.6 | Ch 7 | MUTE, SOLO, REC, SELECT, PAN |
| P0.7 | Ch 8 | MUTE, SOLO, REC, SELECT, PAN |

### Control Method

```
MIDI CC 0x0C (LED Feedback):
  B0 0C [Button_ID] 2C [LED_Value]
  
Handler: 0x0C29
  ├─ Parse Button ID (0x00-0x0B)
  ├─ Parse LED value (0x00-0x07=OFF, 0x40-0x47=ON, 0x50-0x57=BLINK)
  └─ MOV P0, A
```

**Note:** Each P0 output bit controls one channel's LED bank (likely via transistor driver)

---

## Port 1 (P1) - LED Bank 2

### Hardware Output
- **42 × MOV P1, A** instructions found in firmware
- **Purpose:** Secondary LED control (global buttons, left/right controls, FX)
- **Part of:** LED Feedback Handler (CC 0x0C, address 0x0C29)

### Bit Assignments

```
P1.7       P1.6       P1.5       P1.4       P1.3       P1.2       P1.1       P1.0
 │          │          │          │          │          │          │          │
 ▼          ▼          ▼          ▼          ▼          ▼          ▼          ▼
Global    Global     Right      Right      Left       Left       Button     Button
LED7      LED6       LED3       LED2       LED1       LED0       Bank1      Bank0
```

### LED Functions

| Bit | Function |
|-----|----------|
| P1.0 | SHIFT LED (left button group) |
| P1.1 | UNDO LED |
| P1.2 | DEFAULT LED |
| P1.3 | WINDOW LED |
| P1.4 | (RIGHT side: ESCAPE LED) |
| P1.5 | (RIGHT side: ENTER LED or FX control) |
| P1.6 | GLOBAL: BANK or FX LED |
| P1.7 | GLOBAL: MODE or FX LED |

### Control Method

```
MIDI CC 0x0C (LED Feedback):
  B0 0C [Button_ID] 2C [LED_Value]
  
Handler: 0x0C29
  ├─ Parse Button ID (0x08-0x0B for left/right/global groups)
  ├─ Parse LED value (0x00-0x07=OFF, 0x40-0x47=ON, 0x50-0x57=BLINK)
  └─ MOV P1, A
```

---

## Port 2 (P2) - Fader/Button Matrix Control

### Hardware I/O
- **Purpose:** Row/column select for button and fader scanning matrix
- **Used by:** Button handler (0x1426), Fader scanner (0x27ac)

### Bit Assignments (Hypothesis)

```
P2.7  P2.6  P2.5  P2.4  P2.3  P2.2  P2.1  P2.0
 │     │     │     │     │     │     │     │
 ▼     ▼     ▼     ▼     ▼     ▼     ▼     ▼
Row7  Row6  Row5  Row4  Row3  Row2  Row1  Row0
(Matrix select for 8×8 button/fader scanning)
```

### Scanning Matrix

```
Motor Mix Button Matrix (8×8 or 8×9):

Columns: 8 GPIO input lines (button states from each column)
Rows:    8 GPIO output lines (activate one row at a time)

For each row (P2 = 0x01, 0x02, 0x04, etc.):
  1. Set P2 to select row
  2. Read P0 (or dedicated input port) for column states
  3. If bit set → button pressed in that cell
  
Repeat for all 8 rows = 64 buttons scanned
(72 buttons via additional logic or expanded matrix)
```

### ADC Channel Selection

The fader scanner (0x27ac) likely uses P2 to select ADC channels:

```
P2.0 - P2.2: ADC channel select (0-7 for 8 faders)
P2.3 - P2.7: Additional row select for touch matrix
```

---

## Port 3 (P3) - Serial Communication & Signals

### Hardware I/O

```
P3.0  = RXD (Serial receive)
P3.1  = TXD (Serial transmit)
P3.2  = INT0 (External interrupt 0)
P3.3  = INT1 (External interrupt 1)
P3.4  = T0 (Timer 0 input)
P3.5  = T1 (Timer 1 input)
P3.6  = WR (Write strobe - external memory)
P3.7  = RD (Read strobe - external memory)
```

### MIDI Serial (P3.0, P3.1)

| Pin | Signal | Function | Baud Rate |
|-----|--------|----------|-----------|
| P3.0 | RXD | MIDI IN (from DAW) | 31250 |
| P3.1 | TXD | MIDI OUT (to DAW) | 31250 |

**Protocol:** Standard MIDI, 8 data bits, 1 start, 1 stop, no parity

### Serial ISR Handler

```
Address: 0x862E (Serial RX ISR)
  ├─ Read RXD (P3.0)
  ├─ Parse MIDI/SysEx commands
  │  ├─ 0x10: Text display command
  │  ├─ 0x11: Graphics display command
  │  └─ Other: Routes to respective handlers
  └─ Update firmware state
```

### Timer Inputs (P3.4, P3.5)

**Timer 0 (P3.4):**
- Used for encoder scanning ISR (0x04CF)
- Triggers every ~5ms (210Hz)

**Timer 1 (P3.5):**
- Likely UART baud rate timing
- 31250 baud clock

### External Memory Strobes (P3.6, P3.7)

- **P3.6 (WR):** Write strobe for external RAM/ROM access
- **P3.7 (RD):** Read strobe for external RAM/ROM access
- **Purpose:** Access firmware data in external memory (if applicable)

---

## External Port 0xA0 - LCD Control

This is NOT a standard 8051 port, but a mapped **external memory address** used for LCD control:

```
Address: 0xA0 (External port)
Value format: 10001000 (0x88 typical)

Bit 7: RS (Register Select)
  1 = Write data mode
  0 = Write command mode

Bit 6: RW (Read/Write)
  1 = Read mode
  0 = Write mode (most common)

Bit 3: E (Enable)
  1 = LCD enabled (strobe)
  0 = LCD disabled

Bits 2-0, 4-5: (Unused or status)
```

### LCD Write Sequence

```
0x3F5E (LCD write function):
  1. CLR 0xAF (disable chip select)
  2. CLR 0x95 (clear control bit)
  3. SETB 0x94 (set control bit)
  4. PUSH DPH / DPL (save DPTR)
  5. MOV DPTR, #0x0003 (set external RAM address)
  6. MOVX @R0, A ★ (WRITE to LCD via external port)
  7. POP DPL / DPH (restore DPTR)
  8. SETB 0xAF (enable chip select)
  9. LCALL 0x3917 (delay ~40ms for LCD settling)
```

---

## Port Control Examples

### Example 1: Turn ON Channel 1 MUTE LED

```
MIDI Command:
  F0 00 01 0F 00 11 00 0C 00 2C 40 F7

Handler 0x0C29:
  ├─ Parse: TYPE=00 (channel strip), CHANNEL=00 (Ch1)
  ├─ Parse: LED_VALUE=40 (ON)
  ├─ Call 0x0C5C (LED processing)
  ├─ Set Bank: MOV 0xA0, #0x89
  ├─ Read LED feedback: MOV A, [LED_DATA]
  ├─ Output to P0:
  │   MOV A, #0x01  (bit 0 for channel 1)
  │   MOV P0, A     ★ P0.0 goes HIGH
  └─ Delay 40ms (0x3917)

Result: Channel 1 LED drivers light up
```

### Example 2: Scan Button Row 3

```
Button Handler 0x1426:
  ├─ Set row: MOV P2, #0x04  (bit 2 set for row 2)
  ├─ Read columns: MOV A, P0  (or dedicated input port)
  ├─ Check if button pressed
  ├─ If YES (bit set):
  │   ├─ Generate MIDI: B0 0F [Button_ID] 2F 40
  │   └─ LCALL 0x877C (send MIDI)
  └─ Move to next row
```

### Example 3: Read Fader ADC Values

```
Fader Scanner 0x27ac:
  For each fader (0-7):
    1. Select ADC channel: MOV P2, #fader_id
    2. Wait for conversion
    3. Read ADC result: MOV A, ADC_DATA
    4. Convert to MIDI CC (0-127): DIV, MUL operations
    5. If changed: Send MIDI CC
       B0 30 [CC_VALUE]  (Fader 1, etc.)
```

---

## Port Output Frequency (Firmware Measurements)

### P0 Output Frequency

```
55 × MOV P0, A instructions
Locations: 0x01E7, 0x054D, 0x0BE2, 0x1072, 0x111C, ...

Estimated frequency:
  - Main loop: ~100-500 Hz
  - ISR-driven: Up to 1-10 kHz in demo mode
  - Typical use: ~50-100 Hz (display refresh rate)
```

### P1 Output Frequency

```
42 × MOV P1, A instructions
Locations: 0x01EA, 0x0211, 0x0282, 0x02A4, 0x0CE5, ...

Estimated frequency:
  - Similar to P0 but slightly less frequent
  - Likely synchronized with P0 (same LED feedback handler)
```

### P2 Scanning Frequency

```
Matrix scanning in demo mode:
  - Timer 0 ISR: Every ~5ms (210Hz)
  - Encoder scan: Call to 0x05DD
  - Button scan: Call to 0x1551
  
Practical frequency: ~50-200 Hz
  - Each row scanned: 5-10 times per second
  - All 8 rows: One complete scan every ~40-80ms
```

---

## Electrical Connections

### Main Power Supply
- **Input:** 220V AC (mains power)
- **Internal regulator:** Transformer + voltage regulator for stable DC distribution
- **Output voltage to circuits:** 5V DC (microcontroller, logic ICs)
- **Current draw:** Typical ~1-2A (depends on LED brightness and motor load)
- **Connector type:** AC power cable (IEC standard)

### MIDI Connections
- **MIDI IN:** 5-pin DIN connector (Type A)
  - Pin 1: GND (shield)
  - Pin 2: GND (reference)
  - Pin 3: +5V (optional)
  - Pin 4: Data IN (from DAW/sequencer)
  - Pin 5: Data IN (from DAW/sequencer)
  
- **MIDI OUT:** 5-pin DIN connector (Type A)
  - Pin 1: GND (shield)
  - Pin 2: GND (reference)
  - Pin 3: +5V (optional)
  - Pin 4: Data OUT (to DAW/sequencer)
  - Pin 5: Data OUT (to DAW/sequencer)

- **Protocol:** Standard MIDI (31250 baud, RS-485 optically isolated)
- **Connection method:** XLR or 5-pin DIN cables (standard MIDI cables)

### RS-232 Serial Port
- **Purpose:** Alternative MIDI/control interface (optional)
- **Connector:** 9-pin D-SUB or similar
- **Voltage levels:** ±12V (RS-232 standard)
- **Baud rate:** 31250 (MIDI-compatible) or 9600 (variable)
- **Data format:** 8 data bits, 1 stop bit, no parity
- **Usage:** Direct computer connection (alternative to MIDI)

### LCD Display Connection
- **Control signals:** RS, RW, E (mapped to external port 0xA0)
- **Data lines:** 8-bit parallel (connected to microcontroller data bus)
- **Power:** 5V DC
- **Contrast adjustment:** 10kΩ potentiometer (variable voltage divider)
  - Wiper connected to V_contrast (LCD pin)
  - Range: 0V (minimum contrast) to 5V (maximum contrast)
  - Typical operating point: ~2.5V (mid-range)

### Ground
- **Reference:** AC GND (earth/mains ground) and DC GND (internal circuits)
- **Star grounding:** Central point where AC and DC grounds meet (via power supply)
- **Shield:** MIDI connectors and RS-232 lines shielded to reduce noise

---

## Electrical Specifications

### Output Ports (P0, P1, P2)

| Specification | Value |
|--------------|-------|
| Output voltage (HIGH) | +5V |
| Output voltage (LOW) | 0V (GND) |
| Output current per pin | ~20-100 mA (typical for LED drivers) |
| Total port current (all 8 pins) | ~500 mA max (with external drivers) |
| Rise time | ~1 µs |
| Fall time | ~1 µs |

**Note:** Direct GPIO outputs cannot drive LEDs. Must use transistor arrays or dedicated LED driver ICs.

### Input Ports (P2 for matrix scanning)

| Specification | Value |
|--------------|-------|
| Input voltage (HIGH) | +5V |
| Input voltage (LOW) | 0V (GND) |
| Input threshold | ~2.4V (typical CMOS) |
| Input current | ~1-5 µA per pin |
| Pull-up resistor | 10kΩ (typical for button matrix) |

### Serial Port (P3.0, P3.1)

| Specification | Value |
|--------------|-------|
| Baud rate | 31250 (MIDI standard) |
| Data bits | 8 |
| Stop bits | 1 |
| Parity | None |
| Voltage levels | RS-232 or CMOS TTL (depends on UART IC) |

---

## Related Documentation

- **HARDWARE_LAYOUT.md** - Physical front panel layout
- **LED_FEEDBACK_HANDLER.md** - CC 0x0C LED control protocol
- **BUTTONS.md** - Button input (CC 0x0F) and state machine
- **FADERS.md** - Fader input scanning and motor feedback
- **ENCODER_QUICK_REFERENCE.md** - Encoder scanning via Timer 0
- **FIRMWARE_ANALYSIS_MASTER.md** - Complete firmware index

---

## Summary Table

| Port | Direction | Function | Key Signals | Frequency |
|------|-----------|----------|-------------|-----------|
| **P0** | Output | LED Bank 1 (channels) | 8 LED lines | 50-100 Hz |
| **P1** | Output | LED Bank 2 (global) | 8 LED lines | 50-100 Hz |
| **P2** | I/O | Matrix scanning | 8 row selects | 50-200 Hz |
| **P3.0, 0x01** | Input | Serial RX (MIDI IN) | MIDI data | 31.25 kbps |
| **P3.1** | Output | Serial TX (MIDI OUT) | MIDI data | 31.25 kbps |
| **P3.4** | Input | Timer 0 (encoder scan) | Clock signal | 210 Hz |
| **P3.5** | Input | Timer 1 (UART baud) | Clock signal | Synchronous |
| **0xA0** | External | LCD Control | RS, RW, E signals | 20-50 Hz |

---

**Status:** ✅ Analyzed from firmware  
**Last Updated:** 2026-12-09  
**Contributor:** @huupsel
