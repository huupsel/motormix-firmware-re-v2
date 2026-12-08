# Motor Mix Firmware Reverse Engineering - Phase 4

**Latest Update**: December 8, 2026  
**Status**: 🔴 CRITICAL DISCOVERY - Ready for Ghidra deep analysis

---

## Quick Navigation

### 📖 Read These in Order

1. **[PHASE4_SUMMARY.md](PHASE4_SUMMARY.md)** ← START HERE
   - Complete overview of Phase 4 findings
   - Architecture discovered
   - What we know and what we need

2. **[docs/PHASE4A_CORRECTED_DEMO_ANALYSIS.md](docs/PHASE4A_CORRECTED_DEMO_ANALYSIS.md)**
   - Demo mode main loop (43 functions)
   - Full LCALL instruction listing with correct addresses
   - ⚠️ Read this, NOT the original Phase 4A!

3. **[docs/PHASE4C_FADER_FUNCTION_ANALYSIS.md](docs/PHASE4C_FADER_FUNCTION_ANALYSIS.md)**
   - Fader scanning wrapper (0x27ac)
   - 22-byte lightweight dispatcher
   - Calls to 0x9b18 handler

4. **[docs/PHASE4D_CRITICAL_DISCOVERY.md](docs/PHASE4D_CRITICAL_DISCOVERY.md)**
   - ROM table vs code dispatch mystery
   - What needs Ghidra analysis
   - Blocking issues identified

### 🔧 For Implementation

- **Fader scanning entry point**: 0x27ac
- **Handler function**: 0x9b18 (NOT YET ANALYZED!)
- **ROM table/dispatch**: 0x9c0d (ambiguous - needs Ghidra)
- **Demo mode**: 0xB2FF (fully documented)

### 📊 Architecture Diagram

```
┌─ SHIFT Button
│   │
│   └─→ Trigger Self Demo
│       │
│       └─→ LCALL 0xB2FF (Demo Loop)
│           │
│           ├─→ LCALL 0x2676 (LEDs)
│           ├─→ LCALL 0x27ac ⭐ FADER WRAPPER
│           │   │
│           │   └─→ LCALL 0x9b18 ⭐ HANDLER (THE KEY!)
│           │       │
│           │       └─→ Read ADC? Convert to MIDI? Send UART?
│           │
│           ├─→ LCALL 0x4d3c (Graphics)
│           ├─→ Delay functions
│           └─→ [Loop back]
```

---

## Critical Functions

| Address | Size | Name | Status | Need |
|---------|------|------|--------|------|
| 0x27ac | 22B | Fader Wrapper | ✓ Analyzed | Ghidra verification |
| **0x9b18** | ? | **Fader Handler** | ⚠️ NOT DONE | **Ghidra analysis URGENT** |
| 0x9c0d | ? | ROM Table/Dispatch | ❓ Ambiguous | Ghidra identification |
| 0xB2FF | ? | Demo Loop | ✓ Analyzed | - |
| 0x2676 | ? | LED System | - | Later |
| 0x4d3c | ? | Graphics | - | Later |

---

## This Session's Major Bug Fixes

🔴 **CRITICAL**: Phase 4A contained reversed LCALL addresses!

```
Error: Wrote LCALL 0xac27
Actual: LCALL 0x27ac

Cause: Misunderstood LCALL byte order
       0x12 <low> <high> → address = (high << 8) | low
```

✓ **CORRECTED** in Phase 4A Corrected document

---

## Immediate Next Steps

### Must Do (Blocking):
1. Launch Ghidra
2. Import motormix_v2.02.bin with 8051:BE:16:default processor
3. Analyze function 0x9b18 (get decompiled C)
4. Determine if 0x9c0d is data or code
5. Extract ADC control sequence

### Should Do:
6. Document interrupt handlers
7. Find UART transmission routine
8. Identify MIDI CC mapping

### Nice to Have:
9. Analyze LED control (0x2676)
10. Understand graphics renderer (0x4d3c)

---

## Key Discoveries Summary

✅ **Processor**: Atmel DS80C320 (8051 variant)  
✅ **Bootloader**: Exists, ISP possible (13.3K free)  
✅ **Demo Mode**: Powerful reverse engineering tool  
✅ **Fader Scanning**: Found wrapper at 0x27ac  
✅ **Handler**: Located at 0x9b18 (not analyzed yet)  
✅ **Mystery ROM Table**: Found at 0x9c0d (ambiguous)  

---

## Code Snippets

### Fader Wrapper (0x27ac)
```asm
0x27ac: 07          INC R7           ; Loop counter/fader index
0x27ad: 90 0d 9c    MOV DPTR,#0x9c0d ; Load ROM address
0x27b0: 93          MOVC A,@A+DPTR   ; Read from CODE memory!
0x27b1: f5 f0       MOV 0xf0,A       ; Store result
0x27b3: 55 73       ANL 0x73,#60     ; Test bits 5,6
0x27b5: 60 0b       JZ 0x27c2        ; Skip if zero
0x27b7: e5 f0       MOV A,0xf0       ; Load value
0x27b9: 64 ff       XOR A,#0xff      ; Check for 0xff
0x27bd: 12 18 9b    LCALL 0x9b18     ; ⭐ CALL HANDLER!
0x27c0: c3          CLR C            ; Clear carry
0x27c1: 22          RET              ; Return
```

### Demo Loop Snippet (0xB2FF)
```asm
0xb2ff: 12 76 26    LCALL 0x2676     ; LED control
0xb302: 12 ac 27    LCALL 0x27ac     ; ⭐ FADER WRAPPER
0xb305: 12 b9 e3    LCALL 0xe3b9     ; Display init
0xb308: 75 05 c8    MOV 0x05,#0xc8   ; Load 200ms
0xb30b: 12 39 1f    LCALL 0x1f39     ; Sleep
[... continues 39+ more instructions ...]
0xb36b: 02 b2 ff    LJMP 0xb2ff      ; Loop back to start!
```

---

## Files Organization

```
motormix-firmware-re-v2/
├── README_PHASE4.md                           (THIS FILE)
├── PHASE4_SUMMARY.md                          (Full summary - read first!)
├── firmware/
│   └── original/
│       └── motormix_v2.02.bin                (65,536 bytes, analyzed)
├── docs/
│   ├── PHASE4A_DEMO_ANALYSIS.md              (HAS ERRORS - ignore)
│   ├── PHASE4A_CORRECTED_DEMO_ANALYSIS.md   (CORRECT - use this!)
│   ├── PHASE4B_FADER_ANALYSIS.md            (Byte order correction)
│   ├── PHASE4C_FADER_FUNCTION_ANALYSIS.md   (Wrapper structure)
│   ├── PHASE4D_CRITICAL_DISCOVERY.md        (ROM mystery)
│   ├── FINDINGS.md                           (Earlier phases summary)
│   ├── PHASE2_FINDINGS.md                   (Binary analysis)
│   ├── PHASE3_FINDINGS.md                   (Full disassembly guide)
│   ├── BOOTLOADER_ANALYSIS.md               (Bootloader details)
│   └── FIRMWARE_UPLOAD_CAPABILITY.md        (ISP analysis)
└── [all other documentation...]
```

---

## What You Can Do Right Now

### Study:
- Read PHASE4_SUMMARY.md
- Read PHASE4A_CORRECTED_DEMO_ANALYSIS.md
- Read PHASE4C_FADER_FUNCTION_ANALYSIS.md

### Understand:
- How demo mode works
- Fader wrapper architecture
- Why 0x9b18 is critical

### Prepare:
- Download Ghidra
- Get DS80C320 documentation
- Review 8051 instruction set

### Cannot Do (Needs Ghidra):
- Analyze 0x9b18 handler
- Understand 0x9c0d table
- Build modification plan

---

## Questions to Answer Next Session

1. **What does 0x9b18 do?** ← PRIORITY!
2. **What's in 0x9c0d?** (code or data?)
3. **How are ADC values read?**
4. **How is MIDI CC value calculated?**
5. **How is data sent via UART?**
6. **What does register 0x73 control?**
7. **What is R7's purpose?**

Answers will enable:
- Modifying CC channel assignments
- Changing fader response curves
- Adding custom functionality
- Remapping hardware

---

## Contact & References

- **Repository**: https://github.com/huupsel/motormix-firmware-re-v2
- **Firmware Model**: Motor Mix by Elektron
- **Processor**: Atmel DS80C320 (8051 variant)
- **Firmware Version**: 2.02

---

**Last Updated**: December 8, 2026  
**Status**: 🔴 Awaiting Ghidra analysis of 0x9b18  
**Difficulty**: 🟠 Intermediate (requires 8051 knowledge + Ghidra)  
**Next Session**: Ghidra deep dive (2-3 hours estimated)

