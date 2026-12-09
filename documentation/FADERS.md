# Motormix Fader System Analysis

## Overview

The Motormix features **8 motorized faders** that:
- Read analog input values via ADC (Analog-to-Digital Converter)
- Generate MIDI CC messages for each fader movement
- Output to standard MIDI CC channels 7-14
- Support real-time feedback and motor control

---

## Hardware Architecture

### Physical Layout
```
┌─────────────────────────────────────────────────┐
│  Channel Strip 1    Channel Strip 2  ...  Ch 8  │
│  ┌──────────┐       ┌──────────┐              │
│  │  Fader1  │       │  Fader2  │  ...  Fader8 │
│  │   ADC0   │       │   ADC1   │       ADC7   │
│  └──────────┘       └──────────┘              │
└─────────────────────────────────────────────────┘
```

**8 motorized faders** (1 per channel strip, left to right)

---

## Firmware Architecture

### Key Locations

| Address | Component | Purpose |
|---------|-----------|---------|
| 0x27ac  | Fader Scanner | Main fader scanning function |
| 0x9b18  | ADC Controller | ADC multiplexer & data handler |
| RAM 0x58 | Fader Index | Current fader being read (0-7) |
| RAM 0x59-0x60 | Fader Values | 8 bytes for fader ADC readings |
| RAM 0x61-0x68 | Motor State | Motor control data per fader |

### Firmware Flow

```
┌──────────────────────────────────────┐
│  Timer Interrupt (Periodic Scan)     │
│  or External Interrupt               │
└───────────────┬──────────────────────┘
                │
                ▼
         ┌──────────────┐
         │ 0x27ac       │
         │ Fader        │
         │ Scanner      │
         └──────┬───────┘
                │
                ▼
         ┌──────────────────┐
         │ 0x9b18           │
         │ ADC Controller   │
         │ (Multiplexer)    │
         └──────┬───────────┘
                │
      ┌─────────┼─────────┐
      ▼         ▼         ▼
   ADC0      ADC1  ...  ADC7
   (Ch1)     (Ch2)      (Ch8)
      │         │         │
      └─────────┼─────────┘
                ▼
         ┌──────────────────┐
         │ Fader-to-CC      │
         │ Converter        │
         │ CC 7-14          │
         └──────┬───────────┘
                │
                ▼
         ┌──────────────────┐
         │ MIDI Output      │
         │ To Host          │
         └──────────────────┘
```

---

## MIDI Protocol

### Output Format

**Fader Movement → CC Message**

```
B0 0C [CC] [Value]
│  │  │   └─ Fader value (0-127)
│  │  └────── CC number (7-14)
│  └────────── Control Change
└──────────── Channel 1 (B0)
```

### CC Mapping

| Fader | CC # | Standard MIDI | Purpose |
|-------|------|---------------|---------|
| 1 | 0x07 | 7 | Volume (Standard) |
| 2 | 0x08 | 8 | Balance |
| 3 | 0x09 | 9 | Pan |
| 4 | 0x0A | 10 | Pan Fine |
| 5 | 0x0B | 11 | Expression |
| 6 | 0x0C | 12 | Effect Control 1 |
| 7 | 0x0D | 13 | Effect Control 2 |
| 8 | 0x0E | 14 | Generic Slider |

### Message Timing
- **Scan Interval**: Timer-driven (likely 50ms or 200ms)
- **Debounce**: ADC value stabilization before CC output
- **Resolution**: 8-bit (0-255 ADC) → 7-bit MIDI (0-127)

---

## ADC System

### Multiplexer Controller (0x9b18)

The ADC controller at **0x9b18** is a **complex multiplexer**:

1. **Fader Index Selection** (RAM 0x58)
   - Selects which fader channel (0-7) to read
   - Cycles through all 8 faders sequentially

2. **ADC Conversion**
   - Reads analog input from selected channel
   - 8-bit conversion (0-255 range)

3. **Value Storage** (RAM 0x59-0x60)
   - Stores raw ADC value for current fader
   - 8 consecutive bytes for 8 faders

4. **Filtering/Debounce**
   - Applies hysteresis or averaging
   - Prevents jitter in MIDI output

### ADC Timing

```
Time:  0ms      25ms      50ms      75ms      100ms
       │        │         │         │         │
Fader: 0 ──→ 1 ──→ 2 ──→ 3 ──→ 4 ──→ 5 ──→ 6 ──→ 7 ──→ 0 (cycle repeats)
       │        │         │         │         │
Read:  ADC0    ADC1      ADC2      ADC3     ADC4
```

Each fader scanned ~25ms apart; full cycle ~200ms

---

## Motor Control

### Feedback System

Faders support **motorized feedback**:

1. **Motor Enable** (RAM 0x61-0x68)
   - Bit flag per fader indicating motor active

2. **Target Position** (RAM 0x69-0x70)
   - Desired position from DAW
   - Firmware drives motor to match

3. **Current Position** (RAM 0x59-0x60)
   - Actual fader position from ADC
   - Closed-loop motor control

### Motor Control Loop

```
┌────────────────────────────────────┐
│  DAW sends CC with new value       │
│  B0 0C [CC] [new_position]         │
└────────┬───────────────────────────┘
         │
         ▼
┌────────────────────────────────────┐
│  Firmware receives CC              │
│  Store new_position → Target RAM   │
└────────┬───────────────────────────┘
         │
         ▼
┌────────────────────────────────────┐
│  Fader Scanner (0x27ac)            │
│  Compare: Current vs Target        │
└────────┬───────────────────────────┘
         │
    ┌────┴────┐
    │          │
    ▼          ▼
Current    Target
 < Tgt   >  Tgt
   │          │
   ▼          ▼
Motor UP   Motor DOWN
   │          │
   └────┬─────┘
        │
        ▼
   ┌─────────────┐
   │ DAC Output  │
   │ Motor Drive │
   └─────────────┘
```

---

## Modification Points

### Level 1 (Easy) - Parameter Changes

1. **Change CC Range** (0x27ac context)
   - Modify CC number mapping (currently 7-14)
   - Use different CC for each fader

2. **Adjust ADC Timing** (0x27ac)
   - Change scan interval
   - Change cycle pattern (round-robin vs priority)

3. **Resolution Scaling** (0x9b18)
   - Apply gain/offset to ADC values
   - 8-bit to 7-bit conversion formula

### Level 2 (Medium) - Mapping Changes

1. **Fader-to-CC Remapping** (0x27ac output)
   - Reorder which fader controls which CC
   - Add custom CC sequence

2. **Motor Feedback Tuning** (Motor control section)
   - Adjust motor speed/acceleration
   - Modify hysteresis for target matching

3. **Multi-Fader Grouping** (0x27ac)
   - Combine fader values
   - Send grouped CC messages

### Level 3 (Hard) - Algorithm Changes

1. **Custom ADC Processing** (0x9b18)
   - Replace multiplexer with custom sampling
   - Implement different debounce algorithm
   - Add non-linear response curve

2. **Motor Control Redesign** (Motor section)
   - Replace closed-loop with open-loop
   - Implement different motor profile
   - Add acceleration/deceleration

3. **MIDI Output Redesign** (0x27ac output)
   - Change message format
   - Add custom MIDI data
   - Implement sysex instead of CC

---

## Development Workflow

### 1. Identify Fader Movement
```bash
# Monitor MIDI output from hardware
# Look for CC 7-14 messages
$ amidi -l
$ amidi -d -p hw:1,0  # Adjust port as needed
```

### 2. Trace Firmware Path
```
Fader moves
    ↓
ADC reads value (0x9b18)
    ↓
Firmware calculates CC value
    ↓
Sends MIDI CC 7-14 (0x27ac context)
```

### 3. Test Modifications
```
1. Identify exact instruction in Ghidra
2. Make minimal change (1-2 bytes)
3. Rebuild firmware
4. Test on Motormix hardware
5. Verify MIDI output with MIDI monitor
6. Adjust if needed
```

---

## Known Issues & Questions

### Unresolved

- [ ] **Exact scan timing**: Is it 50ms, 200ms, or timer-based?
- [ ] **Motor threshold**: How much must DAW value differ before motor moves?
- [ ] **ADC filtering**: Simple read or averaged/smoothed?
- [ ] **Multi-channel**: Does ADC read all 8 in parallel or sequentially?

### Testing Needed

- [ ] Real hardware fader sweep (measure MIDI output)
- [ ] Motor response timing (how fast does motor reach target?)
- [ ] ADC resolution (can we detect 1-bit changes?)
- [ ] Jitter behavior (noise in stable fader position)

---

## Related Documents

- **BUTTONS.md** - Button input system (similar architecture)
- **COMPLETE_BUTTON_SYSTEM_ANALYSIS.md** - Full system overview
- **FIRMWARE_ANALYSIS_MASTER.md** - Critical locations index
- **docs/PHASE4B_FADER_ANALYSIS.md** - Detailed Phase 4 findings (reference)

---

## Next Steps

1. **Identify ADC register layout** (0x9b18 context)
2. **Document motor control pins** (DAC output location)
3. **Measure actual scan timing** (oscilloscope or MIDI logging)
4. **Create fader modification examples** (custom CC mapping)
5. **Test on real hardware** (Motormix unit with USB connection)

---

**Status:** Research phase - Awaiting hardware testing  
**Last Updated:** 2026-12-09  
**Contributor:** @huupsel
