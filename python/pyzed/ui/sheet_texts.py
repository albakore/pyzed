"""The texts of ``ui.Spreadsheet`` in each language, looked up by the English one.

They are in ``pyzed.i18n`` as ``pyzed.sheet.<text in lower case, with _ for the rest>``, so an app can add its
language: ``pyzed.i18n.add("fr", {"pyzed": {"sheet": {"paste_values_only": "Coller les valeurs"}}})``.
"""

from __future__ import annotations

import re
from functools import lru_cache
from typing import Any

from .. import i18n as _i18n

_ES = {
    # number formats
    "Automatic": "Automático", "Plain text": "Texto sin formato", "Number": "Número", "Percent": "Porcentaje",
    "Scientific": "Científico", "Financial": "Financiero", "Currency": "Moneda", "Currency rounded": "Moneda redondeada",
    "Date": "Fecha", "Time": "Hora", "Date time": "Fecha y hora", "Duration": "Duración",
    # toolbar
    "Undo": "Deshacer", "Redo": "Rehacer", "Format as currency": "Formato de moneda",
    "Format as percent": "Formato de porcentaje", "Decrease decimal places": "Quitar decimales",
    "Increase decimal places": "Añadir decimales", "More formats": "Más formatos", "Bold": "Negrita",
    "Italic": "Cursiva", "Strikethrough": "Tachado", "Underline": "Subrayado", "Text color": "Color del texto",
    "Fill color": "Color de relleno", "Reset": "Restablecer", "No fill": "Sin relleno", "Borders": "Bordes",
    "Merge cells": "Combinar celdas", "Alignment": "Alineación", "Wrap text": "Ajustar texto",
    "Sort A → Z": "Ordenar A → Z", "Sort Z → A": "Ordenar Z → A", "Filter": "Filtro", "Freeze": "Inmovilizar",
    "Functions": "Funciones", "All functions…": "Todas las funciones…", "{n} functions: {names}…": "{n} funciones: {names}…",
    "Conditional formatting": "Formato condicional", "Data validation": "Validación de datos", "Note": "Nota",
    "Find and replace": "Buscar y reemplazar",
    "All borders": "Todos los bordes", "Inner borders": "Bordes interiores", "Outer borders": "Bordes exteriores",
    "Top border": "Borde superior", "Bottom border": "Borde inferior", "Left border": "Borde izquierdo",
    "Right border": "Borde derecho", "Clear borders": "Quitar bordes",
    "Left": "Izquierda", "Center": "Centro", "Right": "Derecha", "Top": "Arriba", "Middle": "En medio",
    "Bottom": "Abajo",
    "No rows": "Ninguna fila", "1 row": "1 fila", "2 rows": "2 filas", "Up to row {n}": "Hasta la fila {n}",
    "No columns": "Ninguna columna", "1 column": "1 columna", "2 columns": "2 columnas",
    "Up to column {n}": "Hasta la columna {n}",
    # find
    "Find": "Buscar", "Previous": "Anterior", "Next": "Siguiente", "Replace with": "Reemplazar por",
    "Replace": "Reemplazar", "Replace all": "Reemplazar todo", "Match case": "Mayúsculas y minúsculas",
    "Entire cell": "Celda completa", "In formulas": "En fórmulas", "All sheets": "Todas las hojas", "Close": "Cerrar",
    "{i} of {n}": "{i} de {n}", "{n} found": "{n} encontradas", "Replaced: {n}": "Reemplazos: {n}",
    # sheet tabs
    "Add sheet": "Añadir hoja", "Rename": "Cambiar nombre", "Duplicate": "Duplicar", "Delete": "Eliminar",
    "Move left": "Mover a la izquierda", "Move right": "Mover a la derecha", "Color": "Color", "Red": "Rojo",
    "Orange": "Naranja", "Yellow": "Amarillo", "Green": "Verde", "Blue": "Azul", "Purple": "Morado",
    "No color": "Sin color", "Sum": "Suma", "Average": "Promedio", "Count": "Recuento",
    # menus
    "Cut": "Cortar", "Copy": "Copiar", "Paste": "Pegar", "Paste values only": "Pegar solo los valores",
    "Insert row above": "Insertar fila encima", "Insert row below": "Insertar fila debajo",
    "Insert column left": "Insertar columna a la izquierda", "Insert column right": "Insertar columna a la derecha",
    "Delete row": "Eliminar fila", "Delete column": "Eliminar columna", "Hide row": "Ocultar fila",
    "Unhide rows": "Mostrar filas", "Hide column": "Ocultar columna", "Unhide columns": "Mostrar columnas",
    "Fit to data": "Ajustar a los datos", "Clear contents": "Borrar contenido", "Clear formatting": "Borrar formato",
    "Insert note": "Insertar nota", "No options": "Sin opciones",
    "Filter by condition": "Filtrar por condición", "e.g. >100, <>Done, *north*": "p. ej. >100, <>Hecho, *norte*",
    "Filter by values": "Filtrar por valores", "Select all": "Elegir todo", "Clear": "Borrar", "Search": "Buscar…",
    "(Blanks)": "(Vacías)", "Cancel": "Cancelar", "OK": "Aceptar",
    # panels
    "Note in {cell}": "Nota en {cell}", "Save": "Guardar", "Apply to range": "Aplicar al rango",
    "Format cells if…": "Dar formato si…", "Formula, e.g. =A1>B1": "Fórmula, p. ej. =A1>B1", "Value": "Valor",
    "and": "y", "Lowest value": "Valor más bajo", "Highest value": "Valor más alto", "Bar color": "Color de la barra",
    "Add rule": "Añadir regla", "Rules on this sheet": "Reglas de esta hoja", "Color scale": "Escala de color",
    "Data bar": "Barra de datos", "Custom formula {formula}": "Fórmula {formula}", "Criteria": "Criterio",
    "Options, separated by commas": "Opciones, separadas por comas", "yyyy-mm-dd": "aaaa-mm-dd", "Min": "Mín.",
    "Max": "Máx.", "Reject invalid input": "Rechazar lo que no valga",
    "Help text shown for invalid data": "Ayuda que se muestra si no vale", "Remove": "Quitar", "Done": "Hecho",
    "{value} is not allowed in {cell}.": "{value} no se permite en {cell}.",
    "Greater than": "Es mayor que", "Greater than or equal to": "Es mayor o igual que", "Less than": "Es menor que",
    "Less than or equal to": "Es menor o igual que", "Is equal to": "Es igual a", "Is not equal to": "No es igual a",
    "Is between": "Está entre", "Is not between": "No está entre", "Text contains": "El texto contiene",
    "Text does not contain": "El texto no contiene", "Text starts with": "El texto empieza por",
    "Text ends with": "El texto termina en", "Is empty": "Está vacía", "Is not empty": "No está vacía",
    "Duplicate values": "Valores duplicados", "Unique values": "Valores únicos",
    "Custom formula is": "Fórmula personalizada", "Dropdown (from a list)": "Desplegable (de una lista)",
    "Dropdown (from a range)": "Desplegable (de un rango)", "Number between": "Número entre",
    "Whole number between": "Número entero entre", "Date between": "Fecha entre",
    "Text length between": "Longitud del texto entre", "Checkbox": "Casilla",
}


@lru_cache(maxsize=512)
def _key(english: str) -> str:
    return "pyzed.sheet." + (re.sub(r"[^a-z0-9]+", "_", english.lower()).strip("_") or "text")


_i18n.add("en", {"pyzed": {"sheet": {_key(text)[12:]: text for text in _ES}}})
_i18n.add("es", {"pyzed": {"sheet": {_key(text)[12:]: spanish for text, spanish in _ES.items()}}})


def tr(english: str, **values: Any) -> str:
    """``english`` in the current language, with ``values`` in its ``{names}``."""
    return _i18n.t(_key(english), default=english, **values)
