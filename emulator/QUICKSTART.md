# Motor Mix Emulator - Quick Start Guide

## 🚀 Launch in 30 seconds

### Option 1: Run the shell script (easiest)
```bash
cd emulator
./run.sh
```

### Option 2: Run Python directly
```bash
cd emulator
python3 motor_mix_emulator.py
```

## ✅ What You'll See

```
┌─────────────────────────────────────────────────────────────────────┐
│ 🎚️ Motor Mix Hardware Emulator                                      │
│                                                                     │
│ MIDI Out: [Virtual Port ▼] MIDI In: [Virtual Port ▼] [🔄 Refresh] [🔌 Connect] │
│                                                                     │
│ FADERS                                                              │
│ Fader 1    Fader 2    Fader 3    ... Fader 8                       │
│ ┌─────┐  ┌─────┐  ┌─────┐          ┌─────┐                       │
│ │     │  │     │  │     │  ...    │     │  ◄─── Drag these    │
│ │  ◄─ │  │  ◄─ │  │  ◄─ │          │  ◄─ │                       │
│ │     │  │     │  │     │          │     │                       │
│ │     │  │     │  │     │          │     │                       │
│ └─────┘  └─────┘  └─────┘          └─────┘                       │
│    0        0        0  ...            0                           │
│ CC0/CC32 CC1/CC33 CC2/CC34         CC7/CC39                       │
│                                                                     │
│ MIDI Monitor                                                        │
│ ✅ MIDI Connected - Out: Virtual Port | In: Virtual Port          │
│ TX: Fader 1 → 8192 (B0 00 40 | B0 20 00)                         │
│ TX: Fader 2 → 16383 (B0 01 7F | B0 21 7F)                        │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

## 🎯 Test with Ableton Live

1. **Open Ableton Live**
2. **Create a MIDI track**
3. **Open the Emulator** (`./run.sh`)
4. **Click "Connect MIDI"**
5. **Drag Fader 1** → Ableton receives CC 0 (MSB) and CC 32 (LSB)
6. **Map faders to parameters** using MIDI learn

## 🎛️ Understanding MIDI Values

Each fader sends **2 CC messages**:

| Fader | MSB CC | LSB CC | 14-bit Range | Example @ 50% |
|-------|--------|--------|--------------|---------------|
| 1     | CC 0   | CC 32  | 0-16383      | MSB=64, LSB=0 |
| 2     | CC 1   | CC 33  | 0-16383      | MSB=64, LSB=0 |
| 3     | CC 2   | CC 34  | 0-16383      | MSB=64, LSB=0 |
| ...   | ...    | ...    | ...          | ...           |
| 8     | CC 7   | CC 39  | 0-16383      | MSB=64, LSB=0 |

**Formula:**
```
14-bit_value = (MSB << 7) | LSB
```

## 🔌 MIDI Port Configuration

### Virtual Ports (Recommended for testing)
- Automatically creates virtual MIDI ports
- No physical hardware needed
- Works in any DAW
- Restart the emulator to reconnect

### Hardware Ports
- Select from your MIDI interface
- Requires the port to be already configured in macOS
- Use for testing with external synths

## 🐛 Debug Output

The MIDI Monitor shows:
- **TX:** Messages sent FROM the emulator
- **RX:** Messages received BY the emulator
- **Raw hex:** Complete MIDI byte sequence

Example: `TX: Fader 1 → 8192 (B0 00 40 | B0 20 00)`
- `B0` = Control Change on channel 1
- `00` = CC number 0 (Fader 1 MSB)
- `40` = Value 64 (8192 in 14-bit)
- `20` = CC number 32 (Fader 1 LSB)
- `00` = Value 0

## 🛠️ Troubleshooting

### "No MIDI ports found"
✓ Normal - emulator creates virtual ports automatically
✓ Select "(Virtual Port)" in both dropdowns
✓ Your DAW should see "Motor Mix Emulator Output"

### "MIDI setup error"
1. Check python-rtmidi is installed: `pip3 install python-rtmidi`
2. Restart the emulator
3. Click "🔄 Refresh" then "🔌 Connect"

### Faders not moving in DAW
1. Check MIDI input/output ports are correct
2. Verify DAW is set to listen on "Motor Mix Emulator Output"
3. Check Debug output for TX messages when you drag faders

## 📚 Next Steps

- **Extend with Buttons:** Add button CC mappings (see code comments)
- **Add Motor Feedback:** Implement MIDI-to-fader motorized movement
- **LCD Display:** Show parameter names received from DAW
- **LED Simulation:** Add visual feedback for LED control messages

## 📖 Documentation

- [Motor Mix Hardware Layout](../hardware/HARDWARE_LAYOUT.md)
- [Emulator Architecture](README.md)
- [Motor Mix Firmware Analysis](../documentation/)

---

**Happy controlling!** 🎚️🎵
