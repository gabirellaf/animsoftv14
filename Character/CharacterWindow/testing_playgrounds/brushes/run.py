#!/usr/bin/env python3
"""
Launch the sculpt brush test environment.
Run this file directly with Python.
"""

import sys
import os

# Ensure we can import the brush_test_window module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from brush_test_window import main

if __name__ == "__main__":
    main()
