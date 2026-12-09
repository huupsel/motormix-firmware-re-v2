# Motor Mix Firmware Handlers - Complete Analysis

**Last Updated:** 2026-12-09  
**Status:** ✅ All handlers documented  
**Source:** Consolidated from PHASE analysis docs + firmware disassembly

---

## Overview

The Motor Mix firmware uses a **multi-stage event-driven architecture** where different input devices (buttons, faders, encoders) trigger dedicated handlers in a specific sequence during each main loop iteration.

```
┌─────────────────────────────────────────────────────────┐
│          MAIN LOOP (0x011A)                             │
│  ┌────────────────────────────────────────────────────┐ │
│  │ 1. LCALL 0x0F5E        Main Handler (highest)      │ │
│  │    └─→ Scan all inputs & set event flags           │ │
│  │                                                     │ │
│  │ 2. Test bit 0x1E (button event flag)               │ │
│  │    └─→ LCALL 0x1426    Button Handler #1           │ │
│  │    └─→ LCALL 0x0C29    Button Handler #2 (LEDs)    │ │
│  │    └─→ LCALL 0x01A8    Button Handler #3 (Tx)      │ │
│  │    └─→ LCALL 0x0A2B    Button Handler #4 (aux)     │ │
│  │    └─→ LCALL 0x032B    Button Handler #5 (SM)      │ │
│  │                                                     │ │
│  │ 3. Test bit 0x36 (fader/motor event flag)          │ │
│  │    └─→ LCALL 0x3DCF or 0x3D94  Fader/Motor         │ │
│  │                                                     │ │
│  │ 4. Test bit 0x53 (display/update flag)             │ │
│  │    └─→ LCALL 0x8997    Display Handler             │ │
│  │                                                     │ │
│  │ 5. Additional handlers (LCD, MIDI, etc.)           │ │
│  └────────────────────────────────────────────────────┘ │
│          [LOOP BACK TO 0x011A]                          │
└─────────────────────────────────────────────────────────┘
```

---

## Handler Architecture

### Entry Points

| Address | Type | Priority | Purpose | Called From |
|---------|------|----------|---------|-------------|
| **0x0F5E** | Input Scanner | 1 (Highest) | Scan all inputs, set flags | Main loop every iteration |
| **0x1426** | Button Event | 2 | Read button state from port | Main loop (flag 0x1E) |
| **0x0C29** | LED/LED FB | 3 | Process LEDs, generate feedback | After Button Handler #1 |
| **0x01A8** | MIDI Tx | 4 | Transmit MIDI CC messages | After Button Handler #2 |
| **0x0A2B** | Button Aux | 5 | Secondary button processing | After Button Handler #3 |
| **0x032B** | Button State | 6 | Update state machine | After Button Handler #4 |
| **0x3DCF** | Motor Control | 7 | Fader motor feedback (flag) | Main loop (flag 0x36) |
| **0x3D94** | Fader Read | 7 | Fader ADC reading | Main loop (flag 0x36) |
| **0x8997** | Display | 8 | LCD/display updates | Main loop (flag 0x53) |

---

## 1. Main Input Scanner (0x0F5E)

**Called:** Every main loop iteration  
**Priority:** Highest (runs continuously)  
**Purpose:** Scan all input devices and set event flags

### Responsibilities

```
0x0F5E (Main Handler):
  │
  ├─→ Read button ports (P0, P1, P2)
  ├─→ Read encoder inputs (Timer 0 ISR trigger)
  ├─→ Read fader ADC channels (0-7)
  ├─→ Compare to previous state
  │   │
  │   ├─→ If button changed:    SET flag 0x1E
  │   ├─→ If fader changed:     SET flag 0x36
  │   ├─→ If display needed:    SET flag 0x53
  │   └─→ If MIDI needed:       SET appropriate flags
  │
  └─→ Return to main loop
```

### Input Scan Order

1. **Button matrix scanning** (via P2 row select)
   - 8 rows × 8+ columns = 64+ buttons total
   - Debounce logic (requires N consecutive reads)

2. **Encoder scanning** (via Timer 0 ISR at ~210Hz)
   - 2 encoders × 2 directions = 4 possible events
   - Rotation detection + push button

3. **Fader ADC scanning** (multiplexed)
   - 8 faders × 1 ADC channel each
   - Sequential read with low-pass filtering

### Output Flags Set

| Flag | Address | Purpose | Next Handler |
|------|---------|---------|--------------|
| 0x1E | RAM | Button event detected | Button Handler #1 (0x1426) |
| 0x36 | RAM | Fader/Motor event | Fader/Motor Handler (0x3DCF) |
| 0x53 | RAM | Display update needed | Display Handler (0x8997) |
| 0x4F | RAM | Conditional handler flag | Function 0x0274 |
| 0x3C | RAM | Conditional handler flag | Function 0xBC26 |
| 0x23 | RAM | Conditional handler flag | Function 0x0610 |

---

## 2. Button Handler Chain

### Stage 1: Button Event Detection (0x1426)

**Called:** When flag 0x1E is set  
**Purpose:** Identify which button changed and generate MIDI CC 0x0F

```asm
0x1426 (Button Handler #1):
  │
  ├─→ Read P0 current state
  ├─→ Compare with RAM buffer (previous state)
  ├─→ For each changed bit:
  │   │
  │   ├─→ Map bit position to Button ID (0x00-0x0B)
  │   ├─→ Determine PRESS or RELEASE
  │   ├─→ Build MIDI message:
  │   │     B0 0F [Button_ID] 2F [Value]
  │   │     (Channel 0, CC 15, Button ID, 0x2F separator, Value)
  │   │
  │   └─→ Call MIDI dispatcher (0x877C)
  │
  └─→ Update RAM buffer with new state
```

### Button ID Mapping

```
P0 Bit  │ Button ID │ Description
────────┼───────────┼─────────────────────
  0     │   0x00    │ SHIFT (global)
  1     │   0x01    │ UNDO (left panel)
  2     │   0x02    │ DEFAULT (left panel)
  3     │   0x03    │ WINDOW (left panel)
  4     │   0x04    │ (RIGHT panel)
  5     │   0x05    │ (RIGHT panel)
  6     │   0x06    │ ESCAPE/MODE (right)
  7     │   0x07    │ ENTER/OK (right)
```

**Value encoding:**
- **0x00**: Button released (finger up)
- **0x40**: Button pressed (finger down)
- **0x7F**: Button held (sustained press)

### Stage 2: LED Feedback (0x0C29)

**Called:** Always after Button Handler #1  
**Purpose:** Process LED feedback based on button state

```asm
0x0C29 (Button Handler #2 - LED Feedback):
  │
  ├─→ For each button press/release:
  │   │
  │   ├─→ Load LED state from lookup table
  │   ├─→ Determine which LED(s) to illuminate
  │   ├─→ Generate LED feedback MIDI:
  │   │     B0 0C [LED_Bank] 2C [LED_Value]
  │   │     (Channel 0, CC 12, Bank ID, 0x2C sep, Value)
  │   │
  │   ├─→ Set output bits:
  │   │     MOV P0, A  (LED Bank 1 for channel strip)
  │   │     MOV P1, A  (LED Bank 2 for global buttons)
  │   │
  │   └─→ Store LED state in RAM
  │
  └─→ Call display update (LCD needs LED column display)
```

### Stage 3: MIDI Transmission (0x01A8)

**Called:** After LED feedback  
**Purpose:** Transmit pending MIDI CC messages to output

```asm
0x01A8 (Button Handler #3 - MIDI Tx):
  │
  ├─→ For each pending MIDI message in queue:
  │   │
  │   ├─→ Build complete MIDI packet:
  │   │     Status: B0 (CC, Channel 0)
  │   │     CC number: 0x0F (buttons) or 0x0C (LEDs)
  │   │     Data 1: Button/LED ID
  │   │     Data 2: 0x2F (button) / 0x2C (LED) separator
  │   │     Data 3: Button/LED value
  │   │
  │   ├─→ Transmit via UART (P3.1 TXD at 31250 baud)
  │   │
  │   └─→ Clear message from queue
  │
  └─→ Update state flags
```

### Stage 4: Secondary Button Processing (0x0A2B)

**Called:** After MIDI transmission  
**Purpose:** Auxiliary button handling (encoder pushes, mode changes, etc.)

```asm
0x0A2B (Button Handler #4 - Auxiliary):
  │
  ├─→ Read encoder push buttons
  ├─→ Read mode selection buttons
  ├─→ Read menu navigation buttons
  │
  ├─→ Update firmware mode/state
  │   ├─→ Set CURRENT_CHANNEL (0x20-0x27)
  │   ├─→ Set CURRENT_MODE (edit, view, test, etc.)
  │   └─→ Set ENCODER_DESTINATION (fader, parameter, etc.)
  │
  └─→ Trigger display update (flag 0x53)
```

### Stage 5: State Machine Update (0x032B)

**Called:** After auxiliary button processing  
**Purpose:** Update overall firmware state machine

```asm
0x032B (Button Handler #5 - State Machine):
  │
  ├─→ Read all button states from RAM
  ├─→ Compare with previous state
  │
  ├─→ Transition state machine:
  │   │
  │   ├─→ State: NORMAL OPERATION
  │   │   └─→ Button press → Update channel or parameter
  │   │
  │   ├─→ State: MENU EDIT
  │   │   └─→ Encoder/buttons → Change menu value
  │   │
  │   ├─→ State: FACTORY TEST (triggered by SHIFT hold)
  │   │   └─→ Run test sequence (Demo mode 0xB2FF)
  │   │
  │   └─→ State: FIRMWARE RESET/UNLOCK
  │       └─→ Special button combo → System reboot
  │
  ├─→ Update LCD display with new state
  │
  └─→ Set flags for next iteration
```

---

## 3. Fader/Motor Handler

### Stage 1: Fader ADC Reading (0x27ac → 0x9b18)

**Called:** When flag 0x36 is set  
**Purpose:** Read ADC value from selected fader and convert to MIDI CC

```asm
0x27ac (Fader Wrapper):
  │
  ├─→ For each fader (0-7):
  │   │
  │   ├─→ Set RAM 0x58 = fader index
  │   ├─→ Set RAM 0x60 = ADC selector/config
  │   │
  │   └─→ LCALL 0x9b18 (ADC Handler)
  │       │
  │       ├─→ Save state (PSW, A)
  │       ├─→ Calculate external memory pointer:
  │       │   offset = (fader_index × 5) + 40 + 170 + 1
  │       │
  │       ├─→ LCALL 0x9b47 (Config Dispatcher)
  │       │   └─→ Routes to config block based on selector
  │       │       (0x4016, 0x4052, 0x40c0, 0x4142, ... 0x42ff)
  │       │
  │       ├─→ Read from CODE memory lookup table (MOVC)
  │       ├─→ Set port 0xA0 control signals
  │       ├─→ Loop 5 iterations (R2 counter)
  │       │   └─→ MOVX writes ADC commands/reads results
  │       │
  │       ├─→ Set status flag 0x36
  │       └─→ Return
  │
  └─→ Update fader state buffer (RAM 0x28-0x2F for 8 faders)
```

### ADC Handler Details (0x9b18)

```
Input:   RAM 0x58 = fader index (0-7)
         RAM 0x60 = configuration selector
         
Process: 1. Save A and PSW registers
         2. Calculate external memory offset for fader data
         3. Call dispatcher to get config address
         4. Loop 5 times, writing commands and reading ADC
         5. Store result in fader buffer
         
Output:  Fader value (0-127) in designated RAM buffer
         Flag 0x36 set
```

### Stage 2: Motor Feedback (0x3DCF)

**Called:** When fader flag 0x36 is set AND motor enabled  
**Purpose:** Send motor position command back to motor driver

```asm
0x3DCF (Motor Feedback Handler):
  │
  ├─→ Read current fader value from buffer (0x28-0x2F)
  ├─→ Read desired fader position (from MIDI or state)
  │
  ├─→ Compare current vs. desired:
  │   │
  │   ├─→ If desired > current:  MOV P2, #MOTOR_FORWARD
  │   ├─→ If desired < current:  MOV P2, #MOTOR_BACKWARD
  │   └─→ If equal:               MOV P2, #MOTOR_STOP
  │
  ├─→ Send PWM speed signal to motor driver
  │   (Pulse width on P2 output pin)
  │
  └─→ Continue until fader reaches desired position
      or timeout expires
```

### Stage 3: Fader Value to MIDI CC

After ADC reading completes:

```
ADC Value (0-255) → Scale to MIDI (0-127) → Build CC message:
                   B0 30 [Fader_ID] 7F [CC_Value]
                   (Channel 0, CC 48, Fader ID, 0x7F separator, Value 0-127)
                   
Transmit via UART → Receive in DAW
```

---

## 4. Encoder Handler

**Called:** Via Timer 0 ISR at ~210 Hz (every ~5ms)  
**Location:** Encoder scan triggered at address 0x04CF

### Operation

```asm
Encoder ISR (every 5ms):
  │
  ├─→ Read encoder inputs (usually on P0/P1 bits)
  ├─→ Compare to previous sample
  │
  ├─→ For each encoder:
  │   │
  │   ├─→ Detect rotation direction
  │   │   └─→ Gray code decoding (2-bit inputs)
  │   │
  │   ├─→ Count rotation steps (increment/decrement counter)
  │   │
  │   ├─→ When step count threshold reached (N steps):
  │   │   │
  │   │   ├─→ Generate MIDI CC:
  │   │   │   B0 20 [Encoder_ID] 7F [+1 or -1]
  │   │   │   (Channel 0, CC 32, Encoder ID, 0x7F, Direction)
  │   │   │
  │   │   └─→ Reset counter
  │   │
  │   └─→ Encoder push button → CC 0x0F with button ID
  │
  └─→ Continue on next timer interrupt
```

---

## 5. LCD/Display Handler (0x8997)

**Called:** When flag 0x53 is set  
**Purpose:** Update LCD display with current state

```asm
0x8997 (Display Handler):
  │
  ├─→ Check which display needs update
  │   ├─→ Fader display (selected channel strip)
  │   ├─→ Parameter display (current editing value)
  │   ├─→ LED indicator display (which LEDs are on)
  │   └─→ Menu/status display
  │
  ├─→ For each display element:
  │   │
  │   ├─→ Build LCD command/data packet
  │   │   ├─→ Set cursor position (row, column)
  │   │   ├─→ Set data/command mode (RS bit on P0xA0)
  │   │   ├─→ Enable LCD (E bit pulse)
  │   │   └─→ Write 8-bit data via port
  │   │
  │   └─→ Transmit to LCD via external port 0xA0
  │
  └─→ Clear update flag
```

---

## 6. MIDI/Serial Dispatcher (0x877C)

**Called:** From any handler needing to send MIDI  
**Purpose:** Queue and transmit MIDI CC messages

```asm
0x877C (MIDI CC Dispatcher):
  │
  ├─→ Input: A register = CC message type
  │          (0x0F = button, 0x0C = LED, 0x30 = fader, etc.)
  │
  ├─→ Case analysis on message type:
  │   │
  │   ├─→ Case 0x0F (Button):
  │   │   └─→ Build: B0 0F [Button_ID] 2F [Value]
  │   │
  │   ├─→ Case 0x0C (LED):
  │   │   └─→ Build: B0 0C [LED_ID] 2C [Value]
  │   │
  │   ├─→ Case 0x30 (Fader):
  │   │   └─→ Build: B0 30 [Fader_ID] 7F [CC_Value]
  │   │
  │   └─→ Other CCs: Route accordingly
  │
  ├─→ Transmit via UART:
  │   └─→ MOV SBUF, A  (write to serial transmit buffer)
  │
  └─→ Wait for transmit complete (UART interrupt handles it)
```

---

## 7. Handler Call Sequence (Complete)

```
Main Loop Iteration:
│
├─→ [1] LCALL 0x0F5E        (Main Scanner)
│       └─→ Scan all inputs, set flags
│
├─→ [2] Test bit 0x1E (button event)
│       ├─→ LCALL 0x1426    (Button Event Detection)
│       │   └─→ Read button state, generate MIDI 0x0F
│       │
│       ├─→ LCALL 0x0C29    (LED Feedback)
│       │   └─→ Update LED outputs P0, P1
│       │
│       ├─→ LCALL 0x01A8    (MIDI Tx)
│       │   └─→ Transmit CC messages via UART
│       │
│       ├─→ LCALL 0x0A2B    (Auxiliary Button Processing)
│       │   └─→ Handle mode changes, encoder pushes
│       │
│       └─→ LCALL 0x032B    (State Machine Update)
│           └─→ Update firmware state, trigger display update
│
├─→ [3] Test bit 0x36 (fader event)
│       ├─→ LCALL 0x27ac    (Fader Wrapper)
│       │   └─→ LCALL 0x9b18 (ADC Handler)
│       │       └─→ LCALL 0x9b47 (Config Dispatcher)
│       │           └─→ Read ADC, convert to 0-127
│       │
│       └─→ LCALL 0x3DCF or 0x3D94 (Motor/Fader)
│           └─→ Send motor feedback or store ADC value
│
├─→ [4] Test bit 0x53 (display update)
│       └─→ LCALL 0x8997    (Display Handler)
│           └─→ Update LCD with current state
│
├─→ [5] Other conditional handlers (flags 0x4F, 0x3C, 0x23, 0x25, 0x26, 0x1E, 0x36, 0x53)
│       ├─→ LCALL 0x0274, 0xBC26, 0x0610, 0x06FA, 0x0875, etc.
│       └─→ Various auxiliary operations
│
└─→ [LOOP BACK TO START]
```

---

## Handler Timing & Performance

### Scan Frequencies

| Handler | Trigger | Frequency | Purpose |
|---------|---------|-----------|---------|
| Main Scanner (0x0F5E) | Main loop | ~100-500 Hz | Poll all inputs |
| Button Handler (0x1426) | Flag 0x1E | ~50-100 Hz | Process button changes |
| LED Handler (0x0C29) | After buttons | ~50-100 Hz | Update LED outputs |
| Encoder ISR (0x04CF) | Timer 0 | 210 Hz (5ms) | Detect rotation |
| Fader Handler (0x27ac) | Flag 0x36 | ~20-50 Hz | Read ADC values |
| Motor Handler (0x3DCF) | Flag 0x36 | ~20-50 Hz | Motor feedback |
| Display Handler (0x8997) | Flag 0x53 | ~10-30 Hz | LCD updates |

### Debouncing

**Button debounce:** Requires N consecutive reads of same state (typically N=3-5)
**Fader filtering:** Low-pass filter on ADC values to reduce noise
**Encoder filtering:** Only count after multiple ISR samples match

---

## Handler Data Flow

```
              INPUT DEVICES
              │   │   │
              ▼   ▼   ▼
        BUTTONS  FADERS  ENCODERS
              │   │   │
              └───┴───┘
                 │
                 ▼ (via 0x0F5E Main Scanner)
              FLAGS SET
              (0x1E, 0x36, 0x53)
                 │
         ┌───────┼───────┐
         ▼       ▼       ▼
      BUTTON   FADER   DISPLAY
      HANDLER  HANDLER  HANDLER
      (0x1426) (0x27ac) (0x8997)
         │       │       │
         ▼       ▼       ▼
      MIDI     MOTOR    LCD
      0x0F     DRIVER   PORT 0xA0
      0x0C     (P2)
      0x30
         │
         └──────┬───────┘
                ▼ (via 0x877C MIDI dispatcher)
              UART
              (P3.1 TXD)
                │
                ▼
            DAW/Host
            (MIDI input)
```

---

## Critical Addresses Summary

| Address | Function | Type | Importance |
|---------|----------|------|-----------|
| **0x011A** | Main loop entry | Control | Highest - runs everything |
| **0x0F5E** | Main scanner | Handler | Highest - input polling |
| **0x1426** | Button detection | Handler | High - user input |
| **0x0C29** | LED feedback | Handler | High - visual feedback |
| **0x01A8** | MIDI transmission | Handler | High - output to DAW |
| **0x0A2B** | Aux buttons | Handler | Medium - mode control |
| **0x032B** | State machine | Handler | Medium - firmware logic |
| **0x27ac** | Fader wrapper | Handler | High - fader input |
| **0x9b18** | ADC handler | Handler | High - actual ADC read |
| **0x9b47** | Config dispatcher | Handler | Medium - config routing |
| **0x3DCF** | Motor feedback | Handler | Medium - motor control |
| **0x8997** | Display handler | Handler | Medium - LCD updates |
| **0x877C** | MIDI dispatcher | Handler | High - message routing |

---

## Key RAM Locations

| Address | Size | Purpose | Handler |
|---------|------|---------|---------|
| 0x20 | 1 byte | Current channel (0-7) | Button handlers |
| 0x28-0x2F | 8 bytes | Fader values (0-127) | Fader handler |
| 0x40-0x4F | 16 bytes | Button state buffer | Button handler |
| 0x50-0x57 | 8 bytes | LED state buffer | LED handler |
| 0x58 | 1 byte | ADC fader index | Fader handler |
| 0x60 | 1 byte | ADC config selector | Fader handler |
| 0x1E | 1 bit (0x1E) | Button event flag | Main scanner |
| 0x36 | 1 bit (0x36) | Fader event flag | Main scanner |
| 0x53 | 1 bit (0x53) | Display update flag | Main scanner |

---

## Modification Points (For Custom Firmware)

1. **Change button mapping:** Modify Button Handler at 0x1426
2. **Change LED behavior:** Modify LED Handler at 0x0C29
3. **Change fader response:** Modify config blocks at 0x4016, 0x4052, etc.
4. **Change motor behavior:** Modify Motor Handler at 0x3DCF
5. **Add new MIDI messages:** Hook into 0x877C dispatcher
6. **Change display content:** Modify Display Handler at 0x8997

---

## Questions Resolved ✅

- ✅ What's the main loop architecture? → Event-driven with flag-based triggers
- ✅ How many handlers are there? → 7 major + 5+ auxiliary handlers
- ✅ What order do they execute? → Deterministic priority-based sequence
- ✅ How do buttons generate MIDI? → Button event → 0x1426 → 0x877C → UART
- ✅ How do faders work? → ADC scan → 0x27ac/0x9b18 → Config dispatch → MIDI CC
- ✅ How is LED feedback triggered? → Button press → 0x0C29 → P0/P1 outputs
- ✅ How is the display updated? → Flag 0x53 → 0x8997 → Port 0xA0 → LCD

---

## Status: Complete ✅

All handlers documented with:
- Call chains and trigger conditions
- Input/output data formats
- RAM locations and register usage
- Timing and frequency information
- Modification points for custom firmware

**Next steps:**
1. Create state machine diagrams (Step 2)
2. Create memory layout documentation (Step 3)
