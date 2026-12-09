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

| Address | Component | Purpose | Status |
|---------|-----------|---------|--------|
| 0x27ac  | Fader Scanner Wrapper | Main dispatcher for fader scanning | ✅ Analyzed |
| 0x9b18  | ADC Controller | ADC multiplexer & CC output handler | ✅ Analyzed |
| 0xB021  | CC 0 Handler | Fader 1 MSB output location | 📌 Located |
| 0x89C3  | CC 4 Handler | Fader 5 MSB output location | 📌 Located |
| RAM 0x58 | Fader Index | Current fader being read (0-7) | ✅ Mapped |
| RAM 0x59-0x60 | Fader ADC Values | 8 bytes for fader readings | ✅ Mapped |
| RAM 0x61-0x68 | Motor State | Motor control data per fader | ✅ Mapped |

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

**Fader Movement → CC Messages (14-bit)**

**MSB (Coarse) Message:**
```
B0 [MSB_CC] [Value]
│  │        └─ Fader value MSB (0-127)
│  └────────── CC 0x00-0x07 (Fader 1-8 MSB)
└──────────── Channel 1 (B0)
```

**LSB (Fine) Message:**
```
B0 [LSB_CC] [Value]
│  │        └─ Fader value LSB (0-127)
│  └────────── CC 0x20-0x27 (Fader 1-8 LSB)
└──────────── Channel 1 (B0)
```

Example: Fader 1 at 50% position
```
B0 00 40    ← MSB: CC 0x00, value 0x40 (64 = 50%)
B0 20 00    ← LSB: CC 0x20, value 0x00 (fine adjust)
```

**Fader Touch Sensor → CC Message**

```
B0 0F [00-07] 2F [40|00]
│  │  │        │  └─ 0x40 = Pressed (ON), 0x00 = Released (OFF)
│  │  │        └────── Constant 0x2F
│  │  └──────────────── Fader number (0-7 for Fader 1-8)
│  └──────────────────── CC 0x0F (Fader Touch)
└────────────────────── Channel 1 (B0)
```

Example: Fader 3 touched
```
B0 0F 02 2F 40    ← Fader 3 (02) touched (pressed)
B0 0F 02 2F 00    ← Fader 3 (02) released
```

### CC Mapping (14-bit)

**Fader Movement** sends **MSB + LSB** pair for 14-bit resolution:

| Fader | MSB CC | LSB CC | Purpose |
|-------|--------|--------|---------|
| 1 | 0x00 | 0x20 | Fader 1 Coarse + Fine |
| 2 | 0x01 | 0x21 | Fader 2 Coarse + Fine |
| 3 | 0x02 | 0x22 | Fader 3 Coarse + Fine |
| 4 | 0x03 | 0x23 | Fader 4 Coarse + Fine |
| 5 | 0x04 | 0x24 | Fader 5 Coarse + Fine |
| 6 | 0x05 | 0x25 | Fader 6 Coarse + Fine |
| 7 | 0x06 | 0x26 | Fader 7 Coarse + Fine |
| 8 | 0x07 | 0x27 | Fader 8 Coarse + Fine |

**Fader Touch (Contact Sensor)** sends single CC:

| Fader | CC | Message |
|-------|----|---------| 
| 1-8 | 0x0F | B0-0F-(00thru07)-2F-40 (pressed) |
| 1-8 | 0x0F | B0-0F-(00thru07)-2F-00 (released) |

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

1. **Change CC Range** (0xB021, 0x89C3 context)
   - Modify CC number for each fader output (currently 0x00-0x07, 0x20-0x27)
   - Use different CC for each fader

2. **Adjust ADC Timing** (0x27ac wrapper)
   - Change scan interval (timer interrupt frequency)
   - Change cycle pattern (round-robin vs priority)

3. **Resolution Scaling** (0x9b18 ADC handler)
   - Apply gain/offset to ADC values
   - 14-bit to 7-bit conversion formula (MSB+LSB split)

### Level 2 (Medium) - Mapping Changes

1. **Fader-to-CC Remapping** (0xB021, 0x89C3 output locations)
   - Reorder which fader controls which CC
   - Add custom CC sequence
   - Swap MSB/LSB assignment

2. **Motor Feedback Tuning** (Motor control section in 0x9b18)
   - Adjust motor speed/acceleration
   - Modify hysteresis for target matching

3. **Multi-Fader Grouping** (0x27ac dispatcher)
   - Combine fader values
   - Send grouped CC messages
   - Create fader follower mode

### Level 3 (Hard) - Algorithm Changes

1. **Custom ADC Processing** (0x9b18 handler)
   - Replace multiplexer with custom sampling
   - Implement different debounce algorithm
   - Add non-linear response curve (velocity-sensitive)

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
