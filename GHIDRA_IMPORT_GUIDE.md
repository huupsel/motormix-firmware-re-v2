# Setting up Ghidra for Motor Mix Firmware Analysis

## Hardware Context
- **Processor:** DS80C320 (Intel 8051 compatible)
- **Memory:** 32KB external SRAM (CY62256LL)
- **ROM:** 64KB firmware (motormix_v2.02.bin)

## Ghidra Import Instructions

### Via GUI (Recommended)

1. **Open Ghidra** (`/Applications/ghidra_12.2_PUBLIC/ghidraRun`)

2. **Create New Project**
   - File → New Project
   - Name: `motormix_v202_8051`
   - Location: `~/motormix-firmware-re-v2/ghidra_projects/`

3. **Import Firmware Binary**
   - File → Import File
   - Select: `firmware/original/motormix_v2.02.bin`

4. **In Import Dialog - Critical Settings:**
   - **Language:** `8051:BE:16:default`
   - **Format:** `Raw Binary`
   - **Base Address:** `0x0000` (or leave default)
   - Click **OK**

5. **Choose Disassembler**
   - Select: `8051 Microcontroller Family`
   - Click **OK**

6. **Analyze**
   - When asked to analyze: **YES**
   - Wait for analysis to complete

### Expected Results

After analysis with 8051 processor:
- ✅ Proper instruction disassembly
- ✅ Function recognition
- ✅ Correct register mapping (A, B, R0-R7)
- ✅ Port I/O identification (P0-P3)

### Key Analysis Points

Once imported, search for:

1. **B0 patterns** (MIDI CC status bytes)
   - Use Ghidra's search: Search → Find Bytes
   - Pattern: `B0`

2. **UART transmission** (serial/MIDI output)
   - Look for P3 register access (P3.1 = TXD)
   - Search for port I/O patterns

3. **Fader scanning loop**
   - Look for `DJNZ` instructions (Decrement and Jump if Not Zero)
   - Register usage for loop counter

4. **ADC input** (fader reading)
   - Port-based analog input
   - Likely on P1 or dedicated ADC pins

## Common 8051 Search Patterns

| Goal | Pattern | Ghidra Search |
|------|---------|----------------|
| Find MOV instructions | 85 | `85` (hex bytes) |
| Find DJNZ loops | D5 | `D5` (hex bytes) |
| Find function calls | LCALL | `12` (hex bytes) |
| Find returns | RET | `22` (hex bytes) |
| Find conditional jumps | CJNE | `B4` (hex bytes) |

## Troubleshooting

### Issue: Import fails with "Invalid opcode"
**Solution:** Ensure Language is set to `8051:BE:16:default`, not x86 or other

### Issue: Code looks garbled/wrong
**Solution:** Check that base address is 0x0000 and language is 8051

### Issue: Ghidra crashes during analysis
**Solution:** 
- Try with `-noanalysis` flag in headless
- Use GUI for smaller chunks
- Reduce analysis options

## Next Steps After Import

1. ✅ Verify 8051 instruction disassembly
2. ✅ Identify UART/MIDI transmission function
3. ✅ Locate fader value table in memory
4. ✅ Map ADC/input processing code
5. ✅ Document modification points

---

**Updated:** 2026-12-08  
**Hardware:** DS80C320 (8051)  
**Ghidra Version:** 12.2
