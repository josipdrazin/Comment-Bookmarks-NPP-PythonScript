# -*- coding: utf-8 -*-
from Npp import notepad, NOTIFICATION
import comment_bookmarks

def _on_npp_ready(args):
	notepad.clearCallbacks(_on_npp_ready)
	if comment_bookmarks.get_run_on_startup():
		comment_bookmarks.show_sidebar(delay_sec=0.1)

notepad.callback(_on_npp_ready, [NOTIFICATION.READY])
