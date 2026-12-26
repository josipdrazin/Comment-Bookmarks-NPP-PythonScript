# -*- coding: utf-8 -*-
import base64
import fnmatch
import mimetypes
import os
import re
import sys

try:
    from Npp import notepad, editor, NOTIFICATION, SCINTILLANOTIFICATION
    HAS_NPP = True
except ImportError:
    HAS_NPP = False

    class _DummyNotifier(object):
        def __getattr__(self, name):
            return 0

    class _DummyNotepad(object):
        def getCurrentFilename(self): return u""
        def getPluginConfigDir(self): return os.path.expanduser("~")
        def callback(self, *a, **kw): pass
        def clearCallbacks(self, *a, **kw): pass
        def messageBox(self, msg, title="Info", flags=0): pass
        def open(self, path): os.startfile(path)

    class _DummyEditor(object):
        def getText(self): return u""
        def getLength(self): return 0
        def getModify(self): return False
        def getSelectionStart(self): return 0
        def replaceSel(self, s): pass
        def setSel(self, s, e): pass
        def grabFocus(self): pass
        def callback(self, *a, **kw): pass
        def clearCallbacks(self, *a, **kw): pass

    notepad = _DummyNotepad()
    editor = _DummyEditor()
    NOTIFICATION = _DummyNotifier()
    SCINTILLANOTIFICATION = _DummyNotifier()


PY3 = sys.version_info[0] >= 3
text_type = str if PY3 else unicode


def to_str(val):
    if val is None:
        return ""
    if not PY3 and isinstance(val, unicode):
        return val.encode("utf-8", "replace")
    if isinstance(val, str):
        return val
    return str(val)


def to_unicode(val):
    if val is None:
        return u""
    if isinstance(val, text_type):
        return val
    if isinstance(val, bytes):
        return val.decode("utf-8", "replace")
    return text_type(val)


def grep(pattern, text, ignore_case=False, line_numbers=True):
    flags = re.IGNORECASE if ignore_case else 0
    rx = re.compile(fnmatch.translate(pattern), flags)
    lines = text.splitlines() if isinstance(text, (str, text_type)) else text

    results = []
    for line_num, line in enumerate(lines, start=1):
        clean_line = line.rstrip("\r\n")
        if rx.search(clean_line):
            results.append("{}:{}".format(line_num, clean_line) if line_numbers else clean_line)

    return "\n".join(results)


def write_at_cursor(string):
    if editor is None:
        return
    start_pos = editor.getSelectionStart()
    editor.replaceSel(string)
    end_pos = start_pos + len(string)
    editor.setSel(end_pos, end_pos)
    editor.grabFocus()


def encode_image(img_path):
    with open(img_path, "rb") as f:
        mime = mimetypes.guess_type(os.path.basename(img_path))[0] or "image/png"
        b64 = base64.b64encode(f.read()).decode("ascii")
    return "data:{};base64,{}".format(mime, b64)

def resolve_docs_dir(local_fallback=None):
    """Resolve offline docs directory: env var -> local editor docs -> %USERPROFILE%/docs."""
    candidates = []

    env_dir = os.environ.get("EDGE_DOCK_DOCS", "").strip()
    if env_dir:
        candidates.append(os.path.expandvars(os.path.expanduser(env_dir)))

    if local_fallback:
        candidates.append(local_fallback)

    user_docs = os.path.join(os.path.expanduser("~"), "docs")
    candidates.append(user_docs)

    for path in candidates:
        if path and os.path.isdir(path):
            return path

    return local_fallback or user_docs
