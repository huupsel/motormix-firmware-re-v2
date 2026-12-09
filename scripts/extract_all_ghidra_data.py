#!/usr/bin/env python3
"""
Extract ALL Ghidra analysis data from motormix firmware binary.
Runs headless - no GUI needed. Exports to JSON files for later analysis.
"""

import json
import sys
from pathlib import Path

# Try PyGhidra import
try:
    from pyghidra import PyGhidra
    print("✅ PyGhidra available")
except ImportError:
    print("❌ PyGhidra not found. Install with: pip install 'ghidra-mcp[headless]'")
    sys.exit(1)

BINARY_PATH = Path(__file__).parent / "firmware/original/motormix_v2.02.bin"
OUTPUT_DIR = Path(__file__).parent / "analysis_export"

def export_ghidra_data():
    """Extract all Ghidra analysis data from binary."""
    
    OUTPUT_DIR.mkdir(exist_ok=True)
    print(f"📁 Output directory: {OUTPUT_DIR}")
    
    with PyGhidra() as ghidra:
        print(f"📂 Loading binary: {BINARY_PATH}")
        program = ghidra.openBinary(str(BINARY_PATH))
        
        if not program:
            print("❌ Failed to load binary")
            return False
        
        listing = program.getListing()
        symbol_table = program.getSymbolTable()
        reference_manager = program.getReferenceManager()
        memory = program.getMemory()
        
        print("🔍 Analyzing...")
        
        # 1. EXTRACT ALL FUNCTIONS
        print("  → Functions")
        functions_data = []
        function_manager = program.getFunctionManager()
        
        for func in function_manager.getFunctions(True):
            func_data = {
                "name": func.getName(),
                "entry_point": f"0x{func.getEntryPoint().getOffset():04X}",
                "body": str(func.getBody()),
                "parameters": int(func.getParameters().__len__()) if hasattr(func, 'getParameters') else 0,
                "size": func.getBody().getNumAddresses() if func.getBody() else 0,
            }
            functions_data.append(func_data)
        
        with open(OUTPUT_DIR / "functions.json", "w") as f:
            json.dump(functions_data, f, indent=2)
        print(f"     ✅ {len(functions_data)} functions")
        
        # 2. EXTRACT ALL STRINGS
        print("  → Strings")
        strings_data = []
        string_manager = program.getStringManager()
        
        for string_ref in listing.getDefinedData(True):
            if hasattr(string_ref, 'getDefaultValueRepresentation'):
                try:
                    string_val = string_ref.getDefaultValueRepresentation()
                    if string_val and len(str(string_val)) > 2:
                        strings_data.append({
                            "address": f"0x{string_ref.getAddress().getOffset():04X}",
                            "value": str(string_val)[:200],
                            "length": len(str(string_val))
                        })
                except:
                    pass
        
        with open(OUTPUT_DIR / "strings.json", "w") as f:
            json.dump(strings_data, f, indent=2)
        print(f"     ✅ {len(strings_data)} strings")
        
        # 3. EXTRACT ALL XREFS (cross-references)
        print("  → Cross-references")
        xrefs_data = []
        
        for func in function_manager.getFunctions(True):
            func_addr = func.getEntryPoint().getOffset()
            refs_to = reference_manager.getReferencesTo(func.getEntryPoint())
            refs_from = reference_manager.getReferencesFrom(func.getEntryPoint())
            
            for ref in refs_to:
                xrefs_data.append({
                    "from": f"0x{ref.getFromAddress().getOffset():04X}",
                    "to": f"0x{func_addr:04X}",
                    "type": "ref_to"
                })
            
            for ref in refs_from:
                xrefs_data.append({
                    "from": f"0x{func_addr:04X}",
                    "to": f"0x{ref.getToAddress().getOffset():04X}",
                    "type": "ref_from"
                })
        
        with open(OUTPUT_DIR / "xrefs.json", "w") as f:
            json.dump(xrefs_data, f, indent=2)
        print(f"     ✅ {len(xrefs_data)} cross-references")
        
        # 4. EXTRACT ALL COMMENTS
        print("  → Comments")
        comments_data = []
        
        for func in function_manager.getFunctions(True):
            comment = func.getComment()
            if comment:
                comments_data.append({
                    "address": f"0x{func.getEntryPoint().getOffset():04X}",
                    "function": func.getName(),
                    "comment": comment
                })
        
        with open(OUTPUT_DIR / "comments.json", "w") as f:
            json.dump(comments_data, f, indent=2)
        print(f"     ✅ {len(comments_data)} comments")
        
        # 5. EXTRACT PROGRAM INFO
        print("  → Program info")
        program_info = {
            "binary": str(BINARY_PATH),
            "size": program.getMemory().getSize(),
            "image_base": f"0x{program.getImageBase().getOffset():04X}",
            "language": str(program.getLanguage()),
            "compiler_spec": str(program.getCompilerSpec()),
            "total_functions": len(functions_data),
            "total_strings": len(strings_data),
        }
        
        with open(OUTPUT_DIR / "program_info.json", "w") as f:
            json.dump(program_info, f, indent=2)
        print(f"     ✅ Program info")
        
        # 6. EXTRACT MEMORY MAP
        print("  → Memory regions")
        memory_data = []
        for block in memory:
            memory_data.append({
                "start": f"0x{block.getStart().getOffset():04X}",
                "end": f"0x{block.getEnd().getOffset():04X}",
                "size": block.getSize(),
                "name": block.getName(),
                "permissions": {
                    "read": block.isRead(),
                    "write": block.isWrite(),
                    "execute": block.isExecute()
                }
            })
        
        with open(OUTPUT_DIR / "memory_map.json", "w") as f:
            json.dump(memory_data, f, indent=2)
        print(f"     ✅ {len(memory_data)} memory regions")
        
        print("\n✅ All data exported to:")
        for f in sorted(OUTPUT_DIR.glob("*.json")):
            size_kb = f.stat().st_size / 1024
            print(f"   - {f.name} ({size_kb:.1f} KB)")
        
        return True

if __name__ == "__main__":
    try:
        success = export_ghidra_data()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
