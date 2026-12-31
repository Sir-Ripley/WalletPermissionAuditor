#!/usr/bin/env python3
"""Smoke test: argument validation and chain table (no network)."""
import subprocess, sys, pathlib
script = pathlib.Path(__file__).parent.parent / "scripts" / "audit_allowances.py"
r = subprocess.run([sys.executable, str(script), "not-an-address"], capture_output=True, text=True)
assert r.returncode == 2
r = subprocess.run([sys.executable, str(script), "0x"+"0"*40, "--chain", "nope"], capture_output=True, text=True)
assert r.returncode == 2
print("PASS wallet-permission-auditor")
