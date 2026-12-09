# 7-Segment Display (2-Digit LED Display)

## Hardware

- **Type:** 2-digit common-anode 7-segment LED display
- **Location:** Front panel, next to the push encoder
- **Display Format:** Decimal numbers (00-99)
- **Segments:** Standard 7-segment layout (a-g) + decimal point (optional)
- **Refresh:** Software controlled via Timer 2 ISR
- **Input:** Received data only (no feedback)

## Purpose

The 7-segment display shows:
- **Current encoder position** (from push encoder)
- **Menu selections** during firmware navigation
- **Parameter values** during editing
- **Status information** (device state, function mode)

## Display Format

```
 ┌─ a ─┐
 │     │
 f     b
 │     │
 ├─ g ─┤
 │     │
 e     c
 │     │
 └─ d ─┘
```

## Firmware Implementation

### 7-Segment Lookup Table

- **Location:** 0x0D9C in firmware ROM
- **Type:** Direct digit-to-pattern lookup table
- **Size:** At least 16 bytes (for digits 0-9 + special patterns)

#### Digit Patterns (from firmware analysis @ 0x0D9C)

Each pattern is encoded as one byte where each bit controls one segment:

**Note:** These patterns in the firmware appear to be sequential test patterns (0x01, 0x02, 0x04, etc.). 
The actual 7-segment digit patterns are likely different. Verification on real hardware needed.

| Digit | Hex | Binary | Segments | Note |
|-------|-----|--------|----------|------|
| 0 | 0x01 | 00000001 | a only | Test pattern |
| 1 | 0x02 | 00000010 | b only | Test pattern |
| 2 | 0x04 | 00000100 | c only | Test pattern |
| 3 | 0x08 | 00001000 | d only | Test pattern |
| 4 | 0x10 | 00010000 | e only | Test pattern |
| 5 | 0x20 | 00100000 | f only | Test pattern |
| 6 | 0x40 | 01000000 | g only | Test pattern |
| 7 | 0x80 | 10000000 | (reserved) | Test pattern |
| 8 | 0x30 | 00110000 | e + f | Test pattern |
| 9 | 0x31 | 00110001 | a + e + f | Test pattern |

**Actual digit patterns need verification** on hardware or in the DAW's display test mode.

### Data Flow

```
┌─────────────────────────────────────────────┐
│ Encoder Position Updated (RAM 0x50)         │
└─────────────┬───────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────┐
│ Timer 2 ISR @ 0x05FF (periodic refresh)     │
└─────────────┬───────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────┐
│ Read encoder position from RAM 0x50         │
│ (Range: 0x00 to 0x63 / 0 to 99)            │
└─────────────┬───────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────┐
│ Split into tens and ones digits             │
│ Using DIV A, B instruction (67 found)       │
│ Tens:  position / 10                        │
│ Ones:  position % 10                        │
└─────────────┬───────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────┐
│ Look up 7-segment patterns                  │
│ Pattern = Lookup_Table[digit]               │
│ Table address: 0x0D9C                       │
│ Instruction: MOVC A, @A+DPTR (87 found)    │
└─────────────┬───────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────┐
│ Store patterns in display RAM:              │
│ Tens digit  → Display Port (10s)            │
│ Ones digit  → Display Port (1s)             │
└─────────────┬───────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────┐
│ Display Hardware Shows Value (e.g., "42")   │
└─────────────────────────────────────────────┘
```

### RAM Storage

| RAM Address | Purpose | Reads | Writes |
|------------|---------|-------|--------|
| 0x50 | Encoder position (source) | 5 | 0 |
| 0x5C | Display tens digit | 40 | 24 |
| 0x59 | Display ones digit | 64 | 16 |
| 0x5B | Display auxiliary | 38 | 13 |

### RAM Storage

| RAM Address | Purpose | Reads | Writes | Total |
|------------|---------|-------|--------|-------|
| 0x50 | Encoder position (source) | 5 | 0 | 5 |
| 0x5C | Display tens digit | 40 | 24 | 64 |
| 0x59 | Display ones digit | 64 | 16 | 80 |
| 0x5B | Display auxiliary/mode | 38 | 13 | 51 |
| 0x58 | Display control/state | 36 | 37 | 73 |

### Timer 2 Interrupt Service Routine (ISR)

**Location:** 0x05FF

**Function:** Periodic display refresh and state management

**Operations (bytecode):**
```
ISR Entry (0x05FF):
  0x05FF: C0 D0        PUSH 0xD0         ; Save register D0
  0x0601: C0 E0        PUSH 0xE0         ; Save register E0
  0x0603: ...          ...               ; Display driver calls
  0x060X: D0 E0        POP  0xE0         ; Restore register E0
  0x060X: D0 D0        POP  0xD0         ; Restore register D0
  0x0607: C2 CF        CLR bit 0xCF      ; Clear interrupt flag
  0x0609: 32           RETI              ; Return from interrupt
```

**Calls:** Four state-dependent display handler functions:
- 0x064A: Display handler (checks encoder == 0x01)
- 0x0679: Display handler (checks encoder == 0x05)
- 0x06A4: Display handler (checks encoder == 0x04)
- 0x06CF: Display handler (checks encoder == 0x00)

Each handler examines RAM 0x50 and executes different display logic based on the encoder value.

**Refresh Rate:** Timer 2 period (dependent on timer configuration, likely 10-50 Hz)

### Display Driver Functions

Each display handler function:
1. Reads encoder position from RAM 0x50
2. Compares with previous value (RAM 0xF0)
3. If changed:
   - Splits into tens/ones
   - Looks up 7-segment patterns
   - Outputs to display hardware
4. Updates previous value

### Hardware Output

The display patterns are written to:
- **Port:** Likely a GPIO or memory-mapped I/O port
- **Register:** Possibly tied to Timer 2 or a dedicated display controller
- **Format:** Two consecutive bytes (tens digit, ones digit)

## Code Analysis

### Digit Conversion (DIV instruction)

The firmware uses 67 DIV A, B instructions throughout. For the display:

```
MOV A, 0x50       ; Load encoder position
MOV B, #10        ; Load divisor
DIV A, B          ; A = A / B (integer division)
                  ; B = A % B (remainder)

; Now: A = tens digit, B = ones digit
```

### Pattern Lookup (MOVC instruction)

The firmware uses 87 MOVC A, @A+DPTR instructions. For the display:

```
MOV A, tens       ; Load tens digit (0-9)
MOV DPTR, #0x0D9C ; Point to pattern table
MOVC A, @A+DPTR   ; A = Pattern_Table[digit]
                  ; Now A contains 7-segment pattern for tens

MOV A, ones       ; Load ones digit (0-9)
MOV DPTR, #0x0D9C ; Point to pattern table
MOVC A, @A+DPTR   ; A = Pattern_Table[digit]
                  ; Now A contains 7-segment pattern for ones
```

## Integration Notes

- **Synchronized with Encoder:** See [PUSH_ENCODER.md](../input-devices/PUSH_ENCODER.md)
- **Display updates** are automatic via Timer 2 ISR
- **No external clock needed** (driven by on-board timer)
- **Pattern table** can be modified to change digit appearance
- **Brightness control** likely via PWM or other timer mechanism

## To Modify

To change how the display shows values:
1. Modify the pattern table at 0x0D9C
2. Adjust the tens/ones conversion logic (DIV instruction usage)
3. Change display driver RAM addresses (0x5C, 0x59, 0x5B)
4. Recompile and test on hardware

## References

- **Timer 2 Configuration:** See hardware timer setup
- **Display Port Assignment:** Needs hardware schematic verification
- **Pattern Verification:** Compare with actual display output on hardware
