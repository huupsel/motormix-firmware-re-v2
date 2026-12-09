#!/usr/bin/env python3
"""
Ghidra analysis script for Motor Mix firmware
Focus: LCD bitmap patterns and SysEx graphics handler
"""

# Key addresses to investigate:
# 0x030C   - Graphics command (0x11) 
# 0x00515  - Graphics handler pattern
# 0x00683  - Another 0x11 pattern
# 0x0A99   - Complex 0x11 pattern
# 0x867C   - UART write location
# 0x3F5E   - LCD write driver (from earlier analysis)
# 0x3A6D   - LCD initialization
# 0x17A9   - Bitmap sequences start

# When Ghidra loads, use this to:
# 1. Set breakpoint at 0x0030C (Graphics handler entry?)
# 2. Navigate to 0x3A6D (LCD init) and trace the character bitmap loads
# 3. Find the bitmap pattern definitions (likely near 0x17A9)
# 4. Trace SysEx handler: input → 0x11 → graphics output → LCD write

# Graphics command structure hypothesis:
# F0 00 01 0F 00 11 TYPE CHANNEL VALUE F7
#              ↓↓ 
#              0x11 = Graphics display command

# In Ghidra:
# 1. Goto 0x0030C, 0x00515, 0x00683 → Find graphics dispatcher
# 2. Goto 0x0867C → Analyze UART write handler
# 3. Goto 0x3A6D → Find LCD init and bitmap loading
# 4. Cross-reference calls to 0x3F5E (LCD write)

print("Ghidra analysis ready!")
print()
print("Priority addresses to investigate:")
print("  0x0030C  - Graphics command dispatcher (?)") 
print("  0x00515  - Graphics handler pattern")
print("  0x00683  - Another 0x11 pattern")
print("  0x3F5E   - LCD write driver")
print("  0x3A6D   - LCD initialization")
print("  0x17A9   - Bitmap pattern start")
print("  0x0867C  - UART write handler")
print()
print("Analysis tasks:")
print("  1. Find where SysEx 0x11 (graphics) command is handled")
print("  2. Locate bitmap pattern definitions (8×8 character data)")
print("  3. Trace TYPE → character code mapping")
print("  4. Find value → intensity calculation")
print()
