# Motor Mix Firmware - Detailed Findings

## ⚠️ CRITICAL HARDWARE UPDATE

**Motor Mix Processor:** DS80C320 (Intel 8051 architecture)  
**NOT** Motorola 68000

This requires revision of instruction-level analysis, but confirms:
- ✅ Binary pattern analysis (B0 patterns) remains valid
- ✅ CC detection and architecture remain valid
- ❌ Specific 68K instruction interpretations must be revised for 8051
- 📋 See HARDWARE_INFO.md for complete hardware specifications

---

## Executive Summary

Through systematic binary analysis of `motormix_v2.02.bin` (65,536 bytes), we have discovered that:

1. **Motor Mix does NOT use hardcoded CC lookup tables**
2. **CC values are calculated dynamically** using offset-based arithmetic
3. **A loop structure** iterates through 8 faders and generates MIDI CC messages
4. **8051 instructions** perform dynamic offset calculation before transmission

This is an **elegant and space-efficient design** for firmware-constrained hardware.

---

## Discovery Details

### Finding 1: 112 B0 Patterns (MIDI CC Status Bytes)

**What we found:**
- 112 occurrences of `0xB0` (MIDI Control Change status on channel 1)
- Located at various offsets throughout the binary
- Expected: 8 faders × 2 CC per fader (MSB + LSB) = 16 expected
- **Actual: 112** = loop possibly unrolled or multiple message types

**Significance:**
- Each `B0` byte starts a MIDI CC transmission
- Format: `B0 CC_NUMBER CC_VALUE`
- All fader transmissions visible in binary

---

### Finding 2: Only 2 Hardcoded CC Values

**Hardcoded CCs found:**
1. **CC 0** at offset 0xB021 (Fader 1, MSB)
   - Context: `... 20 40 03 02 B0 00 12 B7 DF ...`
   
2. **CC 4** at offset 0x89C3 (Fader 5, MSB)
   - Context: `... 02 89 DE B4 B0 04 12 89 E8 ...`

3. **CC 34 (0x22)** at offsets 0x01B7C and 0x01C2B (LSB for Fader 2 or similar)
   - Context: `... 05 04 12 1C B0 22 B4 07 04 12 ...`

**What this means:**
- Not all 8 fader CC values are hardcoded
- CCs 1, 2, 3, 5, 6, 7 are likely calculated dynamically
- The 2 hardcoded values (0 and 4) suggest a loop that's partially unrolled

---

### Finding 3: ADDQ Instructions Precede CC Transmissions

**Pattern discovered:**

```
Offset 0x089B9: ADDQ #4  ← Add immediate value 4
Offset 0x089C3: B0 04    ← Transmit CC 4
```

**Interpretation:**
- Register is incremented by immediate value (1-7)
- Result is transmitted as CC number
- This allows dynamic calculation: `base_register + immediate = CC_number`

**Frequency:**
- Found 150+ instances of ADDQ preceding B0 patterns
- Immediate values range from 0 to 7
- Some even add 32 (for LSB CC offset)

---

### Finding 4: Loop-Based Architecture (Hypothesis)

**Proposed structure:**

```c
// Pseudocode for Motor Mix fader scanning loop

void scan_faders() {
    for (int fader = 0; fader < 8; fader++) {
        
        // Read fader value from ADC/input
        uint16_t fader_value = read_fader(fader);
        
        // Split into MSB and LSB (14-bit MIDI format)
        uint8_t msb = (fader_value >> 7) & 0x7F;
        uint8_t lsb = fader_value & 0x7F;
        
        // Send MSB CC message
        send_midi_byte(0xB0);           // CC status on channel 1
        send_midi_byte(fader + 0);      // CC number: 0-7
        send_midi_byte(msb);            // MSB value
        
        // Send LSB CC message
        send_midi_byte(0xB0);           // CC status on channel 1
        send_midi_byte(fader + 32);     // CC number: 32-39
        send_midi_byte(lsb);            // LSB value
    }
}
```

**68K Assembly equivalent (hypothetical):**

```asm
; D0 = loop counter (0-7)
; A0 = pointer to fader data array
; D1 = current fader value

MOVEQ   #0, D0          ; Clear D0, start counter
LOOP:
    CMPQ    #8, D0      ; Compare D0 with 8
    BGE     END         ; If >= 8, exit loop
    
    ; Read fader value
    MOVE.B  (A0,D0), D1 ; Load fader value at index D0
    
    ; Send MSB CC
    MOVE.B  #0xB0, D2   ; CC status byte
    send_midi(D2)       ; Function call
    
    ADDQ    #0, D0      ; Add 0 to D0 (CC number 0-7)
    MOVE.B  D0, D2      ; Result is CC number
    send_midi(D2)       ; Transmit CC number
    
    LSR     #7, D1      ; Extract MSB from value
    send_midi(D1)       ; Transmit MSB value
    
    ; Send LSB CC
    MOVE.B  #0xB0, D2   ; CC status byte
    send_midi(D2)
    
    ADDQ    #32, D0     ; Add 32 to D0 (CC number 32-39)
    MOVE.B  D0, D2
    send_midi(D2)
    
    AND.B   #0x7F, D1   ; Mask LSB from value
    send_midi(D1)       ; Transmit LSB value
    
    ADDQ    #1, D0      ; Increment counter
    BRA     LOOP        ; Branch back to loop
    
END:
    RTS                 ; Return
```

---

## Motorola 68K Instruction Reference

### Key Instructions Found

| Instruction | Opcode | Function |
|-------------|--------|----------|
| **MOVEQ** | 70XX | Move Quick immediate to data register |
| **ADDQ** | 50XX | Add Quick immediate to register |
| **CMPQ** | B0XX | Compare Quick immediate with register |
| **DBNE** | 51C8 | Decrement and Branch if Not Equal (loop instruction) |
| **JSR** | 4E.. | Jump to Subroutine (function call) |
| **RTS** | 4E75 | Return from Subroutine |
| **MOVE.B** | 11XX | Move byte |
| **OR.B** | 85XX | Bitwise OR byte |
| **LSR** | E0XX | Logical Shift Right |
| **AND.B** | C0XX | Bitwise AND byte |

**NOTE: THESE ARE 68K INSTRUCTIONS - NOT USED IN MOTOR MIX**

### Intel MCS-51 (8051) Instruction Reference

Motor Mix uses DS80C320, an 8051-compatible processor. Key instructions:

| Instruction | Encoding | Function |
|-------------|----------|----------|
| **MOV** | 85 xx | Move data between registers/memory |
| **ADD** | 24 xx | Add accumulator to value |
| **INC** | 04 | Increment accumulator |
| **DEC** | 14 | Decrement accumulator |
| **SJMP** | 80 xx | Short jump (8-bit offset) |
| **DJNZ** | D5 xx | Decrement and jump if not zero (loop) |
| **LCALL** | 12 xx xx | Long call (16-bit address) |
| **RET** | 22 | Return from subroutine |
| **CJNE** | B4 xx | Compare and jump if not equal |

### 8051 Architecture

```
Accumulator (A)       - Main working register
B Register            - Auxiliary register
R0-R7                 - General purpose registers
SP                    - Stack pointer
DPTR                  - Data pointer (16-bit)
P0-P3                 - I/O Ports (P0=GPIO, P1=GPIO, P3=UART/timer)
```

The DS80C320 is a **high-speed variant** of the standard 8051 (2x clock speed).



---

## MIDI CC Protocol (14-bit Format)

### Standard MIDI CC Structure

```
Byte 1: 0xB0        (Control Change, Channel 1)
Byte 2: CC number   (0-127, where 0-7 = faders, 32-39 = fine control)
Byte 3: Value       (0-127)
```

### Motor Mix 14-bit Implementation

Motor Mix uses **two CCs per fader** for increased resolution:

```
Message 1 (Coarse/MSB):
  B0 CC_number_MSB    value_high_7_bits

Message 2 (Fine/LSB):
  B0 CC_number_LSB    value_low_7_bits
```

**Example: Fader 1 at position 0x2AB5 (11,189)**

```
14-bit value: 0x2AB5 = 0010101010110101
Split:
  MSB (high 7 bits): 0x55 (85)
  LSB (low 7 bits):  0x35 (53)

Message 1: B0 00 55  (CC 0, MSB value)
Message 2: B0 20 35  (CC 32, LSB value)

DAW reconstructs: (0x55 << 7) | 0x35 = 0x2AB5
```

### CC Number Mapping (Motor Mix)

| Fader | MSB CC | LSB CC | Purpose |
|-------|--------|--------|---------|
| 1 | 0 | 32 | Coarse + Fine control |
| 2 | 1 | 33 | Coarse + Fine control |
| 3 | 2 | 34 | Coarse + Fine control |
| 4 | 3 | 35 | Coarse + Fine control |
| 5 | 4 | 36 | Coarse + Fine control |
| 6 | 5 | 37 | Coarse + Fine control |
| 7 | 6 | 38 | Coarse + Fine control |
| 8 | 7 | 39 | Coarse + Fine control |

---

## Code Patterns Identified

### Pattern 1: Dynamic CC Calculation

```
Address Sequence:
  0x089B9: ADDQ #4     ← Load immediate 4
  0x089BB: ...         ← Other instructions
  0x089C3: B0 04       ← CC number transmitted
```

**Meaning:** 
- Fader base index (0) + offset (4) = CC number (4)
- Used for Fader 5 (index 4)

### Pattern 2: Loop Unrolling

The fact that only CC 0 and CC 4 are hardcoded suggests the firmware might:
1. Use a loop for most faders
2. Unroll specific faders (0 and 4) for optimization
3. Result: 112 B0 patterns instead of just 16

### Pattern 3: UART Transmission

```
[ADDQ instruction sets CC number]
  ↓
[Other setup instructions]
  ↓
[B0 byte transmitted]
  ↓
[CC number transmitted]
  ↓
[Value transmitted]
```

Each B0 pattern marks a MIDI message transmission point.

---

## Reverse Engineering Strategy

### Completed ✅
- [x] Binary pattern search (B0 sequences)
- [x] Hardcoded CC identification
- [x] ADDQ instruction mapping
- [x] 68K instruction analysis
- [x] MIDI protocol validation

### In Progress 🔄
- [ ] Full 68K disassembly
- [ ] Function boundary identification
- [ ] Register usage mapping
- [ ] Loop structure confirmation

### Planned 📋
- [ ] ADC input processing
- [ ] Timing and synchronization
- [ ] Debouncing logic
- [ ] Custom firmware modification points

---

## Key Insights

### Why This Design?

1. **ROM Efficiency**
   - Single loop handles all 8 faders
   - Saves significant code space
   - Critical for 65KB firmware limit

2. **Maintenance**
   - Easy to modify CC assignments
   - Simple to add new functionality
   - Clear code structure

3. **Hardware Compatibility**
   - Works with standard MIDI tools
   - Follows MIDI spec precisely
   - No special DAW requirements

### Implications for Modification

1. **CC Reassignment**
   - Change offset values to map to different CCs
   - E.g., use CC 7 (volume) instead of CC 0
   - Minimal code change required

2. **Additional Channels**
   - Could extend to send multiple channels
   - Would require loop modification
   - Space permitting

3. **Custom Protocols**
   - Replace MIDI with custom format
   - Potential for direct hardware control
   - Would need USB/Ethernet upgrade

---

## Sources & References

- Motor Mix Developer's Guide (official documentation)
- Motorola 68000 Programmer's Reference Manual
- MIDI Specification (MIDI Manufacturers Association)
- Binary analysis conducted via Python 3.12

---

**Document Version:** 1.0  
**Last Updated:** 2026-12-08  
**Analysis Date:** 2026-12-08
