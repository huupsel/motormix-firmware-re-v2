# Port Reader 3 (0x14E5) - Button Input Handler

## Overview

**Function Address:** 0x14E5  
**Function Name:** `port_reader_3` or button port handler  
**Called From:** 0x1496 (via LCALL instruction)  
**Return Method:** RET (0x22)  
**Function Size:** ~26 bytes (5 main instructions + continuation)  

This function reads GPIO port input from RAM address 0x3A and processes button state changes with LED feedback.

---

## Decompiled Code / Disassembly

### Complete Disassembly

```
Address    Bytes              Instruction                      Comment
-------    -----              -----------                      -------
0x14E5     E5 3A             MOV A, 0x3A                      Load value from RAM 0x3A
0x14E7     04                INC A                            Increment accumulator
0x14E8     60 03             JZ 0x14ED                        Jump if result equals zero (falls through else)
0x14EA     D2 1A             SETB 0x1A                        Set LED bit 0x1A if A != 0
0x14EC     22                RET                              Return if A was non-zero

                              [Jump target when A == 0]
0x14ED     E5 6D             MOV A, 0x6D                      Load value from RAM 0x6D
0x14EF     B4 03 00          CJNE A, #0x03, 0x14F2           Compare A with 0x03
0x14F2     40 0C             JC 0x1500                        Jump if Carry (A < 0x03)
0x14F4     12 29 7D          LCALL 0x297D                     Call function at 0x297D
0x14F7     12 29 B7          LCALL 0x29B7                     Call function at 0x29B7
0x14FA     12 15 17          LCALL 0x1517                     Call function at 0x1517
0x14FD     D2 1A             SETB 0x1A                        Set LED bit 0x1A
0x14FF     22                RET                              Return
```

---

## Port Mapping & GPIO Analysis

### Input Port: RAM 0x3A

**Location:** Direct RAM address 0x3A  
**Type:** Input register/buffer (not direct hardware port)  
**Meaning:** Contains button state data from GPIO port(s)

The firmware uses RAM 0x3A as an input buffer that mirrors or stores GPIO port data, rather than reading directly from ports P0-P3.

**Likely Hardware Connection:**
- May be populated from P0 (Port 0, 0x80) or other GPIO port
- Could be result of pin-by-pin sampling from multiple ports
- Transferred to RAM 0x3A by another ISR or input handler

### Secondary Input: RAM 0x6D

**Location:** Direct RAM address 0x6D  
**Type:** State variable or counter  
**Meaning:** Used for state-dependent logic (compared with 0x03)

The function checks if 0x6D equals 0x03, suggesting a state machine or multi-step button processing logic.

### Output: Bit 0x1A (LED Feedback)

**Location:** Bit address 0x1A  
**Type:** Output bit (possibly port P1.2 or similar)  
**Meaning:** LED control line, set high when button conditions are met

**8051 Bit Addressing:**
- Bit address 0x1A corresponds to: **P1.2** (Port 1, bit 2)
- Alternative: Could be in lower RAM if bit-addressable

The function sets bit 0x1A (LED on) when:
1. Input from 0x3A is non-zero (button pressed), OR
2. When state variable 0x6D < 0x03 (early state condition)

---

## Bit Masking & Logic Operations

### Primary Logic: Input Value Test

```c
if (RAM[0x3A] != 0) {
    // Button is pressed or input is non-zero
    SET_BIT(0x1A);  // Turn on LED
    RETURN;
}
```

**Analysis:**
- **INC A** instruction adds 1 to the button value
- Result zero means original value was **0xFF** (all bits set)
- **JZ** (Jump if Zero) branches on this inverted test
- Effectively: "If button value is NOT 0xFF, turn on LED"

### Secondary Logic: State Machine Branch

```c
if (RAM[0x6D] == 0x03) {
    // State equals 0x03, do nothing (or handle normally)
    SKIP_TO_END;
} else if (RAM[0x6D] < 0x03) {
    // Early state (0x00, 0x01, 0x02)
    CALL(0x297D);        // State-specific handler
    CALL(0x29B7);        // State-specific handler
    CALL(0x1517);        // State-specific handler
    SET_BIT(0x1A);       // Turn on LED
    RETURN;
} else {
    // State > 0x03, jump to 0x1500
    // (not shown in this snippet)
}
```

**Analysis:**
- **CJNE A, #0x03, 0x14F2** compares A with 0x03
  - Sets Carry flag if A < 0x03
- **JC 0x1500** jumps if A < 0x03 (Carry set)
- Multiple function calls suggest complex state handling

### No Direct Port Bit Masking

This function does NOT explicitly mask individual bits. Instead:
- Treats 0x3A as a whole byte value
- Relies on pre-processing by caller (port bit extraction happened elsewhere)
- Output is a single LED bit (0x1A) set high or low

---

## Return Value Meaning

This function does NOT return a value in the traditional sense (it's a void function).

**Side Effects (Actual Purpose):**

1. **LED Control** - Sets or clears bit 0x1A based on button state
2. **State Machine Advancement** - Processes through states 0x00 → 0x03
3. **Multi-call Delegation** - For states < 0x03, calls helper functions at:
   - 0x297D (state handler 1)
   - 0x29B7 (state handler 2)
   - 0x1517 (state handler 3)

**Implicit Return Behavior:**
- Always returns via RET instruction
- Carry flag / Accumulator may contain state info (unclear without analyzing called functions)

---

## Control Flow Diagram

```
                    PORT_READER_3 (0x14E5)
                            │
                            ├─→ Load 0x3A (button input) into A
                            │
                            ├─→ INC A (increment)
                            │
                            ├─→ JZ check (did it become zero?)
                            │
              ┌─────────────┴──────────────┐
              │ No (A ≠ 0)                 │ Yes (A == 0)
              │                            │
              ├─→ SETB 0x1A (LED on)       ├─→ MOV A, 0x6D (load state)
              │                            │
              ├─→ RET                      ├─→ CJNE A, #0x03
              │                            │
              │                            └─→ Split on (A < 0x03)?
              │                                │
              │                      ┌─────────┴──────────┐
              │                      │ Yes (A < 0x03)     │ No
              │                      │                    │
              │                      ├─→ LCALL 0x297D    └─→ JC 0x1500
              │                      ├─→ LCALL 0x29B7       (handle > 0x03)
              │                      ├─→ LCALL 0x1517
              │                      ├─→ SETB 0x1A
              │                      ├─→ RET
              │                      │
              └──────────────────────┘
                                           END
```

---

## Function Purpose Summary

**Primary Function:** Button input debouncing and LED feedback control

**Key Operations:**
1. **Input Reading** from buffered GPIO data (RAM 0x3A)
2. **Debounce Logic** via state variable (RAM 0x6D)
3. **LED Feedback** to bit 0x1A (P1.2)
4. **Multi-state Handling** with branching state machine

**Called When:**
- Main loop or ISR periodically calls LCALL 0x14E5 (from 0x1496)
- Likely part of input scanning/debouncing cycle

**Hardware Connections:**
- **Input:** GPIO port (pre-buffered at RAM 0x3A)
- **Output:** LED control bit 0x1A

---

## Related Functions & Addresses

| Address | Function | Purpose |
|---------|----------|---------|
| 0x297D  | Handler 1 | Called when 0x6D < 0x03 (early state) |
| 0x29B7  | Handler 2 | Called when 0x6D < 0x03 (early state) |
| 0x1517  | Handler 3 | Called when 0x6D < 0x03 (early state) |
| 0x1500  | Handler 4 | Jump target when 0x6D >= 0x03 (later state) |
| 0x1496  | Caller   | LCALL to this function |

---

## Implementation Notes

### 8051 Architecture Details

**RAM Regions Used:**
- 0x3A: Direct RAM (possibly in bit-addressable section 0x20-0x2F, but stored at 0x3A)
- 0x6D: Direct RAM

**Port Addresses:**
- 0x1A: Bit address (likely P1.2 = 0x90 + bit 2)
- When addressing bits in 8051: bit_addr = port_addr * 8 + bit_number
- P1.2 → bit_addr = 0x90 * 8 + 2 = NOT DIRECTLY 0x1A
- Likely bit 0x1A is in lower RAM if-addressable area

### Bit Indexing

8051 bit addressing for SFR:
```
Port P1 (0x90) bits:
  P1.0 → bit 0x80
  P1.1 → bit 0x81
  P1.2 → bit 0x82  (possibly our LED bit)
  P1.3 → bit 0x83
  ...
```

If 0x1A refers to RAM bit-addressable area (0x00-0x1F):
```
RAM bits:
  0x00-0x07 → byte at 0x00
  0x08-0x0F → byte at 0x01
  0x10-0x17 → byte at 0x02
  0x18-0x1F → byte at 0x03
  
  Bit 0x1A → byte 0x03, bit 2 (bit 0x1A = 0x03 * 8 + 2)
```

---

## Technical Terminology

| Term | Meaning |
|------|---------|
| MOV A, 0x3A | Copy value from RAM address 0x3A into Accumulator |
| INC A | Add 1 to Accumulator |
| JZ | Jump if Zero (branch if Accumulator == 0) |
| SETB | Set Bit (make bit = 1, turn on output) |
| CJNE | Compare and Jump if Not Equal |
| JC | Jump if Carry set (branch if previous operation set Carry flag) |
| RET | Return from function |
| Carry flag | Set by comparison operations; Carry = 1 when A < immediate value |

---

## Remaining Questions

1. **Which GPIO port is 0x3A reading from?** (P0, P1, P2, P3, or combination)
2. **What populates RAM 0x3A?** (Direct port read, ISR, or another handler)
3. **What do functions at 0x297D, 0x29B7, 0x1517 do?** (State handlers for debouncing logic)
4. **What happens at 0x1500?** (Handler for state >= 0x03)
5. **Exact meaning of state variable 0x6D?** (Debounce counter, button ID, or mode flag)

---

## See Also

- [8-ROTARY-ENCODERS.md](./8-ROTARY-ENCODERS.md) - Encoder input handling
- [PUSH_ENCODER.md](./PUSH_ENCODER.md) - Push button with encoder
- [7-SEGMENT_DISPLAY.md](../display/7-SEGMENT_DISPLAY.md) - Display feedback
- [BUTTONS.md](../../../BUTTONS.md) - Button MIDI mapping (button IDs & LED feedback patterns)
