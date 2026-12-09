# Port Reader 1 Analysis (0x1551)

## Overview
**Function Address:** 0x1551  
**Purpose:** GPIO port reader for button inputs  
**Input Buffer:** RAM 0x38-0x40 (9 bytes of raw port data)  
**Output Buffer:** RAM 0x2C-0x34 (processed button states)  
**Button Capacity:** 72 inputs (9 bytes × 8 bits)

---

## Key Findings

### 1. Function Purpose
Reads GPIO port data for 72 button inputs across the entire Motormix surface.

### 2. GPIO Port Identification
- **Input Buffer:** RAM 0x38-0x40 (9 bytes of raw port data from GPIO)
- **Output Buffer:** RAM 0x2C-0x34 (processed button states for handler)
- **Processing:** Inverts bits to convert active-LOW GPIO logic to active-HIGH logic

### 3. Bit Masking Operations

#### Inversion Logic
```
XRL A, #0xFF  → Inverts all bits
```

**Example conversions:**
- GPIO Input 0x00 → Output 0xFF (all buttons pressed)
- GPIO Input 0xFF → Output 0x00 (no buttons pressed)
- Mixed input (0x7F) → Mixed output (0x80)

#### Special Cases
- Reserved values 0x03 and 0x04 have special handling
- Suggests some GPIO bits are reserved or have special meaning

### 4. Return Value Meaning

**Primary Return (Bit 0x1B):** Set if ANY button is active  
**Secondary Return (Bit 0x97):** Final result via Carry flag  

**Output Array (RAM 0x2C-0x34):** Contains individual button states for each of 9 GPIO bytes

### 5. Button Distribution

Based on 72-input capacity:
- **40 buttons:** Channel strip buttons (5 per channel × 8 channels)
- **16 buttons:** Side buttons (8 left + 8 right)
- **11 buttons:** Global buttons (7 left + 4 right)
- **5 bits:** Reserved/special functions

---

## Disassembly Details

```
0x1551: MOV DPTR, #0x38          Load input buffer address (0x38)
0x1554: MOVX A, @DPTR            Read GPIO port data
0x1555: XRL A, #0xFF             Invert bits (active-LOW → active-HIGH)
0x1557: MOV @R1, A               Store result
0x1558: INC DPTR                 Move to next byte
0x1559: INC R1                   
0x155A: ...                      Repeat for 9 bytes
```

Each byte is independently read, inverted, and stored.

---

## GPIO Port Mapping

| Byte Offset | RAM Address | GPIO Bits | Button Count | Function |
|-----------|-----------|-----------|-----------|-----------|
| 0 | 0x2C | 7:0 | 8 | Channel strip byte 1 (buttons 0-7) |
| 1 | 0x2D | 7:0 | 8 | Channel strip byte 2 (buttons 8-15) |
| 2 | 0x2E | 7:0 | 8 | Channel strip byte 3 (buttons 16-23) |
| 3 | 0x2F | 7:0 | 8 | Channel strip byte 4 (buttons 24-31) |
| 4 | 0x30 | 7:0 | 8 | Channel strip byte 5 (buttons 32-39) |
| 5 | 0x31 | 7:0 | 8 | Left-side buttons (buttons 40-47) |
| 6 | 0x32 | 7:0 | 8 | Right-side buttons (buttons 48-55) |
| 7 | 0x33 | 7:0 | 8 | Global-left buttons (buttons 56-62) + 1 reserved |
| 8 | 0x34 | 7:0 | 8 | Global-right buttons (buttons 63-66) + 5 reserved |

---

## Relationship to Button Handler

**Flow:**
1. Port Reader 1 (0x1551) reads GPIO inputs → 9-byte array at 0x2C-0x34
2. Button Handler #1 (0x1426) reads this array
3. Handler processes bits and generates MIDI output on CC 0x49

**Next Steps:** 
- Cross-reference with Port Reader 2 (0x153B) and 3 (0x14E5)
- Determine if they read the same ports or different GPIO banks
- Map individual bits to physical button names

---

## Technical Notes

- **Active-LOW Convention:** GPIO ports use active-LOW logic (pressed = 0, released = 1)
- **Inversion:** 0xFF XOR converts to active-HIGH (pressed = 1, released = 0)
- **Performance:** Loop-based byte processing is efficient for 9-byte array
- **Debouncing:** No debounce in port reader; handled by Button Handler #1

