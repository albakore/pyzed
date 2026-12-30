---
title: Keyboard shortcuts
description: "Every keyboard shortcut of Pyzed Design, the Python GUI designer: global commands, the canvas, dialogs and the built-in code editor."
sidebar:
  order: 12
---

Press <kbd>F1</kbd> in the editor for a searchable version of this list. On macOS, <kbd>Cmd</kbd> works wherever a
global shortcut says <kbd>Ctrl</kbd>.

:::tip
These are the default keys. Change any of them in the [keymap editor](/pyzed/editor/keymap/)
(<kbd>Ctrl</kbd>+<kbd>K</kbd> <kbd>Ctrl</kbd>+<kbd>S</kbd>); <kbd>F1</kbd> always shows the keys in force.
:::

## Global

These work anywhere, even while you type in the code editor.

| Keys | Command |
| --- | --- |
| <kbd>Ctrl</kbd>+<kbd>N</kbd> | New form |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>N</kbd> | New component |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> | Open |
| <kbd>Ctrl</kbd>+<kbd>P</kbd> | Go to file |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>O</kbd> | Open recent project (the project picker) |
| <kbd>Ctrl</kbd>+<kbd>S</kbd> | Save |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>S</kbd> | Save as |
| <kbd>Ctrl</kbd>+<kbd>,</kbd> | Settings |
| <kbd>Ctrl</kbd>+<kbd>K</kbd> <kbd>Ctrl</kbd>+<kbd>S</kbd> | [Keymap editor](/pyzed/editor/keymap/) |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> | Command palette |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd> | Add control |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>F</kbd> | [Find in the project](/pyzed/editor/code-editor/#find-in-the-project) |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>H</kbd> | Replace in the project |
| <kbd>Ctrl</kbd>+<kbd>B</kbd> | Show or hide the left dock |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>B</kbd> | Show or hide the right dock |
| <kbd>Ctrl</kbd>+<kbd>J</kbd> | Show or hide the bottom dock |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Y</kbd> | Console |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>U</kbd> | Logs |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>A</kbd> | Show the [Agent panel](/pyzed/editor/ai-agents/) |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>I</kbd> | [Inline assist](/pyzed/editor/ai-agents/#inline-assist) in the code editor |
| <kbd>F5</kbd> | Run |
| <kbd>Shift</kbd>+<kbd>F5</kbd> | Stop |
| <kbd>F6</kbd> | [Try on the canvas](/pyzed/editor/try-on-the-canvas/), and back to the design (<kbd>Esc</kbd> too) |
| <kbd>F7</kbd> | Edit code file |
| <kbd>F1</kbd> | Keyboard shortcuts |
| <kbd>Shift</kbd>+<kbd>F1</kbd> | [Reference](/pyzed/editor/reference/) of the selected control or of the name under the cursor |

While a dialog is open, only the palette, Settings, Keyboard shortcuts and Keymap editor keys act; the others wait until it is
closed.

## Canvas

These act when the canvas has the keyboard: after you click the form, a control, a component of the Insert panel or a row of the Layers panel.
Moving the pointer into a dock gives the keyboard to that panel (so typing in a field never moves a control), and
the code editor keeps it while you type; click the canvas again to get the canvas shortcuts back.

| Keys | Action |
| --- | --- |
| <kbd>←</kbd> <kbd>→</kbd> <kbd>↑</kbd> <kbd>↓</kbd> | Move the selection by 1 px |
| <kbd>Shift</kbd>+arrows | Move it by one grid step (1 px with snapping off) |
| <kbd>Delete</kbd>, <kbd>Backspace</kbd> | Delete the selection |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> | Copy |
| <kbd>Ctrl</kbd>+<kbd>X</kbd> | Cut |
| <kbd>Ctrl</kbd>+<kbd>V</kbd> | Paste |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Duplicate |
| <kbd>Ctrl</kbd>+<kbd>A</kbd> | Select every control |
| <kbd>Ctrl</kbd>+<kbd>G</kbd> | Group the selection in an invisible panel |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd> | Ungroup: take the children out of the selected container |
| <kbd>Shift</kbd>+<kbd>A</kbd> | Add auto layout: wrap the selection in a flex row or column |
| <kbd>Ctrl</kbd>+<kbd>]</kbd>, <kbd>Ctrl</kbd>+<kbd>[</kbd> | Bring the selection forward, send it backward ([z-order](/pyzed/editor/toolbox-and-canvas/#z-order)) |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>]</kbd>, <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>[</kbd> | Bring it to the front, send it to the back |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> | Undo |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd>, <kbd>Ctrl</kbd>+<kbd>Y</kbd> | Redo |
| <kbd>Enter</kbd> | Open the code of the selected control's main event |
| <kbd>Ctrl</kbd>+<kbd>Enter</kbd> | [Write its text](/pyzed/editor/toolbox-and-canvas/#writing-on-the-canvas) on the canvas |
| <kbd>Shift</kbd>+<kbd>Enter</kbd> | Select the container that holds the selection |
| <kbd>Alt</kbd>+<kbd>→</kbd>, <kbd>Alt</kbd>+<kbd>←</kbd> | Select the next or previous control beside it |
| <kbd>F2</kbd> | Rename the selected control in the Layers panel |
| <kbd>Ctrl</kbd>+<kbd>=</kbd>, <kbd>Ctrl</kbd>+<kbd>-</kbd>, <kbd>Ctrl</kbd>+<kbd>0</kbd> | Zoom the canvas in, out, back to 100% |
| <kbd>Shift</kbd>+<kbd>1</kbd>, <kbd>Shift</kbd>+<kbd>2</kbd> | Zoom to fit the form, zoom to the selection |
| <kbd>Shift</kbd>+<kbd>F6</kbd> | The form in [several sizes at once](/pyzed/editor/several-sizes/), and back to one |
| <kbd>G</kbd> | Show or hide the grid |
| <kbd>Esc</kbd> | Cancel a drag, close a menu, leave the [tab order](/pyzed/editor/toolbox-and-canvas/#tab-order) mode, drop the placing tool, or select the container of the selection (the form, when there is none) |

### Writing a text

While a text is [written on the canvas](/pyzed/editor/toolbox-and-canvas/#writing-on-the-canvas):

| Keys | Action |
| --- | --- |
| <kbd>Enter</kbd> | End and keep it (a new line in a text area and in Markdown, where <kbd>Ctrl</kbd>+<kbd>Enter</kbd> ends) |
| <kbd>Shift</kbd>+<kbd>Enter</kbd> | A new line in a label, a heading, a callout or an empty state |
| <kbd>Tab</kbd>, <kbd>Shift</kbd>+<kbd>Tab</kbd> | Go on to the next text, or to the one before |
| <kbd>Ctrl</kbd>+<kbd>B</kbd>, <kbd>Ctrl</kbd>+<kbd>I</kbd> | Bold, italic |
| <kbd>Esc</kbd> | Leave it as it was |

## Mouse

| Gesture | Action |
| --- | --- |
| Click | Select a control (on a selected one: make it the primary one) |
| <kbd>Shift</kbd>+click, <kbd>Ctrl</kbd>+click | Add a control to the selection, or take it out |
| Drag a control | Move the selection; drop on a container to put it inside |
| <kbd>Alt</kbd>+drag a control | Move a copy of it |
| <kbd>Shift</kbd> while moving | Keep to one axis |
| Drag a handle | Resize (<kbd>Shift</kbd> keeps the proportions) |
| <kbd>Ctrl</kbd> while moving or resizing | No snapping |
| Hold <kbd>Alt</kbd> and point at a control | Distance from the selection to it |
| Drag on an empty spot | Rubber-band selection (<kbd>Shift</kbd> adds to it) |
| Wheel on the canvas | Move the canvas (<kbd>Shift</kbd>: sideways) |
| <kbd>Ctrl</kbd>+wheel on the canvas | Zoom around the pointer |
| <kbd>Space</kbd>+drag, or drag with the middle button | Move the canvas |
| Double-click a text of a control | Write it on the canvas |
| Double-click a control with no text | Open its main event's code, or a designed component in its tab |
| Right-click | Context menu |
| Drag a number sideways (Properties) | Lower or raise it; double-click it to type |
| Drag from the Insert panel | Place a control where you drop it |
| Double-click a name in the Layers panel | Rename the control |
| Drag a row of the Layers panel | Reorder, or move into another container |
| Drag the grip under the form | Resize the form |
| <kbd>Ctrl</kbd>+wheel in the code editor | Font size |
| <kbd>Ctrl</kbd>+click in the code editor | Go to the definition |
| Rest the mouse on a name in the code editor | Its type, documentation and problems |

## Lists, palettes and dialogs

| Keys | Action |
| --- | --- |
| <kbd>↑</kbd> / <kbd>↓</kbd> | Move in the command palette and Add control |
| <kbd>Enter</kbd> | Run the highlighted command, add the highlighted control, submit a dialog's field |
| <kbd>Esc</kbd> | Close the dialog, palette or menu |

## Project tree

After a click in the [Project tab](/pyzed/editor/projects/#files)'s tree:

| Keys | Action |
| --- | --- |
| <kbd>↑</kbd> <kbd>↓</kbd> | Move the selection |
| <kbd>←</kbd> <kbd>→</kbd> | Close / open the folder |
| <kbd>Enter</kbd> | Open the file |
| <kbd>Ctrl</kbd>+<kbd>N</kbd> / <kbd>Alt</kbd>+<kbd>N</kbd> | New file / new folder |
| <kbd>F2</kbd> | Rename |
| <kbd>Ctrl</kbd>+<kbd>X</kbd> / <kbd>Ctrl</kbd>+<kbd>C</kbd> / <kbd>Ctrl</kbd>+<kbd>V</kbd> | Cut / copy / paste |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Duplicate |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> | Undo / redo a file change |
| <kbd>Delete</kbd> / <kbd>Ctrl</kbd>+<kbd>Delete</kbd> | Move to the trash / delete for good |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>R</kbd> | Reveal in the file manager |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Enter</kbd> | Open in the default app |
| <kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd> / <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd> | Copy the path / the relative path |

## Code editor

| Keys | Action |
| --- | --- |
| <kbd>Ctrl</kbd>+<kbd>Space</kbd> | Show completions; over a hover card or with the list open, show all of the documentation |
| <kbd>Ctrl</kbd>+<kbd>K</kbd> <kbd>Ctrl</kbd>+<kbd>I</kbd> | Show the hover card of the name at the cursor |
| <kbd>F8</kbd> / <kbd>Shift</kbd>+<kbd>F8</kbd> | Next / previous problem |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>I</kbd> | Format the code with ruff |
| <kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>→</kbd> / <kbd>←</kbd> | Expand / shrink the selection (word, string, brackets, line, block) |
| <kbd>↑</kbd> / <kbd>↓</kbd> | Move in the completion list (wraps around) |
| <kbd>Page Up</kbd> / <kbd>Page Down</kbd> | Move nine rows in the list, or a page in the code |
| <kbd>Enter</kbd>, <kbd>Tab</kbd> | Accept the completion |
| <kbd>Esc</kbd> | Close the completion list |
| <kbd>F12</kbd> / <kbd>Ctrl</kbd>+<kbd>F12</kbd> | Go to the definition / the type's definition |
| <kbd>Alt</kbd>+<kbd>←</kbd> / <kbd>→</kbd> | Go back / forward |
| <kbd>Shift</kbd>+<kbd>F12</kbd> | Find all references |
| <kbd>F2</kbd> | Rename the symbol |
| <kbd>Ctrl</kbd>+<kbd>.</kbd> | Quick fixes and refactorings |
| <kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> | Organize imports |
| <kbd>Tab</kbd> | Indent with spaces |
| <kbd>Enter</kbd> | New line, keeping the indentation (one level more after `:`) |
| <kbd>Backspace</kbd> | In the indentation, remove one level |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>[</kbd> | Fold the block around the cursor |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>]</kbd> | Unfold it |
| <kbd>Ctrl</kbd>+<kbd>=</kbd> / <kbd>Ctrl</kbd>+<kbd>-</kbd> / <kbd>Ctrl</kbd>+<kbd>0</kbd> | Bigger, smaller, default font |
| <kbd>Ctrl</kbd>+<kbd>←</kbd> / <kbd>→</kbd> | Move by word |
| <kbd>Ctrl</kbd>+<kbd>Home</kbd> / <kbd>End</kbd> | Start or end of the code |
| <kbd>Shift</kbd>+movement | Select |
| <kbd>Ctrl</kbd>+<kbd>A</kbd>, <kbd>Ctrl</kbd>+<kbd>C</kbd>, <kbd>Ctrl</kbd>+<kbd>X</kbd>, <kbd>Ctrl</kbd>+<kbd>V</kbd> | Select all, copy, cut, paste |
| <kbd>Ctrl</kbd>+<kbd>F</kbd> / <kbd>Ctrl</kbd>+<kbd>H</kbd> | Find / find and replace |
| <kbd>F3</kbd> / <kbd>Shift</kbd>+<kbd>F3</kbd> | Next / previous match |
| <kbd>Ctrl</kbd>+<kbd>G</kbd> | Go to line |
| <kbd>Alt</kbd>+<kbd>Z</kbd> | Wrap long lines on or off |
| <kbd>Alt</kbd>+click | Add a cursor |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Add a cursor above / below |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Select the next match as another cursor |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>L</kbd> | Select every match |
| <kbd>Alt</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Move the line up / down |
| <kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Duplicate the line up / down, on every cursor (also <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd>) |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd> | Duplicate the selection of every cursor (the line without one) |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>K</kbd> | Delete the line |
| <kbd>Ctrl</kbd>+<kbd>/</kbd> | Toggle comment |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> | Undo / redo |
| <kbd>Ctrl</kbd>+<kbd>K</kbd> <kbd>Ctrl</kbd>+<kbd>0</kbd> / <kbd>J</kbd> | Fold / unfold everything |

The keys of another editor (JetBrains, Sublime Text, Atom, TextMate, Emacs) and Vim mode are in
[Base keymaps](/pyzed/editor/keymap/#base-keymaps).

The full list is in [the code editor component](/pyzed/components/code/#multiple-cursors-and-zeds-keys). Every one
of these keys can be changed in the [keymap editor](/pyzed/editor/keymap/).
