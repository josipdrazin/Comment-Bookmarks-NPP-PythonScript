# -*- coding: utf-8 -*-
import os
import sys

_PKG_DIR = os.path.dirname(os.path.abspath(__file__))
if _PKG_DIR not in sys.path:
    sys.path.insert(0, _PKG_DIR)

from CommentBookmarks import show_sidebar, get_run_on_startup