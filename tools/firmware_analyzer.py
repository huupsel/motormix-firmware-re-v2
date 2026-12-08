#!/usr/bin/env python3
"""
Motor Mix Firmware Binary Analyzer

Searches for patterns in the Motor Mix v2.02 firmware:
- MIDI CC status bytes (0xB0)
- 68K instruction patterns
- Dynamic offset calculations
"""

import struct
import sys
from collections import defaultdict


class FirmwareAnalyzer:
    def __init__(self, firmware_path):
        """Load firmware binary"""
        with open(firmware_path, 'rb') as f:
            self.data = f.read()
        self.size = len(self.data)
        print(f"Loaded firmware: {firmware_path} ({self.size} bytes, 0x{self.size:X})")
    
    def find_b0_patterns(self):
        """Find all MIDI CC status bytes (0xB0)"""
        patterns = []
        for i in range(len(self.data) - 1):
            if self.data[i] == 0xB0:
                cc_num = self.data[i + 1]
                patterns.append((i, cc_num))
        return patterns
    
    def find_cc_numbers(self, cc_range=(0, 127)):
        """Find specific CC numbers"""
        cc_min, cc_max = cc_range
        patterns = []
        for i in range(len(self.data) - 1):
            if self.data[i] == 0xB0:
                cc_num = self.data[i + 1]
                if cc_min <= cc_num <= cc_max:
                    patterns.append((i, cc_num))
        return patterns
    
    def group_by_cc(self, patterns):
        """Group B0 patterns by CC number"""
        groups = defaultdict(list)
        for offset, cc_num in patterns:
            groups[cc_num].append(offset)
        return groups
    
    def find_addq_patterns(self):
        """Find ADDQ (Add Quick) instructions
        
        ADDQ encoding in 68K:
        Pattern: 50XX where XX contains the immediate value
        """
        patterns = []
        for i in range(0, len(self.data) - 1, 2):
            # Check for ADDQ pattern (5xxx in 68K)
            if (self.data[i] & 0xF0) == 0x50:
                word = struct.unpack('>H', self.data[i:i+2])[0]
                # Extract immediate value (bits 9-11)
                imm_value = (word >> 9) & 0x07
                patterns.append((i, imm_value, word))
        return patterns
    
    def find_b0_near_addq(self, max_distance=20):
        """Find ADDQ instructions that precede B0 within max_distance bytes"""
        pairs = []
        addq = self.find_addq_patterns()
        
        for addq_offset, imm_val, addq_word in addq:
            # Look for B0 pattern within distance
            for search_offset in range(addq_offset, min(len(self.data) - 1, addq_offset + max_distance), 2):
                if self.data[search_offset] == 0xB0:
                    cc_num = self.data[search_offset + 1]
                    distance = search_offset - addq_offset
                    pairs.append((addq_offset, imm_val, search_offset, cc_num, distance))
                    break
        
        return pairs
    
    def print_report(self):
        """Print comprehensive analysis report"""
        print("\n" + "=" * 80)
        print("MOTOR MIX FIRMWARE ANALYSIS REPORT")
        print("=" * 80)
        
        # Find B0 patterns
        b0_patterns = self.find_b0_patterns()
        print(f"\n📊 MIDI CC Status Bytes (0xB0)")
        print(f"   Total found: {len(b0_patterns)}")
        
        # Group by CC number
        cc_groups = self.group_by_cc(b0_patterns)
        print(f"\n   By CC Number:")
        for cc_num in sorted(cc_groups.keys()):
            offsets = cc_groups[cc_num]
            print(f"   CC {cc_num:3d}: {len(offsets):3d} occurrences at: {', '.join(f'0x{o:05X}' for o in offsets[:3])}")
            if len(offsets) > 3:
                print(f"   {'':7s}  ... and {len(offsets) - 3} more")
        
        # Find ADDQ + B0 patterns
        addq_b0 = self.find_b0_near_addq()
        print(f"\n📐 ADDQ + B0 Patterns (Dynamic CC Calculation)")
        print(f"   Total found: {len(addq_b0)}")
        print(f"\n   First 20 patterns:")
        for addq_off, imm_val, b0_off, cc_num, dist in addq_b0[:20]:
            print(f"   0x{addq_off:05X}: ADDQ #{imm_val} → 0x{b0_off:05X}: B0 {cc_num:02X} (distance: {dist} bytes)")
        
        # Statistics
        print(f"\n📈 Statistics")
        print(f"   Firmware size: {self.size:,} bytes (0x{self.size:X})")
        print(f"   B0 patterns: {len(b0_patterns)}")
        print(f"   Unique CC numbers: {len(cc_groups)}")
        print(f"   ADDQ instructions: {len(self.find_addq_patterns())}")
        
        # Hardcoded CCs
        print(f"\n🔍 Hardcoded CC Values")
        hardcoded = [(cc, offsets) for cc, offsets in cc_groups.items() if len(offsets) == 1]
        hardcoded.sort()
        for cc_num, offsets in hardcoded:
            print(f"   CC {cc_num:3d}: 0x{offsets[0]:05X}")
        
        print("\n" + "=" * 80)
    
    def export_cc_patterns(self, output_file):
        """Export all CC patterns to CSV"""
        b0_patterns = self.find_b0_patterns()
        
        with open(output_file, 'w') as f:
            f.write("offset_hex,offset_dec,cc_number,cc_hex\n")
            for offset, cc_num in b0_patterns:
                f.write(f"0x{offset:05X},{offset},{cc_num},0x{cc_num:02X}\n")
        
        print(f"✓ Exported {len(b0_patterns)} patterns to {output_file}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 firmware_analyzer.py <firmware_binary>")
        sys.exit(1)
    
    firmware_path = sys.argv[1]
    
    try:
        analyzer = FirmwareAnalyzer(firmware_path)
        analyzer.print_report()
        
        # Export patterns
        output_file = firmware_path.replace('.bin', '_cc_patterns.csv')
        analyzer.export_cc_patterns(output_file)
        
    except FileNotFoundError:
        print(f"Error: File not found: {firmware_path}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
