#!/usr/bin/env python3
"""
Hubstaff Guardian - Main entry point (GUI version without console window).
This file is used when running the application as a Windows GUI app.
"""

import sys
import os

# Add the application directory to the Python path
app_dir = os.path.dirname(os.path.abspath(__file__))
if app_dir not in sys.path:
    sys.path.insert(0, app_dir)

# Import and run main application
from main import main

if __name__ == "__main__":
    sys.exit(main())
