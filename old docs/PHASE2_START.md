# PHASE 2: FIRMWARE DISASSEMBLY & ANALYSIS

## Status: Ready to Start

Ghidra is launching. Follow these steps:

---

## Step 1: Create New Project

1. **Wait for Ghidra window to appear**
2. Click: **File → New Project**
3. Project settings:
   - **Name:** `motormix_v202_8051`
   - **Location:** `/Users/hugo/motormix-firmware-re-v2/ghidra_projects/`
   - Click: **Next → Finish**

---

## Step 2: Import Firmware Binary

1. Click: **File → Import File**
2. **Select file:**
   ```
   ~/motormix-firmware-re-v2/firmware/original/motormix_v2.02.bin
   ```
3. Click: **Next**

---

## Step 3: Configure Import Settings

**CRITICAL - Language Configuration:**

1. In the Import dialog, look for:
   - Language dropdown (usually shows x86 or generic)
   
2. **Click on Language dropdown**

3. **Search/Select: `8051`**
   - Full ID: `8051:BE:16:default`
   - Description: "8051 Microcontroller Family"

4. **Compiler spec:** Leave as default

5. **Click: OK/Import**

---

## Step 4: Analyze

1. Ghidra will ask: **"Analyze file now?"**
2. Click: **YES**
3. **Wait for analysis** (may take 1-2 minutes)

---

## Step 5: Post-Analysis Tasks

Once analysis is complete, perform these searches:

### 5a. Find MIDI CC Transmissions (B0 patterns)

1. **Search → Find Bytes**
2. Pattern: `B0`
3. Document all matches and their context

### 5b. Find UART Transmission (Serial Output)

Look for:
- **UART register writes** (port P3)
- **Serial data transmission** patterns
- Document addresses where MIDI bytes are sent

### 5c. Find Fader Scanning Loop

Look for:
- **DJNZ instructions** (loop counter decrement)
- **Register patterns** for fader indexing (0-7)
- **Array accesses** for fader values

### 5d. Find ADC Input Processing

Look for:
- **Port reads** (P1, P0, or dedicated ADC port)
- **Fader data storage** in RAM
- **Debouncing/smoothing** logic

---

## Ghidra Navigation Tips

| Task | Menu |
|------|------|
| Search bytes | Search → Find Bytes (Ctrl+F) |
| Search strings | Search → Find Strings |
| Go to address | Navigation → Go To Address (Ctrl+G) |
| Show xrefs | Right-click on function → Show References |
| Disassembly view | Window → Disassembly |
| Decompiler view | Window → Decompile (if available for 8051) |

---

## Expected Findings

After full disassembly, we should locate:

1. **Main loop** - Entry point and program flow
2. **ADC input routine** - Reading fader positions
3. **MIDI transmission routine** - Sending CC messages
4. **Fader data array** - Current fader values in RAM
5. **Port I/O configuration** - Hardware initialization
6. **UART/serial settings** - Baud rate and protocol
7. **Interrupt handlers** - Timer/external interrupts
8. **Constants and lookup tables** - CC mappings, default values

---

## Documentation Tasks

As you explore, document:

```
Address Range | Function | Purpose | Registers Used
0x0000-0x00FF | RESET    | Startup code | A, SP
0x0100-0x01FF | MAIN     | Main loop    | D0, R0, R1
...
```

---

## Save & Document

After each discovery:
1. **Take notes** in a text editor
2. **Mark locations** in Ghidra (Comments, Bookmarks)
3. **Export disassembly** (Window → Export)
4. **Screenshot** important sections

---

**When complete, return here and we'll:**
1. ✅ Analyze findings
2. ✅ Create detailed architecture diagram
3. ✅ Identify modification points
4. ✅ Plan custom firmware changes

**Start Ghidra import now! →**
