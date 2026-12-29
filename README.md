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

1. Copy the plugin files into your Notepad++ `PythonScript\scripts\` directory:  
    
    ![Ascii. plugins\Config\PythonScript\scripts\, startup.py, lib\, init, .py.](data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZGFyayAiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyIgdmlld0JveD0iMCAwIDMzMiAyNzAiIHdpZHRoPSIzMzIiIGhlaWdodD0iMjcwIiBpZD0ibTU2NzlhNF9fcm9vdCIgZGF0YS1kaWFncmFtLXR5cGU9ImFzY2lpIj48c3R5bGU+Lm1lcmNhdCB0ZXh0e2ZvbnQtZmFtaWx5OidHb29nbGUgU2FucycsUm9ib3RvLEFyaWFsLHNhbnMtc2VyaWY7ZmlsbDp2YXIoLS1tLXRleHQpO2RvbWluYW50LWJhc2VsaW5lOmNlbnRyYWx9Lm1lcmNhdCAubS1lZGdlIC5tLXBhdGh7ZmlsbDpub25lO3N0cm9rZTp2YXIoLS1tLWxpbmUpO3N0cm9rZS13aWR0aDoxLjVweH0ubWVyY2F0IC5tLW5vdGUgLm0tbGFiZWx7ZmlsbDp2YXIoLS1tLW5vdGUtdGV4dCl9Lm1lcmNhdCAudC1sYWJlbHtmb250LXNpemU6MTNweDtmb250LXdlaWdodDo1MDB9I201Njc5YTRfX3Jvb3R7LS1tLXRleHQ6IzAwMDAwMDstLW0tbGluZTojMDAwMDAwOy0tbS1ub3RlLXRleHQ6IzAwMDAwMH0jbTU2NzlhNF9fcm9vdC5kYXJrey0tbS10ZXh0OiMwMDAwMDA7LS1tLWxpbmU6IzAwMDAwMDstLW0tbm90ZS10ZXh0OiMwMDAwMDB9I201Njc5YTRfX3Jvb3QgLmJ1cy1saW5le2ZpbGw6bm9uZTtzdHJva2U6dmFyKC0tbS1saW5lKTtzdHJva2Utd2lkdGg6MS41cHg7c3Ryb2tlLWxpbmVjYXA6cm91bmQ7c3Ryb2tlLWxpbmVqb2luOnJvdW5kfSNtNTY3OWE0X19yb290IC5hbm5vdGF0aW9uLXRleHR7ZmlsbDp2YXIoLS1tLXRleHQpO2ZvbnQtc2l6ZToxM3B4O2ZvbnQtd2VpZ2h0OjUwMDt3aGl0ZS1zcGFjZTpwcmV9I201Njc5YTRfX3Jvb3QgdGV4dHtmb250LWZhbWlseTpHb29nbGUgU2FucyBNb25vLCBSb2JvdG8gTW9ubywgbW9ub3NwYWNlfTwvc3R5bGU+PGcgY2xhc3M9Im1lcmNhdCBtZXJjYXQtYXNjaWkiPjxnIGNsYXNzPSJtLWVkZ2UiIGlkPSJtNTY3OWE0X19lZGdlX19wdF9fYTFfXzAiIGRhdGEtcm9sZT0iY29ubmVjdG9yIj48bGluZSB4MT0iMTkuMjUiIHkxPSI0NyIgeDI9IjM2LjI1IiB5Mj0iNDciIGNsYXNzPSJtLXBhdGggYnVzLWxpbmUiLz48L2c+PGcgY2xhc3M9Im0tZWRnZSIgaWQ9Im01Njc5YTRfX2VkZ2VfX3B0X19hMl9fMCIgZGF0YS1yb2xlPSJjb25uZWN0b3IiPjxsaW5lIHgxPSIxOS4yNSIgeTE9IjY5IiB4Mj0iMzYuMjUiIHkyPSI2OSIgY2xhc3M9Im0tcGF0aCBidXMtbGluZSIvPjwvZz48ZyBjbGFzcz0ibS1lZGdlIiBpZD0ibTU2NzlhNF9fZWRnZV9fcHRfX3B0X18wIiBkYXRhLXJvbGU9ImNvbm5lY3RvciI+PGxpbmUgeDE9IjUzLjI1IiB5MT0iOTEiIHgyPSI3MC4yNSIgeTI9IjkxIiBjbGFzcz0ibS1wYXRoIGJ1cy1saW5lIi8+PC9nPjxnIGNsYXNzPSJtLWVkZ2UiIGlkPSJtNTY3OWE0X19lZGdlX19hM19fcHRfXzAiIGRhdGEtcm9sZT0iY29ubmVjdG9yIj48bGluZSB4MT0iODcuMjUiIHkxPSI5MSIgeDI9Ijk1Ljc1IiB5Mj0iOTEiIGNsYXNzPSJtLXBhdGggYnVzLWxpbmUiLz48L2c+PGcgY2xhc3M9Im0tZWRnZSIgaWQ9Im01Njc5YTRfX2VkZ2VfX2EzX19hNF9fMCIgZGF0YS1yb2xlPSJjb25uZWN0b3IiPjxsaW5lIHgxPSIxMzguMjUiIHkxPSI5MSIgeDI9IjE0Ni43NSIgeTI9IjkxIiBjbGFzcz0ibS1wYXRoIGJ1cy1saW5lIi8+PC9nPjxnIGNsYXNzPSJtLWVkZ2UiIGlkPSJtNTY3OWE0X19lZGdlX19wdF9fYTVfXzAiIGRhdGEtcm9sZT0iY29ubmVjdG9yIj48bGluZSB4MT0iNTMuMjUiIHkxPSIxMTMiIHgyPSI3MC4yNSIgeTI9IjExMyIgY2xhc3M9Im0tcGF0aCBidXMtbGluZSIvPjwvZz48ZyBjbGFzcz0ibS1lZGdlIiBpZD0ibTU2NzlhNF9fZWRnZV9fcHRfX2E2X18wIiBkYXRhLXJvbGU9ImNvbm5lY3RvciI+PGxpbmUgeDE9IjUzLjI1IiB5MT0iMTM1IiB4Mj0iNzAuMjUiIHkyPSIxMzUiIGNsYXNzPSJtLXBhdGggYnVzLWxpbmUiLz48L2c+PGcgY2xhc3M9Im0tZWRnZSIgaWQ9Im01Njc5YTRfX2VkZ2VfX3B0X19hN19fMCIgZGF0YS1yb2xlPSJjb25uZWN0b3IiPjxsaW5lIHgxPSI1My4yNSIgeTE9IjE1NyIgeDI9IjcwLjI1IiB5Mj0iMTU3IiBjbGFzcz0ibS1wYXRoIGJ1cy1saW5lIi8+PC9nPjxnIGNsYXNzPSJtLWVkZ2UiIGlkPSJtNTY3OWE0X19lZGdlX19wdF9fYThfXzAiIGRhdGEtcm9sZT0iY29ubmVjdG9yIj48bGluZSB4MT0iMTkuMjUiIHkxPSIxNzkiIHgyPSIzNi4yNSIgeTI9IjE3OSIgY2xhc3M9Im0tcGF0aCBidXMtbGluZSIvPjwvZz48ZyBjbGFzcz0ibS1lZGdlIiBpZD0ibTU2NzlhNF9fZWRnZV9fcHRfX2E5X18wIiBkYXRhLXJvbGU9ImNvbm5lY3RvciI+PGxpbmUgeDE9IjUzLjI1IiB5MT0iMjAxIiB4Mj0iNzAuMjUiIHkyPSIyMDEiIGNsYXNzPSJtLXBhdGggYnVzLWxpbmUiLz48L2c+PGcgY2xhc3M9Im0tZWRnZSIgaWQ9Im01Njc5YTRfX2VkZ2VfX2E5X19hMTBfXzAiIGRhdGEtcm9sZT0iY29ubmVjdG9yIj48bGluZSB4MT0iMTM4LjI1IiB5MT0iMjAxIiB4Mj0iMTQ2Ljc1IiB5Mj0iMjAxIiBjbGFzcz0ibS1wYXRoIGJ1cy1saW5lIi8+PC9nPjxnIGNsYXNzPSJtLWVkZ2UiIGlkPSJtNTY3OWE0X19lZGdlX19wdF9fYTExX18wIiBkYXRhLXJvbGU9ImNvbm5lY3RvciI+PGxpbmUgeDE9IjUzLjI1IiB5MT0iMjIzIiB4Mj0iNzAuMjUiIHkyPSIyMjMiIGNsYXNzPSJtLXBhdGggYnVzLWxpbmUiLz48L2c+PGcgY2xhc3M9Im0tZWRnZSIgaWQ9Im01Njc5YTRfX2VkZ2VfX3B0X19hMTJfXzAiIGRhdGEtcm9sZT0iY29ubmVjdG9yIj48bGluZSB4MT0iNTMuMjUiIHkxPSIyNDUiIHgyPSI3MC4yNSIgeTI9IjI0NSIgY2xhc3M9Im0tcGF0aCBidXMtbGluZSIvPjwvZz48ZyBjbGFzcz0ibS1lZGdlIiBpZD0ibTU2NzlhNF9fZWRnZV9fcHRfX3B0X18xIiBkYXRhLXJvbGU9ImNvbm5lY3RvciI+PGxpbmUgeDE9IjE5LjI1IiB5MT0iNDciIHgyPSIxOS4yNSIgeTI9IjE3OSIgY2xhc3M9Im0tcGF0aCBidXMtbGluZSIvPjwvZz48ZyBjbGFzcz0ibS1lZGdlIiBpZD0ibTU2NzlhNF9fZWRnZV9fcHRfX3B0X18yIiBkYXRhLXJvbGU9ImNvbm5lY3RvciI+PGxpbmUgeDE9IjUzLjI1IiB5MT0iOTEiIHgyPSI1My4yNSIgeTI9IjE1NyIgY2xhc3M9Im0tcGF0aCBidXMtbGluZSIvPjwvZz48ZyBjbGFzcz0ibS1lZGdlIiBpZD0ibTU2NzlhNF9fZWRnZV9fcHRfX3B0X18zIiBkYXRhLXJvbGU9ImNvbm5lY3RvciI+PGxpbmUgeDE9IjUzLjI1IiB5MT0iMjAxIiB4Mj0iNTMuMjUiIHkyPSIyNDUiIGNsYXNzPSJtLXBhdGggYnVzLWxpbmUiLz48L2c+PGcgY2xhc3M9Im0tbm9kZSBtLW5vdGUiIGlkPSJtNTY3OWE0X19ub3RlX19hMCIgZGF0YS1yb2xlPSJhbm5vdGF0aW9uIj48dGV4dCB4PSIxNSIgeT0iMjUiIGNsYXNzPSJtLWxhYmVsIHQtbGFiZWwgYW5ub3RhdGlvbi10ZXh0IiB0ZXh0LWFuY2hvcj0ic3RhcnQiPnBsdWdpbnNcQ29uZmlnXFB5dGhvblNjcmlwdFxzY3JpcHRzXDwvdGV4dD48L2c+PGcgY2xhc3M9Im0tbm9kZSBtLW5vdGUiIGlkPSJtNTY3OWE0X19ub3RlX19hMSIgZGF0YS1yb2xlPSJhbm5vdGF0aW9uIj48dGV4dCB4PSI0OSIgeT0iNDciIGNsYXNzPSJtLWxhYmVsIHQtbGFiZWwgYW5ub3RhdGlvbi10ZXh0IiB0ZXh0LWFuY2hvcj0ic3RhcnQiPnN0YXJ0dXAucHk8L3RleHQ+PC9nPjxnIGNsYXNzPSJtLW5vZGUgbS1ub3RlIiBpZD0ibTU2NzlhNF9fbm90ZV9fYTIiIGRhdGEtcm9sZT0iYW5ub3RhdGlvbiI+PHRleHQgeD0iNDkiIHk9IjY5IiBjbGFzcz0ibS1sYWJlbCB0LWxhYmVsIGFubm90YXRpb24tdGV4dCIgdGV4dC1hbmNob3I9InN0YXJ0Ij5saWJcPC90ZXh0PjwvZz48ZyBjbGFzcz0ibS1ub2RlIG0tbm90ZSIgaWQ9Im01Njc5YTRfX25vdGVfX2EzIiBkYXRhLXJvbGU9ImFubm90YXRpb24iPjx0ZXh0IHg9IjEwMCIgeT0iOTEiIGNsYXNzPSJtLWxhYmVsIHQtbGFiZWwgYW5ub3RhdGlvbi10ZXh0IiB0ZXh0LWFuY2hvcj0ic3RhcnQiPmluaXQ8L3RleHQ+PC9nPjxnIGNsYXNzPSJtLW5vZGUgbS1ub3RlIiBpZD0ibTU2NzlhNF9fbm90ZV9fYTQiIGRhdGEtcm9sZT0iYW5ub3RhdGlvbiI+PHRleHQgeD0iMTUxIiB5PSI5MSIgY2xhc3M9Im0tbGFiZWwgdC1sYWJlbCBhbm5vdGF0aW9uLXRleHQiIHRleHQtYW5jaG9yPSJzdGFydCI+LnB5PC90ZXh0PjwvZz48ZyBjbGFzcz0ibS1ub2RlIG0tbm90ZSIgaWQ9Im01Njc5YTRfX25vdGVfX2E1IiBkYXRhLXJvbGU9ImFubm90YXRpb24iPjx0ZXh0IHg9IjgzIiB5PSIxMTMiIGNsYXNzPSJtLWxhYmVsIHQtbGFiZWwgYW5ub3RhdGlvbi10ZXh0IiB0ZXh0LWFuY2hvcj0ic3RhcnQiPmhlbHBlcnMucHk8L3RleHQ+PC9nPjxnIGNsYXNzPSJtLW5vZGUgbS1ub3RlIiBpZD0ibTU2NzlhNF9fbm90ZV9fYTYiIGRhdGEtcm9sZT0iYW5ub3RhdGlvbiI+PHRleHQgeD0iODMiIHk9IjEzNSIgY2xhc3M9Im0tbGFiZWwgdC1sYWJlbCBhbm5vdGF0aW9uLXRleHQiIHRleHQtYW5jaG9yPSJzdGFydCI+bnBwX2RvY2sucHk8L3RleHQ+PC9nPjxnIGNsYXNzPSJtLW5vZGUgbS1ub3RlIiBpZD0ibTU2NzlhNF9fbm90ZV9fYTciIGRhdGEtcm9sZT0iYW5ub3RhdGlvbiI+PHRleHQgeD0iODMiIHk9IjE1NyIgY2xhc3M9Im0tbGFiZWwgdC1sYWJlbCBhbm5vdGF0aW9uLXRleHQiIHRleHQtYW5jaG9yPSJzdGFydCI+bnBwX3d4LnB5PC90ZXh0PjwvZz48ZyBjbGFzcz0ibS1ub2RlIG0tbm90ZSIgaWQ9Im01Njc5YTRfX25vdGVfX2E4IiBkYXRhLXJvbGU9ImFubm90YXRpb24iPjx0ZXh0IHg9IjQ5IiB5PSIxNzkiIGNsYXNzPSJtLWxhYmVsIHQtbGFiZWwgYW5ub3RhdGlvbi10ZXh0IiB0ZXh0LWFuY2hvcj0ic3RhcnQiPmNvbW1lbnRfYm9va21hcmtzXDwvdGV4dD48L2c+PGcgY2xhc3M9Im0tbm9kZSBtLW5vdGUiIGlkPSJtNTY3OWE0X19ub3RlX19hOSIgZGF0YS1yb2xlPSJhbm5vdGF0aW9uIj48dGV4dCB4PSI4MyIgeT0iMjAxIiBjbGFzcz0ibS1sYWJlbCB0LWxhYmVsIGFubm90YXRpb24tdGV4dCIgdGV4dC1hbmNob3I9InN0YXJ0Ij5fX2luaXQ8L3RleHQ+PC9nPjxnIGNsYXNzPSJtLW5vZGUgbS1ub3RlIiBpZD0ibTU2NzlhNF9fbm90ZV9fYTEwIiBkYXRhLXJvbGU9ImFubm90YXRpb24iPjx0ZXh0IHg9IjE1MSIgeT0iMjAxIiBjbGFzcz0ibS1sYWJlbCB0LWxhYmVsIGFubm90YXRpb24tdGV4dCIgdGV4dC1hbmNob3I9InN0YXJ0Ij4ucHk8L3RleHQ+PC9nPjxnIGNsYXNzPSJtLW5vZGUgbS1ub3RlIiBpZD0ibTU2NzlhNF9fbm90ZV9fYTExIiBkYXRhLXJvbGU9ImFubm90YXRpb24iPjx0ZXh0IHg9IjgzIiB5PSIyMjMiIGNsYXNzPSJtLWxhYmVsIHQtbGFiZWwgYW5ub3RhdGlvbi10ZXh0IiB0ZXh0LWFuY2hvcj0ic3RhcnQiPkNvbW1lbnRCb29rbWFya3MucHk8L3RleHQ+PC9nPjxnIGNsYXNzPSJtLW5vZGUgbS1ub3RlIiBpZD0ibTU2NzlhNF9fbm90ZV9fYTEyIiBkYXRhLXJvbGU9ImFubm90YXRpb24iPjx0ZXh0IHg9IjgzIiB5PSIyNDUiIGNsYXNzPSJtLWxhYmVsIHQtbGFiZWwgYW5ub3RhdGlvbi10ZXh0IiB0ZXh0LWFuY2hvcj0ic3RhcnQiPmNvbW1lbnRfYm9va21hcmtzX2NvbmZpZy5qc29uPC90ZXh0PjwvZz48L2c+PC9zdmc+)
    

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

## License

MIT License
