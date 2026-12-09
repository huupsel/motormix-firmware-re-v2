# Motor Mix Emulator

A Python-based hardware emulator for the Elektron Motor Mix controller with full macOS MIDI support.

## Features

✅ **8 Motorized Faders** - Vertical sliders simulating Motor Mix faders  
✅ **14-bit MIDI CC Output** - CC 0-7 (MSB) + CC 32-39 (LSB) per fader  
✅ **macOS MIDI I/O** - Native Core MIDI send/receive via rtmidi  
✅ **Real-time Feedback** - Display CC values, raw MIDI data  
✅ **Virtual MIDI Ports** - Create virtual ports for DAW connectivity  
✅ **Firmware Logic** - Emulates Motor Mix firmware CC calculation  

## Requirements

- Python 3.8+
- macOS (for Core MIDI support)
- PyQt6 (GUI framework)
- python-rtmidi (MIDI I/O)

## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
# Run the emulator
python motor_mix_emulator.py
```

Then:
1. Select MIDI output port (or use virtual port)
2. Select MIDI input port (optional, for feedback from DAW)
3. Click "Connect MIDI"
4. Drag faders to send CC messages to your DAW

## Architecture

### MotorMixFirmware Class
Emulates the firmware MIDI logic:
- Fader index (0-7) → CC calculation (dynamic)
- 14-bit value splitting (MSB + LSB)
- MIDI message generation

### MIDI Protocol

| Fader | CC MSB | CC LSB | Range |
|-------|--------|--------|-------|
| 1     | 0      | 32     | 0-16383 |
| 2     | 1      | 33     | 0-16383 |
| 3     | 2      | 34     | 0-16383 |
| 4     | 3      | 35     | 0-16383 |
| 5     | 4      | 36     | 0-16383 |
| 6     | 5      | 37     | 0-16383 |
| 7     | 6      | 38     | 0-16383 |
| 8     | 7      | 39     | 0-16383 |

Each fader sends **two CC messages**:
1. MSB (CC 0-7): Upper 7 bits of 14-bit value
2. LSB (CC 32-39): Lower 7 bits of 14-bit value

### Value Encoding

```
14-bit value = (MSB << 7) | LSB
```

Example: Fader 1 at 50%
- 14-bit value: 8192
- MSB (CC 0): 64
- LSB (CC 32): 0

## Testing with DAW

### Ableton Live
1. Create a new track
2. Add a device with MIDI-mappable parameters
3. MIDI map to Motor Mix Emulator output
4. Move faders to control parameters

### Logic Pro
1. Enable Environment window
2. Create MIDI fader bank pointing to Motor Mix Emulator
3. Assign faders to control plugin parameters

## Extending

The emulator is modular and can be extended:

### Add Button Support
Extend `MotorMixFirmware` with button CC mappings

### Add Motorized Feedback
Implement MIDI input handler to drive fader positions from DAW

### Add LCD Display
Add a text label widget showing parameter names from MIDI

## Known Limitations

- No button support yet (focus on fader testing)
- No motorized feedback (one-way fader control)
- No LED feedback simulation
- Fader dynamics/smoothing not implemented

## References

- Motor Mix Hardware Layout: `../hardware/HARDWARE_LAYOUT.md`
- Firmware Analysis: `../documentation/`
- MIDI CC Protocol: CC 0-7 (MSB), CC 32-39 (LSB)

## License

Educational use only - for Motor Mix firmware reverse engineering

---

**Status:** Beta - Core fader functionality working  
**Last Updated:** 2026-12-09  
**Author:** @huupsel
