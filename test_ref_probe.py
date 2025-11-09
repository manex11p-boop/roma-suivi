# -*- coding: utf-8 -*-
"""Test script with DEBUG logging to trace reference flow."""
import logging
import sys

sys.path.insert(0, ".")

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.FileHandler("ref_probe_test.log"), logging.StreamHandler()],
)

from src.main import main

print("Starting with DEBUG logging...")
main()
