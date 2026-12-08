#!/usr/bin/env python3
"""
Motor Mix Firmware Binary Analysis Tool - Phase 2
Deep analysis of 8051 firmware structure and patterns

This script performs comprehensive analysis without Ghidra GUI.
"""

import struct
from collections import Counter, defaultdict
from pathlib import Path

class MotorMixAnalyzer:
    def __init__(self, firmware_path):
        self.firmware_path = firmware_path
        self.fw = None
        self.lcalls = {}
        self.functions = {}
        
    def load_firmware(self):
        """Load firmware binary"""
        with open(self.firmware_path, 'rb') as f:
            self.fw = f.read()
        print(f"✓ Loaded firmware: {len(self.fw)} bytes")
        
    def find_lcalls(self):
        """Find all LCALL instructions and their targets"""
        for i in range(len(self.fw) - 2):
            if self.fw[i] == 0x12:  # LCALL
                addr_hi = self.fw[i+1]
                addr_lo = self.fw[i+2]
                target = (addr_hi << 8) | addr_lo
                if target < len(self.fw):
                    self.lcalls[target] = self.lcalls.get(target, 0) + 1
        return self.lcalls
    
    def find_midi_patterns(self):
        """Find MIDI message patterns"""
        midi_map = {
            0x80: "Note Off",
            0x90: "Note On",
            0xB0: "Control Change",
            0xC0: "Program Change",
            0xF0: "SysEx Start",
            0xF7: "SysEx End",
            0xFE: "Active Sensing",
        }
        
        results = {}
        for byte_val, name in midi_map.items():
            count = self.fw.count(bytes([byte_val]))
            if count > 0:
                results[byte_val] = {
                    'name': name,
                    'count': count
                }
        
        return results
    
    def find_instruction_patterns(self):
        """Analyze instruction frequency"""
        instr_map = {
            0x00: "NOP",
            0x11: "ACALL",
            0x12: "LCALL",
            0x20: "JB",
            0x22: "RET",
            0x25: "ADD",
            0x50: "JNC",
            0x60: "JZ",
            0x70: "JNZ",
            0x75: "MOV",
            0x80: "SJMP",
            0xB0: "ANL",
            0xC0: "PUSH",
            0xD0: "POP",
            0xD5: "DJNZ",
            0xE0: "MOVX",
            0xF0: "MOVX",
        }
        
        instr_counts = Counter()
        for byte in self.fw:
            if byte in instr_map:
                instr_counts[byte] += 1
        
        return instr_counts
    
    def find_movm_b0_sequences(self):
        """Find MOV A, #0xB0 sequences (MIDI CC patterns)"""
        sequences = []
        for i in range(len(self.fw) - 1):
            if self.fw[i] == 0x74 and self.fw[i+1] == 0xB0:  # MOV A, #0xB0
                sequences.append(i)
        
        return sequences
    
    def analyze_function(self, addr, max_instructions=50):
        """Disassemble a function"""
        pc = addr
        lines = []
        
        for _ in range(max_instructions):
            if pc >= len(self.fw):
                break
            
            opcode = self.fw[pc]
            start_pc = pc
            
            # Simple disassembly
            if opcode == 0x22:  # RET
                lines.append(f"0x{pc:05X}: RET")
                break
            elif opcode == 0x12:  # LCALL
                hi = self.fw[pc+1]
                lo = self.fw[pc+2]
                target = (hi << 8) | lo
                lines.append(f"0x{pc:05X}: LCALL 0x{target:04X}")
                pc += 3
            elif opcode == 0x74:  # MOV A, #imm
                imm = self.fw[pc+1]
                lines.append(f"0x{pc:05X}: MOV A, #0x{imm:02X}")
                pc += 2
            elif opcode == 0x75:  # MOV direct, #imm
                reg = self.fw[pc+1]
                imm = self.fw[pc+2]
                lines.append(f"0x{pc:05X}: MOV 0x{reg:02X}, #0x{imm:02X}")
                pc += 3
            elif opcode == 0xE5:  # MOV A, direct
                reg = self.fw[pc+1]
                lines.append(f"0x{pc:05X}: MOV A, 0x{reg:02X}")
                pc += 2
            elif opcode == 0xF5:  # MOV direct, A
                reg = self.fw[pc+1]
                lines.append(f"0x{pc:05X}: MOV 0x{reg:02X}, A")
                pc += 2
            elif opcode == 0xC0:  # PUSH
                reg = self.fw[pc+1]
                lines.append(f"0x{pc:05X}: PUSH 0x{reg:02X}")
                pc += 2
            elif opcode == 0xD0:  # POP
                reg = self.fw[pc+1]
                lines.append(f"0x{pc:05X}: POP 0x{reg:02X}")
                pc += 2
            elif opcode == 0xE0:  # MOVX A, @DPTR
                lines.append(f"0x{pc:05X}: MOVX A, @DPTR (READ)")
                pc += 1
            elif opcode == 0xF0:  # MOVX @DPTR, A
                lines.append(f"0x{pc:05X}: MOVX @DPTR, A (UART TX)")
                pc += 1
            elif opcode == 0x90:  # MOV DPTR, #imm16
                hi = self.fw[pc+1]
                lo = self.fw[pc+2]
                target = (hi << 8) | lo
                lines.append(f"0x{pc:05X}: MOV DPTR, #0x{target:04X}")
                pc += 3
            elif opcode == 0x80:  # SJMP
                offset = self.fw[pc+1]
                target = pc + 2 + (offset if offset < 128 else offset - 256)
                lines.append(f"0x{pc:05X}: SJMP 0x{target:05X}")
                pc += 2
            elif opcode == 0xD5:  # DJNZ
                reg = self.fw[pc+1]
                offset = self.fw[pc+2]
                lines.append(f"0x{pc:05X}: DJNZ 0x{reg:02X}, ...")
                pc += 3
            else:
                lines.append(f"0x{pc:05X}: ??? 0x{opcode:02X}")
                pc += 1
        
        return lines
    
    def report_top_functions(self, top_n=20):
        """Generate report of top called functions"""
        print("\n" + "=" * 70)
        print("TOP CALLED FUNCTIONS")
        print("=" * 70)
        
        sorted_calls = sorted(self.lcalls.items(), key=lambda x: x[1], reverse=True)
        
        for idx, (addr, count) in enumerate(sorted_calls[:top_n], 1):
            print(f"{idx:2d}. 0x{addr:04X}: {count:3d} calls", end="")
            
            # Identify purpose
            if 0x2D00 <= addr <= 0x2D40:
                print(" ← UART/MIDI transmission")
            elif addr == 0x877C:
                print(" ← MIDI dispatcher (key!)")
            elif 0x8700 <= addr <= 0x8800:
                print(" ← MIDI transmission core")
            elif addr == 0x3C4D:
                print(" ← Utility (possibly timing)")
            else:
                print()
    
    def report_midi_patterns(self):
        """Generate MIDI pattern report"""
        print("\n" + "=" * 70)
        print("MIDI MESSAGE PATTERNS")
        print("=" * 70)
        
        midi_data = self.find_midi_patterns()
        for byte_val in sorted(midi_data.keys()):
            info = midi_data[byte_val]
            print(f"0x{byte_val:02X}: {info['name']:20s} ({info['count']:4d} occurrences)")
    
    def report_cc_sequences(self):
        """Report MOV A, #0xB0 sequences"""
        print("\n" + "=" * 70)
        print("MIDI CC TRANSMISSION SEQUENCES")
        print("=" * 70)
        
        sequences = self.find_movm_b0_sequences()
        print(f"Found {len(sequences)} MOV A, #0xB0 sequences")
        
        print("\nFirst 10 occurrences:")
        for idx, addr in enumerate(sequences[:10], 1):
            print(f"\n{idx}. At 0x{addr:05X}:")
            
            # Show disassembly around this location
            for line in self.analyze_function(addr, 8):
                print(f"   {line}")
    
    def report_instructions(self):
        """Report instruction frequency"""
        print("\n" + "=" * 70)
        print("INSTRUCTION FREQUENCY")
        print("=" * 70)
        
        instr_counts = self.find_instruction_patterns()
        
        instr_map = {
            0x00: ("NOP", "No operation"),
            0x12: ("LCALL", "Long call"),
            0x20: ("JB", "Jump if bit"),
            0x22: ("RET", "Return"),
            0x75: ("MOV", "Move immediate to direct"),
            0xF0: ("MOVX", "Move to external RAM"),
            0xE0: ("MOVX", "Move from external RAM"),
            0xD5: ("DJNZ", "Decrement & jump if not zero"),
            0xC0: ("PUSH", "Push to stack"),
            0xD0: ("POP", "Pop from stack"),
        }
        
        for opcode in sorted(instr_counts.keys()):
            if opcode in instr_map:
                name, desc = instr_map[opcode]
                count = instr_counts[opcode]
                print(f"0x{opcode:02X} ({name:5s}): {count:5d} - {desc}")
    
    def run_full_analysis(self):
        """Run complete analysis and generate report"""
        print("=" * 70)
        print("MOTOR MIX FIRMWARE ANALYSIS - PHASE 2")
        print("=" * 70)
        
        self.load_firmware()
        self.find_lcalls()
        
        print(f"\nFound {len(self.lcalls)} unique function targets")
        
        self.report_top_functions(15)
        self.report_midi_patterns()
        self.report_cc_sequences()
        self.report_instructions()
        
        print("\n" + "=" * 70)
        print("Analysis complete!")
        print("=" * 70)


if __name__ == "__main__":
    import sys
    
    # Find firmware
    fw_path = Path("/Users/hugo/motormix-firmware-re-v2/firmware/original/motormix_v2.02.bin")
    
    if not fw_path.exists():
        print(f"Error: Firmware not found at {fw_path}")
        sys.exit(1)
    
    analyzer = MotorMixAnalyzer(str(fw_path))
    analyzer.run_full_analysis()
