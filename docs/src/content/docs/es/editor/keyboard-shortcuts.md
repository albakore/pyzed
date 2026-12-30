---
title: Atajos de teclado
description: "Todos los atajos de teclado de Pyzed Design, el diseñador de GUIs para Python: comandos globales, el lienzo, los diálogos y el editor de código."
sidebar:
  order: 12
---

Pulsa <kbd>F1</kbd> en el editor para ver esta lista con buscador. En macOS, <kbd>Cmd</kbd> funciona donde un atajo
global dice <kbd>Ctrl</kbd>.

:::tip
Estas son las teclas de fábrica. Cambia cualquiera en el [editor de keymap](/pyzed/es/editor/keymap/)
(<kbd>Ctrl</kbd>+<kbd>K</kbd> <kbd>Ctrl</kbd>+<kbd>S</kbd>); <kbd>F1</kbd> siempre muestra las teclas vigentes.
:::

## Globales

Funcionan en cualquier sitio, incluso mientras escribes en el editor de código.

| Teclas | Comando |
| --- | --- |
| <kbd>Ctrl</kbd>+<kbd>N</kbd> | Nuevo formulario |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>N</kbd> | Nuevo componente |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> | Abrir |
| <kbd>Ctrl</kbd>+<kbd>P</kbd> | Ir a un archivo |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>O</kbd> | Abrir proyecto reciente (el selector de proyectos) |
| <kbd>Ctrl</kbd>+<kbd>S</kbd> | Guardar |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>S</kbd> | Guardar como |
| <kbd>Ctrl</kbd>+<kbd>,</kbd> | Ajustes |
| <kbd>Ctrl</kbd>+<kbd>K</kbd> <kbd>Ctrl</kbd>+<kbd>S</kbd> | [Editor de keymap](/pyzed/es/editor/keymap/) |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> | Paleta de comandos |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd> | Añadir control |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>F</kbd> | [Buscar en el proyecto](/pyzed/es/editor/code-editor/#buscar-en-el-proyecto) |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>H</kbd> | Reemplazar en el proyecto |
| <kbd>Ctrl</kbd>+<kbd>B</kbd> | Mostrar u ocultar el dock izquierdo |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>B</kbd> | Mostrar u ocultar el dock derecho |
| <kbd>Ctrl</kbd>+<kbd>J</kbd> | Mostrar u ocultar el dock inferior |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Y</kbd> | Consola |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>U</kbd> | Logs |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>A</kbd> | Mostrar el [panel del agente](/pyzed/es/editor/ai-agents/) |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>I</kbd> | [Asistente en línea](/pyzed/es/editor/ai-agents/#asistente-en-línea) en el editor de código |
| <kbd>F5</kbd> | Ejecutar |
| <kbd>Shift</kbd>+<kbd>F5</kbd> | Detener |
| <kbd>F6</kbd> | [Probar en el lienzo](/pyzed/es/editor/try-on-the-canvas/), y volver al diseño (también con <kbd>Esc</kbd>) |
| <kbd>F7</kbd> | Editar el código |
| <kbd>F1</kbd> | Atajos de teclado |
| <kbd>Shift</kbd>+<kbd>F1</kbd> | [Referencia](/pyzed/es/editor/reference/) del control seleccionado o del nombre bajo el cursor |

Con un diálogo abierto solo actúan las teclas de la paleta, Ajustes, Atajos de teclado y Editor de keymap; las demás esperan a que se
cierre.

## Lienzo

Actúan cuando el lienzo tiene el teclado: después de hacer clic en el formulario, en un control, en un componente del
panel Insertar o en una fila del panel Capas. Llevar el puntero a un dock le da el teclado a ese panel (así
escribir en un campo nunca mueve un control), y el editor de código lo conserva mientras escribes; haz clic otra vez
en el lienzo para recuperar sus atajos.

| Teclas | Acción |
| --- | --- |
| <kbd>←</kbd> <kbd>→</kbd> <kbd>↑</kbd> <kbd>↓</kbd> | Mover la selección 1 px |
| <kbd>Shift</kbd>+flechas | Moverla un paso de cuadrícula (1 px con el snap apagado) |
| <kbd>Supr</kbd>, <kbd>Retroceso</kbd> | Eliminar la selección |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> | Copiar |
| <kbd>Ctrl</kbd>+<kbd>X</kbd> | Cortar |
| <kbd>Ctrl</kbd>+<kbd>V</kbd> | Pegar |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Duplicar |
| <kbd>Ctrl</kbd>+<kbd>A</kbd> | Seleccionar todos los controles |
| <kbd>Ctrl</kbd>+<kbd>G</kbd> | Agrupar la selección en un panel invisible |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd> | Desagrupar: sacar los hijos del contenedor seleccionado |
| <kbd>Shift</kbd>+<kbd>A</kbd> | Añadir auto layout: envolver la selección en una fila o columna flex |
| <kbd>Ctrl</kbd>+<kbd>]</kbd>, <kbd>Ctrl</kbd>+<kbd>[</kbd> | Traer la selección adelante, enviarla atrás ([orden z](/pyzed/es/editor/toolbox-and-canvas/#orden-z)) |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>]</kbd>, <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>[</kbd> | Traerla al frente, enviarla al fondo |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> | Deshacer |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd>, <kbd>Ctrl</kbd>+<kbd>Y</kbd> | Rehacer |
| <kbd>Enter</kbd> | Abrir el código del evento principal del control seleccionado |
| <kbd>Ctrl</kbd>+<kbd>Enter</kbd> | [Escribir su texto](/pyzed/es/editor/toolbox-and-canvas/#escribir-en-el-lienzo) en el lienzo |
| <kbd>Shift</kbd>+<kbd>Enter</kbd> | Seleccionar el contenedor que tiene la selección |
| <kbd>Alt</kbd>+<kbd>→</kbd>, <kbd>Alt</kbd>+<kbd>←</kbd> | Seleccionar el control siguiente o anterior de su lado |
| <kbd>F2</kbd> | Renombrar el control seleccionado en el panel Capas |
| <kbd>Ctrl</kbd>+<kbd>=</kbd>, <kbd>Ctrl</kbd>+<kbd>-</kbd>, <kbd>Ctrl</kbd>+<kbd>0</kbd> | Acercar el lienzo, alejarlo, volver al 100 % |
| <kbd>Shift</kbd>+<kbd>1</kbd>, <kbd>Shift</kbd>+<kbd>2</kbd> | Ajustar el formulario a la ventana, zoom a la selección |
| <kbd>Shift</kbd>+<kbd>F6</kbd> | El formulario en [varios tamaños a la vez](/pyzed/es/editor/several-sizes/), y volver a uno |
| <kbd>G</kbd> | Mostrar u ocultar la cuadrícula |
| <kbd>Esc</kbd> | Cancelar un arrastre, cerrar un menú, salir del modo [orden de tabulación](/pyzed/es/editor/toolbox-and-canvas/#orden-de-tabulación), soltar la herramienta de colocar o seleccionar el contenedor de la selección (el formulario, si no hay) |

### Escribir un texto

Mientras se [escribe un texto en el lienzo](/pyzed/es/editor/toolbox-and-canvas/#escribir-en-el-lienzo):

| Teclas | Acción |
| --- | --- |
| <kbd>Enter</kbd> | Terminar y conservarlo (una línea nueva en un área de texto y en Markdown, donde termina <kbd>Ctrl</kbd>+<kbd>Enter</kbd>) |
| <kbd>Shift</kbd>+<kbd>Enter</kbd> | Una línea nueva en una etiqueta, un título, un aviso o un estado vacío |
| <kbd>Tab</kbd>, <kbd>Shift</kbd>+<kbd>Tab</kbd> | Pasar al texto siguiente, o al anterior |
| <kbd>Ctrl</kbd>+<kbd>B</kbd>, <kbd>Ctrl</kbd>+<kbd>I</kbd> | Negrita, cursiva |
| <kbd>Esc</kbd> | Dejarlo como estaba |

## Ratón

| Gesto | Acción |
| --- | --- |
| Clic | Seleccionar un control (en uno ya seleccionado: hacerlo el principal) |
| <kbd>Shift</kbd>+clic, <kbd>Ctrl</kbd>+clic | Añadir un control a la selección, o quitarlo |
| Arrastrar un control | Mover la selección; soltarla sobre un contenedor la mete dentro |
| <kbd>Alt</kbd>+arrastrar un control | Mover una copia |
| <kbd>Shift</kbd> al mover | Seguir un solo eje |
| Arrastrar un asa | Redimensionar (<kbd>Shift</kbd> mantiene las proporciones) |
| <kbd>Ctrl</kbd> al mover o redimensionar | Sin ajuste a la cuadrícula ni guías |
| Mantener <kbd>Alt</kbd> y apuntar a un control | Distancia desde la selección |
| Arrastrar en un hueco | Selección con rectángulo (<kbd>Shift</kbd> la suma) |
| Rueda en el lienzo | Mover el lienzo (<kbd>Shift</kbd>: de lado) |
| <kbd>Ctrl</kbd>+rueda en el lienzo | Zoom alrededor del puntero |
| <kbd>Espacio</kbd>+arrastrar, o arrastrar con el botón central | Mover el lienzo |
| Doble clic en un texto de un control | Escribirlo en el lienzo |
| Doble clic en un control sin texto | Abrir el código de su evento principal, o un componente diseñado en su pestaña |
| Clic derecho | Menú contextual |
| Arrastrar un número de lado (Propiedades) | Bajarlo o subirlo; doble clic para escribirlo |
| Arrastrar desde el panel Insertar | Colocar un control donde lo sueltas |
| Doble clic en un nombre del panel Capas | Renombrar el control |
| Arrastrar una fila del panel Capas | Reordenar, o mover a otro contenedor |
| Arrastrar el tirador bajo el formulario | Redimensionar el formulario |
| <kbd>Ctrl</kbd>+rueda en el editor de código | Tamaño de letra |
| <kbd>Ctrl</kbd>+clic en el editor de código | Ir a la definición |
| Dejar el ratón sobre un nombre en el editor de código | Su tipo, documentación y problemas |

## Listas, paletas y diálogos

| Teclas | Acción |
| --- | --- |
| <kbd>↑</kbd> / <kbd>↓</kbd> | Moverse por la paleta de comandos y Añadir control |
| <kbd>Enter</kbd> | Ejecutar el comando resaltado, añadir el control resaltado, enviar el campo de un diálogo |
| <kbd>Esc</kbd> | Cerrar el diálogo, la paleta o el menú |

## Árbol del proyecto

Después de hacer clic en el árbol de la [pestaña Proyecto](/pyzed/es/editor/projects/#archivos):

| Teclas | Acción |
| --- | --- |
| <kbd>↑</kbd> <kbd>↓</kbd> | Mover la selección |
| <kbd>←</kbd> <kbd>→</kbd> | Cerrar / abrir la carpeta |
| <kbd>Enter</kbd> | Abrir el archivo |
| <kbd>Ctrl</kbd>+<kbd>N</kbd> / <kbd>Alt</kbd>+<kbd>N</kbd> | Nuevo archivo / nueva carpeta |
| <kbd>F2</kbd> | Renombrar |
| <kbd>Ctrl</kbd>+<kbd>X</kbd> / <kbd>Ctrl</kbd>+<kbd>C</kbd> / <kbd>Ctrl</kbd>+<kbd>V</kbd> | Cortar / copiar / pegar |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Duplicar |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> | Deshacer / rehacer un cambio de archivos |
| <kbd>Supr</kbd> / <kbd>Ctrl</kbd>+<kbd>Supr</kbd> | Mover a la papelera / borrar para siempre |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>R</kbd> | Mostrar en el gestor de archivos |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Enter</kbd> | Abrir con la app predeterminada |
| <kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd> / <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd> | Copiar la ruta / la ruta relativa |

## Editor de código

| Teclas | Acción |
| --- | --- |
| <kbd>Ctrl</kbd>+<kbd>Espacio</kbd> | Mostrar sugerencias; sobre una tarjeta de información o con la lista abierta, mostrar toda la documentación |
| <kbd>Ctrl</kbd>+<kbd>K</kbd> <kbd>Ctrl</kbd>+<kbd>I</kbd> | Mostrar la tarjeta de información del nombre en el cursor |
| <kbd>F8</kbd> / <kbd>Mayús</kbd>+<kbd>F8</kbd> | Problema siguiente / anterior |
| <kbd>Ctrl</kbd>+<kbd>Mayús</kbd>+<kbd>I</kbd> | Formatear el código con ruff |
| <kbd>Alt</kbd>+<kbd>Mayús</kbd>+<kbd>→</kbd> / <kbd>←</kbd> | Ampliar / reducir la selección (palabra, cadena, paréntesis, línea, bloque) |
| <kbd>↑</kbd> / <kbd>↓</kbd> | Moverse por la lista de sugerencias (da la vuelta) |
| <kbd>RePág</kbd> / <kbd>AvPág</kbd> | Nueve filas en la lista, o una página en el código |
| <kbd>Enter</kbd>, <kbd>Tab</kbd> | Aceptar la sugerencia |
| <kbd>Esc</kbd> | Cerrar la lista de sugerencias |
| <kbd>F12</kbd> / <kbd>Ctrl</kbd>+<kbd>F12</kbd> | Ir a la definición / a la definición del tipo |
| <kbd>Alt</kbd>+<kbd>←</kbd> / <kbd>→</kbd> | Atrás / adelante |
| <kbd>Shift</kbd>+<kbd>F12</kbd> | Buscar todas las referencias |
| <kbd>F2</kbd> | Renombrar el símbolo |
| <kbd>Ctrl</kbd>+<kbd>.</kbd> | Arreglos rápidos y refactorizaciones |
| <kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> | Organizar imports |
| <kbd>Tab</kbd> | Sangrar con espacios |
| <kbd>Enter</kbd> | Línea nueva manteniendo la sangría (un nivel más después de `:`) |
| <kbd>Retroceso</kbd> | Dentro de la sangría, quitar un nivel |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>[</kbd> | Plegar el bloque alrededor del cursor |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>]</kbd> | Desplegarlo |
| <kbd>Ctrl</kbd>+<kbd>=</kbd> / <kbd>Ctrl</kbd>+<kbd>-</kbd> / <kbd>Ctrl</kbd>+<kbd>0</kbd> | Letra más grande, más pequeña, por defecto |
| <kbd>Ctrl</kbd>+<kbd>←</kbd> / <kbd>→</kbd> | Moverse por palabras |
| <kbd>Ctrl</kbd>+<kbd>Inicio</kbd> / <kbd>Fin</kbd> | Principio o final del código |
| <kbd>Shift</kbd>+movimiento | Seleccionar |
| <kbd>Ctrl</kbd>+<kbd>A</kbd>, <kbd>Ctrl</kbd>+<kbd>C</kbd>, <kbd>Ctrl</kbd>+<kbd>X</kbd>, <kbd>Ctrl</kbd>+<kbd>V</kbd> | Seleccionar todo, copiar, cortar, pegar |
| <kbd>Ctrl</kbd>+<kbd>F</kbd> / <kbd>Ctrl</kbd>+<kbd>H</kbd> | Buscar / buscar y reemplazar |
| <kbd>F3</kbd> / <kbd>Shift</kbd>+<kbd>F3</kbd> | Coincidencia siguiente / anterior |
| <kbd>Ctrl</kbd>+<kbd>G</kbd> | Ir a la línea |
| <kbd>Alt</kbd>+<kbd>Z</kbd> | Activar o desactivar el ajuste de líneas largas |
| <kbd>Alt</kbd>+clic | Añadir un cursor |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Añadir un cursor arriba / abajo |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Seleccionar la siguiente coincidencia como otro cursor |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>L</kbd> | Seleccionar todas las coincidencias |
| <kbd>Alt</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Subir / bajar la línea |
| <kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Duplicar la línea arriba / abajo, en cada cursor (también <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd>) |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd> | Duplicar la selección de cada cursor (la línea si no hay) |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>K</kbd> | Borrar la línea |
| <kbd>Ctrl</kbd>+<kbd>/</kbd> | Comentar o descomentar |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> | Deshacer / rehacer |
| <kbd>Ctrl</kbd>+<kbd>K</kbd> <kbd>Ctrl</kbd>+<kbd>0</kbd> / <kbd>J</kbd> | Plegar / desplegar todo |

Los atajos de otro editor (JetBrains, Sublime Text, Atom, TextMate, Emacs) y el modo Vim están en
[Atajos base](/pyzed/es/editor/keymap/#atajos-base).

La lista completa está en [el componente editor de código](/pyzed/es/components/code/#varios-cursores-y-los-atajos-de-zed).
Todas estas teclas se pueden cambiar en el [editor de keymap](/pyzed/es/editor/keymap/).
