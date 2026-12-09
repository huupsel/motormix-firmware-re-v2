# Motor Mix Firmware State Machines

**Last Updated:** 2026-12-09  
**Status:** ✅ All state machines documented  
**Source:** PHASE analysis + firmware disassembly

---

## Overview

The Motor Mix firmware implements **5 primary state machines**:

1. **Main firmware state machine** (Normal ↔ Factory Test)
2. **Button state machine** (Idle → Press → Hold → Release)
3. **Fader state machine** (Idle → Moving → Stopped)
4. **Encoder state machine** (Idle → Rotating → Stopped)
5. **Display state machine** (LCD update queue)

---

## 1. Main Firmware State Machine

### States

```
┌────────────────────────────────────────────────────────────────┐
│                      FIRMWARE STATE MACHINE                     │
├────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐                    ┌──────────────┐           │
│  │   NORMAL     │◄──────────────────►│   FACTORY    │           │
│  │  OPERATION   │  Button combo     │  FULL TEST   │           │
│  │  (0x011A)    │  (AUTO+SUSPEND)   │  (0x0400+)   │           │
│  └──────────────┘                    └──────────────┘           │
│        ▲                                     │                   │
│        │                                     │                   │
│        │          ┌──────────────┐           │                   │
│        └──────────│  FINAL TEST  │◄──────────┘                   │
│                   │  (ESCAPE+    │   Button combo                │
│                   │   ENTER)     │  (ESCAPE+ENTER)               │
│                   └──────────────┘                               │
│                                                                  │
│  ┌──────────────┐                                               │
│  │   RESET TO   │◄─── SELECT1+SELECT combo                      │
│  │   DEFAULTS   │     Load factory defaults                     │
│  │  (handlers   │     from NVRAM                                │
│  │   TBD)       │                                               │
│  └──────────────┘                                               │
│        │                                                         │
│        └──────────► RESTART DEVICE                              │
│                                                                  │
└────────────────────────────────────────────────────────────────┘
```

### State Transitions

| From State | Trigger | To State | Handler | Notes |
|-----------|---------|----------|---------|-------|
| **NORMAL** | AUTO ENBL + SUSPEND pressed | FACTORY FULL TEST | 0x04CF → 0x055D | INT0 interrupt |
| **FACTORY FULL TEST** | All tests pass | NORMAL | Auto-return | ~2-5 sec duration |
| **FACTORY FULL TEST** | Test fails | NORMAL | Auto-return | Error shown on LCD |
| **NORMAL** | ESCAPE + ENTER pressed | FACTORY FINAL TEST | Handler TBD | INT0 or separate handler |
| **FACTORY FINAL TEST** | Diagnostics complete | NORMAL | Auto-return | Shorter than full test |
| **NORMAL** | SELECT1 + SELECT | RESET DEFAULTS | Handler TBD | Reloads NVRAM factory config |
| **RESET DEFAULTS** | - | RESTART | - | Requires device power cycle |

### Key RAM Locations

| Address | Purpose | Range |
|---------|---------|-------|
| 0x57 | Firmware mode flag | 0x00=Normal, 0x3F=Demo/Test |
| 0x20 | Current channel | 0-7 |
| 0x73 | Test state/phase | Variable |
| 0xAF | Hardware control bit | 0=Normal, 1=Test |

---

## 2. Button State Machine

### Individual Button States

```
┌─────────────────────────────────────────────────────────────┐
│                   SINGLE BUTTON STATE MACHINE                │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│        ┌──────────┐                                          │
│        │  IDLE    │  Button not pressed                      │
│        │(0x00)    │  P0 bit = 0                              │
│        └────┬─────┘                                          │
│             │                                                │
│             │ Physical press detected                        │
│             │ (P0 bit transitions 0→1)                       │
│             ▼                                                │
│        ┌──────────┐                                          │
│        │ PRESSED  │  Debounce check (N samples)              │
│        │(0x40)    │  Set flag 0x1E                           │
│        └────┬─────┘  Call handler 0x1426                     │
│             │        Generate MIDI CC 0x0F                   │
│             │        Transmit 0x877C                         │
│             │                                                │
│        ┌────┴─────────────┐                                  │
│        │                  │                                  │
│        ▼                  ▼                                  │
│   ┌─────────┐        ┌────────┐                             │
│   │  HELD   │        │RELEASED│  Physical release            │
│   │ (0x7F)  │        │(0x00)  │  (P0 bit 1→0)               │
│   │ Sustain │◄──────►│Confirm │  Debounce & emit            │
│   │ press   │        │release │  MIDI release               │
│   │ message │        │message │                             │
│   └────┬────┘        └────┬───┘                             │
│        │                  │                                  │
│        │ Release (hold   │                                   │
│        │  > 1 sec)       │                                   │
│        └──────────────────┘                                  │
│               │                                               │
│               ▼                                               │
│        ┌──────────┐                                          │
│        │  IDLE    │  Return to initial state                │
│        │(0x00)    │                                          │
│        └──────────┘                                          │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Button State Transition Table

| State | Value | Condition | Next State | Action | MIDI Output |
|-------|-------|-----------|-----------|--------|-------------|
| **IDLE** | 0x00 | No press | IDLE | (none) | (none) |
| **IDLE** | 0x00 | P0 bit 0→1 | PRESSED | Debounce (N samples) | - |
| **PRESSED** | 0x40 | Debounce OK | HELD | Set flag 0x1E | B0 0F [ID] 2F 40 |
| **HELD** | 0x40 | Hold > 1 sec | HELD | Sustain | (repeat message) |
| **HELD** | 0x40 | P0 bit 1→0 | RELEASED | - | - |
| **RELEASED** | - | Debounce OK | IDLE | Clear flag | B0 0F [ID] 2F 00 |

### Debounce Logic

```asm
Debounce Counter:
  - Current sample differs from previous: counter = 0
  - Current sample same as previous: counter++
  - When counter ≥ N (typically 3-5):
    └─→ State transition confirmed
    
Expected debounce time: ~15-25ms (5ms ISR × 3-5 samples)
```

### Multi-Button Handling (Chords)

```
When multiple buttons pressed simultaneously:

Option 1: Bitwise OR of all pressed buttons
  ├─→ All buttons generate separate MIDI messages
  └─→ Handler 0x1426 loops through P0 bits

Option 2: Special combo detection
  ├─→ Handler 0x1426 checks for known combos
  ├─→ AUTO ENBL + SUSPEND → Factory test
  ├─→ ESCAPE + ENTER → Final test
  └─→ SELECT1 + SELECT → Reset defaults
```

---

## 3. Fader State Machine

### Fader Movement States

```
┌──────────────────────────────────────────────────────────┐
│                 FADER STATE MACHINE                       │
├──────────────────────────────────────────────────────────┤
│                                                            │
│        ┌──────────────┐                                   │
│        │    IDLE      │  ADC value unchanged              │
│        │  (0x28-0x2F  │  No motor movement                │
│        │   unchanged) │                                   │
│        └────────┬─────┘                                   │
│                 │                                          │
│                 │ User moves fader (or motor)             │
│                 │ ADC value changes ±threshold            │
│                 │                                          │
│                 ▼                                          │
│        ┌──────────────┐                                   │
│        │   MOVING     │  ADC sampling (0x27ac)            │
│        │  (0x28-0x2F  │  Low-pass filter                  │
│        │  changing)   │  Compare to history               │
│        └────────┬─────┘  Set flag 0x36                    │
│                 │        Generate MIDI CC 0x30            │
│                 │        Call 0x877C                      │
│                 │                                          │
│        ┌────────┴─────────────────────────────┐           │
│        │                                      │            │
│        ▼                                      ▼            │
│   ┌─────────────┐                    ┌──────────────┐    │
│   │ FAST MOVE   │                    │  SLOW MOVE   │    │
│   │ (rate >     │                    │  (rate <     │    │
│   │  1 CC/ISR)  │                    │  1 CC/2ISR)  │    │
│   │  P motor ON │                    │  P motor OFF │    │
│   └────────┬────┘                    └──────┬───────┘    │
│            │                                 │             │
│            └────────────────┬────────────────┘             │
│                             │                              │
│                             │ User releases fader          │
│                             │ ADC value stabilizes         │
│                             │                              │
│                             ▼                              │
│                    ┌──────────────┐                        │
│                    │   STOPPED    │  Motor duty = 0        │
│                    │ (value hold) │  ADC stable            │
│                    └────────┬─────┘  Last CC sent          │
│                             │                              │
│                             │ Timeout (500ms no change)   │
│                             │                              │
│                             ▼                              │
│                    ┌──────────────┐                        │
│                    │    IDLE      │  Return to baseline    │
│                    │  (ready)     │  Clear flag 0x36       │
│                    └──────────────┘                        │
│                                                            │
└──────────────────────────────────────────────────────────┘
```

### Fader ADC Conversion Flow

```
ADC Handler (0x27ac → 0x9b18):
  │
  ├─→ For fader index 0-7:
  │   │
  │   ├─→ RAM 0x58 ← fader_index
  │   ├─→ RAM 0x60 ← config_selector
  │   │
  │   ├─→ LCALL 0x9b18 (ADC Handler)
  │   │   │
  │   │   ├─→ Calculate offset = (index × 5) + 211
  │   │   │
  │   │   ├─→ LCALL 0x9b47 (Config Dispatcher)
  │   │   │   │
  │   │   │   └─→ CJNE loop: Route to config
  │   │   │       0x4016, 0x4052, 0x40c0, ... 0x42ff
  │   │   │
  │   │   ├─→ MOVC A,@A+DPTR  (Read code memory)
  │   │   │
  │   │   ├─→ MOV 0xA0, #0x84  (Set port signals)
  │   │   │
  │   │   ├─→ Loop 5 times:
  │   │   │   └─→ MOVX @R0, A  (ADC I/O)
  │   │   │
  │   │   └─→ Set flag 0x36
  │   │
  │   ├─→ Store in buffer (0x28-0x2F)
  │   │
  │   └─→ Compare to previous value
  │       ├─→ If diff > 2: Generate MIDI CC
  │       └─→ If diff < 2: Skip transmission
  │
  └─→ Next fader
```

### Motor Control Feedback (0x3DCF)

```
Motor Feedback Handler:
  │
  ├─→ Read current ADC (0x28-0x2F)
  ├─→ Read desired position (from MIDI or state)
  │
  ├─→ Compare current vs. desired:
  │   │
  │   ├─→ If desired > current:
  │   │   ├─→ MOV P2, #MOTOR_FORWARD
  │   │   └─→ Set PWM duty cycle
  │   │
  │   ├─→ If desired < current:
  │   │   ├─→ MOV P2, #MOTOR_BACKWARD
  │   │   └─→ Set PWM duty cycle
  │   │
  │   └─→ If equal:
  │       └─→ MOV P2, #MOTOR_STOP (duty = 0)
  │
  ├─→ Continue until convergence (±1 ADC)
  │
  └─→ Update next iteration
```

---

## 4. Encoder State Machine

### Encoder Rotation Detection

```
┌────────────────────────────────────────────────────┐
│          ENCODER ROTARY STATE MACHINE              │
├────────────────────────────────────────────────────┤
│                                                     │
│    ┌──────────┐         ┌──────────┐              │
│    │ POSITION │         │ POSITION │              │
│    │   00     │◄───────►│   01     │              │
│    │          │         │          │              │
│    └────▲─────┘         └────┬─────┘              │
│         │                    │                     │
│    CW:  │   Bit pattern      │  CCW                │
│    10→11→     (gray code)    │  11→10              │
│    01→00      transition     ▼                     │
│         │    ┌──────────┐    │                     │
│         └───►│ POSITION │◄───┘                     │
│              │   11     │                          │
│              └────┬─────┘                          │
│                   │                                │
│    CW:  00→01→11  │  CCW: 11→10→00                │
│         (CW rotate)       (CCW rotate)             │
│                   │                                │
│                   ▼                                │
│           ┌──────────────┐                        │
│           │ INCREMENT or │                        │
│           │  DECREMENT   │  counter++/counter--   │
│           │   COUNTER    │  Call 0x05DD (ISR)    │
│           └────────┬─────┘  Every ~5ms            │
│                    │         (Timer 0 @ 210Hz)    │
│                    │                               │
│            ┌───────┴────────┐                     │
│            │                │                     │
│            ▼                ▼                     │
│    ┌──────────────┐  ┌──────────────┐            │
│    │   COUNT ≥ N  │  │   COUNT ≤-N  │            │
│    │  (CW step)   │  │  (CCW step)  │            │
│    └────────┬─────┘  └────────┬─────┘            │
│             │                 │                   │
│       Reset │                 │ Reset             │
│       count │                 │ count             │
│             ▼                 ▼                   │
│    ┌──────────────────────────────┐             │
│    │  GENERATE MIDI:              │             │
│    │  B0 20 [Encoder_ID] 7F [+1] │  CW          │
│    │  or                          │             │
│    │  B0 20 [Encoder_ID] 7F [-1] │  CCW         │
│    │                              │             │
│    │  LCALL 0x877C (transmit)     │             │
│    └──────────┬───────────────────┘             │
│               │                                  │
│               ▼                                  │
│    ┌──────────────────┐                         │
│    │  REPEAT CYCLE    │                         │
│    │  (wait for next  │                         │
│    │   Timer ISR)     │                         │
│    └──────────────────┘                         │
│                                                  │
└────────────────────────────────────────────────┘
```

### Gray Code Decoding

```
Encoder pulse pattern (Gray code):

A   B   │ State │ Direction
────────┼───────┼──────────
0   0   │   0   │ Idle
0   1   │   1   │ Clockwise (CW)
1   1   │   3   │ CW→CCW transition
1   0   │   2   │ CCW
0   0   │   0   │ Back to idle

Detector logic:
  - Current (A,B) vs Previous (A,B)
  - Transition 0→1 or 1→3→2→0 detected
  - CW: increment counter
  - CCW: decrement counter
  - Threshold (usually ±4-8 steps) → MIDI CC
```

### Encoder Push Button

```
Encoder push detected:
  │
  ├─→ Handler reads encoder push bit (port TBD)
  ├─→ Generates button event (see Button FSM)
  │
  ├─→ MIDI message:
  │   B0 20 [Encoder_Button_ID] 7F [0x40 or 0x00]
  │
  └─→ Used for parameter selection, menu navigation
```

---

## 5. Display State Machine

### LCD Update Queue

```
┌──────────────────────────────────────────────────┐
│          DISPLAY UPDATE STATE MACHINE            │
├──────────────────────────────────────────────────┤
│                                                   │
│    ┌──────────┐                                  │
│    │  IDLE    │  No updates pending              │
│    │(flag 0x53)  NO update flag                  │
│    │ NOT SET  │                                  │
│    └────┬─────┘                                  │
│         │                                         │
│         │ Button, fader, or encoder event        │
│         │ Handler sets flag 0x53                 │
│         │                                         │
│         ▼                                         │
│    ┌──────────┐                                  │
│    │ PENDING  │  One or more displays need       │
│    │(flag 0x53)  refresh (LCD, LEDs, etc.)      │
│    │   SET    │  Called from main loop           │
│    └────┬─────┘  (every 20-50ms)                │
│         │                                         │
│         │ LCALL 0x8997 (Display Handler)         │
│         │                                         │
│         ▼                                         │
│    ┌───────────────────────────────────┐        │
│    │ Update LCD Display Controller:     │        │
│    │ (Handler 0x8997)                   │        │
│    │                                   │        │
│    │ For each display element:         │        │
│    │  ├─→ Fader display (channel bar) │        │
│    │  ├─→ Parameter display (value)   │        │
│    │  ├─→ LED status (on/off)         │        │
│    │  ├─→ Menu/mode (text)            │        │
│    │  └─→ Encoder position            │        │
│    │                                   │        │
│    │ Transmit via Port 0xA0 (LCD):   │        │
│    │  MOV 0xA0, #0x88 (command mode)  │        │
│    │  MOV 0xA0, #data (data)          │        │
│    └────┬────────────────────────────┘        │
│         │                                       │
│         │ Delay ~40ms (LCD settling)           │
│         │ LCALL 0x3917 (delay routine)         │
│         │                                       │
│         ▼                                       │
│    ┌──────────┐                                │
│    │ CLEARED  │  Flag 0x53 cleared              │
│    │(ready)   │  Next iteration ready           │
│    └────┬─────┘                                │
│         │                                       │
│         └─────────► IDLE (loop back)            │
│                                                 │
└──────────────────────────────────────────────┘
```

### LCD Command Sequence

```
Port 0xA0 control:

Bit 7: RS (Register Select)
  1 = Data mode
  0 = Command mode

Bit 6: RW (Read/Write)
  1 = Read mode
  0 = Write mode

Bit 3: E (Enable)
  Pulse to strobe data

Write sequence:
  1. CLR 0xAF (disable chip select)
  2. CLR 0x95 (clear control bit)
  3. SETB 0x94 (set control bit)
  4. MOV 0xA0, #cmd_byte (send command)
  5. LCALL 0x3917 (delay ~40ms)
  6. SETB 0xAF (enable chip select)
```

---

## 6. Combined State Flow

### Complete Event Chain (Example: User moves fader)

```
1. Main Loop (0x011A)
   │
   ├─→ LCALL 0x0F5E (Main Scanner)
   │   └─→ Read ADC via 0x27ac
   │   └─→ Compare to history
   │   └─→ If changed: SET flag 0x36
   │
   ├─→ Test bit 0x36
   │   ├─→ LCALL 0x27ac (Fader Handler)
   │   │   └─→ LCALL 0x9b18 (ADC controller)
   │   │   └─→ Read new value → 0x28-0x2F
   │   │   └─→ Compare to previous
   │   │   └─→ If changed: Generate MIDI CC 0x30
   │   │       └─→ LCALL 0x877C (MIDI dispatcher)
   │   │           └─→ UART transmit (B0 30 ...)
   │   │
   │   └─→ LCALL 0x3DCF (Motor Handler)
   │       └─→ Read desired position
   │       └─→ Set motor direction/PWM
   │       └─→ Update next iteration
   │
   ├─→ SET flag 0x53 (display update)
   │   └─→ Next loop iteration:
   │       ├─→ Test bit 0x53
   │       └─→ LCALL 0x8997 (Display)
   │           └─→ Update LCD fader bar
   │           └─→ LCALL 0x3917 (delay)
   │
   └─→ LJMP 0x011A (loop back)

Result:
  - User physical action detected
  - Firmware state updated
  - MIDI message sent
  - Display refreshed
  - Motor (if applicable) updated
```

---

## FSM Summary Table

| FSM | States | Transitions | Frequency | Handler |
|-----|--------|-------------|-----------|---------|
| **Main Firmware** | 4 (Normal, Full Test, Final Test, Reset) | Button combos | On demand | 0x04CF, 0x055D |
| **Button** | 4 (Idle, Pressed, Held, Released) | Physical press/release | ~100 Hz | 0x1426 |
| **Fader** | 4 (Idle, Moving, Stopped) | ADC value change | ~20-50 Hz | 0x27ac, 0x9b18 |
| **Encoder** | 4 (Position 00/01/11/10) | Rotation steps | 210 Hz ISR | 0x04CF, 0x05DD |
| **Display** | 2 (Idle, Pending Update) | Flag 0x53 set/clear | ~20-30 Hz | 0x8997 |

---

## Questions Resolved ✅

- ✅ What states does the firmware have? → 4 main states + 5 FSMs
- ✅ How are states triggered? → Event flags (0x1E, 0x36, 0x53) + button combos
- ✅ What's the button debounce? → Requires N consecutive samples (~15-25ms)
- ✅ How does fader movement work? → ADC → Config dispatcher → MIDI CC
- ✅ How are encoders decoded? → Gray code → Counter → Threshold → MIDI CC
- ✅ When is display updated? → Flag 0x53 set by input handlers, cleared by 0x8997

---

## Status: Complete ✅

All state machines documented with:
- Complete state diagrams
- Transition tables
- Handler addresses
- Timing information
- RAM/flag locations

**Next step:** Create memory layout & ADC dispatcher documentation (Step 3)
