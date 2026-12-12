"""With the button up and other recorders closed, test real stream restarts."""
from pathlib import Path
import re
import subprocess
import sys
import time

name = sys.argv[1] if len(sys.argv) > 1 else "Chut"
if name not in ("Chut", "Chut Test"):
    sys.exit("Expected Chut or Chut Test")
meter = Path(__file__).resolve().parents[1] / "build" / "level"

def usb_id():
    tree = subprocess.check_output(["ioreg", "-p", "IOUSB", "-w0"], text=True)
    matches = re.findall(r"\+-o " + re.escape(name) + r"@.*?id (0x[0-9a-f]+),", tree)
    if len(matches) != 1:
        sys.exit(f"Expected one {name} USB device, found {len(matches)}")
    return matches[0]

initial = usb_id()
for cycle in range(1, 9):
    result = subprocess.check_output([meter, "1.5", name], timeout=10, text=True)
    windows = [line for line in result.splitlines() if " dBFS " in line]
    if len(windows) < 10 or any("zero 100%" not in line for line in windows):
        sys.exit(f"Cycle {cycle} missing data or non-silent\n{result}")
    # Allow Core Audio to actually close the interface between users.
    time.sleep(3)
    if usb_id() != initial:
        sys.exit(f"USB device re-enumerated on cycle {cycle}")
    print(f"Cycle {cycle} passed, {len(windows)} silent windows", flush=True)
