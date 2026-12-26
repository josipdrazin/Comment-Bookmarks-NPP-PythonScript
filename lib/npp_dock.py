# -*- coding: utf-8 -*-
import ctypes
from ctypes import wintypes
import wx
from .npp_wx import (
	find_npp_hwnd,
	ensure_wx_app,
	stop_wx_idle_pump,
)
from .helpers import to_unicode


try:
	from Npp import notepad, NOTIFICATION
	HAS_NPP = True
except ImportError:
	notepad = None
	NOTIFICATION = None
	HAS_NPP = False

user32 = ctypes.windll.user32

LONG_PTR = ctypes.c_ssize_t

user32.GetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int]
user32.GetWindowLongPtrW.restype = LONG_PTR
user32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, LONG_PTR]
user32.SetWindowLongPtrW.restype = LONG_PTR
user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.SendMessageW.restype = LONG_PTR
user32.IsWindow.argtypes = [wintypes.HWND]
user32.IsWindow.restype = wintypes.BOOL

WM_USER = 0x0400
NPPMSG = WM_USER + 1000
NPPM_DMMREGASDCKDLG = NPPMSG + 33
NPPM_DMMSHOW = NPPMSG + 30
NPPM_DMMHIDE = NPPMSG + 31

DOCK_POSITIONS = {
	"left":   0x00000000,
	"right":  0x02000000,
	"top":    0x04000000,
	"bottom": 0x06000000,
}

class tTbData(ctypes.Structure):
	_fields_ = [
		("hClient", wintypes.HWND),
		("pszName", wintypes.LPCWSTR),
		("dlgID", ctypes.c_int),
		("uMask", wintypes.UINT),
		("hIconTab", wintypes.HICON),
		("pszAddInfo", wintypes.LPCWSTR),
		("rcFloat", wintypes.RECT),
		("iPrevCont", ctypes.c_int),
		("pszModuleName", wintypes.LPCWSTR),
	]

if not hasattr(wx, "_npp_dock_registry"):
	wx._npp_dock_registry = {}

_npp_shutdown_hooked = False
_npp_shutting_down = False
_next_dlg_id = 55001

def _on_npp_shutdown(args=None):
	global _npp_shutting_down
	if _npp_shutting_down:
		return
	_npp_shutting_down = True

	# 1. Notify every docked panel first (while parent HWNDs are still valid)
	for name, inst in list(getattr(wx, "_npp_dock_registry", {}).items()):
		try:
			if inst and user32.IsWindow(inst.GetHandle()):
				inst.on_notepad_destroy()
		except Exception:
			pass

	# 2. Stop the shared Win32 wx idle pump in helpers.py
	stop_wx_idle_pump()

	# 3. Destroy all docked wx frames
	for name, inst in list(getattr(wx, "_npp_dock_registry", {}).items()):
		try:
			if inst and user32.IsWindow(inst.GetHandle()):
				inst.Destroy()
		except Exception:
			pass
	if hasattr(wx, "_npp_dock_registry"):
		wx._npp_dock_registry.clear()

	# 4. Flush pending events and exit wx.App
	app = wx.GetApp()
	if app:
		try:
			app.ProcessPendingEvents()
			app.ExitMainLoop()
		except Exception:
			pass


class NppDockablePanel(wx.Frame):
	PANEL_NAME = u"Custom Panel"
	DOCKING = "right"
	DEFAULT_SIZE = (280, 500)

	def __init__(self):
		super(NppDockablePanel, self).__init__(
			None,
			title=self.PANEL_NAME,
			size=self.DEFAULT_SIZE,
			style=wx.BORDER_NONE | wx.CLIP_CHILDREN | wx.FULL_REPAINT_ON_RESIZE
		)
		self._tb_data = None
		self._npp_hwnd = None

	def _dock_to_npp(self, npp_hwnd):
		global _next_dlg_id
		self._npp_hwnd = npp_hwnd
		hwnd = self.GetHandle()

		GWL_STYLE = -16
		WS_CHILD = 0x40000000
		WS_CLIPCHILDREN = 0x02000000
		WS_CLIPSIBLINGS = 0x04000000
		WS_POPUP = 0x80000000
		style = user32.GetWindowLongPtrW(hwnd, GWL_STYLE)
		new_style = (style & ~WS_POPUP) | WS_CHILD | WS_CLIPCHILDREN | WS_CLIPSIBLINGS
		user32.SetWindowLongPtrW(hwnd, GWL_STYLE, new_style)
		user32.SetParent(hwnd, npp_hwnd)

		tb = tTbData()
		tb.hClient = hwnd
		tb.pszName = to_unicode(self.PANEL_NAME)
		tb.dlgID = _next_dlg_id
		_next_dlg_id += 1
		tb.uMask = DOCK_POSITIONS.get(self.DOCKING.lower(), DOCK_POSITIONS["right"])
		tb.pszModuleName = u"PythonScript.dll"
		self._tb_data = tb

		user32.SendMessageW(npp_hwnd, NPPM_DMMREGASDCKDLG, 0, ctypes.addressof(tb))
		self.Show()
		self.Layout()
		self.Refresh()

	def reveal(self):
		if self._npp_hwnd and user32.IsWindow(self._npp_hwnd):
			user32.SendMessageW(self._npp_hwnd, NPPM_DMMSHOW, 0, self.GetHandle())
		self.Show()
		self.Layout()
		self.Refresh()

	def on_panel_shown(self):
		pass

	def on_notepad_destroy(self):
		"""Override in subclasses to release native/CEF/ActiveX handles before HWND teardown."""
		pass

	@classmethod
	def get_instance(cls):
		inst = wx._npp_dock_registry.get(cls.PANEL_NAME)
		if inst and user32.IsWindow(inst.GetHandle()):
			return inst
		return None

	@classmethod
	def show_or_focus(cls, delay_sec=0.0):
		def _create_on_main():
			global _npp_shutdown_hooked
			npp_hwnd = find_npp_hwnd()
			if not npp_hwnd:
				return

			if HAS_NPP and not _npp_shutdown_hooked:
				_npp_shutdown_hooked = True
				notepad.callback(_on_npp_shutdown, [NOTIFICATION.SHUTDOWN])

			inst = cls.get_instance()
			if inst is not None:
				inst.reveal()
				inst.on_panel_shown()
				return

			inst = cls()
			wx._npp_dock_registry[cls.PANEL_NAME] = inst
			inst._dock_to_npp(npp_hwnd)
			inst.on_panel_shown()

		delay_ms = max(10, int(delay_sec * 1000))
		ensure_wx_app(_create_on_main, delay_ms=delay_ms)
