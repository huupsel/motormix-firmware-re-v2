
import sys

# Target address
target_addr = 0x1551

# Get the function at the address
func = getFunctionAt(toAddr(target_addr))

if func:
    print("=" * 60)
    print("FUNCTION ANALYSIS: 0x{:04X}".format(target_addr))
    print("=" * 60)
    print("Name:", func.getName())
    print("Entry Point:", hex(func.getEntryPoint().getOffset()))
    print("Body:", func.getBody())
    
    # Get decompiled code
    from ghidra.program.model.pcode import HighFunctionDBUtil
    hf = HighFunctionDBUtil.getHighFunction(func)
    if hf:
        print("
DECOMPILED CODE:")
        print(str(hf.getC()))
    
    # Try to get disassembly
    listing = currentProgram.getListing()
    print("
DISASSEMBLY:")
    instr = listing.getInstructionAt(toAddr(target_addr))
    count = 0
    while instr and count < 50:
        print("  {:04X}: {}".format(instr.getAddress().getOffset(), instr))
        instr = listing.getInstructionAfter(instr)
        count += 1
        if instr and instr.getAddress().getOffset() >= func.getBody().getMaxAddress().getOffset():
            break
else:
    print("No function found at 0x{:04X}".format(target_addr))

