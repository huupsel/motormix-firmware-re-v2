#!/usr/bin/env python3
"""
Extract ALL data from motormix firmware binary.
Pure binary analysis - no Ghidra GUI needed.
Exports: functions, strings, opcodes, patterns, interrupt vectors, etc.
"""

import struct
import json
from pathlib import Path
from collections import defaultdict

BINARY_PATH = Path(__file__).parent / "firmware/original/motormix_v2.02.bin"
OUTPUT_DIR = Path(__file__).parent / "analysis_export"

def read_binary():
    """Read binary file."""
    with open(BINARY_PATH, 'rb') as f:
        return f.read()

def extract_strings(data):
    """Extract printable ASCII strings."""
    strings = []
    current = bytearray()
    
    for i, byte in enumerate(data):
        if 32 <= byte <= 126:  # Printable ASCII
            current.append(byte)
        else:
            if len(current) >= 4:  # Min string length
                strings.append({
                    "offset": f"0x{i - len(current):04X}",
                    "value": current.decode('ascii', errors='ignore'),
                    "length": len(current)
                })
            current = bytearray()
    
    return strings

def find_patterns(data):
    """Find common patterns: interrupt vectors, function prologues, etc."""
    patterns = {
        "interrupt_vectors": [],
        "function_prologues": [],
        "jumps": [],
        "calls": [],
    }
    
    # 8051 interrupt vectors (at known addresses)
    # Vector table starts at 0x0000
    # Each vector is 8 bytes: 2 bytes address (little-endian) + 6 bytes reserved
    if len(data) >= 0x100:
        for i in range(0, 0x80, 8):
            addr_bytes = data[i:i+2]
            if len(addr_bytes) == 2:
                addr = struct.unpack('<H', addr_bytes)[0]
                if addr != 0 and addr < len(data):
                    patterns["interrupt_vectors"].append({
                        "vector_offset": f"0x{i:04X}",
                        "handler_address": f"0x{addr:04X}"
                    })
    
    # Find LCALL patterns (8051 absolute call: 0x12 addr_hi addr_lo)
    for i in range(len(data) - 2):
        if data[i] == 0x12:  # LCALL opcode
            addr = struct.unpack('>H', data[i+1:i+3])[0]  # Big-endian
            patterns["calls"].append({
                "offset": f"0x{i:04X}",
                "target": f"0x{addr:04X}",
                "opcode": "LCALL"
            })
        elif data[i] == 0x02:  # LJMP opcode
            addr = struct.unpack('>H', data[i+1:i+3])[0]
            patterns["jumps"].append({
                "offset": f"0x{i:04X}",
                "target": f"0x{addr:04X}",
                "opcode": "LJMP"
            })
    
    return patterns

def find_repeating_sequences(data, min_length=4):
    """Find repeating byte sequences (might be data tables, strings, etc)."""
    sequences = defaultdict(list)
    
    for length in range(min_length, 16):
        for i in range(0, len(data) - length):
            seq = bytes(data[i:i+length])
            sequences[seq].append(i)
    
    # Keep only sequences that repeat
    repeating = []
    for seq, offsets in sequences.items():
        if len(offsets) >= 2:
            repeating.append({
                "hex": seq.hex(),
                "ascii": ''.join(chr(b) if 32 <= b <= 126 else '.' for b in seq),
                "length": len(seq),
                "occurrences": len(offsets),
                "first_offset": f"0x{offsets[0]:04X}",
                "all_offsets": [f"0x{o:04X}" for o in offsets[:5]]  # First 5
            })
    
    return sorted(repeating, key=lambda x: x['occurrences'], reverse=True)[:100]

def analyze_8051_code(data):
    """Analyze 8051 processor patterns."""
    analysis = {
        "total_size": len(data),
        "size_hex": f"0x{len(data):04X}",
        "movc_instructions": 0,
        "div_instructions": 0,
        "reti_instructions": 0,
        "lcall_instructions": 0,
        "ljmp_instructions": 0,
        "acall_instructions": 0,
        "ajmp_instructions": 0,
    }
    
    # Count instructions
    for i in range(len(data)):
        byte = data[i]
        if byte == 0x93:  # MOVC A, @A+DPTR
            analysis["movc_instructions"] += 1
        elif byte == 0x84:  # DIV AB
            analysis["div_instructions"] += 1
        elif byte == 0x22:  # RETI
            analysis["reti_instructions"] += 1
        elif byte == 0x12:  # LCALL
            analysis["lcall_instructions"] += 1
        elif byte == 0x02:  # LJMP
            analysis["ljmp_instructions"] += 1
        elif (byte & 0xE0) == 0x80:  # ACALL
            analysis["acall_instructions"] += 1
        elif (byte & 0xE0) == 0x00:  # AJMP
            analysis["ajmp_instructions"] += 1
    
    return analysis

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    print(f"📂 Loading binary: {BINARY_PATH}")
    data = read_binary()
    print(f"   Size: {len(data)} bytes (0x{len(data):04X})\n")
    
    # 1. Extract strings
    print("🔍 Extracting strings...")
    strings = extract_strings(data)
    with open(OUTPUT_DIR / "strings.json", "w") as f:
        json.dump(strings, f, indent=2)
    print(f"   ✅ Found {len(strings)} strings\n")
    
    # 2. Find patterns
    print("🔍 Finding patterns (interrupt vectors, calls, jumps)...")
    patterns = find_patterns(data)
    with open(OUTPUT_DIR / "patterns.json", "w") as f:
        json.dump(patterns, f, indent=2)
    print(f"   ✅ Found {len(patterns['interrupt_vectors'])} interrupt vectors")
    print(f"   ✅ Found {len(patterns['calls'])} LCALL instructions")
    print(f"   ✅ Found {len(patterns['jumps'])} LJMP instructions\n")
    
    # 3. Find repeating sequences
    print("🔍 Finding repeating byte sequences...")
    repeating = find_repeating_sequences(data)
    with open(OUTPUT_DIR / "repeating_sequences.json", "w") as f:
        json.dump(repeating, f, indent=2)
    print(f"   ✅ Found {len(repeating)} repeating patterns\n")
    
    # 4. 8051 code analysis
    print("🔍 Analyzing 8051 processor patterns...")
    code_analysis = analyze_8051_code(data)
    with open(OUTPUT_DIR / "code_analysis.json", "w") as f:
        json.dump(code_analysis, f, indent=2)
    print(f"   ✅ Code analysis complete\n")
    
    # 5. Raw hex dump (every 16 bytes)
    print("🔍 Creating hex dump (first 1000 bytes)...")
    hex_dump = []
    for i in range(0, min(1000, len(data)), 16):
        chunk = data[i:i+16]
        hex_str = ' '.join(f"{b:02X}" for b in chunk)
        ascii_str = ''.join(chr(b) if 32 <= b <= 126 else '.' for b in chunk)
        hex_dump.append({
            "offset": f"0x{i:04X}",
            "hex": hex_str,
            "ascii": ascii_str
        })
    with open(OUTPUT_DIR / "hex_dump_first_1000.json", "w") as f:
        json.dump(hex_dump, f, indent=2)
    print(f"   ✅ Hex dump created\n")
    
    # 6. Summary
    print("=" * 60)
    print("✅ ALL DATA EXPORTED!")
    print("=" * 60)
    print(f"\n📁 Output files in: {OUTPUT_DIR}\n")
    
    for file in sorted(OUTPUT_DIR.glob("*.json")):
        size_kb = file.stat().st_size / 1024
        print(f"   📄 {file.name:30} ({size_kb:7.1f} KB)")
    
    print("\n💡 Next step: Use these JSON files to analyze the firmware!")
    print("   No Ghidra GUI needed - all data is here.\n")

if __name__ == "__main__":
    main()
