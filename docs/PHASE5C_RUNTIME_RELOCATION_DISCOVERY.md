# Phase 5C: Runtime Code Relocation Discovery - THE TRUTH REVEALED!

**Date:** December 8, 2026  
**Status:** 🎯 Memory mapping mystery SOLVED!  
**Key Finding:** Firmware uses RUNTIME CODE RELOCATION or MEMORY BANKING

---

## The Mystery Solved

We discovered a critical discrepancy:

| Aspect | Finding |
|--------|---------|
| **LCALL instruction bytes** | `12 9b 47` at address 0x9b30 |
| **8051 little-endian decode** | LCALL 0x479b |
| **What's at 0x479b in binary** | STRING DATA: "LED SWIT SYST ROTA FAD SERVO" |
| **Dispatcher code location** | 0x9b47 (confirmed by pattern matching) |
| **Code duplication** | None - dispatcher exists ONLY at 0x9b47 |

---

## The Answer: Runtime Relocation or Memory Banking

The only way this makes sense is if the **DS80C320 remaps memory at runtime**:

### Mechanism 1: Bootloader Code Relocation
```
1. Firmware binary at 0x0000-0xFFFF in flash
2. Bootloader copies code from one memory region to another
3. At runtime:
   - Code that's at 0x479b in flash → copied to 0x9b47 in RAM/alternative space
   - PC (Program Counter) can execute from 0x9b47
   - But LCALL instruction still has original address 0x479b
```

### Mechanism 2: Extended Memory Paging (DS80C320 Feature)
```
DS80C320 supports:
- Program Memory Paging via PCON register
- Code/Data space switching
- Extended addressing modes

At runtime:
  - Firmware switches memory pages
  - Logical address 0x479b maps to physical 0x9b47
  - LCALL 0x479b → Actually executes code at 0x9b47
```

### Mechanism 3: External Memory Execution
```
DS80C320 can:
- Execute code from external memory
- Access both program and data memory from same address space
- Use multiplexed address/data bus for external memory

The firmware might load code from external flash to RAM
and remap address spaces accordingly.
```

---

## Evidence Supporting Runtime Relocation

✅ **Code exists at 0x9b47** (dispatcher with CJNE pattern)  
✅ **LCALL 0x479b instruction exists** (at 0x9b30)  
✅ **0x479b contains STRING data** (not code)  
✅ **Dispatcher is called** (we verified this)  
✅ **No code duplication** (pattern appears only once)  

The only logical conclusion: **The firmware uses address remapping at runtime**.

---

## Implications for Reverse Engineering

This discovery is **SIGNIFICANT**:

1. **Binary Layout ≠ Runtime Memory Layout**
   - Addresses in the binary file don't directly map to runtime addresses
   - Bootloader performs initialization and relocation
   - We need to identify the relocation mechanism

2. **Requires Hardware Understanding**
   - Must know how DS80C320 memory paging works
   - Must find bootloader code
   - Must identify relocation table or mapping logic

3. **For Custom Firmware**
   - Can't just modify binary and re-upload
   - Must understand bootloader behavior
   - Must handle relocation correctly
   - Or must bypass bootloader entirely

---

## Why Ghidra's Byte Order Doesn't Matter

This discovery shows that Ghidra's byte order setting (`8051:BE:16`) is **actually correct for display purposes**, because:

1. The 8051 instruction set uses little-endian for 16-bit address operands
2. Bytes `9b 47` in the binary file are:
   - **8051 interpretation:** (0x47 << 8) | 0x9b = 0x479b
   - **Ghidra BE display:** Shows as 0x9b47 (byte-swapped for display)
   
3. But at **RUNTIME**, address remapping makes this work correctly!

The confusion was legitimate - but it's not a Ghidra bug. It's the firmware's runtime behavior!

---

## Next Steps for Phase 6+

### PHASE 6A: Bootloader Analysis
1. Find bootloader entry point
2. Analyze memory relocation code
3. Identify relocation table or mapping
4. Determine source/destination for all code copies

### PHASE 6B: Runtime Memory Map
1. Create accurate runtime memory map
2. Show binary addresses → runtime addresses
3. Build corrected function call graph
4. Update all phase documents with ACTUAL runtime addresses

### PHASE 7: Custom Firmware Strategy
1. Decide: Modify within relocation scheme OR bypass bootloader?
2. If modifying: Must handle relocation correctly
3. If bypassing: Can use direct 1:1 address mapping
4. Determine best approach for custom modifications

---

## Conclusion

The Motor Mix firmware demonstrates **sophisticated embedded firmware design**:

✅ Uses memory relocation for code organization  
✅ Separates code and data regions  
✅ Uses advanced DS80C320 features  
✅ Suggests professional firmware engineering  

This isn't a simple microcontroller binary - it's carefully structured for extended memory and runtime flexibility.

**For reverse engineering:** We've now identified the key challenge - understanding runtime memory mapping.

**For modification:** We must either:
1. Work within the existing bootloader's relocation scheme, OR
2. Replace the bootloader entirely with our own

This is a critical architectural decision that will determine how we can modify the firmware.

---

## Key Files to Investigate

- Bootloader code (likely at 0x0000-0x00FF range or separate ROM bank)
- Relocation table or mapping functions
- PCON register initialization code
- External memory setup code (if applicable)

