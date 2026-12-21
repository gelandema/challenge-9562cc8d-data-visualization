#!/usr/bin/env python3
"""Re-run the frozen viz_spec.json against its immutable local input snapshot."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else root / "reproduced"
subprocess.run([sys.executable, str(root / "visualize.py"), "--spec", str(root / "viz_spec.json"), "--output-dir", str(out)], check=True)
print(out)
