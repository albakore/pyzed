---
title: Accesibilidad
description: "Accesibilidad en apps de escritorio con Pyzed: todos los controles con el teclado, colores legibles, el ajuste de reducir movimiento del sistema y el estado de los lectores de pantalla."
sidebar:
  order: 18
---

Las apps de Pyzed se pueden usar con el teclado y respetan la preferencia de movimiento del
sistema. Los lectores de pantalla todavía no están soportados: en
[Lectores de pantalla](#lectores-de-pantalla) se explica por qué y qué viene después.

## Moverse entre campos con Tab

<kbd>Tab</kbd> mueve el foco del teclado al siguiente campo de la ventana y
<kbd>Shift</kbd>+<kbd>Tab</kbd> al anterior, en el orden en que aparecen en `view()`. Tras el
último vuelve al primero. Los campos son los de texto y los editores (y los componentes construidos
con ellos, como `ui.input`), los desplegables, los **botones** y todos los controles de la librería.
Lo que no se puede usar (un botón desactivado, un campo sin `on_input`) se salta. Cada ventana
recorre solo sus propios campos, y un diálogo abierto también.

Los controles con muchas partes (un menú, una barra de pestañas, un calendario, un árbol, las filas
de una tabla) son **una sola parada**: <kbd>Tab</kbd> entra por la parte elegida, las flechas se
mueven dentro y el siguiente <kbd>Tab</kbd> sale.

Un `code_editor` con `tab_size` se queda con <kbd>Tab</kbd> para indentar, como un editor de código. Los
editores sin él dejan pasar la tecla, así que <kbd>Tab</kbd> sale de ellos.

`on_key` ve la tecla primero (`"tab"` o `"shift-tab"`). Si devuelve algo (un mensaje o un
`Command`), la app la ha gestionado y el foco no se mueve; devolver `None` deja que se mueva.
Desactívalo para toda una app o ventana con `tab_focus = False`:

```python
class App(pz.App):
    tab_focus = False  # Tab no hace nada salvo que on_key lo gestione

    def on_key(self, combo):
        if combo == "tab" and self.completion_open:
            return self.accept_completion()
```

Con `tab_focus = "fields"`, <kbd>Tab</kbd> solo para en los controles donde se escribe o se elige y
se salta los botones, como hace macOS por defecto. Va bien en herramientas con barras muy cargadas.

`Command.focus_next()` y `Command.focus_previous()` hacen lo mismo desde código, y
`Command.focus(id)` salta a un campo concreto (pasa `id=` al control).

## Controles con el foco del teclado

Un clic o <kbd>Tab</kbd> le dan el foco a un control, y lo mantiene después de usarlo, como un
campo de texto. Al usar las teclas aparece a su alrededor un anillo del color de foco del tema (un
clic solo no lo dibuja, como el `:focus-visible` de un navegador); un desplegable ilumina su borde.

| Control | Teclas mientras tiene el foco |
| --- | --- |
| `ui.select`, `pz.pick_list` | <kbd>↓</kbd>/<kbd>↑</kbd> (y <kbd>→</kbd>/<kbd>←</kbd>) eligen la opción siguiente o la anterior **sin abrir el menú**, <kbd>Inicio</kbd>/<kbd>Fin</kbd> la primera y la última, y las letras saltan a la opción que empieza por ellas. <kbd>Enter</kbd>, <kbd>Espacio</kbd>, <kbd>Alt</kbd>+<kbd>↓</kbd> o <kbd>F4</kbd> abren el menú; ahí <kbd>↑</kbd>/<kbd>↓</kbd> se mueven, <kbd>Enter</kbd> elige y <kbd>Esc</kbd> cierra. |
| `ui.switch` | <kbd>Espacio</kbd> o <kbd>Enter</kbd> lo cambian. |
| `ui.checkbox` | <kbd>Espacio</kbd> la marca o desmarca (una mixta queda marcada). |
| `ui.segmented`, `ui.radio_group` | Las flechas eligen la opción anterior o la siguiente, saltando las desactivadas; <kbd>Inicio</kbd>/<kbd>Fin</kbd> la primera y la última. |
| `ui.slider` | Las flechas lo mueven un `step`, con <kbd>Shift</kbd> (o <kbd>Re Pág</kbd>/<kbd>Av Pág</kbd>) diez; <kbd>Inicio</kbd>/<kbd>Fin</kbd> van a `min`/`max`. |
| `ui.number_field` | <kbd>↑</kbd>/<kbd>↓</kbd> lo cambian un paso (diez con <kbd>Shift</kbd>), <kbd>Inicio</kbd>/<kbd>Fin</kbd> van a `min`/`max`. |
| `pz.button`, `ui.button`, `ui.icon_button`, `ui.list_item`… | <kbd>Enter</kbd> o <kbd>Espacio</kbd> lo pulsan. |
| `ui.range_slider`, `ui.rating`, `ui.toggle_group` | Las flechas, como en un deslizador o un control segmentado. Cada extremo de un rango es una parada. |
| `ui.tag_input` | <kbd>Enter</kbd> o una coma añaden una etiqueta; <kbd>Retroceso</kbd> con el campo vacío quita la última. |
| `ui.menu`, barras de menús | <kbd>↑</kbd>/<kbd>↓</kbd> se mueven, las letras saltan a una opción, <kbd>Enter</kbd> la ejecuta y <kbd>Esc</kbd> cierra. En una barra de menús <kbd>←</kbd>/<kbd>→</kbd> cambian de menú. |
| `ui.tab_bar`, `ui.stepper`, `ui.pagination` | <kbd>←</kbd>/<kbd>→</kbd> se mueven y <kbd>Enter</kbd> elige. |
| `ui.tree` | Las flechas mueven, abren y cierran; las letras saltan a un nombre; <kbd>Enter</kbd> elige y un segundo lo abre. |
| `ui.table` | <kbd>Enter</kbd> en un encabezado ordena; <kbd>↑</kbd>/<kbd>↓</kbd> se mueven entre las filas y <kbd>Enter</kbd> pulsa una. |
| `ui.picker`, `ui.command_palette` | Con `on_move`, <kbd>↑</kbd>/<kbd>↓</kbd> mueven la selección mientras escribes y <kbd>Enter</kbd> la ejecuta. |
| `ui.Calendar` y selectores de fecha y hora | Las flechas mueven un día o una semana, <kbd>Re Pág</kbd>/<kbd>Av Pág</kbd> un mes y <kbd>Enter</kbd> elige. En el campo, <kbd>Alt</kbd>+<kbd>↓</kbd> lo abre. |
| `ui.ColorPicker`, `ui.IconPicker` | Las flechas mueven el marcador (diez pasos con <kbd>Shift</kbd>) o el icono y <kbd>Enter</kbd> elige. |
| `ui.DropZone` | <kbd>Enter</kbd> abre el diálogo de archivos y <kbd>Supr</kbd> quita el último. |
| Mandos, faders y secuenciadores de `ui.audio` | Las flechas cambian el valor (fino con <kbd>Shift</kbd>) o recorren los pasos y <kbd>Espacio</kbd> escribe uno. |

Las teclas que usa un control con foco no llegan al `on_key` de la app, así que <kbd>↓</kbd> en
un desplegable no desplaza también una lista ni mueve otra selección. El resto de teclas (atajos
como <kbd>Ctrl</kbd>+<kbd>S</kbd>) siguen llegando.

Tus propios controles tienen lo mismo con `pz.focusable(contenido, on_key, keys=[...])`: mientras
tiene el foco, las combinaciones de `keys` llaman a `on_key(combo)` y nadie más las ve.

```python
def estrellas(self):
    t = self.theme
    fila = pz.row([pz.icon("star", color=t.warning if i < self.puntos else t.text_muted)
                   for i in range(5)], spacing=2)

    def puntuar(combo):
        self.puntos = max(0, min(5, self.puntos + (1 if combo == "right" else -1)))

    return pz.focusable(fila, puntuar, keys=["left", "right"], id="puntos",
                        ring_color=self.theme.border_focused)
```

### Grupos, diálogos y lo que debe verse

- `pz.focus_group(contenido, axis="horizontal", current=2)` convierte los botones de `contenido` en
  una sola parada de <kbd>Tab</kbd> que se recorre con las flechas, como una barra de herramientas.
- `ui.dialog_layer`, `ui.layer` y `pz.popup(..., modal=True)` llevan el foco a lo que se abre, lo
  mantienen ahí y lo devuelven al cerrarse. `pz.autofocus(campo)` elige el campo por el que empieza.
- `pz.scroll_into_view(fila, when=elegida)` se desplaza lo justo para mostrar la fila elegida, y
  `reveal=` hace lo mismo en `ui.virtual_list` y `pz.virtual_column`.

```python
def view(self):
    dialogo = ui.modal(pz.autofocus(ui.input(self.nombre, self.renombrar)), title="Renombrar",
                       on_close=self.cerrar) if self.renombrando else None
    return ui.dialog_layer(self.pagina(), dialogo, on_dismiss=self.cerrar)
```

Pasa siempre la capa, con `None` mientras no haya nada abierto: así la página conserva su
desplazamiento y lo que se está escribiendo cuando el diálogo aparece y se va.

## Colores que se leen

Los componentes eligen el color de su texto según lo que tiene debajo: en todos los temas el texto
de botones, etiquetas y avisos ronda el contraste 4,5:1 de WCAG. Haz lo mismo con los tuyos:

```python
from pyzed.theme import contrast, legible

legible(theme.warning, theme.surface)       # el mismo tono, solo tan oscuro o claro como hace falta
legible(theme.accent, theme.surface, 3.0)   # 3:1 basta para iconos y textos grandes
```

## Reducir movimiento

Cuando el sistema pide a las apps reducir el movimiento, Pyzed apaga sus animaciones: cada
`animate()`, `transition()`, `presence()`, transición de ventana y scroll animado muestra al
instante su estado final. El ajuste se lee al arrancar la app:

| Sistema | Ajuste |
| --- | --- |
| macOS | Ajustes del Sistema → Accesibilidad → Pantalla → Reducir movimiento |
| Windows | Configuración → Accesibilidad → Efectos visuales → Efectos de animación (desactivado) |
| Linux (GNOME) | Configuración → Accesibilidad → Reducir animación (`enable-animations`) |
| Linux (KDE) | Preferencias del sistema → Velocidad de animación en *Instantánea* |

`pz.system_reduced_motion()` devuelve lo que dice el sistema (`None` si no lo sabe). Tu app
puede decidir igualmente:

```python
pz.set_reduced_motion(True)   # siempre apagado, p. ej. desde los ajustes de tu app
pz.set_reduced_motion(False)  # siempre encendido
pz.set_reduced_motion(None)   # volver a seguir al sistema (por defecto)
```

La variable de entorno `PYZED_REDUCED_MOTION` (`1` o `0`) se impone a ambos. Las capturas
muestran siempre el estado de reposo. Ver
[Animación](/pyzed/es/animation/motion-and-tests/).

## Lectores de pantalla

Pyzed dibuja su interfaz con Iced, que pinta cada widget en la GPU en vez de usar los
controles nativos del sistema. Los lectores de pantalla (VoiceOver, Narrador, NVDA, Orca)
necesitan un *árbol de accesibilidad* que describa esos widgets, e Iced 0.14 no lo genera.
La forma habitual de darlo en Rust es [AccessKit](https://accesskit.dev/), y evaluamos
añadirlo a Pyzed para la 1.1:

- **Iced 0.14 no soporta AccessKit.** Ni `iced` ni `iced_winit` dependen de él, y winit 0.30
  deja la accesibilidad a adaptadores como `accesskit_winit`.
- **La ventana es de Iced.** `accesskit_winit` debe crearse antes de mostrar la ventana y
  recibir todos sus eventos; el bucle de eventos de Iced no da sitio para ninguna de las dos
  cosas. Los adaptadores de cada plataforma (`accesskit_windows` y `accesskit_macos`
  subclasifican la ventana nativa, `accesskit_unix` habla con AT-SPI) se podrían enganchar
  desde el handle de la ventana, pero son tres integraciones distintas, cada una probada con
  un lector de pantalla real.
- **Los widgets no se describen a sí mismos.** Las operaciones de widgets de Iced informan de
  texto, campos de texto, scrollables y foco, pero no de roles (botón, casilla, slider),
  estados ni acciones ("pulsar"), así que Pyzed tendría que construir el árbol desde sus
  propias descripciones de widgets y sincronizarlo con el layout en cada frame.

Eso es un proyecto en sí mismo, no algo para publicar a medias en una versión menor. La
accesibilidad está en la hoja de ruta de Iced y algunos forks de Iced ya incluyen AccessKit,
así que el plan es:

1. Seguir a Iced y adoptar su soporte de accesibilidad cuando llegue; los widgets de Pyzed
   corresponden uno a uno con los de Iced, así que lo ganarían con poco trabajo extra.
2. Mientras tanto, mantener completo el uso con teclado y las etiquetas en el texto de la
   interfaz, no solo en iconos.

Si el soporte de lectores de pantalla es importante para tu app, dilo en los
[issues](https://github.com/albakore/pyzed/issues): ayuda a decidir prioridades.
