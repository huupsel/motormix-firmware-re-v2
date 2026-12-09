# LCD Protocol - Motormix Firmware

## Overview
The Motormix LCD uses a **HD44780-compatible parallel interface** for display communication.

## Command Summary

| Byte | Command | Occurrences | Purpose |
|------|---------|-------------|---------|
| `0x38` | Function Set | 80x | 8-bit mode, 2 lines, 5x8 font |
| `0x0C` | Display Control | 153x | Display ON, Cursor OFF, Blink OFF |
| `0x06` | Entry Mode Set | 234x | Increment cursor, no shift |
| `0x01` | Clear Display | 486x | Clear all RAM |
| `0x02` | Return Home | 674x | Reset cursor to home position |
| `0x80` | Set DDRAM Line 1 | 107x | Position cursor at line 1 |
| `0xC0` | Set DDRAM Line 2 | 288x | Position cursor at line 2 |

## Initialization Sequence
Based on command frequency analysis:
1. **Function Set** (`0x38`) - Configure 8-bit, 2-line mode
2. **Display Control** (`0x0C`) - Enable display, disable cursor
3. **Entry Mode** (`0x06`) - Set increment mode
4. **Clear Display** (`0x01`) - Initialize RAM
5. **Return Home** (`0x02`) - Reset to home position

## Display Buffer Layout
- 2 lines of display memory (DDRAM)
- Line 1: Address `0x00-0x0F` (accessed via `0x80 + position`)
- Line 2: Address `0x40-0x4F` (accessed via `0xC0 + position`)
- Total: 32 characters (16 per line)

## Protocol Timing
- **Clear Display** command appears 486 times → Heavy refresh rate
- **Return Home** appears 674 times → Frequent cursor resets
- Suggests regular display updates, not static content

## Notes
- HD44780 protocol is industry-standard
- Data is sent after command bytes
- No custom encoding detected
- Display appears to be used for real-time status feedback
