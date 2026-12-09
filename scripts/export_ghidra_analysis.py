#!/usr/bin/env python3
"""
Export ALL Ghidra analysis data from motormix firmware.
Uses Ghidra's analyzeHeadless command + custom script.
No GUI, runs once, creates reusable JSON export files.
"""

import json
import subprocess
import tempfile
from pathlib import Path
import sys

GHIDRA_DIR = Path("/opt/homebrew/Cellar/ghidra/12.2/libexec")
ANALYZE_HEADLESS = GHIDRA_DIR / "support" / "analyzeHeadless"
BINARY = Path(__file__).parent / "firmware/original/motormix_v2.02.bin"
OUTPUT_DIR = Path(__file__).parent / "analysis_export"

def run_ghidra_script():
    """Create and run a Ghidra script to export all analysis data."""
    
    # Create Ghidra Python script
    script = """
# Ghidra script to export all analysis data as JSON
# @author 
# @category Search
# @keybinding 
# @menupath Tools.Export Analysis
# @toolbar 

import json
from ghidra.program.model.address import AddressSet

output_dir = "%s"

# 1. Export all functions
functions = []
fm = currentProgram.getFunctionManager()
for func in fm.getFunctions(True):
    functions.append({
        "name": func.getName(),
        "address": "0x{:04X}".format(func.getEntryPoint().getOffset()),
        "size": func.getBody().getNumAddresses() if func.getBody() else 0,
    })

with open(output_dir + "/functions.json", "w") as f:
    json.dump(functions, f, indent=2)
print("✅ Exported {} functions".format(len(functions)))

# 2. Export all strings
strings = []
listing = currentProgram.getListing()
for data in listing.getDefinedData(True):
    try:
        val = data.getDefaultValueRepresentation()
        if val and len(str(val)) > 2:
            strings.append({
                "address": "0x{:04X}".format(data.getAddress().getOffset()),
                "value": str(val)[:200]
            })
    except:
        pass

with open(output_dir + "/strings.json", "w") as f:
    json.dump(strings, f, indent=2)
print("✅ Exported {} strings".format(len(strings)))

# 3. Export all xrefs
xrefs = []
ref_manager = currentProgram.getReferenceManager()
fm = currentProgram.getFunctionManager()

for func in fm.getFunctions(True):
    func_addr = func.getEntryPoint()
    for ref in ref_manager.getReferencesTo(func_addr):
        xrefs.append({
            "from": "0x{:04X}".format(ref.getFromAddress().getOffset()),
            "to": "0x{:04X}".format(func_addr.getOffset()),
            "type": "call"
        })

with open(output_dir + "/xrefs.json", "w") as f:
    json.dump(xrefs, f, indent=2)
print("✅ Exported {} xrefs".format(len(xrefs)))

# 4. Export program info
program_info = {
    "binary": str(currentProgram.getDomainFile()),
    "image_base": "0x{:04X}".format(currentProgram.getImageBase().getOffset()),
    "language": str(currentProgram.getLanguage()),
    "compiler": str(currentProgram.getCompilerSpec()),
    "total_functions": len(functions),
    "total_strings": len(strings),
    "total_xrefs": len(xrefs),
}

with open(output_dir + "/program_info.json", "w") as f:
    json.dump(program_info, f, indent=2)
print("✅ Exported program info")

print("✅ ALL DATA EXPORTED!")
""" % str(OUTPUT_DIR)
    
    # Write script to temp file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(script)
        script_path = f.name
    
    print(f"📝 Script: {script_path}")
    
    # Create project directory
    project_dir = tempfile.mkdtemp()
    print(f"📁 Project: {project_dir}")
    
    # Run analyzeHeadless
    print(f"\n🔧 Running Ghidra headless analyzer...")
    print(f"   Binary: {BINARY}")
    
    cmd = [
        str(ANALYZE_HEADLESS),
        project_dir,
        "motormix",
        "-import", str(BINARY),
        "-scriptPath", str(Path(script_path).parent),
        "-postScript", Path(script_path).name,
        "-noanalysis"  # Skip auto-analysis, we'll use custom script
    ]
    
    print(f"   Command: {' '.join(cmd)}\n")
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.stdout:
        print("STDOUT:")
        print(result.stdout)
    if result.stderr:
        print("STDERR:")
        print(result.stderr)
    
    # Check output
    OUTPUT_DIR.mkdir(exist_ok=True)
    files = list(OUTPUT_DIR.glob("*.json"))
    
    if files:
        print(f"\n✅ SUCCESS! Exported {len(files)} files:")
        for f in sorted(files):
            size = f.stat().st_size / 1024
            print(f"   - {f.name} ({size:.1f} KB)")
        return True
    else:
        print("❌ No output files generated")
        return False

if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    if not BINARY.exists():
        print(f"❌ Binary not found: {BINARY}")
        sys.exit(1)
    
    if not ANALYZE_HEADLESS.exists():
        print(f"❌ analyzeHeadless not found: {ANALYZE_HEADLESS}")
        sys.exit(1)
    
    print(f"🚀 Ghidra Data Exporter\n")
    print(f"Binary: {BINARY}")
    print(f"Output: {OUTPUT_DIR}\n")
    
    success = run_ghidra_script()
    sys.exit(0 if success else 1)
