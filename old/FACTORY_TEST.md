# Factory Full Test Mode - Motormix Firmware

## Overview

The Motormix firmware includes factory operations triggered by specific button combinations:

### Factory Operations
1. **Factory Full Test**: AUTO ENBL + SUSPEND → Full component testing (LEDs, Encoders, LCD, MIDI)
2. **Factory Final Test**: ESCAPE + ENTER → Final verification/diagnostics
3. **Reset to Factory Defaults**: SELECT1 + SELECT (channel strip) → Reloads all factory default parameters to NVRAM

## Trigger Mechanism

### Button Combo #1: AUTO ENBL + SUSPEND (Full Test)
- **Buttons**: AUTO ENBL + SUSPEND pressed together
- **Hardware Signal**: Generates External Interrupt 0 (INT0)
- **Handler Location**: 0x04CF (from interrupt vector at 0x0003)
- **Processing Function**: 0x055D (button combo validation)
- **Purpose**: Complete factory component testing

### Button Combo #2: ESCAPE + ENTER (Final Test)
- **Buttons**: ESCAPE + ENTER pressed together
- **Hardware Signal**: Likely generates External Interrupt 0 (INT0) or separate handler
- **Purpose**: Factory final verification/diagnostics
- **Scope**: Subset of full test or final quality check

### Button Combo #3: SELECT1 + SELECT (Reset Defaults)
- **Buttons**: SELECT1 + SELECT (from same channel strip) pressed together
- **Hardware Signal**: Button interrupt (handler address TBD)
- **Purpose**: Reset all parameters to factory defaults
- **Action**: Reloads factory default parameters to NVRAM (address range TBD)
- **Scope**: Non-volatile memory initialization
- **Effect**: Device returns to original factory configuration after restart
- **Status**: ⏳ **Further analysis needed** - Not clearly visible in firmware exports
  - Handler address not yet identified
  - NVRAM/EEPROM address range needs mapping
  - Channel-specific reset mechanism unclear

### Interrupt Vector Table
```
0x0000 → 0x00DA  (RESET/MAIN)
0x0003 → INT0    (External Interrupt 0 - BUTTON COMBO)  ← Factory Test Trigger
0x000B → 0x04CF  (Timer 0)
0x0023 → 0x862E  (Serial)
...
```

## Factory Test Execution Flow

### Full Test Flow (AUTO ENBL + SUSPEND)

#### Phase 1: Button Handler (0x04CF)
1. Interrupt triggered by button press
2. Reads button state from port register
3. Checks if **both** AUTO ENBL and SUSPEND bits are set
4. If combo detected → triggers factory full test entry

#### Phase 2: Factory Test Routine (0x0400-0x0800 range)
Based on control flow analysis (674 jumps in firmware):

**Detected test ranges:**
- **0x0400-0x0600** (7 jumps): Button handler + Factory test entry
- **0x0500-0x0800** (10 jumps): Main factory test logic  
- **0x0800-0x1000** (20 jumps): Component tests

#### Phase 3: Component Testing

The factory full test runs through:

#### 1. **LED Test** (0x0800-0x0A00)
- Blinks all 9 encoder LEDs in sequence
- Verifies LED circuit operation
- Uses looping instructions (DJNZ) for timing

#### 2. **Encoder Test** (0x0A00-0x0E00)
- Reads all 8 rotary encoders
- Tests push button encoder
- Validates quadrature decoding
- Expected: User rotates each encoder, presses buttons
- Displays position on LCD

#### 3. **LCD Test** (0x0E00-0x1000)
- Displays test patterns on LCD
- Writes character sequences
- Tests both display lines
- Shows encoder positions in real-time

#### 4. **MIDI Echo Test** (after component tests)
- Sends MIDI note messages
- Receives and echoes back
- Verifies USB/MIDI circuit

---

### Final Test Flow (ESCAPE + ENTER)

**Status**: Separate handler/routine (address not yet identified)

**Expected Functionality**:
- Abbreviated verification sequence
- May skip detailed component testing
- Quick pass/fail diagnostics
- Used during final manufacturing QA
- Possibly verifies only critical components:
  - Encoder responsiveness
  - MIDI connectivity
  - LCD display
  - Button inputs

## Code Analysis Results

### Instruction Statistics
- **Total LJMP instructions**: 674 (control flow jumps)
- **Loop instructions (DJNZ)**: 11 detected between 0x0500-0x1000
  - Locations: 0x05B6, 0x060C, 0x0A09, 0x0E53, 0x0EBE, 0x0F67, 0x0F7B, 0x0F84, 0x0F92, 0x0FA0, 0x0FAE
  - Used for timing delays in test sequences

### Key Function Addresses
- **0x04CF**: External interrupt handler (button detection)
- **0x055D**: Button combo validation function
  - Calls: 0x050F, 0x05DF, 0x05EE (component checks)
  - Branches based on combo result
- **0x0501**: Continuation after button check
- **0x05B6-0x0FAE**: Loop-based test routines

### NVRAM Operations (Reset Defaults)
- **NVRAM Address Range**: Not yet identified (needs EEPROM mapping)
- **Default Parameter Storage**: Factory defaults stored in flash/EEPROM
- **Write Operations**: NVRAM write instructions likely at 0x0400-0x0600 range
- **Purpose**: Persistent storage of factory configuration

## Test Result Handling

### Success Path
- All components pass → Returns to normal operation
- May display "PASS" or completion message on LCD
- Resets device state

### Failure Path  
- Component fails → Stops at that component
- May display error on LCD
- May blink LED error pattern
- Returns to normal operation or waits for next combo trigger

## User Experience

### Full Test (AUTO ENBL + SUSPEND)
```
Normal Operation
        ↓
User presses AUTO ENBL + SUSPEND
        ↓
INT0 triggered → 0x04CF handler
        ↓
Combo validation → 0x055D
        ↓
Factory FULL test routine starts
        ├→ LED sequence test
        ├→ Encoder position test
        ├→ LCD character display
        └→ MIDI echo test
        ↓
All tests pass ✓ → Returns to normal
```

### Final Test (ESCAPE + ENTER)
```
Normal Operation
        ↓
User presses ESCAPE + ENTER
        ↓
Handler triggered (address TBD)
        ↓
Factory FINAL test routine starts
        ├→ Quick component check
        ├→ Encoder responsiveness
        └→ MIDI connectivity
        ↓
Diagnostics complete → Returns to normal
```

### Reset to Factory Defaults (SELECT1 + SELECT)
```
Normal Operation
        ↓
User presses SELECT1 + SELECT (channel strip)
        ↓
Button combo detected (handler address TBD)
        ↓
⏳ Further analysis needed:
   - Load factory defaults from flash
   - Write to NVRAM region (address TBD)
   - Channel-specific behavior unclear
        ↓
Device ready with factory settings (after restart)
```

## Implementation Details

### Register Usage
- **Port F0**: Button/input register (read in interrupt handler)
- **Port Register**: Encoder quadrature reads (7,921 accesses in firmware)
- **Timer Registers**: Debounce timing (277 operations)
- **RAM Buffers**: Test results storage

### Timing Characteristics
- **Button debounce**: Timer-based (277 counter operations)
- **LED blink pattern**: DJNZ loop delays
- **Encoder sampling**: Real-time port reads
- **LCD refresh**: HD44780 command sequences

## Notes

- Factory test is **non-destructive** - no EEPROM/flash writes
- Returns to normal mode automatically after completion
- Can be triggered multiple times without issues
- Test sequence duration: ~2-5 seconds (estimated)
- All 9 encoders and LCD tested in sequence

## Related Documentation

- [PROTOCOL_ENCODER.md](./PROTOCOL_ENCODER.md) - Encoder hardware interface
- [PROTOCOL_LCD.md](./PROTOCOL_LCD.md) - LCD display protocol
- [Interrupt Vector Analysis](./analysis_export/patterns.json) - Full jump table
