# Normal Button Handler - Reverse Engineering

## Overview

The Motormix firmware has two operational modes:

1. **Demo Mode** (0xB2FF) - Self-test/factory demonstration
2. **Normal Operation** - Main application loop starting at 0x00FB

This document focuses on **Normal Operation** - how buttons are handled during regular MIDI control.

---

## Boot Sequence & Initialization

```
0x0000: LJMP 0x00DA          ← Reset vector
        ↓
0x00DA: MOV 0x81, #0x80      ← SFR setup
0x00DD: LCALL 0x3462         ← Timer 0 initialization
0x00E0: MOV 0x57, #0x00      ← Clear flag
0x00E3: MOV 0x73, #0x00      ← Clear flag
0x00E9: LCALL 0x3A41         ← I/O Port setup
0x00EC: MOV 0x14, #0x00      ← Clear timer/counter
0x00F2: LCALL 0x3C4D         ← Interrupt setup
0x00F5: MOV 0x05, #0x02      ← Load timing value
0x00F8: LCALL 0x39FF         ← UART initialization (115200 baud?)
0x00FB: LCALL 0xB2FF         ← Demo mode (optional self-test)
        ↓
0x00FE: MOV A, 0x40          ← Load status byte
0x0100: CJNE A, #0x3F, ...   ← Check if demo mode (0x3F)
                                └─→ If NO: LCALL 0x0188 (enter normal mode)
                                └─→ If YES: LCALL 0x0188 again, LJMP 0x011A
        ↓
        NORMAL OPERATION LOOP BEGINS ⬇
```

---

## Normal Operation Main Loop (0x011A)

```asm
0x011A: LCALL 0x0F5E         ; ⭐ MAIN HANDLER (called every iteration!)
0x011D: JNB 0x4F, 0x0123     ; Test bit 0x4F
0x0120: LCALL 0x0274         ; If set: Call function 0x0274
0x0123: (NOP padding)
0x0124: JNB 0x3C, 0x012A     ; Test bit 0x3C
0x0127: LCALL 0xBC26         ; If set: Call function 0xBC26
0x012A: JNB 0x23, 0x0142     ; Test bit 0x23
0x012D: LCALL 0x0610         ; If set: Call function 0x0610
0x0130: JNB 0x25, 0x0139     ; Test bit 0x25
0x0133: LCALL 0x06FA         ; If set: Call function 0x06FA
0x0136: LJMP 0x0142
0x0139: JNB 0x26, 0x0142     ; Test bit 0x26
0x013C: LCALL 0x0875         ; If set: Call function 0x0875
0x013F: LJMP 0x0142
        ↓
0x0142: JNB 0x1E, 0x0167     ; Test bit 0x1E (critical flag!)
0x0145: CLR 0x1E             ; Clear the flag
0x0147: LCALL 0x1426         ; ⭐ BUTTON HANDLER #1!
0x014A: LCALL 0x0C29         ; ⭐ BUTTON HANDLER #2!
0x014D: LCALL 0x01A8         ; ⭐ BUTTON HANDLER #3!
0x0150: LCALL 0x0A2B         ; ⭐ BUTTON HANDLER #4!
0x0153: LCALL 0x032B         ; ⭐ BUTTON HANDLER #5!
        ↓
0x0156: JNB 0x36, 0x0167     ; Test bit 0x36
0x0159: CLR 0x36             ; Clear flag
0x015B: JNB 0x58, 0x0164     ; Test bit 0x58
0x015E: LCALL 0x3DCF         ; If bit 0x58: Call 0x3DCF
0x0161: LJMP 0x0167
0x0164: LCALL 0x3D94         ; Otherwise: Call 0x3D94
        ↓
0x0167: LCALL 0x8997         ; Additional handler
0x016A: JNB 0x53, 0x021A     ; Test bit 0x53
        ... (more conditional handlers)
```

---

## Key Functions in Normal Operation

### ⭐ 0x0F5E - Main Handler (CRITICAL!)

**Called:** Every iteration of main loop (highest priority)
**Purpose:** Likely:
- Scan button ports
- Read encoder inputs
- Read fader ADC
- Generate timer interrupts for display
- Coordinate state machine

**Expected behavior:** Fast routine that checks all inputs and sets flags

---

### ⭐ 0x1426 - Button Handler #1

**Called:** When bit 0x1E is SET (triggered by 0x0F5E?)
**Purpose:** Likely:
- Read button state from port
- Determine which button was pressed/released
- Build MIDI CC 0x0F message
- Call CC dispatcher 0x877C

---

### ⭐ 0x0C29 - Button Handler #2

**Called:** Always after 0x1426 (when 0x1E was set)
**Purpose:** Likely:
- Process button combinations (factory test triggers)
- Validate button state transitions
- Handle debouncing
- Set LED feedback flags

---

### ⭐ 0x01A8 - Button Handler #3

**Purpose:** Likely:
- Transmit MIDI CC messages to output
- Format CC 0x0F and CC 0x0C messages
- Call 0x877C (CC dispatcher)

---

### ⭐ 0x0A2B - Button Handler #4

**Purpose:** Likely:
- Read button state from secondary port(s)
- Handle left/right/global buttons
- Cross-reference with main button handler

---

### ⭐ 0x032B - Button Handler #5

**Purpose:** Likely:
- Final button state machine processing
- Update display/LCD with selected channel
- Generate encoder/fader control signals based on button state

---

### 0x0188 - Mode Selection Handler

**Called:** During mode detection (demo vs. normal)
**Purpose:** Likely:
- Detect which mode to enter
- Configure I/O ports accordingly
- Set initial flags for demo or normal operation

---

### 0x0F6C & 0x0F97 - Conditional Handlers

**Purpose:** Likely alternate code paths based on:
- Demo mode vs. normal mode
- Firmware version detection
- Hardware revision checking

---

## Bit Flags (RAM Addresses)

These flags control the main loop flow:

| Flag | Address | Purpose | Set By |
|------|---------|---------|--------|
| **0x1E** | Bit in SFR | Button interrupt/scan ready | 0x0F5E? |
| **0x4F** | Bit in RAM | Display/LCD update flag | Display handler? |
| **0x3C** | Bit in RAM | Encoder movement detected | Encoder scanner? |
| **0x23** | Bit in RAM | Fader movement detected | Fader scanner? |
| **0x25** | Bit in RAM | Secondary input detected | Input handler? |
| **0x26** | Bit in RAM | Tertiary input detected | Input handler? |
| **0x36** | Bit in RAM | UART message received? | UART ISR? |
| **0x58** | Bit in RAM | Firmware flag (version/hw?) | Boot code? |
| **0x53** | Bit in RAM | Secondary processing flag | Handler? |

---

## Hypothesized Button Flow

```
1. Main loop calls 0x0F5E (main handler)
   │
2. 0x0F5E scans port pins for button presses
   ├─→ Reads GPIO port register (probably P1 or P3)
   ├─→ Compares with previous state (debounce?)
   ├─→ Sets bit 0x1E when change detected
   │
3. Next iteration, bit 0x1E is SET
   │
4. Main loop calls 0x1426 (button handler #1)
   ├─→ Read which button changed (port pin → Button ID)
   ├─→ Determine PRESSED (0x40+index) or RELEASED (0x00+index)
   │
5. Main loop calls 0x0C29 (button handler #2)
   ├─→ Check for multi-button combinations
   ├─→ Detect factory test triggers (AUTO+SUSPEND, ESCAPE+ENTER)
   ├─→ Validate button state transitions
   │
6. Main loop calls 0x01A8 (button handler #3)
   ├─→ Build CC 0x0F message (button input)
   ├─→ Call 0x877C (CC Dispatcher)
   ├─→ UART sends: B0 0F <button_id> 2F <value>
   │
7. Main loop calls 0x0A2B (button handler #4)
   ├─→ Read state of left/right/global buttons
   ├─→ Cross-reference with main buttons
   │
8. Main loop calls 0x032B (button handler #5)
   ├─→ Update internal state machine
   ├─→ Set LED feedback flags
   ├─→ Determine which controls to show on display
   │
9. Loop back to step 1
```

---

## To Reverse Engineer

### Priority 1 (Critical for button understanding):
1. **0x0F5E** - Main handler (what does it scan?)
2. **0x1426** - Button state read (which port? bit mapping?)
3. **0x01A8** - MIDI transmission (verify CC 0x0F format)

### Priority 2 (LED feedback):
4. **0x0C29** - Combo detection (factory test triggers)
5. **0x032B** - State machine (LED control logic?)

### Priority 3 (Related systems):
6. **0x0274, 0xBC26, 0x0610, 0x06FA, 0x0875** - Other input handlers
7. **0x3DCF, 0x3D94** - Conditional processing
8. **0x8997** - Final loop handler

---

## LED Feedback Integration Point

**Expected behavior:**
- When button is pressed: Send CC 0x0F
- Firmware does NOT immediately send CC 0x0C
- Instead, firmware WAITS for DAW to send CC 0x0C back
- When CC 0x0C received (via UART): LED is updated

**Modification opportunity:**
- Intercept in 0x0C29 or 0x032B
- Immediately generate LED feedback (CC 0x0C)
- Send before waiting for DAW response
- Provides local LED control without DAW latency

---

## Related System Addresses

| Address | Category | Purpose |
|---------|----------|---------|
| 0x0F5E | Input | Main handler / button scanner |
| 0x1426 | Input | Button state machine #1 |
| 0x0C29 | Input | Button validation #2 |
| 0x01A8 | Input | MIDI transmission #3 |
| 0x0A2B | Input | Secondary buttons #4 |
| 0x032B | Input | State machine #5 |
| 0x877C | Output | CC Dispatcher (MIDI) |
| 0x8783 | Output | CC Status transmit (0xB0) |
| 0x87D9 | Output | CC Data transmit |
| 0x2D09 | Output | UART transmit core |
| 0x3462 | Setup | Timer 0 initialization |
| 0x3A41 | Setup | I/O port configuration |
| 0x3C4D | Setup | Interrupt setup |
| 0x39FF | Setup | UART initialization |
| 0x0F6C | Conditional | Alt. handler (demo/normal) |
| 0x0F97 | Conditional | Alt. handler |
| 0x0188 | Conditional | Mode selector |

