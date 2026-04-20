import sys
import os

if len(sys.argv) > 1 and sys.argv[1] == "--gui":
    from detox_assistant.gui import run_gui
    run_gui()
else:
    from detox_assistant.cli import run
    run()
