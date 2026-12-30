"""The translation files of a form: where a ``@key`` text is written, and changing it from the canvas.

A form's texts come from the ``locales`` folders next to it and above it, up to the project's root
(``binding.load_texts``): one ``<language>.json`` per language. Editing a ``@key`` text on the canvas changes
the text of the language being shown, in its file; the form keeps the key.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .. import i18n


#: The languages offered to translate a form to, with the name each gives itself.
NAMES = {
    "ar": "العربية", "bg": "Български", "ca": "Català", "cs": "Čeština", "da": "Dansk", "de": "Deutsch",
    "el": "Ελληνικά", "en": "English", "es": "Español", "et": "Eesti", "eu": "Euskara", "fa": "فارسی", "fi": "Suomi",
    "fr": "Français", "gl": "Galego", "he": "עברית", "hi": "हिन्दी", "hr": "Hrvatski", "hu": "Magyar",
    "id": "Bahasa Indonesia", "it": "Italiano", "ja": "日本語", "ko": "한국어", "lt": "Lietuvių", "lv": "Latviešu",
    "nb": "Norsk bokmål", "nl": "Nederlands", "pl": "Polski", "pt": "Português", "ro": "Română", "ru": "Русский",
    "sk": "Slovenčina", "sl": "Slovenščina", "sr": "Српски", "sv": "Svenska", "th": "ไทย", "tr": "Türkçe",
    "uk": "Українська", "ur": "اردو", "vi": "Tiếng Việt", "zh": "中文",
}


def language_name(code: str) -> str:
    """The name of a language in itself (``"es_AR"`` is ``Español (AR)``), or its code."""
    language, _, region = i18n.normalize(code).partition("_")
    name = NAMES.get(language)
    return code if name is None else f"{name} ({region.upper()})" if region else name


def folders(path: Optional[Path]) -> List[Path]:
    """The ``locales`` folders that the form at ``path`` reads, the nearest first."""
    if path is None:
        return []
    found: List[Path] = []
    folder = Path(path).resolve().parent
    for candidate in (folder, *folder.parents):
        locales = candidate / "locales"
        if locales.is_dir():
            found.append(locales)
        if (candidate / "pyproject.toml").exists() or (candidate / ".git").exists():
            break
    return found


def _read(file: Path) -> Optional[Dict[str, Any]]:
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _slot(data: Dict[str, Any], key: str) -> Tuple[Dict[str, Any], str]:
    """The table of ``data`` that has ``key``, or where it goes, and its name there: a file may nest its texts
    (``{"login": {"title": ...}}``) or not (``{"login.title": ...}``)."""
    head, _, rest = key.partition(".")
    if key not in data and rest and isinstance(data.get(head), dict):
        return _slot(data[head], rest)
    return data, key


def _file(folder: Path, language: str) -> Path:
    """The file of ``language`` in ``folder``, whatever way its name is written (``es-AR``, ``es_ar``)."""
    for file in sorted(folder.glob("*.json")):
        if i18n.normalize(file.stem) == language:
            return file
    return folder / f"{language}.json"


def text(file: Path, key: str) -> Optional[str]:
    """The text of ``key`` in ``file``; ``None`` when it is not there or has plural forms."""
    data = _read(file)
    if data is None:
        return None
    table, name = _slot(data, key)
    value = table.get(name)
    return value if isinstance(value, str) else None


def find(path: Optional[Path], key: str, language: Optional[str] = None) -> Optional[Tuple[Path, str]]:
    """The file where the text of ``key`` in ``language`` (the current one by default) is changed, and the
    language of that file. ``None`` when no file of the form at ``path`` has the key (or it has plural forms)."""
    language = i18n.normalize(language or i18n.language())
    own = [language, language.partition("_")[0]]
    home: Optional[Path] = None
    for folder in reversed(folders(path)):  # the last one read is the one that counts
        for candidate in own:
            file = _file(folder, candidate)
            if text(file, key) is not None:
                return file, candidate
        if home is None and any(text(file, key) is not None for file in folder.glob("*.json")):
            home = folder
    # another language has it: this one gets its own
    return (_file(home, own[1]), own[1]) if home is not None else None


def languages(path: Optional[Path], *others: str) -> List[str]:
    """The languages with a file for the form at ``path``, and ``others``, sorted."""
    return sorted({i18n.normalize(file.stem) for folder in folders(path) for file in folder.glob("*.json")} | {*others})


def put(file: Path, key: str, value: str) -> None:
    """Writes the text of ``key`` in ``file`` (made when it does not exist), leaving the rest as it was."""
    source = file.read_text(encoding="utf-8") if file.exists() else ""
    data = json.loads(source) if source.strip() else {}
    table, name = _slot(data, key)
    if table.get(name) == value:
        return
    table[name] = value
    indent = re.search(r"\n([ \t]+)\"", source)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(data, ensure_ascii=False, indent=indent[1] if indent else 2) + "\n", encoding="utf-8")


def add(path: Path, key: str, value: str, language: Optional[str] = None) -> List[Path]:
    """Adds ``key`` with the text ``value`` for ``language`` (the current one by default) and, so that no
    language shows the key, for the others with a file. Returns the files written."""
    found = folders(path)
    folder = found[0] if found else Path(path).resolve().parent / "locales"
    language = i18n.normalize(language or i18n.language()).partition("_")[0]
    files = [_file(folder, language)]
    if folder.is_dir():
        files += [file for file in sorted(folder.glob("*.json")) if file not in files]
    for file in files:
        if text(file, key) is None:
            put(file, key, value)
            i18n.add(file.stem, {key: value})
    return files


def free_key(path: Optional[Path], key: str) -> str:
    """``key``, or ``key_2``, ``key_3``... when a file already uses it for another text."""
    files = [file for folder in folders(path) for file in folder.glob("*.json")]
    taken = [data for data in map(_read, files) if data is not None]

    def used(name: str) -> bool:
        return any(last in table for table, last in (_slot(data, name) for data in taken))

    out, n = key, 2
    while used(out):
        out, n = f"{key}_{n}", n + 1
    return out
