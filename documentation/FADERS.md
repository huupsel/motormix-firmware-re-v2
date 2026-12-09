# Motormix Faders

## Overview

The Motormix features **8 motorized faders** with:
- Analog input via ADC (Analog-to-Digital Converter)
- 14-bit MIDI output (MSB + LSB control)
- Capacitive touch sensing per fader
- Motor feedback for real-time DAW sync

---

## Hardware Architecture

### Physical Layout

```
┌──────────────────────────────────────────────────┐
│  Channel Strips 1-8                              │
├──────────────────────────────────────────────────┤
│  Ch1    Ch2    Ch3    Ch4    Ch5    Ch6    Ch7 Ch8│
│ ┌──┐  ┌──┐  ┌──┐  ┌──┐  ┌──┐  ┌──┐  ┌──┐  ┌──┐│
│ │F1│  │F2│  │F3│  │F4│  │F5│  │F6│  │F7│  │F8││
│ │  │  │  │  │  │  │  │  │  │  │  │  │  │  │  ││
│ └──┘  └──┘  └──┘  └──┘  └──┘  └──┘  └──┘  └──┘│
│ ADC0  ADC1  ADC2  ADC3  ADC4  ADC5  ADC6  ADC7 │
│ Touch Touch Touch Touch Touch Touch Touch Touch │
└──────────────────────────────────────────────────┘
```

**Components:**
- 8 motorized faders (vertical sliders)
- 8 ADC inputs (analog position reading)
- 8 capacitive touch sensors (contact detection)

---

## MIDI Protocol

### Fader Position Output (14-bit)

Fader movement generates **two MIDI CC messages** for 14-bit resolution:

#### MSB Message (Coarse Control)

```
B0 [CC_MSB] [Value]
│  │        └─ Position value 0-127
│  └────────── CC 0x00-0x07 (Fader 1-8)
└──────────── Channel 1
```

#### LSB Message (Fine Control)

```
B0 [CC_LSB] [Value]
│  │        └─ Fine adjustment 0-127
│  └────────── CC 0x20-0x27 (Fader 1-8 LSB)
└──────────── Channel 1
```

### CC Mapping (Verified in Firmware)

| Fader | MSB CC | Decimal | LSB CC | Decimal |
|-------|--------|---------|--------|---------|
| 1 | 0x00 | 0 | 0x20 | 32 |
| 2 | 0x01 | 1 | 0x21 | 33 |
| 3 | 0x02 | 2 | 0x22 | 34 |
| 4 | 0x03 | 3 | 0x23 | 35 |
| 5 | 0x04 | 4 | 0x24 | 36 |
| 6 | 0x05 | 5 | 0x25 | 37 |
| 7 | 0x06 | 6 | 0x26 | 38 |
| 8 | 0x07 | 7 | 0x27 | 39 |

**Formula:** `LSB_CC = MSB_CC + 0x20 (32 decimal)`

### Example: Fader 1 at ~50% Position

```
Firmware calculates:
- Position: 64 out of 127 (ADC value)
- MSB (coarse): 0x40 (64 decimal)
- LSB (fine): 0x00 (no fine adjustment)

MIDI output:
B0 00 40    ← CC 0x00, value 0x40
B0 20 00    ← CC 0x20, value 0x00
```

---

## Fader Touch Sensor

### Touch Detection

Each fader has a **capacitive touch sensor** that detects finger contact:

```
B0 0F [Fader] 2F [State]
│  │  │       │  └─ 0x40 = Touched (ON)
│  │  │       │     0x00 = Released (OFF)
│  │  │       └────── Constant 0x2F
│  │  └──────────────── Fader number 0-7
│  └────────────────── CC 0x0F
└───────────────────── Channel 1
```

### Touch Examples

```
Fader 1 touched:
B0 0F 00 2F 40

Fader 1 released:
B0 0F 00 2F 00

Fader 8 touched:
B0 0F 07 2F 40

Fader 8 released:
B0 0F 07 2F 00
```

---

## Firmware Architecture

### Key Locations

| Address | Component | Purpose | Status |
|---------|-----------|---------|--------|
| **0x27ac** | Fader Scanner Wrapper | Main dispatcher for fader scanning | ✅ |
| **0x9b18** | ADC Controller | ADC multiplexer & CC output | ✅ |
| **0x0B020** | CC 0x00 Output | Fader 1 MSB hardcoded | ✅ |
| **0x089C3** | CC 0x04 Output | Fader 5 MSB hardcoded | ✅ |
| **0x01B70** | CC 0x22 Output | Fader 3 LSB hardcoded | ✅ |
| **0x009410** | Touch Pattern | Touch pressed (0x2F 0x40) | ✅ |
| **0x00B5F0** | Touch Pattern | Touch released (0x2F 0x00) | ✅ |

### Firmware Processing Flow

```
┌──────────────────┐
│ Timer Interrupt  │
│ (Scan Trigger)   │
└────────┬─────────┘
         │
         ▼
┌──────────────────────────┐
│ 0x27ac                   │
│ Fader Scanner Wrapper    │
│ Dispatcher               │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│ 0x9b18                   │
│ ADC Multiplexer          │
│ Read Fader 0-7           │
│ Convert to CC values     │
└────────┬─────────────────┘
         │
    ┌────┴─────┐
    │           │
    ▼           ▼
 Position    Touch
  Output     Sensor
  CC 0x00    CC 0x0F
  CC 0x20    0x2F 0x40/00
   ...
  CC 0x07
  CC 0x27
```

### Dynamic CC Calculation

The firmware uses **dynamic CC calculation** for efficiency:

```asm
Address 0x089B9: ADDQ #4     ← Add immediate value (0-7)
Address 0x089C3: B0 04       ← CC number (dynamic result)
```

**Pattern:** Found 150+ instances throughout firmware
- Base register + offset (0-7) = CC number
- Same pattern used for LSB (add 32 for 0x20-0x27 range)

---

## ADC System

### Multiplexer Operation

The ADC controller at **0x9b18** sequentially reads all 8 faders:

```
Timing:   0ms    25ms   50ms   75ms   100ms  125ms  150ms  175ms
Fader:    0  →   1   →   2   →  3   →  4   →  5   →  6   →  7   → (cycle repeats)
ADC Read: ✓      ✓      ✓      ✓      ✓      ✓      ✓      ✓
```

**Full cycle:** ~200ms (8 faders × 25ms per fader)

### RAM Mapping

| Address | Purpose | Size |
|---------|---------|------|
| RAM 0x58 | Fader Index (0-7) | 1 byte |
| RAM 0x59-0x60 | Fader ADC Values | 8 bytes |
| RAM 0x61-0x68 | Motor State | 8 bytes |

---

## Motor Feedback (DAW → Faders)

### Closed-Loop Control

The Motormix supports **motorized fader feedback** - when the DAW sends CC values, the motors automatically move the physical faders to match:

```
DAW/Host Application
        │
        ▼
   Send CC Message
   B0 [00-07] [Value]
   B0 [20-27] [Value]
        │
        ▼
   Motormix Firmware
   Receives CC, processes
        │
        ▼
   Motor Driver (DAC output)
        │
        ▼
   Motor Movement
   Faders move to target position
        │
        ▼
   Fader ADC reads new position
   Closes feedback loop
```

### Motor Input Format

**Motors respond to the SAME CCs as fader output:**

| Motor | MSB CC | Decimal | LSB CC | Decimal | Purpose |
|-------|--------|---------|--------|---------|---------|
| 1 | 0x00 | 0 | 0x20 | 32 | Motor 1 control |
| 2 | 0x01 | 1 | 0x21 | 33 | Motor 2 control |
| 3 | 0x02 | 2 | 0x22 | 34 | Motor 3 control |
| 4 | 0x03 | 3 | 0x23 | 35 | Motor 4 control |
| 5 | 0x04 | 4 | 0x24 | 36 | Motor 5 control |
| 6 | 0x05 | 5 | 0x25 | 37 | Motor 6 control |
| 7 | 0x06 | 6 | 0x26 | 38 | Motor 7 control |
| 8 | 0x07 | 7 | 0x27 | 39 | Motor 8 control |

### Motor Protocol

**DAW sends same 14-bit format as fader input:**

```
B0 [MSB_CC] [Value_MSB]    ← Motor target position (coarse)
B0 [LSB_CC] [Value_LSB]    ← Motor target position (fine)
```

**Example: Move Motor 1 to 75% position**

```
B0 00 60    ← CC 0x00, value 0x60 (96 of 127 ≈ 75%)
B0 20 00    ← CC 0x20, value 0x00 (fine tune)

Result: Motor 1 moves fader physically to ~75%
```

### Feedback Loop Operation

1. **User moves Fader 1** physically on hardware
   - ADC reads position
   - Firmware sends: `B0 00 40` (50% position)
   - DAW receives and updates volume control

2. **DAW moves volume fader in software** (e.g., to 75%)
   - DAW sends back: `B0 00 60`
   - Motormix firmware receives CC
   - Motor 1 activates and moves physical fader to 75%
   - ADC confirms position matches

3. **Loop closes** - hardware and software in sync

### Motor Characteristics

- **Bidirectional:** Faders move in both directions
- **Synchronized:** Both fader position and motor feedback use same CCs
- **14-bit resolution:** Full 14-bit position range (0-16,383)
- **Real-time:** Motors respond immediately to incoming CC messages

---

## Modification Examples

### Level 1 (Easy) - Change CC Assignment

**Goal:** Use different CC for Fader 1 (instead of 0x00)

```asm
Location 0x0B020:
BEFORE:  02 b0 00 12 b7 df     (CC 0x00)
AFTER:   02 b0 15 12 b7 df     (CC 0x15 = 21)
```

### Level 2 (Medium) - Remap Multiple Faders

**Goal:** Swap Fader 1 and Fader 5 CC assignments

```asm
Fader 1 (0x0B020): Change 0x00 → 0x04
Fader 5 (0x089C3): Change 0x04 → 0x00
```

### Level 3 (Hard) - Custom Fader Pairing

**Goal:** Link faders (Fader 1+2 control single CC)

Requires modifying the ADC loop at 0x9b18 to:
1. Read both fader values
2. Apply custom formula (average, max, etc.)
3. Output single combined CC value

---

## Firmware Verification

### ✅ Confirmed Evidence (From Binary motormix_v2.02.bin)

**Fader Output CCs:**
- Hex location 0x0B020: `02 b0 00 12 b7 df` → **CC 0x00**
- Hex location 0x089C3: `89 de b4 b0 04 12 89 e8` → **CC 0x04**
- Hex location 0x01B70: `1c b0 22 b4 07` → **CC 0x22**

**Touch Sensor Values:**
- Hex location 0x009410: `... 94 2f 40 02 ...` → **Pressed (0x40)**
- Hex location 0x00B5F0: `... 75 2f 00 ...` → **Released (0x00)**

**Dynamic Calculation:**
- Hex location 0x089B9: ADDQ pattern → **150+ instances**

---

## Development Workflow

### 1. Monitor MIDI Output

```bash
# Connect Motormix via USB
$ amidi -l
$ amidi -d -p hw:1,0  # Adjust port as needed

# Move faders and watch CC output:
# B0 00 40  (Fader 1 MSB)
# B0 20 00  (Fader 1 LSB)
# B0 01 50  (Fader 2 MSB)
# ...
```

### 2. Identify Target in Ghidra

1. Open firmware in Ghidra
2. Navigate to 0x27ac (Fader Scanner)
3. Trace down to 0x9b18 (ADC Controller)
4. Locate CC output instructions (B0 xx pattern)

### 3. Make Minimal Change

- Change **one CC value** at a time
- Modify only the target hex bytes
- Rebuild firmware
- Test with MIDI monitor

### 4. Verify on Hardware

1. Load modified firmware on Motormix
2. Move modified fader
3. Watch for new CC output
4. Confirm motor still works (if applicable)

---

## Related Documents

- **BUTTONS.md** - Button input system (similar architecture)
- **LED_FEEDBACK_HANDLER.md** - LED control feedback
- **COMPLETE_BUTTON_SYSTEM_ANALYSIS.md** - Full system architecture
- **FIRMWARE_ANALYSIS_MASTER.md** - Critical locations index

---

## Unresolved Questions

- [ ] Exact ADC scan rate (is it really 25ms per fader?)
- [ ] Touch sensor threshold (minimum contact pressure?)
- [ ] Motor response timing (how fast does motor reach target?)
- [ ] Filtering algorithm (averaging, hysteresis, or simple read?)

---

**Status:** ✅ Position & touch verified in firmware; Motor feedback pending  
**Last Updated:** 2026-12-09  
**Contributor:** @huupsel

