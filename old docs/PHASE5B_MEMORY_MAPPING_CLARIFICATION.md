# Phase 5B: Memory Mapping & Address Space Clarification

**Date:** December 8, 2026  
**Status:** 🔍 Investigating address space confusion  
**Issue:** LCALL vs. actual code location mismatch  

---

## The Mystery

We discovered:
- **Physical location in binary:** Dispatcher (CJNE loop) is at **0x9b47**
- **Code reference in firmware:** Handler calls **12 9b 47** (LCALL 0x479b according to little-endian interpretation)
- **But:** 0x479b contains STRING DATA ("LED SWIT SYST ROTA FAD SERVO...")

This suggests the firmware uses **address space remapping** or **banking**.

---

## DS80C320 Architecture Context

The DS80C320 is a Dallas Semiconductor 8051 variant with:
- **Program Memory:** Up to 256KB (with banking)
- **External RAM:** Up to 64KB
- **Internal RAM:** 256 bytes (with banking on DS80C320)
- **Extended Instruction Set:** Some variations support expanded addressing

The device **supports program memory banking** where:
- Different banks can be switched via control registers
- Code/data can be swapped at runtime
- The firmware might load code from bank 0 to different physical locations

---

## Two Hypotheses

### Hypothesis A: Extended/Banked Addressing
The 8051 instruction format for LCALL is:
```
12 <low_byte> <high_byte>  = LCALL ((high_byte << 8) | low_byte)
```

Firmware bytes `12 9b 47` = LCALL 0x479b (treating as 16-bit little-endian)

If true, then 0x479b must be a **valid code address at runtime**, but the binary shows string data there.
This means:
- The firmware uses **runtime remapping**
- Code and data are loaded into different memory regions at startup
- Or the binary file structure doesn't match runtime memory layout

### Hypothesis B: Ghidra Byte Reversal
When Ghidra analyzed the binary with 8051:BE:16 (Big-Endian):
- It might have accidentally swapped the LCALL operands
- The actual instruction `12 9b 47` might display as LCALL 0x479b
- But the REAL target is 0x9b47 (where dispatcher code actually is!)

**This is MORE LIKELY** because:
1. ✅ Dispatcher EXISTS at 0x9b47 (confirmed by pattern analysis)
2. ✅ Configuration lookup tables ARE at 0x4016+ (confirmed as padding+value sequences)
3. ✅ The dispatcher calls MOV DPTR to these 0x40xx addresses
4. ⚠️ Nothing else in the firmware points to 0x9b47

---

## Critical Realization

**We may have been using the WRONG byte order setting in Ghidra!**

The 8051 processor **uses LITTLE-ENDIAN for 16-bit values** in instructions, but we used:
- Ghidra language ID: `8051:BE:16` (Big-Endian)

We should have used:
- **`8051:LE:16`** (Little-Endian) OR
- **`8051:default`** (Which is usually little-endian for 8051)

**Consequence:**
- All LCALL addresses might be BYTE-SWAPPED
- The "0x479b" we see might actually be "0x9b47"
- This explains why 0x479b has strings and 0x9b47 has code!

---

## Next Steps - CRITICAL

### IMMEDIATE: Re-import firmware in Ghidra with CORRECT byte order

1. Close current Ghidra project
2. Delete `ghidra_projects/motormix_v202_8051.gpr`
3. Re-import with:
   - Language: `8051` (or `8051:LE:16` for explicit little-endian)
   - Base address: 0x0000
   - Full disassembly

### PHASE 6 (REVISED): Configuration Block Analysis
Once byte order is corrected:
1. Verify dispatcher is at 0x9b47 (not 0x479b)
2. Verify configuration blocks are at 0x4016, 0x4052, etc.
3. Extract and analyze actual configuration data

### PHASE 7 (REVISED): Complete Function Call Chain
With correct disassembly:
```
Handler (0x9b18)
  ├─ Load index from RAM 0x58
  ├─ Load selector from RAM 0x60 into A
  └─ LCALL 0x9b47 (Dispatcher)  ← CORRECTED ADDRESS!
       └─ CJNE loop routes to config blocks
            ├─ MOV DPTR, #0x4016
            ├─ MOV DPTR, #0x4052
            ├─ MOV DPTR, #0x40c0
            └─ ... (10+ configuration sets)
```

---

## Why This Matters

This byte-order error affects **ALL addresses extracted from LCALL instructions**!

Previous phases that extracted LCALL targets might have:
- ❌ LCALL 0x479b might actually be LCALL 0x9b47
- ❌ LCALL 0x27ac might actually be LCALL 0xac27
- ❌ All function addresses could be swapped

This requires **revisiting all previously extracted function calls** and re-verifying with the correct byte order.

---

## Files to Update

After re-importing with correct byte order:
- [ ] PHASE4A_CORRECTED_DEMO_ANALYSIS.md (re-verify all LCALL addresses)
- [ ] PHASE4E_HANDLER_ANALYSIS.md (re-verify handler analysis)
- [ ] PHASE5_ADC_DISPATCHER_ANALYSIS.md (re-verify dispatcher addresses)
- [ ] All other phase documents referencing LCALL instructions

---

## Recommendation

**Stop current analysis and fix byte order in Ghidra immediately.**

The entire reverse engineering foundation rests on correct address interpretation. Using wrong byte order means:
- All function addresses are potentially wrong
- All cross-references are potentially wrong
- Entire call graphs need rebuilding
- Previous analysis may be misleading

This is a critical moment to ensure correctness before continuing deeper analysis.

---

## Summary

| Item | Status |
|------|--------|
| **Issue Found** | ✅ Dispatcher at 0x9b47, but LCALL appears to target 0x479b |
| **Root Cause** | 🔴 Likely wrong byte order in Ghidra (8051:BE:16 vs 8051:LE:16) |
| **Impact** | 🔴 ALL LCALL addresses may be byte-swapped |
| **Priority** | 🚨 CRITICAL - Fix before continuing |
| **Action** | Re-import firmware with correct byte order |

