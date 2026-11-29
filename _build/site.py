#!/usr/bin/env python3
"""Rebuild the homepage, supporting pages and a curated publish directory."""
from pathlib import Path
import subprocess, sys

HERE=Path(__file__).resolve().parent
for script in ('build.py','pages.py','export.py'):
    subprocess.run([sys.executable,str(HERE/script)],check=True)
