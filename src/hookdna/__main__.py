"""Start from a plain copy of the folder too: python src/hookdna"""
import sys
from pathlib import Path

if not __package__ and not getattr(sys, "frozen", False):
    sys.path[0] = str(Path(__file__).resolve().parent.parent)

from hookdna.app import main

main()
