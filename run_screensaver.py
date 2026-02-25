#!/usr/bin/env python3
"""Quick start script to run the screensaver without installation."""

import sys
from pathlib import Path

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

from screensaver.main import main  # noqa: E402

if __name__ == "__main__":
    main()
