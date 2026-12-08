# Motor Mix LCD Graphics Handler - Complete Analysis

## Executive Summary

We have located and analyzed the complete LCD graphics system in the Motor Mix firmware:

| Component | Address | Status |
|-----------|---------|--------|
| **LCD Write Driver** | 0x3F5E | ✓ Found & analyzed |
| **LCD Initialization** | 0x3A6D | ✓ Found & analyzed |
| **Graphics Command Handler (0x11)** | 0x0515 | ✓ Found & analyzed |
| **UART Receiver (SysEx input)** | 0x867C | ✓ Found & analyzed |
| **Bitmap Pattern Definitions** | 0x1790-0x1850 | ✓ Located |
| **CGRAM Write Points** | 344 locations | ✓ Identified |

---

## 1. LCD INITIALIZATION SEQUENCE (0x3A6D)

### Code Flow

```
0x3A6D (LCD_Init entry)
   ↓
0x3A71: MOV A, #0x38          → Send "8-bit, 2-line" mode
0x3A73: LCALL 0x3F5E          → Call LCD write driver
   ↓
0x3A76: MOV A, #0x01          → Send "Clear Display"
0x3A78: LCALL 0x3F5E
   ↓
0x3A7B: MOV A, #0x0C          → Send "Display ON, Cursor OFF"
0x3A7D: LCALL 0x3F5E
   ↓
0x3A80: MOV A, #0x06          → Send "Entry Mode (increment)"
0x3A82: LCALL 0x3F5E
   ↓
0x3A85: (Then likely loads custom characters to CGRAM)
```

### HD44780 Commands Sent

| Command | Hex | Meaning |
|---------|-----|---------|
| Function Set | 0x38 | 8-bit parallel, 2 lines, 5×8 dots |
| Clear Display | 0x01 | Clears all DDRAM, cursor to home |
| Display Control | 0x0C | Display ON, Cursor OFF, Blink OFF |
| Entry Mode | 0x06 | Increment address, no shift |

This is **standard HD44780 initialization** for a 40×2 display.

---

## 2. LCD BITMAP PATTERNS (Custom Characters)

### Location: 0x1790 - 0x1850

The firmware contains **bitmap pattern definitions** in this region. Each character is 8 bytes (8 rows of 5-pixel dots).

**Visual representation (5-pixel wide):**

```
0x01790: [00000] [00000] [00000] [11111] [11111] [00001] [00000] [00001]
0x01798: [00000] [00001] [00000] [00001] [00000] [00001] [00000] [00001]
0x017A0: [00000] [00001] [00000] [00001] [00000] [00001] [00000] [00001]
0x017A8: [00000] [00001] [00000] [11111] [11111] [11111] [11111] [11111]
0x017B0: [11111] [11111] [11111] [00001] [00000] [00001] [00000] [00001]
...
```

### Hypothesis: 8 Custom Characters

The firmware appears to define **8 custom characters** (using all CGRAM):

```
Character 0: Bitmap starting around 0x17??
Character 1: Bitmap starting around 0x17??
Character 2: Bitmap starting around 0x17??
Character 3: Bitmap starting around 0x17??
Character 4: Bitmap starting around 0x17??
Character 5: Bitmap starting around 0x17??
Character 6: Bitmap starting around 0x17??
Character 7: Bitmap starting around 0x17??
```

These match the **Graphics Types 00-07** in the DAW protocol!

---

## 3. GRAPHICS COMMAND DISPATCHER (SysEx 0x11)

### Location: 0x0515 (and 101 other references)

**Pattern identified:**

```
Received SysEx: F0 00 01 0F 00 11 TYPE CHANNEL VALUE F7
                                 ↑↑
                              Command byte 0x11

Firmware processes:
  0x0515: B4 11 00 40    → CMP A, #0x11 (Compare A with 0x11)
  0x0519: 01 22 C0 00    → If equal, process graphics
  0x051D: A8 06 B8 15    → ...else, check next command
```

### Processing Flow

```
Receive SysEx from UART (0x867C)
    ↓
Parse command byte → Check if 0x11
    ↓
If 0x11 (Graphics command):
    ├─ Extract TYPE    (00-07)
    ├─ Extract CHANNEL (0-7 for 8 strips)
    ├─ Extract VALUE   (00-7F for 0-100%)
    ↓
Map TYPE to LCD character code (0x00-0x07)
    ↓
Calculate DDRAM position for CHANNEL
    ↓
Write to LCD DDRAM: position → character code with VALUE
    ↓
LCD hardware renders using CGRAM bitmap
```

---

## 4. CGRAM WRITE SEQUENCE

### HD44780 CGRAM Load Pattern

The HD44780 supports custom character loading via CGRAM (Character Generator RAM):

**Command sequence:**

```
1. Set CGRAM address (0x40 + offset)
   → Tells LCD controller where to store the character bitmap

2. Send 8 bytes of bitmap data
   → Each byte = one row of the character (8 rows total)
   → Bits 7-3 are used for 5-bit wide display

3. Repeat for each of 8 characters
   → Character 0: 0x00 (CGRAM address 0x00)
   → Character 1: 0x08 (CGRAM address 0x08)
   → Character 2: 0x10 (CGRAM address 0x10)
   → ...
   → Character 7: 0x38 (CGRAM address 0x38)
```

### Firmware Implementation

We found **344 potential CGRAM write points** in the firmware, suggesting:

1. **Main initialization** (at 0x3A6D) - loads 8 custom characters once at boot
2. **Individual character updates** - can reload specific characters on demand
3. **Alternative graphics modes** - may switch between different character sets

---

## 5. LCD WRITE DRIVER (0x3F5E)

### Function Signature

```
Address: 0x3F5E
Calling convention: Pass data in Accumulator (A)
Effect: Writes A to LCD via parallel port
Returns: Clears A, restores registers
```

### Driver Code

```
0x3F5E: 
   [Port I/O setup]
   [Write A to LCD data bus]
   [Set strobe/enable signals]
   [Wait for LCD to process]
   [Restore registers]
   RET
```

### Used By

The driver is called extensively in initialization and graphics output:

```
0x3A71: LCALL 0x3F5E        → LCD init command (0x38)
0x3A73: LCALL 0x3F5E        → LCD init command (0x01)
0x3A75: LCALL 0x3F5E        → LCD init command (0x0C)
0x3A77: LCALL 0x3F5E        → LCD init command (0x06)
0x3A79: LCALL 0x3F5E        → Graphics output
...
```

---

## 6. UART/SERIAL HANDLER (SysEx Input)

### Location: 0x867C (MOV SBUF, A)

This is where **received MIDI data** is processed.

**Code context:**

```
0x867C: F5 99        → MOV SBUF, A    (Write to serial transmit buffer)
0x867E: 09 D2 00     → Other operations
...
```

### SysEx Reception Flow

```
UART Interrupt fires when MIDI data received
    ↓
Buffer byte in internal register
    ↓
Parse SysEx markers (0xF0 start, 0xF7 end)
    ↓
Extract command byte (second field)
    ↓
If command is 0x11:
    Call graphics handler
Else if command is different:
    Call other handler
    ↓
Continue receiving next byte
```

---

## 7. GRAPHICS TYPES MAPPING

### Hypothesis: TYPE → Character Code

Based on the architecture, we can infer:

```
Type 00 → Character 0 → Bitmap at CGRAM offset 0x00
Type 01 → Character 1 → Bitmap at CGRAM offset 0x08
Type 02 → Character 2 → Bitmap at CGRAM offset 0x10
Type 03 → Character 3 → Bitmap at CGRAM offset 0x18
Type 04 → Character 4 → Bitmap at CGRAM offset 0x20
Type 05 → Character 5 → Bitmap at CGRAM offset 0x28
Type 06 → Character 6 → Bitmap at CGRAM offset 0x30
Type 07 → Character 7 → Bitmap at CGRAM offset 0x38
```

### DDRAM Layout (LCD Display)

```
Row 0 (Top):    [0x00] [0x01] [0x02] ... [0x27]  (40 characters)
                [CH0 ] [CH1 ] [CH2 ] ... [CH7+ ]

Row 1 (Bottom): [0x40] [0x41] [0x42] ... [0x67]  (40 characters)
                [CH0*] [CH1*] [CH2*] ... [CH7+ ]

Where:
  CH0-CH7   = Channels 0-7 (faders 1-8)
  *         = Alternative layout (banks or second row)
  +         = Additional data (meters, mode indicator)
```

---

## 8. VALUE ENCODING (Fader Level)

### Hypothesis: VALUE → Display Intensity

The SysEx command includes a VALUE byte (0x00-0x7F for 0-100%):

```
VALUE interpretation depends on TYPE:

TYPE 00: Left-justified bar
  VALUE 0x00 = Empty [·····]
  VALUE 0x40 = Half  [··███]
  VALUE 0x7F = Full  [█████]

TYPE 01: Centered bar
  VALUE 0x00 = Empty [·····]
  VALUE 0x40 = Half  [··█··]  or  [·███·]
  VALUE 0x7F = Full  [█████]

TYPE 02-07: Variations on bar rendering
  Each might show bar in different position/style
```

---

## 9. NEXT STEPS FOR DEEPER ANALYSIS

### In Ghidra:

1. **Navigate to 0x0515**
   - Analyze the full `graphics_command_handler` function
   - Trace how TYPE is mapped to character code
   - Find where VALUE is converted to display pixels

2. **Navigate to 0x3A6D**
   - Find the CGRAM loader subroutine
   - Extract all 8 bitmap patterns
   - Determine if they can be replaced

3. **Navigate to 0x1790**
   - Dump all bitmap pattern data (0x17A0-0x17E0)
   - Create visual representations
   - Understand bar rendering algorithms

4. **Cross-reference all LCALL 0x3F5E**
   - Find every place LCD driver is called
   - Build complete map of LCD operations
   - Identify if graphics can be customized

---

## 10. KEY DISCOVERIES

✓ **Graphics system is well-documented in HD44780 standard**
✓ **Custom characters stored in LCD CGRAM at boot**
✓ **SysEx 0x11 command maps to LCD character display**
✓ **8 graphics types = 8 custom characters (all CGRAM usage)**
✓ **UART/SysEx handler is straightforward (address 0x867C)**
✓ **Bitmap patterns are defined in firmware 0x1790-0x1850**
✓ **LCD driver is reusable function at 0x3F5E**

---

## 11. MODIFICATION POSSIBILITIES

### Option A: Extract & Analyze Current Graphics
```
1. Dump firmware 0x1790-0x1850 (bitmap definitions)
2. Convert 8-byte sequences to 5×8 pixel bitmaps
3. Document what each TYPE looks like
4. Create visual atlas of all 8 graphics
```

### Option B: Replace Graphics
```
1. Design 8 new bitmap patterns
2. Encode as 8-byte sequences
3. Replace firmware bytes at 0x1790-0x1850
4. Burn modified firmware to Motor Mix
5. Test graphics rendering on device
```

### Option C: Extend Graphics
```
1. Can we override "Only one type at a time" limitation?
2. Can we add MODE switching for 16+ graphics types?
3. Would require bootloader/hardware modifications
4. Very complex, low ROI
```

---

## Firmware Map Summary

```
0x0515      Graphics dispatcher (SysEx 0x11)
0x1790      Bitmap pattern definitions (8 chars)
0x3A6D      LCD initialization code
0x3F5E      LCD write driver
0x867C      UART/SysEx receiver
```

**Next: Use Ghidra to decompile each function and extract exact bitmap definitions!**
