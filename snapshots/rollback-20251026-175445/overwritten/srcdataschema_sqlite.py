# -*- coding: utf-8 -*-

"""

Compatibility shim: accidental root-level duplicate of schema module.

Use the canonical module `src.data.schema_sqlite` instead.

"""


from src.data.schema_sqlite import *  # noqa: F401,F403
