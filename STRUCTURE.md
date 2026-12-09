# Motormix Firmware RE - Folder Structure

## 📂 Top-Level Organization

```
motormix-firmware-re-v2/
├── README.md                          # Project overview
├── STRUCTURE.md                       # This file
├── 
├── 📁 documentation/                  # ✅ ACTIVE ANALYSIS (Start here!)
│   ├── START_HERE.md                  # 👈 Read this first!
│   ├── README_ANALYSIS.md             # Quick reference
│   ├── COMPLETE_BUTTON_SYSTEM_ANALYSIS.md
│   ├── BUTTON_HANDLER_1_DISASSEMBLY.md
│   ├── BUTTONS.md
│   ├── BUTTONS_LED_FEEDBACK.md
│   ├── LED_FEEDBACK_HANDLER.md
│   ├── PORT_READER_1_0x1551.md
│   ├── PORT_READER_3_0x14E5.md
│   ├── FIRMWARE_ANALYSIS_MASTER.md
│   └── ANALYSIS_STATUS_REPORT.md
│
├── 📁 old/                            # ❌ DEPRECATED/OBSOLETE
│   ├── NORMAL_BUTTON_HANDLER.md       # (Use BUTTON_HANDLER_1_DISASSEMBLY.md instead)
│   ├── LED_FEEDBACK_ANALYSIS.md       # (Use LED_FEEDBACK_HANDLER.md instead)
│   ├── PHASE2_START.md                # (Old phase documentation)
│   ├── PHASE4_SUMMARY.md              # (Old phase documentation)
│   ├── README_PHASE4.md               # (Old phase documentation)
│   ├── GHIDRA_IMPORT_GUIDE.md         # (Old setup docs)
│   ├── HARDWARE_INFO.md               # (Old hardware reference)
│   ├── FACTORY_TEST.md                # (Experimental)
│   ├── PROTOCOL_ENCODER.md            # (Incomplete)
│   └── PROTOCOL_LCD.md                # (Incomplete)
│
├── 📁 scripts/                        # 🔧 PYTHON TOOLS
│   ├── export_ghidra_analysis.py
│   ├── extract_all_ghidra_data.py
│   ├── extract_binary_data.py
│   ├── ghidra_analysis.py
│   └── ghidra_analysis_button.py
│
├── 📁 docs/                           # 📚 REFERENCE (older analysis)
│   ├── PHASE*_*.md                    # Historical analysis from prior phases
│   └── hardware/                      # Hardware subcategories
│
├── 📁 firmware/                       # 🔩 FIRMWARE BINARY
│   └── [Binary files]
│
├── 📁 analysis/                       # 📊 ANALYSIS DATA
│   └── [Various analysis outputs]
│
├── 📁 analysis_export/                # 📤 GHIDRA EXPORTS
│   └── [Exported Ghidra data]
│
├── 📁 tools/                          # 🛠️ UTILITY TOOLS
│   └── [Various helper scripts]
│
├── 📁 ghidra_project/                 # 🔍 GHIDRA PROJECT
│   └── [Ghidra project files]
│
└── 📁 ghidra_projects/                # 🔍 GHIDRA PROJECTS (Legacy)
    └── [Legacy Ghidra projects]
```

---

## 🎯 Where to Start

### For New Users
👉 **`documentation/START_HERE.md`** - Choose your role and get guided

### For Firmware Developers
👉 **`documentation/COMPLETE_BUTTON_SYSTEM_ANALYSIS.md`** - Full system architecture

### For Quick Reference
👉 **`documentation/README_ANALYSIS.md`** - Key discoveries table + examples

### For Deep Dives
1. **`documentation/BUTTON_HANDLER_1_DISASSEMBLY.md`** - Main button processor
2. **`documentation/LED_FEEDBACK_HANDLER.md`** - LED control system
3. **`documentation/PORT_READER_*.md`** - GPIO input readers

---

## 📊 Active Documentation (documentation/)

| File | Purpose | Lines | Size |
|------|---------|-------|------|
| START_HERE.md | Entry point & navigation | 277 | 7.6K |
| README_ANALYSIS.md | Quick reference & examples | 242 | 6.8K |
| COMPLETE_BUTTON_SYSTEM_ANALYSIS.md | Full system architecture | 350+ | 14.4K |
| BUTTON_HANDLER_1_DISASSEMBLY.md | Main button processor | 371 | 14.8K |
| BUTTONS.md | Complete button protocol | 300+ | 9.0K |
| BUTTONS_LED_FEEDBACK.md | LED feedback protocol | 100+ | 3.5K |
| LED_FEEDBACK_HANDLER.md | LED processor analysis | 350+ | 12.0K |
| PORT_READER_1_0x1551.md | GPIO input processor 1 | 100+ | 3.6K |
| PORT_READER_3_0x14E5.md | GPIO input processor 3 | 280+ | 10.1K |
| FIRMWARE_ANALYSIS_MASTER.md | Critical locations index | 150+ | 4.0K |
| ANALYSIS_STATUS_REPORT.md | Progress & status | 250+ | 8.7K |

**Total:** 73.7 KB, ~4,780 lines of markdown

---

## ⚠️ Deprecated Files (old/)

These files are kept for historical reference but are **superseded by newer analysis**:

- `NORMAL_BUTTON_HANDLER.md` → Use `BUTTON_HANDLER_1_DISASSEMBLY.md`
- `LED_FEEDBACK_ANALYSIS.md` → Use `LED_FEEDBACK_HANDLER.md`
- `PHASE*_*.md` → Phase notation deprecated; use numbered docs
- `README_PHASE4.md` → Consolidated into main documentation
- `GHIDRA_IMPORT_GUIDE.md` → Old setup; not needed now
- `HARDWARE_INFO.md` → Old reference; use current docs
- `FACTORY_TEST.md` → Experimental, incomplete
- `PROTOCOL_ENCODER.md` → Incomplete analysis
- `PROTOCOL_LCD.md` → Incomplete analysis

---

## 🔧 Scripts (scripts/)

Python utilities for Ghidra analysis and firmware export:

- `extract_all_ghidra_data.py` - Comprehensive Ghidra export
- `extract_binary_data.py` - Binary firmware extraction
- `export_ghidra_analysis.py` - Analysis export
- `ghidra_analysis.py` - Ghidra integration helper
- `ghidra_analysis_button.py` - Button-specific analysis

---

## 🗂️ Reference Folders

- **`docs/`** - Historical analysis from earlier phases (kept for reference)
- **`firmware/`** - Actual firmware binary and related files
- **`analysis/`** - Previous analysis outputs
- **`analysis_export/`** - Ghidra exports and dumps
- **`tools/`** - Utility scripts and helpers
- **`ghidra_project*/`** - Ghidra database files

---

## 🚀 Quick Commands

```bash
# View main documentation
open documentation/START_HERE.md

# Check git status
git status

# Push to GitHub (after verification)
git push origin main

# List all analysis files
ls -lh documentation/

# View deprecated files
ls -lh old/
```

---

**Last organized:** 2026-12-09  
**Status:** 95% complete - Ready for firmware modification development
