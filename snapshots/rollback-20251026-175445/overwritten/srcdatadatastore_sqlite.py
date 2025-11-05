# -*- coding: utf-8 -*-

"""

Compatibility shim: accidental root-level duplicate of datastore module.

Use the canonical module `src.data.datastore_sqlite` instead.

"""


from src.data.datastore_sqlite import *  # noqa: F401,F403
