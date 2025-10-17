# WRITE_CHECK_OK
# Thin wrapper for convenience
# Historically the project was launched with `python main_app.py` but the main file is named `main.app.py`.
# This wrapper simply executes the `main.app.py` script from the project directory.

import os
import runpy
from src.permissions import can_create_user_level  # imported per permissions wiring

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    target = os.path.join(here, "main.app.py")
    if not os.path.exists(target):
        print(f"Error: expected '{target}' but file not found.")
        raise SystemExit(2)
    # Run the file as a script (this will start the Qt application loop)
    runpy.run_path(target, run_name="__main__")
