# tools/smoke_start.py

#

# Usage: .\.venv\Scripts\python.exe .\tools\smoke_start.py

#

# Performs a quick smoke test of the application's startup process.

# It launches the main window, waits for a few seconds, and then closes it.

# The script will exit with a non-zero status code if any exceptions occur

# during initialization, providing a basic check that the app is not critically broken.


import sys

import os

from PyQt5.QtWidgets import QApplication

from PyQt5.QtCore import QTimer


# Adjust path to allow importing from the root directory

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


try:

    from src.main import MainWindow

    print("Successfully imported MainWindow from src.main")

except ImportError as e:

    print(f"Failed to import MainWindow: {e}")

    sys.exit(1)


def run_smoke_test():
    """

    Initializes the application, runs it for a short duration, and then exits.

    """

    print("Starting smoke test...")

    app = QApplication(sys.argv)

    try:

        # The main_app now starts MainWindow directly with admin rights

        print("Creating MainWindow...")

        main_window = MainWindow(level=1, username="admin_smoke_test")

        main_window.show()

        print("MainWindow created and shown.")

        # Close the application after 3 seconds

        QTimer.singleShot(3000, lambda: main_window.close())

        print("Timer set to close the app in 3 seconds.")

    except Exception as e:

        print(f"An error occurred during MainWindow initialization: {e}")

        sys.exit(1)

    print("Executing application...")

    exit_code = app.exec_()

    print(f"Application finished with exit code: {exit_code}")

    # A successful run should result in a zero exit code

    if exit_code != 0:

        print("Smoke test failed: Application exited with a non-zero code.")

        sys.exit(exit_code)

    print("Smoke test passed successfully.")

    sys.exit(0)


if __name__ == "__main__":

    run_smoke_test()
