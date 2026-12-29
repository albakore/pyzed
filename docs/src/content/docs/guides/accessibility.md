---
title: Accessibility
description: "Accessibility in Pyzed desktop apps: every control with the keyboard, readable colors, the system's reduce motion setting and the state of screen reader support."
sidebar:
  order: 18
---

Pyzed apps can be used from the keyboard and respect the motion preference of the system.
Screen readers are not supported yet: see [Screen readers](#screen-readers) for why and what
comes next.

## Moving between fields with Tab

<kbd>Tab</kbd> moves the keyboard focus to the next field of the window and
<kbd>Shift</kbd>+<kbd>Tab</kbd> to the previous one, in the order they appear in `view()`.
After the last field it goes back to the first. Fields are text fields and editors (and the
components built on them, like `ui.input`), dropdowns, **buttons** and every control of the
library. Whatever cannot be used (a disabled button, a field without `on_input`) is skipped. Each
window cycles through its own fields only, and so does an open dialog.

Controls made of many parts (a menu, a tab bar, a calendar, a tree, the rows of a table) are **one
stop**: <kbd>Tab</kbd> enters on the selected part, the arrows move inside, and the next
<kbd>Tab</kbd> leaves.

A `code_editor` with `tab_size` keeps <kbd>Tab</kbd> to indent, like a code editor. Editors without it
pass the key on, so <kbd>Tab</kbd> leaves them.

`on_key` sees the key first (`"tab"` or `"shift-tab"`). If it returns something (a message or
a `Command`), the app handled it and the focus stays; returning `None` lets the focus move.
Turn the behavior off for a whole app or window with `tab_focus = False`:

```python
class App(pz.App):
    tab_focus = False  # Tab does nothing unless on_key handles it

    def on_key(self, combo):
        if combo == "tab" and self.completion_open:
            return self.accept_completion()
```

With `tab_focus = "fields"`, <kbd>Tab</kbd> only stops at the controls you type or choose in and
skips the buttons, as macOS does by default. It suits tools with crowded toolbars.

`Command.focus_next()` and `Command.focus_previous()` do the same from code, and
`Command.focus(id)` jumps to a specific field (pass `id=` to the control).

## Controls with the keyboard focus

A click or <kbd>Tab</kbd> gives a control the focus, and it keeps it after you use it, like a
text field. A ring in the theme's focus color shows around it once you use the keys (a click
alone draws none, like a browser's `:focus-visible`); a dropdown lights its border instead.

| Control | Keys while it has the focus |
| --- | --- |
| `ui.select`, `pz.pick_list` | <kbd>↓</kbd>/<kbd>↑</kbd> (and <kbd>→</kbd>/<kbd>←</kbd>) pick the next or previous option **without opening the menu**, <kbd>Home</kbd>/<kbd>End</kbd> the first and last, letters jump to the option that starts with them. <kbd>Enter</kbd>, <kbd>Space</kbd>, <kbd>Alt</kbd>+<kbd>↓</kbd> or <kbd>F4</kbd> open the menu; there <kbd>↑</kbd>/<kbd>↓</kbd> move, <kbd>Enter</kbd> picks and <kbd>Esc</kbd> closes. |
| `ui.switch` | <kbd>Space</kbd> or <kbd>Enter</kbd> flip it. |
| `ui.checkbox` | <kbd>Space</kbd> toggles it (a mixed one becomes checked). |
| `ui.segmented`, `ui.radio_group` | The arrows pick the previous or next choice, skipping disabled ones; <kbd>Home</kbd>/<kbd>End</kbd> the first and last. |
| `ui.slider` | The arrows move one `step`, with <kbd>Shift</kbd> (or <kbd>Page Up</kbd>/<kbd>Page Down</kbd>) ten; <kbd>Home</kbd>/<kbd>End</kbd> go to `min`/`max`. |
| `ui.number_field` | <kbd>↑</kbd>/<kbd>↓</kbd> step it (ten with <kbd>Shift</kbd>), <kbd>Home</kbd>/<kbd>End</kbd> go to `min`/`max`. |
| `pz.button`, `ui.button`, `ui.icon_button`, `ui.list_item`… | <kbd>Enter</kbd> or <kbd>Space</kbd> press it. |
| `ui.range_slider`, `ui.rating`, `ui.toggle_group` | The arrows, as in a slider or a segmented control. Each end of a range is a stop. |
| `ui.tag_input` | <kbd>Enter</kbd> or a comma add a tag; <kbd>Backspace</kbd> in the empty field removes the last one. |
| `ui.menu`, menu bars | <kbd>↑</kbd>/<kbd>↓</kbd> move, letters jump to an item, <kbd>Enter</kbd> runs it, <kbd>Esc</kbd> closes. In a menu bar <kbd>←</kbd>/<kbd>→</kbd> change menu. |
| `ui.tab_bar`, `ui.stepper`, `ui.pagination` | <kbd>←</kbd>/<kbd>→</kbd> move, <kbd>Enter</kbd> selects. |
| `ui.tree` | The arrows move, open and close; letters jump to a name; <kbd>Enter</kbd> selects and a second one opens. |
| `ui.table` | <kbd>Enter</kbd> on a header sorts; <kbd>↑</kbd>/<kbd>↓</kbd> move among the rows and <kbd>Enter</kbd> presses one. |
| `ui.picker`, `ui.command_palette` | With `on_move`, <kbd>↑</kbd>/<kbd>↓</kbd> move the selection while you type and <kbd>Enter</kbd> runs it. |
| `ui.Calendar`, date and time pickers | The arrows move a day or a week, <kbd>Page Up</kbd>/<kbd>Page Down</kbd> a month, <kbd>Enter</kbd> picks. In the field, <kbd>Alt</kbd>+<kbd>↓</kbd> opens it. |
| `ui.ColorPicker`, `ui.IconPicker` | The arrows move the marker (ten steps with <kbd>Shift</kbd>) or the icon, <kbd>Enter</kbd> picks. |
| `ui.DropZone` | <kbd>Enter</kbd> opens the file dialog, <kbd>Delete</kbd> removes the last file. |
| `ui.audio` knobs, faders and sequencers | The arrows change the value (fine with <kbd>Shift</kbd>) or move through the steps, <kbd>Space</kbd> writes one. |

The keys a focused control uses do not reach the app's `on_key`, so <kbd>↓</kbd> on a dropdown
does not also scroll a list or move a selection elsewhere. Every other key (shortcuts like
<kbd>Ctrl</kbd>+<kbd>S</kbd>) still does.

Your own controls get the same with `pz.focusable(content, on_key, keys=[...])`: while it has the
focus, the combos in `keys` call `on_key(combo)` and nothing else sees them.

```python
def stars(self):
    t = self.theme
    row = pz.row([pz.icon("star", color=t.warning if i < self.rating else t.text_muted)
                  for i in range(5)], spacing=2)

    def rate(combo):
        self.rating = max(0, min(5, self.rating + (1 if combo == "right" else -1)))

    return pz.focusable(row, rate, keys=["left", "right"], id="rating",
                        ring_color=self.theme.border_focused)
```

### Groups, dialogs and what comes into view

- `pz.focus_group(content, axis="horizontal", current=2)` makes the buttons in `content` one stop
  for <kbd>Tab</kbd> that the arrows move through, like a toolbar.
- `ui.dialog_layer`, `ui.layer` and `pz.popup(..., modal=True)` move the focus into what opens, keep
  it there and give it back when it closes. `pz.autofocus(field)` chooses the field it starts on.
- `pz.scroll_into_view(row, when=selected)` scrolls just enough to show the selected row, and
  `reveal=` does the same in `ui.virtual_list` and `pz.virtual_column`.

```python
def view(self):
    dialog = ui.modal(pz.autofocus(ui.input(self.name, self.rename)), title="Rename",
                      on_close=self.close) if self.renaming else None
    return ui.dialog_layer(self.page(), dialog, on_dismiss=self.close)
```

Pass the layer always, with `None` while nothing is open: the page then keeps its scroll position
and what is being typed when the dialog comes and goes.

## Colors that read

The components pick the color of their text against what is under it: in every theme the text of
buttons, badges and callouts reaches a contrast close to WCAG's 4.5:1. Do the same with yours:

```python
from pyzed.theme import contrast, legible

legible(theme.warning, theme.surface)       # the same hue, only as dark or light as it needs
legible(theme.accent, theme.surface, 3.0)   # 3:1 is enough for icons and large text
```

## Reduce motion

When the system asks apps to reduce motion, Pyzed turns its animations off: every
`animate()`, `transition()`, `presence()`, window transition and animated scroll shows its
final state at once. The setting is read when the app starts:

| System | Setting |
| --- | --- |
| macOS | System Settings → Accessibility → Display → Reduce motion |
| Windows | Settings → Accessibility → Visual effects → Animation effects (off) |
| Linux (GNOME) | Settings → Accessibility → Reduce animation (`enable-animations`) |
| Linux (KDE) | System Settings → Animation speed set to *Instant* |

`pz.system_reduced_motion()` returns what the system says (`None` if it can't tell). Your
app can still decide:

```python
pz.set_reduced_motion(True)   # always off, e.g. from your app's settings
pz.set_reduced_motion(False)  # always on
pz.set_reduced_motion(None)   # follow the system again (the default)
```

The `PYZED_REDUCED_MOTION` environment variable (`1` or `0`) overrides both. Screenshots always
show the resting state. See [Animation](/pyzed/animation/motion-and-tests/).

## Screen readers

Pyzed draws its interface with Iced, which paints every widget itself on the GPU instead of
using the native controls of the system. Screen readers (VoiceOver, Narrator, NVDA, Orca)
need an *accessibility tree* that describes those widgets, and Iced 0.14 does not produce
one. The usual way to provide it in Rust is [AccessKit](https://accesskit.dev/), and we
evaluated adding it to Pyzed for 1.1:

- **Iced 0.14 has no AccessKit support.** Neither `iced` nor `iced_winit` depend on it, and
  winit 0.30 leaves accessibility to adapters such as `accesskit_winit`.
- **The window is owned by Iced.** `accesskit_winit` must be created before the window is
  shown and receive every window event; Iced's event loop gives no place to do either.
  The platform adapters (`accesskit_windows` and `accesskit_macos` subclass the native window,
  `accesskit_unix` talks to AT-SPI) could be attached from the raw window handle, but that is
  three separate integrations, each tested with a real screen reader.
- **Widgets don't describe themselves.** Iced's widget operations report text, text fields,
  scrollables and focus, but no roles (button, checkbox, slider), states or actions
  ("press"), so Pyzed would have to build the tree from its own widget descriptions and keep
  it in sync with the layout every frame.

That makes it a project of its own, not something to ship half done in a minor release.
Accessibility is on Iced's roadmap and forks of Iced already ship AccessKit, so the plan is:

1. Follow Iced upstream and adopt its accessibility support when it lands; Pyzed's widgets
   map one to one to Iced's, so they would gain it with little extra work.
2. Meanwhile, keep the keyboard path complete and the labels in the text of the interface rather
   than only in icons.

If screen reader support matters for your app, please say so in the
[issues](https://github.com/albakore/pyzed/issues): it helps decide priorities.
