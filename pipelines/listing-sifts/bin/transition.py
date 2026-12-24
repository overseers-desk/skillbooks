#!/usr/bin/env python3
# The command; its code is lib/transitions/__init__.py.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))
import transitions

transitions.main()
