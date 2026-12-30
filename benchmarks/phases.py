"""Where the time of a redraw goes, phase by phase, for typical views of Pyzed and its designer.

Runs off-screen (no window, no GPU) and prints the median milliseconds of each phase of a redraw
after a message that changes nothing, the worst case for a view without ``pz.memo``::

    python benchmarks/phases.py                 # every scenario
    python benchmarks/phases.py rows designer   # some of them
    python benchmarks/phases.py --json out.json

``python`` is ``view()``, ``build`` turns its widgets into iced elements, ``layout`` compares them with the
last ones and places them, ``update`` delivers the redraw event, ``draw`` records what to paint and
``render`` paints the whole window on the CPU (a window only repaints what changed).
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import tempfile
from pathlib import Path

os.environ.setdefault("PYZED_CONFIG_DIR", tempfile.mkdtemp(prefix="pyzed-bench-"))
os.environ.setdefault("PYZED_TRUST_ALL", "1")

import pyzed as pz  # noqa: E402
from pyzed import _core, ui  # noqa: E402

PHASES = ("python", "build", "layout", "update", "draw", "render")
SIZE = (1440, 900)


class Rows(pz.App):
    """A thousand rows of a label and a button in a scroll area, as in ``apps/pyzed/bench.py``."""

    count = 1000

    def view(self):
        rows = [pz.row([ui.label(f"Row {i}", width="fill"), ui.button("Open", "open")], align="center")
                for i in range(self.count)]
        return pz.scrollable(pz.column(rows, spacing=2, padding=8), height="fill", width="fill")


class MemoRows(Rows):
    """The same rows built once by ``@pz.memo``."""

    def view(self):
        return pz.column([ui.label("Title"), rows(self.count)])


@pz.memo
def rows(count):
    return pz.scrollable(pz.column([
        pz.row([ui.label(f"Row {i}", width="fill"), ui.button("Open", "open")], align="center")
        for i in range(count)], spacing=2, padding=8), height="fill", width="fill")


def big_form(path: Path, controls: int = 80) -> Path:
    """A form with ``controls`` controls of the common types, saved in ``path``."""
    from pyzed.designer.model import Control, Form

    kinds = ("label", "button", "input", "checkbox", "select", "slider", "progress", "switch")
    form = Form("Main", width=1000, height=820)
    for i in range(controls):
        kind = kinds[i % len(kinds)]
        form.controls.append(Control(f"{kind}{i}", kind, 20 + (i % 6) * 160, 20 + (i // 6) * 56, 150, 34))
    path.write_text(json.dumps(form.to_dict()), encoding="utf-8")
    return path


def designer(select: int = 1, code: int = 0):
    """The designer with a form of 80 controls open, ``select`` of them selected and, with ``code``, a file
    of that many lines in the code editor."""
    from pyzed.designer.app import Designer

    folder = Path(tempfile.mkdtemp(prefix="pyzed-bench-form-"))
    app = Designer(big_form(folder / "main.pzform"), language_servers=False)
    app.window_size = SIZE
    names = [c.name for c in app.doc.form.controls]
    app.doc.select(names[:select])
    if code:
        path = folder / "module.py"
        path.write_text("".join(
            f"def function_{i}(value, *, scale=1.0):\n    \"\"\"Returns ``value`` scaled.\"\"\"\n"
            f"    if value > {i}:\n        return value * scale + {i}\n    return None\n\n\n"
            for i in range(code // 7)), encoding="utf-8")
        app.open_path(path)
    return app


SCENARIOS = {
    "rows": Rows,
    "memo": MemoRows,
    "designer": designer,
    "designer-code": lambda: designer(code=3000),
}


def measure(app, runs: int, size=SIZE, scale: float = 1.0) -> dict:
    """The median milliseconds of each phase over ``runs`` redraws."""
    samples = []

    def script():
        for _ in range(3):  # warm the caches
            yield ("measure",)
        for _ in range(runs):
            samples.append((yield ("measure",)))

    _core.record(app() if callable(app) else app, script(), size=size, scale=scale, renderer="cpu")
    medians = [statistics.median(column) for column in zip(*samples)]
    result = {name: round(value, 3) for name, value in zip(PHASES, medians)}
    result["redraw"] = round(statistics.median(sum(s) for s in samples), 3)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("scenarios", nargs="*", choices=[*SCENARIOS, []], help="which ones (default: all)")
    parser.add_argument("--runs", type=int, default=30)
    parser.add_argument("--json", type=Path, help="also write the numbers here")
    args = parser.parse_args()
    results = {}
    print(f"{'':16}" + "".join(f"{name:>9}" for name in (*PHASES, "redraw")))
    for name in args.scenarios or SCENARIOS:
        result = results[name] = measure(SCENARIOS[name], args.runs)
        print(f"{name:16}" + "".join(f"{result[k]:9.2f}" for k in (*PHASES, "redraw")), flush=True)
    if args.json:
        args.json.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
