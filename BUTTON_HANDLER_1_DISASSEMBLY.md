# Button Handler #1 Disassembly (0x1426) - Detailed Analysis

## Overview

**Function:** 0x1426 - Button State Read & MIDI CC Transmission
**Called by:** Main loop (0x0147) when bit 0x1E is set
**Purpose:** Read button press/release from hardware and transmit MIDI CC 0x0F messages

---

## High-Level Flow

```
0x1426: ENTRY POINT
        │
        ├─→ 0x166C (Pre-processing?)
        └─→ 0x142D (Main button handler logic)
                │
                ├─→ Read flag from 0x53
                ├─→ Check bit 0x1A (button ready?)
                ├─→ Check bit 0x58 (mode flag)
                ├─→ Check bit 0x13 (secondary flag)
                ├─→ Check bit 0x0D (critical: active button indicator!)
                │
                ├─→ IF 0x0D SET:
                │   ├─→ LCALL 0x1551 (Get button state)
                │   ├─→ Build MIDI message:
                │   │   ├─ 0x58 ← 0x0F (CC number)
                │   │   ├─ 0x59 ← 0x0B (Button ID?)
                │   │   ├─ 0x5A ← 0x2F (Status byte)
                │   │   ├─ 0x5B ← [value from 0x6D] (Button value)
                │   │   └─ LCALL 0x877C (Send MIDI CC!)
                │   └─ CLR 0x1A (clear flag)
                │
                └─→ ELSE: Different processing path
```

---

## Detailed Disassembly & Annotation

### Entry Point (0x1426 - 0x142C)

```asm
0x1426: 12 16 6C    LCALL 0x166C         ; Pre-processing function
0x1429: 12 14 2D    LCALL 0x142D         ; ← MAIN HANDLER (see below)
0x142C: 22             RET                 ; Return to caller
```

**Purpose:**
- 0x166C: Likely initializes/prepares button scanning
- 0x142D: Contains the actual button state machine

---

### Main Handler (0x142D)

```asm
0x142D: E5 53       MOV A, 0x53          ; Load flag from address 0x53
0x142F: 54 02       ANL A, 0x02          ; Test bit 1 (mask: 0x02)
0x1431: 60 4C       JZ 0x147F            ; If bit NOT set → Jump to 0x147F

        ┌────────────────────────────────────┐
        │ PATH A: Bit 0x53.1 IS SET (0x1433) │
        └────────────────────────────────────┘

0x1433: 20 1A 01    JB 0x1A, 0x1437      ; If bit 0x1A SET → Continue
0x1436: 22             RET                 ; Otherwise return
                                           
0x1437: 30 58 33    JNB 0x58, 0x146D     ; If bit 0x58 NOT SET → Jump to 0x146D
                                           ; This splits into TWO sub-paths

        ┌────────────────────────────────────┐
        │ PATH A.1: Bit 0x58 IS SET (0x143A) │
        └────────────────────────────────────┘

0x143A: 30 13 01    JNB 0x13, 0x143E     ; If bit 0x13 NOT SET → Continue
0x143D: 22             RET                 ; Otherwise return
                                           
0x143E: 30 0D 06    JNB 0x0D, 0x1447     ; If bit 0x0D NOT SET → Jump to 0x1447
                                           ; (CRITICAL: This bit indicates active button!)
                                           
        ⭐ PATH A.1.1: Bit 0x0D IS SET - BUTTON PRESSED! ⭐
        ⭐ THIS IS WHERE THE MAGIC HAPPENS ⭐

0x1441: 12 15 51    LCALL 0x1551         ; Get button state/ID
0x1444: C2 1A       CLR 0x1A             ; Clear flag 0x1A
0x1446: 22             RET                 ; Return
```

**Critical Discovery:**
- **Bit 0x0D = "Button is active"** (pressed/released)
- When 0x0D is SET, function 0x1551 is called
- 0x1551 likely reads which button changed and from which port

---

### Bit 0x0D Not Set - Alternative Path (0x1447)

```asm
0x1447: E5 3A       MOV A, 0x3A          ; Load value from 0x3A
0x1449: 04             INC A                ; Increment A (A++)
0x144A: 60 03       JZ 0x144F            ; If A == 0 (wrap around) → Jump
0x144C: C2 1A       CLR 0x1A             ; Clear flag 0x1A
0x144E: 22             RET                 ; Return

        ┌─────────────────────────────────┐
        │ ELSE: Bit 0x0D NOT SET (0x144F) │
        └─────────────────────────────────┘

0x144F: E5 6D       MOV A, 0x6D          ; Load value from 0x6D
0x1451: B4 03 00    CJNE A, #0x03, 0x1454 ; Compare A with 0x03
```

**Purpose:**
- If bit 0x0D not set, this path handles debouncing or state validation
- Checks value at 0x3A (possibly debounce counter)
- Checks value at 0x6D (possibly button index or state)

---

### Path A.2: Bit 0x58 NOT Set (0x146D)

```asm
        ┌────────────────────────────────────┐
        │ PATH A.2: Bit 0x58 NOT SET (0x146D)│
        └────────────────────────────────────┘

        ⭐ THIS PATH BUILDS MIDI MESSAGE & SENDS IT! ⭐

0x146D: 74 B0       MOV A, #0xB0         ; Load 0xB0 (MIDI CC status)
0x146F: 45 4C       ORL A, 0x4C          ; OR with value at 0x4C (channel?)
0x1471: F5 58       MOV 0x58, A          ; Store in 0x58

0x1473: 75 59 49    MOV 0x59, #0x49      ; Store 0x49 in 0x59
0x1476: 75 5A 00    MOV 0x5A, #0x00      ; Store 0x00 in 0x5A
0x1479: 12 86 BF    LCALL 0x86BF         ; Call alternative dispatcher?

0x147C: C2 1A       CLR 0x1A             ; Clear flag 0x1A
0x147E: 22             RET                 ; Return
```

**KEY DISCOVERY:**
- **0x58** = MIDI Status byte (0xB0 = CC on channel 0)
- **0x59** = Some constant (0x49)
- **0x5A** = Some constant (0x00)
- **0x86BF** = Alternative transmission function (not 0x877C!)

**Wait - this uses 0x49 for CC number, not 0x0F!** 🤔
- 0x49 = 73 decimal = Possibly a different CC channel or mode?

---

### Path B: Bit 0x53.1 NOT Set (0x147F)

```asm
        ┌────────────────────────────────────┐
        │ PATH B: Bit 0x53.1 NOT SET (0x147F)│
        └────────────────────────────────────┘

0x147F: 30 1A 01    JNB 0x1A, 0x1483     ; If bit 0x1A NOT SET → Jump
0x1482: 22             RET                 ; Otherwise return

0x1483: 30 58 17    JNB 0x58, 0x149D     ; If bit 0x58 NOT SET → Jump to 0x149D

        ┌──────────────────────────────────┐
        │ PATH B.1: Bit 0x58 IS SET (0x1486)│
        └──────────────────────────────────┘

0x1486: 30 13 01    JNB 0x13, 0x148A     ; If bit 0x13 NOT SET → Continue
0x1489: 22             RET                 ; Otherwise return

0x148A: 30 0D 09    JNB 0x0D, 0x1496     ; If bit 0x0D NOT SET → Jump

        ⭐ PATH B.1.1: Bit 0x0D IS SET (0x148D) ⭐

0x148D: 12 15 3B    LCALL 0x153B         ; Get button state #2
0x1490: D2 1A       SETB 0x1A            ; SET flag 0x1A
0x1492: 12 14 B2    LCALL 0x14B2         ; Call display update?
0x1495: 22             RET                 ; Return

        ELSE: Bit 0x0D NOT SET (0x1496)

0x1496: 12 14 E5    LCALL 0x14E5         ; Get button state #3
0x1499: 12 14 B2    LCALL 0x14B2         ; Call display update
0x149C: 22             RET                 ; Return
```

---

### Path B.2: Bit 0x58 NOT Set (0x149D)

```asm
        ┌──────────────────────────────────┐
        │ PATH B.2: Bit 0x58 NOT SET (0x149D)│
        └──────────────────────────────────┘

        ⭐ THIS PATH ALSO BUILDS MIDI MESSAGE! ⭐

0x149D: 74 B0       MOV A, #0xB0         ; Load 0xB0 (MIDI CC status)
0x149F: 45 4C       ORL A, 0x4C          ; OR with 0x4C
0x14A1: F5 58       MOV 0x58, A          ; Store in 0x58

0x14A3: 75 59 49    MOV 0x59, #0x49      ; Store 0x49 in 0x59 (same CC!)
0x14A6: 75 5A 01    MOV 0x5A, #0x01      ; Store 0x01 in 0x5A (different from path A!)
0x14A9: 12 86 BF    LCALL 0x86BF         ; Call dispatcher

0x14AC: D2 1A       SETB 0x1A            ; SET flag 0x1A
0x14AE: 12 14 B2    LCALL 0x14B2         ; Call display update
0x14B1: 22             RET                 ; Return
```

**KEY PATTERN:**
- Both paths use 0x49 as CC number (not 0x0F!)
- Path A: 0x5A = 0x00
- Path B: 0x5A = 0x01 (difference indicates direction?)
- Both call 0x14B2 for display update

---

### Display Update Function (0x14B2)

```asm
0x14B2: 20 3B 01    JB 0x3B, 0x14B6      ; If bit 0x3B SET → Continue
0x14B5: 22             RET                 ; Otherwise return

0x14B6: 20 19 16    JB 0x19, 0x14CF      ; If bit 0x19 SET → Jump to 0x14CF

        ┌──────────────────────────────────┐
        │ DISPLAY PATH #1 (0x14B9)         │
        └──────────────────────────────────┘

0x14B9: 75 14 00    MOV 0x14, #0x00      ; Clear counter?
0x14BC: 90 46 EE    MOV DPTR, #0x46EE    ; Load graphics address 1
0x14BF: 12 3C 4D    LCALL 0x3C4D         ; Display graphics
0x14C2: 75 14 00    MOV 0x14, #0x00      ; Clear counter
0x14C5: 90 47 3F    MOV DPTR, #0x473F    ; Load graphics address 2
0x14C8: 12 3C CD    LCALL 0x3CCD         ; Display function (different from 0x3C4D!)
0x14CB: 12 B1 5C    LCALL 0xB15C         ; Display refresh?
0x14CE: 22             RET                 ; Return

        ┌──────────────────────────────────┐
        │ DISPLAY PATH #2 (0x14CF)         │
        └──────────────────────────────────┘

0x14CF: 75 14 00    MOV 0x14, #0x00
0x14D2: 90 46 EE    MOV DPTR, #0x46EE
0x14D5: 12 3C 4D    LCALL 0x3C4D
0x14D8: 75 14 00    MOV 0x14, #0x00
0x14DB: 90 45 08    MOV DPTR, #0x4508    ; Different graphics address!
0x14DE: 12 3C CD    LCALL 0x3CCD
0x14E1: 12 B1 5C    LCALL 0xB15C
0x14E4: 22             RET
```

**Purpose:**
- Updates LCD/display based on button press
- Two different graphics addresses (0x46EE vs 0x4508)
- Suggests two different display modes or selections

---

## Critical Data Addresses

| Address | Purpose | Value/Notes |
|---------|---------|------------|
| **0x0D** | Button active indicator bit | SET=button event, CLEAR=no button |
| **0x13** | Secondary condition flag | Must be cleared for processing |
| **0x19** | Display mode selector | Different LCD graphics paths |
| **0x1A** | Button ready flag | Controls processing flow |
| **0x3A** | Debounce counter? | Incremented in some paths |
| **0x3B** | Display update enable bit | Must be SET for LCD update |
| **0x4C** | Channel selector/mixer? | ORed with 0xB0 to form CC status |
| **0x53** | Main state flag | Bit 1 controls path selection |
| **0x58** | MIDI CC status byte | 0xB0 (CC on channel 0) |
| **0x59** | CC number | 0x49 (not 0x0F!) |
| **0x5A** | Direction flag? | 0x00 or 0x01 (path dependent) |
| **0x5B** | Button value/data | Loaded from 0x6D in some paths |
| **0x6D** | Button index | The actual button that was pressed! |
| **0x74** | Channel selection | Used for display/selection state |

---

## Critical Functions Called

| Address | Purpose |
|---------|---------|
| **0x1551** | Get button state #1 (when 0x0D set, Path A) |
| **0x153B** | Get button state #2 (when 0x0D set, Path B) |
| **0x14E5** | Get button state #3 (when 0x0D not set, Path B) |
| **0x86BF** | Alternative MIDI dispatcher (not 0x877C!) |
| **0x14B2** | Display update (LCD refresh based on button) |
| **0x3C4D** | Display graphics #1 |
| **0x3CCD** | Display graphics #2 (different from #1) |
| **0xB15C** | Display refresh/update |

---

## Key Discoveries

### 🎯 Discovery #1: CC Number is 0x49, NOT 0x0F!
Wait - this handler uses CC 0x49 for button transmission, not CC 0x0F!
- **0x59 = 0x49** (consistently throughout)
- **But our MIDI sniff showed CC 0x0F!**
- Possible explanation: There's a CC translation layer elsewhere that converts 0x49 → 0x0F

### 🎯 Discovery #2: Multiple Button State Readers
Three separate functions to get button state:
- **0x1551** - Path A button reader
- **0x153B** - Path B button reader #1  
- **0x14E5** - Path B button reader #2
- These might read from different ports (channel strip vs left/right/global buttons)

### 🎯 Discovery #3: Display Updates are Intertwined
Button presses immediately trigger LCD updates (via 0x14B2)
- Two different graphics displays (0x46EE and 0x4508)
- Bit 0x19 selects which display to show
- This explains why pressing SELECT shows the channel on LCD!

### 🎯 Discovery #4: Debouncing Present
Value 0x3A appears to be a debounce counter
- Incremented in one path
- When it overflows (wraps to 0), processing continues

### 🎯 Discovery #5: Flag 0x53.1 Controls Everything
Bit 0x53.1 is the master gate:
- Determines which sub-path is taken
- Different processing for different modes or states

---

## Next Steps to Reverse Engineer

### Priority 1 - Find the Port Mapping:
- Disassemble **0x1551, 0x153B, 0x14E5**
- These read the actual GPIO port pins
- Mapping: Port pins → Button IDs (0x00-0x0B)

### Priority 2 - Understand CC 0x49 Translation:
- Search for where 0x49 might be converted to 0x0F
- Or verify if 0x49 is correct and 0x0F comes from elsewhere

### Priority 3 - Analyze Display Logic:
- Disassemble 0x3C4D and 0x3CCD
- Understand graphics data at 0x46EE and 0x4508
- Why are there two different displays?

### Priority 4 - Understand Flags:
- Trace where bits (0x0D, 0x13, 0x19, 0x1A, 0x53) are SET
- Understand the state machine driving them

---

## Modification Opportunities

### For Local LED Feedback:
1. When bit 0x0D is set (button detected)
2. After storing button value in 0x6D
3. Build CC 0x0C message immediately (without waiting for DAW)
4. Send via 0x877C with LED values (0x40+index = ON, 0x50+index = BLINK)

### For Custom Button Mapping:
1. Modify the functions that read button state (0x1551, 0x153B, 0x14E5)
2. Remap GPIO port pins to different Button IDs
3. Remap Button IDs to different CC channels or values

### For Enhanced Display:
1. Modify graphics addresses (0x46EE, 0x4508)
2. Add custom LCD messages when buttons are pressed
3. Show button names or status on display

