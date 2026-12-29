"""The few texts the components write by themselves ("Search…", "No matches"), in each language.

They follow ``pyzed.i18n``, like the dialogs and the calendars; every component that shows one also takes
your own text (``placeholder=``, ``empty=``...). Add a language with
``pyzed.i18n.add("fr", {"pyzed": {"ui": {"search": "Rechercher…"}}})``.
"""

from __future__ import annotations

from .. import i18n as _i18n

_i18n.add("en", {"pyzed": {"ui": {
    "search": "Search…",
    "select": "Select…",
    "no_matches": "No matches",
    "no_results": "No results",
    "command": "Execute a command…",
    "choose_file": "Choose a file…",
    "choose_folder": "Choose a folder…",
    "images": "Images",
    "audio": "Audio",
    "video": "Video",
    "fonts": "Fonts",
    "shaders": "Shaders",
    "data": "Data",
    "clear": "Clear",
    "close": "Close",
    "previous": "Previous",
    "next": "Next",
    "modules": "Modules…",
    "no_camera": "No camera",
    "waiting_camera": "Waiting for the camera…",
    "paused": "PAUSED",
    "no_shortcuts": "No shortcut matches.",
    "search_shortcuts": "Search shortcuts…",
}}})
_i18n.add("es", {"pyzed": {"ui": {
    "search": "Buscar…",
    "select": "Elegir…",
    "no_matches": "Sin coincidencias",
    "no_results": "Sin resultados",
    "command": "Ejecuta un comando…",
    "choose_file": "Elige un archivo…",
    "choose_folder": "Elige una carpeta…",
    "images": "Imágenes",
    "audio": "Audio",
    "video": "Vídeo",
    "fonts": "Fuentes",
    "shaders": "Shaders",
    "data": "Datos",
    "clear": "Borrar",
    "close": "Cerrar",
    "previous": "Anterior",
    "next": "Siguiente",
    "modules": "Módulos…",
    "no_camera": "No hay cámara",
    "waiting_camera": "Esperando a la cámara…",
    "paused": "EN PAUSA",
    "no_shortcuts": "Ningún atajo coincide.",
    "search_shortcuts": "Buscar atajos…",
}}})


def text(key: str) -> str:
    """The component text ``key`` in the current language."""
    return _i18n.t(f"pyzed.ui.{key}")
