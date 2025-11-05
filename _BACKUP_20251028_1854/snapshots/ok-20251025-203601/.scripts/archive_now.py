# -*- coding: utf-8 -*-

import os

import sys


sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.tools.auto_archiver import run_auto_archive


# Set dry_run=False to actually perform the archiving.

res = run_auto_archive(dry_run=False)

print(res)
