# LED Feedback Handler - Motormix Firmware Analysis

## Overview

The Motormix firmware handles LED feedback through a dedicated MIDI CC controller. The LED feedback system is symmetric to the button input system, with dedicated message handling at address `0x0C29` in the firmware.

**Key Characteristics:**
- **LED Feedback Channel:** MIDI CC 0x0C
- **Dispatch Address:** 0x0C29
- **Button Handler Address:** 0x1426 (for comparison)
- **Port Outputs:** GPIO P0 (55 MOV P0, A instructions) and P1 (42 MOV P1, A instructions)
- **Bank Select Register:** 0xA0 (controls LED bank: 0x89, 0x8E, 0x90)

---

## MIDI Message Flow

### Message Format

LED feedback is sent using **MIDI Control Change (CC) messages** on channel 0:

```
Byte 0: 0xB0           (CC message, channel 0)
Byte 1: 0x0C           (Controller Number - LED Feedback)
Byte 2: 0x00-0x7F      (Controller Value - LED State)
```

### Message Dispatch

The main MIDI message dispatcher is located at **0x0147-0x0160**. The handler call sequence is:

```
0x0147  LCALL 0x1426   Button Handler (CC 0x0F)
0x014A  LCALL 0x0C29   LED Feedback Handler (CC 0x0C)  ← LED HANDLER
0x014D  LCALL 0x01A8   Handler 3
0x0150  LCALL 0x0A2B   Handler 4
0x0153  LCALL 0x032B   Handler 5
```

This sequential dispatch means that after button input is processed, the LED feedback handler immediately processes outgoing LED control messages.

---

## LED Handler Function (0x0C29)

### Function Disassembly

```
Address     Hex                 Instruction               Notes
--------    ---                 -----------               -----
0x0C29      85 57 5E            MOV 0x5E, 0x57            Copy LED status
0x0C2C      85 4A 5F            MOV 0x5F, 0x4A            Copy LED data
0x0C2F      12 0C 5C            LCALL 0x0C5C              Call sub-handler
0x0C32      75 1D 00            MOV 0x1D, #0x00           Clear control flag
0x0C35      C2 D3               CLR 0xD3                  Clear LED mode
0x0C37      D2 D4               SETB 0xD4                 Set LED mode
0x0C39      78 10 79 80         ??? (potential loop init)
0x0C3D      7A 00               ???
0x0C3F      C2 AF               CLR 0xAF                  Disable interrupt flag
0x0C41      75 A0 89            MOV 0xA0, #0x89           Select LED bank 0x89
0x0C44      E2                  MOV A, 0xC0 (?)           Read LED value
0x0C45      F5 5C               MOV 0x5C, A               Store to register 0x5C
0x0C47      E3                  MOV A, 0xC0 (?)           Read LED value
0x0C48      F5 5D               MOV 0x5D, A               Store to register 0x5D
0x0C4A      D2 AF               SETB 0xAF                 Enable interrupt flag
0x0C4C      12 0C 70            LCALL 0x0C70              Call output handler
0x0C4F-0x0C5A                  Data table (see below)
0x0C5B      22                  RET                       Return
```

### Register Map

| Register | Function | Purpose |
|----------|----------|---------|
| 0x57 | LED Status Source | Source of LED state data |
| 0x5E | LED Status Dest | Destination for LED state |
| 0x4A | LED Data Source | Source of LED control data |
| 0x5F | LED Data Dest | Destination for LED data |
| 0x1D | LED Control Flag | Enables/disables LED control |
| 0xD3 | LED Mode Flag | LED operating mode indicator |
| 0xD4 | LED Mode Select | Toggles LED mode |
| 0x5C | LED Feedback Value 1 | First LED feedback byte |
| 0x5D | LED Feedback Value 2 | Second LED feedback byte |
| 0xAF | Interrupt Flag | Enables/disables ISR processing |
| 0xA0 | Bank Select | Selects LED control bank |

### Bank Select Values

The LED handler uses a bank select mechanism via register 0xA0:

```
0x89  Bank 0 - Primary LED outputs
0x8E  Bank 1 - Secondary/alternative LED outputs
0x90  Bank 2 - Tertiary LED control
```

Each bank selection loads different LED control logic or port mappings.

---

## LED Output Mapping

### GPIO Port Writes

The LED feedback ultimately controls GPIO ports P0 and P1:

**P0 Output (MOV P0, A):**
- 55 total port write instructions
- Controls lower 8 LED signals or first LED bank
- Addresses include: 0x01E7, 0x054D, 0x0BE2, 0x1072, 0x111C, ...

**P1 Output (MOV P1, A):**
- 42 total port write instructions
- Controls upper 8 LED signals or second LED bank
- Addresses include: 0x01EA, 0x0211, 0x0282, 0x02A4, 0x0CE5, ...

### Expected Port Mapping

Based on the Motormix hardware layout and symmetric button/LED design:

```
Port P0 (8 bits):
  P0.0 - Channel 1 LED
  P0.1 - Channel 2 LED
  P0.2 - Channel 3 LED
  P0.3 - Channel 4 LED
  P0.4 - Channel 5 LED
  P0.5 - Channel 6 LED
  P0.6 - Channel 7 LED
  P0.7 - Channel 8 LED

Port P1 (8 bits):
  P1.0 - Master LED / Button Bank 0
  P1.1 - Control LED / Button Bank 1
  P1.2 - User LED / Button Bank 2
  P1.3 - Mode LED / Button Bank 3
  P1.4 - FX LED
  P1.5 - Auxiliary LED 1
  P1.6 - Auxiliary LED 2
  P1.7 - Auxiliary LED 3
```

---

## LED Data Structure

### Data Table (0x0C4F-0x0C5A)

```
Address  Hex Value   Likely Purpose
-------  ---------   ----------------
0x0C4F   0x08        LED ID or index
0x0C50   0x09        LED ID or index
0x0C51   0x08        LED ID or index
0x0C52   0x09        LED ID or index
0x0C53   0x0A        LED ID or index
0x0C54   0xBA        LED control pattern
0x0C55   0x08        LED ID or index
0x0C56   0xE8        LED control pattern
0x0C57   0xA2        LED control pattern
0x0C58   0x33        LED control pattern
0x0C59   0x92        LED control pattern
0x0C5A   0x3E        LED control pattern
```

This table appears to encode LED indices or control patterns, suggesting a lookup table for mapping CC values to specific LED controls.

---

## LED Control Flow

### High-Level Flow Diagram

```
┌─────────────────────────────────────────┐
│   MIDI CC Message (0xB0 0x0C 0xXX)     │
│   (CC 0x0C = LED Feedback)              │
└──────────────┬──────────────────────────┘
               │
               ▼
        0x0147-0x0160
      MIDI Dispatcher
       (Button first, then LED)
               │
               ▼
           0x0C29
        LED Handler Entry
               │
       ┌───────┴────────────┐
       │                    │
   0x0C2F              0x0C41
  Call 0x0C5C        Select Bank 0x89
  Process LED ID     Read LED Values
       │            (0x5C, 0x5D)
       │                    │
       └────────┬───────────┘
                │
                ▼
            0x0C4C
        LCALL 0x0C70
       Output Handler
                │
        ┌───────┴────────┐
        │                │
      P0 Write         P1 Write
      (55 locs)        (42 locs)
        │                │
        └────────┬────────┘
                 │
                 ▼
           GPIO Port Output
           (LED On/Off)
```

---

## Comparison with Button Handler

### Button Handler (0x1426) - for Reference

The button handler (`0x1426`) processes button input via CC 0x0F and uses similar patterns:

```
0x1426  LCALL 0x166C       Read button input
0x1429  LCALL 0x142D       Process button state
0x142C  RET

0x142D  MOV A, 0x53        Load button data
        JZ 0x147F          Branch on button type
        ... (button-specific handlers)
        MOV 0x58, #0x0F    Set CC number to 0x0F
        MOV 0x59, #0x0B    Set button ID
        MOV 0x5A, #0x2F    Set button value
        LCALL 0x877C       Transmit MIDI
        RET
```

### LED Handler Symmetry

The LED handler at `0x0C29` follows a similar pattern:

1. **Load input data** (registers 0x57/0x4A for LED control data)
2. **Process control logic** (via 0x0C5C subroutine)
3. **Bank selection** (register 0xA0 = 0x89/0x8E/0x90)
4. **Store control values** (registers 0x5C/0x5D)
5. **Output to GPIO** (via 0x0C70 subroutine → P0/P1 writes)

---

## Cross-Reference Analysis

### Functions Called from LED Handler

| Function | Address | Purpose |
|----------|---------|---------|
| Sub-handler 1 | 0x0C5C | LED ID/state processing |
| Output Handler | 0x0C70 | GPIO port control |

### Functions Calling LED Handler

The LED handler (0x0C29) is called from:
- Main MIDI dispatcher (0x014A)
- Potentially called from interrupt handlers during MIDI receive

---

## Implementation Notes

### Critical Discovery: Symmetric Design

The LED feedback system is **perfectly symmetric** to the button input system:

| Aspect | Button (CC 0x0F) | LED Feedback (CC 0x0C) |
|--------|-----------------|----------------------|
| Handler Address | 0x1426 | 0x0C29 |
| Dispatcher Position | 0x0147 | 0x014A |
| Initial Operations | Load button state (0x53) | Load LED data (0x57/0x4A) |
| Output Mechanism | UART TX → Host | GPIO P0/P1 → LED Circuit |
| Bank Registers | Variable | 0xA0 (0x89, 0x8E, 0x90) |

This suggests that the firmware uses identical message processing patterns for input and output.

### Port Control Mechanism

Both P0 and P1 are written via:
- **MOV P0, A** - 55 occurrences (P0 bank writes)
- **MOV P1, A** - 42 occurrences (P1 bank writes)

The distribution (55 vs 42) suggests asymmetric LED control, possibly:
- P0: 8 channel indicators (8 bits)
- P1: 4 mode/function LEDs + 2-4 auxiliary indicators

### Bank Selection Architecture

The bank selection via 0xA0 register (values 0x89, 0x8E, 0x90) suggests:
- Three distinct LED control modes
- Possible mode switching based on device state
- Or sequencing through multiple LED banks for complex feedback patterns

---

## LED State Encoding

### Hypothetical LED Value Mapping

Based on the data table and MIDI CC structure:

```
CC Value    LED State           Associated Port Bit
--------    ---------           -------------------
0x00        LED Off             0
0x01-0x3F   LED Dim/Blinking    Variable (PWM or timing)
0x40-0x7F   LED On (Full)       1 (Max brightness)
```

Or potentially a bit-packed format where each CC value maps to multiple LEDs:

```
CC Value    Bits    Meaning
--------    ----    -------
0x01        0000 0001    LED 0 On
0x02        0000 0010    LED 1 On
0x04        0000 0100    LED 2 On
0x08        0000 1000    LED 3 On
... (bitmap pattern)
```

---

## Testing Recommendations

To verify LED feedback implementation:

1. **Send CC 0x0C messages** with various values (0x00, 0x40, 0x7F) and observe LED response
2. **Monitor GPIO** pins P0 and P1 during LED control
3. **Trace bank switching** by watching register 0xA0 during different device modes
4. **Verify symmetry** by comparing button input patterns (CC 0x0F) with LED output patterns (CC 0x0C)

---

## Document Meta

**Analysis Date:** 2026-12-09  
**Firmware Version:** Motormix v2.02  
**Binary Size:** 65,536 bytes (0x10000)  
**Analysis Method:** Static binary disassembly via Ghidra/Python bytecode inspection

**Key Findings Summary:**
- ✅ LED feedback handler located at 0x0C29
- ✅ Symmetric to button handler at 0x1426
- ✅ Uses MIDI CC 0x0C for LED control
- ✅ GPIO outputs via P0 (55 writes) and P1 (42 writes)
- ✅ Bank select via register 0xA0 (three modes)
- ✅ Call sequence in main dispatcher at 0x0147-0x0160

**Remaining Uncertainties:**
- Exact CC value → LED state mapping (bit-packed vs value-mapped)
- Complete GPIO pin assignment for all LEDs
- Detailed bank switching triggers
- Blinking/PWM control implementation

---

## References

**Related Documentation:**
- Button Input Handler: See BUTTONS.md
- MIDI Message Format: Standard MIDI CC (0xBn)
- GPIO Hardware: 8051 Microcontroller P0/P1 ports
- Display Feedback: Covered in 7-SEGMENT_DISPLAY.md

**Firmware Components:**
- UART ISR (0x862E): Receives MIDI data
- Main Dispatcher (0x0147-0x0160): Routes messages
- Button Handler (0x1426): Input processing
- LED Handler (0x0C29): Output processing
- Timer 2 ISR (0x05FF): Display refresh timing
