# -*- coding: utf-8 -*-
import base64, io, json, os, re, wx
from Npp import notepad, editor, NOTIFICATION, SCINTILLANOTIFICATION, MENUCOMMAND, LANGTYPE
from lib.npp_dock import NppDockablePanel
from lib.npp_wx import safe_call, set_tooltip
from wx import (
	Bitmap,
	BitmapButton,
	BoxSizer,
	Button,
	CallAfter,
	CallLater,
	CheckBox,
	Colour,
	Dialog,
	Image,
	ListBox,
	ListCtrl,
	Menu,
	RadioBox,
	StaticText,
	TextCtrl,
	TextDataObject,
	TheClipboard,
)

class ManageKeywordsDialog(Dialog):
	def __init__(self, parent, keywords):
		super(ManageKeywordsDialog, self).__init__(parent, title="Manage Comment Keywords", size=(300, 320))
		self.keywords = list(keywords)

		vbox = BoxSizer(wx.VERTICAL)
		vbox.Add(StaticText(self, label="Active Keywords (case-insensitive):"), 0, wx.ALL, 8)

		self.listbox = ListBox(self, choices=self.keywords, style=wx.LB_SINGLE)
		vbox.Add(self.listbox, 1, wx.LEFT | wx.RIGHT | wx.EXPAND, 8)

		add_row = BoxSizer(wx.HORIZONTAL)
		self.input_ctrl = TextCtrl(self, style=wx.TE_PROCESS_ENTER)
		self.input_ctrl.SetHint("e.g. TODO, FIXME, NOTE")
		btn_add = Button(self, label="Add", size=(60, -1))
		add_row.Add(self.input_ctrl, 1, wx.RIGHT | wx.ALIGN_CENTER_VERTICAL, 4)
		add_row.Add(btn_add, 0)
		vbox.Add(add_row, 0, wx.ALL | wx.EXPAND, 8)

		act_row = BoxSizer(wx.HORIZONTAL)
		btn_remove = Button(self, label="Remove Selected")
		btn_reset = Button(self, label="Reset Defaults")
		act_row.Add(btn_remove, 0, wx.RIGHT, 6)
		act_row.Add(btn_reset, 0)
		vbox.Add(act_row, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

		vbox.Add(self.CreateButtonSizer(wx.OK | wx.CANCEL), 0, wx.EXPAND | wx.BOTTOM | wx.RIGHT, 8)
		self.SetSizer(vbox)

		btn_add.Bind(wx.EVT_BUTTON, self._on_add)
		self.input_ctrl.Bind(wx.EVT_TEXT_ENTER, self._on_add)
		btn_remove.Bind(wx.EVT_BUTTON, self._on_remove)
		btn_reset.Bind(wx.EVT_BUTTON, self._on_reset)
		self.input_ctrl.SetFocus()

	def _on_add(self, _event):
		# Allow comma-separated entry like "TODO, FIXME" as well as single words
		raw = self.input_ctrl.GetValue()
		added = False
		for part in raw.split(","):
			kw = re.sub(r"[^A-Za-z0-9_-]", "", part).upper()
			if kw and kw not in self.keywords:
				self.keywords.append(kw)
				added = True
		if added:
			self.listbox.Set(self.keywords)
		self.input_ctrl.ChangeValue("")
		self.input_ctrl.SetFocus()

	def _on_remove(self, _event):
		sel = self.listbox.GetSelection()
		if sel != wx.NOT_FOUND and len(self.keywords) > 1:
			del self.keywords[sel]
			self.listbox.Set(self.keywords)

	def _on_reset(self, _event):
		self.keywords = list(DEFAULT_KEYWORDS)
		self.listbox.Set(self.keywords)

	def get_keywords(self):
		return self.keywords

COLOUR_SET = [
	("BUG",       "#C62828", Colour(198, 40, 40), 	"Deep crimson — urgent defect"),
	("FIXME",     "#D84315", Colour(216, 67, 21), 	"Burnt orange-red — broken logic needing repair"),
	("TODO",      "#EF6C00", Colour(239, 108, 0), 	"Rich amber-orange — pending task"),
	("HACK",      "#AD1457", Colour(173, 20, 87), 	"Deep magenta — temporary workaround"),
	("OPTIMIZE",  "#00838F", Colour(0, 131, 143), 	"Deep cyan-teal — performance/cleanup"),
	("REVIEW",    "#6A1B9A", Colour(106, 27, 154), 	"Royal purple — needs second look"),
	("NOTE",	  "#2E7D32", Colour(46, 125, 50), 	"Forest green — informational note"),
	("BOOKMARK",  "#1565C0", Colour(21, 101, 192), 	"Cobalt blue — standard anchor"),
	("SECTION",   "#0D47A1", Colour(13, 71, 161), 	"Navy blue — major file divider"),
	("REGION",    "#283593", Colour(40, 53, 147), 	"Indigo — foldable code region")
]

DEFAULT_KEYWORDS = [item[0] for item in COLOUR_SET]
DEFAULT_COLORS = {item[0]: item[1] for item in COLOUR_SET}
DECL_COLOR     = Colour(90, 105, 120)
MD_MAJOR_COLOR = Colour(45, 75, 125)   # Muted steel-navy for H1–H3
MD_MINOR_COLOR = Colour(115, 125, 140) # Soft cool-slate for H4–H6

DECL_BY_LANG = {
	LANGTYPE.BASH:       re.compile(r"^\s*(?:(function)\s+)?([A-Za-z_]\w*)\s*\(\s*\)\s*\{"),
	LANGTYPE.C:          re.compile(r"^\s*(?:typedef\s+)?(struct|enum|union)\s+([A-Za-z_]\w*)"),
	LANGTYPE.CPP:        re.compile(r"^\s*(?:template\s*<[^>]+>\s*)?(class|struct|namespace|enum(?:\s+class)?)\s+([A-Za-z_]\w*)"),
	LANGTYPE.CS:         re.compile(r"^\s*(?:public|private|protected|internal|static|abstract|sealed|partial|\s)*(class|struct|interface|enum|namespace|record)\s+([A-Za-z_]\w*)"),
	LANGTYPE.CSS:        re.compile(r"^\s*(?:@(keyframes|media|supports)\s+([^{]+?)|([.#*:[A-Za-z_-][^{;]*?))\s*(?:\{|,)\s*$"),
	LANGTYPE.HTML:       re.compile(r"^\s*<(section|article|header|footer|nav|main|aside|form|table|div|h[1-6])\b[^>]*?\b(?:id|name|class)\s*=\s*[\"']([^\"']+)[\"']", re.IGNORECASE),
	LANGTYPE.JAVA:       re.compile(r"^\s*(?:public|private|protected|static|abstract|final|\s)*(class|interface|enum|@interface)\s+([A-Za-z_]\w*)"),
	LANGTYPE.JAVASCRIPT: re.compile(r"^\s*(?:export\s+(?:default\s+)?)?(?:async\s+)?(?:(function\*?|class)\s+([A-Za-z_$][\w$]*)|(?:(?:var|let|const)\s+)?([A-Za-z_$][\w$.]*)\s*[:=]\s*(?:async\s+)?(function)\b)"),
	LANGTYPE.JS:         re.compile(r"^\s*(?:(function|class)\s+([A-Za-z_$][\w$]*)|(?:var\s+)?([A-Za-z_$][\w$.]*)\s*[:=]\s*(function)\b)"),
	LANGTYPE.LUA:        re.compile(r"^\s*(?:local\s+)?(function)\s+([A-Za-z_][\w.:]*)"),
	LANGTYPE.PHP:        re.compile(r"^\s*(?:abstract\s+|final\s+|public\s+|private\s+|protected\s+|static\s+)*(function|class|interface|trait|namespace)\s+([A-Za-z_]\w*)"),
	LANGTYPE.PYTHON:     re.compile(r"^\s*(?:async\s+)?(def|class)\s+([A-Za-z_]\w*)"),
	LANGTYPE.RUBY:       re.compile(r"^\s*(def|class|module)\s+([A-Za-z_][\w:!?=]*)"),
	LANGTYPE.SQL:        re.compile(r"^\s*CREATE\s+(?:OR\s+REPLACE\s+)?(TABLE|VIEW|PROCEDURE|FUNCTION|TRIGGER)\s+(?:IF\s+NOT\s+EXISTS\s+)?([A-Za-z0-9_.\[\]\"`]+)", re.IGNORECASE),
}

SCRIPT_OPEN_RE  = re.compile(r"<script\b(?![^>]*\bsrc\s*=)[^>]*>", re.IGNORECASE)
SCRIPT_CLOSE_RE = re.compile(r"</script\s*>", re.IGNORECASE)
STYLE_OPEN_RE   = re.compile(r"<style\b[^>]*>", re.IGNORECASE)
STYLE_CLOSE_RE  = re.compile(r"</style\s*>", re.IGNORECASE)

DECL_BY_EXT = {
	".md":       re.compile(r"^\s*(#{1,6})\s+(.+?)\s*#*\s*$"),
	".markdown": re.compile(r"^\s*(#{1,6})\s+(.+?)\s*#*\s*$"),
	".ts":       re.compile(r"^\s*(?:export\s+)?(?:abstract\s+)?(function|class|interface|type|enum|namespace)\s+([A-Za-z_$][\w$]*)"),
	".tsx": 	 re.compile(r"^\s*(?:export\s+)?(?:abstract\s+)?(function|class|interface|type|enum|namespace)\s+([A-Za-z_$][\w$]*)"),
	".ps1": 	 re.compile(r"^\s*(function|filter|class|enum)\s+([A-Za-z_-][\w-]*)", re.IGNORECASE),
	".psm1":	 re.compile(r"^\s*(function|filter|class|enum)\s+([A-Za-z_-][\w-]*)", re.IGNORECASE),
	".go": 		 re.compile(r"^\s*(func|type)\s+(?:\([^)]+\)\s*)?([A-Za-z_]\w*)"),
	".rs": 		 re.compile(r"^\s*(?:pub(?:\([^)]+\))?\s+)?(?:async\s+)?(fn|struct|enum|trait|impl|mod)\s+([A-Za-z_]\w*)"),
}

SC_FOLDLEVELBASE = 0x400
SC_FOLDLEVELHEADERFLAG = 0x2000
SC_FOLDLEVELNUMBERMASK = 0x0FFF

ICONS_B64 = {
	"search":  "iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAYAAADgdz34AAAACXBIWXMAAA7EAAAOxAGVKw4bAAABdklEQVRIx+3VoU9bURQG8F8DrgG5pAKDWermhkJUFTI3QYJpUjk/sz8BgZ2bIRlDLDPDMrmJCWACVQSbKJlZIISxZXTma9K9vL4WQjLDl9zk5dzzfee8e849l3vcAdrYQg+/snqxraBWRa7abOIVHuM79nCcvUW08ACf0MXRTbJu4Qx9dDBb4jObvX58W9OKN0M4QCO2OpbwCDMF/wb2w2lOEq/hY7Iair/AOQZZJ3hSEqQfbm1SQQf59aH4NXawijV8xm8sF7idcFeqAmzhNOdbT+Y7BZ96uuhDSU1OozEWPWzneykZrZb4beCyxL4djX+ijmIBb/L9MwHmSoTmcFViP8bTqgCj+IJveI73uIj9IdaxO4Y3qArwNZcI/uAZ3uEQb5P5OubTlkUsJqmpijzEcgp6iR94jZfprs2bFrkdYmeKC7kZ3+5Im15HoxLFi1aFbo5l9KLdalRUoRHfqUbFnQ+7/zauxz04V4UHpz1puN1jIv4CviFqfyis9vMAAAAASUVORK5CYII=",
	"sort":    "iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAYAAADgdz34AAAACXBIWXMAAA7EAAAOxAGVKw4bAAAA2ElEQVRIx+2U0Q2CQAyGvxIcwCWM2+hCStzBbZiEDXhiAZX6UpLLBcrJnW/8SZMe0P9vS6+wYyMuQA+MZj1wXfhWgI+ZpApM5FOg2rMiAmFAZWd1CFyBOrEi3drreqWSV+DrPwQkJ/s1gdHeq/lFBXTmrCXvgUQTIc4IZk2R5GZaO9MjM206/Nqq2sm8Cogl50d7OAGDkT9L7iKAI9AZeTtTrQSVxqtFUlrXWns6E4txC4jHaDne1wSeFjAAZyerJiCfrEndphpl9U4QabbeA2+KHgv+jjR8AR+ySqzd1clZAAAAAElFTkSuQmCC",
	"refresh": "iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAYAAADgdz34AAAACXBIWXMAAA7EAAAOxAGVKw4bAAABb0lEQVRIx93VPUtcQRQG4EcNsRNiI2ZBQWwi6SSkSREIWFuaysrKyj9g7Z8QLNbGKraCnY2EaBdIl7CJIkSRsBa6KGneYrneq3f9CMQDAzPnvHO+5wz/O/XVwDQwizd4Gd4BPmMTP+9qvIEmOrhCCztZrfA6wTR6VT6DE7SxgskSzGRk7WBnelF+jj1M1MBPBHtex0gj3uxhqEQ+h4US/lDunNyWrmZCrvJ8HpdYqoikHR2V3neS17J8r+IbLlLgjyW4legojWIxF4sFfYc/2McyfuMU0xWOXEXXNVpL+3XTc3zHBgbi4Sne3pDmVnRdo630eLGjLjGa8xRed8lflDzWnegCz27pqnEc4zDnrwX5l6StsrDdBg7woSTcYYzgqCAbwVhqUnRqu26RB2NkHf1d/P7wWsHUKnJVm77HGXbT/0vZn0VWu01vemivIvuR1Qyvp4dWZ1RUUe1R8ejD7p+M6wf9cO77ZX7CL0+a/gIqU3PxAoDTgQAAAABJRU5ErkJggg==",
	"prefs":   "iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAYAAADgdz34AAAACXBIWXMAAA7EAAAOxAGVKw4bAAABWElEQVRIx8WVsWoCQRCGv4PzBQQRq+CbxDSCV1j4Blpa5AXS5QFSnG8QSKpUYlIL9lqJz6FgvOYuzUSWZXZvTzZkYLjbvZn5Z2b/nYM/liTQ7gnIrL1P4DlWIlugEi3luYtZ6VECm3q6JdAdMAfaxt7YyN6soAQmhl0HeAT6PoClOJ+BV1mXHoAK+ALegIusV67gQ6UNt+rIDt4C9kqWVUAF2vtBYl5lWuNQALlQNQMWsudLaGYC9ICNo9wCuFda+iDfNJ810NXalCsZ5R5SLBT7FyB1ObSVbDIPQKbYmxRXkRLJJGkwboLsUymvSYtcLW3Zhl05GI0VBTBQgg8MJtks2ghxrjKruTg2TXMPg351ajPoEPGi7bU2jSICDF2HthKDC/Aug6xu7ixlMJ6NtVP6MnI7xt7EU8HYukNzGfmN5aQAHGP+0XZKa7YhjmkgwAfwrZzX/8sP7iL3QyTxDqcAAAAASUVORK5CYII=",
}

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "comment_bookmarks_config.json")


def b64_to_bitmap(b64_str, size=(16, 16)):
	img = Image(io.BytesIO(base64.b64decode(b64_str)))
	if size and (img.GetWidth(), img.GetHeight()) != size:
		img = img.Scale(size[0], size[1], wx.IMAGE_QUALITY_HIGH)
	return Bitmap(img)

def _hex_to_colour(hex_str, fallback=Colour(0, 0, 0)):
	try:
		s = str(hex_str).strip().lstrip("#")
		if len(s) == 6:
			return Colour(int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
	except Exception:
		pass
	return fallback

def load_config():
	needs_save = False
	data = {}
	try:
		with open(CONFIG_PATH, "r") as f:
			data = json.load(f)
	except Exception:
		needs_save = True

	if "keywords" not in data or not isinstance(data["keywords"], list):
		kws = list(DEFAULT_KEYWORDS)
		needs_save = True
	else:
		kws = [str(k).strip().upper() for k in data["keywords"] if str(k).strip()]
		if not kws:
			kws = list(DEFAULT_KEYWORDS)
			needs_save = True

	if "colors" not in data or not isinstance(data["colors"], dict):
		colors = dict(DEFAULT_COLORS)
		needs_save = True
	else:
		colors = {str(k).strip().upper(): str(v).strip() for k, v in data["colors"].items() if str(k).strip()}

	cfg = {
		"run_on_startup": bool(data.get("run_on_startup", True)),
		"show_decls": bool(data.get("show_decls", True)),
		"keywords": kws,
		"colors": colors,
	}

	if needs_save:
		_write_config_file(cfg)

	return cfg

def _write_config_file(cfg):
	try:
		with open(CONFIG_PATH, "w") as f:
			json.dump(cfg, f, indent=2)
	except Exception:
		pass

def save_config(updates):
	cfg = load_config()
	cfg.update(updates)
	_write_config_file(cfg)

def build_keyword_regexes(keywords):
	# Sort longest-first and escape so custom keywords never break regex syntax
	escaped = [re.escape(k.strip()) for k in sorted(set(keywords), key=len, reverse=True) if k.strip()]
	if not escaped:
		escaped = DEFAULT_KEYWORDS
	joined = "|".join(escaped)
	start_re = re.compile(
		r"(?:\/\/|<#|#|\/\*|--)\s*(" + joined + r"):\s*((?:[^\r\n*#]|\*(?!\/)|#(?!>))*)",
		re.IGNORECASE,
	)
	end_re = re.compile(
		r"(?:\/\/|<#|#|\/\*|--)\s*:(" + joined + r")\b",
		re.IGNORECASE,
	)
	return start_re, end_re

def get_run_on_startup():
	return load_config()["run_on_startup"]


class InsertAtCursorDialog(Dialog):
	def __init__(self, parent, title, choices, default_choice=0, input_label="Description:", default_text=""):
		super(InsertAtCursorDialog, self).__init__(parent, title=title, style=wx.DEFAULT_DIALOG_STYLE)
		sizer = BoxSizer(wx.VERTICAL)

		self.radio_box = RadioBox(
			self,
			label="Select Tag",
			choices=choices,
			majorDimension=1,
			style=wx.RA_SPECIFY_COLS,
		)
		self.radio_box.SetSelection(default_choice)
		self.checkbox = CheckBox(self, label="Insert block comment")

		sizer.Add(self.radio_box, 0, wx.EXPAND | wx.ALL, 8)
		sizer.Add(self.checkbox, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)
		sizer.Add(StaticText(self, label=input_label), 0, wx.LEFT | wx.RIGHT, 8)

		self.text_ctrl = TextCtrl(self, value=default_text, style=wx.TE_MULTILINE | wx.TE_PROCESS_ENTER)
		self.text_ctrl.SetMaxLength(255)
		self.text_ctrl.Bind(wx.EVT_TEXT_ENTER, self._on_text_enter)
		self.checkbox.Bind(wx.EVT_CHECKBOX, lambda e: self.text_ctrl.SetFocus())

		sizer.Add(self.text_ctrl, 0, wx.EXPAND | wx.ALL, 8)
		sizer.Add(self.CreateButtonSizer(wx.OK | wx.CANCEL), 0, wx.EXPAND | wx.BOTTOM | wx.RIGHT, 8)

		self.SetSizerAndFit(sizer)
		self.text_ctrl.SetFocus()

	def _on_text_enter(self, event):
		if not self.checkbox.GetValue():
			self.EndModal(wx.ID_OK)

	def get_values(self):
		return (
			self.radio_box.GetStringSelection(),
			self.checkbox.GetValue(),
			self.text_ctrl.GetValue(),
		)


class CommentBookmarksPanel(NppDockablePanel):
	PANEL_NAME = "Comments Bookmarks"
	DOCKING = "right"
	DEFAULT_SIZE = (280, 500)

	def __init__(self):
		super(CommentBookmarksPanel, self).__init__()
		self.SetDoubleBuffered(True)
		self.SetBackgroundColour(Colour(245, 245, 245))

		cfg = load_config()
		self.show_decls = cfg["show_decls"]
		self.keywords = cfg["keywords"]
		self.tag_colors = {k: _hex_to_colour(v) for k, v in cfg["colors"].items()}
		self.start_regex, self.end_regex = build_keyword_regexes(self.keywords)
		self._fold_timer = None

		self.bookmarks_list = []
		self.displayed_items = []
		self.btns = []
		self.sort_mode = "line"
		self.sort_ascending = True
		self._right_clicked_row = None
		self._popup_open = [False, False]

		self.sort_menu = self._create_sort_menu()
		self.prefs_menu = self._create_prefs_menu()
		self.context_menu = self._create_context_menu()

		vbox = BoxSizer(wx.VERTICAL)
		tbar = BoxSizer(wx.HORIZONTAL)

		self.search_input = TextCtrl(self, style=wx.TE_PROCESS_ENTER)
		self.search_input.SetHint("Search...")
		tbar.Add(self.search_input, 1, wx.RIGHT | wx.ALIGN_CENTER_VERTICAL, 4)

		btn_specs = [
			("search",  "Search",          self.on_search),
			("sort",    "Sort",            self.on_sort_menu),
			("refresh", "Refresh Entries", self.on_refresh),
			("prefs",   "Preferences",     self.on_prefs_menu),
		]
		for key, tip, handler in btn_specs:
			btn = BitmapButton(self, bitmap=b64_to_bitmap(ICONS_B64[key], (16, 16)), size=(24, 24))
			btn.SetMinSize((24, 24))
			btn.SetMaxSize((24, 24))
			set_tooltip(btn, tip)
			btn.SetCanFocus(False)
			btn.Bind(wx.EVT_BUTTON, handler)
			tbar.Add(btn, 0, wx.LEFT, 2)
			self.btns.append(btn)

		vbox.Add(tbar, 0, wx.ALL | wx.EXPAND, 6)

		self.list_ctrl = ListCtrl(self, style=wx.LC_REPORT | wx.LC_SINGLE_SEL | wx.BORDER_SIMPLE)
		self.list_ctrl.InsertColumn(0, "Line", width=62)
		self.list_ctrl.InsertColumn(1, "Description", width=146)
		self.list_ctrl.InsertColumn(2, "Tag", width=84)

		vbox.Add(self.list_ctrl, 1, wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, 6)
		self.SetSizer(vbox)

		self.search_input.Bind(wx.EVT_TEXT, self.on_search)
		self.search_input.Bind(wx.EVT_TEXT_ENTER, self.on_search)
		self.list_ctrl.Bind(wx.EVT_LIST_ITEM_ACTIVATED, self.on_item_click)
		self.list_ctrl.Bind(wx.EVT_CONTEXT_MENU, self.on_right_click_context)
		self.list_ctrl.Bind(wx.EVT_LIST_COL_CLICK, self.on_column_click)
		self.list_ctrl.Bind(wx.EVT_LEFT_UP, self.on_empty_click)
		self.Bind(wx.EVT_LEFT_UP, self.on_empty_click)
		self.Bind(wx.EVT_SIZE, self.on_resize)

		self._register_npp_listeners()

	# --- Layout & Focus ---

	def on_resize(self, event):
		self.Layout()
		self._popup_open = [False, False]
		w = self.list_ctrl.GetClientSize().width
		if w > 160:
			self.list_ctrl.SetColumnWidth(1, w - 146)
		self.list_ctrl.Refresh(eraseBackground=False)

	def on_empty_click(self, event):
		self._popup_open = [False, False]
		self.lose_focus(event)
		event.Skip()

	def lose_focus(self, event):
		if not self._popup_open[0] or not self._popup_open[1]:
			for idx in (1, 3):
				self.btns[idx].Disable()
				self.btns[idx].Enable()
		self.SetFocus()
		event.Skip()

	def _clear_selection_and_blur(self):
		sel = self.list_ctrl.GetFirstSelected()
		while sel != -1:
			self.list_ctrl.SetItemState(sel, 0, wx.LIST_STATE_SELECTED | wx.LIST_STATE_FOCUSED)
			sel = self.list_ctrl.GetNextSelected(sel)
		self._right_clicked_row = None
		self.SetFocus()

	# --- Notepad++ & Scintilla Listeners ---

	def on_panel_shown(self):
		self.refresh_bookmarks(True)

	def _register_npp_listeners(self):
		notepad.clearCallbacks(self._on_npp_event)
		notepad.callback(self._on_npp_event, [NOTIFICATION.BUFFERACTIVATED, NOTIFICATION.FILESAVED])
		editor.clearCallbacks(self._on_editor_modified)
		editor.callback(self._on_editor_modified, [SCINTILLANOTIFICATION.MODIFIED])

	def _on_npp_event(self, args):
		if self.IsShown():
			safe_call(self.refresh_bookmarks, True)

	def _on_editor_modified(self, args):
		if args.get("linesAdded", 0) != 0 and self.IsShown():
			safe_call(self._schedule_fold_update)

	def _schedule_fold_update(self):
		if self._fold_timer is not None and self._fold_timer.IsRunning():
			self._fold_timer.Restart(250)
		else:
			self._fold_timer = CallLater(250, self.apply_custom_folding)

	def on_notepad_destroy(self):
		if self._fold_timer is not None and self._fold_timer.IsRunning():
			self._fold_timer.Stop()
		notepad.clearCallbacks(self._on_npp_event)
		editor.clearCallbacks(self._on_editor_modified)

	# --- Custom Folding & Block Detection ---

	def _find_bookmark_ranges(self, total_lines):
		"""Match only complete (START, END) pairs; unpaired tags are ignored."""
		stack = []
		ranges = []
		for i in range(total_lines):
			line_text = editor.getLine(i)
			start_match = self.start_regex.search(line_text)
			end_match = self.end_regex.search(line_text)
			if start_match:
				stack.append((start_match.group(1).upper(), i))
			elif end_match and stack:
				end_tag = end_match.group(1).upper()
				for idx in range(len(stack) - 1, -1, -1):
					if stack[idx][0] == end_tag:
						_, start_line = stack[idx]
						del stack[idx:]
						if i > start_line:
							ranges.append((start_line, i))
						break
		return ranges

	def _find_style_css_ranges(self, total_lines):
		"""Detect CSS { ... } block ranges inside <style> tags so Scintilla can fold them."""
		if notepad.getLangType() != LANGTYPE.HTML:
			return []
		ranges = []
		in_style = False
		brace_stack = []

		for i in range(total_lines):
			line_text = editor.getLine(i)
			matched_style, in_style, scan_text = self._extract_embedded_block(
				line_text, STYLE_OPEN_RE, STYLE_CLOSE_RE, in_style
			)
			if not matched_style:
				brace_stack = []
				continue

			clean = re.sub(r"//.*$|/\*.*?\*/|\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'", "", scan_text)
			for ch in clean:
				if ch == "{":
					# If selector started on a preceding comma-separated line, fold from the first selector line
					header_line = i
					while header_line > 0 and editor.getLine(header_line - 1).rstrip().endswith(","):
						header_line -= 1
					brace_stack.append(header_line)
				elif ch == "}" and brace_stack:
					start_line = brace_stack.pop()
					if i > start_line:
						ranges.append((start_line, i))
		return ranges

	def _find_markdown_ranges(self, total_lines):
		"""Detect # Heading section ranges in .md files, ignoring fenced code blocks."""
		ext = os.path.splitext(notepad.getCurrentFilename())[1].lower()
		if ext not in (".md", ".markdown"):
			return []

		ranges = []
		stack = []  # list of (heading_level, start_line)
		in_fence = False
		fence_char = ""

		for i in range(total_lines):
			line = editor.getLine(i)
			stripped = line.lstrip()

			# Toggle fenced code blocks (``` or ~~~) so '# python comments' aren't treated as headings
			if stripped.startswith("```") or stripped.startswith("~~~"):
				ch = stripped[0]
				if not in_fence:
					in_fence = True
					fence_char = ch
				elif ch == fence_char:
					in_fence = False
				continue

			if in_fence:
				continue

			m = re.match(r"^\s*(#{1,6})\s+\S", line)
			if m:
				level = len(m.group(1))
				# Close any open headings of equal or deeper level at the line before this heading
				while stack and stack[-1][0] >= level:
					_, start_line = stack.pop()
					end_line = i - 1
					while end_line > start_line and not editor.getLine(end_line).strip():
						end_line -= 1
					if end_line > start_line:
						ranges.append((start_line, end_line))
				stack.append((level, i))

		# Close remaining open headings at EOF
		last_non_empty = total_lines - 1
		while last_non_empty > 0 and not editor.getLine(last_non_empty).strip():
			last_non_empty -= 1

		while stack:
			_, start_line = stack.pop()
			if last_non_empty > start_line:
				ranges.append((start_line, last_non_empty))

		return ranges

	def apply_custom_folding(self):
		if editor.getMarginWidthN(2) == 0:
			editor.setMarginWidthN(2, 14)
			editor.setProperty("fold", "1")
		total_lines = editor.getLineCount()
		ranges = (
			self._find_bookmark_ranges(total_lines)
			+ self._find_style_css_ranges(total_lines)
			+ self._find_markdown_ranges(total_lines)
		)
		if not ranges:
			return
		editor.clearDocumentStyle()
		editor.colourise(0, -1)
		depth_delta = [0] * total_lines
		headers = set()
		for start_line, end_line in ranges:
			headers.add(start_line)
			for ln in range(start_line + 1, end_line):
				depth_delta[ln] += 1
		for i in range(total_lines):
			delta = depth_delta[i]
			is_header = i in headers
			if delta == 0 and not is_header:
				continue
			raw_fold = editor.getFoldLevel(i)
			lexer_level = max(SC_FOLDLEVELBASE, raw_fold & SC_FOLDLEVELNUMBERMASK)
			lexer_flags = raw_fold & ~SC_FOLDLEVELNUMBERMASK
			new_level = (lexer_level + delta) | lexer_flags
			if is_header:
				new_level |= SC_FOLDLEVELHEADERFLAG
			editor.setFoldLevel(i, new_level)

	def _get_block_end(self, start_line):
		if editor.getFoldLevel(start_line) & SC_FOLDLEVELHEADERFLAG:
			last = editor.getLastChild(start_line, -1)
			if last > start_line:
				total_lines = editor.getLineCount()
				# Scintilla's HTML/CSS fold levels often end one line before the closing '}' or '</tag>'
				if last + 1 < total_lines:
					next_line = editor.getLine(last + 1).strip()
					if next_line.startswith("}") or next_line.startswith("</"):
						return last + 1
				return last

		total_lines = editor.getLineCount()
		depth = 0
		opened = False
		for i in range(start_line, min(total_lines, start_line + 500)):
			line = re.sub(r"//.*$|/\*.*?\*/|\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'", "", editor.getLine(i))
			for ch in line:
				if ch == "{":
					depth += 1
					opened = True
				elif ch == "}":
					depth -= 1
			if opened and depth <= 0:
				return i
			if not opened and i > start_line and line.strip().endswith(";"):
				break

		return start_line

	def fold_all_bookmarks(self, collapse=True):
		# Only recompute fold levels if a header flag is missing, so existing collapsed states stay intact
		needs_recalc = any(
			not (editor.getFoldLevel(bm["line"]) & SC_FOLDLEVELHEADERFLAG)
			for bm in self.bookmarks_list
			if bm["tag"] in ("BOOKMARK", "SECTION") and bm.get("end_line", bm["line"]) > bm["line"]
		)
		if needs_recalc:
			self.apply_custom_folding()
		action = 0 if collapse else 1  # 0 = contract, 1 = expand
		for bm in self.bookmarks_list:
			if bm["tag"] in ("BOOKMARK", "SECTION"):
				line = bm["line"]
				if editor.getFoldLevel(line) & SC_FOLDLEVELHEADERFLAG:
					editor.foldLine(line, action)

	def _toggle_row_fold(self, _mode=None):
		idx = self._right_clicked_row
		if idx is None or not (0 <= idx < len(self.displayed_items)):
			return
		line = self.displayed_items[idx]["line"]
		if not (editor.getFoldLevel(line) & SC_FOLDLEVELHEADERFLAG):
			self.apply_custom_folding()
		if editor.getFoldLevel(line) & SC_FOLDLEVELHEADERFLAG:
			action = 0 if editor.getFoldExpanded(line) else 1
			editor.foldLine(line, action)

	def _select_row_block(self, _mode=None):
		idx = self._right_clicked_row
		if idx is None or not (0 <= idx < len(self.displayed_items)):
			return
		bm = self.displayed_items[idx]
		start_line = bm["line"]
		end_line = bm.get("end_line", start_line)
		editor.ensureVisible(start_line)
		editor.ensureVisible(end_line)
		start_pos = editor.positionFromLine(start_line)
		end_pos = editor.getLineEndPosition(end_line)
		editor.setSel(start_pos, end_pos)
		editor.grabFocus()

	# --- Scanning, Sorting & Rendering ---

	def _get_decl_regex(self):
		if not self.show_decls:
			return None
		lang_regex = DECL_BY_LANG.get(notepad.getLangType())
		if lang_regex:
			return lang_regex
		ext = os.path.splitext(notepad.getCurrentFilename())[1].lower()
		return DECL_BY_EXT.get(ext)

	@staticmethod
	def _extract_embedded_block(line_text, open_re, close_re, is_open):
		open_m = open_re.search(line_text)
		close_m = close_re.search(line_text)

		if open_m and close_m and open_m.end() <= close_m.start():
			return True, False, line_text[open_m.end():close_m.start()]
		if open_m:
			return True, True, line_text[open_m.end():]
		if close_m:
			return True, False, line_text[:close_m.start()]
		if is_open:
			return True, True, line_text
		return False, False, line_text

	def refresh_bookmarks(self, force_rescan=True):
		self.search_input.ChangeValue("")
		if force_rescan or not self.bookmarks_list:
			self.bookmarks_list = []
			self.apply_custom_folding()
			decl_regex = self._get_decl_regex()
			is_html = (notepad.getLangType() == LANGTYPE.HTML)
			ext = os.path.splitext(notepad.getCurrentFilename())[1].lower()
			is_md = ext in (".md", ".markdown")
			in_fence = False
			fence_char = ""
			js_regex = DECL_BY_LANG.get(LANGTYPE.JAVASCRIPT)
			css_regex = DECL_BY_LANG.get(LANGTYPE.CSS)
			in_script = False
			in_style = False

			lines = str(editor.getText()).splitlines()
			skip_until = -1
			for i, line_text in enumerate(lines):
				scan_text = line_text
				active_regex = decl_regex

				if is_html:
					matched_script, in_script, script_slice = self._extract_embedded_block(
						line_text, SCRIPT_OPEN_RE, SCRIPT_CLOSE_RE, in_script
					)
					if matched_script:
						scan_text = script_slice
						active_regex = js_regex
					else:
						matched_style, in_style, style_slice = self._extract_embedded_block(
							line_text, STYLE_OPEN_RE, STYLE_CLOSE_RE, in_style
						)
						if matched_style:
							scan_text = style_slice
							active_regex = css_regex
				if is_md:
					stripped = line_text.lstrip()
					if stripped.startswith("```") or stripped.startswith("~~~"):
						ch = stripped[0]
						if not in_fence:
							in_fence = True
							fence_char = ch
						elif ch == fence_char:
							in_fence = False
						continue
					if in_fence:
						active_regex = None
				if i <= skip_until:
					continue

				match = self.start_regex.search(line_text)
				if match:
					tag = match.group(1).upper()
					desc = (match.group(2) or "").strip()
					end_line = self._get_block_end(i)
					self.bookmarks_list.append({
						"line": i,
						"end_line": end_line,
						"display_line": "{}-{}".format(i + 1, end_line + 1) if end_line > i else str(i + 1),
						"tag": tag,
						"desc": desc,
						"search_text": "{} line {} {}".format(tag.lower(), i + 1, desc.lower()),
					})
				elif active_regex:
					dm = active_regex.match(scan_text)
					if dm:
						if active_regex is css_regex:
							kind = (dm.group(1) or "CSS").upper()
							if dm.group(1):
								name = (dm.group(2) or "").strip()
							else:
								# Collect all comma-separated selectors up to the opening '{'
								sel_parts = []
								cur_idx = i
								while cur_idx < len(lines):
									part = re.sub(r"/\*.*?\*/", "", lines[cur_idx]).strip()
									if "{" in part:
										sel_parts.append(part.split("{", 1)[0].strip())
										skip_until = cur_idx
										break
									sel_parts.append(part.rstrip(",").strip())
									if not part.endswith(","):
										break
									cur_idx += 1
								name = ", ".join(p for p in sel_parts if p)
						elif dm.group(1) and dm.group(1).startswith("#"):
							kind = "H{}".format(len(dm.group(1)))
							name = (dm.group(2) or "").strip()
						else:
							kind = (dm.group(1) or dm.group(4) or "DEF").upper()
							name = dm.group(2) or dm.group(3) or ""
						if name:
							end_line = self._get_block_end(i)
							self.bookmarks_list.append({
								"line": i,
								"end_line": end_line,
								"display_line": "{}-{}".format(i + 1, end_line + 1) if end_line > i else str(i + 1),
								"tag": kind,
								"desc": name,
								"search_text": "{} line {} {}".format(kind.lower(), i + 1, name.lower()),
							})

		self._apply_sort()
		self.render_bookmarks(self.bookmarks_list)

	def render_bookmarks(self, items):
		self.displayed_items = items
		self.list_ctrl.Freeze()
		self.list_ctrl.DeleteAllItems()

		if not items:
			row = self.list_ctrl.InsertItem(0, "")
			self.list_ctrl.SetItem(row, 1, "No special comments found.")
			self.list_ctrl.Thaw()
			return
		for i, bm in enumerate(items):
			row = self.list_ctrl.InsertItem(i, bm["display_line"])
			self.list_ctrl.SetItem(row, 1, bm["desc"])
			self.list_ctrl.SetItem(row, 2, "[{}]".format(bm["tag"]))

			if bm["tag"] in self.tag_colors:
				color = self.tag_colors[bm["tag"]]
			elif bm["tag"] in self.keywords:
				color = Colour(0, 0, 0)
			elif bm["tag"] in ("H1", "H2", "H3"):
				color = MD_MAJOR_COLOR
			elif bm["tag"] in ("H4", "H5", "H6"):
				color = MD_MINOR_COLOR
			else:
				color = DECL_COLOR
			self.list_ctrl.SetItemTextColour(row, color)

		self.list_ctrl.Thaw()

	def _apply_sort(self):
		rev = not self.sort_ascending
		if self.sort_mode == "line":
			self.bookmarks_list.sort(key=lambda b: b["line"], reverse=rev)
		elif self.sort_mode == "tag":
			self.bookmarks_list.sort(key=lambda b: (b["tag"], b["line"]), reverse=rev)
		elif self.sort_mode == "desc":
			self.bookmarks_list.sort(key=lambda b: b["desc"].lower(), reverse=rev)

	def _set_sort(self, mode):
		self.sort_mode = mode
		self.sort_ascending = not self.sort_ascending
		self._apply_sort()
		self.on_search(None)
		self._popup_open = [False, False]

	def on_column_click(self, event):
		col_map = {0: "line", 1: "desc", 2: "tag"}
		mode = col_map.get(event.GetColumn())
		if mode:
			self._set_sort(mode)

	def on_search(self, event):
		self._popup_open = [False, False]
		query = self.search_input.GetValue().strip().lower()
		if not query:
			self.render_bookmarks(self.bookmarks_list)
			return
		words = query.split()
		self.render_bookmarks([bm for bm in self.bookmarks_list if all(w in bm["search_text"] for w in words)])

	def on_refresh(self, event):
		self._popup_open = [False, False]
		self.refresh_bookmarks(True)
		self.lose_focus(event)

	def jump_to_line(self, line_index):
		total = editor.getLineCount()
		if 0 <= line_index < total:
			editor.ensureVisible(line_index)
			editor.gotoLine(0)
			editor.gotoLine(min(total - 1, line_index + 35))
			editor.gotoLine(line_index)
			editor.grabFocus()

	def on_item_click(self, event):
		self._popup_open = [False, False]
		idx = event.GetIndex()
		if 0 <= idx < len(self.displayed_items):
			self.jump_to_line(self.displayed_items[idx]["line"])
		self.on_empty_click(event)

	# --- Menus ---

	def _create_context_menu(self):
		menu = wx.Menu()
		item_refresh = menu.Append(wx.ID_ANY, "Refresh list")
		item_fold = menu.Append(wx.ID_ANY, "Toggle Fold on Region")
		item_select = menu.Append(wx.ID_ANY, "Select Block in Editor")
		self.Bind(wx.EVT_MENU, lambda e: self.refresh_bookmarks(True), item_refresh)
		self.Bind(wx.EVT_MENU, self._toggle_row_fold, item_fold)
		self.Bind(wx.EVT_MENU, self._select_row_block, item_select)
		return menu

	def on_right_click_context(self, event):
		screen_pos = event.GetPosition()
		idx = wx.NOT_FOUND
		popup_pos = wx.DefaultPosition
		if screen_pos != wx.DefaultPosition:
			client_pos = self.list_ctrl.ScreenToClient(screen_pos)
			if not self.list_ctrl.GetClientRect().Contains(client_pos):
				self._clear_selection_and_blur()
				return
			if self.displayed_items:
				idx, _ = self.list_ctrl.HitTest(client_pos)
		elif self.displayed_items:
			idx = self.list_ctrl.GetFirstSelected()
			if idx != wx.NOT_FOUND:
				self.list_ctrl.EnsureVisible(idx)
				popup_pos = self.list_ctrl.GetItemRect(idx).GetBottomLeft()
		if idx == wx.NOT_FOUND:
			self._clear_selection_and_blur()
		else:
			self._right_clicked_row = idx
			self.list_ctrl.Select(idx)
		has_valid_row = (idx != wx.NOT_FOUND) and bool(self.displayed_items)
		for i, item in enumerate(self.context_menu.GetMenuItems()):
			if i >= 1:
				item.Enable(has_valid_row)
		self.list_ctrl.PopupMenu(self.context_menu, popup_pos)

	def _create_sort_menu(self):
		menu = Menu()
		for mode, label in [
			("line", "Sort by Line Number"),
			("tag",  "Sort by Tag (BOOKMARK / SECTION / Decl)"),
			("desc", "Sort Alphabetically"),
		]:
			item = menu.AppendRadioItem(wx.ID_ANY, label)
			item.Check(self.sort_mode == mode)
			self.Bind(wx.EVT_MENU, lambda e, m=mode: self._set_sort(m), item)
		return menu

	def on_sort_menu(self, event):
		btn = event.GetEventObject()
		if not self._popup_open[0]:
			self.lose_focus(event)
			self._popup_open = [True, False]
			btn.PopupMenu(self.sort_menu, (0, btn.GetSize().height))
		else:
			self._popup_open = [False, False]
			self.lose_focus(event)

	def _create_prefs_menu(self):
		menu = Menu()
		item_startup = menu.AppendCheckItem(wx.ID_ANY, "Run on Startup")
		item_startup.Check(get_run_on_startup())

		item_decls = menu.AppendCheckItem(wx.ID_ANY, "Show Code Declarations")
		item_decls.Check(self.show_decls)

		menu.AppendSeparator()
		actions = [
			("Force Rescan Current File",       lambda e: self.refresh_bookmarks(True)),
			("Insert Bookmark at Cursor",       lambda e: insert_bookmark_at_cursor(self)),
			("Manage Keywords...",              self._on_manage_keywords),
		]
		for label, handler in actions:
			self.Bind(wx.EVT_MENU, handler, menu.Append(wx.ID_ANY, label))

		menu.AppendSeparator()
		self.Bind(wx.EVT_MENU, lambda e: self.fold_all_bookmarks(True),  menu.Append(wx.ID_ANY, "Fold All Bookmark Regions"))
		self.Bind(wx.EVT_MENU, lambda e: self.fold_all_bookmarks(False), menu.Append(wx.ID_ANY, "Unfold All Bookmark Regions"))
		self.Bind(wx.EVT_MENU, lambda e: save_config({"run_on_startup": e.IsChecked()}), item_startup)
		self.Bind(wx.EVT_MENU, self._toggle_show_decls, item_decls)
		return menu

	def _toggle_show_decls(self, event):
		self.show_decls = event.IsChecked()
		save_config({"show_decls": self.show_decls})
		self.refresh_bookmarks(True)

	def on_prefs_menu(self, event):
		btn = event.GetEventObject()
		if not self._popup_open[1]:
			self._popup_open = [False, True]
			self.lose_focus(event)
			btn.PopupMenu(self.prefs_menu, (0, btn.GetSize().height))
		else:
			self._popup_open = [False, False]
			self.lose_focus(event)

	def _on_manage_keywords(self, _event=None):
		dlg = ManageKeywordsDialog(self, self.keywords)
		if dlg.ShowModal() == wx.ID_OK:
			self.keywords = dlg.get_keywords()
			self.start_regex, self.end_regex = build_keyword_regexes(self.keywords)
			save_config({"keywords": self.keywords})
			self.refresh_bookmarks(True)
		dlg.Destroy()


def show_sidebar(delay_sec=0.0):
	CommentBookmarksPanel.show_or_focus(delay_sec=delay_sec)


def insert_bookmark_at_cursor(parent=None):
	dlg = InsertAtCursorDialog(parent, "Bookmark Options", load_config()["keywords"])
	if dlg.ShowModal() == wx.ID_OK:
		label, block, text = dlg.get_values()
		clean_text = text.strip()
		raw_text = "{}: {}".format(label, clean_text) if clean_text else "{}: ".format(label)

		start_pos = editor.getSelectionStart()
		editor.replaceSel(raw_text)
		end_pos = start_pos + len(raw_text.encode("utf-8"))
		editor.setSel(start_pos, end_pos)

		if block:
			notepad.menuCommand(MENUCOMMAND.EDIT_STREAM_COMMENT)
		else:
			notepad.menuCommand(MENUCOMMAND.EDIT_BLOCK_COMMENT_SET)

		line_end = editor.getLineEndPosition(editor.lineFromPosition(editor.getCurrentPos()))
		editor.setSel(line_end, line_end)
		editor.grabFocus()
	dlg.Destroy()


if __name__ == "__main__":
#	from lib.icon_registry import ensure_script_icon
#	ensure_script_icon(__file__, ICON_DATA_URI, add_to_toolbar=True)
	show_sidebar(delay_sec=0.0)
