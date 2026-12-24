#!/usr/bin/env python3
# The command; its code is lib/registry-check.py.
import importlib, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))
importlib.import_module("registry-check").main()
