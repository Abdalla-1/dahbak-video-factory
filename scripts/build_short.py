#!/usr/bin/env python3
"""Backward-compatible entry point; all rendering now uses approved voice.wav assets."""
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.argv[0] = str(ROOT / "scripts" / "render_short.py")
runpy.run_path(sys.argv[0], run_name="__main__")
