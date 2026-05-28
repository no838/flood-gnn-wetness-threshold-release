#!/usr/bin/env python3
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
subprocess.check_call([sys.executable, str(root / "scripts" / "00_check_inputs.py")])
print("Release candidate smoke test complete. Full raw-data rerun still requires provider data access.")
