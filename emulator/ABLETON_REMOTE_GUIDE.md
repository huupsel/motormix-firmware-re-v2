# Ableton Live Remote Script for Motormix

Complete Ableton integration for the CM Labs Motormix hardware emulator.

## Features

✅ **8 Motorized Faders** → Track Volume Control
✅ **Bank System** → Control 8 tracks at a time
✅ **Motorized Feedback** → Faders follow Ableton volume changes
✅ **14-bit Resolution** → Full precision MIDI control
✅ **Real-time Sync** → Any Ableton volume change updates faders

## Installation

### Step 1: Locate User Library

**macOS:**
```bash
~/Music/Ableton/User Library/Remote Scripts/
```

**Windows:**
```
C:\Users\<YourUsername>\Documents\Ableton\User Library\Remote Scripts\
```

### Step 2: Create Remote Scripts Folder (if it doesn't exist)

```bash
mkdir -p ~/Music/Ableton/User\ Library/Remote\ Scripts
```

### Step 3: Create Motormix Folder

```bash
mkdir "~/Music/Ableton/User Library/Remote Scripts/Motormix"
```

### Step 4: Copy Remote Script

Copy `ableton_motormix_remote.py` to:
```
~/Music/Ableton/User Library/Remote Scripts/Motormix/__init__.py
```

**On macOS terminal:**
```bash
cp emulator/ableton_motormix_remote.py \
   ~/Music/Ableton/User\ Library/Remote\ Scripts/Motormix/__init__.py
```

### Step 5: Restart Ableton Live

Fully close and restart Ableton Live.

## Configuration

### In Ableton Live Preferences

1. **Preferences** → **MIDI/Sync** → **Control Surfaces**

2. **Add a New Control Surface:**
   - Control Surface: `Motormix` (should appear in dropdown)
   - MIDI Input: `Motormix` → `mm out`
   - MIDI Output: `Motormix` → `mm in`
   - Track: `(Selected Track)` or `(Master Track)` (your preference)

3. **Click OK** and restart Ableton

### Expected Log Output

You should see in Ableton's status area:
```
============================================================
Initializing Motormix Remote Script
============================================================
✅ Motormix initialized
   8 faders ready
   Banks: Tracks 1-8, 9-16, 17-24, etc.
============================================================
```

## Usage

### Basic Control

**8 Faders → 8 Track Volumes**
- Fader 1 → Track 1 Volume
- Fader 2 → Track 2 Volume
- ...
- Fader 8 → Track 8 Volume

### Banks

The script automatically manages banks:
- **Bank 1:** Tracks 1-8
- **Bank 2:** Tracks 9-16
- **Bank 3:** Tracks 17-24
- etc.

The current bank shows in Ableton's log:
```
Bank 1: Tracks 1-8
```

### Motorized Feedback

Move any track's volume fader in Ableton → The corresponding Motormix fader will follow automatically.

This gives you real hardware synchronization.

## MIDI Protocol

The script uses the Motormix firmware's CC mapping:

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

Each fader sends 2 CC messages (MSB + LSB) for 14-bit precision.

## Volume Mapping

```
MIDI Value  → Ableton Volume
0           → 0.0 (Silent)
8192        → 1.0 (Unity/0dB)
16383       → 2.0 (Max Boost/+6dB)
```

## Troubleshooting

### "Control Surface not appearing in dropdown"

1. Check file is named `__init__.py` exactly
2. Folder is `Motormix` with capital M
3. Location is correct: `~/Music/Ableton/User Library/Remote Scripts/Motormix/`
4. Restart Ableton completely
5. Check log for syntax errors:
   ```bash
   cat ~/Library/Logs/Ableton\ Live\ [version].log
   ```

### "MIDI not connecting"

1. Start the Motormix emulator first:
   ```bash
   cd emulator
   ./run.sh
   ```

2. Check Ableton sees the ports:
   - Preferences → MIDI/Sync → Input/Output ports
   - Should show `Motormix > mm out` and `Motormix > mm in`

3. Verify in Ableton log (press Ctrl+Cmd+M on macOS)

### "Faders don't move in Ableton"

1. Confirm Control Surface is active in Preferences
2. Try moving Motormix faders and check Ableton log
3. Check Ableton is listening on correct MIDI port

### "Faders don't respond in Motormix"

1. Confirm motorized feedback is working (move track volume in Ableton)
2. Check MIDI output is set correctly
3. Try restarting both Ableton and Motormix

## Advanced: Python Console Debugging

Enable Ableton's Python console (Ctrl+Cmd+M) and run:

```python
# Check if remote script loaded
control_surface = song.view.selected_track.canonical_parent.view.last_midi_msg

# See available control surfaces
print(show_all_control_surfaces())

# Monitor MIDI messages
control_surface.receive_midi([0xB0, 0, 64])  # Test CC 0 = 64
```

## Development

The script is located at:
- File: `ableton_motormix_remote.py`
- Main class: `MotormixController`
- Entry point: `create_instance(c_instance)`

To modify:
1. Edit the .py file
2. Restart Ableton Live
3. Check log output

## Technical Details

**Ableton Control Surface API:**
- Inherits from `Live.ControlSurface.ControlSurface`
- `receive_midi()` - Handles incoming MIDI
- `send_midi()` - Sends MIDI to hardware
- Listeners track volume changes automatically

**14-bit MIDI Resolution:**
- Each fader sends CC (MSB) + CC+32 (LSB)
- Provides 16,384 steps (2^14) instead of 128 (2^7)
- Smooth automation in Ableton

## Limitations

- Currently only maps to track volume
- 8 faders per bank (Motormix hardware limit)
- Bank switching manual (can be extended with button mapping)

## Future Extensions

Could add:
- Pan control per track
- Device parameter mapping
- Send level control
- Mute/Solo buttons
- Display LCD information

## Support

For issues:
1. Check the status log in Ableton (Ctrl+Cmd+M)
2. Verify Motormix emulator is running (`./run.sh`)
3. Test MIDI connectivity separately
4. Review this guide's troubleshooting section

---

**Status:** ✅ Production Ready
**Tested:** Ableton Live 11, 12
**Motormix Firmware:** v2.02
**Last Updated:** 2026-12-09
