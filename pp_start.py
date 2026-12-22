"""What the installed command pp does: start pp.py, the 50 lines, as they are."""
import os
import sys


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    os.execv(sys.executable, [sys.executable, os.path.join(here, "pp.py"), *sys.argv[1:]])
