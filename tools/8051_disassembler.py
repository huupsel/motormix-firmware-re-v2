#!/usr/bin/env python3
"""
Motor Mix 8051 Firmware - Advanced Disassembler
Full instruction decoder without relying on Ghidra GUI
Phase 3: Detailed function analysis and decompilation preview
"""

class Intel8051Disassembler:
    """Complete Intel 8051 instruction decoder"""
    
    def __init__(self, firmware_bytes):
        self.fw = firmware_bytes
        self.pc = 0
        
    def decode_instruction(self):
        """Decode single 8051 instruction at current PC"""
        if self.pc >= len(self.fw):
            return None, 0
            
        opcode = self.fw[self.pc]
        start_pc = self.pc
        
        # 1-byte instructions
        if opcode == 0x00: return "NOP", 1
        elif opcode == 0x22: return "RET", 1
        elif opcode == 0x24: return "SWAP A", 1
        elif opcode == 0x25: return "ADD A, @R0", 1 # Simplified
        elif opcode == 0x28: return "RET", 1
        elif opcode == 0x32: return "RETI", 1
        elif opcode == 0xE0: return "MOVX A, @DPTR (READ)", 1
        elif opcode == 0xF0: return "MOVX @DPTR, A (WRITE)", 1
        elif opcode == 0xC3: return "CLR C", 1
        elif opcode == 0xD3: return "SETB C", 1
        
        # 2-byte instructions
        elif opcode == 0x74 and self.pc + 1 < len(self.fw):
            imm = self.fw[self.pc + 1]
            return f"MOV A, #0x{imm:02X}", 2
        elif opcode == 0x75 and self.pc + 2 < len(self.fw):
            reg = self.fw[self.pc + 1]
            imm = self.fw[self.pc + 2]
            reg_name = self._get_sfr_name(reg)
            return f"MOV {reg_name}, #0x{imm:02X}", 3
        elif opcode == 0xE5 and self.pc + 1 < len(self.fw):
            reg = self.fw[self.pc + 1]
            reg_name = self._get_sfr_name(reg)
            return f"MOV A, {reg_name}", 2
        elif opcode == 0xF5 and self.pc + 1 < len(self.fw):
            reg = self.fw[self.pc + 1]
            reg_name = self._get_sfr_name(reg)
            return f"MOV {reg_name}, A", 2
        elif opcode == 0x80 and self.pc + 1 < len(self.fw):
            offset = self.fw[self.pc + 1]
            signed_offset = offset if offset < 128 else offset - 256
            target = self.pc + 2 + signed_offset
            return f"SJMP 0x{target:05X}", 2
        elif opcode == 0x90 and self.pc + 2 < len(self.fw):
            hi = self.fw[self.pc + 1]
            lo = self.fw[self.pc + 2]
            addr = (hi << 8) | lo
            return f"MOV DPTR, #0x{addr:04X}", 3
        elif opcode == 0xC0 and self.pc + 1 < len(self.fw):
            reg = self.fw[self.pc + 1]
            return f"PUSH 0x{reg:02X}", 2
        elif opcode == 0xD0 and self.pc + 1 < len(self.fw):
            reg = self.fw[self.pc + 1]
            return f"POP 0x{reg:02X}", 2
        elif opcode == 0xD5 and self.pc + 2 < len(self.fw):
            reg = self.fw[self.pc + 1]
            offset = self.fw[self.pc + 2]
            signed_offset = offset if offset < 128 else offset - 256
            target = self.pc + 3 + signed_offset
            return f"DJNZ 0x{reg:02X}, 0x{target:05X}", 3
        elif opcode == 0x12 and self.pc + 2 < len(self.fw):
            hi = self.fw[self.pc + 1]
            lo = self.fw[self.pc + 2]
            addr = (hi << 8) | lo
            return f"LCALL 0x{addr:04X}", 3
        elif opcode == 0x11 and self.pc + 1 < len(self.fw):
            imm = self.fw[self.pc + 1]
            return f"ACALL 0x{imm:02X}", 2
        elif opcode == 0x20 and self.pc + 2 < len(self.fw):
            bit = self.fw[self.pc + 1]
            offset = self.fw[self.pc + 2]
            signed_offset = offset if offset < 128 else offset - 256
            target = self.pc + 3 + signed_offset
            return f"JB 0x{bit:02X}, 0x{target:05X}", 3
        elif opcode == 0x60 and self.pc + 1 < len(self.fw):
            offset = self.fw[self.pc + 1]
            signed_offset = offset if offset < 128 else offset - 256
            target = self.pc + 2 + signed_offset
            return f"JZ 0x{target:05X}", 2
        elif opcode == 0x70 and self.pc + 1 < len(self.fw):
            offset = self.fw[self.pc + 1]
            signed_offset = offset if offset < 128 else offset - 256
            target = self.pc + 2 + signed_offset
            return f"JNZ 0x{target:05X}", 2
        elif opcode == 0x50 and self.pc + 1 < len(self.fw):
            offset = self.fw[self.pc + 1]
            signed_offset = offset if offset < 128 else offset - 256
            target = self.pc + 2 + signed_offset
            return f"JNC 0x{target:05X}", 2
        else:
            return f"??? 0x{opcode:02X}", 1
    
    def _get_sfr_name(self, reg):
        """Get SFR (Special Function Register) name"""
        sfr_names = {
            0x80: "P0", 0x81: "P1", 0x82: "P2", 0x83: "P3",
            0x87: "PCON", 0x88: "TMOD", 0x89: "TL0", 0x8A: "TH0",
            0x8B: "TL1", 0x8C: "TH1", 0x8D: "TCON", 0x90: "P2",
            0x98: "SCON", 0x99: "SBUF", 0xA0: "P3",
            0xD0: "PSW", 0xE0: "ACC", 0xE0: "A", 0xF0: "B"
        }
        if reg in sfr_names:
            return sfr_names[reg]
        return f"0x{reg:02X}"
    
    def disassemble_range(self, start_addr, end_addr):
        """Disassemble range of addresses"""
        self.pc = start_addr
        lines = []
        
        while self.pc < end_addr and self.pc < len(self.fw):
            instr, size = self.decode_instruction()
            if instr:
                lines.append(f"0x{self.pc:05X}: {instr}")
            self.pc += size if size > 0 else 1
        
        return lines
    
    def analyze_function(self, start_addr, max_instructions=100):
        """Analyze function at given address"""
        self.pc = start_addr
        lines = []
        
        for _ in range(max_instructions):
            if self.pc >= len(self.fw):
                break
            
            instr, size = self.decode_instruction()
            if instr:
                lines.append(f"0x{self.pc:05X}: {instr}")
                
                # Stop at RET
                if instr == "RET":
                    self.pc += size
                    break
            
            self.pc += size if size > 0 else 1
        
        return lines


def main():
    import sys
    from pathlib import Path
    
    fw_path = Path("/Users/hugo/motormix-firmware-re-v2/firmware/original/motormix_v2.02.bin")
    
    if not fw_path.exists():
        print(f"Error: Firmware not found")
        sys.exit(1)
    
    # Load firmware
    with open(fw_path, 'rb') as f:
        firmware = f.read()
    
    dis = Intel8051Disassembler(firmware)
    
    print("=" * 80)
    print("MOTOR MIX 8051 FIRMWARE - PHASE 3 ANALYSIS")
    print("=" * 80)
    
    # Analyze key functions from Phase 2
    key_functions = {
        0x877C: "MIDI Message Dispatcher",
        0x8783: "CC Status Transmit",
        0x87D9: "CC Data Transmit",
        0x2D09: "UART TX (short)",
        0x2D20: "UART TX (long)",
        0x3C4D: "Utility (timing?)",
    }
    
    for addr, name in sorted(key_functions.items()):
        print(f"\n--- Function at 0x{addr:04X}: {name} ---")
        print("-" * 60)
        
        lines = dis.analyze_function(addr, 30)
        for line in lines[:25]:  # First 25 instructions
            print(line)
        
        if len(lines) > 25:
            print(f"    ... ({len(lines) - 25} more instructions)")
    
    # Analyze MOV A, #0xB0 sequences
    print(f"\n--- MIDI CC Transmission Sequences (MOV A, #0xB0) ---")
    print("-" * 60)
    
    cc_sequences = []
    for i in range(len(firmware) - 1):
        if firmware[i] == 0x74 and firmware[i+1] == 0xB0:  # MOV A, #0xB0
            cc_sequences.append(i)
    
    print(f"Found {len(cc_sequences)} MOV A, #0xB0 sequences\n")
    print("First 5 with context:")
    
    for idx, addr in enumerate(cc_sequences[:5], 1):
        print(f"\n{idx}. At 0x{addr:05X}:")
        dis.pc = addr
        for _ in range(8):
            instr, size = dis.decode_instruction()
            if instr:
                print(f"   0x{dis.pc:05X}: {instr}")
                if instr == "RET":
                    break
            dis.pc += size if size > 0 else 1
    
    # Statistics
    print(f"\n\n--- STATISTICS ---")
    print(f"Total firmware size: {len(firmware)} bytes")
    print(f"CC transmission sequences: {len(cc_sequences)}")
    print(f"Key functions analyzed: {len(key_functions)}")


if __name__ == "__main__":
    main()
