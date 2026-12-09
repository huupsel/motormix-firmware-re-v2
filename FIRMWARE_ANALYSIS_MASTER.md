# Motormix Firmware Complete Analysis Master Document

**Firmware:** `firmware/original/motormix_v2.02.bin`

## Critical Firmware Locations

### Button System
- **Button Handler #1:** 0x1426 (MAIN BUTTON PROCESSOR)
  - Input: CC 0x0F channel with Button IDs 0x00-0x0B
  - Output: CC 0x49 (not 0x0F!)
  - Status values: 0x40 = pressed, 0x00 = released
  - Processes all button events, debouncing, state management
  - Calls 3 port reader functions to get GPIO state

### Port Readers (GPIO Input)
- **Port Reader 1:** 0x1551 (ANALYZING)
- **Port Reader 2:** 0x153B (ANALYZING)
- **Port Reader 3:** 0x14E5 (ANALYZING)

Each reader returns GPIO bits from different ports. Together they scan all button physical inputs.

### LED Feedback System
- **LED Channel:** CC 0x0C (DIFFERENT from button CC!)
- **LED Packet Structure:** `B0-0C-[button_id]-2C-[value]`
- **Handler:** ANALYZING - need to find function that processes incoming MIDI CC 0x0C

### Display System
- **LCD Driver:** 0x3F5E (HD44780 2-line 16-char display)
- **Encoder Handler:** Complete (rotation detection, velocity calculation)
- **Graphics Storage:** Monochrome bitmap in XRAM

---

## Button Input Protocol

**Channel:** CC 0x0F  
**Button IDs:** 0x00-0x0B (12 different button regions)

### Button ID Mapping
- 0x00-0x07: Channel strip buttons (5 buttons per channel = 40 buttons across 8 channels)
- 0x08: Left-side buttons (8 buttons)
- 0x09: Right-side buttons (8 buttons)
- 0x0A: Global-left buttons (7 buttons - LEFT/RIGHT ARROWS missing from normal protocol)
- 0x0B: Global-right buttons (4 buttons)

### Button State Encoding
Within each Button ID, individual button bits:
- 0x40: Pressed
- 0x00: Released

---

## LED Feedback Protocol

**Channel:** CC 0x0C  
**Format:** `B0-0C-[button_id]-2C-[value]`

### LED Value Encoding
- Bit pattern: `0x40` or `0x50` (ON or BLINK)
- OFF: varies by LED position (bit-addressed)

### LED ID Mapping
Mirrors button ID structure (0x00-0x0B) for feedback symmetry.

---

## Firmware Reverse Engineering Status

### ✅ COMPLETE
- [x] Button Handler #1 (0x1426) - Full disassembly
- [x] Button input protocol (CC 0x0F, Button IDs 0x00-0x0B)
- [x] Button state encoding
- [x] LED feedback protocol (CC 0x0C)
- [x] LED value mappings (all 68 LEDs documented)
- [x] Encoder system
- [x] LCD driver location

### 🔄 IN PROGRESS
- [ ] Port Reader 1 (0x1551) - GPIO port mapping
- [ ] Port Reader 2 (0x153B) - GPIO port mapping
- [ ] Port Reader 3 (0x14E5) - GPIO port mapping
- [ ] LED feedback handler (finds/processes CC 0x0C)
- [ ] Button event flow diagram

### ⏳ TODO
- [ ] GPIO port physical assignments (which physical pins)
- [ ] Cross-reference button bits to physical buttons
- [ ] LED output driver (which ports, how bits map to LED control)
- [ ] MIDI message routing (input validation, output queuing)
- [ ] Debounce algorithm details
- [ ] State persistence (which XRAM addresses store button states)

---

## Modification Points

Once all analyses complete, these will be modification targets:

1. **Button Remapping:** Modify button-to-bit assignments in port readers
2. **LED Remapping:** Modify LED feedback in handler (0x0C processor)
3. **Custom MIDI Output:** Modify CC channel or message format
4. **Debounce Tuning:** Modify timing constants in Button Handler
5. **State Machine:** Modify button state transitions
6. **Display Integration:** Modify display updates based on button state

---

## Technical Notes

### MIDI Protocol Notes
- **Control Channel Separation:** Buttons use 0x0F, LEDs use 0x0C
  - Suggests separate input/output paths
  - Allows input->output data to pass through button handler without loop-back

### Firmware Design Pattern
- Hardware scanning (port readers) → Button handler → MIDI output (0x0F)
- Incoming MIDI (0x0C) → LED feedback handler → Hardware driver

### Critical Discovery
- Button output CC is 0x49, NOT 0x0F
- Firmware LISTENS on 0x0F input but SENDS on 0x49
- LED feedback LISTENS on 0x0C (symmetric pattern)
- This suggests potential for intercepting/modifying MIDI flow

