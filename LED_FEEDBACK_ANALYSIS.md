# LED Feedback Control System - Firmware Analysis

## Overview

The Motormix firmware implements LED feedback using MIDI Control Change (CC) messages on channel 0, CC #0x0C (LED control).

**Key Architecture:**
- Input: CC 0x0F (Button presses) → Button IDs 0x00-0x0B
- Output: CC 0x0C (LED feedback) → Same Button IDs, Status 0x2C

---

## LED Feedback Value Encoding

| State | Value Formula | Range |
|-------|---------------|-------|
| **OFF** | Button Index | 0x00-0x07 |
| **ON** | 0x40 + Button Index | 0x40-0x47 |
| **BLINK** | 0x50 + Button Index | 0x50-0x57 |

**Example (Button Index 0x01 = SOLO):**
- OFF: `B0 0C 01 2C 01` (CC 0x0C, Button ID 0x01, Value 0x01)
- ON: `B0 0C 01 2C 41` (CC 0x0C, Button ID 0x01, Value 0x41)
- BLINK: `B0 0C 01 2C 51` (CC 0x0C, Button ID 0x01, Value 0x51)

---

## Firmware Implementation

### MIDI Transmission Pipeline

```
┌─────────────────────────────────────┐
│  Button Press/Release Events        │
│  (From Port/Interrupt Handler)      │
└────────────┬────────────────────────┘
             │
             ├─→ Build CC 0x0F message (button input)
             └─→ Build CC 0x0C message (LED feedback)
                     │
                     ▼
        ┌──────────────────────────────┐
        │ 0x877C - CC Dispatcher       │
        │ (Central MIDI Handler)       │
        └────────┬─────────────────────┘
                 │
     ┌───────────┴───────────┐
     │                       │
     ▼                       ▼
┌──────────────┐      ┌──────────────┐
│ 0x8783       │      │ 0x87D9       │
│ CC Status    │      │ CC Data      │
│ (0xB0 byte)  │      │ (CC# & Val)  │
└────┬─────────┘      └────┬─────────┘
     │                     │
     └──────────┬──────────┘
                │
                ▼
      ┌────────────────────────┐
      │ 0x2D09 - UART Transmit │
      │ MOVX @DPTR, A          │
      │ (Write to serial port)  │
      └────────────────────────┘
                │
                ▼
      ┌────────────────────────┐
      │ MIDI Output            │
      │ (USB/Serial)           │
      └────────────────────────┘
```

### Function Details

#### 0x877C - CC Dispatcher (Central Hub)
```asm
0x0877C: LCALL 0x8783      ; Call CC status transmit (send 0xB0)
0x0877F: LCALL 0x87D9      ; Call CC data transmit (send CC# and value)
0x08782: RET                ; Return to caller
```

**Purpose:** Central dispatcher for all MIDI CC messages
- Called from 75+ locations throughout firmware
- Handles both button input and LED feedback
- Uses pre-loaded data in A register (CC status byte 0xB0)

**Called by:** Button handlers, LED control functions, fader scanners

---

#### 0x8783 - CC Status Transmit
```asm
0x08783: PUSH 0xD0         ; Save registers
0x08785: ...               ; Bit operations (SFR setup)
0x08787: PUSH 0xE0         ; Save PSW
0x08789: ...               ; Bit set/clear operations
0x0878F: JB 0x08, 0x0879E  ; Conditional jump
0x08792: MOV A, 0xC0       ; Load status flag
0x08794: ...               ; AND with 0x54
0x08796: JZ 0x0879B        ; Jump if zero
0x0879C: PUSH 0x02         ; Push stack frame
0x0879E: ...               ; Function call setup
0x087A1: POP 0xE0          ; Restore PSW
0x087A3: POP 0xD0          ; Restore registers
0x08782: RET                ; Return
```

**Purpose:** Transmit MIDI CC status byte (0xB0) via UART
- Saves all registers to stack for safe operation
- Tests hardware status bits
- Writes to external memory (UART interface)
- Restores all state before returning

**Key Registers:** 
- A (Accumulator - CC status byte 0xB0)
- PSW (Program Status Word - control flags)
- 0xC0 (Interrupt/status flag register)

---

#### 0x87D9 - CC Data Transmit
```asm
0x087D9: ...  0x30         ; Bit manipulation
0x087DA: ...  0x37         ; Bit operations
0x087DB: ...  0x01         ; Flag setting
0x087DC: RET                ; Return
```

**Purpose:** Transmit MIDI CC number and value via UART
- Operates on pre-prepared data
- Sends CC number (0x0F or 0x0C)
- Sends data value (button state or LED state)

---

#### 0x2D09 - UART Transmit Core
```asm
0x02D09: PUSH 0xD0         ; Save registers
0x02D0B: PUSH 0x08         ; Save working register
0x02D0D: ...               ; Bit operation
0x02D0E: SETB C             ; Set carry flag
0x02D0F: ...               ; Register setup
0x02D10: ...               ; Register setup
0x02D12: MOVX @DPTR, A    ; ⭐ WRITE TO UART!
0x02D13: ...               ; Post-transmit handling
0x02D14: ...               ; Status clear
0x02D15: MOV P3, #0x8D    ; Set Port 3 (control signals)
0x02D18: ...               ; Signal handshaking
0x02D1B: POP 0x08         ; Restore registers
0x02D1D: POP 0xD0         ; Restore registers
0x02D1F: RET                ; Return
```

**Critical Discovery:**
- **0x2D12:** `MOVX @DPTR, A` - **THE UART TRANSMIT INSTRUCTION!**
- Writes byte in A register to external address pointed by DPTR
- DPTR likely points to UART transmit buffer (around 0x99)
- **Port 3 (0x15):** Set to 0x8D for control signals and handshaking

**Called by:** 88 locations throughout firmware

---

## LED Control Functions (Demo Mode)

These functions run during demo/factory test mode and show patterns:

| Address | Purpose | Demo Use |
|---------|---------|----------|
| **0x7626** | LED/Button control routine | Main demo LEDs |
| **0xbadc** | All LEDs ON | Lighting sequence |
| **0x3bb6** | LED sequence/rainbow pattern | Visual effect |
| **0xb7c9** | LED/Button shutdown | Reset state |

**Note:** These are DEMO functions. Normal operation uses the CC dispatcher (0x877C).

---

## Normal Operation Flow

### Button Press → LED Feedback Sequence

```
1. Button pressed (port interrupt or scanning)
   │
2. Button state read from port register
   │
3. Build CC 0x0F message (button input)
   ├─ Status: 0xB0
   ├─ CC: 0x0F
   ├─ Button ID: 0x00-0x0B
   ├─ Data1: 0x2F
   └─ Data2: 0x40 (pressed) or 0x00 (released)
   │
4. Call 0x877C (CC Dispatcher)
   ├─ LCALL 0x8783 (send 0xB0)
   └─ LCALL 0x87D9 (send CC# 0x0F and button value)
   │
5. ⬅️ Optionally, build CC 0x0C message (LED feedback)
   ├─ Status: 0xB0
   ├─ CC: 0x0C
   ├─ Button ID: 0x00-0x0B (same as input!)
   ├─ Data1: 0x2C
   └─ Data2: 0x40 (ON), 0x50 (BLINK), or 0x00+ index (OFF)
   │
6. Call 0x877C again (send LED feedback)
   │
7. ⬅️ DAW Software receives CC 0x0F, processes, and sends CC 0x0C back
   │
8. Firmware receives CC 0x0C on UART
   │
9. LED driver updates button LED state
```

---

## LED Feedback Timing

**Expected Behavior:**
- Button press → CC 0x0F sent immediately
- DAW software processes button press
- DAW software sends CC 0x0C LED feedback (variable latency)
- Firmware receives and updates LED state

**Latency Sources:**
1. UART transmission delay (115200 baud ~= 87 µs per byte)
2. DAW software processing time (1-100ms typical)
3. UART reception and LED update (~few ms)

---

## To Modify

### 1. Enable Local LED Feedback (Without DAW)
Modify the button handler to immediately send CC 0x0C when button is pressed, before waiting for DAW response.

### 2. Add LED Blinking
Implement a timer-driven routine that toggles between 0x40 (ON) and 0x00+index (OFF) values periodically.

### 3. Custom LED Patterns
Modify 0x7626, 0xbadc, 0x3bb6, 0xb7c9 to create custom LED animations.

### 4. Firmware Upload via Button Combo
Hook into factory test sequence (0x04CF) to detect special button combination and trigger bootloader.

---

## Related Addresses

| Address | Function | Purpose |
|---------|----------|---------|
| 0x877C | CC Dispatcher | Main MIDI handler |
| 0x8783 | CC Status Transmit | Send 0xB0 |
| 0x87D9 | CC Data Transmit | Send CC# and value |
| 0x2D09 | UART Transmit | Write to serial port |
| 0x04CF | Button Interrupt | Factory test trigger |
| 0x055D | Combo Validation | Multi-button detection |
| 0x7626 | LED Control (Demo) | LED patterns |
| 0xbadc | All LEDs ON | Full brightness |
| 0x3bb6 | LED Rainbow | Animation demo |
| 0xb7c9 | LED Shutdown | Turn off |

