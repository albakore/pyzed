"""The ``ui_tree`` stand-in for ``_core`` leaves nothing behind for the tests that run after it."""

import pytest

from pyzed import _core, ui
from ui_tree import Node, install


def test_cached_widgets_built_with_the_fake_core_do_not_leak():
    # A swatch caches its checkerboard by size: one built while the fake is in place must not be
    # handed to the real core afterwards (it failed with "expected a Widget or str, got Node").
    with pytest.MonkeyPatch.context() as monkeypatch:
        install(monkeypatch)
        assert isinstance(ui.color_swatch("#ff0000", size=17), Node)
    assert isinstance(ui.color_swatch("#ff0000", size=17), _core.Widget)
