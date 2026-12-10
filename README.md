# Motor Mix Firmware Reverse Engineering

This repository contains analysis of the CM Labs Motor Mix controller firmware, supporting Python utilities, hardware notes, and a desktop fader emulator.

The firmware image studied here is [`firmware/original/motormix_v2.02.bin`](firmware/original/motormix_v2.02.bin), a 64 KiB binary. The analysis identifies the target as a DS80C320, an 8051-family microcontroller.

## Start with the documentation

The technical notes are organized by subsystem:

| Topic | Document |
|---|---|
| Memory map and ADC routing | [`documentation/MEMORY_LAYOUT_AND_ADC.md`](documentation/MEMORY_LAYOUT_AND_ADC.md) |
| Fader input and MIDI messages | [`documentation/FADERS.md`](documentation/FADERS.md) |
| Buttons and input handling | [`documentation/BUTTONS.md`](documentation/BUTTONS.md) |
| LED feedback | [`documentation/LED_FEEDBACK_HANDLER.md`](documentation/LED_FEEDBACK_HANDLER.md) |
| Rotary and push encoders | [`documentation/ENCODER_QUICK_REFERENCE.md`](documentation/ENCODER_QUICK_REFERENCE.md) |
| LCD | [`documentation/LCD.md`](documentation/LCD.md) |
| Boot process investigation | [`documentation/BOOTLOADER_ANALYSIS.md`](documentation/BOOTLOADER_ANALYSIS.md) |
| Hardware layout and connectors | [`hardware/HARDWARE_LAYOUT.md`](hardware/HARDWARE_LAYOUT.md) |
| Port mapping | [`hardware/PORT_MAPPING.md`](hardware/PORT_MAPPING.md) |

These documents were written during ongoing reverse engineering. Some findings are hypotheses or still need validation on physical hardware; check the evidence and caveats in each document before relying on an interpretation.

## Emulator

The `emulator/` directory contains a Python GUI that simulates eight faders and their MIDI CC output. On macOS, install its dependencies and run it with:

```bash
cd emulator
python3 -m pip install -r requirements.txt
python3 motor_mix_emulator.py
```

## Repository layout

| Path | Contents |
|---|---|
| [`documentation/`](documentation/) | Firmware analysis notes organized by subsystem |
| [`hardware/`](hardware/) | Hardware layout, port mapping, and input-device references |
| [`firmware/original/`](firmware/original/) | Original firmware binary used for analysis |
| [`analysis/`](analysis/) | Text reports and analysis output |
| [`analysis_export/`](analysis_export/) | Exported analysis data in JSON |
| [`scripts/`](scripts/) | Python scripts for extracting and exporting firmware analysis |
| [`tools/`](tools/) | Firmware analysis, disassembly, and MIDI utilities |
| [`emulator/`](emulator/) | Desktop fader emulator and its Python dependencies |
| [`old docs/`](<old docs/>) | Historical notes retained for reference |
| [`ghidra_projects/`](ghidra_projects/) | Ghidra project data |

## Analysis scripts

The scripts and tools are standalone utilities rather than a single build pipeline. Their inputs and any environment assumptions are defined in each file. For example, `scripts/extract_binary_data.py` analyzes the firmware image, while `tools/8051_disassembler.py` contains an 8051 disassembler.
