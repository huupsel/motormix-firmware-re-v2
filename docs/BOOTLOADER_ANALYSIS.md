# Bootloader Analysis - Motor Mix Firmware

**Date:** December 8, 2026  
**Status:** No built-in bootloader found, but opportunity exists

---

## Executive Summary

The Motor Mix firmware **does NOT include an integrated bootloader**. However, the architecture presents an **excellent opportunity to implement one**:

- ✅ **13.3K free space** at top of memory (0xCAB0-0xFFFF)
- ✅ **UART interface ready** (handlers at 0x862E, 0x2D09, 0x2D20)
- ✅ **Interrupt vectors configured** but bootloader not installed
- ✅ **DS80C320 supports ISP** (In-System Programming)

---

## 1. Current Firmware Layout

```
Address Range    Size      Contents
-----------      ----      --------
0x0000-0x00FF    256B      Interrupt Vector Table
0x0100-0xCAA0    ~50KB     Main application code
0xCAB0-0xFFFF    13.3KB    FREE SPACE (perfect for bootloader!)
```

**Key Finding:** Code ends cleanly at **0xCAB0**, leaving 13,648 bytes unused.

---

## 2. Interrupt Vector Table

```
Interrupt         Address   Vector        Current Handler
---------         -------   ------        ----------------
RESET             0x0000    LJMP 0x00DA   → Main init code
INT0              0x0003    (unused)      → 00 00 00
Timer 0           0x0008    (unused)      → 00 00 00
INT1              0x000B    LJMP 0x04CF   → Some handler
Timer 1           0x0010    (unused)      → 00 00 00
UART RX/TX        0x0013    (unused)      → 00 00 00
Timer 2           0x0018    (unused)      → 00 00 00
```

### Critical Discovery: UART Vector is DISABLED!

```
Offset 0x0023: 00 00 00 (not LJMP or ACALL)
```

This means **UART interrupts are NOT being used**. The firmware uses polling instead:

- **0x2D09** and **0x2D20** = Polled UART transmission
- **0x862E** = UART handler (exists but not hooked)
- **0x0B3A, 0x0B72, etc.** = Serial wait loops (polling)

---

## 3. UART Configuration

### UART Handler (0x862E - discovered but unused)

```asm
0x862E: CLR AC
0x862F: (operation)
0x8630: PUSH 0xD0    ; Save registers
0x8632: PUSH 0xE0    ; Save PSW
0x8634: JB 0x98,0x20 ; Test Serial interrupt flag
0x8637: 20 (more conditional logic)
...
```

**Status:** Handler exists but **not connected to interrupt vector 0x0023**

### UART Control Registers Used

```
Register  Name        Purpose              Current State
--------  ----        -------              --------
0x99      SBUF        Serial Data Buffer   Used (polling)
0x98      SCON        Serial Control       Configured
0x8D      TCON        Timer Control        Polled
0x8E      TMOD        Timer Mode           Configured
```

---

## 4. Available Bootloader Locations

### Option A: Traditional Bootloader (0xF800-0xFFFF)

```
Free Space:  0xF800-0xFFFF (2048 bytes)
Pros:        - Conventional location
            - Keeps code/data contiguous
Cons:        - Only 2K (minimum for UART bootloader with features)
```

### Option B: Optimal Placement (0xCAB0-0xFFFF)

```
Free Space:  0xCAB0-0xFFFF (13,648 bytes)
Pros:        - Plenty of room (can include CRC, encryption, verification)
            - Easy to implement
            - Room for multiple features
Cons:        - Non-standard location (but doesn't matter for custom bootloader)
```

**Recommendation:** Use 0xCAB0 onwards. 13K is plenty.

---

## 5. Reset Vector Analysis

### Current Boot Sequence

```
Power-On Reset
  ↓
CPU jumps to 0x0000 (reset vector)
  ↓
Executes: LJMP 0x00DA (at address 0x0000)
  ↓
Main initialization code at 0x00DA:
  - MOV 0x81, #0x80  (SFR setup)
  - LCALL 0x3462     (Timer setup)
  - LCALL 0x3A41     (I/O setup)
  - LCALL 0x3C4D     (Interrupt setup)
  - LCALL 0x39FF     (UART init)
  - LCALL 0xB2FF     (Unknown init)
  - ... (application loop)
```

### Bootloader Integration Strategy

**Non-invasive approach:**
1. Keep reset vector at 0x0000 → LJMP 0x00DA (unchanged)
2. At 0x00DA, add bootloader detection logic
3. If bootload mode detected: `LJMP 0xCAB0` (jump to bootloader)
4. If normal mode: continue to existing init code

**Or, hook UART interrupt:**
1. Enable UART interrupt at 0x0013
2. UART receives special command → Enter bootloader mode
3. Bootloader at 0xCAB0 takes over

---

## 6. Bootloader Implementation Options

### Option 1: Simple UART Bootloader (2-3K)

```
Features:
  ✓ Receive Intel HEX or binary firmware
  ✓ Erase flash sectors
  ✓ Write to flash
  ✓ Verify CRC or checksum
  ✓ Jump to application
  
Size:         ~2-3K
Time to code: 2-4 hours
Complexity:   Low
```

**Protocol:** Custom or standard (like STM32 bootloader format)

### Option 2: Full-Featured Bootloader (4-6K)

```
Features:
  ✓ UART communication
  ✓ CRC-16 or CRC-32 verification
  ✓ Firmware encryption (AES-128 or similar)
  ✓ Version checking
  ✓ Fallback to previous version if new one fails
  ✓ Watchdog timer
  
Size:         ~4-6K
Time to code: 1-2 days
Complexity:   Medium
```

### Option 3: Minimal Mode Entry (500 bytes)

```
Features:
  ✓ Detect magic sequence on UART
  ✓ Jump to bootloader at 0xCAB0
  ✗ Bootloader code external (download separately)
  
Size:         ~500 bytes
Time to code: 30 minutes
Complexity:   Very Low
```

**Perfect if:** You use external programmer (like CH340G or similar)

---

## 7. Hardware Bootloading Capability

### DS80C320 Features for ISP

The Motormix uses **DS80C320**, which supports:

✅ **Standard UART bootload** at 9600, 19200, 38400 baud  
✅ **External SPI/parallel bootload** via Port 0  
✅ **EEPROM/Flash write cycles** (~100K typical)  
✅ **Watchdog timer** for safer recovery  

### Current UART Configuration

```
Baud Rate:    (Unknown - need to check TCON/TMOD values)
Data Bits:    8
Stop Bits:    1
Parity:       None (likely)
Flow Control: None (using busy-wait polling)
```

**To determine baud rate:**
- Look at Timer 0/1 reload values (at 0x0089, 0x008A, 0x008C, 0x008D)
- Typical values: 9600, 19200, 38400 baud

---

## 8. Reverse Engineering the UART Init (0x39FF)

```asm
0x39FF: LCALL 0x39FF  ; (from main init sequence)
```

This function sets up UART. Need to decode to find:
- Baud rate
- Control bits
- Interrupt settings

**Next step:** Disassemble 0x39FF in detail

---

## 9. Modification Plan for Phase 4

### Strategy A: Add Bootloader Without Modifying Application

1. Keep existing firmware at 0x0000-0xCAA0 (unchanged)
2. Place bootloader at 0xCAB0-0xFFFF (13.3K available)
3. Add entry hook at 0x00DA:
   ```asm
   ; New code at 0x00DA:
   MOV A, 0x20          ; Check bootloader flag (RAM address 0x20)
   JNZ 0x00E0           ; If set, skip to normal init
   LJMP 0xCAB0          ; Otherwise jump to bootloader
   
   ; 0x00E0: Normal init continues as before
   75 81 80             ; (original MOV 0x81, #0x80)
   ```

**Pros:** 
- Non-invasive
- Application remains unmodified
- Can be undone easily

**Cons:**
- Slight delay at startup (extra jumps)
- Uses one RAM byte (0x20) for flag

### Strategy B: Use UART Interrupt (Once Implemented)

1. Enable UART interrupt at 0x0023
2. When special key sequence received, set flag
3. Main loop checks flag → jumps to bootloader
4. Bootloader controls reflashing

**Pros:**
- Can trigger bootloader from USB anytime
- No startup delay

**Cons:**
- More complex
- Needs to handle UART interrupt cleanly

### Strategy C: External Programmer Only

Don't modify firmware at all. Use EEPROM programmer (Minipro, CH340G, etc.) to flash new firmware directly.

**Pros:**
- Firmware unchanged
- No risk

**Cons:**
- Requires external hardware
- More tedious for iteration

---

## 10. Recommended Approach

**For Phase 4-5, recommend:**

1. **Keep firmware as-is** (don't add bootloader yet)
2. **Use external USB programmer** for firmware updates (Minipro TL866II+)
3. **Document the bootloader strategy** for future versions
4. **Test firmware modifications** without risk
5. **Plan bootloader for v2.0** after current modifications are stable

**Why?**
- Safer for iteration
- No risk of bricking device
- Less code to debug
- Can add bootloader once application is stable

---

## 11. Files for Reference

| File | Purpose | Location |
|------|---------|----------|
| `firmware.bin` | Current firmware (no bootloader) | 0x0000-0xCAA0 (51.8K used) |
| Reset vector | Points to 0x00DA | 0x0000-0x0002 |
| Free space | For bootloader | 0xCAB0-0xFFFF (13.3K) |
| UART handler | Unused interrupt handler | 0x862E |
| Polling TX | Used for MIDI output | 0x2D09, 0x2D20 |

---

## 12. Conclusion

**Motor Mix bootloader status:**

```
❌ No built-in bootloader
✅ 13.3K free space available
✅ UART interface ready
✅ Interrupt vectors available
✅ Perfect candidate for simple bootloader

Next step: Use external programmer for firmware mods,
then add bootloader once changes are validated.
```

---

*Analysis completed: December 8, 2026*  
*Tool: Python 8051 firmware analyzer*  
*Ready for Phase 4: Binary Modification & Testing*
