"""English descriptions of the public API. Used by gen_api.py.

Each entry: ``"pyzed.name": {"desc": ..., "params": {...}, "example": ..., "extra": ...}``.
Parameters missing from ``params`` are looked up in ``COMMON``.
"""

COMMON = {
    "content": "Content: a `Widget`, a string or a number (converted to text).",
    "children": "List of children. Nested lists are flattened and `None` and `False` are ignored, so you can write `cond and widget`.",
    "width": 'Width: pixels, `"fill"`, `"shrink"` or `"fill:N"` (proportion).',
    "height": 'Height: pixels, `"fill"`, `"shrink"` or `"fill:N"` (proportion).',
    "max_width": "Maximum width in pixels.",
    "max_height": "Maximum height in pixels.",
    "padding": "Inner padding: `8`, `(vertical, horizontal)` or `(top, right, bottom, left)`.",
    "spacing": "Space between children, in pixels.",
    "align": 'Alignment of the children on the cross axis: `"start"`, `"center"` or `"end"`.',
    "align_x": 'Horizontal alignment: `"start"`/`"left"`, `"center"`, `"end"`/`"right"`.',
    "align_y": 'Vertical alignment: `"start"`/`"top"`, `"center"`, `"end"`/`"bottom"`.',
    "clip": "Clips content that overflows the bounds.",
    "bg": 'Background color (`"#rrggbb[aa]"`, `(r, g, b[, a])` or `"transparent"`).',
    "color": "Text or icon color.",
    "border_color": "Border color.",
    "border_width": "Border width in pixels.",
    "radius": "Corner radius: a number or `(top_left, top_right, bottom_right, bottom_left)`.",
    "shadow": "Shadow: `(color, (dx, dy), blur)`.",
    "hover_bg": "Background on hover.",
    "hover_color": "Text color on hover.",
    "hover_border_color": "Border color on hover.",
    "pressed_bg": "Background while pressed.",
    "disabled_color": "Text color when disabled.",
    "on_press": "Message or callable sent on press. `None` disables the control.",
    "theme": "Theme to use instead of the current one (`pyzed.theme.current()`).",
    "id": "Stable identifier used to focus or scroll it with a `Command`.",
    "icon": "Name of a Lucide icon (`pyzed icons` lists them).",
    "icon_color": "Icon color: a theme token or a hex color.",
    "keys": 'Shortcut shown at the end, written as a string: `"ctrl-s"`, `"cmd-k cmd-s"`.',
    "selected": "Marks it as selected.",
    "disabled": "Disables it (ignores clicks).",
    "size": "Size.",
    "label": "Label text.",
    "title": "Title.",
    "on_dismiss": "Message or callable sent on close.",
    "actions": "Extra widgets (usually buttons) shown as actions.",
    "start": "Widgets at the start (left).",
    "end": "Widgets at the end (right).",
    "accent": "Accent color (active part).",
    "knob_color": "Knob color.",
    "check_color": "Check mark color.",
    "text_size": "Label text size.",
    "on_toggle": "Callable that receives the new `bool` (or a message to send).",
    "on_change": "Callable that receives the new value.",
    "on_select": "Callable that receives the chosen item.",
    "on_input": "Callable that receives the new text on every keystroke.",
    "on_submit": "Message or callable sent when Enter is pressed.",
    "placeholder": "Hint text shown when empty.",
    "on_close": "Message or callable sent when the X is pressed.",
    "checked": "Current state.",
    "value": "Current value.",
    "variant": "Visual variant.",
    "tint": 'Semantic color: `"accent"`, `"error"`, `"warning"`, `"success"`, `"info"` or a token.',
    "app": "An `App` instance (or the class, which is instantiated with no arguments).",
    "path": "File path.",
    "mono": "Uses the monospace font (IBM Plex Mono).",
    "indent": "Left indentation, in pixels.",
    "item_height": "Height of each row.",
    "message": "Any Python value, or a callable.",
}

_SIZES = '`"xs"`, `"sm"`, `"md"` or `"lg"`.'

PAGES = [
    # ------------------------------------------------------------------ App
    {
        "slug": "app",
        "title": "App and running",
        "description": "API reference for pyzed.App: the application class, run, screenshot, post, load_font and the window options of a Python desktop app.",
        "order": 1,
        "intro": """
            Everything you need to start an application. See also the
            [architecture](/pyzed/guides/architecture/) guide.
        """,
        "sections": [
            ("Application", {
                "pyzed.App": {
                    "desc": """
Base class for applications (Elm architecture, like Iced). Override `view()` and, if you use
messages, `update(message)`. State lives in instance attributes.

| Class attribute | Default | Description |
| --- | --- | --- |
| `title` | `"Pyzed"` | Window title. Can be a callable (or property) that returns the text. |
| `size` | `(1280, 800)` | Initial window size. |
| `min_size` | `None` | Minimum size. |
| `resizable` | `True` | Whether the window can be resized. |
| `decorations` | `True` | Shows the system frame and buttons. |
| `scale` | `1.0` | Scale factor for the whole interface. |
| `font_size` | `14` | Default text size. |
| `theme` | `themes.PYZED_DARK` | Current theme. Change it at any time. |

| Method | Description |
| --- | --- |
| `view()` | Returns the widget tree. Called after every message. |
| `update(message)` | Receives messages. Can return a `Command`, a list of them or another message. |
| `on_start()` | Optional. Runs once at startup; can return a `Command`. |
| `on_key(combo)` | Optional. Receives every key as `"ctrl-shift-p"`, `"escape"`, `"up"`… Return `pz.UNCHANGED` for the keys that change nothing. |
| `on_key_up(key)` | Optional. Receives key releases by name (`"left"`, `"space"`). |
| `run()` | Opens the window and blocks until it is closed. |
| `screenshot(path, *, size=None, scale=2.0, wait=0.1)` | Renders the current state to a PNG without a window. |

If `view()` raises an exception, the window shows the traceback instead of closing.
""",
                    "no_signature": True,
                },
                "pyzed.run": {
                    "desc": "Runs an app: opens the window and blocks until it is closed. Accepts the class or an instance.",
                },
                "pyzed.screenshot": {
                    "desc": "Renders `app` offscreen (no window, no GPU) and saves a PNG. Useful for tests and documentation.",
                    "params": {
                        "path": "Path of the output PNG.",
                        "size": "Logical size `(width, height)`. Defaults to `app.size`.",
                        "scale": "PNG scale factor (2.0 = retina).",
                        "wait": "Seconds to wait before capturing (for `on_start` tasks).",
                    },
                    "example": """
                        pz.screenshot(MyApp, "docs/ui.png", size=(800, 600))
                    """,
                },
                "pyzed.post": {
                    "desc": "Sends a message to the running app from **any thread**. Raises `RuntimeError` if no app is running.",
                    "example": """
                        def worker():
                            for i in range(100):
                                time.sleep(0.05)
                                pz.post(("progress", i / 100))

                        threading.Thread(target=worker, daemon=True).start()
                    """,
                },
                "pyzed.UNCHANGED": {
                    "desc": "Return it from a callback that changed nothing on screen (a pointer move you only record, a focus change, a key that is not a shortcut): the window is not rebuilt. Any other return value redraws as usual. See the [performance guide](/pyzed/guides/performance/).",
                    "example": """
                        def pointer_moved(self, x, y):
                            self.pointer = (x, y)
                            return pz.UNCHANGED  # nothing visible changed: no rebuild
                    """,
                },
                "pyzed.load_font": {
                    "desc": 'Loads an extra font (path to a `.ttf`/`.otf` or its bytes) so you can use it by family name: `text("hello", font="JetBrains Mono")`.',
                    "params": {"source": "Path to the font file, or `bytes`."},
                },
            }),
        ],
    },
    # ------------------------------------------------------------- Command
    {
        "slug": "command",
        "title": "Command",
        "description": "API reference for Pyzed commands: the side effects returned by update and callbacks, such as focusing fields, closing and background tasks.",
        "order": 2,
        "intro": """
            A `Command` is an effect the runtime performs for you. Return it from `update`,
            `on_start`, `on_key` or any callback. You can also return a list or a tuple of
            commands. See the [commands and tasks](/pyzed/guides/commands/) guide.

            ```python
            from pyzed import Command

            def on_key(self, combo):
                if combo == "ctrl-p":
                    self.finder_open = True
                    return Command.focus("finder")
            ```
        """,
        "sections": [
            ("Static methods", {
                "pyzed.Command": {
                    "desc": "The command class. Don't instantiate it directly: use its static methods.",
                    "no_signature": True,
                },
                "pyzed.Command.exit": {"desc": "Closes the application."},
                "pyzed.Command.focus": {
                    "desc": "Focuses the `text_input` (or editor) with that `id`.",
                    "params": {"id": "The `id` you passed to the widget."},
                },
                "pyzed.Command.focus_next": {
                    "desc": "Moves the keyboard focus to the next field of the window, wrapping around (what Tab does).",
                },
                "pyzed.Command.focus_previous": {
                    "desc": "Moves the keyboard focus to the previous field of the window (what Shift+Tab does).",
                },
                "pyzed.Command.focus_direction": {
                    "desc": "Moves the keyboard focus to the nearest field that way on the screen (TV remotes, rotary knobs). `App.arrow_focus` does it with the arrow keys. See [Devices](/pyzed/guides/devices/#focus-with-the-arrow-keys).",
                    "params": {"direction": '`"up"`, `"down"`, `"left"` or `"right"`.'},
                },
                "pyzed.Command.select_all": {
                    "desc": "Focuses the `text_input` with that `id` and selects all its text (typing replaces it).",
                    "params": {"id": "The input's `id`."},
                },
                "pyzed.Command.set_editor_text": {
                    "desc": "Replaces the content of the `code_editor` with that `id`. Editors are uncontrolled: `text` is only the initial value.",
                    "params": {"id": "The editor's `id`.", "text": "The new text."},
                },
                "pyzed.Command.set_editor_cursor": {
                    "desc": "Moves the editor cursor (line and column start at 1). Works even if the editor hasn't been drawn yet.",
                    "params": {"id": "The editor's `id`.", "line": "Line (from 1).", "column": "Column (from 1)."},
                },
                "pyzed.Command.fold_all": {
                    "desc": "Folds every block of the editor (`fold=False` unfolds them all). Works even if the editor hasn't been drawn yet.",
                    "params": {"id": "The editor's `id`.", "fold": "`True` to fold, `False` to unfold."},
                },
                "pyzed.Command.fold_line": {
                    "desc": "Folds (or unfolds) the block that starts at `line`, by indentation. Works even if the editor hasn't been drawn yet.",
                    "params": {"id": "The editor's `id`.", "line": "Line (from 1) where the block starts.",
                               "fold": "`True` to fold, `False` to unfold."},
                },
                "pyzed.Command.editor_action": {
                    "desc": "Runs a named editor action in the editor with that `id`, as if its key was pressed: Zed's action name in snake case (`\"undo\"`, `\"select_next\"`, `\"move_line_up\"`, `\"toggle_comments\"`…). Raises `ValueError` for an unknown name.",
                    "params": {"id": "The editor's `id`.", "name": "The action's name (`Command.editor_actions()` lists them; `\"editor::SelectNext\"` works too)."},
                },
                "pyzed.Command.editor_actions": {
                    "desc": "The names `Command.editor_action` accepts.",
                },
                "pyzed.Command.select_editor_ranges": {
                    "desc": "Selects ranges of the editor, one cursor each; the first one is the primary cursor. Unfolds what hides them and works even if the editor hasn't been drawn yet.",
                    "params": {"id": "The editor's `id`.", "ranges": "`[(line, column, end_line, end_column)]`, from 1, with exclusive ends (an empty range is a plain cursor)."},
                },
                "pyzed.Command.replace_editor_ranges": {
                    "desc": "Replaces ranges of the editor with texts as one undo step, and calls the editor's `on_change` (search and replace).",
                    "params": {"id": "The editor's `id`.", "edits": "`[((line, column, end_line, end_column), text)]`, from 1, with exclusive ends."},
                },
                "pyzed.Command.scroll_to_end": {
                    "desc": "Scrolls the `scrollable` with that `id` to the end.",
                    "params": {"id": "The scrollable's `id`."},
                },
                "pyzed.Command.batch": {
                    "desc": "Runs several commands.",
                    "params": {"commands": "List of `Command`."},
                },
                "pyzed.Command.message": {
                    "desc": "Sends `message` to `update` again on the next cycle.",
                },
                "pyzed.Command.perform": {
                    "desc": "Runs `function()` on a background thread and delivers the result to `then(result)` on the UI thread. Without `then`, the result is sent to `update`. If `function` raises, the error is printed.",
                    "params": {
                        "function": "Function with no arguments that does the slow work.",
                        "then": "Callable that receives the result (or `None` to send it to `update`).",
                    },
                    "example": """
                        def load(self):
                            self.loading = True
                            return Command.perform(lambda: requests.get(URL).json(), self.received)

                        def received(self, data):
                            self.loading, self.data = False, data
                    """,
                },
            }),
        ],
    },
    # ------------------------------------------------------------- Widgets
    {
        "slug": "widgets",
        "title": "Core widgets",
        "description": "API reference for Pyzed's native widgets: layout, text, controls, the code editor, SVG and icons, all rendered in Rust by Iced.",
        "order": 3,
        "intro": """
            The core widgets are implemented in Rust and imported from `pyzed`. They are the
            building blocks of the [components](/pyzed/components/overview/).
            See the [layout](/pyzed/guides/layout/) guide for sizes, padding and colors.
        """,
        "sections": [
            ("Widget", {
                "pyzed.Widget": {
                    "desc": "An immutable node of the UI tree, implemented in Rust. Returned by every widget and component function. Wherever a child is expected you can also pass a string or a number (converted to `text`) or `None` (ignored).\n\nEvery widget has `widget.on(...)` (see [Events](/pyzed/guides/events/)) and `widget.style(*styles, **props)`, which styles it like CSS: background, borders, radius, shadow, padding, margin, size and the typography of every text inside. `widget.style_props()` returns what was set. `widget.classes(*names, id=None)` applies the matching rules of `pz.stylesheet`, like HTML's `class` and `id`. See [Styles](/pyzed/theming/styles/).\n\n`widget.animate(*animations, **options)` plays presets or keyframe animations (on mount, hover, press, focus, click or while `active`) and `widget.transition(**props)` animates property changes like a CSS transition. See [Animation](/pyzed/animation/).",
                    "no_signature": True,
                },
            }),
            ("Layout", {
                "pyzed.column": {
                    "desc": "Stacks its children vertically.",
                    "example": 'pz.column([pz.text("One"), pz.text("Two")], spacing=8, padding=16)',
                },
                "pyzed.row": {
                    "desc": "Lays out its children horizontally.",
                    "example": 'pz.row([ui.label("Name"), pz.hspace(), ui.button("OK", "ok")], align="center")',
                },
                "pyzed.container": {
                    "desc": "Wraps a child to give it size, alignment, background, border, radius and shadow.",
                    "params": {
                        "content": "The child (or `None` for an empty box, handy as a colored rectangle).",
                        "center": "Centers the content on both axes and fills all the space.",
                    },
                },
                "pyzed.center": {
                    "desc": "Centers `content` in all the available space. Equivalent to `container(content, center=True)`.",
                    "params": {"kwargs": "Any `container` parameter."},
                },
                "pyzed.scrollable": {
                    "desc": "Makes its content scrollable.",
                    "params": {
                        "direction": '`"vertical"`, `"horizontal"` or `"both"`.',
                        "anchor_bottom": "Keeps the scroll pinned to the end (logs, terminals, chats).",
                        "rail": "Scrollbar rail color.",
                        "scroller": "Scroller color.",
                        "scroller_hover": "Scroller color on hover.",
                        "scrollbar_width": "Scrollbar width.",
                        "scroller_width": "Scroller width (defaults to the scrollbar's).",
                        "margin": "Margin between the scrollbar and the content.",
                        "flip_wheel": "Lets the mouse wheel scroll it sideways (a strip of tabs, a toolbar) when it only scrolls that way.",
                    },
                },
                "pyzed.stack": {
                    "desc": "Layers its children on top of each other, the last one on top. The basis for layers, modals and notifications.",
                },
                "pyzed.space": {
                    "desc": "Empty space of a given size.",
                },
                "pyzed.hspace": {
                    "desc": 'Flexible horizontal gap: pushes the siblings in a row towards the edges.',
                },
                "pyzed.vspace": {
                    "desc": "Flexible vertical gap: pushes the siblings in a column towards the edges.",
                },
                "pyzed.rule": {
                    "desc": "A horizontal (or vertical) divider line.",
                    "params": {"vertical": "Vertical line instead of horizontal.", "thickness": "Thickness in pixels."},
                    "extra": 'A horizontal rule fills the full width. Inside a column that should shrink, set `width="shrink"` on the column.',
                },
            }),
            ("Text and icons", {
                "pyzed.text": {
                    "desc": "A piece of text.",
                    "params": {
                        "size": "Font size.",
                        "font": '`"sans"` (IBM Plex Sans), `"mono"`, `"icons"`, `"serif"` or the name of a family loaded with `load_font`.',
                        "weight": '`"thin"`, `"light"`, `"normal"`, `"medium"`, `"semibold"`, `"bold"`, `"black"` or a number (100–900).',
                        "italic": "Italic.",
                        "line_height": "Line height relative to the size (1.0, 1.5…).",
                        "wrap": "Line wrapping. With `False` the text doesn't wrap.",
                        "ellipsis": "`True` keeps the text in one line and ends it in `…` where it doesn't fit. In a row it gives way to the other children, so the icons and buttons after it keep their size.",
                        "selectable": "`True` lets the mouse select the text (drag, double-click a word, triple-click a block) and Ctrl+C copy it. A string names a selection group: the texts and Markdown of one group form a single selection, in the order they are drawn (the lines of a log, the messages of a chat).",
                        "selection_color": "Color behind the selected text.",
                    },
                },
                "pyzed.icon": {
                    "desc": "A [Lucide](https://lucide.dev) icon. `color` defaults to the surrounding text color.",
                    "params": {"name": "Icon name (`pyzed icons` lists them).", "size": "Size in pixels.", "color": "Color."},
                    "example": 'pz.icon("folder", size=16, color="#74ade8")',
                },
                "pyzed.svg": {
                    "desc": "An SVG image.",
                    "params": {
                        "source": "Path to an `.svg`, the SVG code as a string (starting with `<`) or `bytes`.",
                        "color": "If given, tints the whole SVG with that color (useful for monochrome icons).",
                    },
                },
            }),
            ("Interaction", {
                "pyzed.button": {
                    "desc": "A button with no predefined style. For the themed button use `ui.button`. A click or Tab gives it the keyboard focus; then Enter and Space press it.",
                    "params": {"content": "Button content.",
                               "id": "Names it, so `Command.focus(id)` focuses it.",
                               "focusable": "`False` takes it out of the Tab order (a small x inside something that already takes keys).",
                               "focus_color": "Color of the ring around it while it has the keyboard focus.",
                               "focus_bg": "Background while it has the keyboard focus (menu items, list rows)."},
                },
                "pyzed.text_input": {
                    "desc": "A controlled text field: it shows `value` and notifies you of changes through `on_input`. For the themed field use `ui.input`.",
                    "params": {
                        "value": "Current text.",
                        "size": "Font size.",
                        "font": "Font family.",
                        "secure": "Hides the text (passwords).",
                        "icon": "Icon character (use `pyzed.icons.glyph(name)`).",
                        "icon_size": "Icon size.",
                        "focus_border_color": "Border color when focused.",
                        "placeholder_color": "Placeholder color.",
                        "selection_color": "Selection color.",
                        "icon_color": "Icon color.",
                        "draft": "Keeps what is typed as it is while the value it stands for changes (a number, a date): \"2.\" does not turn into \"2\". The text goes back to `value` with Enter, when the field is left or when `value` changes on its own.",
                    },
                },
                "pyzed.mouse_area": {
                    "desc": "Detects mouse events over its content.",
                    "params": {
                        "on_press": "Left click (on press).",
                        "on_release": "On releasing the left button.",
                        "on_right_press": "Right click (context menus).",
                        "on_double_click": "Double click.",
                        "on_enter": "The mouse enters.",
                        "on_exit": "The mouse leaves.",
                        "cursor": '`"pointer"`, `"text"`, `"grab"`, `"grabbing"`, `"crosshair"`, `"not-allowed"`, `"resize-horizontal"`, `"resize-vertical"`, `"resize-diagonal-down"`, `"resize-diagonal-up"`, `"move"` or `"default"`.',
                    },
                },
                "pyzed.hover": {
                    "desc": "Shows `top` over `base` only while the mouse is over it (for example, a tab's close button).",
                    "params": {"base": "Widget underneath.", "top": "Widget that appears on hover."},
                },
                "pyzed.opaque": {
                    "desc": "Makes a widget block the mouse for whatever is below it in a `stack`.",
                },
                "pyzed.tooltip": {
                    "desc": "Shows `tip` next to `content` on hover. `ui.tooltip` adds the theme's style.",
                    "params": {
                        "tip": "Tooltip content.",
                        "position": '`"top"`, `"bottom"`, `"left"`, `"right"` or `"cursor"`.',
                        "gap": "Distance from the content.",
                        "delay": "Seconds the pointer has to rest before it shows; once one is open the next ones come right away.",
                    },
                },
                "pyzed.popup": {
                    "desc": "Shows `content` over everything else next to `base`, like the menu of a drop-down: it is not cut off by the panels `base` sits in, flips to the other side when it does not fit and stays inside the window. A press outside it (and outside `base`) or Escape calls `on_dismiss`. With `content=None` only `base` is shown. The date pickers open their calendars with it.",
                    "params": {
                        "base": "The widget it belongs to (a field, a button).",
                        "content": "What opens (a panel, a menu), or `None` while closed.",
                        "on_dismiss": "Message or callable sent on a press outside or Escape.",
                        "side": '`"bottom"`, `"top"`, `"right"` or `"left"` of `base`.',
                        "align": '`"start"`, `"center"` or `"end"`: how it lines up with `base`.',
                        "gap": "Space between `base` and the content.",
                        "at": "`(x, y)` inside `base` to open at, such as where a right click was, instead of next to it.",
                        "modal": "The focus moves into it when it opens, Tab stays inside and the focus goes back when it closes (menus, calendars). Without it the focus stays where it is, as with suggestions under a field.",
                        "keys": "Messages for the key combos its content does not use: `{\"left\": previous, \"right\": next}` moves along a menu bar.",
                    },
                    "example": 'pz.popup(field, panel if self.open else None, on_dismiss=self.close)',
                },
            }),
            ("Controls", {
                "pyzed.checkbox": {"desc": "A checkbox.", "params": {"size": "Box size."}},
                "pyzed.toggler": {"desc": "An on/off switch.", "params": {"size": "Switch height."}},
                "pyzed.slider": {
                    "desc": "A slider between `min` and `max`.",
                    "params": {"min": "Minimum.", "max": "Maximum.", "step": "Step."},
                },
                "pyzed.progress_bar": {
                    "desc": "A progress bar.",
                    "params": {"min": "Minimum.", "max": "Maximum.", "radius": "Corner radius.",
                               "value": "How full it is. `None` is for work whose end is not known: a segment crosses the bar by itself."},
                },
            }),
            ("Code editor", {
                "pyzed.code_editor": {
                    "desc": """
A code editor with syntax highlighting, line numbers and git markers, based on Iced's
`text_editor`. It is **uncontrolled**: `text` is only the initial value for that `id`; the
text, cursor and history live in Rust. Use `Command.set_editor_text` to replace it.
For the themed editor use [`ui.editor`](/pyzed/components/code/).
""",
                    "params": {
                        "id": "Identifies the buffer. Reuse it to keep state across renders.",
                        "text": "Initial text.",
                        "language": 'Language extension or name (`"py"`, `"rs"`, `"json"`…).',
                        "size": "Font size.",
                        "line_height": "Line height in pixels.",
                        "font": "Family (monospace by default).",
                        "syntax": "Map of TextMate scopes to colors (provided by `Theme.syntax_scopes()`).",
                        "selection_color": "Selection color.",
                        "placeholder_color": "Placeholder color.",
                        "gutter": "Shows line numbers.",
                        "gutter_color": "Line number color.",
                        "gutter_active_color": "Color of the cursor line's number.",
                        "gutter_width": "Gutter width (automatic by default).",
                        "markers": "`{line: color}` for git markers in the gutter (lines from 1).",
                        "wrap": "Line wrapping.",
                        "on_change": "Callable that receives the full text after each edit.",
                        "on_cursor": "Callable that receives `(line, column)`, from 1.",
                        "annotations": '`{line: "text"}` or `{line: ("text", color)}`: virtual text at the end of the line (code lens, diagnostics).',
                        "whitespace": "Draws spaces as `·` and tabs as `→` in this color.",
                        "tab_size": "Tab inserts spaces up to the next multiple; Enter keeps the indentation; Backspace removes a level.",
                        "hard_tabs": "With `tab_size`: Tab, Enter and indent (Ctrl+]) use tab characters instead of spaces.",
                        "backspace_unindent": "With `tab_size`: Backspace in leading spaces removes a whole level (`False`: one space).",
                        "repeat_delay": "Milliseconds Backspace and Delete wait, held down, before repeating (`None`: the system's).",
                        "repeat_rate": "Deletions per second at most while Backspace or Delete is held down (`None`: the system's pace).",
                        "capture_keys": 'Keys the editor leaves to the app\'s `on_key` (`"up"`, `"enter"`…), e.g. while a completion list is open.',
                        "auto_close": "Typing a bracket or quote also inserts its closing pair.",
                        "folding": "Fold chevrons in the gutter and Ctrl+Shift+[ / ].",
                        "minimap": "Width of the minimap in pixels (`None`: no minimap).",
                        "minimap_thumb": "Color of the minimap's visible-area highlight.",
                        "cursor_shape": '`"bar"`, `"block"`, `"underline"` or `"hollow"`.',
                        "cursor_width": "Width of the bar cursor.",
                        "cursor_blink": "Whether the cursor blinks.",
                        "cursor_color": "Cursor color.",
                        "on_zoom": "Callable that receives `1`, `-1` or `0` for Ctrl+= / Ctrl+- / Ctrl+0 and Ctrl+wheel.",
                        "on_action": "Callable that receives the name of each editor action that runs (`\"undo\"`, `\"select_next\"`…).",
                        "on_paste": "Called after Ctrl+V (Cmd+V, Shift+Insert) pastes the clipboard's text, if it holds any: a chat box reads an image from the clipboard with `Command.paste_image`.",
                        "highlights": "Ranges painted behind the text (search results): `[(line, column, end_line, end_column)]`, from 1, with exclusive ends.",
                        "highlight_color": "Color of `highlights`.",
                        "match_brackets": "Outlines the bracket that matches the one next to the cursor.",
                        "selection_highlight": "Highlights the other occurrences of the selected text.",
                        "keymap": 'Zed-style `{binding: action}` dict; `None` as the action removes a default key (`pyzed.ui.editor.keymap_for` builds one from per-action overrides).',
                        "scrollbar": '`False` hides the scrollbars.',
                        "readonly": '`True` lets the text be selected and copied but not changed (a log, a traceback).',
                        "on_hover": "Callable that receives `{line, column, start, end, x, y, height}` (the word under the mouse, from 1, and its place in the editor) after the mouse rests on it, and `None` when it leaves (hover cards).",
                        "hover_delay": "Milliseconds the mouse rests on a word before `on_hover` is called.",
                        "sticky_scroll": "How many lines of the enclosing blocks (`class`, `def`, `if`…) stay pinned at the top while scrolling (`0`: none).",
                        "indent_guides": "Colors of the indent guides, one per depth (they repeat); none: no guides.",
                        "indent_guides_active": "Colors of the guide of the block around the cursor, by depth like `indent_guides`.",
                        "diagnostics": "Problems as 1-based `(line, column, end_line, end_column, color)`: tinted lines and marks in the minimap, and wavy underlines.",
                        "diagnostic_underlines": "`False` leaves out the wavy underlines (the minimap still marks the problems).",
                        "hover_keys": "Keys that leave the hover open instead of hiding it (Ctrl+Space to show more).",
                        "vim": "`True` edits like Vim: Normal, Insert and Visual modes; `on_action` hears the mode and what Vim asks of the app.",
                    },
                },
            }),
        ],
    },
    # ------------------------------------------------------------------ UI
    {
        "slug": "ui",
        "title": "Components (pyzed.ui)",
        "description": "API reference for pyzed.ui: every ready-made component, its parameters, defaults and events, for building native Python desktop apps.",
        "order": 4,
        "intro": """
            Signatures and parameters of every component. To see them with images and examples,
            go to the [Components](/pyzed/components/overview/) section.

            They are all functions that return a `Widget` and read their colors from the current theme.
            Color parameters accept a theme **token** (`"accent"`, `"text_muted"`,
            `"error"`…) or a hex color.
        """,
        "sections": [
            ("Basics", {
                "pyzed.ui.label": {
                    "desc": "Text with a theme color.",
                    "params": {
                        "color": 'Theme token or hex color. Defaults to `"text"`.',
                        "size": '`"xs"` (11), `"sm"` (12), `"md"` (13.5), `"lg"` (16), `"xl"` (20), `"2xl"` (26) or a number.',
                        "weight": 'Weight: `"medium"`, `"semibold"`, `"bold"`…',
                        "italic": "Italic.",
                        "wrap": "Line wrapping.",
                        "kwargs": "Passed to `pyzed.text`.",
                    },
                },
                "pyzed.ui.muted": {"desc": 'A `label` with the `"text_muted"` color.', "params": {"kwargs": "Same as `label`."}},
                "pyzed.ui.heading": {
                    "desc": "A semibold heading.",
                    "params": {"level": "1 (26 px), 2 (20 px), 3 (16 px) or 4 (13.5 px).", "kwargs": "Same as `label`."},
                },
                "pyzed.ui.button": {
                    "desc": "A themed button with variants, sizes, an icon and a shortcut.",
                    "params": {
                        "content": "Text or widget.",
                        "icon_position": '`"start"` or `"end"`.',
                        "variant": '`"filled"`, `"ghost"`, `"subtle"`, `"outline"`, `"solid"`, `"tinted"`, or a semantic color: `"accent"`, `"error"`, `"warning"`, `"success"`, `"info"`.',
                        "tint": "Color for the `solid` and `tinted` variants.",
                        "size": _SIZES,
                        "full_width": "Fills the full width.",
                        "style": "Any `pyzed.button` style parameter (`bg`, `hover_bg`, `color`…).",
                    },
                },
                "pyzed.ui.icon_button": {
                    "desc": "A square button with just an icon.",
                    "params": {
                        "name": "Icon name.",
                        "size": _SIZES,
                        "variant": 'As in `ui.button`. Defaults to `"ghost"`.',
                        "color": "Icon color.",
                        "tooltip": "Tooltip text.",
                        "focusable": "`False` takes it out of the Tab order.",
                    },
                },
                "pyzed.ui.badge": {
                    "desc": "A small pill for statuses and counters.",
                    "params": {"variant": '`"soft"`, `"solid"` or `"outline"`.'},
                },
                "pyzed.ui.indicator": {
                    "desc": "A colored dot (status, unsaved changes, presence).",
                    "params": {"color": "Token or color.", "size": "Diameter."},
                },
                "pyzed.ui.kbd": {
                    "desc": 'Draws a shortcut as keys: `"ctrl-shift-p"`, `"cmd-k cmd-s"`. Uses symbols on macOS (⌘⇧P) and words elsewhere.',
                    "params": {"keys": "The shortcut.", "size": '`"xs"` or `"sm"`.'},
                },
                "pyzed.ui.format_keys": {
                    "desc": 'Splits a shortcut into labels per chord: `format_keys("ctrl-shift-p") == [["Ctrl", "Shift", "P"]]`. The style is controlled by `pyzed.ui.base.KEY_STYLE` (`"auto"`, `"symbols"` or `"words"`).',
                    "params": {"keys": "The shortcut."},
                },
                "pyzed.ui.keys_text": {
                    "desc": 'A shortcut as plain text for a label or a status line: `keys_text("ctrl-shift-p") == "Ctrl+Shift+P"` (`"⌃⇧P"` with macOS symbols), chords separated by a space. Tooltips, buttons and menus take `keys=` instead and draw key caps, so never write the keys into their text.',
                    "params": {"keys": "The shortcut."},
                },
                "pyzed.ui.avatar": {
                    "desc": "A round avatar with initials.",
                    "params": {
                        "initials": "Initials (the first two are used).",
                        "color": "Background color.",
                        "size": "Diameter.",
                        "index": "Picks a collaborator color from the theme (`theme.players`).",
                    },
                },
                "pyzed.ui.tooltip": {
                    "desc": "Wraps `content` with a themed tooltip, optionally with its shortcut.",
                    "params": {"text": "Tooltip text.", "position": '`"top"`, `"bottom"`, `"left"`, `"right"` or `"cursor"`.',
                               "delay": "Seconds before it shows."},
                },
                "pyzed.ui.divider": {
                    "desc": "A divider line in the theme color.",
                    "params": {"vertical": "Vertical instead of horizontal."},
                },
                "pyzed.ui.card": {
                    "desc": "A bordered surface to group content, with an optional title and actions.",
                    "params": {"padding": "Inner padding."},
                },
            }),
            ("Forms", {
                "pyzed.ui.input": {
                    "desc": "A text field. Focus, blur and keys come from the common events: `.on(focus=..., blur=..., key_down=...)`.",
                    "params": {
                        "value": "Current text.",
                        "size": '`"sm"`, `"md"` or `"lg"`.',
                        "secure": "Hides the text.",
                        "borderless": "No border or background (as in the command palette).",
                        "disabled": "Greys it out and ignores typing.",
                        "readonly": "Selectable and copyable, but it can't be changed.",
                        "invalid": "Paints the border in the error color.",
                        "max_length": "Ignores edits longer than this.",
                        "on_clear": "Shows an ✕ while there is text; sent when it is clicked.",
                        "align": 'Text alignment: `"start"`, `"center"` or `"end"`.',
                    },
                },
                "pyzed.ui.search_input": {
                    "desc": "An `input` with a magnifying glass icon.",
                    "params": {"value": "Current text.", "kwargs": "Same as `input`."},
                },
                "pyzed.ui.path_input": {
                    "desc": "A text field for a file or folder path with a button that opens the system's file dialog, so the path never has to be typed (it still can be).",
                    "params": {"value": "Current path.", "on_change": "Callable that receives the typed or chosen path.", "folder": "Picks a folder instead of a file.", "save": "Shows the \"Save as\" dialog.", "filters": "`(name, extensions)` pairs: `[(\"Images\", [\"png\", \"jpg\"])]`.", "kind": 'Common filters by name: `"image"`, `"audio"`, `"video"`, `"font"`, `"shader"` or `"data"`.', "directory": "Folder the dialog opens in (by default, the current path's).", "relative_to": "A chosen path inside this folder is given relative to it.", "title": "Title of the dialog.", "placeholder": "Text shown while it is empty.", "size": '`"sm"`, `"md"` or `"lg"`.', "mono": "Monospaced text.", "disabled": "Greys it out.", "invalid": "Paints the border in the error color."},
                    "example": 'ui.path_input(self.logo, self.set_logo, kind="image", relative_to=".")',
                },
                "pyzed.ui.switch": {"desc": "An on/off switch.", "params": {"size": '`"sm"`, `"md"` or `"lg"`.', "disabled": "Greys it out and ignores clicks."}},
                "pyzed.ui.checkbox": {"desc": "A checkbox. `checked=None` shows the mixed state (part of a group checked); clicking it checks it.", "params": {"size": '`"sm"`, `"md"` or `"lg"`.', "disabled": "Greys it out and ignores clicks."}},
                "pyzed.ui.slider": {
                    "desc": "A slider.",
                    "params": {"min": "Minimum.", "max": "Maximum.", "step": "Step.", "on_release": "Sent when the drag ends (save or apply there).", "vertical": "Stands it up.", "disabled": "Greys it out.", "show_value": 'Shows the number next to it: `True`, or a format such as `"{:.0%}"`.'},
                },
                "pyzed.ui.progress": {
                    "desc": "A thin progress bar.",
                    "params": {"max": "Maximum value.", "height": "Thickness.",
                               "value": "How much is done, or `None` while that is not known: a segment crosses the bar."},
                },
                "pyzed.ui.segmented": {
                    "desc": "A group of mutually exclusive buttons.",
                    "params": {"options": "Strings, `(value, label)` or `(value, label, icon)`.", "selected": "The active value.", "size": '`"sm"`, `"md"` or `"lg"`.', "width": '`"fill"` stretches the buttons evenly.', "disabled": "`True`, or the values to disable."},
                },
                "pyzed.ui.field": {
                    "desc": "A form row: title and description on the left, control on the right (like a settings screen).",
                    "params": {"control": "The control (switch, input…).", "description": "Help text.",
                               "error": "A validation message shown under the title in the error color (see `pz.validation_errors`).",
                               "required": "Adds a red `*` after the title.", "vertical": "Puts the control under the title."},
                },
            }),
            ("Lists, tree and menus", {
                "pyzed.ui.list_item": {
                    "desc": "A list row: icon, text and a slot at the end.",
                    "params": {
                        "content": "Text or widget.",
                        "focused": "Draws a focus border.",
                        "height": "Row height.",
                        "color": "Text color.",
                        "inset": "With margin and rounded corners (menus, palettes).",
                        "on_right_press": "Right click.",
                    },
                },
                "pyzed.ui.list_header": {"desc": "A section header for lists."},
                "pyzed.ui.TreeNode": {
                    "desc": 'A file or folder for `ui.tree`. Folders have `children` (a list). `status` is `"modified"`, `"created"`, `"deleted"`, `"conflict"` or `"ignored"`. `TreeNode.from_paths(paths, status=None)` builds the tree from paths like `"src/main.rs"`, with folders first and the git status propagated to folders.',
                    "params": {
                        "name": "Display name.",
                        "children": "Children (`None` for a file).",
                        "status": "Git status.",
                    },
                },
                "pyzed.ui.tree": {
                    "desc": "A collapsible file tree, like a code editor's project panel. Only the rows in view are built. A click or Tab gives it the keyboard: the arrows move, open and close, Enter opens and typing jumps to a name.",
                    "params": {
                        "nodes": "List of `TreeNode`.",
                        "expanded": "Set of open folder ids.",
                        "selected": "Id of the selected node.",
                        "on_toggle": "Called with the id of the clicked folder.",
                        "on_select": "Called with the id of the clicked file.",
                        "on_focus": "Called with the id of the row the keyboard moves to; keep it and pass it back as `focused`. Without it the tree remembers the row by itself.",
                    },
                },
                "pyzed.ui.MenuItem": {
                    "desc": "An entry of `ui.menu`.",
                    "params": {"danger": "In red (destructive actions).", "checked": "Shows a check mark (`True`/`False`) or nothing (`None`)."},
                },
                "pyzed.ui.menu": {
                    "desc": "A floating context menu. Use `ui.SEPARATOR` between groups; a plain string is a header. The arrows, Home, End and the first letters move among the items, and Enter runs one.",
                    "params": {"items": "List of `MenuItem`, `ui.SEPARATOR` or strings."},
                },
                "pyzed.ui.SEPARATOR": {"desc": "Separator for `ui.menu`.", "no_signature": True},
            }),
            ("Navigation", {
                "pyzed.ui.Tab": {
                    "desc": "A tab. `Tab.for_file(path, **kwargs)` creates it with the file's name and icon.",
                    "params": {
                        "dirty": "Unsaved changes (shows a dot).",
                        "preview": "Preview tab (in italics).",
                        "status": "Git status (tints the name).",
                    },
                },
                "pyzed.ui.tab": {
                    "desc": "A single tab. You normally use `tab_bar`.",
                    "params": {"item": "The `Tab`.", "active": "Whether it is the active one.", "height": "Height.",
                               "dimmed": "Mutes the label (the tab being dragged)."},
                },
                "pyzed.ui.tab_bar": {
                    "desc": "A row of tabs with optional controls at the start and end (navigation, split, +). The close button appears on the active tab and on hover. Tabs can be dragged to reorder them or out of the window: see [Draggable tabs](/pyzed/guides/windows/#draggable-tabs-and-detachable-windows). When they don't fit, the wheel scrolls them and the active one stays in view.",
                    "params": {"tabs": "List of `Tab`.", "active": "Id of the active tab.", "height": "Height.",
                               "on_drag": "Called with the tab id when a tab starts being dragged.",
                               "on_drop": "Called with the tab id and the `Event` when the dragged tab is released: `event.window_x`/`window_y` (outside the window if it was dropped outside) and `event.screen`.",
                               "on_drag_over": "While `dragging` is set: called with the insertion index under the pointer, or `None` when it leaves the bar.",
                               "dragging": "Id of the tab being dragged (dims it and turns on `on_drag_over`).",
                               "drop_index": "Draws the insertion mark before the tab at this index (`len(tabs)`: after the last one)."},
                },
                "pyzed.ui.breadcrumbs": {
                    "desc": "`src › main.rs › fn main`. Parts can be strings or `(icon, text)` tuples.",
                    "params": {"parts": "The parts.", "separator": "Separator.", "on_press": "Called with the index of the clicked part."},
                },
                "pyzed.ui.toolbar": {
                    "desc": "The bar below the tabs: breadcrumbs on the left and buffer actions on the right.",
                    "params": {"height": "Height."},
                },
            }),
            ("Workspace", {
                "pyzed.ui.workspace": {
                    "desc": "The layout of an editor-style window: title bar, left, right and bottom docks, center and status bar. Pass `None` to hide a dock.",
                    "params": {
                        "center": "Central content (usually tabs + editor).",
                        "title_bar": "Title bar (`ui.title_bar`).",
                        "left": "Left dock.",
                        "right": "Right dock.",
                        "bottom": "Bottom dock.",
                        "status_bar": "Status bar (`ui.status_bar`).",
                        "left_width": "Width of the left dock.",
                        "right_width": "Width of the right dock.",
                        "bottom_height": "Height of the bottom dock.",
                        "on_resize": "Called with `(side, size)` when the user finishes resizing a dock by dragging its inner border.",
                    },
                },
                "pyzed.ui.title_bar": {
                    "desc": "The top bar: project and branch pickers on the left, account and actions on the right.",
                    "params": {"center": "Centered widget.", "height": "Height."},
                },
                "pyzed.ui.title_button": {
                    "desc": "A compact button for the title bar (`pyzed ▾`, `main`…).",
                    "params": {"content": "Text.", "muted": "Muted text.", "chevron": "Adds a ▾."},
                },
                "pyzed.ui.status_bar": {"desc": "The bottom status bar.", "params": {"height": "Height."}},
                "pyzed.ui.status_item": {
                    "desc": "An icon and/or text in the status bar (diagnostics, cursor position, language…).",
                    "params": {"content": "Text.", "tooltip": "Tooltip text.",
                               "led": "Color token or hex of a small LED before it (`\"success\"` for a running server)."},
                },
                "pyzed.ui.panel": {
                    "desc": "A dockable panel. `side` decides which edge gets the border line; with a numeric `width` (`height` for the bottom) that border can be dragged to resize it.",
                    "params": {
                        "header": "Header (`ui.panel_header`).", "side": '`"left"`, `"right"` or `"bottom"`.',
                        "resizable": "`False` keeps the size fixed.", "on_resize": "Called with the new size when a drag ends.",
                        "min_size": "Smallest size when resizing.",
                    },
                },
                "pyzed.ui.panel_header": {"desc": "A panel header: icon, title and actions.", "params": {"height": "Height."}},
            }),
            ("Window frame", {
                "pyzed.ui.window_frame": {
                    "desc": "The whole frame of a window opened with `frame=\"custom\"`: a title bar that moves the window (double click maximizes, right click opens the system menu on Windows), the minimize, maximize and close buttons in the style of a platform, menus on the left, and borders that resize the window.",
                    "params": {
                        "content": "The window's content, under the title bar.",
                        "title": "Title shown in the bar. By default the window's `title`.",
                        "menus": "Menus on the left of the bar: a list of `ui.Menu`.",
                        "menu_button": "Shows the menus behind a ☰ button (`False` always shows their names).",
                        "start": "Items after the menus (project, branch…).",
                        "center": "Your own widget in the middle instead of the title (a search field, Run and Stop…); the bar still drags on both sides of it.",
                        "end": "Items before the window buttons.",
                        "style": '`"macos"`, `"windows"`, `"gnome"`, `"ubuntu"` or `"kde"`. By default the window\'s `frame`, or this system\'s.',
                        "window": "The window the buttons act on. By default the one whose `view()` is running.",
                        "height": "Height of the bar. By default the platform\'s.",
                        "resize_border": "Width in pixels of the borders that resize the window.",
                        "resize_edges": "`False` leaves the resize borders to you (`pz.window_edges`), to put them over menus and dialogs.",
                    },
                    "example": 'class Notes(pz.App):\n    frame = "custom"\n\n    def view(self):\n        return ui.window_frame(self.editor(), menus=[ui.Menu("File", [ui.MenuItem("Open", self.open)])],\n                               end=[ui.icon_button("settings", self.settings)])',
                },
                "pyzed.ui.window_title_bar": {
                    "desc": "A window\'s title bar alone: window buttons in the style of `style` (on the left for macOS), `start` items, the title and `end` items. Without callbacks it only shows, which is how Pyzed Design previews a form in the frame of each platform.",
                    "params": {
                        "title": "Title (centered, or on the left on Windows).",
                        "style": '`"macos"`, `"windows"`, `"gnome"`, `"ubuntu"` or `"kde"` (`None`: this system\'s).',
                        "start": "Items at the start.", "center": "Widget in the middle instead of the title; the bar still drags on both sides of it.",
                        "end": "Items at the end.",
                        "on_drag": "Called when the empty part of the bar is dragged (return `Command.drag_window()`).",
                        "on_minimize": "Minimize button.", "on_maximize": "Maximize button and double click on the bar.",
                        "on_close": "Close button.", "on_menu": "Right click on the bar.",
                        "maximized": "Shows the restore symbol.", "focused": "`False` dims it like a window in the background.",
                        "height": "Height. By default the platform\'s.", "border": "Line under the bar.",
                    },
                },
                "pyzed.ui.window_controls": {
                    "desc": "The minimize, maximize and close buttons in the style of a platform. A button without a callback is drawn but does nothing.",
                    "params": {
                        "style": '`"macos"`, `"windows"`, `"gnome"`, `"ubuntu"` or `"kde"` (`None`: this system\'s).',
                        "on_minimize": "Minimize button.", "on_maximize": "Maximize button.", "on_close": "Close button.",
                        "maximized": "Shows the restore symbol.", "focused": "`False` dims them.", "height": "Height.",
                    },
                },
                "pyzed.ui.Menu": {
                    "desc": "A menu of a window frame\'s menu bar: a name and its items (`ui.MenuItem`, `ui.SEPARATOR` or a header string).",
                    "params": {"label": "The menu's name.", "items": "Its entries: `ui.MenuItem`, `ui.SEPARATOR` or a header string."},
                    "example": 'ui.Menu("File", [ui.MenuItem("Open…", self.open, keys="ctrl-o"), ui.SEPARATOR, ui.MenuItem("Quit", self.close)])',
                },
                "pyzed.ui.system_platform": {
                    "desc": 'The style of this system\'s window buttons: `"macos"`, `"windows"`, `"kde"`, `"ubuntu"` or `"gnome"` (other Linux desktops). Under WSL it is `"windows"`.',
                },
            }),
            ("Overlays", {
                "pyzed.ui.layer": {
                    "desc": "Stacks `overlay` on top of `base`. Clicking outside sends `on_dismiss`. With `overlay=None` only `base` shows; wrap the view always, so `base` keeps its scroll and what is being typed when something opens.",
                    "params": {
                        "base": "The UI underneath.",
                        "overlay": "What floats on top (modal, palette, menu).",
                        "backdrop": "Color of the backdrop that dims the UI.",
                        "offset": "Distance from the top when `align_y` is `\"start\"`.",
                        "modal": "Whether the focus stays in the overlay and `base` can't be used meanwhile (by default, when there is `on_dismiss` or `backdrop`).",
                    },
                },
                "pyzed.ui.modal": {
                    "desc": "A dialog. Use it as the `overlay` of `ui.layer`.",
                    "params": {"footer": "Footer buttons, aligned to the right."},
                },
                "pyzed.ui.PaletteItem": {
                    "desc": "An entry of `command_palette` or `picker`.",
                    "params": {"detail": "Secondary text (for example, a file path)."},
                },
                "pyzed.ui.command_palette": {
                    "desc": "A command palette: fuzzy-filters `commands` by `query` and shows their shortcuts.",
                    "params": {
                        "query": "Search text.",
                        "on_query": "Callable that receives the new text.",
                        "commands": "List of `PaletteItem`.",
                        "selected": "Highlighted index (for arrow-key navigation).",
                        "input_id": "Field id (for `Command.focus`).",
                        "kwargs": "Same as `picker`.",
                    },
                },
                "pyzed.ui.picker": {
                    "desc": "A searchable list on a floating surface. The basis of the palette and the file finder.",
                    "params": {
                        "query": "Search text.",
                        "on_query": "Callable that receives the new text.",
                        "items": "`(PaletteItem, positions)` pairs, for example from `fuzzy_filter`.",
                        "selected": "Highlighted index.",
                        "input_id": "Field id.",
                        "empty_text": "Text shown when there are no results.",
                        "on_move": "Called with the index the arrow keys (and Page Up/Down) move to while the field has the focus; keep it in `selected`.",
                    },
                },
                "pyzed.ui.fuzzy_match": {
                    "desc": "Returns `(score, positions)` if every letter of `query` appears in order in `candidate`; otherwise `None`. Rewards word starts and consecutive letters.",
                    "params": {"query": "Search text.", "candidate": "Candidate text."},
                },
                "pyzed.ui.fuzzy_filter": {
                    "desc": "Filters and sorts `items` by fuzzy score. Returns `[(item, positions), ...]`.",
                    "params": {"query": "Search text.", "items": "Items.", "key": "Function that returns the text of each item."},
                },
                "pyzed.ui.highlighted": {
                    "desc": "Text with the characters at `positions` highlighted (fuzzy search matches).",
                    "params": {"text": "Text.", "positions": "Indices to highlight.", "match_color": "Color of the matches.", "weight": "Text weight."},
                },
                "pyzed.ui.toast": {
                    "desc": "A notification.",
                    "params": {"message": "Secondary text.", "kind": '`"info"`, `"success"`, `"warning"` or `"error"`.'},
                },
                "pyzed.ui.toasts": {
                    "desc": "Shows `items` (usually `toast(...)`) stacked in the bottom-right corner over `base`.",
                    "params": {"base": "The UI underneath.", "items": "List of toasts."},
                },
            }),
            ("Code", {
                "pyzed.ui.editor": {
                    "desc": "A code editor: highlighting with the theme colors, line numbers and git markers.",
                    "params": {
                        "id": "Identifies the buffer (use the file path).",
                        "text": "Initial text.",
                        "language": "Language. If missing, it is inferred from `path`.",
                        "markers": '`{line: "created" | "modified" | "deleted"}`.',
                        "on_cursor": "Callable that receives `(line, column)`.",
                        "font_size": "Font size (defaults to the theme's).",
                        "font": 'Typeface: `"mono"` by default; `"sans"` makes a multi-line text box, like a chat\'s message box.',
                        "line_height": "Line height.",
                        "gutter": "Shows line numbers.",
                        "wrap": "Line wrapping.",
                        "annotations": '`{line: "text"}` or `{line: ("text", color)}`: virtual text at the end of the line (code lens, diagnostics).',
                        "show_whitespace": "Draws spaces as `·` and tabs as `→`.",
                        "tab_size": "Tab inserts spaces up to the next multiple; Enter keeps the indentation (one more level after `:`); Backspace removes a level.",
                        "hard_tabs": "With `tab_size`: Tab, Enter and indent (Ctrl+]) use tab characters instead of spaces.",
                        "backspace_unindent": "With `tab_size`: Backspace in leading spaces removes a whole level (`False`: one space).",
                        "repeat_delay": "Milliseconds Backspace and Delete wait, held down, before repeating (`None`: the system's).",
                        "repeat_rate": "Deletions per second at most while Backspace or Delete is held down (`None`: the system's pace).",
                        "capture_keys": 'Keys the editor leaves to the app\'s `on_key` (`"up"`, `"enter"`…), e.g. while a completion list is open.',
                        "auto_close": "Closes brackets and quotes as you type (and wraps the selection).",
                        "folding": "Fold chevrons in the gutter; Ctrl+Shift+[ folds and Ctrl+Shift+] unfolds.",
                        "minimap": "`True` (or a width in pixels) shows a minimap on the right.",
                        "cursor_shape": '`"bar"`, `"block"`, `"underline"` or `"hollow"`.',
                        "cursor_blink": "Whether the cursor blinks.",
                        "cursor_width": "Width of the bar cursor.",
                        "cursor_color": "Cursor color (the theme's player color by default).",
                        "on_zoom": "Callable that receives `1`, `-1` or `0` for Ctrl+= / Ctrl+- / Ctrl+0 and Ctrl+wheel.",
                        "on_action": "Callable that receives the name of each editor action that runs (`\"undo\"`, `\"select_next\"`…), e.g. to count them.",
                        "on_paste": "Called after Ctrl+V (Cmd+V, Shift+Insert) pastes the clipboard's text, if it holds any: a chat box reads an image from the clipboard with `Command.paste_image`.",
                        "highlights": "Ranges painted behind the text in the theme's search color: `[(line, column, end_line, end_column)]`, from 1, with exclusive ends.",
                        "match_brackets": "Outlines the bracket that matches the one next to the cursor (Ctrl+M jumps to it).",
                        "selection_highlight": "Highlights the other occurrences of the selected text (Ctrl+D adds the next one as a cursor).",
                        "keymap": 'Zed-style `{binding: action}` dict (`{"ctrl-shift-d": "duplicate_line_down"}`); `None` as the action removes a default key. Build it from per-action overrides with `pyzed.ui.editor.keymap_for`.',
                        "scrollbar": '`False` hides the scrollbars.',
                        "readonly": '`True` lets the text be selected and copied but not changed (a log, a traceback).',
                        "on_hover": "Callable that receives `{line, column, start, end, x, y, height}` (the word under the mouse, from 1, and its place in the editor) after the mouse rests on it, and `None` when it leaves (hover cards).",
                        "hover_delay": "Milliseconds the mouse rests on a word before `on_hover` is called.",
                        "sticky_scroll": "How many lines of the enclosing blocks (`class`, `def`, `if`…) stay pinned at the top while scrolling (`0`: none).",
                        "indent_guides": '`True` draws a thin line at each level of indentation (the one of the block around the cursor stands out); `"rainbow"` gives each depth its own color.',
                        "diagnostics": 'Problems as 1-based `(line, column, end_line, end_column, severity)` (`"error"`, `"warning"`, `"info"`, `"hint"` or LSP\'s 1–4): marked in the minimap and underlined with a wavy line.',
                        "diagnostic_underlines": "`False` leaves out the wavy underlines (the minimap still marks the problems).",
                        "hover_keys": "Keys that leave the hover card open instead of hiding it (Ctrl+Space to show more).",
                        "vim": "`True` edits like Vim (Zed's `vim_mode`): Normal, Insert and Visual modes; `on_action` hears the mode and what Vim asks of the app.",
                    },
                },
                "pyzed.ui.language_token": {
                    "desc": 'Returns the highlighter language token for a path (`"main.rs"` → `"rs"`).',
                },
                "pyzed.ui.terminal": {
                    "desc": "A read-only terminal view with ANSI colors. It stays scrolled to the end.",
                    "params": {"lines": "Text with ANSI escapes, or a list of lines of `(text, color)` segments.", "font_size": "Font size."},
                },
                "pyzed.ui.ansi": {
                    "desc": "Converts text with ANSI colors into lines of `(text, color_name)` segments.",
                    "params": {"text": "Text with ANSI escapes."},
                },
            }),
        ],
    },
    # --------------------------------------------------------------- Theme
    {
        "slug": "theme",
        "title": "Themes",
        "description": "API reference for pyzed Theme: the built-in themes, color tokens, deriving custom themes and color utilities for Python GUIs.",
        "order": 5,
        "intro": """
            See the [theming](/pyzed/theming/themes/) guide for the list of tokens and how to create your own.
        """,
        "sections": [
            ("Theme", {
                "pyzed.Theme": {
                    "desc": "A theme: an immutable dataclass with color tokens (surfaces, borders, elements, text, status, editor, syntax, collaborator and ANSI colors) and metrics (`radius`, `radius_sm`, `ui_font_size`, `buffer_font_size`). The `is_dark` property tells whether it is dark.",
                    "no_signature": True,
                },
                "pyzed.Theme.derive": {
                    "desc": "Returns a copy with some tokens changed. The `syntax` and `ansi` dicts are merged instead of replaced.",
                    "params": {"changes": "Tokens to change."},
                    "example": 'ocean = pz.themes.ONE_DARK.derive(name="Ocean", accent="#4fb3ff", syntax={"keyword": "#ff79c6"})',
                },
                "pyzed.Theme.color": {
                    "desc": 'Resolves a token (`"accent"`, `"text_muted"`…) to its color. Hex colors and `"transparent"` pass through unchanged. Short names (`"muted"`, `"primary"`, `"danger"`…), Zed\'s names (`"text.muted"`) and the terminal colors (`"red"`…) work too; anything else raises `ValueError`.',
                    "params": {"name": "Token or color."},
                },
                "pyzed.Theme.find_color": {
                    "desc": "Like `color`, but returns `None` for a name the theme does not know instead of raising.",
                    "params": {"name": "Token or color."},
                },
                "pyzed.Theme.tokens": {"desc": "All tokens as a dict."},
                "pyzed.Theme.syntax_scopes": {"desc": "Maps the theme's syntax tokens to TextMate scopes for the highlighter."},
                "pyzed.Theme.palette": {"desc": "The base palette passed to Iced for its internal styles. Internal use."},
            }),
            ("Built-in themes", {
                "pyzed.themes": {
                    "desc": "Namespace with the built-in themes: `themes.ONE_DARK`, `themes.ONE_LIGHT` and `themes.GRUVBOX_DARK`.",
                    "no_signature": True,
                },
                "pyzed.themes.all": {"desc": "List of all built-in themes."},
            }),
            ("Utilities (pyzed.theme)", {
                "pyzed.theme.current": {"desc": "The theme components use when no `theme=` is passed."},
                "pyzed.theme.use": {"desc": "Changes the current theme. `App` does this before every `view()`, so you normally don't need it.", "params": {"theme": "The theme."}},
                "pyzed.theme.alpha": {
                    "desc": "Returns `color` with its opacity multiplied by `value`.",
                    "params": {"color": "Hex color.", "value": "Factor from 0 to 1."},
                    "example": 'pz.theme.alpha("#74ade8", 0.2)  # "#74ade833"',
                },
                "pyzed.theme.mix": {
                    "desc": "Mixes two colors: `amount=0` is `a` and `amount=1` is `b`.",
                    "params": {"a": "First color.", "b": "Second color.", "amount": "Proportion of `b`."},
                },
            }),
        ],
    },
    # --------------------------------------------------------------- Icons
    {
        "slug": "icons",
        "title": "Icons",
        "description": "API reference for pyzed.icons: the bundled Lucide icon set, icon names and file-type icon utilities for Python desktop interfaces.",
        "order": 6,
        "intro": """
            Pyzed bundles the [Lucide](https://lucide.dev) font (ISC license) with about 2000 icons.
            Search names with `pyzed icons <filter>` or on the Lucide website.
        """,
        "sections": [
            ("pyzed.icons", {
                "pyzed.icons.icon": {
                    "desc": "An icon widget. Also available as `pyzed.icon`.",
                    "params": {"name": "Icon name.", "size": "Size.", "color": "Color (defaults to the text color)."},
                },
                "pyzed.icons.glyph": {
                    "desc": 'Returns an icon\'s character, to use in any text with `font="icons"`. Raises `ValueError` if it doesn\'t exist.',
                    "params": {"name": "Icon name."},
                },
                "pyzed.icons.names": {"desc": "Sorted list of all icon names."},
                "pyzed.icons.search": {
                    "desc": 'Icons matching a search by name and tag, best first: exact names, then names that start with the query, names with every word and icons found by their tags (`search("person")` finds `user`).',
                    "params": {"query": "Words that must all appear in the name or the tags.", "among": "Only search these names (default: every icon)."},
                    "example": 'icons.search("arrow up")[:3]  # ["arrow-up", "arrow-up-01", "arrow-up-10"]',
                },
                "pyzed.icons.tags": {"desc": 'The search tags of an icon, from Lucide (`tags("user")` is `["person", "account", "contact"]`).',
                                     "params": {"name": "Icon name."}},
                "pyzed.icons.category": {"desc": "The icons of a category of `CATEGORIES`, sorted. An icon can be in several.",
                                         "params": {"key": 'A key of `CATEGORIES` (`"arrows"`, `"files"`, `"people"`...).', "among": "Only look at these names."}},
                "pyzed.icons.CATEGORIES": {"desc": "Groups for browsing icons (arrows, text, files, layout, media, communication, people, devices, development, shapes, weather, commerce, maps, status), each with the words of names and tags that put an icon in it.", "no_signature": True},
                "pyzed.icons.for_file": {
                    "desc": 'Returns `(icon, color_or_None)` for a file name, as in the project panel of a code editor.',
                    "params": {"name": "File name."},
                },
                "pyzed.icons.language_for": {
                    "desc": 'Human-readable language name of a file (`"main.py"` → `"Python"`), handy for the status bar.',
                    "params": {"name": "File name."},
                },
            }),
        ],
    },
]


# ---------------------------------------------------------------------------
# 0.2: multi-window, async, new widgets and components
# ---------------------------------------------------------------------------

COMMON.update({
    "font": "Font of the span or text (family name, e.g. `\"IBM Plex Mono\"`).",
    "weight": "Font weight: `\"normal\"`, `\"medium\"`, `\"semibold\"` or `\"bold\"`.",
    "italic": "If `True`, the span is drawn in italics.",
    "wrap": "Line wrapping / moves children to a new row when they don't fit.",
    "line_spacing": "Space between rows when `wrap=True`.",
    "gradient": "Linear background gradient: `(angle, [colors])` or `(angle, [(position, color), ...])`.",
    "on_scroll": "Called on scroll.",
    "on_move": "Called with `(x, y)` when the mouse moves.",
    "on_middle_press": "Middle-button click.",
    "on_middle_release": "Middle button released (pan gestures, for example).",
    "on_release": "Called on release.",
    "vertical": "Vertical orientation.",
    "content_fit": '`"contain"`, `"cover"`, `"fill"`, `"none"` or `"scale-down"`.',
    "opacity": "Opacity from 0 to 1.",
    "rotation": "Rotation in degrees.",
    "active_line": "Background color of the cursor line.",
    "scrollbar_color": "Scrollbar color.",
    "key": "Key that identifies the subscription (defaults to the message or the function).",
    "filter": '`"linear"` (smooth) or `"nearest"` (crisp pixels, for pixel art).',
    "source": "File path, `bytes` of the encoded file, or raw RGBA pixels with `size=(width, height)`.",
    "description": "Secondary text.",
    "options": "List of options.",
    "on_menu": "Message or callable for the menu button.",
    "handle": "Width of the draggable area.",
    "text_size": "Text size.",
})


def _page(slug):
    return next(p for p in PAGES if p["slug"] == slug)


def _section(slug, title, items, before=None):
    page = _page(slug)
    sections = page["sections"]
    for i, (name, existing) in enumerate(sections):
        if name == title:
            existing.update(items)
            return
    index = next((i for i, (n, _) in enumerate(sections) if n == before), len(sections))
    sections.insert(index, (title, items))


# -- App, windows and async ------------------------------------------------
_page("app")["intro"] += """

See also [multiple windows](/pyzed/guides/windows/) and [async and subscriptions](/pyzed/guides/async/).
"""
_page("app")["sections"][0][1]["pyzed.App"]["desc"] = """
Base class for applications (Elm architecture, like Iced). It is also the **main
window**, so it inherits everything from [`Window`](#window). Override `view()` and, if you use
messages, `update(message)`. State lives in instance attributes.

| Class attribute | Default | Description |
| --- | --- | --- |
| `title` | `"Pyzed"` | Window title. Can be a callable (or property) that returns the text. |
| `size` | `(1280, 800)` | Initial window size. |
| `font_size` | `14` | Default text size. |
| `theme` | `themes.PYZED_DARK` | A `Theme`, the name of a registered theme or `themes.auto(light, dark)`. Change it at any time. |
| `style` | `None` | The global style: a `pz.Style` for the whole window. Its text color, size, background, border color and radius become theme tokens. See [Styles](/pyzed/theming/styles/#the-global-style). |
| `system_dark` | `True` | Whether the system is in dark mode (updated by the runtime). |
| `tab_focus` | `True` | Tab and Shift+Tab move the focus between the fields of the window. See [Accessibility](/pyzed/guides/accessibility/). |
| `arrow_focus` | `False` | The arrow keys no control used move the focus to the nearest control that way (remotes, rotary knobs). |
| `device` | `None` | The device profile: a name (`"touch"`, `"automotive"`, `"mobile"`, `"kiosk"`, `"tv"`) or a `pz.Device`. See [Devices](/pyzed/guides/devices/). |
| `splash` | `None` | A [`Splash`](#splash) window shown before the main window opens. |
| `rendering` | `None` | A [`Rendering`](#rendering): GPU or CPU, graphics API, GPU and vsync. `None` reads `[tool.pyzed.rendering]` of the project's `pyproject.toml`. |

The remaining window options (`min_size`, `resizable`, `decorations`, `icon`, `scale`…) are on `Window`.

| Method | Description |
| --- | --- |
| `view()` | Returns the widget tree. Called after every message. |
| `update(message)` | Receives messages. Can return a `Command`, a list of them, a coroutine, a generator (regular or async) or another message. |
| `on_start()` | Optional. Runs once at startup; can return a `Command` or a coroutine. |
| `on_key(combo)` | Optional. Receives every key as `"ctrl-shift-p"`, `"escape"`, `"up"`… Return `pz.UNCHANGED` for the keys that change nothing. |
| `on_key_up(key)` | Optional. Receives key releases by name (`"left"`, `"space"`). |
| `subscriptions()` | Optional. Returns the active subscriptions (`pz.every`, `pz.listen`). Re-evaluated after every `update`. |
| `resolved_theme()` | The concrete `Theme` in use (resolves names and `themes.auto`). |
| `run()` | Opens the window and blocks until the app exits. |
| `screenshot(path, *, size=None, scale=2.0, wait=0.1)` | Renders the current state to a PNG without a window. |

If `view()` raises an exception, the window shows the traceback instead of closing.
"""
_section("app", "Windows", {
    "pyzed.Window": {
        "desc": """
An extra window with its own `view()`, title, size and theme. Open it by returning
`window.open()` (or `Command.open_window(window)`). Inside it, `self.app` is the app, so
windows share state; the messages it produces go to its `update()`, which by default
forwards them to `app.update()`.

| Attribute | Default | Description |
| --- | --- | --- |
| `title` | `"Pyzed"` | Text or callable. |
| `size` | `(800, 600)` | Initial size. |
| `min_size`, `max_size` | `None` | Size limits. |
| `position` | `None` | `"center"` or `(x, y)`. |
| `resizable` | `True` | Whether it can be resized. |
| `decorations` | `True` | `False` removes the system frame (custom title bar with `drag()`). |
| `transparent`, `maximized`, `fullscreen` | `False` | Initial state. `fullscreen = "exclusive"` takes the screen over with its own video mode (Windows, X11, macOS). |
| `monitor` | `None` | The screen it opens on: an index of `pz.monitors()`. |
| `always_on_top`, `always_on_bottom` | `False` | `True` keeps it above (or below) the other windows. |
| `closable`, `minimizable` | `True` | `False` removes those buttons. |
| `skip_taskbar` | `False` | Leaves it out of the taskbar (Windows). |
| `hide_cursor` | `False` | Hides the pointer over it (touch panels). |
| `kiosk` | `False` | Fullscreen, no frame or buttons, above the rest, and the user cannot close it. See [Screens and kiosks](/pyzed/guides/windows/#screens-and-kiosks). |
| `design_size`, `stretch` | `None`, `"expand"` | Lays the view out for `design_size` and scales it to the window: `"expand"` grows into the space left, `"fit"` keeps the design centered. See [Design resolution](/pyzed/guides/devices/#design-resolution). |
| `scale` | `1.0` | UI scale. |
| `theme` | `None` | Its own theme; `None` uses the app's. |
| `style` | `None` | Its own global style; `None` uses the app's. |
| `icon` | `None` | The window's icon (title bar, taskbar): a path to an image or its bytes. Set it on `pz.Window` to give every window the same one. See [Icons and metadata](/pyzed/packaging/icons-metadata/#the-window-icon). |
| `app_id` | `None` | Linux: the app id the desktop matches with a `.desktop` file (`com.acme.shop`). |
| `app` | — | The app that owns the window (assigned when it opens). |
| `window_size` | — | Current size in logical pixels (updated by the runtime). |
| `window_position` | — | Where the window is on the screen, its outer top-left corner (updated by the runtime; `None` on Wayland). |
| `isolated` | `False` | `True` promises that only its own messages change what it shows: messages from other windows and the app's timers skip its `view()`, layout and redraw. See [Many windows](/pyzed/guides/performance/#many-windows). |
| `direction` | `None` | Writing direction: `"ltr"`, `"rtl"` (Arabic, Hebrew...), `"auto"` (from the `pz.i18n` language) or `None` for the app's, then `pz.set_direction`'s. `set_direction()` changes it. See [Right to left](/pyzed/guides/rtl/). |

| Method | Description |
| --- | --- |
| `view()` | Required. Returns the window's widget tree. |
| `update(message)` | Receives the window's messages (by default forwards them to the app). |
| `open()` / `close()` / `drag()` | Commands to open it, close it or start moving it. |
| `is_open` | Whether it is open. |
| `resolved_theme()` | The concrete `Theme` it uses. |
| `on_open()` | When it opens. |
| `on_close()` | When the user asks to close it; return `False` to prevent it. |
| `on_resize(width, height)` | When it is resized. |
| `on_key(combo)`, `subscriptions()` | As in `App`. |
| `refresh()` | Draws an `isolated` window again on the next update (safe from any thread). |
| `set_fullscreen(fullscreen=True, monitor=None, exclusive=False)`, `set_window_level(level)` | Commands for fullscreen (on a screen, maybe exclusive) and for staying above or below the others. |
| `on_file_hover(path)`, `on_file_drop(path)`, `on_file_leave()` | Files dragged from the system over the window, dropped on it (once per file) or taken away. By default they go to the `ui.DropZone` they land on. |
""",
        "no_signature": True,
    },
    "pyzed.Splash": {
        "desc": "A splash screen: a frameless window with an image, centered on the screen, shown while the app starts. Give it to `App.splash`; it stays up for `duration` seconds at least, then the main window opens and the splash closes. See [Splash screen](/pyzed/packaging/build/#splash-screen).",
        "params": {
            "image": "Path to the picture (PNG, JPEG...) or its bytes.",
            "duration": "Seconds it stays up, at least.",
            "size": "Window size; default: the image's, scaled down to fit 900 × 600.",
            "text": "Text written over the bottom of the image (for example `\"Loading…\"`).",
            "color": "Color of the text.",
            "background": "Color behind the image (for pictures with transparency).",
            "title": "Window title (the taskbar shows it).",
            "icon": "Window icon.",
        },
        "example": """
            class Shop(pz.App):
                splash = pz.Splash("assets/splash.png", duration=1.5, text="Loading…")
        """,
    },
    "pyzed.Rendering": {
        "desc": "How the app draws its windows: on the GPU or the CPU, which graphics API and GPU, vsync, antialiasing and frame rate limits. Each field is `\"auto\"` by default (Pyzed decides). Give it to `App.rendering`, or set the same keys in `[tool.pyzed.rendering]` of the project's `pyproject.toml`, which `pz.run`, the designer and `pyzed build` read. See [Rendering](/pyzed/editor/settings/#rendering).",
        "params": {
            "renderer": "`\"auto\"`, `\"gpu\"` (needed by shaders) or `\"cpu\"` (tiny-skia: starts faster, less memory, works everywhere).",
            "gpu_api": "`\"auto\"`, `\"vulkan\"`, `\"metal\"`, `\"dx12\"` or `\"gl\"`.",
            "power": "`\"auto\"`, `\"high\"` (the dedicated GPU) or `\"low\"` (the integrated one, saves battery).",
            "vsync": "`\"auto\"`, `\"on\"` (no tearing) or `\"off\"` (draws as fast as it can).",
            "present": "How frames reach the screen, winning over `vsync`: `\"auto\"`, `\"fifo\"` (least power), `\"fifo_relaxed\"`, `\"mailbox\"` (low latency without tearing) or `\"immediate\"` (lowest latency, may tear).",
            "antialiasing": "Edges of canvas drawings, charts and curves: `\"auto\"` (4x), `\"off\"`, `\"2x\"`, `\"4x\"`, `\"8x\"` or `\"16x\"`.",
            "frame_latency": "Frames the GPU may prepare ahead: `\"auto\"` (1, answers input soonest), `\"1\"`, `\"2\"` or `\"3\"`.",
            "memory": "`\"auto\"` (low), `\"low\"` or `\"performance\"`: how the GPU renderer allocates memory.",
            "gpu": "Part of the name of the GPU to use (`\"nvidia\"`, `\"intel\"`); `\"\"` lets `power` decide.",
            "max_fps": "The most frames per second animations draw (`0` follows the screen). Input and new content are drawn at once.",
            "background_fps": "The same for windows without the focus: `0` pauses their animations, `None` uses `max_fps`.",
        },
        "example": """
            class Game(pz.App):
                rendering = pz.Rendering(renderer="gpu", vsync="off")

            class Kiosk(pz.App):
                rendering = pz.Rendering(max_fps=30, background_fps=0, antialiasing="off")
        """,
    },
    "pyzed.safe_area": {
        "desc": "The parts of the screen the system draws over, in logical pixels: `(top, right, bottom, left)`. On Android: the status and navigation bars, the camera cutout and the soft keyboard while it is open; zeros on a desktop. Windows keep clear of them unless `safe_area = False`.",
    },
    "pyzed.monitors": {
        "desc": "The connected screens as a list of `pz.Monitor`: `index`, `name`, `x`, `y`, `width`, `height` (logical pixels on the desktop), `scale`, `refresh_rate` in hertz and `primary`. Read when a window opens (empty before the first one) and by `Command.list_monitors`.",
        "example": """
            class Rear(pz.Window):
                monitor = 1
                fullscreen = True

            def on_start(self):
                if len(pz.monitors()) > 1:
                    return Rear().open()
        """,
    },
    "pyzed.Monitor": {
        "desc": "A screen from `pz.monitors()`. `size` and `position` give `(width, height)` and `(x, y)`.",
        "no_signature": True,
    },
    "pyzed.Device": {
        "desc": "A device profile: how the device is used (touch, pointer, arrow keys) and drawn on (scale, design size, quality). Pyzed fills in the window and rendering options the app leaves at their defaults. See [Devices](/pyzed/guides/devices/).",
        "params": {
            "name": "Its name, for `pz.media(\"device: ...\")`.",
            "touch": "Touched more than clicked: `pz.media(\"pointer: coarse\")` is true.",
            "pointer": "`False` hides the pointer over the windows.",
            "kiosk": "The main window opens as a kiosk.",
            "fullscreen": "The main window opens fullscreen.",
            "arrow_focus": "The arrow keys move the focus.",
            "scale": "Interface scale of the windows that leave `scale` at 1.",
            "min_target": "The smallest comfortable control in logical pixels.",
            "design_size": "The window size the app was designed for.",
            "stretch": '`"expand"`, `"fit"` or `"none"`.',
            "quality": '`"high"`, `"medium"` or `"low"`: rendering defaults.',
            "reduced_motion": "`True` turns animations off, `None` follows the system.",
            "rendering": "`pz.Rendering` fields on top of the quality level.",
        },
        "example": """
            class Panel(pz.App):
                device = pz.Device("panel", touch=True, kiosk=True, quality="low")
        """,
    },
    "pyzed.device": {
        "desc": "The device profile the app runs with (`desktop` before `pz.run` picks one).",
        "example": """
            if pz.device().touch:
                padding = 20
        """,
    },
    "pyzed.set_device": {
        "desc": "Uses a profile from now on (a name or a `pz.Device`; `None` picks one again as `pz.run` does) and returns it.",
        "params": {"choice": "A profile name or a `pz.Device`."},
    },
    "pyzed.background": {
        "desc": "Makes a function return a command that runs it off the UI thread: on a worker thread (an `async def` on Pyzed's asyncio loop) or, with `process=True`, in another process. The result reaches `then` on the UI thread. See [Off the UI thread](/pyzed/guides/async/#off-the-ui-thread-pzbackground).",
        "params": {
            "function": "The function (used as `@pz.background` or `@pz.background(...)`).",
            "then": "A callable, or the name of a method of the same object, that gets the result (each value of a generator); without it the result goes to `update`.",
            "latest": "`True` delivers only the newest call's result (searches as you type).",
            "process": "`True` runs it in a worker process, for CPU-heavy pure Python: a function at the top of a module, with picklable arguments and result.",
        },
        "example": """
            @pz.background(then="show", latest=True)
            def search(self, text):
                return database.find(text)
        """,
    },
    "pyzed.renderer_info": {
        "desc": "The GPU and the graphics API drawing the windows, like `(\"NVIDIA GeForce RTX 4060\", \"Vulkan\")`, or `(\"CPU\", \"tiny-skia\")` with the CPU renderer; `None` until the first window is open.",
        "example": """
            def on_start(self):
                print(pz.renderer_info())
        """,
    },
})
_section("app", "Async and subscriptions", {
    "pyzed.every": {
        "desc": "A subscription that sends `message` to `update` every `seconds` seconds (like Iced's `time::every`). If `message` is a callable, it is called. Return it from `subscriptions()`.",
        "params": {"seconds": "Interval in seconds (greater than 0)."},
        "example": """
            def subscriptions(self):
                return [pz.every(1, "tick")] if self.running else []
        """,
    },
    "pyzed.listen": {
        "desc": "A subscription that runs `function()` (a generator or async generator) while it is active and sends every value it yields to `update`. Ideal for websockets and streams.",
        "params": {"function": "Generator function (regular or `async def`)."},
        "example": """
            async def feed():
                async for message in websocket:
                    yield message

            def subscriptions(self):
                return [pz.listen(feed)]
        """,
    },
    "pyzed.frames": {
        "desc": "A subscription that calls `callback(dt)` once per displayed frame (in sync with the screen, usually 60 times a second), with `dt` the seconds since the previous frame (at most 0.25). Made for games and simulations: move things by `speed * dt`. See [Making games](/pyzed/games/).",
        "params": {"callback": "Callable that receives `dt` (a `float`).",
                   "max_fps": "Highest rate where the display does not wait for vsync (software rendering). Default 240."},
        "example": """
            def subscriptions(self):
                return [] if self.paused else [pz.frames(self.tick)]

            def tick(self, dt):
                self.x += game.axis("left", "right") * 300 * dt
        """,
    },
    "pyzed.pressed": {
        "desc": "The keys held down right now, as a `frozenset` of names without modifiers (`\"left\"`, `\"space\"`, `\"a\"`…). Empty when no window is open. Poll it every frame for continuous movement; `on_key` is for one-off presses.",
    },
    "pyzed.is_pressed": {
        "desc": "Whether any of `keys` is held down. `held` replaces `pressed()` (handy in tests).",
        "params": {"keys": "Key names, such as `\"left\"`, `\"a\"`.", "held": "Optional set of keys to use instead of `pressed()`."},
        "example": """
            if pz.is_pressed("space") and self.cooldown <= 0:
                self.fire()
        """,
    },
    "pyzed.Subscription": {"desc": "What `every` and `listen` return. It is identified by its `key`: as long as `subscriptions()` keeps returning one with the same key, it keeps running; when it disappears, it stops.", "no_signature": True},
    "pyzed.spawn": {
        "desc": "Schedules a coroutine on Pyzed's asyncio loop without waiting for its result and returns a `concurrent.futures.Future`. To receive the result in the UI, return the coroutine from `update` or use `Command.perform`.",
        "params": {"awaitable": "The coroutine."},
    },
    "pyzed.asyncio_loop": {"desc": "The asyncio loop (on a background thread) where Pyzed runs every coroutine. It starts the first time it is used."},
})

# -- Command ---------------------------------------------------------------------
_win = "The window (`pz.Window`). Without it, the one that produced the message."
_page("command")["sections"][0][1].update({
    "pyzed.Command.scroll_to": {
        "desc": "Scrolls the `scrollable` with that `id` to an absolute position in pixels.",
        "params": {"id": "The scrollable's `id`.", "x": "Horizontal offset.", "y": "Vertical offset."},
    },
    "pyzed.Command.copy": {"desc": "Copies `text` to the system clipboard.", "params": {"text": "The text."}},
    "pyzed.Command.paste": {"desc": "Reads the clipboard and calls `then(text)` (empty string if it is empty).", "params": {"then": "Callable that receives the text."}},
    "pyzed.Command.paste_image": {"desc": "Reads an image from the clipboard (a screenshot, a copied picture) and calls `then(png)` with its PNG bytes, or `then(None)` when the clipboard holds no image.", "params": {"then": "Callable that receives the PNG bytes or `None`."}},
    "pyzed.Command.capture_window": {"desc": "Captures what the window shows and calls `then(png)` with its PNG bytes (`then(None)` when it could not be captured). The app draws the window again into an image, so it works the same on every system, even when other windows cover it.", "params": {"then": "Callable that receives the PNG bytes or `None`.", "window": "The window (default: the current one)."}},
    "pyzed.Command.pick_files": {"desc": "Opens the system's file dialog and calls `then(paths)` with the chosen paths (an empty list when it is cancelled).", "params": {"then": "Callable that receives the list of paths.", "title": "The dialog's title.", "filters": "A list of `(name, extensions)` pairs, like `[(\"Images\", [\"png\", \"jpg\"])]`.", "directory": "The folder it opens in.", "multiple": "`False` picks a single file.", "folder": "`True` picks folders instead of files."}},
})
_page("command")["sections"][0][1]["pyzed.Command.perform"]["desc"] = (
    "Runs `function()` in the background and delivers the result to `then(result)` on the UI "
    "thread. `function` can be regular (runs on a thread) or `async def` (runs on Pyzed's asyncio "
    "loop). If it returns a generator (regular or async), `then` is called with each value. It also accepts "
    "an already created coroutine or generator (`fetch(url)` instead of `fetch`). Without `then`, results go to "
    "`update`. If `function` raises, the error is printed."
)
_section("command", "Windows and clipboard", {
    "pyzed.Command.open_window": {"desc": "Opens a new window for that `pz.Window` instance.", "params": {"window": "The window."}},
    "pyzed.Command.close_window": {"desc": "Closes the window.", "params": {"window": _win}},
    "pyzed.Command.drag_window": {"desc": "Starts moving the window with the mouse (use it when a custom title bar is pressed).", "params": {"window": _win}},
    "pyzed.Command.minimize_window": {"desc": "Minimizes the window.", "params": {"window": _win}},
    "pyzed.Command.toggle_maximize_window": {"desc": "Maximizes the window, or restores it if it already is.", "params": {"window": _win}},
    "pyzed.Command.maximize_window": {"desc": "Maximizes the window, or restores it with `maximized=False`.", "params": {"maximized": "`False` restores it.", "window": _win}},
    "pyzed.Command.drag_resize_window": {"desc": "Starts resizing the window with the mouse from an edge or corner (for windows without system decorations; `ui.window_frame` and `pz.window_edges` already do it).", "params": {"direction": '`"n"`, `"s"`, `"e"`, `"w"`, `"ne"`, `"nw"`, `"se"` or `"sw"`.', "window": _win}},
    "pyzed.Command.show_window_menu": {"desc": "Shows the system\'s window menu (move, size, close…) under the pointer. Only Windows has one.", "params": {"window": _win}},
    "pyzed.Command.set_fullscreen": {"desc": "Enters or leaves fullscreen, on a chosen screen and maybe exclusive. See [Screens and kiosks](/pyzed/guides/windows/#screens-and-kiosks).", "params": {"fullscreen": "`True` for fullscreen, `False` back to a window.", "window": _win, "monitor": "An index of `pz.monitors()`; `None` keeps the current screen.", "exclusive": "`True` takes the screen over with its own video mode (lower latency on Windows and X11; Wayland keeps a borderless window)."}},
    "pyzed.Command.set_window_level": {"desc": "Keeps the window above or below the others.", "params": {"level": '`"top"`, `"bottom"` or `"normal"`.', "window": _win}},
    "pyzed.Command.hide_cursor": {"desc": "Hides the pointer over the window whatever the widgets ask (touch panels, kiosks).", "params": {"hidden": "`False` shows it again.", "window": _win}},
    "pyzed.Command.list_monitors": {"desc": "Asks the system for its screens and calls `then(monitors)` with a list of `pz.Monitor` (also kept for `pz.monitors()`).", "params": {"then": "Called with the list."}},
    "pyzed.Command.resize_window": {"desc": "Resizes the window (logical pixels).", "params": {"width": "Width.", "height": "Height.", "window": _win}},
    "pyzed.Command.move_window": {"desc": "Moves the window to a position on the screen.", "params": {"x": "Horizontal position.", "y": "Vertical position.", "window": _win}},
    "pyzed.Command.focus_window": {"desc": "Brings the window to the front and focuses it.", "params": {"window": _win}},
})

# -- Widgets ----------------------------------------------------------------------
_w = _page("widgets")["sections"]
dict(_w)["Layout"].update({
    "pyzed.grid": {
        "desc": "Lays out its children in a grid. With `columns=3` the columns are equal (or `max_width` fits as many as possible). With track lists (`columns=[200, \"1fr\", \"auto\"]`, `rows=...`) it works like a CSS grid: numbers are pixels, `\"auto\"` fits the content and `\"<n>fr\"` shares the space left. Wrap children in `pz.cell` to place them and make them span; the rest fill the free cells row by row. See [Layout](/pyzed/guides/layout/#grids).",
        "params": {
            "columns": "Number of equal columns, or tracks: a list (`[200, \"1fr\", \"auto\"]`) or a string (`\"200 1fr auto\"`).",
            "rows": "Row tracks, like `columns`. Rows beyond the list are `\"auto\"`.",
            "spacing": "Space between cells.", "row_spacing": "Space between rows, if different.",
            "height": "With `columns=<int>`: height of each row. With tracks: the grid's height.",
            "width": "With `columns=<int>`: pixels. With tracks: the grid's width (default `\"fill\"`).",
            "aspect_ratio": "Keeps cells at this width/height ratio (`columns=<int>` only).",
            "max_width": "Fits as many columns of at most this width as possible (`columns=<int>` only).",
            "padding": "Space around the cells.",
            "align_x": "Horizontal alignment of items in their cells: `\"start\"`, `\"center\"`, `\"end\"`.",
            "align_y": "Vertical alignment of items in their cells.",
        },
        "example": """
            pz.grid([pz.cell(header, column=0, row=0, column_span=2), sidebar, content],
                    columns=[200, "1fr"], rows=[48, "1fr"], spacing=8, height="fill")
        """,
    },
    "pyzed.cell": {
        "desc": "Places a child in a track grid: its column and row (from 0) and how many it spans. Children without a cell fill the free cells row by row. Outside a grid it is just the child.",
        "params": {
            "content": "The widget.", "column": "Column index (from 0).", "row": "Row index (from 0).",
            "column_span": "Columns it covers.", "row_span": "Rows it covers.",
            "align_x": "Horizontal alignment in the cell.", "align_y": "Vertical alignment in the cell.",
        },
        "example": 'pz.cell(ui.button("Save"), column=2, row=3, align_x="end")',
    },
    "pyzed.box": {
        "desc": "A container for anything, like an HTML `div`: it lays out its children (`display` `\"block\"`, `\"flex\"`, `\"grid\"` or `\"stack\"`) and takes every style property, stylesheet classes and an id. Children styled with `position=\"absolute\"` are placed by `top`/`right`/`bottom`/`left` above the rest. See [Boxes](/pyzed/guides/layout/#boxes).",
        "params": {
            "children": "The widgets, one by one or in lists. `None` and `False` are skipped.",
            "display": "`\"block\"` (one under another, as wide as the box), `\"flex\"`, `\"grid\"` or `\"stack\"`.",
            "direction": "With `display=\"flex\"`: `\"row\"` or `\"column\"`.",
            "gap": "Space between children.", "wrap": "With `\"flex\"` rows: wraps onto new lines.",
            "justify": "With `\"flex\"`: `\"start\"`, `\"center\"`, `\"end\"`, `\"between\"`, `\"around\"` or `\"evenly\"`.",
            "align": "`\"start\"`, `\"center\"`, `\"end\"` or `\"stretch\"` (the default for `\"block\"`).",
            "columns": "With `\"grid\"`: a count of equal columns or tracks (`\"200 1fr auto\"`).",
            "rows": "With `\"grid\"`: row tracks.",
            "overflow": "`\"visible\"`, `\"hidden\"`, `\"scroll\"`, `\"scroll_x\"` or `\"scroll_y\"`.",
            "class_": "Stylesheet classes (`\"card selected\"` or a list).", "id": "The id for `#id` rules.",
            "style": "A `pz.Style`, dict or style name.", "props": "Style properties, on top of the rest.",
        },
        "example": 'pz.box(title, pz.box(cancel, save, display="flex", justify="end", gap=8), class_="card", gap=12)',
    },
    "pyzed.flex": {
        "desc": "Lays children out along one axis, like CSS flexbox, with `justify` on the main axis and `align` on the cross axis. Use `pz.flex_item` to make a child grow or give it a fixed size.",
        "params": {
            "children": "The widgets, or `pz.flex_item(...)` for children with their own sizing.",
            "direction": "`\"row\"` or `\"column\"`.",
            "justify": "`\"start\"`, `\"center\"`, `\"end\"`, `\"between\"`, `\"around\"` or `\"evenly\"`. No effect when a child grows.",
            "align": "Cross-axis alignment: `\"start\"`, `\"center\"` or `\"end\"`.",
            "gap": "Space between children.", "wrap": "Wraps onto new lines (rows with `justify=\"start\"` only).",
            "padding": "Space around the children.", "width": "Width.", "height": "Height.",
        },
        "example": 'pz.flex([logo, title, pz.flex_item(search, grow=1), avatar], justify="between", align="center", gap=8)',
    },
    "pyzed.flex_item": {
        "desc": "Sizes a child of `pz.flex`.",
        "params": {
            "content": "The widget.", "grow": "Share of the free space on the main axis (`0` keeps its natural size).",
            "basis": "A fixed main size in pixels, instead of growing.", "align": "Cross-axis alignment for this child.",
        },
    },
    "pyzed.anchor": {
        "desc": "Places a child of `pz.anchor_layout` at `x`, `y` with `width` and `height` (in the layout's design size) and says how it follows a resize.",
        "params": {
            "content": "The widget.", "x": "Left edge in the design size.", "y": "Top edge in the design size.",
            "width": "Width in the design size.", "height": "Height in the design size.",
            "anchor": "A preset of `pyzed.anchors.PRESETS` (`\"top_right\"`, `\"bottom_wide\"`, `\"center\"`, `\"full\"`...), words (`\"left right bottom\"`) or a tuple of edges.",
            "min_width": "Smallest width when it stretches (`0`: no limit).", "min_height": "Smallest height when it stretches.",
            "max_width": "Largest width when it stretches (`0`: no limit).", "max_height": "Largest height when it stretches.",
            "pivot": "`(x, y)` from `0` to `1`: the point that stays put when a limit stops it, and that `rotate` turns around.",
            "rotate": "Degrees clockwise.",
        },
        "example": 'pz.anchor(ui.button("Close", on_close), x=284, y=252, width=100, height=32, anchor="bottom_right")',
    },
    "pyzed.anchor_layout": {
        "desc": "Places children made with `pz.anchor` freely, like a designed form: when it is resized, each child keeps its distance to the edges it is anchored to, stretches between opposite ones and stays centered otherwise. Later children are drawn on top. See [Anchored layouts](/pyzed/guides/layout/#anchored-layouts).",
        "params": {"children": "Children made with `pz.anchor(...)` (`None` is skipped).",
                   "design": "`(width, height)` the children were laid out in; by default the smallest size that holds them.",
                   "width": "Width.", "height": "Height."},
        "example": """
            pz.anchor_layout([
                pz.anchor(ui.heading("Report"), x=16, y=12, width=368, height=28, anchor="top_wide"),
                pz.anchor(ui.button("Close", on_close), x=284, y=252, width=100, height=32, anchor="bottom_right"),
            ], design=(400, 300))
        """,
    },
    "pyzed.anchors.place": {
        "desc": "Where a box designed in a parent of size `design` goes in a parent of size `actual`, following its anchor, with size limits and a pivot. The math behind `pz.anchor_layout` and designed forms.",
        "params": {"rect": "`(x, y, width, height)` in the design size.", "anchor": "A preset, words or edges.",
                   "design": "The parent's design size.", "actual": "The parent's current size.",
                   "min_size": "`(width, height)` lower limits (`0`: none).", "max_size": "`(width, height)` upper limits (`0`: none).",
                   "pivot": "The point that stays put when a limit stops the box from stretching."},
        "example": 'anchors.place((20, 20, 100, 30), "top_right", design=(400, 300), actual=(600, 300))  # (220, 20, 100, 30)',
    },
    "pyzed.anchors.PRESETS": {"desc": "The 16 anchor presets by name (`top_left`, `top_center`, `top_right`, `top_wide`, `center_left`, `center`, `center_right`, `center_wide`, `bottom_left`, `bottom_center`, `bottom_right`, `bottom_wide`, `left_tall`, `center_tall`, `right_tall`, `full`), each the tuple of edges it anchors to.", "no_signature": True},
    "pyzed.anchors.edges": {"desc": "The edges of an anchor given as a preset name, words or edges. Raises `ValueError` for anything else.", "params": {"anchor": "What to read."}},
    "pyzed.anchors.preset_of": {"desc": "The name of the preset a set of edges matches (every set is one of the 16).", "params": {"edges": "Edges."}},
    "pyzed.anchors.preset": {"desc": "The preset placed `horizontal` (`left`, `center`, `right`, `wide`) and `vertical` (`top`, `center`, `bottom`, `tall`).", "params": {"horizontal": "Placement on the x axis.", "vertical": "Placement on the y axis."}},
    "pyzed.anchors.axes": {"desc": "The `(horizontal, vertical)` placement of a set of edges, such as `(\"right\", \"top\")`.", "params": {"edges": "Edges."}},
    "pyzed.anchors.snap_to": {"desc": "A box moved (and sized, on stretched axes) to sit where an anchor points: against the anchored edges, centered or filling the parent, `margin` pixels in.", "params": {"anchor": "A preset, words or edges.", "rect": "The box.", "parent": "The parent's size.", "margin": "Distance to the edges."}},
    "pyzed.anchors.offsets": {"desc": "The distances `(left, top, right, bottom)` from each side of the parent to a box.", "params": {"rect": "The box.", "parent": "The parent's size."}},
    "pyzed.anchors.pivot_offset": {"desc": "The translation that makes a rotation and a scale (which turn around a box's center) turn around `pivot` instead.", "params": {"size": "The box's size.", "pivot": "`(x, y)` from `0` to `1`.", "rotate": "Degrees clockwise.", "scale": "Scale factor."}},
    "pyzed.focus_group": {
        "desc": "Lets the arrow keys move the focus among the buttons in `content`, which together are one stop for Tab: ↑ and ↓ (← and → with `axis=\"horizontal\"`), Home, End and, in a vertical group, the first letters of an item. Tab enters it on the `current` one. `ui.menu`, `ui.table` and `ui.tab_bar` use it.",
        "params": {
            "content": "A row, a column or a grid with buttons.",
            "axis": "`\"vertical\"` or `\"horizontal\"`.",
            "current": "Index of the button Tab enters on (the selected one).",
        },
        "example": 'pz.focus_group(pz.row([pz.button(name, lambda n=name: self.show(n)) for name in NAMES]), axis="horizontal", current=2)',
    },
    "pyzed.autofocus": {
        "desc": "Gives the keyboard focus to the first field in `content` when it appears and each time `when` turns true: a search box that opens, a name to edit. In a dialog it chooses the field that starts with the focus.",
        "params": {
            "content": "What holds the field.",
            "when": "Whether it asks for the focus.",
        },
        "example": 'pz.autofocus(ui.input(self.name, self.rename))',
    },
    "pyzed.scroll_into_view": {
        "desc": "Brings `content` into view when it appears and each time `when` turns true: the `scrollable`s around it move just enough to show it.",
        "params": {
            "content": "What to show.",
            "when": "Whether it asks to be seen (it is the selected one).",
        },
        "example": 'pz.scroll_into_view(row, when=item.id == self.selected)',
    },
    "pyzed.focusable": {
        "desc": "Lets any widget take the keyboard focus like a text field: a click or Tab focuses it (`Command.focus(id)` too) and, while it has it, the combos in `keys` call `on_key(combo)` instead of reaching the app's `on_key`. A ring is drawn around it once the keyboard is used on it. The library's switches, check boxes, sliders, segmented controls and radio groups use it.",
        "params": {
            "content": "The control.",
            "on_key": "Called with the combo (`\"space\"`, `\"shift-right\"`…) of each key in `keys` pressed while it has the focus. `None` leaves `content` unfocusable.",
            "keys": "The combos it takes (by default Space, Enter, the arrows, Home and End); `\"*\"` takes every key. Tab is left to move the focus.",
            "ring_color": "Color of the focus ring (none by default).",
            "ring_radius": "Corner radius of the ring.",
            "ring_offset": "Pixels between the control and the ring.",
            "tab_index": "Its place (and that of every field inside it) in the order Tab moves the focus in: lower numbers first, then the fields without one, in the order they are drawn. Works without `on_key` too.",
            "on_escape": "Message or callable for Escape while the focus is inside. Without `on_key` it works for anything with fields or buttons in it.",
        },
        "example": 'pz.focusable(stars, lambda combo: self.rate(+1 if combo == "right" else -1), keys=["left", "right"], ring_color="#528bff")',
    },
    "pyzed.window_edges": {
        "desc": "Wraps the whole view of a window without system decorations so that pressing near its edges resizes the window (the corners take twice as much room). `ui.window_frame` already uses it.",
        "params": {"content": "The window's whole view.", "border": "Width in pixels of the area that resizes.", "enabled": "`False` turns it off (for a maximized window)."},
        "example": "pz.window_edges(view, enabled=not self.window_maximized)",
    },
    "pyzed.resizable": {
        "desc": "A panel whose `edge` can be dragged to resize it. It keeps the size the user drags it to; `on_resize(size)` is called when a drag ends so you can save it. Changing `size` later resets it.",
        "params": {
            "content": "The panel's content.",
            "edge": "The edge with the handle: `\"right\"` (a left sidebar), `\"left\"`, `\"top\"` (a bottom panel) or `\"bottom\"`.",
            "size": "Starting width (height for top/bottom edges).",
            "min_size": "Smallest size.", "max_size": "Largest size.",
            "on_resize": "Called with the new size when a drag ends.",
            "color": "Line color.", "hover_color": "Line color while hovered or dragged.",
            "thickness": "Line thickness.", "handle": "Width of the area that can be grabbed.",
            "width": "Width for top/bottom edges.", "height": "Height for left/right edges.",
        },
        "example": 'pz.row([pz.resizable(sidebar, edge="right", size=240, on_resize=self.save_width), editor])',
    },
    "pyzed.split": {
        "desc": "Two panes with a draggable divider. For the theme style use `ui.split`.",
        "params": {
            "first": "First pane.", "second": "Second pane.",
            "ratio": "Proportion of the first pane (0–1). The split keeps the ratio the user drags to until this changes.",
            "on_resize": "Callable that receives the new ratio while dragging.",
            "vertical": "Stacks the panes top/bottom.",
            "min_size": "Minimum size of the first pane.", "min_size_second": "Minimum size of the second pane.",
            "color": "Divider color.", "hover_color": "Divider color on hover or while dragging.",
            "thickness": "Line thickness.",
        },
    },
    "pyzed.pin": {
        "desc": "Places `content` at `(x, y)` inside a box. Use it in a `stack` to position popovers and context menus.",
        "params": {"x": "Horizontal position.", "y": "Vertical position."},
    },
    "pyzed.responsive": {
        "desc": "Builds its content with `function(width, height)` using the space actually available, so the layout can adapt (for example, hiding a sidebar when the window is narrow).",
        "params": {"function": "Function that receives `(width, height)` and returns a widget."},
    },
})
_section("widgets", "Images and content", {
    "pyzed.image": {
        "desc": "A bitmap image (PNG, JPEG, GIF, BMP, WebP…) from a path or `bytes`, or raw RGBA pixels.",
        "params": {"radius": "Corner radius.", "scale": "Scale.", "size": "`(width, height)` when `source` is raw RGBA pixels.", "background": "Decode on a worker thread: `None` (the default) does it for files of 256 KB and up, `True` always, `False` never. Until it is ready the image shows nothing, so give it a `width` and `height` to keep its space."},
        "example": 'pz.image("photo.jpg", width=320, content_fit="cover", radius=8)',
    },
    "pyzed.image_viewer": {
        "desc": "An image you can pan (by dragging) and zoom (mouse wheel), like Iced's viewer.",
        "params": {"min_scale": "Minimum zoom.", "max_scale": "Maximum zoom.", "scale_step": "How much the zoom changes per wheel step.", "size": "`(width, height)` for raw RGBA pixels."},
    },
    "pyzed.markdown": {
        "desc": "Renders Markdown (headings, lists, code blocks, quotes, tables, links…). For the theme colors use `ui.markdown`.",
        "params": {"source": "The Markdown text.", "link_color": "Link color.", "code_color": "Code color.", "code_bg": "Code background.", "on_link": "Callable that receives the URL when a link is clicked.", "selectable": "`True` lets the mouse select the text (drag, double-click a word, triple-click a block) and Ctrl+C copy it. A string names a selection group: the texts and Markdown of one group form a single selection, in the order they are drawn (the lines of a log, the messages of a chat).", "selection_color": "Color behind the selected text."},
    },
    "pyzed.rich_text": {
        "desc": "Text made of spans with different styles. Plain strings are unstyled spans.",
        "params": {"spans": "List of `span(...)` or strings.", "line_height": "Line height."},
        "example": 'pz.rich_text(["Click ", pz.span("here", color="#74ade8", underline=True, link=self.open), " to open."])',
    },
    "pyzed.span": {
        "desc": "A styled span for `rich_text`. With `link`, clicking it sends (or calls) that value.",
        "params": {"text": "The text.", "radius": "Background radius.", "underline": "Underline.", "strikethrough": "Strikethrough.", "link": "Message or callable on click."},
    },
    "pyzed.Span": {"desc": "The type of the spans created by `pz.span`.", "no_signature": True},
    "pyzed.qr_code": {
        "desc": "A QR code that encodes `data`.",
        "params": {"data": "The text or URL to encode.", "cell_size": "Size of each module in pixels."},
    },
    "pyzed.shader": {
        "desc": "A widget painted on the GPU by your WGSL `fn shade(uv, px, size, time) -> vec4<f32>`, which returns each pixel's color, or by a shader graph made of nodes (a `.pzshad` path or a [`pyzed.shading`](/pyzed/reference/shading/) `Graph` or `Shader`). Each entry of `uniforms` becomes a function of the same name (`{\"speed\": 2}` -> `speed()`); `mouse()` gives the pointer. Without a GPU the widget shows `fallback`. Raises `ValueError` with the compiler's message for invalid code. See the [shaders](/pyzed/shading/shaders/) guide.",
        "params": {
            "code": "WGSL source that defines `shade` (and any helper functions), or a `.pzshad` path, `Graph` or `Shader`.",
            "uniforms": "Up to 32 named values: a number, 2 to 4 numbers or a color. With a `.pzshad`, the shader's mutable variables by name.",
            "textures": "Up to 8 images, `{name: path}`: each becomes `name(uv)`, the image's color at `uv`.",
            "width": "Width (`\"fill\"` by default).",
            "height": "Height (`\"fill\"` by default).",
            "animate": "Redraw every frame so `time` moves (`True`).",
            "time": "A fixed `time` in seconds, for a still frame.",
            "fallback": "Color or gradient shown without a GPU.",
        },
    },
    "pyzed.canvas": {
        "desc": "A 2D drawing surface. `shapes` is a list created with [`pyzed.draw`](/pyzed/reference/draw/). Mouse callbacks receive coordinates relative to the canvas. With an `id`, the geometry is cached between frames and only recomputed when the shapes change. See the [drawing with canvas](/pyzed/guides/canvas/) guide.",
        "params": {
            "shapes": "List of `pyzed.draw` shapes (nested lists are accepted).",
            "id": "Enables the geometry cache.",
            "on_press": "Callable that receives `(x, y)` on press.",
            "on_release": "Callable that receives `(x, y)` on release.",
            "on_right_press": "Callable that receives `(x, y)` on right click.",
            "on_scroll": "Callable that receives `(dx, dy)` in lines when the wheel is used.",
            "cursor": "Mouse cursor (`\"crosshair\"`, `\"pointer\"`…).",
            "spin": "Turns per second: the drawing rotates around its center by itself, without calling `view()` again (a spinner).",
        },
    },
}, before="Interaction")
dict(_w)["Controls"].update({
    "pyzed.vertical_slider": {"desc": "A vertical slider (`slider(..., vertical=True)`).", "params": {"min": "Minimum.", "max": "Maximum.", "kwargs": "Same as `slider`."}},
    "pyzed.pick_list": {
        "desc": "A dropdown to choose one of `options`. `on_select(option)` receives the chosen one. For the themed dropdown use `ui.select`. It takes the keyboard focus like a text field (a click, Tab or `Command.focus(id)`) and keeps it after a choice: ↑/↓ then pick the previous or next option without opening it, Home/End the first and last and typing jumps to an option; Enter, Space, Alt+↓ or F4 open the menu, where ↑/↓ move, Enter picks and Esc closes.",
        "params": {
            "selected": "Current option.", "handle": "Arrow icon character.", "handle_size": "Arrow size.",
            "menu_height": "Maximum menu height.", "font": "Font family.",
            "placeholder_color": "Placeholder color.", "handle_color": "Arrow color.",
            "on_open": "Sent when the menu opens.", "on_close": "Sent when the menu closes.",
            "menu_bg": "Menu background.", "menu_color": "Menu text.", "menu_border_color": "Menu border.",
            "selected_bg": "Background of the highlighted option.", "selected_color": "Text of the highlighted option.",
            "focus_border_color": "Border color while it has the keyboard focus.",
        },
    },
    "pyzed.radio": {
        "desc": "A radio button. Group several yourself (or use `ui.radio_group`); `on_select` is sent when it is clicked.",
        "params": {"selected": "Whether it is checked.", "on_select": "Message or callable on click.", "spacing": "Space between the circle and the text."},
    },
})
dict(_w)["Interaction"]["pyzed.mouse_area"]["params"]["on_scroll"] = "Callable that receives `(dx, dy)` in lines when the wheel is used."
dict(_w)["Layout"]["pyzed.scrollable"]["params"]["on_scroll"] = "Callable that receives a dict with `x`, `y`, `relative_x`, `relative_y`, `width`, `height`, `content_width` and `content_height`."
dict(_w)["Controls"]["pyzed.slider"]["params"]["on_release"] = "Sent when the knob is released."

# -- UI -----------------------------------------------------------------------------
_section("ui", "Controls", {
    "pyzed.ui.select": {
        "desc": "A dropdown with the theme style. Options are displayed with `str()`, so strings, enums, dataclasses or database models all work; `on_select` receives the chosen object, not its label.",
        "params": {"selected": "Current option.", "size": '`"sm"`, `"md"` or `"lg"`.', "disabled": "Greys it out.", "invalid": "Paints the border in the error color.", "on_open": "Sent when the menu opens.", "on_close": "Sent when the menu closes."},
    },
    "pyzed.ui.radio_group": {
        "desc": "Mutually exclusive options as radio buttons.",
        "params": {"options": "Strings or `(value, label)` pairs.", "selected": "Current value.", "on_select": "Callable that receives the chosen value.", "horizontal": "In a row instead of a column.", "disabled": "`True`, or the values to disable.", "descriptions": "Maps values to a muted line under their label."},
    },
    "pyzed.ui.number_field": {
        "desc": "A numeric field with −/+ buttons that you can also drag, like Figma's. `on_change(value)` receives the number already clamped to `min`/`max`; anything that can't be parsed as a number is ignored. Press and move the mouse sideways over the number to change it (it keeps going outside the window); double-click it to type a value, and Enter, Escape or a click outside to finish. Once clicked, ↑/↓ step it (Shift: ten steps) and Home/End jump to `min`/`max`.",
        "params": {"steppers": "Shows the −/+ buttons (`False`: a compact field, as in a property grid).", "drag": "Lets the mouse change it by dragging (`False`: a plain text field).", "placeholder": "Shown instead of the number while `value` is `None` (a number not set, `\"Auto\"`).", "start": "The number a drag or a button starts from while `value` is `None`.", "drag_step": "How much each pixel dragged adds (by default `step`, up to 1; steps under 1 take three pixels each).", "min": "Minimum.", "max": "Maximum.", "step": "Button step.", "suffix": "Unit shown at the end (`\"px\"`, `\"%\"`…).", "align": 'Where the number sits between the buttons: `"center"` (default), `"start"` or `"end"`.', "prefix": "Text before the number (`\"$\"`…).", "decimals": "Decimals shown (by default, as many as `step`).", "disabled": "Greys it out.", "invalid": "Paints the border in the error color.", "on_submit": "Sent on Enter."},
    },
    "pyzed.ui.split_button": {
        "desc": "A button with a separate arrow for more options. `on_press` runs the main action and `on_menu` usually opens a `ui.menu` in a `ui.popover`.",
        "params": {"content": "Button text.", "variant": "As in `ui.button`.", "size": _SIZES, "tint": "As in `ui.button`.", "disabled": "Disables both halves.", "tooltip": "Tooltip of the main half."},
    },
    "pyzed.ui.toggle_group": {
        "desc": "An icon-only segmented control.",
        "params": {"options": "`(value, icon_name)` or `(value, icon_name, tooltip)`.", "selected": "Current value (a collection with `multiple`).", "multiple": "Each button toggles its value on or off.", "disabled": "`True`, or the values to disable."},
    },
    "pyzed.ui.chip": {
        "desc": "A compact tag, optionally clickable (filters) and with a button to remove it.",
        "params": {"content": "Text.", "on_remove": "Shows a ✕ that sends this when clicked.", "tint": "Color when selected (a theme token).", "disabled": "Greys it out and ignores presses."},
    },
    "pyzed.ui.disclosure": {
        "desc": "A collapsible section: a header with an arrow that shows or hides `content`. You own the open state: change it in `on_toggle`.",
        "params": {"title": "Title (text or widget).", "content": "Content.", "open": "Whether it is open.", "on_toggle": "Message or callable when the header is clicked."},
    },
    "pyzed.ui.AccordionSection": {
        "desc": "One section of `ui.accordion`: `key`, `title`, `content` and optional `icon` and header `end` widget.",
    },
    "pyzed.ui.accordion": {
        "desc": "Stacked collapsible sections separated by dividers, like the panels of a settings screen. Each header spans the whole width, so the content lines up with the rest of the panel. You own the open state: change it in `on_toggle`.",
        "params": {"sections": "`ui.AccordionSection(key, title, content, icon=None, end=None)` items (or `(key, title, content)` tuples).", "open": "The set of open ids, a `{id: bool}` dict, or `True` for all.", "on_toggle": "Called with the key of the clicked header.", "icons": "`{id: icon}`: a Lucide icon for each header.", "spacing": "Space around the dividers between sections.", "padding": "Padding around the content of an open section."},
        "example": """
            ui.accordion([
                ui.AccordionSection("layout", "Layout", layout_rows, icon="ruler"),
                ui.AccordionSection("events", "Events", event_rows, icon="zap"),
            ], open=self.open_sections, on_toggle=lambda key: self.open_sections.symmetric_difference_update({key}))
        """,
    },
}, before="Lists, tree and menus")
_section("ui", "Data and feedback", {
    "pyzed.ui.callout": {
        "desc": "An inline notice (a callout or banner).",
        "params": {"title": "Title (text or widget).", "tint": '`"info"`, `"success"`, `"warning"`, `"error"` or `"hint"`: picks the color and icon.', "on_dismiss": "Adds a close button."},
    },
    "pyzed.ui.empty_state": {
        "desc": "A centered placeholder for empty lists, searches with no results, etc.",
        "params": {"title": "Title."},
    },
    "pyzed.ui.settings_group": {
        "desc": "A titled block of `ui.field` rows separated by lines, like a settings screen.",
        "params": {"title": "Group title.", "rows": "The rows (usually `ui.field`)."},
    },
    "pyzed.ui.Column": {
        "desc": 'A column of `ui.table`. `key` is a dict key, an attribute name or a function of the row; `render` (optional) turns the value into a widget. `width` is `"fill"`, a number or a portion such as `"fill:2"`.',
        "params": {"title": "Header (and name used for sorting).", "key": "How to get the value from each row.", "align": '`"start"`, `"center"` or `"end"`.', "render": "Function value → widget.", "sortable": "Whether the header can be clicked to sort."},
    },
    "pyzed.ui.table": {
        "desc": "A data table with a fixed header, optional sorting and row selection. Sorting happens here when `sort_by` names a column: clicking a header calls `on_sort(title)` and you update `sort_by`/`descending` in your state. Rows are virtualized: only the ones in view are built, so hundreds of thousands of rows scroll smoothly. Tab reaches the headers and the rows; ↑ and ↓ move among the rows and Enter presses one.",
        "params": {
            "columns": "`ui.Column` or plain keys.", "rows": "Dicts or objects.", "sort_by": "Title of the column to sort by.",
            "descending": "Descending order.", "on_sort": "Callable that receives the clicked title.", "on_row_press": "Callable that receives the clicked row.",
            "selected": "The highlighted row.", "striped": "Shaded alternating rows.", "row_height": "Height of each row.",
        },
    },
    "pyzed.ui.stat": {
        "desc": "A dashboard number: title, large value, optional change (`+4.2%`) and sparkline.",
        "params": {"title": "Title.", "delta": "Change in %; green if positive, red otherwise.", "trend": "Values for the sparkline."},
    },
    "pyzed.ui.sparkline": {
        "desc": "A tiny line chart for trends.",
        "params": {"values": "Values.", "fill": "Fills the area under the line."},
    },
    "pyzed.ui.bar_chart": {
        "desc": "A vertical bar chart with optional labels.",
        "params": {"values": "Values.", "labels": "Labels under each bar.",
                   "colors": "One color (or theme token) per bar; `None` uses `tint`.",
                   "show_values": "Writes each value over its bar; a function writes it its way (`lambda v: f\"{v}%\"`)."},
    },
    "pyzed.ui.donut": {
        "desc": "A donut chart; `label` is drawn in the center.",
        "params": {"values": "Values.", "colors": "Colors (defaults to the theme's).", "thickness": "Ring thickness.", "label": "Center text."},
    },
    "pyzed.ui.spinner": {
        "desc": "A spinning arc for loading states. It turns by itself (`speed` turns per second): no subscription is needed.",
        "params": {"speed": "Turns per second."},
    },
    "pyzed.ui.count_badge": {
        "desc": "A round counter (notifications, problems…). Shows `99+` above `max`.",
        "params": {"count": "The number.", "max": "Maximum before showing `N+`."},
    },
    "pyzed.ui.facepile": {
        "desc": "Overlapping collaborator avatars, as in the title bar of a collaborative editor. Those beyond `max_shown` are grouped into `+N`.",
        "params": {"people": "Initials or names.", "overlap": "Overlap in pixels.", "max_shown": "How many to show."},
    },
    "pyzed.ui.diff_stat": {
        "desc": "`+12 −3` with GitHub-style colored blocks.",
        "params": {"added": "Lines added.", "removed": "Lines removed.", "blocks": "Number of blocks."},
    },
    "pyzed.ui.keybinding_hint": {
        "desc": "A muted hint like “Open file Ctrl P” for footers and empty states.",
        "params": {"text": "Text."},
    },
    "pyzed.ui.markdown": {
        "desc": "`pz.markdown` with the theme's text, link and code colors.",
        "params": {"source": "The Markdown text.", "on_link": "Callable that receives the URL when a link is clicked.", "selectable": "Same as in `pz.markdown`; the selection uses the theme's `selection` color."},
    },
    "pyzed.ui.split": {
        "desc": "`pz.split` with the divider in the theme's border color (accent while dragging).",
        "params": {"first": "First pane.", "second": "Second pane.", "ratio": "Proportion of the first pane (0–1).", "on_resize": "Callable that receives the new ratio.", "min_size": "Minimum size of each pane.", "kwargs": "Same as `pz.split`."},
    },
}, before="Lists, tree and menus")
dict(_page("ui")["sections"])["Overlays"]["pyzed.ui.popover"] = {
    "desc": "Shows `content` (a `ui.menu`, a card…) over `base` at `(x, y)`. Clicking anywhere else calls `on_dismiss`. For a right-click menu, store the mouse position with `mouse_area(on_move=...)` and open the popover from `on_right_press` (see `examples/context_menu.py`).",
    "params": {"base": "The UI underneath.", "content": "What floats (or `None`).", "x": "Horizontal position.", "y": "Vertical position."},
}

# -- Theme ------------------------------------------------------------------------------
_t = _page("theme")
_t["sections"][0][1].update({
    "pyzed.Theme.with_accent": {"desc": "A copy with a different accent color and everything that depends on it (focus, selection, links, primary buttons, text on accent).", "params": {"accent": "The color."}},
    "pyzed.Theme.generate": {
        "desc": "Creates a complete theme from a few colors. Surfaces, borders, hover states and muted text are mixed from `background` and `text`; the appearance is inferred from the background brightness if not given.",
        "params": {"name": "Name.", "background": "Editor/background color.", "text": "Text color.", "accent": "Accent color.", "appearance": '`"dark"` or `"light"`.', "error": "Error color.", "warning": "Warning color.", "success": "Success color.", "syntax": "Extra syntax colors.", "radius": "Corner radius."},
        "example": 'pz.Theme.generate("Custom", background="#1b1d23", text="#e6e6e6", accent="#ff8a65")',
    },
    "pyzed.Theme.from_zed": {
        "desc": "Reads a theme from a Zed theme family file (`.json`) or a dict. A family usually has several (Ayu Dark/Light/Mirage); `name` picks one (the first by default).",
        "params": {"source": "Path, JSON text or dict.", "name": "Name of the theme within the family."},
    },
    "pyzed.Theme.to_dict": {"desc": "A JSON-ready dict; `Theme.from_dict` reads it back."},
    "pyzed.Theme.from_dict": {"desc": "Creates a theme from `to_dict`. Missing tokens come from `base` (One Dark or One Light depending on `appearance`).", "params": {"data": "The tokens.", "base": "Base theme."}},
    "pyzed.Theme.save": {"desc": "Saves the theme as JSON (Pyzed's own format).", "params": {"path": "File path."}},
    "pyzed.Theme.load": {"desc": "Reads a theme written with `save` (for Zed themes use `from_zed`).", "params": {"path": "File path."}},
})
dict(_t["sections"])["Built-in themes"].update({
    "pyzed.themes.names": {"desc": "Names of all registered themes."},
    "pyzed.themes.get": {"desc": "Looks up a theme by name (case-insensitive). Raises `KeyError` if it doesn't exist.", "params": {"name": "Name."}},
    "pyzed.themes.register": {"desc": "Adds (or replaces) a theme so it can be used by name.", "params": {"theme": "The theme."}},
    "pyzed.themes.load_zed": {"desc": "Loads and registers every theme in a Zed family file.", "params": {"source": "Path, JSON text or dict."}},
    "pyzed.themes.auto": {"desc": "A theme that follows the system's light/dark mode.", "params": {"light": "Theme (or name) for light mode.", "dark": "Theme (or name) for dark mode."}},
    "pyzed.AutoTheme": {"desc": "What `themes.auto` returns: a `(light, dark)` pair. `pick(dark)` returns the right one.", "no_signature": True},
})
_t["sections"][1][1]["pyzed.themes"]["desc"] = (
    "Namespace with the built-in themes (Pyzed's own and the One, Ayu and Gruvbox families) and the theme "
    "registry. Built-in themes are also available as attributes: `themes.PYZED_DARK` (the default), "
    "`themes.PYZED_LIGHT`, `themes.ONE_DARK`, `themes.ONE_LIGHT`, "
    "`themes.AYU_DARK`, `themes.AYU_LIGHT`, `themes.AYU_MIRAGE`, `themes.GRUVBOX_DARK`, `themes.GRUVBOX_LIGHT`…"
)
dict(_t["sections"])["Utilities (pyzed.theme)"].update({
    "pyzed.theme.resolve": {"desc": "Turns an `App.theme` value (theme, name, `AutoTheme` or `None`) into a `Theme`.", "params": {"value": "The value.", "dark": "Whether the system is in dark mode."}},
    "pyzed.theme.lighten": {"desc": "Lightens a color.", "params": {"color": "Hex color.", "amount": "Amount from 0 to 1."}},
    "pyzed.theme.darken": {"desc": "Darkens a color.", "params": {"color": "Hex color.", "amount": "Amount from 0 to 1."}},
    "pyzed.theme.luminance": {"desc": "Relative luminance (WCAG) of a color, from 0 to 1.", "params": {"color": "Hex color."}},
    "pyzed.theme.contrast": {"desc": "WCAG contrast ratio between two colors (1 to 21).", "params": {"a": "First color.", "b": "Second color."}},
    "pyzed.theme.readable_on": {"desc": "Returns `light` or `dark`, whichever has more contrast on `background`.", "params": {"background": "Background color.", "light": "Light text.", "dark": "Dark text."}},
})

# -- Draw ---------------------------------------------------------------------------------
_paint = {"fill": "Fill color.", "stroke": "Stroke color.", "width": "Stroke width.", "dash": "Dash pattern, e.g. `[6, 4]`.", "cap": '`"round"`, `"square"` or `"butt"`: shape of the line ends.'}
PAGES.append({
    "slug": "draw",
    "title": "Drawing (pyzed.draw)",
    "description": "API reference for pyzed.draw: shapes, paths, text and transforms for drawing custom 2D graphics on a pz.canvas in Python desktop apps.",
    "order": 7,
    "intro": """
        `pyzed.draw` shapes are plain dicts you pass to [`pz.canvas`](/pyzed/reference/widgets/#canvas).
        Angles are in degrees and `y` grows downwards. See the [drawing with canvas](/pyzed/guides/canvas/) guide.

        ```python
        from pyzed import draw

        pz.canvas([
            draw.background("#1e2127"),
            draw.circle(100, 100, 40, fill="#74ade8"),
            draw.text(100, 180, "Hello", color="#dce0e5", align_x="center"),
        ], width=200, height=200)
        ```
    """,
    "sections": [
        ("Shapes", {
            "pyzed.draw.background": {"desc": "Fills the whole canvas.", "params": {"color": "Color."}},
            "pyzed.draw.rect": {"desc": "A rectangle, filled and/or stroked.", "params": {**_paint, "x": "Left.", "y": "Top.", "w": "Width.", "h": "Height.", "radius": "Corner radius."}},
            "pyzed.draw.rects": {"desc": "Many rectangles filled with one color in a single shape (fast for grids and bars).", "params": {"items": "`(x, y, w, h)` tuples.", "fill": "Color."}},
            "pyzed.draw.circle": {"desc": "A circle centered at `(x, y)`.", "params": {**_paint, "x": "Center x.", "y": "Center y.", "r": "Radius."}},
            "pyzed.draw.line": {"desc": "A straight line.", "params": {**_paint, "x1": "Start x.", "y1": "Start y.", "x2": "End x.", "y2": "End y."}},
            "pyzed.draw.polyline": {"desc": "Joins `points` with straight lines (`closed=True` closes the shape).", "params": {**_paint, "points": "List of `(x, y)`.", "closed": "Closes the shape."}},
            "pyzed.draw.polygon": {"desc": "A closed shape through `points`.", "params": {**_paint, "points": "List of `(x, y)`."}},
            "pyzed.draw.arc": {"desc": "A circular arc from `start` to `end` degrees (0 = 3 o'clock, clockwise). `pie=True` closes it through the center (pie slice).", "params": {**_paint, "x": "Center x.", "y": "Center y.", "r": "Radius.", "start": "Start angle.", "end": "End angle.", "pie": "Closes through the center."}},
            "pyzed.draw.path": {
                "desc": "A free-form path with SVG-like operations: `(\"M\", x, y)` move, `(\"L\", x, y)` line, `(\"Q\", cx, cy, x, y)` quadratic curve, `(\"C\", c1x, c1y, c2x, c2y, x, y)` cubic curve, `(\"A\", cx, cy, r, start, end)` arc, `(\"Z\",)` close.",
                "params": {**_paint, "ops": "List of operations."},
            },
            "pyzed.draw.text": {"desc": "Text anchored at `(x, y)`; `align_x`/`align_y` choose which side of the text sits on that point.", "params": {"x": "X position.", "y": "Y position.", "content": "The text.", "color": "Color.", "size": "Size.", "font": "Family.", "weight": "Weight.", "align_x": '`"start"`, `"center"` or `"end"`.', "align_y": '`"top"`, `"center"` or `"bottom"`.'}},
            "pyzed.draw.image": {"desc": "A bitmap (sprite) drawn in the box `(x, y, w, h)`. Decoded once per source and cached, so drawing it every frame is cheap. See [Making games](/pyzed/games/).", "params": {"source": "A path, encoded image bytes (PNG, JPEG…) or raw RGBA bytes with `size`.", "x": "Left.", "y": "Top.", "w": "Width.", "h": "Height.", "rotation": "Degrees, around its center.", "opacity": "From 0 to 1.", "pixelated": "Nearest-neighbor scaling, for pixel art.", "size": "`(width, height)` of raw RGBA bytes."}},
        }),
        ("Transforms", {
            "pyzed.draw.translate": {"desc": "Offsets the shapes that come after it.", "params": {"x": "Horizontal.", "y": "Vertical."}},
            "pyzed.draw.rotate": {"desc": "Rotates the shapes that come after it around the current origin.", "params": {"degrees": "Degrees."}},
            "pyzed.draw.scale": {"desc": "Scales the shapes that come after it.", "params": {"x": "Horizontal factor.", "y": "Vertical factor (defaults to `x`)."}},
            "pyzed.draw.save": {"desc": "Saves the current transform (use it with `restore`)."},
            "pyzed.draw.restore": {"desc": "Goes back to the transform saved by the last `save`."},
            "pyzed.draw.group": {"desc": "Draws `shapes` translated, rotated and scaled without affecting the following shapes. Returns a list: expand it with `*`.", "params": {"shapes": "The shapes.", "x": "X offset.", "y": "Y offset.", "rotation": "Degrees.", "scale_by": "Scale."}},
        }),
    ],
})
for p in PAGES:
    if p["slug"] == "icons":
        p["order"] = 8


# -- Hot reload, events and components ---------------------------------------
_page("app")["sections"][0][1]["pyzed.run"].setdefault("params", {}).update({
    "reload": "Hot reload: saving a project file updates the running window and keeps its state. `None` follows `PYZED_RELOAD` (set by `pyzed dev`).",
    "watch": "Extra folders or files to watch for hot reload.",
})
_section("app", "Events and components", {
    "pyzed.on": {
        "desc": "Attaches common event handlers to a widget; same as `widget.on(...)`. Events: `click`, `double_click`, `right_click`, `middle_click`, `mouse_down`, `mouse_up`, `mouse_enter`, `mouse_leave`, `mouse_move`, `scroll`, `drag_start`, `drag`, `drag_end`, `focus`, `blur`, `key_down`, `key_up`, `resize`. See [Events](/pyzed/guides/events/).",
        "params": {
            "widget": "The widget (a string is wrapped in a container).",
            "cursor": 'Mouse cursor over the widget, such as `"pointer"` or `"grab"`.',
            "handlers": "`event=handler` pairs. A handler that takes an argument gets a `pz.Event`; a non-callable value is a message for `update`; `None` removes it.",
        },
        "example": """
            pz.container(card, padding=12).on(click=self.select, drag=lambda e: self.move(e.dx, e.dy))
        """,
    },
    "pyzed.Event": {
        "desc": "What happened, passed to event handlers: `type`, `x`, `y` (relative to the widget), `dx`, `dy` (scroll or drag movement), `width`, `height`, `button`, `key`, `shift`, `ctrl`, `alt`, `logo`, `window_x`, `window_y`, `screen_x`, `screen_y` (the pointer in the window and on the screen), and `value`/`source` for custom events.",
    },
    "pyzed.Dock": {
        "desc": "An editor-style workspace: a `center` with `pz.DockPanel`s docked left, right, bottom or top. Users resize a side by dragging its inner edge and move a panel by dragging its tab onto a drop zone (or from the tab's right-click menu). `on_layout` receives the layout as a dict to save; pass it back as `layout=`. See [Layout](/pyzed/guides/layout/#docks-and-resizable-panels).",
        "params": {
            "args": "Props by position: `center`, `panels`, `layout`.", "kwargs": "Props and handlers by name, plus `key=`.",
            "center": "The main area.", "panels": "A list of `pz.DockPanel`.",
            "layout": "A saved layout (from `on_layout`) to restore.",
            "on_layout": "Called with `event.value` = `{positions, sizes, active, hidden}` when panels move, resize or switch.",
        },
        "example": """
            pz.Dock(center=editor, panels=[
                pz.DockPanel("project", "Project", tree, icon="folder", side="left"),
                pz.DockPanel("terminal", "Terminal", terminal, icon="terminal", side="bottom"),
            ], layout=self.layout, on_layout=lambda e: setattr(self, "layout", e.value))
        """,
    },
    "pyzed.DockPanel": {
        "desc": "A panel for `pz.Dock`.",
        "params": {
            "id": "Stable id (used in the saved layout).", "title": "Tab title.", "content": "The panel's widget.",
            "icon": "Lucide icon for the tab.", "side": 'Starting side: `"left"`, `"right"`, `"bottom"` or `"top"`.',
        },
    },
    "pyzed.Component": {
        "desc": "Base class for custom components, like React components: annotated class attributes are props, other attributes are state kept between renders, `render()` returns widgets and `events` declares custom events raised with `self.emit(name, value)`. Calling the class returns a widget. Components appear in the designer's Insert panel. See [Custom components](/pyzed/guides/components/).",
        "example": """
            class Rating(pz.Component):
                value: int = 0
                events = {"change": "A star was picked."}

                def render(self):
                    return pz.row([pz.text("★").on(click=lambda i=i: self.emit("change", i)) for i in range(1, 6)])

            Rating(value=3, on_change=lambda e: print(e.value))
        """,
    },
    "pyzed.Color": {
        "desc": "Type hint for a component prop that holds a color (a theme token or `\"#rrggbb\"`): the designer shows a color picker for it. A plain `str` at run time.",
        "example": 'tint: pz.Color = "accent"',
    },
    "pyzed.Icon": {
        "desc": "Type hint for a component prop that holds a Lucide icon name: the designer shows an icon picker for it. A plain `str` at run time.",
        "example": 'mark: pz.Icon = "star"',
    },
    "pyzed.Multiline": {
        "desc": "Type hint for a component prop that holds long text: the designer shows a text area for it. A plain `str` at run time.",
        "example": 'notes: pz.Multiline = ""',
    },
    "pyzed.FilePath": {
        "desc": "Type hint for a component prop that holds a file path: the designer shows the path with a button that opens the system's file dialog (a `pathlib.Path` annotation does the same). A plain `str` at run time.",
        "example": 'logo: pz.FilePath = ""',
    },
    "pyzed.FolderPath": {
        "desc": "Type hint for a component prop that holds a folder: the designer shows the path with a button that opens the system's folder dialog. A plain `str` at run time.",
        "example": 'output: pz.FolderPath = ""',
    },
    "pyzed.Range": {
        "desc": "Limits of a number prop, used with `typing.Annotated`: the designer shows a number box limited to them. See [Custom components](/pyzed/guides/components/#in-the-designer).",
        "params": {"min": "Lowest value.", "max": "Highest value.", "step": "Step of the + and - buttons."},
        "example": 'level: Annotated[int, pz.Range(0, 10)] = 3',
    },
    "pyzed.provide": {
        "desc": "A context manager that shares values with every component rendered inside, like React's context. Read them with `pz.use_context(name)` or `self.context(name)`. A component's `provide()` method does the same for what it renders. See [Children, context and styles](/pyzed/guides/components/#children-context-and-styles).",
        "params": {"values": "The values, by name."},
        "example": """
            with pz.provide(user=self.user):
                page = Dashboard()
        """,
    },
    "pyzed.use_context": {"desc": "The closest value shared as `name` with `pz.provide` or a component's `provide()`.",
                          "params": {"name": "The value's name.", "default": "Returned when nothing shares it."}},
    "pyzed.state": {
        "desc": 'Declares a private state variable on a component class: the parent cannot pass it, and every instance starts with its own copy of the default (lists and dicts are safe). The designer lists it next to the props. See [Custom components](/pyzed/guides/components/).',
        "params": {'default': 'Initial value, copied for each instance.', 'doc': 'Description shown in the designer.'},
        "example": """
            class Counter(pz.Component):
                step: int = 1
                count: int = pz.state(0)
        """,
    },
})
_page("app")["sections"][-1][1]["pyzed.Event"]["params"] = {
    "type": "Event name.", "x": "Pointer x, relative to the widget.", "y": "Pointer y, relative to the widget.",
    "dx": "Horizontal scroll (lines) or drag movement.", "dy": "Vertical scroll (lines) or drag movement.",
    "width": "Widget width.", "height": "Widget height.", "button": '`"left"`, `"right"`, `"middle"`...',
    "key": 'Key combo, such as `"ctrl-s"`.', "shift": "Shift held.", "ctrl": "Control held.", "alt": "Alt held.",
    "logo": "Cmd/Windows key held.", "value": "Value of a custom event.", "source": "Component that emitted it.",
    "window_x": "Pointer x in the window (outside it when a drag is released outside).",
    "window_y": "Pointer y in the window.",
    "screen_x": "Pointer x on the screen, or `None` where the platform does not say where windows are (Wayland). `event.screen` gives `(screen_x, screen_y)`.",
    "screen_y": "Pointer y on the screen, or `None`.",
    "screen": "`(screen_x, screen_y)`, or `None` when the platform does not report window positions.",
}
_page("app")["sections"][-1][1]["pyzed.Component"]["params"] = {
    "args": "Props, in declaration order (or the children, when the class has a `children` prop).",
    "kwargs": "Props by name, `on_<event>=` handlers (custom, lifecycle or common events), `key=` to keep state when items move, and `style=`, `class_=`, `id=` and `animate=`.",
}

# -- Dialogs and translations -------------------------------------------------
_section("ui", "Dialogs", {
    "pyzed.ui.dialog_layer": {
        "desc": "Shows a dialog centered over `base` with a dimmed backdrop. With `dialog=None` only `base` shows, so it can always wrap the view. See [Dialogs](/pyzed/guides/i18n/#dialogs).",
        "params": {"base": "The UI underneath.", "dialog": "A dialog from the functions below, or `ui.modal`.",
                   "on_dismiss": "Sent when the backdrop is clicked."},
        "example": """
            ui.dialog_layer(self.main_view(), ui.confirm("Delete 3 files?", self.delete, self.cancel, danger=True)
                            if self.asking else None, on_dismiss=self.cancel)
        """,
    },
    "pyzed.ui.alert": {
        "desc": "A message with one button.",
        "params": {"message": "Text or widget.", "on_close": "The button and the close icon.",
                   "kind": '`"info"`, `"success"`, `"warning"` or `"error"` adds an icon.', "ok_label": "Button text (default: OK, translated)."},
    },
    "pyzed.ui.confirm": {
        "desc": "Asks a yes/no question.",
        "params": {"message": "Text or widget.", "on_confirm": "The confirm button.", "on_cancel": "Cancel, the close icon.",
                   "danger": "Paints the confirm button red and labels it Delete.", "kind": "Adds an icon, as in `alert`.",
                   "confirm_label": "Confirm button text.", "cancel_label": "Cancel button text."},
    },
    "pyzed.ui.prompt": {
        "desc": "Asks for a line of text.",
        "params": {"value": "Current text.", "on_input": "Receives each edit.", "on_submit": "Enter or the submit button.",
                   "on_cancel": "Cancel, the close icon.", "message": "Text above the field.", "id": "Field id (for `Command.focus`).",
                   "submit_label": "Submit button text.", "cancel_label": "Cancel button text."},
    },
    "pyzed.ui.choice": {
        "desc": "A message with your own buttons.",
        "params": {"options": "`(label, on_press)` pairs; the last one is the main button.", "on_cancel": "The close icon."},
    },
    "pyzed.ui.unsaved_changes": {
        "desc": "\"Save your changes to *name* before closing?\" with Don't save, Cancel and Save.",
        "params": {"name": "File or document name.", "on_save": "Save.", "on_discard": "Don't save.", "on_cancel": "Cancel."},
    },
}, before="Controls")

_section("app", "Languages", {
    "pyzed.t": {
        "desc": "The text for `key` in the current language, formatted with `values`. Falls back from `\"es_AR\"` to `\"es\"`, then to the fallback language, then to the key. See [Languages](/pyzed/guides/i18n/).",
        "params": {"key": "Dotted key, like `\"menu.open\"`.", "language": "Look it up in another language.",
                   "default": "Returned when the key is missing (default: the key).",
                   "values": "Values for `{name}` placeholders; `count=` also picks the plural form."},
        "example": """
            i18n.add("es", {"greeting": "¡Hola, {name}!", "files": {"one": "{count} archivo", "other": "{count} archivos"}})
            i18n.set_language("es")
            pz.t("greeting", name="Kev"), pz.t("files", count=3)
        """,
    },
    "pyzed.i18n.add": {"desc": "Adds or overrides texts for a language. Nested tables become dotted keys; `{\"one\": ..., \"other\": ...}` tables are plural forms.",
                       "params": {"language": "Language code, like `\"es\"` or `\"pt_BR\"`.", "catalog": "Dict of texts."}},
    "pyzed.i18n.load": {"desc": "Loads every `<language>.json` and `<language>.toml` in `folder`; returns the languages found.", "params": {"folder": "Folder with the catalog files."}},
    "pyzed.i18n.set_language": {"desc": "Switches the language. The app shows it on its next render, so call it from a handler.", "params": {"language": "Language code, like `\"es\"`."}},
    "pyzed.i18n.language": {"desc": "The current language, normalized (`\"es_ar\"`)."},
    "pyzed.i18n.languages": {"desc": "The languages with a catalog."},
    "pyzed.i18n.set_fallback": {"desc": "The language used when a text is missing (default `\"en\"`).", "params": {"language": "Language code."}},
    "pyzed.i18n.on_change": {"desc": "Calls `listener(language)` after every switch; returns a function that removes it.", "params": {"listener": "Callable that receives the new language."}},
    "pyzed.i18n.system_language": {"desc": "The operating system's language (`LANG`, `LC_ALL` or the locale).", "params": {"default": "Returned when the system reports none."}},
    "pyzed.i18n.has": {"desc": "Whether `key` has a text in the language or its fallbacks.", "params": {"key": "Dotted key.", "language": "Language to check (default: the current one)."}},
})

_section("ui", "Console, errors and help", {
    "pyzed.ui.Log": {
        "desc": "The entries of a `ui.console`: thread-safe, capped at `limit`, with repeated lines folded into one. `write(level, text)` adds a line; `capture()` (or `with log:`) copies `print` output and tracebacks into it; `pipe(stream)` reads a subprocess's output in a background thread; `text()` returns everything for copying (`text(ids)` only those lines). `write` also takes the line's `source`, `detail` (a traceback) and `origin` (`(path, line)`) and returns the entry; `find(id)` looks one up.",
        "params": {"limit": "Most entries kept.", "on_write": "Called after every write (from any thread)."},
        "example": """
            log = ui.Log()
            with log:
                print("hello")          # still reaches the terminal
            ui.console(log.entries, on_clear=log.clear)
        """,
    },
    "pyzed.ui.LogEntry": {"desc": "One line of a `ui.Log`: `level`, `text`, `time`, `count` (identical lines in a row), `source`, `detail`, `origin`, its number `id`, `clock` (`HH:MM:SS`) and `line()` (the entry as plain text).", "params": {"level": "Level name.", "text": "The line.", "time": "When it was written (`time.time()`).", "count": "Identical lines in a row.", "source": "What it comes from (`\"project\"`, `\"agent\"`...); `ui.console` can show and filter it.", "detail": "More text shown under the line while it is selected (a traceback).", "origin": "`(path, line)` of the code it is about.", "id": "Its number in the log (what a `ui.LogSelection` keeps)."}},
    "pyzed.ui.LogSelection": {
        "desc": "The selected lines of a `ui.console`, like in a file list: a click selects one line, Shift+click a range from the last one clicked and Ctrl+click (Cmd on macOS) adds or removes one. Keep one in your app and pass it to `ui.console(selection=...)`; `select(ids)` selects exactly those (Ctrl+A), `clear()` none, `keep(entries)` forgets lines that are gone, and `ids` are the selected entries' `id`s for `log.text(ids)`.",
        "example": """
            self.selection = ui.LogSelection()
            ...
            ui.console(self.log.entries, selection=self.selection, on_context=self.open_menu)
            # Ctrl+C in on_key:
            return pz.Command.copy(self.log.text(self.selection.ids))
        """,
    },
    "pyzed.ui.LOG_LEVELS": {"desc": "The levels `ui.console` colors, in the order of its filter buttons: debug, info, event, stdout, stderr, warning, error."},
    "pyzed.ui.console": {
        "desc": "A log view like a browser's dev tools console: a filter box, one toggle per level with its count, copy and clear, and the entries in a monospace list that keeps scrolling to the newest one.",
        "params": {"entries": "`ui.LogEntry` items (`log.entries`).", "query": "Filter text.", "on_query": "Receives each edit of the filter.",
                   "hidden": "Levels not shown.", "on_toggle_level": "Called with the level of the clicked toggle.",
                   "on_clear": "Adds a Clear button.", "on_copy": "Adds a Copy button.", "actions": "Extra widgets at the end of the toolbar.",
                   "font_size": "Size of the entries.", "id": "Scrollable id.",
                   "selection": "A `ui.LogSelection`: the lines can be selected with the mouse, and a selected line with `detail` shows it below.",
                   "on_context": "Called with the line right-clicked (`None` under the lines): open a menu there (copy, go to source, clear...).",
                   "on_open": "Called with the line double-clicked.", "sources": "`(value, label)` pairs: adds a dropdown that shows the lines of one `source`.",
                   "source": "The source shown (`None` for all).", "on_source": "Receives the source picked in the dropdown (`None` for all).",
                   "show_source": "Tags each line with its source.", "placeholder": "Text of the empty filter box.", "empty": "What shows while there are no lines."},
    },
    "pyzed.ui.ErrorInfo": {
        "desc": "An error as `ui.error_card` and `ui.error_dialog` show it: `kind` (the exception's type), `message`, the whole `traceback`, the `origin` `(path, line)` it comes from (the last frame outside the standard library, installed packages and Pyzed), `where` it happened and `time`. `ErrorInfo.from_exception(err, where=...)` makes one (`prefer=` picks which frames may be the origin); `ErrorInfo.current()` describes the exception being handled. `summary` is `Type: message`, `location` is `file.py:12` and `report()` is everything as text for a bug report.",
        "params": {"kind": "The exception's type name.", "message": "Its message.", "traceback": "The whole traceback, as Python prints it.",
                   "origin": "`(path, line)` of the code it comes from, or `None`.", "where": "What was running.", "time": "When it happened (`time.time()`)."},
        "example": """
            try:
                save(data)
            except Exception as err:
                self.error = ui.ErrorInfo.from_exception(err, where="Save")
        """,
    },
    "pyzed.ui.error_boundary": {
        "desc": "Draws `build()`, or an error card when it raises, so one part of the view that fails never takes the whole window down (like React's error boundaries). `on_error(info)` is told about the error each time the part is drawn and fails, so report it once (compare `info.traceback`).",
        "params": {"build": "A function that returns the part's widget.", "on_error": "Receives the `ui.ErrorInfo`.",
                   "title": "Heading of the card (and the error's `where`).", "where": "What the part is, for the report.",
                   "on_details": "Adds a Details button; receives the `ui.ErrorInfo` (open a `ui.error_dialog`).",
                   "fallback": "Your own widget for the error: `fallback(info)`.", "theme": "Theme override."},
        "example": """
            sidebar = ui.error_boundary(lambda: self.sidebar(), on_error=self.report, title="Sidebar",
                                        on_details=self.show_error)
        """,
    },
    "pyzed.ui.error_card": {
        "desc": "The card `ui.error_boundary` draws in place of what failed: the error, where it comes from and a Copy error button (and Details with `on_details`).",
        "params": {"info": "A `ui.ErrorInfo`.", "title": "Heading.", "on_details": "Adds a Details button.", "actions": "More buttons after them.", "theme": "Theme override."},
    },
    "pyzed.ui.error_dialog": {
        "desc": "A dialog with an error: its message, where it happened, the file and line it comes from and the traceback in a read-only editor (select and copy any part), with buttons to copy everything, go to the origin, see it among the logs and close. Show it with `ui.dialog_layer` or `ui.layer`.",
        "params": {"info": "A `ui.ErrorInfo`.", "on_close": "Close button and Escape.", "title": "Heading (\"Something went wrong\").",
                   "on_go_to": "Adds the go-to button (open the file at the line).", "go_to_label": "Its text (\"Go to source\").",
                   "on_logs": "Adds a Show in Logs button.", "more": "How many other errors came after it (a line says so).",
                   "width": "Width in pixels or a modal size.", "theme": "Theme override."},
        "example": """
            dialog = ui.error_dialog(self.error, self.close_error, on_go_to=self.open_origin) if self.error else None
            return ui.dialog_layer(self.main_view(), dialog, on_dismiss=self.close_error)
        """,
    },
    "pyzed.ui.shortcuts": {
        "desc": "A searchable list of key bindings, grouped (for a Keyboard shortcuts dialog).",
        "params": {"groups": "`[(title, [(label, keys), ...]), ...]`, keys like `\"ctrl-s\"`.", "query": "Filter text.", "on_query": "Adds a search box.", "height": "Height of the list."},
    },
    "pyzed.ui.about": {
        "desc": "An About box: icon, name, version, a description, a few details and link buttons.",
        "params": {"name": "App name.", "version": "Version text.", "description": "One or two sentences.", "icon": "Lucide icon.",
                   "details": "`(label, value)` rows.", "links": "`(label, on_press)` buttons."},
    },
}, before="Data and feedback")

# -- Styles -------------------------------------------------------------------
_section("widgets", "Styles", {
    "pyzed.Style": {
        "desc": "A reusable set of style properties for `widget.style(...)`, a component's `style=` or `App.style`. Combine styles with `|` (the right one wins). See [Styles](/pyzed/theming/styles/).",
        "params": {"styles": "Styles, dicts or style names to start from.",
                   "props": "Properties: `background`, `color`, `font`, `weight`, `italic`, `size`, `line_height`, `border_color`, `border_width`, `border` (`(width, color)`), `radius`, `shadow`, `padding`, `margin`, `width`, `height`, `max_width`, `max_height`, `min_width`, `min_height`, `align_x`, `align_y`, `clip`. Effects: `opacity`, `translate` (`(x, y)`, pixels or `\"50%\"`), `scale`, `glow` (a color, a size or `(color, size)`), `bloom` (a color or `(color, intensity)`) and `glass` (`True`, a tint or `{\"tint\", \"strength\"}`). States: `hover`, `pressed` (or `active`) and `focus`, each with the properties to show then. `transition`: milliseconds, `True` or `{\"duration\", \"easing\", \"delay\"}`. `media`: `{query: style}` applied when the window matches. Colors may be theme tokens."},
        "example": """
            card = pz.Style(background="panel", border=(1, "border"), radius=8, padding=12)
            pz.column([...]).style(card | pz.Style(shadow=("#0006", (0, 4), 12)))
        """,
    },
    "pyzed.define_style": {"desc": "Names a style so widgets can use it by name: `widget.style(\"card\")`. Returns it.",
                           "params": {"name": "The style's name.", "styles": "Styles to merge.", "props": "Properties on top."}},
    "pyzed.stylesheet": {"desc": "Adds CSS-like rules, `{selector: style}`, that widgets get with `widget.classes(...)` and components with `class_=`/`id=`. Selectors: `.class`, `.a.b`, `#id`, a component's class name (`\"Rating\"`), an optional `:hover`, `:pressed`/`:active` or `:focus`, and comma lists. More specific selectors win (ids, then classes, then names), then later rules. A selector given again replaces its rule. Returns every rule. See [Stylesheets](/pyzed/theming/styles/#stylesheets).",
                         "params": {"rules": "A `{selector: style}` dict.", "classes": "Classes by keyword: `card={...}` is `\".card\"`."},
                         "example": """
                             pz.stylesheet({
                                 ".card": {"background": "panel", "padding": 16, "radius": 8},
                                 ".card:hover": {"border_color": "accent"},
                             })
                             pz.column([...]).classes("card")
                         """},
    "pyzed.clear_stylesheet": {"desc": "Removes every rule added with `pz.stylesheet`."},
    "pyzed.media": {"desc": "Whether the window being drawn matches a media query, like CSS `@media`. See [Responsive styles](/pyzed/theming/styles/#responsive-styles).",
                    "params": {"query": "`\"max_width: 600\"`, `\"(min_width: 768px) and (orientation: landscape)\"` or a breakpoint (`\"md\"`).",
                               "conditions": "The same by keyword: `min_width`, `max_width`, `min_height`, `max_height`, `orientation`, `theme`."},
                    "example": 'sidebar = None if pz.media("max_width: 600") else self.sidebar()'},
    "pyzed.viewport": {"desc": "The size of the window being drawn, `(width, height)` in logical pixels, like `window.innerWidth` and `innerHeight`."},
    "pyzed.current_breakpoint": {"desc": "The widest breakpoint the window reaches: `\"xs\"` (under 640 px), `\"sm\"`, `\"md\"`, `\"lg\"`, `\"xl\"` or `\"xxl\"`."},
    "pyzed.set_style": {"desc": "Sets the global style for every window, under each window's `style`. Without arguments it clears it.",
                        "params": {"styles": "Styles to merge.", "props": "Properties on top."}},
    "pyzed.Gradient": {"desc": "A linear gradient for backgrounds. Angles follow CSS: 0 up, 90 right, 180 (the default) down. Up to 8 stops.",
                       "params": {"stops": "Colors, spread evenly, or `(offset, color)` pairs with offsets from 0 to 1.", "angle": "Direction in degrees."},
                       "example": 'pz.container(None, height=80).style(background=pz.Gradient(["#f97316", "#7c3aed"], angle=90))'},
    "pyzed.Mask": {"desc": "An opacity mask for a `Paint`: how visible the fill is along a direction. On a gradient it follows the gradient's direction.",
                   "params": {"stops": "Opacities (0 to 1), spread evenly, or `(offset, opacity)` pairs.", "angle": "Direction when the fill is a plain color."}},
    "pyzed.Paint": {"desc": "A fill: a color or `Gradient` with an overall opacity and an optional `Mask`. Works anywhere a background does.",
                    "params": {"fill": "A color or a `Gradient`.", "opacity": "0 to 1, multiplies the fill's own alpha.", "mask": "A `pz.Mask`."},
                    "example": 'pz.Paint("#3b82f6", opacity=0.8, mask=pz.Mask([1, 0]))  # fades out downwards'},
})

_section("ui", "Color picker", {
    "pyzed.ui.ColorPicker": {
        "desc": "A component that picks a color with alpha, a linear gradient (stops you add, drag and remove, plus an angle) or a fill with an opacity mask. `on_change` gets a `\"#rrggbb[aa]\"` string, a `pz.Gradient` or a `pz.Paint`, all valid as a `background`. Pass the picked value back as `value`. See [Styles](/pyzed/theming/styles/#color-picker).",
        "params": {"value": "A color, theme token, `pz.Gradient` or `pz.Paint`.", "alpha": "Shows the alpha bar and field.",
                   "gradients": "Shows the Solid/Gradient switch.", "masks": "Shows the mask editor.",
                   "swatches": "Quick colors (default: the theme's accent and status colors).", "on_change": "Receives `event.value`."},
        "example": """
            ui.ColorPicker(value=self.fill, on_change=lambda e: setattr(self, "fill", e.value))
        """,
    },
    "pyzed.ui.color_swatch": {"desc": "A small square showing a color, gradient or paint over a checkerboard.",
                              "params": {"value": "What to show.", "size": "Side in pixels.", "on_press": "Makes it clickable."}},
    "pyzed.ui.checkerboard": {"desc": "A light/dark checkerboard to draw under translucent colors.",
                              "params": {"width": "Width.", "height": "Height.", "size": "Cell size."}},
})

_section("ui", "Dates and times", {
    "pyzed.ui.Calendar": {
        "desc": "A component with a month to pick a day on (`mode=\"single\"`), a range (`\"range\"`: the first click starts it, the second ends it) or several days (`\"multiple\"`). The title opens a grid of months, then of years. Once clicked it takes the keyboard: arrows move, Enter picks, Page Up/Down change month. See the [Calendar](/pyzed/library/calendar/) page.",
        "params": {"value": "A date (`datetime.date` or `\"2026-10-22\"`), a `(start, end)` pair or a list of dates, by `mode`.",
                   "mode": '`"single"`, `"range"` or `"multiple"`.', "min": "The earliest day that can be picked.",
                   "max": "The latest day that can be picked.",
                   "disabled": 'Days that cannot be picked: dates, weekday names (`"sunday"`) or `"weekends"`.',
                   "first_weekday": '`"monday"`, `"sunday"` or `"saturday"`.', "months": "Months shown side by side.",
                   "week_numbers": "Shows the ISO week number of each row.", "show_outside": "Shows the days of the months around.",
                   "today_button": "Adds a Today link.", "on_change": "Receives `event.value` (a date, a tuple or a list).",
                   "on_month": "Receives `event.value`, the `(year, month)` shown."},
        "members": False,
        "example": """
            ui.Calendar(self.day, on_change=lambda e: setattr(self, "day", e.value))
            ui.Calendar(self.stay, mode="range", months=2, on_change=lambda e: setattr(self, "stay", e.value))
        """,
    },
    "pyzed.ui.DatePicker": {
        "desc": "A component: a date field that opens a calendar below it, in a popup that panels never cut off. It can be typed in `format` (Enter or leaving the field reads it); once clicked, ↑/↓ move the date a day and Page Up/Down a month without opening anything, Alt+↓ opens the calendar and Escape closes it. See the [Date picker](/pyzed/library/date-picker/) page.",
        "params": {"value": "The date (`datetime.date`, ISO text or `None`).", "format": 'How it is written: `"DD/MM/YYYY"`, `"MMM D, YYYY"`... (see `format_date`).',
                   "placeholder": "Hint while empty (default: the format).", "min": "The earliest date.", "max": "The latest date.",
                   "disabled_dates": "Days that cannot be picked (as in `Calendar`).", "first_weekday": '`"monday"`, `"sunday"` or `"saturday"`.',
                   "week_numbers": "Shows week numbers in the calendar.", "clearable": "Shows an x that empties it.",
                   "today_button": "Adds a Today link to the calendar.", "disabled": "Greys it out.", "invalid": "Paints the border in the error color.",
                   "on_change": "Receives `event.value`: a `datetime.date` or `None`.", "on_open": "The calendar opened.", "on_close": "The calendar closed."},
        "members": False,
        "example": """
            ui.DatePicker(self.due, format="DD/MM/YYYY", on_change=lambda e: setattr(self, "due", e.value))
        """,
    },
    "pyzed.ui.DateRangePicker": {
        "desc": "A component: a field for a start and an end date, with two months and quick ranges (Today, Last 7 days, This month...) in its popup. Typed text is two dates separated by `separator`. See the [Date range picker](/pyzed/library/date-range-picker/) page.",
        "params": {"value": "`(start, end)`: dates, ISO text or `None`.", "format": "How each date is written.", "separator": "Text between the two dates.",
                   "placeholder": "Hint while empty.", "min": "The earliest date.", "max": "The latest date.",
                   "disabled_dates": "Days that cannot be picked.", "first_weekday": '`"monday"`, `"sunday"` or `"saturday"`.',
                   "months": "Months shown side by side.", "presets": "Shows the quick ranges.", "clearable": "Shows an x that empties it.",
                   "disabled": "Greys it out.", "invalid": "Paints the border in the error color.",
                   "on_change": "Receives `event.value`: `(start, end)`.", "on_open": "The calendar opened.", "on_close": "The calendar closed."},
        "members": False,
        "example": """
            ui.DateRangePicker(self.period, on_change=lambda e: setattr(self, "period", e.value))
        """,
    },
    "pyzed.ui.TimePicker": {
        "desc": "A component: a time field with columns of hours and minutes (and seconds, and AM/PM with a 12-hour `format`) in a popup. Once clicked, ↑/↓ change it by `minute_step`. See the [Time picker](/pyzed/library/time-picker/) page.",
        "params": {"value": "The time (`datetime.time`, `\"14:30\"` or `None`).", "format": '`"HH:mm"`, `"HH:mm:ss"`, `"h:mm A"`...',
                   "placeholder": "Hint while empty.", "minute_step": "Minutes between the ones offered.", "min": "The earliest time.",
                   "max": "The latest time.", "clearable": "Shows an x that empties it.", "disabled": "Greys it out.",
                   "invalid": "Paints the border in the error color.", "on_change": "Receives `event.value`: a `datetime.time` or `None`.",
                   "on_open": "The list opened.", "on_close": "The list closed."},
        "members": False,
        "example": """
            ui.TimePicker(self.alarm, format="h:mm A", minute_step=15, on_change=lambda e: setattr(self, "alarm", e.value))
        """,
    },
    "pyzed.ui.format_date": {
        "desc": "Writes a date with a pattern of tokens: `YYYY` 2026, `YY` 26, `MMMM` October, `MMM` Oct, `MM` 10, `M` 10, `DD` 05, `D` 5, `dddd` Monday, `ddd` Mon, `HH`/`hh` hours, `mm` minutes, `ss` seconds, `A` AM/PM and `[text]` kept as is. A pattern with `%` is a `strftime` one. Month and day names follow the language of `pyzed.i18n`.",
        "params": {"value": "A date, a datetime, ISO text or `None` (gives `\"\"`).", "fmt": "The pattern.", "language": "A language for the names instead of the current one."},
        "example": 'ui.format_date(day, "dddd, D MMMM YYYY")   # "Monday, 5 October 2026"',
    },
    "pyzed.ui.parse_date": {
        "desc": "Reads a date written with a pattern of `format_date` (month names in the current language or English); ISO `YYYY-MM-DD` always works. Returns `None` when the text is not a date.",
        "params": {"text": "The text.", "fmt": "The pattern.", "language": "The language of the names."},
    },
    "pyzed.ui.format_time": {"desc": "Writes a time (or `\"14:30\"`) with a pattern such as `\"h:mm A\"`.",
                             "params": {"value": "A `datetime.time` or text.", "fmt": "The pattern."}},
    "pyzed.ui.parse_time": {"desc": "Reads a time: `\"14:30\"`, `\"2:30 PM\"`, `\"14:30:05\"`, with `fmt` first. `None` when it is not one.",
                            "params": {"text": "The text.", "fmt": "The pattern."}},
})

_section("ui", "System", {
    "pyzed.ui.file_input": {
        "desc": "A path field with a button that opens the system's file dialog, so nobody types a path by hand. See the [File picker](/pyzed/library/file-input/) page.",
        "params": {"mode": '`"open"` (a file), `"open_many"` (a list), `"save"` or `"folder"`.',
                   "filters": 'Files shown: `{"Images": "png jpg"}` or `"Images: png, jpg"`.', "title": "The dialog's title.",
                   "directory": "Where the dialog opens (default: the folder of the current path).", "file_name": "The name suggested when saving.",
                   "button": "Text for the button instead of a folder icon.", "editable": "`False` keeps the path from being typed.",
                   "invalid": "Paints the border in the error color.", "on_change": "Receives the path (a list with `\"open_many\"`)."},
        "example": 'ui.file_input(self.photo, self.set_photo, filters={"Images": "png jpg"})',
    },
    "pyzed.ui.system.pick": {
        "desc": "The system's file dialog as a `Command`: return it from a callback and `then` receives what the user chose (a path, a list of paths with `\"open_many\"`, or `None` when they cancel). `ui.file_input` uses it.",
        "params": {"then": "Called with the result.", "mode": '`"open"`, `"open_many"`, `"save"` or `"folder"`.',
                   "title": "The dialog's title.", "filters": 'Files shown: `{"Images": "png jpg"}` or `"Images: png, jpg"`.',
                   "directory": "Where the dialog opens.", "file_name": "The name suggested when saving."},
        "example": 'ui.button("Open…", lambda: ui.system.pick(self.load, filters="Text: txt, md"))',
    },
    "pyzed.ui.DropZone": {
        "desc": "A component that takes files dragged from the system's file manager and dropped on the window, and opens the file dialog on a click. It lights up while files are dragged over the window and keeps the dropped paths in `files`. The window's `on_file_drop` hook hands each file to the zone under the pointer, else to one whose `accept` lists its type. See the [Drop zone](/pyzed/library/drop-zone/) page.",
        "params": {"text": "The main text (default: Drop files here).", "hint": "The line under it.", "icon_name": "Its icon.",
                   "accept": 'Extensions (`["png", "jpg"]`), patterns (`"*.tar.gz"`) or `"folder"`; empty takes everything.',
                   "multiple": "`False` keeps only the last file.", "browse": "A click opens the file dialog.",
                   "show_files": "Lists the files under the text (each with an x).", "files": "The dropped paths.",
                   "disabled": "Takes nothing.", "live": "`False` draws it without taking files (the designer's canvas).",
                   "on_drop": "Receives `event.value`: one dropped path (once per file).", "on_files": "Receives `event.value`: the list of files.",
                   "on_reject": "Receives a path it does not accept.", "on_enter": "Files are dragged over the window.",
                   "on_leave": "The drag left without dropping."},
        "members": False,
        "example": 'ui.DropZone(accept=["png", "jpg"], on_drop=lambda e: self.photos.append(e.value))',
    },
})

_section("ui", "Agent", {
    "pyzed.ui.ToolCall": {
        "desc": "A component for one action of an AI agent, drawn like in Zed's Agent panel: a line with its icon, what it does and where (it unfolds to show the input and the output), or a card for edits and commands, with the diff or the output. While `status` is `\"waiting\"` it asks right on the card: Always allow, Allow or Reject. See [AI agents](/pyzed/editor/ai-agents/).",
        "params": {"title": "What it does (\"Edit file\").", "detail": "What it works on, in a monospace font.",
                   "kind": "ACP's kind: `read`, `edit`, `delete`, `move`, `search`, `execute`, `think`, `fetch` or `other` (its icon).",
                   "status": "`pending`, `running`, `waiting`, `done`, `failed` or `rejected`.",
                   "input": "The arguments (a dict or text).", "output": "The answer (text or a dict).",
                   "images": "PNG bytes shown under the output.",
                   "diffs": "The edits it made: `{\"path\", \"old\", \"new\"}` dicts, shown as colored diffs (see `ui.diff_view`).",
                   "progress": "What it printed so far (a command's output); its last lines show under the header while it runs.",
                   "allow_always": "Shows Always allow.",
                   "theme": "Theme.", "on_allow": "Allow was pressed.", "on_allow_always": "Always allow was pressed.",
                   "on_deny": "Reject was pressed."},
        "example": """
            ui.ToolCall(title="Edit file", detail="ui/main.py", kind="edit", status=self.status,
                        on_allow=lambda e: self.answer(True), on_deny=lambda e: self.answer(False))
        """,
    },
    "pyzed.ui.Plan": {
        "desc": "A component for an agent's plan: a checklist with `done/total` in its header, which folds it.",
        "params": {"steps": "`{\"step\": text, \"status\": \"pending\" | \"in_progress\" | \"done\"}` dicts.",
                   "running": "Spins the step in progress.", "theme": "Theme."},
        "example": 'ui.Plan(steps=[{"step": "Add the form", "status": "done"}, {"step": "Wire it", "status": "in_progress"}])',
    },
    "pyzed.ui.EditsBar": {
        "desc": "A component listing the files an agent changed, like Zed's edits bar: `3 files changed` with Reject all and Keep all, unfolding to one row per file with its diff stat, Reject and Keep.",
        "params": {"files": "Dicts or objects with `path` and optional `added` and `removed` line counts.", "theme": "Theme.",
                   "on_keep": "Keep all.", "on_reject": "Reject all.", "on_keep_file": "Keep on a file (`event.value` is its path).",
                   "on_reject_file": "Reject on a file.", "on_open": "A file was clicked."},
        "example": 'ui.EditsBar(files=[{"path": "ui/main.py", "added": 12, "removed": 3}], on_keep=lambda e: self.keep())',
    },
    "pyzed.ui.ThreadHistory": {
        "desc": "A component for past conversations: a search box and the threads grouped by day (Today, Yesterday, This week, This month, Older), each with a delete button.",
        "params": {"threads": "Dicts or objects with `id`, `title`, `updated` (a timestamp) and an optional `detail`.",
                   "selected": "The id of the open thread.", "theme": "Theme.", "on_open": "A thread was picked (`event.value` is its id).",
                   "on_delete": "Delete was pressed on a thread."},
        "example": "ui.ThreadHistory(threads=self.threads, on_open=lambda e: self.open(e.value))",
    },
    "pyzed.ui.AuthPrompt": {
        "desc": "A component that asks to sign in, like Zed when an agent needs it: one button per way to sign in, then, while one runs, what is happening (the browser or a terminal is open), a code to type when there is one, Open the page again and Cancel.",
        "params": {"title": "The heading.", "detail": "A line under it.", "methods": "Dicts with `id`, `name`, optional `description` and `icon`; the first is the main one.",
                   "waiting": "The id of the method in progress (`\"\"` when none).", "waiting_text": "What to show while waiting.",
                   "code": "A code to type (device sign-in).", "url": "The page that was opened.", "error": "An error to show.",
                   "icon_name": "The icon.", "theme": "Theme.", "on_pick": "A method was picked (`event.value` is its id).",
                   "on_cancel": "Cancel.", "on_open_url": "Open the page again.", "on_copy": "The code was copied."},
        "example": 'ui.AuthPrompt(title="Sign in to Gemini", methods=[{"id": "google", "name": "Log in with Google"}], on_pick=self.sign_in)',
    },
    "pyzed.ui.ServiceRow": {
        "desc": "A component for one thing an agent uses (an MCP server, an external agent, a skill), like the rows of Zed's agent settings: a status dot, the name and command, an on/off switch, a main button and a `⋯` menu.",
        "params": {"name": "Name.", "detail": "The command or URL, in a monospace font.", "summary": "A line about it.",
                   "icon_name": "The icon.", "status": "`running`, `starting`, `error`, `off`, `installed`, `missing` or `update` (the dot's color).",
                   "status_text": "The dot's tooltip; shown under the name for errors and updates.", "version": "A version or a source.",
                   "enabled": "The switch (`None` hides it).", "busy": "Shows a spinner.", "primary": "Text of the main button (Update, Install…).",
                   "actions": "`ui.MenuItem` entries of the `⋯` menu.", "theme": "Theme.", "on_toggle": "The switch was flipped.",
                   "on_primary": "The main button was pressed."},
        "example": 'ui.ServiceRow(name="github", detail="npx -y @modelcontextprotocol/server-github", status="running", enabled=True)',
    },
    "pyzed.ui.Catalog": {
        "desc": "A component for things to install with a search box (agents from a registry, servers, skills…): each row shows Install, Installed or Update to a newer version.",
        "params": {"items": "Dicts or objects with `id`, `name` and optional `version`, `description`, `installed` and `update`.",
                   "busy": "The id being installed (a spinner).", "height": "Height of the list.", "theme": "Theme.",
                   "on_install": "Install or Update was pressed (`event.value` is the id)."},
        "example": "ui.Catalog(items=self.registry, busy=self.installing, on_install=lambda e: self.install(e.value))",
    },
    "pyzed.ui.context_meter": {"desc": "How full a model's context window is, like Zed's token counter: a small ring and `48k / 200k`, yellow past 80% and red past 95%.",
                               "params": {"used": "Tokens in use.", "limit": "The model's window.", "theme": "Theme."}},
    "pyzed.ui.format_tokens": {"desc": "A short token count: `950`, `4.5k`, `48k`, `1.25M`.", "params": {"count": "Tokens."}},
    "pyzed.ui.diff_view": {"desc": "An edit as Zed shows it in a thread: the file's name, then the changed lines (green added, red removed) with a few lines around them.",
                           "params": {"diff": "A dict with `path`, `old` and `new` (the texts before and after).", "theme": "Theme.",
                                      "max_lines": "Lines shown before `… N more lines`.",
                                      "height": "The most it grows to, in pixels; more lines scroll inside it (long lines scroll sideways)."},
                           "example": 'ui.diff_view({"path": "main.py", "old": "x = 1\\n", "new": "x = 2\\n"})'},
})

_section("ui", "Instruments", {
    "pyzed.ui.led": {
        "desc": "A round LED from Pyzed's brand: lit with a soft glow in the theme's `led` color (amber in the Pyzed themes) or dark in `led_off`.",
        "params": {"on": "Lit or not.", "color": "Color token or hex instead of `led`.", "size": "Diameter.",
                   "glow": "`False` draws it without the glow."},
        "example": """
            pz.row([ui.led(self.recording), ui.label("REC", mono=True)], spacing=6, align="center")
        """,
    },
    "pyzed.ui.led_toggle": {
        "desc": "A toggle that shows its state with an LED next to a small mono label in capitals, like the SNAP and GUIDES switches of Pyzed Design's canvas.",
        "params": {"label": "Text (shown in capitals).", "on": "The state.", "on_toggle": "Receives the new state.",
                   "color": "LED color token or hex.", "tooltip": "Tooltip text.", "keys": "Shortcut shown in the tooltip.",
                   "height": "Height."},
        "example": """
            ui.led_toggle("Snap", self.snap, lambda on: setattr(self, "snap", on))
        """,
    },
    "pyzed.ui.lcd": {
        "desc": "An LCD readout: the parts in amber mono on the theme's `display` color, split by dim bars (`None` and `\"\"` are skipped).",
        "params": {"parts": "Texts or numbers.", "size": "Text size.", "height": "Height (`None` fits the text).",
                   "color": "Text color token or hex instead of `display_text`."},
        "example": """
            ui.lcd(f"{self.fps} FPS", "wgpu")
        """,
    },
    "pyzed.ui.theme_rack": {
        "desc": "Themes to pick from as a rack of modules: an LED lit on the current one, its name, eight swatches of its colors and a moon or a sun for dark and light. Pyzed Design's Settings use it.",
        "params": {"themes": "`Theme` objects (`pz.themes.all()`).", "current": "Name of the current theme.",
                   "on_pick": "Called with the clicked theme's name.", "columns": "Modules per row."},
        "example": """
            ui.theme_rack(pz.themes.all(), self.theme.name, lambda name: setattr(self, "theme", name))
        """,
    },
})
_section("theme", "Logo (pyzed.brand)", {
    "pyzed.brand.mark": {
        "desc": "Pyzed's mark (the python that draws the “p”) as an SVG widget tinted with a theme color.",
        "params": {"size": "Height in pixels.", "color": "Color token or hex (`text_accent` by default).", "theme": "Theme."},
        "example": """
            ui.title_bar([pz.brand.mark(16), ui.label("My app")], [])
        """,
    },
    "pyzed.brand.wordmark": {
        "desc": "The “pyzed” wordmark, with the python as its “p”; the dark version on dark themes.",
        "params": {"height": "Height in pixels.", "theme": "Theme."},
    },
})


_section("ui", "Icon picker", {
    "pyzed.ui.IconPicker": {
        "desc": "A component that picks a Lucide icon: a search box (names and tags), a category drop-down and a grid that only builds the rows in view. Enter picks the first match. `on_change` gets the icon's name (`\"\"` when cleared); pass it back as `value`. See the [Icon picker](/pyzed/library/icon-picker/) page.",
        "params": {"value": "The picked icon's name.", "columns": "Icons per row.", "height": "Height of the grid.",
                   "clearable": "Shows a button that clears the icon.", "autofocus": "Focuses the search box when it appears.",
                   "on_change": "Receives `event.value`."},
        "example": """
            ui.IconPicker(value=self.icon, on_change=lambda e: setattr(self, "icon", e.value))
        """,
    },
    "pyzed.ui.icon_picker_dialog": {
        "desc": "A dialog with an `IconPicker` that picks on a click; use it as the dialog of `ui.dialog_layer`. The search box gets the focus.",
        "params": {"value": "The current icon.", "on_pick": "Called with the clicked icon's name (`\"\"` when cleared).",
                   "on_close": "The close button.", "title": "Default: \"Choose an icon\", translated.", "columns": "Icons per row.",
                   "clearable": "Shows the \"No icon\" button.", "key": "Component key, for several pickers in one view.",
                   "theme": "Theme."},
        "example": """
            ui.dialog_layer(page, ui.icon_picker_dialog(self.icon, self.pick, on_close=self.close) if self.picking else None,
                            on_dismiss=self.close)
        """,
    },
    "pyzed.ui.icon_grid": {
        "desc": "The bare grid of icons, virtualized: only the rows in view are built, so thousands of icons cost the same as a few.",
        "params": {"names": "Icon names, in order.", "on_pick": "Called with the clicked name.", "selected": "The highlighted name.",
                   "columns": "Icons per row.", "cell": "Side of each cell in pixels.", "height": "Height of the grid.",
                   "id": "Id of the scrollable, for `Command.scroll_to`.", "theme": "Theme.",
                   "cursor": "The icon the keyboard is on, outlined.",
                   "on_move": "Called with the icon the arrows move to; it lets the grid take the keyboard."},
    },
})

# -- Everything else, described by the code's own docstrings ------------------
# Entries with "docstring": True show the full docstring (parameters are described in its text).
# The Spanish file must give each of them a "desc".
_D = {"docstring": True}


def _doc(*names):
    return {name: dict(_D) for name in names}


_section("app", "Hot reload", {
    **_doc("pyzed.hot_reload.enable", "pyzed.hot_reload.current", "pyzed.hot_reload.is_reloading",
           "pyzed.hot_reload.enabled_by_env", "pyzed.hot_reload.Reloader", "pyzed.hot_reload.ReloadError",
           "pyzed.hot_reload.Change", "pyzed.hot_reload.remember"),
}, before="Languages")
_section("app", "Events and components", _doc(
    "pyzed.component.State", "pyzed.component.StateInfo", "pyzed.component.PropInfo", "pyzed.component.find",
    "pyzed.component.registered", "pyzed.component.render_pass", "pyzed.events.EventInfo",
    "pyzed.events.accepts_argument",
))
_section("app", "Events and components", {
    "pyzed.component.LIFECYCLE_EVENTS": {"desc": "Names of the lifecycle events every component raises (`mount`, `unmount`...).", "no_signature": True},
    "pyzed.events.CATALOG": {"desc": "Every event name Pyzed knows, mapped to its `EventInfo` (what raises it and what `event.value` holds).", "no_signature": True},
    "pyzed.events.COMMON": {"desc": "The events every widget accepts through `widget.on(...)` (click, hover, focus, keys...).", "no_signature": True},
})
_section("app", "Languages", _doc("pyzed.i18n.normalize"))
_section("widgets", "Layout", _doc("pyzed.layout.FlexItem"))
_section("app", "Built-in reference", {
    **_doc("pyzed.reference.Browser", "pyzed.reference.Entry", "pyzed.reference.Page", "pyzed.reference.Provider",
           "pyzed.reference.register", "pyzed.reference.entries", "pyzed.reference.sections",
           "pyzed.reference.search", "pyzed.reference.page", "pyzed.reference.lookup",
           "pyzed.reference.languages", "pyzed.reference.tables_as_lists", "pyzed.reference.display_name",
           "pyzed.reference.summary"),
})
_section("ui", "Console and help", _doc("pyzed.ui.reference_browser"))
_section("widgets", "Styles", _doc(
    "pyzed.style.global_style", "pyzed.style.named_styles", "pyzed.style.apply_global", "pyzed.style.themed",
    "pyzed.style.to_hex", "pyzed.style.paint_from_dict",
))

PAGES.append({
    "slug": "designer",
    "title": "Visual designer (pyzed.designer)",
    "description": "API reference for pyzed.designer: run, open and build forms from Python code, and register components and templates.",
    "order": 10,
    "intro": """
        `pyzed.designer` is the code side of the [visual designer](/pyzed/editor/): run `.pzform` files,
        open forms as windows, build forms in code, and extend the Insert panel with your own components and
        templates. [Designed components](/pyzed/editor/component-designer/) (`.pzcomp`) are loaded from here too.

        ```python
        from pyzed import designer

        designer.run("ui/main.pzform", reload=True)
        ```
    """,
    "sections": [
        ("Running forms", _doc(
            "pyzed.designer.run", "pyzed.designer.load", "pyzed.designer.open_form", "pyzed.designer.open_window",
            "pyzed.designer.form_window", "pyzed.designer.new_form", "pyzed.designer.save",
            "pyzed.designer.open_document", "pyzed.designer.design",
        )),
        ("Forms and controls", _doc(
            "pyzed.designer.Form", "pyzed.designer.Control", "pyzed.designer.Event", "pyzed.designer.FormApp",
            "pyzed.designer.FormWindow", "pyzed.designer.Document",
        )),
        ("Data binding and validation", {
            **_doc("pyzed.designer.binding.check", "pyzed.designer.binding.translate", "pyzed.designer.binding.read", "pyzed.designer.binding.write", "pyzed.designer.binding.has", "pyzed.designer.binding.evaluate", "pyzed.designer.binding.bound_prop", "pyzed.designer.binding.two_way", "pyzed.designer.binding.rules_for", "pyzed.designer.binding.load_texts"),
            "pyzed.designer.binding.BIND_PROPS": {"desc": "The property each control type binds, and whether the user edits it (two-way): `{type: (property, two_way)}`.", "no_signature": True},
        }),
        ("Components", _doc(
            "pyzed.designer.Component", "pyzed.designer.Prop", "pyzed.designer.RenderContext",
            "pyzed.designer.register", "pyzed.designer.component", "pyzed.designer.all_components",
            "pyzed.designer.categories", "pyzed.designer.Template", "pyzed.designer.register_template",
            "pyzed.designer.templates",
        )),
        ("Designed components", _doc(
            "pyzed.designer.new_component", "pyzed.designer.load_component", "pyzed.designer.import_component",
            "pyzed.designer.discover", "pyzed.designer.SceneDocument", "pyzed.designer.Scene",
            "pyzed.designer.SceneComponent", "pyzed.designer.render",
        )),
        ("Layout helpers", _doc(
            "pyzed.designer.align", "pyzed.designer.distribute", "pyzed.designer.same_size", "pyzed.designer.snap",
            "pyzed.designer.smart_guides", "pyzed.designer.anchored",
        )),
        ("Designer app", {
            "pyzed.designer.Designer": {"docstring": True, "members": False},
            **_doc("pyzed.designer.EditorSettings", "pyzed.designer.History",
                   "pyzed.designer.theme_for"),
            "pyzed.designer.COMMON_EVENTS": {"desc": "Events every control can handle in the designer's Events dock.", "no_signature": True},
            "pyzed.designer.FORM_EVENTS": {"desc": "Events of the form itself (`load`, `close`, `resize`, `key`...).", "no_signature": True},
        }),
    ],
})

# -- Animation ----------------------------------------------------------------
_section("widgets", "Animation", {
    **_doc("pyzed.Animation", "pyzed.Trigger", "pyzed.define_animation", "pyzed.presence", "pyzed.stagger",
           "pyzed.set_reduced_motion", "pyzed.animation.reduced_motion", "pyzed.system_reduced_motion", "pyzed.animation.animation",
           "pyzed.animation.presets", "pyzed.animation.ease", "pyzed.animation.window_animations"),
    "pyzed.animation.PRESETS": {"desc": "Every named animation (the built-in presets and the ones added with `define_animation`), mapped to its `Animation`. See [the preset list](/pyzed/animation/presets/).", "no_signature": True},
    "pyzed.animation.CATEGORIES": {"desc": "Preset categories: `entrance`, `exit`, `attention`, `interaction` and `loop`.", "no_signature": True},
    "pyzed.animation.EASINGS": {"desc": "Easing names (`linear`, `ease`, `ease_out_cubic`, `ease_out_back`, `spring`...). `animate()` also takes `(x1, y1, x2, y2)` cubic Béziers and `\"steps(n)\"`.", "no_signature": True},
    "pyzed.animation.TRIGGERS": {"desc": "What plays an animation: `mount`, `hover`, `press`, `focus`, `click`, `active` and `manual` (each time `key` changes; a `pz.Trigger` given to `on=` uses it).", "no_signature": True},
    "pyzed.animation.PROPERTIES": {"desc": "The properties animations and transitions change: `opacity`, `x`, `y`, `scale`, `background`, `border_color`, `color`, `radius`, `border_width`, `glow` and `glow_color`.", "no_signature": True},
    "pyzed.animation.WINDOW_TRANSITIONS": {"desc": "Names for `Window.transition` (`fade`, `zoom`, `pop`, `slide_up`, `slide_down`, `slide_left`, `slide_right`) mapped to their `(opening, closing)` presets.", "no_signature": True},
})

_section("widgets", "Timeline animations", _doc(
    "pyzed.Clip", "pyzed.Track", "pyzed.Key", "pyzed.Call", "pyzed.AnimationPlayer", "pyzed.AnimationLibrary",
    "pyzed.load_animations",
))


# -- Large data: virtualization and memoization -----------------------------
_section("widgets", "Large data", {
    "pyzed.virtual_column": {
        "desc": "A column of `count` rows of the same height that only builds the rows in view: `item(index)` is called when row `index` scrolls into view, and rows that leave it are dropped. A column of a million rows costs the same as one of fifty. Put it in a `scrollable` (it virtualizes against the visible area of the closest one, or the window).",
        "params": {
            "count": "Number of rows.",
            "item": "Function that receives a row index and returns its widget.",
            "item_height": "Height of every row, in pixels.",
            "spacing": "Space between rows, in pixels.",
            "overscan": "Extra rows built above and below the visible ones, so fast scrolling shows no gaps.",
            "reveal": "Row to keep in view, such as the selected one: the `scrollable` moves just enough when it changes.",
        },
        "example": """rows = load_logs()          # a list with 500 000 entries

pz.scrollable(
    pz.virtual_column(len(rows), lambda i: pz.text(rows[i]), item_height=20),
    id="logs", height="fill",
)""",
    },
    "pyzed.memo": {
        "desc": "Decorator that caches what a view function returns by its arguments, so the next `view()` reuses the same widget tree while they don't change. Pass everything the subtree depends on as arguments. Lists, dicts and sets compare by contents, other unhashable objects by identity; the current theme and language are always part of the key. `function.cache_clear()` empties its cache.",
        "params": {
            "function": "The function to memoize (when used as `@pz.memo`).",
            "maxsize": "How many results to keep per function (least recently used are dropped).",
        },
        "example": """@pz.memo
def sidebar(files: tuple, selected: str):
    return pz.column([ui.list_item(f, selected=f == selected) for f in files])""",
    },
    "pyzed.clear_memos": {"desc": "Empties the cache of every `@pz.memo` function."},
    "pyzed.memo_stats": {"desc": "Returns `{\"hits\": n, \"misses\": m}`: how many calls of memoized functions were answered from the cache and how many built their result."},
})
_section("ui", "Lists, tree and menus", {
    "pyzed.ui.virtual_list": {
        "desc": "A scrolling list that only builds the rows in view, for thousands or millions of items. `render(item)` returns the widget for one item and is called when it scrolls into view. Every row has the same height.",
        "params": {
            "items": "The items: a list or any sequence (other iterables are turned into a list).",
            "render": "Function that receives an item and returns its widget.",
            "item_height": "Height of every row, in pixels.",
            "overscan": "Extra rows built above and below the visible ones.",
            "on_scroll": "Callable that receives the scroll viewport, as in `pz.scrollable`.",
            "reveal": "Index of a row to keep in view (the selected one).",
        },
    },
})
_section("app", "Forms and validation", {
    "pyzed.validation_errors": {
        "desc": "Turns a validation error into `{field: message}`, ready for `ui.field(..., error=)`. Accepts a Pydantic or SQLModel `ValidationError`, a Django `ValidationError`, the JSON of a FastAPI 422 response (`{\"detail\": [...]}`) or its `detail` list. Nested fields are joined with dots and errors that belong to no field use the key `\"\"`. Only the first message of each field is kept. See [Integrations](/pyzed/integrations/overview/#validation-errors-on-each-field).",
        "params": {"error": "The error, or the JSON of the response."},
        "example": """try:
    item = ItemIn.model_validate(self.draft)
except ValidationError as error:
    self.errors = pz.validation_errors(error)

ui.field("Price", ui.input(self.draft["price"], self.set_price), error=self.errors.get("price"))""",
    },
})

# -- Games ----------------------------------------------------------------------------------
_G = {"docstring": True, "members": False}
PAGES.append({
    "slug": "game",
    "title": "Games (pyzed.game)",
    "description": "API reference for pyzed.game: held keys, movement, collisions, pixel sprites, particles and screen shake for real-time games on a pz.canvas.",
    "order": 11,
    "intro": """
        `pyzed.game` holds small helpers for real-time games: held keys, movement, collisions, pixel
        sprites, particles and screen shake. They are plain Python built on [`pyzed.draw`](/pyzed/reference/draw/),
        so they also work in screenshots and tests. See [Making games](/pyzed/games/) for complete examples.

        ```python
        from pyzed import draw, game

        def tick(self, dt):                      # pz.frames(self.tick) in subscriptions()
            self.x += game.axis(("left", "a"), ("right", "d")) * 300 * dt
            self.sparks.update(dt)

        def view(self):
            return pz.canvas([draw.background("#0b0e14"), *game.glow(self.x, 200, 18, "#74ade8"),
                              *self.sparks.shapes()], width=400, height=300)
        ```
    """,
    "sections": [
        ("Keys", {
            "pyzed.game.pressed": {**_G, "desc": 'The keys held down right now, as a `frozenset` of names without modifiers (`"left"`, `"space"`, `"a"`…). Also available as `pz.pressed()`.'},
            "pyzed.game.is_pressed": {**_G, "desc": "Whether any of `keys` is held down (`held` replaces `pressed()`, for tests). Also available as `pz.is_pressed()`."},
            "pyzed.game.axis": {**_G, "desc": '`-1`, `0` or `1` from two groups of keys: `axis(("left", "a"), ("right", "d"))`.'},
            "pyzed.game.vector": {**_G, "desc": "A direction `(x, y)` of length 0 or 1 from four groups of keys (arrows and WASD by default); diagonals are normalized."},
        }),
        ("Math", {
            "pyzed.game.clamp": {**_G, "desc": "`value` limited to `[low, high]`."},
            "pyzed.game.lerp": {**_G, "desc": "The value `t` of the way from `a` to `b` (`t` from 0 to 1)."},
        }),
        ("Collisions", {
            "pyzed.game.Rect": {**_G, "desc": "An axis-aligned box (`x`, `y` is the top-left corner) with `left`, `right`, `top`, `bottom`, `center`, `overlaps(other)`, `contains(x, y)`, `moved(dx, dy)` and `shape(**paint)` (a `draw.rect`)."},
            "pyzed.game.circle_rect": {**_G, "desc": "Where a circle hits a `Rect`: the push-out direction `(nx, ny)`, or `None`. A ball bounces with `if nx: vx = abs(vx) * nx` and `if ny: vy = abs(vy) * ny`."},
        }),
        ("Drawing", {
            "pyzed.game.rgba": {**_G, "desc": '`color` (`"#rrggbb[aa]"` or a tuple) as an `(r, g, b, a)` tuple with `alpha` applied.'},
            "pyzed.game.glow": {**_G, "desc": "A soft light: translucent circles growing around `(x, y)` (bloom on a canvas). `strength` is the opacity of the innermost halo; `core=False` leaves out the solid circle."},
            "pyzed.game.sprite": {**_G, "desc": "Pixel art from text: each character of `rows` is a pixel colored by `palette` (missing characters are transparent). One shape per color, so a sprite stays cheap whatever its size."},
        }),
        ("Effects", {
            "pyzed.game.Particles": {**_G, "desc": "Sparks, smoke, explosions: short-lived dots that move, fall and fade out. Call `burst(x, y, …)` when something happens, `update(dt)` every frame and draw `shapes()`; `gravity`, `drag` and `limit` tune them."},
            "pyzed.game.Shake": {**_G, "desc": "Screen shake: `kick(8)` on a hit, `update(dt)` every frame, and start the canvas shapes with `*shake.shapes()` (a translate) so everything moves together."},
        }),
    ],
})

# -- Services --------------------------------------------------------------------------------
_V = {"docstring": True, "members": False}
PAGES.append({
    "slug": "services",
    "title": "Services (pyzed.services)",
    "description": "API reference for pyzed.services: timers, shortcuts, file watchers, processes, background workers, web requests, the clipboard, settings, file dialogs, notifications and tray icons for Python desktop apps.",
    "order": 10.5,
    "intro": """
        Services raise events but draw nothing: they are the non-visual components of Pyzed Design
        ([the tray under the form](/pyzed/editor/non-visual-components/)) and work the same in a
        `pz.App` or a script. Handlers go in `on_<event>=`; events raised by a background thread reach
        them on the app's thread. See the [Services guide](/pyzed/guides/services/).

        ```python
        watcher = pz.FileWatcher("inbox", pattern="*.csv", on_created=self.import_file)
        watcher.start()
        ```
    """,
    "sections": [
        ("Time and keys", {
            "pyzed.Timer": {**_V, "desc": "Raises `tick` (with the count) every `interval` milliseconds while it is running; `repeat=False` ticks once. Return `subscriptions()` from your app's `subscriptions`."},
            "pyzed.Shortcut": {**_V, "desc": 'Raises `activate` when one of its `keys` is pressed (`"ctrl-s"`, `"Ctrl+S"`, several separated by commas; `mod-` is Cmd on macOS and Ctrl elsewhere). Call `handle(combo)` from `on_key`.'},
        }),
        ("Files and programs", {
            "pyzed.FileWatcher": {**_V, "desc": "Watches a folder or a file and raises `created`, `modified` and `deleted` (a path) and `change` (the changed paths), checking every `interval` milliseconds. `start()`, `stop()`, `running`."},
            "pyzed.Process": {**_V, "desc": "Runs a program and raises `output` and `error_output` for every line it prints, `finished` with its exit code, `started` and `failed`. `start()`, `write()`, `kill()`, `wait()`."},
            "pyzed.Worker": {**_V, "desc": "Runs `work(value)` in a background thread with `run(value)`; `report()` raises `progress`, the result arrives in `done` and an exception in `failed`. `cancel()` sets `cancelled`."},
        }),
        ("Network", {
            "pyzed.HttpRequest": {**_V, "desc": "Calls a web address in the background: `send()` raises `response` with an `HttpResponse` (error statuses included) or `failed` when there was no answer. `json=` sends JSON."},
            "pyzed.HttpResponse": {**_V, "desc": "A web server's answer: `status`, `ok`, `headers`, `content` (bytes), `text` and `json()`."},
        }),
        ("System", {
            "pyzed.Clipboard": {**_V, "desc": "The system clipboard: `copy(text)` and `paste()` return commands; with `watch=True` it raises `change` when something new is copied."},
            "pyzed.Settings": {**_V, "desc": "Values kept between runs: a dict saved as JSON in the user's settings folder at every change, with `defaults`; raises `change` with `(key, value)`."},
            "pyzed.FileDialog": {**_V, "desc": 'The system\'s file dialog: `show()` returns the command that opens it in `mode` `"open"`, `"open_many"`, `"save"` or `"folder"`; raises `chosen` or `cancelled`.'},
            "pyzed.Notification": {**_V, "desc": "A desktop notification: `show(text)` shows it and returns whether it could; raises `shown` or `failed`."},
            "pyzed.TrayIcon": {**_V, "desc": "An icon in the system tray with a `tooltip` and a `menu` (a list, or text with one item per line: `-` separator, `[x]` check, indented submenu): `show()` returns whether it could, `hide()`, `checked(item)`; raises `click`, `double_click` (Windows), `menu` and `failed`. On Linux it is a StatusNotifierItem, without GTK."},
            "pyzed.TrayItem": {**_V, "desc": "An entry of a `TrayIcon` menu: `text`, `id` (what `menu` receives), `enabled`, `checked` and `items` for a submenu."},
        }),
        ("Operating system (pyzed.system)", {
            "pyzed.SystemInfo": {**_V, "desc": 'What the computer is: `os` (`"Windows"`, `"macOS"`, `"Linux"`), `os_version`, `machine`, `hostname`, `user`, `home`, `language`, `cpu_count`, `python_version`, `memory_total`, plus `memory_available`, `disk_free` and `disk_total` read when asked. `env(name)` reads a variable, `folder("documents")` finds the user\'s folders. With `interval` above 0, `start()` raises `update` with `snapshot()` every so often.'},
            "pyzed.Launcher": {**_V, "desc": "Opens files, folders and links with the app the system uses for them: `open(target)`, `reveal(path)` (selected in the file manager) and `email(to, subject, body)`; raises `opened` or `failed`."},
            "pyzed.NetworkMonitor": {**_V, "desc": "Notices when the computer goes online or offline by reaching `host` every `interval` milliseconds in the background: `online`, `check()`, `start()`, `stop()`; raises `change`, `online` and `offline`."},
            "pyzed.PowerMonitor": {**_V, "desc": "The battery: `percent`, `plugged` and `has_battery`; every `interval` milliseconds raises `change`, `low` (under `low_level` while unplugged), `plugged` and `unplugged`."},
        }),
    ],
})
_page("command")["sections"][0][1]["pyzed.Command.save_file"] = {
    "desc": "Opens the system's \"Save as\" dialog and calls `then(paths)` with the chosen path in a list (an empty list when it is cancelled).",
    "params": {"then": "Callable that receives the list with the path.", "title": "The dialog's title.",
               "filters": "A list of `(name, extensions)` pairs, like `[(\"Images\", [\"png\", \"jpg\"])]`.",
               "directory": "The folder it opens in.", "file_name": "The name it suggests."},
}

# -- IoT -------------------------------------------------------------------------------------
PAGES.append({
    "slug": "iot",
    "title": "IoT and devices (pyzed.iot)",
    "description": "API reference for pyzed.iot: serial and USB serial ports, MQTT, WebSocket, UDP and TCP sockets, Modbus TCP and RTU, mDNS/SSDP network discovery and Bluetooth LE for Python desktop apps.",
    "order": 10.6,
    "intro": """
        Services that talk to devices: boards on a serial port, MQTT brokers, WebSockets, UDP and TCP
        sockets, Modbus PLCs and meters, Bluetooth LE gadgets and what answers on the local network.
        They work like the [services](/pyzed/reference/services/): handlers go in `on_<event>=`, the
        connection runs in a thread of its own and events reach the handlers on the app's thread. In
        Pyzed Design they are the components of the IoT category. See the
        [IoT guide](/pyzed/guides/iot/).

        ```python
        board = pz.SerialPort(match="arduino", baud_rate=115200, on_line=self.reading)
        board.connect()

        mqtt = pz.MqttClient("broker.local", subscribe="home/#", on_message=self.received)
        mqtt.connect()
        mqtt.publish("home/lamp/set", "on")
        ```

        Every connection has `connect()`, `disconnect()`, `connected`, `running` and the events
        `connected`, `disconnected` and `failed`; with `reconnect` (milliseconds) it comes back by itself.
    """,
    "sections": [
        ("Serial ports", {
            "pyzed.SerialPort": {**_V, "desc": 'A serial or USB serial port (Arduino, ESP32, Pico, GPS...): `port` names it (`"COM3"`, `"/dev/ttyUSB0"`) or, empty, the first one `match` names (`"arduino"`, `"2341:0043"`; empty: the first USB port). Raises `data` (bytes) and `line` (text); `write()`, `send_line()`, `reset()` (DTR), `set_baud_rate()`. `SerialPort.ports(match)` lists the ports. Opens the device again when it comes back (`reconnect`, 1000 ms by default).'},
            "pyzed.SerialWatcher": {**_V, "desc": "Notices serial devices being plugged in and unplugged, every `interval` milliseconds: `plugged` and `unplugged` with a `PortInfo` (`name`, `kind`, `vid`, `pid`, `usb_id`, `manufacturer`, `product`, `description`), `change` with the list; `ports` is the last list."},
        }),
        ("Messages and sockets", {
            "pyzed.MqttClient": {**_V, "desc": 'An MQTT 3.1.1 client (Mosquitto, Home Assistant, EMQX...): `publish(topic, payload, qos, retain)`, `subscribe(topic)`, `unsubscribe()` and `on_topic(pattern, handler)` with the wildcards `+` and `#`. Each message raises `message` with an `MqttMessage` (`topic`, `payload`, `text`, `value`, `json()`); `last` keeps the last one of each topic. TLS, logins, QoS 0, 1 and 2, a last will, and the subscriptions kept after every reconnection (2000 ms by default).'},
            "pyzed.WebSocket": {**_V, "desc": "A WebSocket client (`ws://`, `wss://`): `send()` text, bytes or JSON; each message raises `message` (text, bytes or, with `json=True`, the parsed data). `headers`, `protocols`, a ping every `ping_interval` milliseconds."},
            "pyzed.UdpSocket": {**_V, "desc": "Sends and receives UDP datagrams: `start()` listens on `port`, each one raises `message` with a `UdpMessage` (`data`, `text`, `json()`, `host`, `port`); `send(data, host, port)`, `reply(message, data)`, `broadcast` and `multicast_group`."},
            "pyzed.TcpClient": {**_V, "desc": "A TCP connection (optionally TLS) to a device or server: raises `data` and `line`; `write()` and `send_line()`."},
        }),
        ("Industrial", {
            "pyzed.ModbusClient": {**_V, "desc": 'A Modbus client over TCP (`host`) or RTU (`serial_port`, RS-485): `read_coils`, `read_discrete_inputs`, `read_holding_registers`, `read_input_registers`, `read(table, address, format)` (`"float32"`, `"int32"`...), `write_coil`, `write_register`, `write_coils`, `write_registers` and `write(address, value, format)`. `poll` lines (`name table address [format] [count]`) are read every `interval` milliseconds and raise `update` with a dict. Raises `ModbusError` when the device refuses or does not answer.'},
        }),
        ("Discovery and Bluetooth", {
            "pyzed.DeviceDiscovery": {**_V, "desc": 'Finds the devices of the local network with mDNS/Bonjour (`service`: `"_http._tcp"`, `"_esphomelib._tcp"`...; empty: all) and SSDP/UPnP: `scan()`, `start()`; raises `found` and `lost` with a `Device` (`name`, `host`, `port`, `address`, `kind`, `service`, `hostname`, `properties`, `url`), `change` and `done`. `pyzed.iot.resolve_local("esp32.local")` finds one address.'},
            "pyzed.BluetoothScanner": {**_V, "desc": "Finds Bluetooth LE devices nearby for `timeout` milliseconds, filtered by `match` (name or address) and `services`: `scan()`, `start()`, `devices` (nearest first); raises `found` with a `BleDevice` (`address`, `name`, `rssi`, `uuids`, `manufacturer_data`), `change`, `done` and `failed`. Needs `pip install \"pyzed-ui[bluetooth]\"` (bleak)."},
            "pyzed.BluetoothDevice": {**_V, "desc": 'A connection to one Bluetooth LE device by `address` or `name`: `read(uuid)`, `write(uuid, data, response)`, `subscribe(uuid)`, `services()`; the characteristics in `notify` raise `notification` with a `BleNotification` (`uuid`, `data`, `text`, `value`). UUIDs can be short (`"2a37"`) or names (`"heart_rate_measurement"`, `"battery_level"`, `"nordic_uart_tx"`).'},
        }),
    ],
})

# -- Shader graphs ---------------------------------------------------------------------------
_S = {"docstring": True, "members": False}
_SM = {"docstring": True, "members": False}
PAGES.append({
    "slug": "shading",
    "title": "Shader graphs (pyzed.shading)",
    "description": "API reference for pyzed.shading: load .pzshad shader graphs, change their variables, and build node graphs in code that compile to the WGSL of pz.shader.",
    "order": 11.5,
    "intro": """
        `pyzed.shading` is the node-based shader system behind the designer's
        [Shader view](/pyzed/shading/shader-designer/): `.pzshad` graphs of nodes that compile to the WGSL of
        [`pz.shader`](/pyzed/reference/widgets/). See [Shader graphs](/pyzed/shading/shader-graphs/) for a tour.

        ```python
        from pyzed import shading

        fire = shading.load("shaders/fire.pzshad")
        fire["speed"] = 2.0                       # a mutable variable: no recompiling
        pz.shader(fire, width=320, height=200)    # or pz.shader("shaders/fire.pzshad")
        ```
    """,
    "sections": [
        ("Using shaders", {
            "pyzed.shading.load": {**_S, "desc": "The `Shader` of a `.pzshad` file, cached by path (`fresh=True` reads it again). It reloads by itself when the file changes."},
            "pyzed.shading.Shader": {**_SM, "desc": "A shader graph ready to draw, with its own values for the variables: `shader[\"speed\"] = 2`, `shader.set(...)`, `shader.variables`, `shader.wgsl` and `shader.widget(...)`. `pz.shader` takes one directly."},
            "pyzed.shading.widget": {**_S, "desc": "A `pz.shader` widget for a `.pzshad` path, a `Graph` or a `Shader`."},
        }),
        ("Building graphs", {
            "pyzed.shading.Graph": {**_SM, "desc": "A shader graph: variables, nodes and the links between them. Call a node type on it to add one (`g.noise(scale=4)`, `g.sin(x)`), pick outputs with `node[\"name\"]` and combine them with arithmetic. `save`, `compile`, `arrange`, `connect` and the variable methods edit it."},
            "pyzed.shading.new": {**_S, "desc": "A new graph with UV feeding a gradient into the Output node: the designer's Blank template."},
            "pyzed.shading.load_graph": {**_S, "desc": "The `Graph` of a `.pzshad` file, to edit it."},
            "pyzed.shading.Variable": {**_S, "desc": "A variable of a shader: `name`, `type` (float, int, bool, vec2, vec3, vec4, color, texture), `value`, `mutable` (a uniform) or constant, `min`, `max`, `step` and `description`."},
            "pyzed.shading.Node": {**_S, "desc": "A node of a graph: its `type`, position, `inputs` (fixed values of unconnected inputs), `params` (settings), `title` and whether its `preview` shows."},
            "pyzed.shading.NodeRef": {**_S, "desc": "What `Graph.add` returns: `ref[\"port\"]` is an output to wire elsewhere; arithmetic uses its first output."},
            "pyzed.shading.GraphError": {**_S, "desc": "Raised for wires that can't connect (types, cycles), unknown node types and bad variable names."},
        }),
        ("Compiling", {
            "pyzed.shading.compile": {**_S, "desc": "Compiles a graph (or one node's output, for its preview) to WGSL: the `Compiled` code, uniforms, textures and problems by node."},
            "pyzed.shading.Compiled": {**_S, "desc": "The result of `compile`: `code`, `uniforms`, `textures`, `names` (the uniform of each variable), `errors` by node id, `uses_time`, and `check()`, which runs the GPU compiler and puts its messages on the node that wrote the line."},
        }),
        ("The node catalog", {
            "pyzed.shading.register": {**_S, "desc": "Adds a node type of your own to the catalog (and the designer's Shading sidebar)."},
            "pyzed.shading.NodeType": {**_S, "desc": "A node type: id, title, category, inputs, outputs, settings and how it writes its WGSL."},
            "pyzed.shading.Preset": {**_S, "desc": "An entry of the Shading sidebar: a node type with some settings (`func:sin` is the Function node set to sin)."},
        }),
    ],
})


def _entry(name):
    """The entry documenting ``name``, wherever it sits in ``PAGES``."""
    for page in PAGES:
        for _title, items in page["sections"]:
            if name in items:
                return items[name]
    raise KeyError(name)


def _params(name, **params):
    _entry(name).setdefault("params", {}).update(params)


# States and events of buttons, avatars, lists, trees, menus, tabs and breadcrumbs.
_params("pyzed.ui.button", loading="Shows a spinner in place of the icon and ignores presses (it spins by itself).",
        tooltip="Text shown on hover.")
_params("pyzed.ui.icon_button", keys="Key binding shown in the tooltip.", tint='Colors it (`"error"`, `"accent"`…).',
        loading="Swaps the icon for a spinner and ignores presses.", indicator="Adds a small dot in this color at the top right (unread, changes…).")
_params("pyzed.ui.badge", size='`"sm"`, `"md"` or `"lg"`.', on_press="Makes it clickable.")
_params("pyzed.ui.avatar", image="A picture (path or bytes) instead of the initials.",
        status='Presence dot: `"online"`, `"away"`, `"busy"`, `"offline"` or a color.', tooltip="Text shown on hover (the person's name).")
_params("pyzed.ui.divider", label='Muted text in the middle of a horizontal line (`"or"`, a date…).', spacing="Space on both sides of the line.")
_params("pyzed.ui.list_item", description="A muted second line (the row grows to 40 px unless `height` is set).",
        on_double_press="Sent on a double click (open, rename…).", tooltip="Text shown on hover.")
_params("pyzed.ui.tree", selected="One id or a collection of ids (multiple selection).", on_open="Called with the id of a file that is double-clicked.",
        on_context="Called with the id of a row that is right-clicked (show a `ui.menu` there).", focused="Outlines the row the keyboard is on.")
_params("pyzed.ui.MenuItem", description="A muted second line.", submenu="Ends the row with a chevron; open the next menu beside it in `on_press`.")
_params("pyzed.ui.menu", max_height="Scrolls a menu taller than this.")
_params("pyzed.ui.Tab", pinned="Shows only the icon, has no close button and goes first in `tab_bar`.", tooltip="Text shown on hover (the full path…).")
_params("pyzed.ui.tab_bar", on_context="Called with the id of a tab that is right-clicked.", on_new="Sent on a double click of the empty space after the tabs.")
_params("pyzed.ui.breadcrumbs", max_items="Keeps the first part and the last ones and shows `…` for the rest.", on_more="Makes the `…` clickable.")
_params("pyzed.ui.toolbar", center="Kept in the middle of the bar whatever the widths of both sides.")

# States and events of tables, cards, stats, progress bars, settings groups, modals, toasts and empty states.
_params("pyzed.ui.table", selected="The row to highlight, or a list or set of rows (multiple selection).",
        on_row_double_press="Called with the row on a double click (open, edit…).", on_row_context="Called with the row on a right click (a context menu).",
        empty="Text or widget shown in place of the rows when there are none.")
_params("pyzed.ui.card", footer="Widgets at the bottom right (buttons).", on_press="Makes the whole card clickable.",
        selected="Outlines it in the accent color.", elevated="Adds a shadow.")
_params("pyzed.ui.stat", icon="Icon before the title.", inverse="Colors a drop green and a rise red (errors, latency…).", on_press="Makes the card clickable.")
_params("pyzed.ui.progress", value="Progress, or `None` for an indeterminate bar (keep a `pz.every(1/30, ...)` subscription while it shows).",
        label="Text above the bar.", show_value="Adds the percentage at its right.")
_params("pyzed.ui.settings_group", end="Widget at the right of the title (a Reset button…).")
_params("pyzed.ui.modal", width='Pixels or `"sm"` (360), `"md"` (480), `"lg"` (640) or `"xl"` (820).', description="Muted line under the title.",
        icon="Icon before the title.", max_height="Scrolls content taller than this, keeping the header and footer in view.",
        on_close="The close button; also sent by Escape while the dialog has focus.")
_params("pyzed.ui.toast", progress="0 to 1: a thin bar at the bottom (time left, a download).", on_press="Makes the card clickable.")
_params("pyzed.ui.empty_state", size='`"sm"`, `"md"` or `"lg"`.', height='`"fill"` (default), pixels or `"shrink"`.')
_params("pyzed.ui.count_badge", show_zero="With `False`, a count of 0 draws nothing.")

# -- Drag and drop -------------------------------------------------------------------------------
_D = {"docstring": True, "members": False}
PAGES.append({
    "slug": "dnd",
    "title": "Drag and drop (pyzed.dnd)",
    "description": "API reference for pyzed.dnd: draggable, droppable and sortable widgets, drag handles, the DragEvent and the move and reorder helpers for drag and drop in Python desktop apps.",
    "order": 10.7,
    "intro": """
        Pick things up, move them and drop them somewhere else: Kanban boards, sortable lists and
        grids, form and page builders, Figma-style canvases and node wires. The movement, the
        previews, the gaps and the animations run natively; Python hears about the drop. See the
        [drag and drop guide](/pyzed/dnd/).

        ```python
        pz.sortable(items=self.tasks, item=self.task_row, id="tasks",
                    on_reorder=lambda e: pz.dnd.move(self.tasks, e))
        ```
    """,
    "sections": [
        ("Widgets", {
            "pyzed.sortable": {**_D, "example": 'pz.sortable(items=self.cards["todo"], item=self.card, id="todo", group="cards",\n            on_reorder=lambda e: pz.dnd.move(self.cards, e))'},
            "pyzed.draggable": {**_D, "example": 'pz.draggable(ui.card(ui.label("Report.pdf")), "file-7", data=file, type="file")'},
            "pyzed.droppable": {**_D, "example": 'pz.droppable(trash, "trash", accepts="file", on_drop=lambda e: self.delete(e.data))'},
            "pyzed.drag_handle": {"desc": 'The part of an item that starts the drag when the draggable or sortable has `handle=True` (the grip of a row, the title of a node). Shows `cursor` (`"grab"` by default) when hovered.', "params": {"content": "What the handle looks like.", "cursor": 'The cursor shown over it: `"grab"`, `"move"`, `"pointer"`...'}},
        }),
        ("Events and helpers", {
            "pyzed.DragEvent": {**_D},
            "pyzed.dnd.move": {**_D, "example": "pz.dnd.move({\"todo\": self.todo, \"done\": self.done}, event)"},
            "pyzed.dnd.reorder": {**_D},
            "pyzed.dnd.current": {**_D},
            "pyzed.dnd.cancel": {**_D},
        }),
    ],
})

# -- Routing -------------------------------------------------------------------------------------
_R = {"docstring": True, "members": False}
PAGES.append({
    "slug": "routing",
    "title": "Routing (pyzed.routing)",
    "description": "API reference for pyzed.routing: Next.js-style routes in folders for Python desktop apps, with RouterApp, Router, links, navigation hooks, not_found and redirect.",
    "order": 10.8,
    "intro": """
        Pages as folders of `app/`, like Next.js' App Router: `page.py`, `layout.py`, `template.py`,
        `loading.py`, `error.py`, `not_found.py`, `[id]`, `[...slug]`, `[[...slug]]` and `(group)`.
        See the [Routing section](/pyzed/routing/).

        ```python
        pz.run(pz.RouterApp("app", title="Shop"))
        ```
    """,
    "sections": [
        ("The router", {
            "pyzed.RouterApp": {**_R, "example": 'class Shop(pz.RouterApp):\n    routes = "app"\n    title = "Shop"'},
            "pyzed.Router": {**_R, "example": 'self.router = pz.Router("app")\n# in view(): return self.router.view()'},
        }),
        ("Links and hooks", {
            "pyzed.link": {**_R, "example": 'pz.link("/products/3", "See the monitor")'},
            "pyzed.nav_link": {**_R, "example": 'pz.nav_link("/settings", "Settings", icon="settings")'},
            "pyzed.use_router": {**_R, "example": 'pz.use_router().push("/cart")'},
            "pyzed.use_pathname": {**_R},
            "pyzed.use_params": {**_R},
            "pyzed.use_search_params": {**_R},
        }),
        ("Inside pages", {
            "pyzed.not_found": {**_R},
            "pyzed.redirect": {**_R, "example": 'pz.redirect("/login")'},
            "pyzed.routing.Location": {**_R},
            "pyzed.routing.SearchParams": {**_R},
        }),
        ("Middleware", {
            "pyzed.middleware": {**_R, "example": '@pz.middleware(matcher="/admin/:path*")\ndef admins_only(request):\n    if not session.is_admin:\n        return request.redirect("/")'},
            "pyzed.rewrite": {**_R, "example": 'return pz.rewrite("/maintenance")'},
            "pyzed.routing.Request": {**_R},
        }),
        ("Data and state", {
            "pyzed.action": {**_R, "example": '@pz.action(invalidate="/orders")\nasync def place(item):\n    await api.place(item)'},
            "pyzed.Action": {**_R},
            "pyzed.Store": {**_R, "example": 'class Cart(pz.Store):\n    items: list = []\n\ncart = Cart()'},
        }),
        ("Notifications", {
            "pyzed.notify": {**_R, "example": 'pz.notify("Order shipped", "On its way", href="/orders/3")'},
            "pyzed.DesktopNotification": {**_R},
        }),
    ],
})

# -- More components: ratings, ranges, tags, steps, pages, loading and data ------------------------
_section("ui", "Controls", {
    "pyzed.ui.rating": {
        "desc": "A row of stars (or any icon) to give or show a score. Clicking a star sends its number; with `clearable` a click on the lit one sends 0. Without `on_change` it only shows the value, rounded to the nearest star. Focused, the arrows change it by one.",
        "params": {"value": "How many stars are lit (rounded).", "on_change": "Callable that receives the number of stars picked (0 to `max`).",
                   "max": "How many stars there are.", "icon": "Lucide icon drawn for each star.", "size": "Icon size in pixels.",
                   "tint": "Color of the lit stars (a theme token or hex color).", "clearable": "A click on the current value sends 0."},
        "example": "ui.rating(self.stars, lambda n: setattr(self, \"stars\", n))",
    },
    "pyzed.ui.range_slider": {
        "desc": "A slider with two knobs that picks a range. Pressing the track moves the nearer knob there and dragging keeps moving it; the knobs never cross.",
        "params": {"value": "`(low, high)`.", "on_change": "Callable that receives the new `(low, high)`.", "min": "Smallest value.", "max": "Largest value.",
                   "step": "Values snap to multiples of this.", "min_gap": "Smallest distance kept between both knobs.",
                   "on_release": "Sent when the knob is let go (save or apply there).", "tint": "Color of the range between the knobs.",
                   "show_value": "Adds `low – high` next to it: `True`, or a format for each end such as `\"{:.0f} €\"`."},
        "example": "ui.range_slider(self.price, lambda v: setattr(self, \"price\", v), min=0, max=500, step=5, show_value=\"{:.0f} €\")",
    },
    "pyzed.ui.tag_input": {
        "desc": "A box of removable chips with a field to type more. Enter or a comma turns the text into a tag; `on_change` gets the new list, as it does when a chip's x is clicked.",
        "params": {"tags": "Your list of tags.", "on_change": "Callable that receives the new list of tags.", "text": "What is being typed (your state too).",
                   "on_input": "Callable that receives the text being typed.", "suggestions": "Tags offered under the field while the text matches them.",
                   "max_tags": "Hides the field once the list has this many.", "unique": "A tag already in the list is not added again.",
                   "tint": "Color of the chips."},
        "example": "ui.tag_input(self.tags, lambda tags: setattr(self, \"tags\", tags), text=self.typing,\n             on_input=lambda text: setattr(self, \"typing\", text), placeholder=\"Add a label…\")",
    },
    "pyzed.ui.stepper": {
        "desc": "The steps of a wizard or a checkout: done ones get a check, the current one is ringed and the line between them fills as you advance.",
        "params": {"steps": "Titles or `(title, description)` tuples.", "current": "Index of the step in progress (`len(steps)` once all are done).",
                   "on_select": "Called with the index of a clicked step.", "linear": "Only done steps and the current one can be clicked.",
                   "errors": "Indexes of steps drawn in the error color.", "vertical": "Stacks the steps, with each description under its title.",
                   "tint": "Color of the done steps and the line."},
        "example": "ui.stepper([\"Account\", \"Address\", \"Payment\"], self.step, lambda i: setattr(self, \"step\", i))",
    },
    "pyzed.ui.pagination": {
        "desc": "Page numbers with previous and next arrows (`‹ 1 … 4 5 6 … 20 ›`). Pages count from 1.",
        "params": {"page": "The current page, from 1.", "pages": "How many pages there are.", "on_change": "Called with the page that was clicked.",
                   "siblings": "Pages shown on each side of the current one.", "boundaries": "Pages always shown at each end.",
                   "size": '`"sm"`, `"md"` or `"lg"`.', "compact": "Shows `4 / 20` between the arrows instead of the numbers."},
        "example": "ui.pagination(self.page, 20, lambda n: setattr(self, \"page\", n))",
    },
})
_section("ui", "Data and feedback", {
    "pyzed.ui.line_chart": {
        "desc": "A line chart with axes: one list of numbers, several lists or `{name: values}` (which adds a legend). The y axis shows four steps between `min` and `max`.",
        "params": {"series": "A list of numbers, a list of lists or a `{name: values}` dict.", "labels": "Labels under the x axis (thinned out when they do not fit).",
                   "colors": "Colors of the lines (defaults to the theme's).", "fill": "Shades under each line.", "points": "Marks each value with a dot.",
                   "grid": "Draws the horizontal lines.", "legend": "With a dict, `False` hides the names under the chart.",
                   "min": "Bottom of the y axis (from the data when `None`).", "max": "Top of the y axis (from the data when `None`)."},
        "example": "ui.line_chart({\"Visits\": [12, 18, 15, 24], \"Sales\": [4, 6, 5, 9]}, labels=[\"Q1\", \"Q2\", \"Q3\", \"Q4\"])",
    },
    "pyzed.ui.gauge": {
        "desc": "A half-circle meter for one number, like a speedometer. `thresholds` recolor the arc as the value climbs.",
        "params": {"value": "The number shown.", "min": "Value at the left end.", "max": "Value at the right end.", "size": "Width in pixels.",
                   "thickness": "Width of the arc.", "unit": "Text after the number (`\"%\"`, `\"°C\"`).", "label": "Text under the number.",
                   "thresholds": '`(from_value, color)` pairs, such as `[(70, "warning"), (90, "error")]`.'},
        "example": "ui.gauge(self.cpu, unit=\"%\", label=\"CPU\", thresholds=[(70, \"warning\"), (90, \"error\")])",
    },
    "pyzed.ui.progress_ring": {
        "desc": "A round progress bar that fills clockwise from the top. `value=None` spins.",
        "params": {"value": "Progress up to `max`, or `None` to spin.", "max": "The value of a full ring.", "size": "Diameter in pixels.",
                   "thickness": "Width of the ring.", "show_value": "Writes the percentage in the middle.", "label": "Any other text in the middle (`\"3/8\"`)."},
        "example": "ui.progress_ring(0.6, show_value=True, size=48)",
    },
    "pyzed.ui.skeleton": {
        "desc": "A grey placeholder that pulses where content is still loading. `lines` makes a paragraph and `circle` an avatar.",
        "params": {"height": "Height of each bar (the diameter with `circle`).", "lines": "Stacks several bars, the last one shorter.",
                   "circle": "A round placeholder of `height`.", "animated": "Pulses (it stays still when the system asks for reduced motion)."},
        "example": "ui.skeleton(lines=3)",
    },
    "pyzed.ui.TimelineItem": {
        "desc": "One entry of `ui.timeline`.",
        "params": {"title": "Title.", "description": "Muted text under the title.", "time": "Text at the right of the title (a date, an hour).",
                   "icon": "Icon inside the dot.", "tint": "Color of the dot.", "content": "Any widget under the text."},
    },
    "pyzed.ui.timeline": {
        "desc": "Events in order down a line: a history, a changelog, the steps of a delivery. Each entry gets a dot joined to the next one.",
        "params": {"items": "`ui.TimelineItem` objects, dicts with the same keys or plain titles.", "on_press": "Called with the index of a clicked entry.",
                   "dense": "Small dots and less space."},
        "example": "ui.timeline([ui.TimelineItem(\"Order placed\", time=\"09:12\", icon=\"shopping-cart\"),\n             ui.TimelineItem(\"Shipped\", \"On its way.\", time=\"14:30\", icon=\"truck\")])",
    },
    "pyzed.ui.description_list": {
        "desc": "Name and value pairs, one per row: the details of a file, an order or a device. A value can be text or any widget.",
        "params": {"items": "A dict or `(name, value)` pairs.", "label_width": "Width of the names column.", "vertical": "Puts each name above its value.",
                   "dividers": "Lines between rows.", "mono_values": "Text values in the monospace font (ids, hashes).",
                   "selectable": "Text values can be selected and copied."},
        "example": "ui.description_list({\"Name\": \"report.pdf\", \"Size\": \"2.4 MB\", \"Status\": ui.badge(\"Synced\", tint=\"success\")})",
    },
})

_section("app", "Writing direction", {
    "pyzed.direction": {
        "desc": "Lays `content` out in a writing direction. Right to left mirrors the layout: rows run from the right, `\"left\"` alignment, padding and margins mean the start side, pop-ups and tooltips on the `\"left\"` open on the right, sliders and progress bars grow from the right and arrows and chevrons point the other way. Text keeps its own order (the Unicode bidirectional algorithm) and lines up on the right. `widget.direction(\"rtl\")` does the same. See [Right to left](/pyzed/guides/rtl/).",
        "params": {"content": "The part to lay out.", "direction": "`\"rtl\"`, `\"ltr\"` (a part that stays left to right inside a right-to-left window) or `\"auto\"` (from the `pz.i18n` language)."},
        "example": """
            pz.column([pz.text("مرحبا"), pz.row([pz.icon("chevron-right"), pz.text("التالي")])]).direction("rtl")
            pz.text("+1 555 0100").direction("ltr")
        """,
    },
    "pyzed.set_direction": {
        "desc": "Sets the writing direction of every window that doesn't set its own `direction`. It starts as `\"auto\"`: right to left when the `pz.i18n` language is written that way.",
        "params": {"direction": "`\"ltr\"`, `\"rtl\"` or `\"auto\"`."},
    },
    "pyzed.get_direction": {"desc": "The direction windows use when they don't set their own: `\"ltr\"` or `\"rtl\"` (`\"auto\"` resolved)."},
    "pyzed.is_rtl": {"desc": "Whether the window being drawn is right to left (inside `view`), else whether windows are by default. For components that place things themselves (a canvas, a pin at a computed x)."},
    "pyzed.bidi.is_rtl_language": {"desc": "Whether a language is written right to left: `\"ar\"`, `\"he-IL\"`, `\"fa_IR\"`, `\"ur\"`...", "params": {"language": "A language code."}},
    "pyzed.bidi.mirrored_icon": {"desc": "The icon shown for `name` in a right-to-left part: `\"chevron-left\"` for `\"chevron-right\"`, `\"redo\"` for `\"undo\"`; `name` itself for an icon that isn't mirrored.", "params": {"name": "A Lucide icon name."}},
    "pyzed.bidi.RTL_LANGUAGES": {"desc": "The language codes written right to left: Arabic, Hebrew, Persian, Urdu, Pashto, Sindhi, Sorani Kurdish, Uyghur, Dhivehi, Yiddish, Syriac and N'Ko.", "no_signature": True},
}, before="Built-in reference")

# -- Spreadsheet ----------------------------------------------------------------------------------
_SHEET_EVENTS = {
    "on_change": "Called with a dict when the user changes cells, formats or the structure: `action` (`\"edit\"`, `\"paste\"`, `\"fill\"`, `\"clear\"`, `\"format\"`, `\"sort\"`, `\"undo\"`...), `range` and `sheet`.",
    "on_select": "Called with a dict when the selection changes (read `book.selection`).",
    "on_context": "Called on a right click with `kind` (`\"cell\"`, `\"row\"` or `\"column\"`), `cell`, `x` and `y` (relative to the grid): show a menu there.",
    "on_dropdown": "Called when a list cell's dropdown should open: `cell`, `options`, `x`, `y`, `width`.",
    "on_filter": "Called when a filter button of the header is clicked: `column`, `x`, `y`.",
    "on_find": "Called on Ctrl+F or Ctrl+H: `mode` (`\"find\"` or `\"replace\"`).",
    "on_invalid": "Called when a typed value breaks a strict validation rule: `cell`, `value`, `message`.",
    "on_edit": "Called when typing in a cell starts or ends: `editing`.",
}
PAGES.append({
    "slug": "spreadsheet",
    "title": "Spreadsheet (pz.Workbook, ui.Spreadsheet)",
    "description": "API reference for the Pyzed spreadsheet: pz.Workbook (cells, formulas, formats, files), the pz.sheet grid and the ui.Spreadsheet component.",
    "order": 10.9,
    "intro": """
        A spreadsheet like Google Sheets or Excel. `pz.Workbook` holds the data and computes the
        formulas, `pz.sheet` draws the grid and `ui.Spreadsheet` adds a toolbar, menus and sheet
        tabs. See the [Spreadsheet section](/pyzed/spreadsheet/).

        ```python
        book = pz.Workbook()
        book["A1"], book["A2"], book["A3"] = 2, 3, "=A1*A2"
        ui.Spreadsheet(book=book)
        ```
    """,
    "sections": [
        ("Workbook", {
            "pyzed.Workbook": {
                "docstring": True,
                "params": {"sheets": "Names of the sheets to start with (one `\"Sheet1\"` by default)."},
                "example": """
                    book = pz.Workbook(sheets=["Sales", "Team"])
                    book["Sales!B2"] = "=SUM(C2:C9)"
                    book.format("A1:G1", bold=True, fill="#e8f0fe")
                    book.save("report.xlsx")
                """,
                "extra": "Every method is described in [The workbook in Python](/pyzed/spreadsheet/workbook/), [Formatting](/pyzed/spreadsheet/formatting/), [Sort, filter and validate](/pyzed/spreadsheet/data/), [Rows, columns and sheets](/pyzed/spreadsheet/structure/) and [Files](/pyzed/spreadsheet/files/); `help(pz.Workbook)` lists them with their docstrings.",
            },
        }),
        ("Showing it", {
            "pyzed.ui.Spreadsheet": {
                "desc": "A component: the whole spreadsheet, with the grid and its formula bar, a toolbar, right-click menus, a find bar, panels for conditional formatting, validation and notes, sheet tabs and a status bar with the selection's sum. Everything the user does goes to `book`. See [The Spreadsheet component](/pyzed/spreadsheet/component/).",
                "params": {"book": "The `pz.Workbook` to show and edit (a new empty one when `None`). Keep it in your app so its data survives view rebuilds.",
                           "toolbar": "Shows the toolbar.", "formula_bar": "Shows the name box and the formula bar.",
                           "tabs": "Shows the sheet tabs and the status bar.", "headers": "Shows the column letters and row numbers.",
                           "readonly": "Users can select, copy and find, but not change anything.",
                           "text_size": "Pixel size of 10 pt text.",
                           "on_change": "Receives `event.value` with `action`, `range` and `sheet` when the user changes something.",
                           "on_select": "Receives `event.value` with `range` and `sheet` when the selection changes."},
                "members": False,
                "example": "ui.Spreadsheet(book=self.book, on_change=lambda e: print(e.value.action, e.value.range))",
            },
            "pyzed.sheet": {
                "desc": "The spreadsheet grid on its own: cells, headers and formula bar, with selection, editing, formulas, the fill handle, copy and paste and the keyboard shortcuts of Sheets and Excel. It draws only the cells in view. The grid doesn't draw menus: its events say where the user clicked. See [The grid on its own](/pyzed/spreadsheet/grid/).",
                "params": {"book": "The `pz.Workbook` to show.", "colors": "A dict of colors (`background`, `grid`, `header`, `text`, `accent`, `selection`...); `ui.sheet_colors(theme)` makes one from a theme.",
                           "text_size": "Pixel size of 10 pt text.", "formula_bar": "Shows the name box and the formula bar.",
                           "headers": "Shows the column letters and row numbers.", "readonly": "Select and copy only.", **_SHEET_EVENTS},
                "example": "pz.sheet(self.book, formula_bar=False, on_change=lambda e: print(e[\"action\"], e[\"range\"]))",
            },
            "pyzed.ui.sheet_colors": {
                "desc": "The colors `ui.Spreadsheet` gives its grid for a theme, as the dict `pz.sheet(colors=...)` takes.",
                "params": {"theme": "A theme (the current one by default)."},
            },
        }),
    ],
})
