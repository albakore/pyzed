"""Pyzed: fast, modern GUIs for Python, rendered by Iced (Rust).

    import pyzed as pz

    class Counter(pz.App):
        count = 0

        def increment(self):
            self.count += 1

        def view(self):
            return pz.column([
                pz.text(f"Clicks: {self.count}", size=24),
                pz.ui.button("Click me", on_press=self.increment),
            ], spacing=12, padding=24)

    pz.run(Counter)

Layout and primitives live at the top level (``pz.column``, ``pz.text``, ``pz.canvas``...),
ready-made Zed-style components in ``pz.ui`` and colors in ``pz.themes``.
"""

import os as _os

# The native core allocates with mimalloc, which reads its options when the core loads. On
# Linux it would commit whole memory arenas up front; committing on demand keeps the resident
# memory where it was without the system allocator (and keeps mimalloc's speed).
_os.environ.setdefault("MIMALLOC_ARENA_EAGER_COMMIT", "0")
if _os.environ.get("PYZED_CORE_DIR") and _os.name == "nt":
    # A checkout of Pyzed run on Windows from WSL (see pyzed._wsl_windows): these sources, with the native core
    # cross-compiled for Windows in a folder of its own.
    __path__.append(_os.environ["PYZED_CORE_DIR"])
del _os

import functools as _functools  # noqa: E402

from ._core import (  # noqa: E402 - after the allocator options above
    Command,
    Span,
    Subscription,
    UNCHANGED,
    Widget,
    Workbook,
    autofocus,
    button,
    canvas,
    cell,
    checkbox,
    code_editor,
    column,
    container,
    every,
    focus_group,
    focusable,
    frames,
    grid,
    hover,
    image,
    image_viewer,
    listen,
    load_font,
    markdown,
    mouse_area,
    opaque,
    pick_list,
    pin,
    popup,
    post,
    progress_bar,
    qr_code,
    radio,
    resizable,
    responsive,
    rich_text,
    row,
    rule,
    scroll_into_view,
    scrollable,
    shader as _shader,
    sheet,
    slider,
    space,
    span,
    split,
    stack,
    svg,
    text,
    text_input,
    toggler,
    tooltip,
    virtual_column,
    window_edges,
)
from ._async import loop as asyncio_loop, spawn
from .app import App, Monitor, Window, monitors, renderer_info, run, safe_area, screenshot
from .splash import Splash
from .rendering import Rendering
from . import devices
from .devices import Device, device, set_device
from .workers import background
from .component import Component, provide, state, use_context
from .layout import anchor, anchor_layout, box, flex, flex_item
from .i18n import t
from .bidi import direction, get_direction, is_rtl, set_direction
from .hints import Color, FilePath, FolderPath, Icon, Multiline, Range
from .style import (Gradient, Mask, Paint, Style, clear_stylesheet, current_breakpoint, define_style, media, set_style,
                    stylesheet, viewport)
from .animation import Animation, Trigger, define_animation, presence, set_reduced_motion, stagger
from .animation_player import AnimationLibrary, AnimationPlayer, Call, Clip, Key, Track, load_animations
from .accessibility import system_reduced_motion
from .events import Event, on
from .dnd import DragEvent, drag_handle, draggable, droppable, sortable
from .forms import validation_errors
from .memoize import clear_memos, memo, memo_stats
from .icons import icon
from .theme import AutoTheme, Theme, themes
from . import dnd  # noqa: E402
from . import accessibility, animation, animation_player, bidi, component, forms, i18n, layout, style, draw, events, hot_reload, theme, icons, ui
from . import brand

# Loaded on first use, so ``import pyzed`` stays fast (an app that never opens the designer
# or reads the reference doesn't pay for them). ``pz.Dock`` and ``from pyzed import Dock``
# work the same as eager imports.
_LAZY = {
    "designer": ("designer", None),
    "reference": ("reference", None),
    "dock": ("dock", None),
    "game": ("game", None),
    "shading": ("shading", None),
    "Dock": ("dock", "Dock"),
    "DockPanel": ("dock", "DockPanel"),
    "is_pressed": ("game", "is_pressed"),
    "pressed": ("game", "pressed"),
    "services": ("services", None),
    "Clipboard": ("services", "Clipboard"),
    "FileDialog": ("services", "FileDialog"),
    "FileWatcher": ("services", "FileWatcher"),
    "HttpRequest": ("services", "HttpRequest"),
    "HttpResponse": ("services", "HttpResponse"),
    "Notification": ("services", "Notification"),
    "Process": ("services", "Process"),
    "Settings": ("services", "Settings"),
    "Shortcut": ("services", "Shortcut"),
    "Timer": ("services", "Timer"),
    "TrayIcon": ("services", "TrayIcon"),
    "TrayItem": ("services", "TrayItem"),
    "Worker": ("services", "Worker"),
    "system": ("system", None),
    "Launcher": ("system", "Launcher"),
    "NetworkMonitor": ("system", "NetworkMonitor"),
    "PowerMonitor": ("system", "PowerMonitor"),
    "SystemInfo": ("system", "SystemInfo"),
    "routing": ("routing", None),
    "Router": ("routing", "Router"),
    "RouterApp": ("routing", "RouterApp"),
    "link": ("routing", "link"),
    "nav_link": ("routing", "nav_link"),
    "not_found": ("routing", "not_found"),
    "redirect": ("routing", "redirect"),
    "rewrite": ("routing", "rewrite"),
    "Store": ("store", "Store"),
    "action": ("actions", "action"),
    "Action": ("actions", "Action"),
    "notifications": ("notifications", None),
    "notify": ("notifications", "notify"),
    "DesktopNotification": ("notifications", "DesktopNotification"),
    "middleware": ("routing", "middleware"),
    "use_router": ("routing", "use_router"),
    "use_pathname": ("routing", "use_pathname"),
    "use_params": ("routing", "use_params"),
    "use_search_params": ("routing", "use_search_params"),
    "iot": ("iot", None),
    "BluetoothDevice": ("iot", "BluetoothDevice"),
    "BluetoothScanner": ("iot", "BluetoothScanner"),
    "DeviceDiscovery": ("iot", "DeviceDiscovery"),
    "ModbusClient": ("iot", "ModbusClient"),
    "MqttClient": ("iot", "MqttClient"),
    "SerialPort": ("iot", "SerialPort"),
    "SerialWatcher": ("iot", "SerialWatcher"),
    "TcpClient": ("iot", "TcpClient"),
    "UdpSocket": ("iot", "UdpSocket"),
    "WebSocket": ("iot", "WebSocket"),
}

from typing import TYPE_CHECKING as _TYPE_CHECKING

if _TYPE_CHECKING:  # what ``__getattr__`` loads, so type checkers and editors see the real names
    from . import designer, reference, dock, game, shading, services, system, routing, notifications, iot  # noqa: F401
    from .dock import Dock, DockPanel  # noqa: F401
    from .game import is_pressed, pressed  # noqa: F401
    from .services import Clipboard, FileDialog, FileWatcher, HttpRequest, HttpResponse, Notification, Process, Settings, Shortcut, Timer, TrayIcon, TrayItem, Worker  # noqa: F401
    from .system import Launcher, NetworkMonitor, PowerMonitor, SystemInfo  # noqa: F401
    from .routing import Router, RouterApp, link, nav_link, not_found, redirect, rewrite, middleware, use_router, use_pathname, use_params, use_search_params  # noqa: F401
    from .store import Store  # noqa: F401
    from .actions import action, Action  # noqa: F401
    from .notifications import notify, DesktopNotification  # noqa: F401
    from .iot import BluetoothDevice, BluetoothScanner, DeviceDiscovery, ModbusClient, MqttClient, SerialPort, SerialWatcher, TcpClient, UdpSocket, WebSocket  # noqa: F401


def _version_key(version):
    """Sorts ``"1.10.0"`` after ``"1.9.0"`` (and a final release after its ``rc``)."""
    import re

    release, rest = re.match(r"([\d.]*)(.*)", version).groups()
    return tuple(int(n) for n in release.split(".") if n), rest == "", rest


def __getattr__(name):
    if name == "__version__":
        # The version lives only in Cargo.toml; read it from the installed package metadata
        # (importlib.metadata is slow to import, so only when someone asks).
        try:
            import sys
            from importlib.metadata import distributions

            versions = [d.version for d in distributions(name="pyzed-ui")]  # in sys.path order, like imports
            # A packaged app installed over an older version can keep the old metadata next to the new: the newest
            value = max(versions, key=_version_key) if getattr(sys, "frozen", False) else versions[0]
        except Exception:  # pragma: no cover - running from a source tree without metadata
            import os

            value = os.environ.get("PYZED_VERSION") or "0+unknown"  # a checkout run on Windows from WSL
    elif name in _LAZY:
        import importlib

        module, attr = _LAZY[name]
        value = importlib.import_module(f".{module}", __name__)
        if attr is not None:
            value = getattr(value, attr)
    else:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    globals()[name] = value
    return value


def __dir__():
    return sorted({*globals(), *_LAZY, "__version__"})


def hspace(width="fill"):
    """Flexible horizontal gap (pushes siblings in a row apart)."""
    return space(width=width)


def vspace(height="fill"):
    """Flexible vertical gap (pushes siblings in a column apart)."""
    return space(height=height)


def _shader_uniform(value):
    # Theme tokens ("accent", "text_muted"...) become the current theme's color; the core takes hex.
    if isinstance(value, str) and not value.startswith("#") and isinstance(getattr(theme.current(), value, None), str):
        return theme.current().color(value)
    return value


@_functools.wraps(_shader)
def shader(code, *args, uniforms=None, **kwargs):
    if uniforms:
        uniforms = {name: _shader_uniform(value) for name, value in dict(uniforms).items()}
    # A shader graph: a ``.pzshad`` path, a ``pyzed.shading`` Graph or Shader.
    source = code if hasattr(code, "__pyzed_shader__") else None
    if source is None and not (isinstance(code, str) and "fn shade" in code):
        from .shading.runtime import resolve

        source = resolve(code)
    if source is not None:
        code, uniforms, textures, defaults = source.__pyzed_shader__(uniforms)
        for key, value in defaults.items():
            kwargs.setdefault(key, value)
        if textures:
            kwargs.setdefault("textures", textures)
    if uniforms:
        kwargs["uniforms"] = uniforms
    return _shader(code, *args, **kwargs)


shader.__doc__ = (_shader.__doc__ or "") + """

``code`` can also be a shader graph: a ``.pzshad`` file made in Pyzed Design, or a
``pyzed.shading.Graph``/``Shader``. Then ``uniforms`` sets its mutable variables by name.
"""


def center(content, **kwargs):
    """Centers ``content`` in all the available space."""
    return container(content, center=True, **kwargs)


def vertical_slider(min, max, value, **kwargs):  # noqa: A002 - mirrors slider()
    """A slider that moves up and down (``slider(..., vertical=True)``)."""
    return slider(min, max, value, vertical=True, **kwargs)


__all__ = [
    "Animation",
    "AnimationLibrary",
    "AnimationPlayer",
    "Call",
    "Clip",
    "Key",
    "Track",
    "Trigger",
    "UNCHANGED",
    "load_animations",
    "App",
    "Color",
    "Gradient",
    "Icon",
    "Multiline",
    "FilePath",
    "FolderPath",
    "Range",
    "Mask",
    "Paint",
    "Style",
    "AutoTheme",
    "Command",
    "Component",
    "Dock",
    "DockPanel",
    "Event",
    "Span",
    "Subscription",
    "Theme",
    "Widget",
    "Workbook",
    "Window",
    "Splash",
    "Rendering",
    "Device",
    "device",
    "devices",
    "set_device",
    "background",
    "Clipboard",
    "FileDialog",
    "FileWatcher",
    "HttpRequest",
    "HttpResponse",
    "Notification",
    "Process",
    "Settings",
    "Shortcut",
    "Timer",
    "TrayIcon",
    "TrayItem",
    "Worker",
    "Launcher",
    "NetworkMonitor",
    "PowerMonitor",
    "SystemInfo",
    "BluetoothDevice",
    "BluetoothScanner",
    "DeviceDiscovery",
    "ModbusClient",
    "MqttClient",
    "SerialPort",
    "SerialWatcher",
    "TcpClient",
    "UdpSocket",
    "WebSocket",
    "Router",
    "RouterApp",
    "link",
    "nav_link",
    "not_found",
    "redirect",
    "rewrite",
    "middleware",
    "use_router",
    "use_pathname",
    "use_params",
    "use_search_params",
    "Store",
    "action",
    "Action",
    "notify",
    "DesktopNotification",
    "accessibility",
    "animation",
    "animation_player",
    "asyncio_loop",
    "button",
    "canvas",
    "cell",
    "center",
    "checkbox",
    "clear_memos",
    "code_editor",
    "column",
    "clear_stylesheet",
    "container",
    "current_breakpoint",
    "define_animation",
    "define_style",
    "designer",
    "reference",
    "dock",
    "component",
    "draw",
    "events",
    "every",
    "frames",
    "game",
    "anchor",
    "anchor_layout",
    "box",
    "flex",
    "forms",
    "flex_item",
    "grid",
    "hot_reload",
    "hover",
    "is_pressed",
    "hspace",
    "i18n",
    "bidi",
    "direction",
    "get_direction",
    "is_rtl",
    "set_direction",
    "icon",
    "icons",
    "image",
    "image_viewer",
    "layout",
    "listen",
    "load_font",
    "markdown",
    "media",
    "memo",
    "memo_stats",
    "mouse_area",
    "on",
    "opaque",
    "pick_list",
    "pin",
    "autofocus",
    "focus_group",
    "focusable",
    "scroll_into_view",
    "dnd",
    "DragEvent",
    "drag_handle",
    "draggable",
    "droppable",
    "sortable",
    "popup",
    "post",
    "presence",
    "pressed",
    "progress_bar",
    "qr_code",
    "shader",
    "sheet",
    "radio",
    "resizable",
    "window_edges",
    "responsive",
    "rich_text",
    "row",
    "rule",
    "run",
    "renderer_info",
    "monitors",
    "Monitor",
    "safe_area",
    "screenshot",
    "services",
    "scrollable",
    "slider",
    "space",
    "span",
    "spawn",
    "set_reduced_motion",
    "system_reduced_motion",
    "provide",
    "set_style",
    "split",
    "stack",
    "stagger",
    "style",
    "stylesheet",
    "state",
    "use_context",
    "svg",
    "t",
    "text",
    "text_input",
    "theme",
    "themes",
    "toggler",
    "tooltip",
    "validation_errors",
    "ui",
    "brand",
    "vertical_slider",
    "viewport",
    "virtual_column",
    "vspace",
]
