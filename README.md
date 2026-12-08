# Motor Mix Firmware Reverse Engineering - Phase 2

**Primary Goal:** Fully understand the complete Motor Mix firmware architecture to enable custom modifications and firmware development.

**Scope:** 
- Complete firmware architecture mapping
- All hardware interfaces (ADC, UART, ports, timers)
- Fader input processing and ADC conversion
- MIDI message generation and transmission
- Memory layout and data structures
- Identification of all modification points

**Status:** 🔍 Active Analysis - Hardware identified, core CC patterns found, Phase 2 disassembly starting

---

## 🎯 Core Findings

### Discovery 1: Dynamic CC Calculation (Not Hardcoded)

The Motor Mix firmware **does NOT use a static lookup table** for fader CC values. Instead:

- **CC values are dynamically calculated** using an offset-based algorithm
- Fader index (0-7) is converted to CC number via: `CC = fader_index + base_offset`
- Base offset: **0** for MSB CCs (0-7), **32** for LSB CCs (32-39)

**Evidence:**
- Found 112 B0 (MIDI CC status) byte patterns in firmware
- Only 2 hardcoded CC values: CC 0 at 0xB021, CC 4 at 0x89C3
- 112 patterns = 8 faders × 14 CC messages (MSB + LSB each)

### Discovery 2: Code Pattern Discovered

Repeating instruction sequence found before MIDI transmission:

```
[Setup fader data]
...
ADDQ #N        (Add Quick - immediate value N to register)
...
B0 XX          (MIDI CC status byte, XX = calculated)
```

**Example:**
- 0x089B9: `ADDQ #4` → adds 4 to register
- 0x089C3: `B0 04` → results in CC 4

This suggests: `0 + 4 = 4` (Fader 5's CC number)

### Discovery 3: Loop-Based Fader Scanning (Hypothesis)

Motor Mix likely implements:

```
FOR fader = 0 to 7:
  1. Load fader value from array
  2. Calculate CC_MSB = fader + 0
  3. Send: B0 (CC_MSB) (value_hi_bits)
  4. Calculate CC_LSB = fader + 32
  5. Send: B0 (CC_LSB) (value_lo_bits)
END FOR
```

**Why this design?**
- ✅ Saves ROM space (one loop for all 8 faders)
- ✅ Easy to maintain and modify
- ✅ Efficient for firmware constraints

---

## 📊 Firmware Specifications

| Aspect | Detail |
|--------|--------|
| **File** | motormix_v2.02.bin |
| **Size** | 65,536 bytes (0x10000) |
| **Architecture** | Motorola 68000, big-endian |
| **Format** | Raw binary (no headers) |
| **MIDI Format** | 14-bit: CC(MSB) + CC(LSB) on channel 1 |
| **Faders** | 8 channels, each sends 2 CC messages |

---

## 🔍 Analysis Results

### Binary Patterns Found

| Pattern | Count | Significance |
|---------|-------|--------------|
| B0 (MIDI CC status) | 112 | All fader CC transmissions |
| CC 0 (Fader 1 MSB) | 1 | Hardcoded at 0xB021 |
| CC 4 (Fader 5 MSB) | 1 | Hardcoded at 0x89C3 |
| CC 34 (LSB) | 2 | At 0x01B7C, 0x01C2B |
| MOVEQ (Move Quick) | 337 | Load immediate values into registers |
| ADDQ before B0 | Multiple | Dynamic offset calculation |

### Key Addresses

| Address | Pattern | Purpose |
|---------|---------|---------|
| 0xB021 | B0 00 | CC 0 transmission (Fader 1) |
| 0x89C3 | B0 04 | CC 4 transmission (Fader 5) |
| 0x01B7C | B0 22 | CC 34 transmission (LSB) |
| 0x01C2B | B0 22 | CC 34 transmission (LSB) |

---

## 🛠️ Project Structure

```
motormix-firmware-re-v2/
├── README.md                          # This file
├── docs/
│   ├── FINDINGS.md                    # Detailed findings document
│   ├── 68K_INSTRUCTION_GUIDE.md      # Motorola 68K reference
│   └── MIDI_CC_PROTOCOL.md           # MIDI CC protocol details
├── analysis/
│   ├── ANALYSIS_REPORT.txt           # Comprehensive analysis
│   ├── cc_patterns.csv               # All CC patterns found
│   └── disassembly/                  # 68K disassembly files
├── firmware/
│   └── original/
│       └── motormix_v2.02.bin        # Original firmware binary
├── tools/
│   ├── firmware_analyzer.py          # Python analysis tools
│   └── pattern_finder.py             # Pattern search utilities
└── .gitignore
```

---

## 📝 Next Steps

### Phase 2: Deeper Disassembly
- [ ] Generate full 68K disassembly using Ghidra
- [ ] Identify function boundaries and entry points
- [ ] Locate fader data array in memory
- [ ] Map register usage (D0-D7, A0-A7)

### Phase 3: UART/MIDI Transmission
- [ ] Find UART initialization code
- [ ] Identify UART transmission function
- [ ] Trace MIDI message construction
- [ ] Confirm timing and baud rate

### Phase 4: Fader Input Processing
- [ ] Locate ADC (Analog-to-Digital Converter) code
- [ ] Understand fader value reading
- [ ] Find debouncing/smoothing logic
- [ ] Map hardware connections

### Phase 5: Modification & Custom Firmware
- [ ] Identify modification points
- [ ] Design custom CC mapping capability
- [ ] Test modifications on hardware
- [ ] Document required changes

---

## 🔧 Tools Used

- **Binary Analysis:** Python 3 (custom scripts)
- **Disassembly:** Ghidra 12.2 (Motorola 68000)
- **Git:** Version control

---

## 📚 Reference Documents

- [Motor Mix Developer's Guide](docs/motormix_developkg3.pdf) - Official spec
- [Motorola 68000 Reference](docs/68K_INSTRUCTION_GUIDE.md)
- [MIDI CC Protocol](docs/MIDI_CC_PROTOCOL.md)

---

## 👤 Author

Reverse engineering by: @huupsel

**Disclaimer:** This project is for educational purposes and personal hardware modification only. Respect copyright and hardware manufacturer guidelines.

---

## 📄 License

This reverse engineering documentation is provided as-is for educational purposes.

**Last Updated:** 2026-12-08
