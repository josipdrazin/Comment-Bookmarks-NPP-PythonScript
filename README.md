# Comment Bookmarks for Notepad++

A native dockable sidebar panel for **Notepad++** (built with **PythonScript** and **wxPython**) that indexes custom comment tags (`TODO`, `FIXME`, `BOOKMARK`, `SECTION`, etc.) alongside code declarations (`class`, `def`, `function`, `struct`, etc.), adds **custom foldable comment regions**, and provides instant search, sorting, and block selection.

![Comment Bookmarks Panel](preview_panel.png)
![Foldable Comment](preview_fold_comment.png)

---

## Features

* **Semantic Comment Indexing & Color-Coding:** Automatically scans and color-codes tags across multiple comment styles (`#`, `//`, `--`, `/* ... */`, `<# ... #>`):
  * `BUG`, `FIXME`, `TODO`, `HACK`, `OPTIMIZE`, `REVIEW`, `NOTE`, `BOOKMARK`, `SECTION`, `REGION`
* **Custom Foldable Comment Regions:** Wrap any block of code or notes in paired start/end tags to create collapsible Scintilla fold regions—even in plain text files or nested inside functions/classes:

    ```python
    # REGION: Helper Utilities
    def do_something():
        pass
    # :REGION
    ```

* **Code Declaration Outlining:** Displays line ranges (e.g., `81-93`) for `class`, `def`, `function`, `struct`, `interface`, `enum`, `namespace`, and more across Python, JavaScript/TypeScript, PowerShell, C/C++, C#, Java, PHP, SQL, Lua, Ruby, Go, Rust, and Bash.
* **Fast Search & Multi-Column Sorting:** Filter entries in real time with space-separated keywords, or sort by line number, tag type, or description.
* **Context Menu & Preferences Actions:**
  * Toggle fold on individual regions or **Fold All / Unfold All Bookmark Regions**
  * **Select Block in Editor** (selects the entire function, class, or foldable comment region)
  * **Insert Bookmark at Cursor** (single-line or block comment)
  * **Manage Keywords...** UI to add, remove, or reset tracked tags
  * **Copy All Bookmarks to Clipboard**
* **Persistent JSON Configuration:** Stores startup preference, declaration visibility, active keywords, and custom hex colors in `comment_bookmarks_config.json`.

---

## Requirements

* **Notepad++** (x64)
* **PythonScript** plugin (installed via Notepad++ *Plugins Admin*)
* **wxPython** (installed in PythonScript's Python environment)  
  For PythonScript with python 3.x bundled:
    ```cmd
    pip install --target "C:\path\to\Notepad++\plugins\PythonScript\lib\site-packages" --only-binary=:all: --platform win_amd64 wxPython
    ```  
  For PythonScript with python 2.7 bundled:
    ```cmd
    pip install --target "C:\path\to\Notepad++\plugins\PythonScript\lib\site-packages" --only-binary=:all: --platform win_amd64 --python-version 27 --abi cp27m "wxPython<4.1"
    ```

---

## Installation

### Download
1. Download **`CommentBookmarks.py`** (or the source `.zip`) from the [Releases](../../releases) page.
2. Copy `CommentBookmarks.py` into your Notepad++ PythonScript user scripts folder (typically `%APPDATA%\Notepad++\plugins\config\PythonScript\scripts\`).
3. Run it via **Plugins → Python Script → Scripts → CommentBookmarks**.


1. Copy the plugin files into your Notepad++ `PythonScript\scripts\` directory:  
    
    
    ```text
    plugins\Config\PythonScript\scripts\
    ├── startup.py
    ├── lib\
    │   ├── __init__.py
    │   ├── helpers.py
    │   ├── npp_dock.py
    │   └── npp_wx.py
    └── comments_bookmarks\
        ├── __init__.py
        ├── CommentsBookmarks.py
        └── comments_bookmarks_config.json
    ```    

2. *(Optional)* To launch the panel automatically when Notepad++ starts:
   * Go to **Plugins > Python Script > Configuration...** and set **Initialisation** to **ATSTARTUP**.
   * Add the following to `scripts\startup.py`:

     ```python
     from Npp import notepad, NOTIFICATION
     import comment_bookmarks

     def _on_npp_ready(args):
         notepad.clearCallbacks(_on_npp_ready)
         if comment_bookmarks.get_run_on_startup():
             comment_bookmarks.show_sidebar(delay_sec=0.1)

     notepad.callback(_on_npp_ready, [NOTIFICATION.READY])
     ```

3. Restart Notepad++, or launch manually via **Plugins > Python Script > Scripts > comment_bookmarks > `CommentBookmarks`**.

---

## Usage

### Foldable Comment Regions

Start a region with `<COMMENT_PREFIX> <TAG>: <Title>` and close it with `<COMMENT_PREFIX> :<TAG>`:

| Language | Opening Tag | Closing Tag |
| :--- | :--- | :--- |
| **Python / PowerShell / Bash** | `# BOOKMARK: My Section` | `# :BOOKMARK` |
| **JavaScript / C# / C++ / Java** | `// REGION: API Handlers` | `// :REGION` |
| **SQL / Lua** | `-- SECTION: Queries` | `-- :SECTION` |

*(Unpaired tags without a closing `:<TAG>` still appear in the sidebar list without affecting existing code folding. Note: you can use any kind of `<TAG>` in any text document.)*
### Customization (`comment_bookmarks_config.json`)

You can edit keywords via **Preferences > Manage Keywords...** in the panel toolbar, or customize tag hex colors directly in `comment_bookmarks_config.json`:

```json
{
  "run_on_startup": true,
  "show_decls": true,
  "keywords": ["BUG", "FIXME", "TODO", "HACK", "OPTIMIZE", "REVIEW", "NOTE", "BOOKMARK", "SECTION", "REGION"],
  "colors": {
    "BUG": "#C62828",
    "FIXME": "#D84315",
    "TODO": "#EF6C00",
    "HACK": "#AD1457",
    "OPTIMIZE": "#00838F",
    "REVIEW": "#6A1B9A",
    "NOTE": "#2E7D32",
    "BOOKMARK": "#1565C0",
    "SECTION": "#0D47A1",
    "REGION": "#283593"
  }
}
```
---
## Support This Project

[![Donate via Revolut](https://shields.io)](https://revolut.me)

If **Comments Bookmarks** helps you navigate your code faster in Notepad++ and you'd like to support further development, you can **[support the project via Revolut](https://revolut.me)** (supports cards, Apple Pay, Google Pay, and Revolut transfers).

Other ways to help:
- ⭐ **Star the repository** so more Notepad++ users can discover it
- 🐛 **Report bugs or suggest features** by opening an issue
---

## License

MIT License
