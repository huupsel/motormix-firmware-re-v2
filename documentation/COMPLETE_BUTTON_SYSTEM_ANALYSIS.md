# Motormix Button System - Complete Reverse Engineering Analysis

**Firmware:** `firmware/original/motormix_v2.02.bin`  
**Analysis Date:** 2024-12-09  
**Status:** 🔄 IN PROGRESS (3 of 4 port readers analyzed, LED handler found)

---

## System Architecture Overview

### Input/Output Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                   BUTTON INPUT SYSTEM                        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  PHYSICAL BUTTONS                                             │
│         │                                                     │
│         ├─→ GPIO Port 0 (P0)  ──┐                            │
│         ├─→ GPIO Port 1 (P1)  ──┤                            │
│         └─→ GPIO Port 2 (P2)  ──┤                            │
│                                  │                           │
│         INPUT STAGE               │                           │
│         ┌──────────────────────┐  │                           │
│         │ Port Reader 1 (0x1551)─→ Processes GPIO P0/P1       │
│         │ Inverts bits (XRL 0xFF)                             │
│         │ Output: RAM 0x2C-0x34 (9 bytes)                     │
│         └──────────────────────┘                             │
│                 ↓                                             │
│         ┌──────────────────────┐                             │
│         │ Port Reader 2 (0x153B)─→ [ANALYZING]               │
│         │ GPIO Bank 2 processing                             │
│         └──────────────────────┘                             │
│                 ↓                                             │
│         ┌──────────────────────┐                             │
│         │ Port Reader 3 (0x14E5)─→ RAM 0x3A, State 0x6D      │
│         │ Debounce + LED feedback (bit 0x1A)                 │
│         └──────────────────────┘                             │
│                 ↓                                             │
│         BUTTON HANDLER (0x1426)                              │
│         ├─ Reads GPIO arrays                                 │
│         ├─ Debouncing at 0x3A                                │
│         ├─ Processes 72 button bits                          │
│         └─ Generates MIDI CC 0x49 output                     │
│                 ↓                                             │
│         MIDI OUTPUT (CC 0x49)                                │
│         Format: B0-49-[button_id]-2F-[status]                │
│         Status: 0x40 (pressed) / 0x00 (released)             │
│                                                               │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                    LED FEEDBACK SYSTEM                       │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  INCOMING MIDI (CC 0x0C)                                      │
│         ↓                                                     │
│  LED HANDLER (0x0C29)                                         │
│  ├─ Processes CC 0x0C messages                               │
│  ├─ Bank select: 0x89, 0x8E, 0x90                            │
│  ├─ Sub-handlers: 0x0C5C (ID/state), 0x0C70 (GPIO output)    │
│  └─ Writes to P0 (55 instructions) & P1 (42 instructions)    │
│         ↓                                                     │
│  GPIO Port Output                                             │
│         ├─→ GPIO P0  ──→ LED drivers                          │
│         └─→ GPIO P1  ──→ LED drivers                          │
│         ↓                                                     │
│  PHYSICAL LEDs (68 total)                                     │
│  ├─ Channel strip: 40 LEDs (5 per channel × 8 channels)      │
│  ├─ Left-side: 8 LEDs                                        │
│  ├─ Right-side: 8 LEDs                                       │
│  ├─ Global-left: 8 LEDs                                      │
│  └─ Global-right: 4 LEDs                                     │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## Critical Firmware Locations

| Component | Address | Type | Status | Purpose |
|-----------|---------|------|--------|---------|
| Button Handler #1 | 0x1426 | Handler | ✅ DONE | Main button processor, MIDI output |
| Port Reader 1 | 0x1551 | Function | ✅ DONE | GPIO input (72 bits from 9 bytes) |
| Port Reader 2 | 0x153B | Function | 🔄 ANALYZING | GPIO bank 2 processing |
| Port Reader 3 | 0x14E5 | Function | ✅ DONE | Debounce + LED feedback control |
| LED Handler | 0x0C29 | Handler | ✅ DONE | Processes MIDI CC 0x0C |
| Sub-Handler 1 | 0x0C5C | Function | ✅ DONE | LED ID/state processing |
| Sub-Handler 2 | 0x0C70 | Function | ✅ DONE | GPIO port output control |
| Main Dispatcher | 0x0147-0x0160 | Dispatcher | ✅ DONE | Routes button/LED messages |

---

## Detailed Analysis Results

### ✅ Port Reader 1 (0x1551) - COMPLETE

**Purpose:** Read and invert GPIO input data (72 buttons)

**Key Operations:**
- Input buffer: RAM 0x38-0x40 (9 bytes of GPIO data)
- Output buffer: RAM 0x2C-0x34 (processed states)
- Logic: `XRL A, #0xFF` (bit inversion)
- Converts active-LOW GPIO to active-HIGH logic

**Button Distribution:**
- Bytes 0-4 (0x2C-0x30): Channel strip buttons (40 buttons)
- Byte 5 (0x31): Left-side buttons (8 buttons)
- Byte 6 (0x32): Right-side buttons (8 buttons)
- Byte 7 (0x33): Global-left buttons (8 buttons)
- Byte 8 (0x34): Global-right buttons (8 buttons)

**GPIO Convention:** Active-LOW (pressed = 0x00, released = 0xFF before inversion)

---

### ✅ Port Reader 3 (0x14E5) - COMPLETE

**Purpose:** Button debouncing with LED feedback integration

**Key Operations:**
- Input: RAM 0x3A (button state)
- Debounce state: RAM 0x6D (counter 0x00-0x03)
- Output: Bit 0x1A (LED control, possibly P1.2)

**Logic Flow:**
1. Load button state from 0x3A
2. Increment by 1
3. If result = 0: Button released state machine
   - Check 0x6D < 0x03: Call functions 0x297D, 0x29B7, 0x1517
   - Set LED (bit 0x1A)
4. If result ≠ 0: Button pressed
   - Set LED (bit 0x1A)
   - Return

**Debounce Mechanism:**
- RAM 0x6D stores state (0x00-0x03)
- Transition logic when button released
- Multi-stage processing for clean transitions

---

### ✅ LED Feedback Handler (0x0C29) - COMPLETE

**Purpose:** Process MIDI CC 0x0C messages for LED feedback

**MIDI Protocol:**
- Channel: CC 0x0C
- Format: `B0-0C-[button_id]-2C-[value]`
- Button IDs: 0x00-0x0B (mirror button input structure)

**Handler Structure:**
```
0x0C29: Copy LED status to 0x5E
0x0C2C: Copy LED data to 0x5F
0x0C2F: Call sub-handler (0x0C5C) - ID/state processing
0x0C41: Select LED bank (0x89, 0x8E, or 0x90)
0x0C4C: Call output handler (0x0C70) - GPIO control
```

**GPIO Output Mapping:**
- P0 (Port 0): 55 MOV P0,A instructions throughout firmware
- P1 (Port 1): 42 MOV P1,A instructions throughout firmware
- Multiple bank selections suggest complex LED multiplexing

**LED Values:**
- 0x40: ON (steady)
- 0x50: BLINK
- 0x00-0x07: OFF (bit-addressed per LED in group)

---

### 🔄 Port Reader 2 (0x153B) - IN PROGRESS

**Expected Purpose:** Secondary GPIO bank processing  
**Status:** Ghidra analysis running...  
**ETA:** Processing complete

---

## Button Input Protocol

### MIDI Message Format

**Channel:** CC 0x0F (Button input channel)

```
Byte 0:  0xB0            Control Change, Channel 0
Byte 1:  0x49            Actual CC number (NOT 0x0F!)
Byte 2:  0x00-0x0B       Button ID (button region)
Byte 3:  0x2F            Fixed status separator
Byte 4:  0x40 or 0x00    Button state (pressed/released)
```

### Button ID Mapping

| ID | Function | Buttons | Protocol |
|----|----------|---------|----------|
| 0x00-0x07 | Channel strips | 40 total (5 per channel) | 8 channels |
| 0x08 | Left-side | SHIFT, UNDO, DEFAULT, ALL, WINDOW, PLUG-IN, SUSPEND, AUTO | 8 buttons |
| 0x09 | Right-side | ESCAPE, ENTER, LAST, NEXT, REWIND, F-FWD, STOP, PLAY | 8 buttons |
| 0x0A | Global-left | LEFT ARROW, RIGHT ARROW, BANK, GROUP, REC/RDY, WRITE, OTHER, [FUNCTA/B/C] | 7-8 buttons |
| 0x0B | Global-right | FX-BYPASS, SEND MUTE, PRE/POST, SELECT, [EFF1/2/3/4] | 4-8 buttons |

### Button State Values

| Value | Meaning | Hardware |
|-------|---------|----------|
| 0x40 | Pressed | GPIO low → inverted to high |
| 0x00 | Released | GPIO high → inverted to low |

### Critical Discovery: CC 0x49

⚠️ **IMPORTANT:** Firmware SENDS button presses on **CC 0x49**, not 0x0F!
- Input source: CC 0x0F (what host sends TO motormix)
- Output: CC 0x49 (what motormix sends OUT to host)
- Allows for input/output separation

---

## LED Feedback Protocol

### MIDI Message Format

**Channel:** CC 0x0C (LED feedback channel)

```
Byte 0:  0xB0            Control Change, Channel 0
Byte 1:  0x0C            LED feedback controller
Byte 2:  0x00-0x0B       LED ID (button region)
Byte 3:  0x2C            Fixed status separator
Byte 4:  0x40, 0x50, or 0x00-0x07  LED state
```

### LED State Values

| Value | Meaning | Visual |
|-------|---------|--------|
| 0x40 | ON | Steady light |
| 0x50 | BLINK | Flashing |
| 0x00-0x07 | OFF | Dark (varies by LED index) |

### LED ID Mapping (Symmetric to Button IDs)

- 0x00-0x07: Channel strip LEDs (40 LEDs)
- 0x08: Left-side LEDs (8 LEDs)
- 0x09: Right-side LEDs (8 LEDs)
- 0x0A: Global-left LEDs (8 LEDs)
- 0x0B: Global-right LEDs (4 LEDs)

**Total: 68 LEDs**

---

## RAM Address Map

| Address | Size | Purpose | Handler |
|---------|------|---------|---------|
| 0x2C-0x34 | 9 bytes | Button state array (output of Port Reader 1) | Button Handler |
| 0x3A | 1 byte | Debounce buffer (input to Port Reader 3) | Port Reader 3 |
| 0x38-0x40 | 9 bytes | GPIO input buffer | Port Reader 1 |
| 0x6D | 1 byte | Debounce state machine counter | Port Reader 3 |
| 0x5A-0x5B | 2 bytes | MIDI data staging | Button Handler |
| 0x53 | 1 byte | Control flag | Button Handler |
| 0x57 | 1 byte | LED status source | LED Handler |
| 0x5E | 1 byte | LED status destination | LED Handler |
| 0x4A | 1 byte | LED data source | LED Handler |
| 0x5F | 1 byte | LED data destination | LED Handler |
| 0xA0 | 1 byte | Bank select register | LED Handler |

---

## Modification Points

Once all analysis is complete, these are the key firmware modification points:

### 1. Button Input Remapping
- **Files:** PORT_READER_1_0x1551.md, PORT_READER_2_0x153B.md, PORT_READER_3_0x14E5.md
- **Task:** Change GPIO port assignments to physical button mapping
- **Impact:** Remaps which physical buttons trigger which MIDI messages

### 2. LED Output Remapping
- **File:** LED_FEEDBACK_HANDLER.md
- **Task:** Modify LED bank selection (0x89, 0x8E, 0x90) and GPIO writes
- **Impact:** Changes which LED control signals map to physical LEDs

### 3. MIDI Message Customization
- **File:** BUTTON_HANDLER_1_DISASSEMBLY.md
- **Task:** Modify CC 0x49 output to custom MIDI format
- **Impact:** Changes protocol for button→host communication

### 4. Debounce Tuning
- **File:** PORT_READER_3_0x14E5.md
- **Task:** Adjust 0x6D counter threshold (currently 0x03)
- **Impact:** Changes button debounce timing

### 5. LED Timing (Blink Rate)
- **File:** LED_FEEDBACK_HANDLER.md, sub-handler 0x0C70
- **Task:** Modify timing constants for blink frequency
- **Impact:** Changes LED blink rate without hardware changes

---

## Cross-Reference Index

**Button Input Flow:**
1. Physical buttons → GPIO P0/P1 (hardware)
2. Port Reader 1 (0x1551): Raw GPIO → Inverted array (RAM 0x2C-0x34)
3. Port Reader 2 (0x153B): [ANALYZING]
4. Port Reader 3 (0x14E5): Debounce (RAM 0x3A) → LED control (bit 0x1A)
5. Button Handler (0x1426): Process array → Generate MIDI (CC 0x49)

**LED Feedback Flow:**
1. Incoming MIDI (CC 0x0C)
2. LED Handler (0x0C29): Decode message
3. Sub-Handler 1 (0x0C5C): Process LED ID/state
4. Bank select: 0x89/0x8E/0x90
5. Sub-Handler 2 (0x0C70): Write to GPIO P0/P1
6. Physical LEDs (68 total)

---

## Next Steps

- [ ] Complete Port Reader 2 (0x153B) analysis
- [ ] Create unified GPIO port mapping (all 3 readers)
- [ ] Generate physical button ↔ firmware bit cross-reference table
- [ ] Document LED multiplexing scheme (bank selection logic)
- [ ] Create firmware modification guide
- [ ] Build custom MIDI protocol documentation

---

## Documents Generated

1. ✅ BUTTON_HANDLER_1_DISASSEMBLY.md (371 lines)
2. ✅ PORT_READER_1_0x1551.md (3.6 KB)
3. ✅ PORT_READER_3_0x14E5.md (10.1 KB)
4. ✅ LED_FEEDBACK_HANDLER.md (12.0 KB)
5. 🔄 PORT_READER_2_0x153B.md (IN PROGRESS)
6. ✅ BUTTONS_LED_FEEDBACK.md (3.5 KB - Protocol reference)
7. ✅ FIRMWARE_ANALYSIS_MASTER.md (Status tracker)
8. ✅ COMPLETE_BUTTON_SYSTEM_ANALYSIS.md (THIS FILE - Integration guide)

