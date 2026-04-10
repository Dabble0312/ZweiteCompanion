#!/usr/bin/env python3
"""
Brain System - Main Entry Point

Run this to start the Brain System API server.
"""

import sys
import os

# Add the parent directory to the path so we can import brain_system
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain_system.api.main import app, main

if __name__ == "__main__":
    print("Starting Brain System API Server...")
    print("API will be available at http://localhost:8000")
    print("API docs at http://localhost:8000/docs")
    print("-" * 50)
    main()
