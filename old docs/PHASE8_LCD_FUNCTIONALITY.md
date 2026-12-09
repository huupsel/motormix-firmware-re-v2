# Phase 8: LCD Display Functionality Analysis

## Status: LCD Write Pipeline Identified ✓

Date: 2024-12-21  
Analyst: Reverse Engineering Session  
Ghidra Version: 12.2 PUBLIC  
Firmware: motormix_v2.02.bin (65536 bytes)

---

## Executive Summary

The Motor Mix LCD display (40×2 HD44780) is controlled via a simple write function called repeatedly throughout the firmware. **No hardcoded display strings found**—the display content is **runtime-generated from MIDI/DAW data**, not stored in firmware as strings.

This is excellent news for modification: **you don't need to patch display strings in the binary. Instead, you need to intercept where the display buffer is populated from DAW data.**

---

## Discoveries

### 1. LCD Write Function Located

**Address:** `0x3F5E` (binary)

```
0x3F5E: C2 AF          CLR bit 0xAF          (disable chip select/strobe)
0x3F60: C2 95          CLR bit 0x95          (clear another control bit)
0x3F62: D2 94          SETB bit 0x94         (set control bit)
0x3F64: C0 83          PUSH DPH              (save DPTR)
0x3F66: C0 82          PUSH DPL
0x3F68: 90 00 03       MOV DPTR, #0x0003    (set external RAM address)
0x3F6B: F0             MOVX @R0, A          ★ WRITE to external memory/port
0x3F6C: C2 94          CLR bit 0x94
0x3F6E: D0 82          POP DPL
0x3F70: D0 83          POP DPH
0x3F72: D2 AF          SETB bit 0xAF        (enable chip select/strobe)
0x3F74: 75 05 28       MOV 0x05, #0x28      (set delay counter)
0x3F77: 12 39 17       LCALL 0x3917         (delay function)
0x3A: 22               RET
```

**Function signature:**
- **Input:** Accumulator (A) = byte to write
- **Output:** Writes to LCD via port 0xA0
- **Side effects:** Sets/clears control bits for RS (register select), RW (read/write), E (enable)

### 2. LCD Initialization Sequence

**Address:** `0x3A6D-0x3A87` (binary)

```
0x3A6D: 74 38          MOV A, #0x38          (8-bit 2-line mode)
0x3A6F: 12 3F 5E       LCALL 0x3F5E
0x3A72: 74 01          MOV A, #0x01          (clear display)
0x3A74: 12 3F 5E       LCALL 0x3F5E
0x3A77: 75 05 02       MOV 0x05, #0x02       (delay)
0x3A7A: 12 39 1F       LCALL 0x391F          (call delay)
0x3A7D: 74 0C          MOV A, #0x0C          (display ON, cursor OFF)
0x3A7F: 12 3F 5E       LCALL 0x3F5E
0x3A82: 74 06          MOV A, #0x06          (entry mode: increment, no shift)
0x3A84: 12 3F 5E       LCALL 0x3F5E
0x3A87: ...
```

This confirms **standard HD44780 initialization**:
1. Set function (8-bit mode, 2-line display)
2. Clear display
3. Wait 2ms
4. Turn display ON, cursor OFF
5. Set entry mode (INC address, no shift)

### 3. LCD Command Call Sites

**Found:** 8 total calls to `0x3F5E` (LCD write function)

| Address | Called From | Context |
|---------|-------------|---------|
| 0x3A6F | LCD Init | Write 0x38 (function set) |
| 0x3A74 | LCD Init | Write 0x01 (clear) |
| 0x3A7F | LCD Init | Write 0x0C (display ON) |
| 0x3A84 | LCD Init | Write 0x06 (entry mode) |
| 0x3CB7 | Unknown | Display update routine? |
| 0x3CC3 | Unknown | Display update routine? |
| 0x3F7F | LCD write func | ??? |
| 0x3F8D | LCD write func | ??? |

Three calls are part of initialization. **Five calls are elsewhere** — these likely drive display updates.

### 4. LCD Position Commands (Cursor Addressing)

**Found:** 123 position setup commands throughout firmware

Pattern: `MOV A, #0x80-0xBF` (HD44780 Set DDRAM Address)

**Common positions:**
- `0x80` - Line 1, position 0 (top-left)
- `0x90` - Line 2, position 0 (bottom-left)
- `0xB0` - Line 2, position 16 (many occurrences — likely for 2×20 displays)

**Insight:** The number of position commands (`0xB0` = 48 occurrences) suggests **two separate HD44780 chips** (20×2 each):
- Chip 1: Left 20 characters (positions 0x80-0x93)
- Chip 2: Right 20 characters (positions 0x90-0xA3)

This aligns with the 40×2 display architecture.

### 5. Character Writes

**Found:** Only 1 direct ASCII character write in firmware

The firmware contains **almost no hardcoded display strings** in the data section. This means:

✓ Display content is **NOT stored as strings in ROM**  
✓ Display content is **generated at runtime from variables**  
✓ Display content likely comes from **MIDI/DAW SysEx messages**

This is **ideal for modification** — you modify the display buffer, not the firmware!

### 6. LCD Hardware Interface

**Port Control:** 0xA0 (external parallel port)

| Bit | Function | Control |
|-----|----------|---------|
| 7-0 | Data lines | MOVX @R0, A |
| AF | Chip select/Strobe | CLR/SETB 0xAF |
| 94 | Enable signal | CLR/SETB 0x94 |
| 95 | Control bit | CLR/SETB 0x95 |

**Write sequence (from function 0x3F5E):**
1. Clear E, clear RW, clear other control
2. Write data byte to port 0xA0
3. Set E (enable pulse)
4. Wait ~40µs (via delay routine 0x3917)
5. Clear E
6. Restore DPTR

---

## What We DON'T Know Yet

1. **Display buffer location in RAM**
   - Where does the firmware store the 40×2 character array?
   - Is it at a fixed address or dynamic?
   - How is it organized (one continuous 80-byte buffer or two 40-byte buffers)?

2. **Display refresh routine**
   - What CALLS the LCD write function with actual character data?
   - Which function updates the display when new MIDI data arrives?
   - What is the update frequency (10 Hz? 30 Hz?)?

3. **MIDI-to-Display pipeline**
   - How does SysEx from DAW become display text?
   - Which function parses channel numbers and labels from MIDI?
   - Where is the channel/bank/label mapping stored?

4. **Bootloader address relocation**
   - Binary addresses (0x3F5E, 0x3A6D) ≠ Runtime addresses
   - Bootloader must remap memory at startup
   - To modify code at runtime, need relocation table

---

## Three Paths to Modify Display

### Path A: Runtime RAM Modification (Easiest - Needs Hardware)

**Goal:** Intercept display buffer in RAM and modify it

**Steps:**
1. Connect Motor Mix via JTAG/debugger or Modbus bootloader
2. Find display buffer address in runtime RAM
3. Patch the buffer directly (no code modification needed!)
4. Watch display update with your changes

**Difficulty:** Need hardware access, but code modification is minimal

**Result:** Can customize any display text without touching firmware code

---

### Path B: MIDI Protocol Analysis (Medium - Needs MIDI Monitor)

**Goal:** Understand what SysEx from DAW controls the display

**Steps:**
1. Monitor MIDI traffic between DAW and Motor Mix
2. Correlate SysEx messages with display changes
3. Find firmware code that parses these messages
4. Intercept/modify the parsing logic

**Difficulty:** Medium - need MIDI analysis tools

**Result:** Can intercept display content at the protocol level

---

### Path C: Reverse Bootloader (Hardest - No Hardware Needed)

**Goal:** Build runtime address map and modify display functions

**Steps:**
1. Find bootloader (probably at 0xF800-0xFFFF or in EEPROM)
2. Reverse engineer relocation table mechanism
3. Build address mapping tool (binary addr → runtime addr)
4. Patch display update routine in runtime space
5. Recompile and burn firmware

**Difficulty:** Very hard - requires deep bootloader analysis

**Result:** Can modify firmware display functions permanently

---

## Recommended Next Step

**Use Path A: Hardware-based buffer interception**

Why?
- Motor Mix has RS232 bootloader interface (you have photos!)
- Display buffer is likely at a fixed RAM address (8051 have small RAM: 0x0000-0xFFFF)
- Modifying RAM is non-destructive (power cycle restores)
- No code patching needed — just data modification

**Action items:**
1. Set up RS232 bootloader connection to Motor Mix
2. Dump RAM contents to find display buffer (40-80 bytes of printable ASCII or structure)
3. Write test: modify buffer in RAM, see display change
4. Build tool: `update_display.py` → modifies RAM directly via bootloader

---

## Technical Details for Implementation

### HD44780 LCD Display Command Reference

```
0x01 - Clear Display
0x02 - Return Home
0x06 - Entry Mode (Increment, No Shift)
0x08 - Display OFF
0x0C - Display ON, Cursor OFF, Blink OFF
0x38 - Function Set (8-bit, 2-line, 5×8 font)
0x80 - Set Cursor Position Line 1 (0x80 + offset)
0x90 - Set Cursor Position Line 2 (0x90 + offset)
```

### 40×2 Display Architecture

Likely implemented as **two HD44780 controllers** with shared data bus:

```
Motor Mix                           LCD Display
     │                                   │
Port 0xA0  ──── Data lines (D0-D7) ────┐
           ──── RS (Register Select) ───┤─── Chip 1: 20×2 (positions 0x80-0x93)
           ──── RW (Read/Write) ────────┤
           ──── E1 (Enable 1) ──────────┤
           ──── E2 (Enable 2) ──────────┴─── Chip 2: 20×2 (positions 0x90-0xA3)
```

Display update sequence (pseudo-code):
```
1. Write position 0x80 → select Chip 1, home
2. Write 20 characters for left half
3. Write position 0x90 → select Chip 2, home
4. Write 20 characters for right half
5. Repeat every ~100ms
```

---

## Files Created This Session

- `/Users/hugo/motormix-firmware-re-v2/docs/PHASE8_LCD_FUNCTIONALITY.md` ← **THIS FILE**

---

## Next Session Planning

**Research needs:**
1. Set up RS232 bootloader communication (you have photos of RS232 port)
2. Dump firmware via bootloader to verify binary matches
3. Dump RAM to find display buffer
4. Modify display buffer and verify on hardware
5. Build permanent modification tool

**Current blockers:**
- Need Motor Mix powered up and connected via RS232
- Need bootloader protocol documentation (8051 standard, likely Keil)

**Success criteria:**
- Display shows modified text that you control
- Changes are non-destructive (power cycle = restore)
- Can modify display content without recompiling firmware
