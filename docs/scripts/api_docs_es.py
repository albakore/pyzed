"""Descripciones en español de la API pública. Las usa gen_api.py.

Cada entrada: ``"pyzed.nombre": {"desc": ..., "params": {...}, "example": ..., "extra": ...}``.
Los parámetros que no aparecen en ``params`` se buscan en ``COMMON``.
"""

COMMON = {
    "content": "Contenido: un `Widget`, un texto o un número (se convierte en texto).",
    "children": "Lista de hijos. Se aplanan listas anidadas y se ignoran `None` y `False`, así que puedes escribir `cond and widget`.",
    "width": 'Ancho: píxeles, `"fill"`, `"shrink"` o `"fill:N"` (proporción).',
    "height": 'Alto: píxeles, `"fill"`, `"shrink"` o `"fill:N"` (proporción).',
    "max_width": "Ancho máximo en píxeles.",
    "max_height": "Alto máximo en píxeles.",
    "padding": "Relleno interior: `8`, `(vertical, horizontal)` o `(arriba, derecha, abajo, izquierda)`.",
    "spacing": "Separación entre hijos, en píxeles.",
    "align": 'Alineación de los hijos en el eje cruzado: `"start"`, `"center"` o `"end"`.',
    "align_x": 'Alineación horizontal: `"start"`/`"left"`, `"center"`, `"end"`/`"right"`.',
    "align_y": 'Alineación vertical: `"start"`/`"top"`, `"center"`, `"end"`/`"bottom"`.',
    "clip": "Recorta el contenido que se sale de los límites.",
    "bg": 'Color de fondo (`"#rrggbb[aa]"`, `(r, g, b[, a])` o `"transparent"`).',
    "color": "Color del texto o del icono.",
    "border_color": "Color del borde.",
    "border_width": "Grosor del borde en píxeles.",
    "radius": "Radio de las esquinas: un número o `(sup_izq, sup_der, inf_der, inf_izq)`.",
    "shadow": "Sombra: `(color, (dx, dy), desenfoque)`.",
    "hover_bg": "Fondo al pasar el ratón.",
    "hover_color": "Color del texto al pasar el ratón.",
    "hover_border_color": "Color del borde al pasar el ratón.",
    "pressed_bg": "Fondo mientras se pulsa.",
    "disabled_color": "Color del texto cuando está deshabilitado.",
    "on_press": "Mensaje o callable que se envía al pulsar. `None` deshabilita el control.",
    "theme": "Tema a usar en lugar del actual (`pyzed.theme.current()`).",
    "id": "Identificador estable para enfocarlo o desplazarlo con un `Command`.",
    "icon": "Nombre de un icono de Lucide (`pyzed icons` los lista).",
    "icon_color": "Color del icono: un token del tema o un color hex.",
    "keys": 'Atajo que se muestra al final, escrito como texto: `"ctrl-s"`, `"cmd-k cmd-s"`.',
    "selected": "Lo marca como seleccionado.",
    "disabled": "Lo deshabilita (ignora los clics).",
    "size": "Tamaño.",
    "label": "Texto de la etiqueta.",
    "title": "Título.",
    "on_dismiss": "Mensaje o callable que se envía al cerrar.",
    "actions": "Widgets extra (normalmente botones) que se muestran como acciones.",
    "start": "Widgets al inicio (izquierda).",
    "end": "Widgets al final (derecha).",
    "accent": "Color de acento (parte activa).",
    "knob_color": "Color del tirador.",
    "check_color": "Color de la marca.",
    "text_size": "Tamaño del texto de la etiqueta.",
    "on_toggle": "Callable que recibe el nuevo `bool` (o mensaje que se envía).",
    "on_change": "Callable que recibe el nuevo valor.",
    "on_select": "Callable que recibe el elemento elegido.",
    "on_input": "Callable que recibe el texto nuevo en cada pulsación.",
    "on_submit": "Mensaje o callable que se envía al pulsar Enter.",
    "placeholder": "Texto de ayuda cuando está vacío.",
    "on_close": "Mensaje o callable que se envía al pulsar la X.",
    "checked": "Estado actual.",
    "value": "Valor actual.",
    "variant": "Variante visual.",
    "tint": 'Color semántico: `"accent"`, `"error"`, `"warning"`, `"success"`, `"info"` o un token.',
    "app": "Una instancia de `App` (o la clase, que se instancia sin argumentos).",
    "path": "Ruta del archivo.",
    "mono": "Usa la fuente monoespaciada (IBM Plex Mono).",
    "indent": "Sangría a la izquierda, en píxeles.",
    "item_height": "Alto de cada fila.",
    "message": "Cualquier valor de Python, o un callable.",
}

_SIZES = '`"xs"`, `"sm"`, `"md"` o `"lg"`.'

PAGES = [
    # ------------------------------------------------------------------ App
    {
        "slug": "app",
        "title": "App y ejecución",
        "description": "Referencia de la API de pyzed.App: la clase de aplicación, run, screenshot, post, load_font y las opciones de ventana de una app de escritorio.",
        "order": 1,
        "intro": """
            Todo lo que necesitas para arrancar una aplicación. Ver también la guía de
            [arquitectura](/pyzed/es/guides/architecture/).
        """,
        "sections": [
            ("Aplicación", {
                "pyzed.App": {
                    "desc": """
Clase base de las aplicaciones (arquitectura Elm, como Iced). Sobrescribe `view()` y, si usas
mensajes, `update(message)`. El estado vive en atributos de la instancia.

| Atributo de clase | Por defecto | Descripción |
| --- | --- | --- |
| `title` | `"Pyzed"` | Título de la ventana. Puede ser un callable (o propiedad) que devuelva el texto. |
| `size` | `(1280, 800)` | Tamaño inicial de la ventana. |
| `min_size` | `None` | Tamaño mínimo. |
| `resizable` | `True` | Si se puede redimensionar. |
| `decorations` | `True` | Muestra el marco y los botones del sistema. |
| `scale` | `1.0` | Factor de escala de toda la interfaz. |
| `font_size` | `14` | Tamaño de texto por defecto. |
| `theme` | `themes.PYZED_DARK` | Tema actual. Cámbialo en cualquier momento. |

| Método | Descripción |
| --- | --- |
| `view()` | Devuelve el árbol de widgets. Se llama después de cada mensaje. |
| `update(message)` | Recibe los mensajes. Puede devolver un `Command`, una lista de ellos u otro mensaje. |
| `on_start()` | Opcional. Se ejecuta una vez al arrancar; puede devolver un `Command`. |
| `on_key(combo)` | Opcional. Recibe cada tecla como `"ctrl-shift-p"`, `"escape"`, `"up"`… Devuelve `pz.UNCHANGED` para las teclas que no cambian nada. |
| `on_key_up(key)` | Opcional. Recibe las teclas al soltarlas, por nombre (`"left"`, `"space"`). |
| `run()` | Abre la ventana y bloquea hasta que se cierra. |
| `screenshot(path, *, size=None, scale=2.0, wait=0.1)` | Renderiza el estado actual a un PNG sin ventana. |

Si `view()` lanza una excepción, la ventana muestra el traceback en lugar de cerrarse.
""",
                    "no_signature": True,
                },
                "pyzed.run": {
                    "desc": "Ejecuta una app: abre la ventana y bloquea hasta que se cierra. Acepta la clase o una instancia.",
                },
                "pyzed.screenshot": {
                    "desc": "Renderiza `app` fuera de pantalla (sin ventana ni GPU) y guarda un PNG. Útil para tests y documentación.",
                    "params": {
                        "path": "Ruta del PNG de salida.",
                        "size": "Tamaño lógico `(ancho, alto)`. Por defecto, `app.size`.",
                        "scale": "Factor de escala del PNG (2.0 = retina).",
                        "wait": "Segundos que se esperan antes de capturar (para tareas de `on_start`).",
                    },
                    "example": """
                        pz.screenshot(MiApp, "docs/ui.png", size=(800, 600))
                    """,
                },
                "pyzed.post": {
                    "desc": "Envía un mensaje a la app en ejecución desde **cualquier hilo**. Lanza `RuntimeError` si no hay ninguna app corriendo.",
                    "example": """
                        def worker():
                            for i in range(100):
                                time.sleep(0.05)
                                pz.post(("progress", i / 100))

                        threading.Thread(target=worker, daemon=True).start()
                    """,
                },
                "pyzed.UNCHANGED": {
                    "desc": "Devuélvelo desde un callback que no cambió nada en pantalla (un movimiento del puntero que solo guardas, un cambio de foco, una tecla que no es un atajo): la ventana no se reconstruye. Cualquier otro valor redibuja como siempre. Ver la [guía de rendimiento](/pyzed/es/guides/performance/).",
                    "example": """
                        def pointer_moved(self, x, y):
                            self.pointer = (x, y)
                            return pz.UNCHANGED  # no cambió nada visible: no se reconstruye
                    """,
                },
                "pyzed.load_font": {
                    "desc": 'Carga una fuente extra (ruta a un `.ttf`/`.otf` o sus bytes) para usarla por su nombre de familia: `text("hola", font="JetBrains Mono")`.',
                    "params": {"source": "Ruta del archivo de fuente o `bytes`."},
                },
            }),
        ],
    },
    # ------------------------------------------------------------- Command
    {
        "slug": "command",
        "title": "Command",
        "description": "Referencia de la API de los comandos de Pyzed: los efectos que devuelven update y los callbacks, como enfocar campos, cerrar y tareas en segundo plano.",
        "order": 2,
        "intro": """
            Un `Command` es un efecto que el runtime ejecuta por ti. Devuélvelo desde `update`,
            `on_start`, `on_key` o cualquier callback. También puedes devolver una lista o una
            tupla de comandos. Ver la guía de [comandos y tareas](/pyzed/es/guides/commands/).

            ```python
            from pyzed import Command

            def on_key(self, combo):
                if combo == "ctrl-p":
                    self.finder_open = True
                    return Command.focus("finder")
            ```
        """,
        "sections": [
            ("Métodos estáticos", {
                "pyzed.Command": {
                    "desc": "La clase de los comandos. No se instancia directamente: usa sus métodos estáticos.",
                    "no_signature": True,
                },
                "pyzed.Command.exit": {"desc": "Cierra la aplicación."},
                "pyzed.Command.focus": {
                    "desc": "Enfoca el `text_input` (o editor) con ese `id`.",
                    "params": {"id": "El `id` que pasaste al widget."},
                },
                "pyzed.Command.focus_next": {
                    "desc": "Mueve el foco del teclado al siguiente campo de la ventana, volviendo al primero tras el último (lo que hace Tab).",
                },
                "pyzed.Command.focus_previous": {
                    "desc": "Mueve el foco del teclado al campo anterior de la ventana (lo que hace Shift+Tab).",
                },
                "pyzed.Command.focus_direction": {
                    "desc": "Mueve el foco del teclado al campo más cercano en esa dirección de la pantalla (mandos de TV, ruedas giratorias). `App.arrow_focus` lo hace con las flechas. Ver [Dispositivos](/pyzed/es/guides/devices/#foco-con-las-flechas).",
                    "params": {"direction": '`"up"`, `"down"`, `"left"` o `"right"`.'},
                },
                "pyzed.Command.select_all": {
                    "desc": "Da el foco al `text_input` con ese `id` y selecciona todo su texto (lo que se escriba lo reemplaza).",
                    "params": {"id": "El `id` del campo."},
                },
                "pyzed.Command.set_editor_text": {
                    "desc": "Reemplaza el contenido del `code_editor` con ese `id`. Los editores no son controlados: `text` solo es el valor inicial.",
                    "params": {"id": "El `id` del editor.", "text": "El texto nuevo."},
                },
                "pyzed.Command.set_editor_cursor": {
                    "desc": "Mueve el cursor del editor (línea y columna empiezan en 1). Funciona aunque el editor aún no se haya dibujado.",
                    "params": {"id": "El `id` del editor.", "line": "Línea (desde 1).", "column": "Columna (desde 1)."},
                },
                "pyzed.Command.fold_all": {
                    "desc": "Pliega todos los bloques del editor (`fold=False` los despliega). Funciona aunque el editor aún no se haya dibujado.",
                    "params": {"id": "El `id` del editor.", "fold": "`True` para plegar, `False` para desplegar."},
                },
                "pyzed.Command.fold_line": {
                    "desc": "Pliega (o despliega) el bloque que empieza en `line`, según la sangría. Funciona aunque el editor aún no se haya dibujado.",
                    "params": {"id": "El `id` del editor.", "line": "Línea (desde 1) donde empieza el bloque.",
                               "fold": "`True` para plegar, `False` para desplegar."},
                },
                "pyzed.Command.editor_action": {
                    "desc": "Ejecuta una acción del editor con ese `id`, como si se pulsara su atajo: el nombre de la acción de Zed en snake case (`\"undo\"`, `\"select_next\"`, `\"move_line_up\"`, `\"toggle_comments\"`…). Lanza `ValueError` si el nombre no existe.",
                    "params": {"id": "El `id` del editor.", "name": "El nombre de la acción (`Command.editor_actions()` las lista; también vale `\"editor::SelectNext\"`)."},
                },
                "pyzed.Command.editor_actions": {
                    "desc": "Los nombres que acepta `Command.editor_action`.",
                },
                "pyzed.Command.select_editor_ranges": {
                    "desc": "Selecciona rangos del editor, un cursor por rango; el primero es el cursor principal. Despliega lo que los oculta y funciona aunque el editor aún no se haya dibujado.",
                    "params": {"id": "El `id` del editor.", "ranges": "`[(línea, columna, línea_final, columna_final)]`, desde 1, con el final excluido (un rango vacío es un cursor sin selección)."},
                },
                "pyzed.Command.replace_editor_ranges": {
                    "desc": "Reemplaza rangos del editor por textos en un solo paso de deshacer y llama al `on_change` del editor (buscar y reemplazar).",
                    "params": {"id": "El `id` del editor.", "edits": "`[((línea, columna, línea_final, columna_final), texto)]`, desde 1, con el final excluido."},
                },
                "pyzed.Command.scroll_to_end": {
                    "desc": "Desplaza el `scrollable` con ese `id` hasta el final.",
                    "params": {"id": "El `id` del scrollable."},
                },
                "pyzed.Command.batch": {
                    "desc": "Ejecuta varios comandos.",
                    "params": {"commands": "Lista de `Command`."},
                },
                "pyzed.Command.message": {
                    "desc": "Vuelve a enviar `message` a `update` en el siguiente ciclo.",
                },
                "pyzed.Command.perform": {
                    "desc": "Ejecuta `function()` en un hilo en segundo plano y entrega el resultado a `then(resultado)` en el hilo de la interfaz. Sin `then`, el resultado se envía a `update`. Si `function` lanza, se imprime el error.",
                    "params": {
                        "function": "Función sin argumentos que hace el trabajo lento.",
                        "then": "Callable que recibe el resultado (o `None` para enviarlo a `update`).",
                    },
                    "example": """
                        def cargar(self):
                            self.cargando = True
                            return Command.perform(lambda: requests.get(URL).json(), self.recibido)

                        def recibido(self, datos):
                            self.cargando, self.datos = False, datos
                    """,
                },
            }),
        ],
    },
    # ------------------------------------------------------------- Widgets
    {
        "slug": "widgets",
        "title": "Widgets base",
        "description": "Referencia de la API de los widgets nativos de Pyzed: layout, texto, controles, el editor de código, SVG e iconos, renderizados en Rust por Iced.",
        "order": 3,
        "intro": """
            Los widgets base están implementados en Rust y se importan desde `pyzed`. Son los
            ladrillos con los que están hechos los [componentes](/pyzed/es/components/overview/).
            Ver la guía de [layout](/pyzed/es/guides/layout/) para los tamaños, el relleno y los colores.
        """,
        "sections": [
            ("Widget", {
                "pyzed.Widget": {
                    "desc": "Un nodo inmutable del árbol de la interfaz, implementado en Rust. Lo devuelven todas las funciones de widgets y componentes. Donde se espera un hijo también puedes pasar un texto o un número (se convierte en `text`) o `None` (se ignora).\n\nTodo widget tiene `widget.on(...)` (ver [Eventos](/pyzed/es/guides/events/)) y `widget.style(*estilos, **props)`, que le da estilo como CSS: fondo, bordes, radio, sombra, padding, margen, tamaño y la tipografía de todos los textos de dentro. `widget.style_props()` devuelve lo que se fijó. `widget.classes(*nombres, id=None)` aplica las reglas de `pz.stylesheet` que coinciden, como `class` e `id` en HTML. Ver [Estilos](/pyzed/es/theming/styles/).\n\n`widget.animate(*animaciones, **opciones)` reproduce presets o animaciones por keyframes (al aparecer, en hover, al pulsar, con foco, al hacer clic o mientras `active`) y `widget.transition(**props)` anima los cambios de propiedades como una transición CSS. Ver [Animación](/pyzed/es/animation/).",
                    "no_signature": True,
                },
            }),
            ("Layout", {
                "pyzed.column": {
                    "desc": "Apila los hijos en vertical.",
                    "example": 'pz.column([pz.text("Uno"), pz.text("Dos")], spacing=8, padding=16)',
                },
                "pyzed.row": {
                    "desc": "Coloca los hijos en horizontal.",
                    "example": 'pz.row([ui.label("Nombre"), pz.hspace(), ui.button("OK", "ok")], align="center")',
                },
                "pyzed.container": {
                    "desc": "Envuelve un hijo para darle tamaño, alineación, fondo, borde, radio y sombra.",
                    "params": {
                        "content": "El hijo (o `None` para una caja vacía, útil como rectángulo de color).",
                        "center": "Centra el contenido en ambos ejes y ocupa todo el espacio.",
                    },
                },
                "pyzed.center": {
                    "desc": "Centra `content` en todo el espacio disponible. Equivale a `container(content, center=True)`.",
                    "params": {"kwargs": "Cualquier parámetro de `container`."},
                },
                "pyzed.scrollable": {
                    "desc": "Hace desplazable su contenido.",
                    "params": {
                        "direction": '`"vertical"`, `"horizontal"` o `"both"`.',
                        "anchor_bottom": "Mantiene el scroll pegado al final (logs, terminales, chats).",
                        "rail": "Color del carril de la barra.",
                        "scroller": "Color del tirador.",
                        "scroller_hover": "Color del tirador al pasar el ratón.",
                        "scrollbar_width": "Ancho de la barra.",
                        "scroller_width": "Ancho del tirador (por defecto, el de la barra).",
                        "margin": "Margen entre la barra y el contenido.",
                        "flip_wheel": "Deja que la rueda del ratón la desplace de lado (una tira de pestañas, una barra) cuando solo se mueve así.",
                    },
                },
                "pyzed.stack": {
                    "desc": "Superpone los hijos, el último encima. Base de capas, modales y notificaciones.",
                },
                "pyzed.space": {
                    "desc": "Espacio vacío de un tamaño dado.",
                },
                "pyzed.hspace": {
                    "desc": 'Hueco horizontal flexible: empuja a los hermanos de una fila hacia los extremos.',
                },
                "pyzed.vspace": {
                    "desc": "Hueco vertical flexible: empuja a los hermanos de una columna hacia los extremos.",
                },
                "pyzed.rule": {
                    "desc": "Una línea divisoria horizontal (o vertical).",
                    "params": {"vertical": "Línea vertical en lugar de horizontal.", "thickness": "Grosor en píxeles."},
                    "extra": 'Una regla horizontal ocupa todo el ancho. Dentro de una columna que debe encoger, pon `width="shrink"` en la columna.',
                },
            }),
            ("Texto e iconos", {
                "pyzed.text": {
                    "desc": "Un texto.",
                    "params": {
                        "size": "Tamaño de la fuente.",
                        "font": '`"sans"` (IBM Plex Sans), `"mono"`, `"icons"`, `"serif"` o el nombre de una familia cargada con `load_font`.',
                        "weight": '`"thin"`, `"light"`, `"normal"`, `"medium"`, `"semibold"`, `"bold"`, `"black"` o un número (100–900).',
                        "italic": "Cursiva.",
                        "line_height": "Alto de línea relativo al tamaño (1.0, 1.5…).",
                        "wrap": "Ajuste de línea. Con `False` el texto no se parte.",
                        "ellipsis": "`True` deja el texto en una línea y lo termina en `…` donde no cabe. En una fila cede el sitio a los demás hijos, así los iconos y botones que van detrás conservan su tamaño.",
                        "selectable": "`True` deja seleccionar el texto con el ratón (arrastrar, doble clic en una palabra, triple clic en un bloque) y copiarlo con Ctrl+C. Una cadena nombra un grupo de selección: los textos y el Markdown de un mismo grupo forman una sola selección, en el orden en que se dibujan (las líneas de un log, los mensajes de un chat).",
                        "selection_color": "Color detrás del texto seleccionado.",
                    },
                },
                "pyzed.icon": {
                    "desc": "Un icono de [Lucide](https://lucide.dev). `color` por defecto es el color del texto que lo rodea.",
                    "params": {"name": "Nombre del icono (`pyzed icons` los lista).", "size": "Tamaño en píxeles.", "color": "Color."},
                    "example": 'pz.icon("folder", size=16, color="#74ade8")',
                },
                "pyzed.svg": {
                    "desc": "Una imagen SVG.",
                    "params": {
                        "source": "Ruta a un `.svg`, el código SVG como texto (empieza por `<`) o `bytes`.",
                        "color": "Si se indica, tiñe todo el SVG de ese color (útil para iconos monocromos).",
                    },
                },
            }),
            ("Interacción", {
                "pyzed.button": {
                    "desc": "Un botón sin estilo predefinido. Para el botón con tema usa `ui.button`. Un clic o Tab le da el foco del teclado; entonces Enter y Espacio lo pulsan.",
                    "params": {"content": "Contenido del botón.",
                               "id": "Le da nombre: `Command.focus(id)` le da el foco.",
                               "focusable": "`False` lo saca del orden de Tab (una x pequeña dentro de algo que ya atiende las teclas).",
                               "focus_color": "Color del borde mientras tiene el foco del teclado.",
                               "focus_bg": "Fondo mientras tiene el foco del teclado (opciones de menú, filas)."},
                },
                "pyzed.text_input": {
                    "desc": "Un campo de texto controlado: muestra `value` y te avisa de los cambios con `on_input`. Para el campo con tema usa `ui.input`.",
                    "params": {
                        "value": "Texto actual.",
                        "size": "Tamaño de la fuente.",
                        "font": "Familia de la fuente.",
                        "secure": "Oculta el texto (contraseñas).",
                        "icon": "Carácter del icono (usa `pyzed.icons.glyph(nombre)`).",
                        "icon_size": "Tamaño del icono.",
                        "focus_border_color": "Color del borde con el foco.",
                        "placeholder_color": "Color del placeholder.",
                        "selection_color": "Color de la selección.",
                        "icon_color": "Color del icono.",
                        "draft": "Conserva lo escrito tal cual mientras cambia el valor que representa (un número, una fecha): «2.» no se convierte en «2». El texto vuelve a `value` con Enter, al salir del campo o cuando `value` cambia por su cuenta.",
                    },
                },
                "pyzed.mouse_area": {
                    "desc": "Detecta eventos del ratón sobre su contenido.",
                    "params": {
                        "on_press": "Clic izquierdo (al pulsar).",
                        "on_release": "Al soltar el botón izquierdo.",
                        "on_right_press": "Clic derecho (menús contextuales).",
                        "on_double_click": "Doble clic.",
                        "on_enter": "El ratón entra.",
                        "on_exit": "El ratón sale.",
                        "cursor": '`"pointer"`, `"text"`, `"grab"`, `"grabbing"`, `"crosshair"`, `"not-allowed"`, `"resize-horizontal"`, `"resize-vertical"`, `"resize-diagonal-down"`, `"resize-diagonal-up"`, `"move"` o `"default"`.',
                    },
                },
                "pyzed.hover": {
                    "desc": "Muestra `top` encima de `base` solo mientras el ratón está encima (por ejemplo, el botón de cerrar de una pestaña).",
                    "params": {"base": "Widget de abajo.", "top": "Widget que aparece al pasar el ratón."},
                },
                "pyzed.opaque": {
                    "desc": "Hace que un widget bloquee el ratón para lo que está debajo en un `stack`.",
                },
                "pyzed.popup": {
                    "desc": "Muestra `content` encima de todo junto a `base`, como el menú de un desplegable: no lo recortan los paneles donde está `base`, se pasa al otro lado cuando no cabe y se queda dentro de la ventana. Un clic fuera (y fuera de `base`) o Escape llama a `on_dismiss`. Con `content=None` solo se muestra `base`. Los selectores de fecha abren su calendario con él.",
                    "params": {
                        "base": "El widget al que pertenece (un campo, un botón).",
                        "content": "Lo que se abre (un panel, un menú), o `None` mientras está cerrado.",
                        "on_dismiss": "Mensaje o función que se envía con un clic fuera o Escape.",
                        "side": '`"bottom"`, `"top"`, `"right"` o `"left"` de `base`.',
                        "align": '`"start"`, `"center"` o `"end"`: cómo se alinea con `base`.',
                        "gap": "Espacio entre `base` y el contenido.",
                        "at": "Punto `(x, y)` dentro de `base` donde abrirse, como el de un clic derecho, en vez de a su lado.",
                        "modal": "El foco entra al abrirse, Tab se queda dentro y al cerrarse vuelve a donde estaba (menús, calendarios). Sin él, el foco no se mueve, como con las sugerencias bajo un campo.",
                        "keys": "Mensajes para los atajos que su contenido no usa: `{\"left\": anterior, \"right\": siguiente}` recorre una barra de menús.",
                    },
                    "example": 'pz.popup(field, panel if self.open else None, on_dismiss=self.close)',
                },
                "pyzed.tooltip": {
                    "desc": "Muestra `tip` junto a `content` al pasar el ratón. `ui.tooltip` añade el estilo del tema.",
                    "params": {
                        "tip": "Contenido del tooltip.",
                        "position": '`"top"`, `"bottom"`, `"left"`, `"right"` o `"cursor"`.',
                        "gap": "Distancia al contenido.",
                        "delay": "Segundos que el puntero debe estar quieto antes de mostrarse; con uno abierto, los siguientes salen al momento.",
                    },
                },
            }),
            ("Controles", {
                "pyzed.checkbox": {"desc": "Una casilla de verificación.", "params": {"size": "Tamaño de la casilla."}},
                "pyzed.toggler": {"desc": "Un interruptor encendido/apagado.", "params": {"size": "Alto del interruptor."}},
                "pyzed.slider": {
                    "desc": "Un deslizador entre `min` y `max`.",
                    "params": {"min": "Mínimo.", "max": "Máximo.", "step": "Paso."},
                },
                "pyzed.progress_bar": {
                    "desc": "Una barra de progreso.",
                    "params": {"min": "Mínimo.", "max": "Máximo.", "radius": "Radio de las esquinas.",
                               "value": "Cuánto está llena. `None` es para trabajos sin final conocido: un segmento cruza la barra solo."},
                },
            }),
            ("Editor de código", {
                "pyzed.code_editor": {
                    "desc": """
Un editor de código con resaltado de sintaxis, números de línea y marcadores de git, basado en
`text_editor` de Iced. Es **no controlado**: `text` solo es el valor inicial para ese `id`; el
texto, el cursor y el historial viven en Rust. Usa `Command.set_editor_text` para reemplazarlo.
Para el editor con tema usa [`ui.editor`](/pyzed/es/components/code/).
""",
                    "params": {
                        "id": "Identifica el buffer. Reutilízalo para conservar el estado entre renders.",
                        "text": "Texto inicial.",
                        "language": 'Extensión o nombre del lenguaje (`"py"`, `"rs"`, `"json"`…).',
                        "size": "Tamaño de la fuente.",
                        "line_height": "Alto de línea en píxeles.",
                        "font": "Familia (por defecto, monoespaciada).",
                        "syntax": "Mapa de scopes TextMate a colores (lo da `Theme.syntax_scopes()`).",
                        "selection_color": "Color de la selección.",
                        "placeholder_color": "Color del placeholder.",
                        "gutter": "Muestra los números de línea.",
                        "gutter_color": "Color de los números de línea.",
                        "gutter_active_color": "Color del número de la línea del cursor.",
                        "gutter_width": "Ancho del margen (automático por defecto).",
                        "markers": "`{línea: color}` para las marcas de git del margen (líneas desde 1).",
                        "wrap": "Ajuste de línea.",
                        "on_change": "Callable que recibe el texto completo tras cada edición.",
                        "on_cursor": "Callable que recibe `(línea, columna)`, desde 1.",
                        "annotations": '`{línea: "texto"}` o `{línea: ("texto", color)}`: texto virtual al final de la línea (code lens, diagnósticos).',
                        "whitespace": "Dibuja los espacios como `·` y los tabuladores como `→` en este color.",
                        "tab_size": "Tab inserta espacios hasta el siguiente múltiplo; Enter mantiene la sangría; Backspace quita un nivel.",
                        "hard_tabs": "Con `tab_size`: Tab, Enter y sangrar (Ctrl+]) usan tabulaciones en vez de espacios.",
                        "backspace_unindent": "Con `tab_size`: Backspace en los espacios iniciales quita un nivel entero (`False`: un espacio).",
                        "repeat_delay": "Milisegundos que esperan Backspace y Suprimir, mantenidos, antes de repetirse (`None`: los del sistema).",
                        "repeat_rate": "Borrados por segundo como máximo mientras se mantiene Backspace o Suprimir (`None`: el ritmo del sistema).",
                        "capture_keys": 'Teclas que el editor deja al `on_key` de la app (`"up"`, `"enter"`…), por ejemplo con una lista de autocompletado abierta.',
                        "auto_close": "Al escribir un paréntesis, corchete, llave o comilla también inserta el de cierre.",
                        "folding": "Flechas de plegado en el margen y Ctrl+Shift+[ / ].",
                        "minimap": "Ancho del minimapa en píxeles (`None`: sin minimapa).",
                        "minimap_thumb": "Color del resaltado del área visible en el minimapa.",
                        "cursor_shape": '`"bar"`, `"block"`, `"underline"` o `"hollow"`.',
                        "cursor_width": "Ancho del cursor de barra.",
                        "cursor_blink": "Si el cursor parpadea.",
                        "cursor_color": "Color del cursor.",
                        "on_zoom": "Callable que recibe `1`, `-1` o `0` con Ctrl+= / Ctrl+- / Ctrl+0 y Ctrl+rueda.",
                        "on_action": "Callable que recibe el nombre de cada acción del editor que se ejecuta (`\"undo\"`, `\"select_next\"`…).",
                        "on_paste": "Se llama después de que Ctrl+V (Cmd+V, Mayús+Insert) pegue el texto del portapapeles, si lo tiene: un chat lee una imagen del portapapeles con `Command.paste_image`.",
                        "highlights": "Rangos pintados detrás del texto (resultados de búsqueda): `[(línea, columna, línea_final, columna_final)]`, desde 1, con el final excluido.",
                        "highlight_color": "Color de `highlights`.",
                        "match_brackets": "Remarca el corchete pareja del que está junto al cursor.",
                        "selection_highlight": "Resalta las demás apariciones del texto seleccionado.",
                        "keymap": 'Diccionario `{atajo: acción}` al estilo de Zed; `None` como acción quita una tecla por defecto (`pyzed.ui.editor.keymap_for` crea uno a partir de cambios por acción).',
                        "scrollbar": '`False` oculta las barras de desplazamiento.',
                        "readonly": '`True` deja seleccionar y copiar el texto, pero no cambiarlo (un log, un traceback).',
                        "on_hover": "Función que recibe `{line, column, start, end, x, y, height}` (la palabra bajo el ratón, desde 1, y su lugar en el editor) cuando el ratón se detiene sobre ella, y `None` cuando se va (tarjetas de información).",
                        "hover_delay": "Milisegundos que el ratón debe quedarse sobre una palabra antes de llamar a `on_hover`.",
                        "sticky_scroll": "Cuántas líneas de los bloques que rodean al código visible (`class`, `def`, `if`…) quedan fijas arriba al desplazarse (`0`: ninguna).",
                        "indent_guides": "Colores de las guías de sangría, uno por profundidad (se repiten); sin colores no hay guías.",
                        "indent_guides_active": "Colores de la guía del bloque donde está el cursor, por profundidad como `indent_guides`.",
                        "diagnostics": "Problemas como `(line, column, end_line, end_column, color)` desde 1: líneas teñidas y marcas en el minimapa, y subrayado ondulado.",
                        "diagnostic_underlines": "`False` quita el subrayado ondulado (el minimapa sigue marcando los problemas).",
                        "hover_keys": "Teclas que dejan abierta la información en vez de ocultarla (Ctrl+Espacio para ver más).",
                        "vim": "`True` edita como Vim: modos Normal, Insertar y Visual; `on_action` recibe el modo y lo que Vim pide a la app.",
                    },
                },
            }),
        ],
    },
    # ------------------------------------------------------------------ UI
    {
        "slug": "ui",
        "title": "Componentes (pyzed.ui)",
        "description": "Referencia de la API de pyzed.ui: cada componente listo para usar con sus parámetros, valores por defecto y eventos, para apps de escritorio en Python.",
        "order": 4,
        "intro": """
            Firmas y parámetros de todos los componentes. Para verlos con imágenes y ejemplos,
            ve a la sección [Componentes](/pyzed/es/components/overview/).

            Todos son funciones que devuelven un `Widget` y leen sus colores del tema actual.
            Los parámetros de color aceptan un **token** del tema (`"accent"`, `"text_muted"`,
            `"error"`…) o un color hex.
        """,
        "sections": [
            ("Básicos", {
                "pyzed.ui.label": {
                    "desc": "Texto con un color del tema.",
                    "params": {
                        "color": 'Token del tema o color hex. Por defecto `"text"`.',
                        "size": '`"xs"` (11), `"sm"` (12), `"md"` (13.5), `"lg"` (16), `"xl"` (20), `"2xl"` (26) o un número.',
                        "weight": 'Peso: `"medium"`, `"semibold"`, `"bold"`…',
                        "italic": "Cursiva.",
                        "wrap": "Ajuste de línea.",
                        "kwargs": "Se pasan a `pyzed.text`.",
                    },
                },
                "pyzed.ui.muted": {"desc": 'Un `label` con color `"text_muted"`.', "params": {"kwargs": "Los de `label`."}},
                "pyzed.ui.heading": {
                    "desc": "Un título en semibold.",
                    "params": {"level": "1 (26 px), 2 (20 px), 3 (16 px) o 4 (13.5 px).", "kwargs": "Los de `label`."},
                },
                "pyzed.ui.button": {
                    "desc": "Un botón con tema, con variantes, tamaños, un icono y un atajo.",
                    "params": {
                        "content": "Texto o widget.",
                        "icon_position": '`"start"` o `"end"`.',
                        "variant": '`"filled"`, `"ghost"`, `"subtle"`, `"outline"`, `"solid"`, `"tinted"`, o un color semántico: `"accent"`, `"error"`, `"warning"`, `"success"`, `"info"`.',
                        "tint": "Color de las variantes `solid` y `tinted`.",
                        "size": _SIZES,
                        "full_width": "Ocupa todo el ancho.",
                        "style": "Cualquier parámetro de estilo de `pyzed.button` (`bg`, `hover_bg`, `color`…).",
                    },
                },
                "pyzed.ui.icon_button": {
                    "desc": "Un botón cuadrado con solo un icono.",
                    "params": {
                        "name": "Nombre del icono.",
                        "size": _SIZES,
                        "variant": 'Como en `ui.button`. Por defecto `"ghost"`.',
                        "color": "Color del icono.",
                        "tooltip": "Texto del tooltip.",
                        "focusable": "`False` lo saca del orden de Tab.",
                    },
                },
                "pyzed.ui.badge": {
                    "desc": "Una píldora pequeña para estados y contadores.",
                    "params": {"variant": '`"soft"`, `"solid"` o `"outline"`.'},
                },
                "pyzed.ui.indicator": {
                    "desc": "Un punto de color (estado, cambios sin guardar, presencia).",
                    "params": {"color": "Token o color.", "size": "Diámetro."},
                },
                "pyzed.ui.kbd": {
                    "desc": 'Dibuja un atajo como teclas: `"ctrl-shift-p"`, `"cmd-k cmd-s"`. En macOS usa símbolos (⌘⇧P) y en el resto palabras.',
                    "params": {"keys": "El atajo.", "size": '`"xs"` o `"sm"`.'},
                },
                "pyzed.ui.format_keys": {
                    "desc": 'Separa un atajo en etiquetas por acorde: `format_keys("ctrl-shift-p") == [["Ctrl", "Shift", "P"]]`. El estilo se controla con `pyzed.ui.base.KEY_STYLE` (`"auto"`, `"symbols"` o `"words"`).',
                    "params": {"keys": "El atajo."},
                },
                "pyzed.ui.keys_text": {
                    "desc": 'Un atajo como texto plano para una etiqueta o una línea de estado: `keys_text("ctrl-shift-p") == "Ctrl+Shift+P"` (`"⌃⇧P"` con los símbolos de macOS), los acordes separados por un espacio. Los tooltips, botones y menús toman `keys=` y dibujan las teclas, así que no escribas las teclas en su texto.',
                    "params": {"keys": "El atajo."},
                },
                "pyzed.ui.avatar": {
                    "desc": "Un avatar redondo con iniciales.",
                    "params": {
                        "initials": "Iniciales (se usan las dos primeras).",
                        "color": "Color de fondo.",
                        "size": "Diámetro.",
                        "index": "Elige un color de colaborador del tema (`theme.players`).",
                    },
                },
                "pyzed.ui.tooltip": {
                    "desc": "Envuelve `content` con un tooltip con el estilo del tema, opcionalmente con su atajo.",
                    "params": {"text": "Texto del tooltip.", "position": '`"top"`, `"bottom"`, `"left"`, `"right"` o `"cursor"`.',
                               "delay": "Segundos antes de mostrarse."},
                },
                "pyzed.ui.divider": {
                    "desc": "Una línea divisoria con el color del tema.",
                    "params": {"vertical": "Vertical en lugar de horizontal."},
                },
                "pyzed.ui.card": {
                    "desc": "Una superficie con borde para agrupar contenido, con título y acciones opcionales.",
                    "params": {"padding": "Relleno interior."},
                },
            }),
            ("Formularios", {
                "pyzed.ui.input": {
                    "desc": "Un campo de texto. El foco, la pérdida de foco y las teclas vienen de los eventos comunes: `.on(focus=..., blur=..., key_down=...)`.",
                    "params": {
                        "value": "Texto actual.",
                        "size": '`"sm"`, `"md"` o `"lg"`.',
                        "secure": "Oculta el texto.",
                        "borderless": "Sin borde ni fondo (como en la paleta de comandos).",
                        "disabled": "Lo atenúa e ignora lo que se escribe.",
                        "readonly": "Se puede seleccionar y copiar, pero no cambiar.",
                        "invalid": "Pinta el borde con el color de error.",
                        "max_length": "Ignora los cambios más largos que esto.",
                        "on_clear": "Muestra una ✕ mientras hay texto; se envía al pulsarla.",
                        "align": 'Alineación del texto: `"start"`, `"center"` o `"end"`.',
                    },
                },
                "pyzed.ui.search_input": {
                    "desc": "Un `input` con icono de lupa.",
                    "params": {"value": "Texto actual.", "kwargs": "Los de `input`."},
                },
                "pyzed.ui.path_input": {
                    "desc": "Un campo de texto para la ruta de un archivo o carpeta con un botón que abre el diálogo de archivos del sistema, para no tener que escribirla (aunque se puede).",
                    "params": {"value": "Ruta actual.", "on_change": "Función que recibe la ruta escrita o elegida.", "folder": "Elige una carpeta en vez de un archivo.", "save": "Muestra el diálogo \"Guardar como\".", "filters": "Pares `(nombre, extensiones)`: `[(\"Imágenes\", [\"png\", \"jpg\"])]`.", "kind": 'Filtros comunes por nombre: `"image"`, `"audio"`, `"video"`, `"font"`, `"shader"` o `"data"`.', "directory": "Carpeta donde se abre el diálogo (por defecto, la de la ruta actual).", "relative_to": "Una ruta elegida dentro de esta carpeta se da relativa a ella.", "title": "Título del diálogo.", "placeholder": "Texto que se ve mientras está vacío.", "size": '`"sm"`, `"md"` o `"lg"`.', "mono": "Texto monoespaciado.", "disabled": "Lo atenúa.", "invalid": "Pinta el borde con el color de error."},
                    "example": 'ui.path_input(self.logo, self.set_logo, kind="image", relative_to=".")',
                },
                "pyzed.ui.switch": {"desc": "Un interruptor encendido/apagado.", "params": {"size": '`"sm"`, `"md"` o `"lg"`.', "disabled": "Lo atenúa e ignora los clics."}},
                "pyzed.ui.checkbox": {"desc": "Una casilla de verificación. `checked=None` muestra el estado mixto (parte de un grupo marcada); al pulsarla se marca.", "params": {"size": '`"sm"`, `"md"` o `"lg"`.', "disabled": "La atenúa e ignora los clics."}},
                "pyzed.ui.slider": {
                    "desc": "Un deslizador.",
                    "params": {"min": "Mínimo.", "max": "Máximo.", "step": "Paso.", "on_release": "Se envía al terminar de arrastrar (guarda o aplica ahí).", "vertical": "Lo pone de pie.", "disabled": "Lo atenúa.", "show_value": 'Muestra el número al lado: `True`, o un formato como `"{:.0%}"`.'},
                },
                "pyzed.ui.progress": {
                    "desc": "Una barra de progreso fina.",
                    "params": {"max": "Valor máximo.", "height": "Grosor.",
                               "value": "Cuánto va hecho, o `None` si no se sabe: un segmento cruza la barra."},
                },
                "pyzed.ui.segmented": {
                    "desc": "Un grupo de botones mutuamente excluyentes.",
                    "params": {"options": "Textos, `(valor, etiqueta)` o `(valor, etiqueta, icono)`.", "selected": "El valor activo.", "size": '`"sm"`, `"md"` o `"lg"`.', "width": '`"fill"` reparte el ancho entre los botones.', "disabled": "`True`, o los valores a desactivar."},
                },
                "pyzed.ui.field": {
                    "desc": "Una fila de formulario: título y descripción a la izquierda, control a la derecha (como una pantalla de ajustes).",
                    "params": {"control": "El control (switch, input…).", "description": "Texto de ayuda.",
                               "error": "Un mensaje de validación que se muestra bajo el título con el color de error (ver `pz.validation_errors`).",
                               "required": "Añade un `*` rojo tras el título.", "vertical": "Pone el control bajo el título."},
                },
            }),
            ("Listas, árbol y menús", {
                "pyzed.ui.list_item": {
                    "desc": "Una fila de lista: icono, texto y un hueco al final.",
                    "params": {
                        "content": "Texto o widget.",
                        "focused": "Dibuja un borde de foco.",
                        "height": "Alto de la fila.",
                        "color": "Color del texto.",
                        "inset": "Con margen y esquinas redondeadas (menús, paletas).",
                        "on_right_press": "Clic derecho.",
                    },
                },
                "pyzed.ui.list_header": {"desc": "Un encabezado de sección para listas."},
                "pyzed.ui.TreeNode": {
                    "desc": 'Un archivo o carpeta para `ui.tree`. Las carpetas tienen `children` (lista). `status` es `"modified"`, `"created"`, `"deleted"`, `"conflict"` o `"ignored"`. `TreeNode.from_paths(paths, status=None)` construye el árbol a partir de rutas como `"src/main.rs"`, con las carpetas primero y el estado de git propagado a las carpetas.',
                    "params": {
                        "name": "Nombre visible.",
                        "children": "Hijos (`None` si es un archivo).",
                        "status": "Estado de git.",
                    },
                },
                "pyzed.ui.tree": {
                    "desc": "Un árbol de archivos plegable, como el panel de proyecto de un editor de código. Solo se construyen las filas visibles. Un clic o Tab le da el teclado: las flechas mueven, abren y cierran, Enter abre y escribir salta a un nombre.",
                    "params": {
                        "nodes": "Lista de `TreeNode`.",
                        "expanded": "Conjunto de ids de carpetas abiertas.",
                        "selected": "Id del nodo seleccionado.",
                        "on_toggle": "Se llama con el id de la carpeta pulsada.",
                        "on_select": "Se llama con el id del archivo pulsado.",
                        "on_focus": "Se llama con el id de la fila a la que va el teclado; guárdalo y devuélvelo en `focused`. Sin él, el árbol recuerda la fila solo.",
                    },
                },
                "pyzed.ui.MenuItem": {
                    "desc": "Una entrada de `ui.menu`.",
                    "params": {"danger": "En rojo (acciones destructivas).", "checked": "Muestra una marca (`True`/`False`) o nada (`None`)."},
                },
                "pyzed.ui.menu": {
                    "desc": "Un menú contextual flotante. Usa `ui.SEPARATOR` entre grupos; un texto suelto es un encabezado. Las flechas, Inicio, Fin y las primeras letras se mueven entre las opciones y Enter ejecuta una.",
                    "params": {"items": "Lista de `MenuItem`, `ui.SEPARATOR` o textos."},
                },
                "pyzed.ui.SEPARATOR": {"desc": "Separador para `ui.menu`.", "no_signature": True},
            }),
            ("Navegación", {
                "pyzed.ui.Tab": {
                    "desc": "Una pestaña. `Tab.for_file(path, **kwargs)` la crea con el nombre y el icono del archivo.",
                    "params": {
                        "dirty": "Cambios sin guardar (muestra un punto).",
                        "preview": "Pestaña de vista previa (en cursiva).",
                        "status": "Estado de git (tiñe el nombre).",
                    },
                },
                "pyzed.ui.tab": {
                    "desc": "Una sola pestaña. Normalmente se usa `tab_bar`.",
                    "params": {"item": "El `Tab`.", "active": "Si es la activa.", "height": "Alto.",
                               "dimmed": "Apaga la etiqueta (la pestaña que se arrastra)."},
                },
                "pyzed.ui.tab_bar": {
                    "desc": "Una fila de pestañas con controles opcionales al principio y al final (navegación, dividir, +). El botón de cerrar aparece en la activa y al pasar el ratón. Las pestañas se pueden arrastrar para reordenarlas o sacarlas de la ventana: ver [Pestañas arrastrables](/pyzed/es/guides/windows/#pestañas-arrastrables-y-ventanas-desprendibles). Si no caben, la rueda las desplaza y la activa siempre se ve.",
                    "params": {"tabs": "Lista de `Tab`.", "active": "Id de la pestaña activa.", "height": "Alto.",
                               "on_drag": "Se llama con el id de la pestaña cuando empieza a arrastrarse.",
                               "on_drop": "Se llama con el id de la pestaña y el `Event` al soltar la pestaña arrastrada: `event.window_x`/`window_y` (fuera de la ventana si se soltó fuera) y `event.screen`.",
                               "on_drag_over": "Mientras `dragging` tiene valor: se llama con el índice de inserción bajo el puntero, o `None` cuando sale de la barra.",
                               "dragging": "Id de la pestaña que se arrastra (la apaga y activa `on_drag_over`).",
                               "drop_index": "Dibuja la marca de inserción antes de la pestaña de este índice (`len(tabs)`: después de la última)."},
                },
                "pyzed.ui.breadcrumbs": {
                    "desc": "`src › main.rs › fn main`. Las partes pueden ser textos o tuplas `(icono, texto)`.",
                    "params": {"parts": "Las partes.", "separator": "Separador.", "on_press": "Se llama con el índice de la parte pulsada."},
                },
                "pyzed.ui.toolbar": {
                    "desc": "La barra bajo las pestañas: breadcrumbs a la izquierda y acciones del buffer a la derecha.",
                    "params": {"height": "Alto."},
                },
            }),
            ("Workspace", {
                "pyzed.ui.workspace": {
                    "desc": "El layout de una ventana estilo editor: barra de título, docks izquierdo, derecho e inferior, centro y barra de estado. Pasa `None` para ocultar un dock.",
                    "params": {
                        "center": "Contenido central (normalmente pestañas + editor).",
                        "title_bar": "Barra de título (`ui.title_bar`).",
                        "left": "Dock izquierdo.",
                        "right": "Dock derecho.",
                        "bottom": "Dock inferior.",
                        "status_bar": "Barra de estado (`ui.status_bar`).",
                        "left_width": "Ancho del dock izquierdo.",
                        "right_width": "Ancho del dock derecho.",
                        "on_resize": "Se llama con `(side, size)` cuando el usuario termina de cambiar el tamaño de un panel arrastrando su borde interior.",
                        "bottom_height": "Alto del dock inferior.",
                    },
                },
                "pyzed.ui.title_bar": {
                    "desc": "La barra superior: selectores de proyecto y rama a la izquierda, cuenta y acciones a la derecha.",
                    "params": {"center": "Widget centrado.", "height": "Alto."},
                },
                "pyzed.ui.title_button": {
                    "desc": "Un botón compacto para la barra de título (`pyzed ▾`, `main`…).",
                    "params": {"content": "Texto.", "muted": "Texto atenuado.", "chevron": "Añade un ▾."},
                },
                "pyzed.ui.status_bar": {"desc": "La barra de estado inferior.", "params": {"height": "Alto."}},
                "pyzed.ui.status_item": {
                    "desc": "Un icono y/o texto en la barra de estado (diagnósticos, posición del cursor, lenguaje…).",
                    "params": {"content": "Texto.", "tooltip": "Texto del tooltip.",
                               "led": "Token de color o hex de un LED pequeño delante (`\"success\"` para un servidor en marcha)."},
                },
                "pyzed.ui.panel": {
                    "desc": "Un panel acoplable. `side` decide en qué borde va la línea; con un `width` numérico (`height` para el inferior) ese borde se arrastra para cambiar su tamaño.",
                    "params": {
                        "header": "Cabecera (`ui.panel_header`).", "side": '`"left"`, `"right"` o `"bottom"`.',
                        "resizable": "`False` mantiene el tamaño fijo.", "on_resize": "Se llama con el nuevo tamaño al terminar de arrastrar.",
                        "min_size": "Tamaño mínimo al redimensionar.",
                    },
                },
                "pyzed.ui.panel_header": {"desc": "La cabecera de un panel: icono, título y acciones.", "params": {"height": "Alto."}},
            }),
            ("Marco de ventana", {
                "pyzed.ui.window_frame": {
                    "desc": "El marco entero de una ventana abierta con `frame=\"custom\"`: una barra de título que mueve la ventana (doble clic maximiza, clic derecho abre el menú del sistema en Windows), los botones de minimizar, maximizar y cerrar con el estilo de una plataforma, menús a la izquierda y bordes que cambian el tamaño de la ventana.",
                    "params": {
                        "content": "El contenido de la ventana, bajo la barra de título.",
                        "title": "Título de la barra. Por defecto el `title` de la ventana.",
                        "menus": "Menús a la izquierda de la barra: una lista de `ui.Menu`.",
                        "menu_button": "Muestra los menús tras un botón ☰ (`False` muestra siempre sus nombres).",
                        "start": "Elementos después de los menús (proyecto, rama…).",
                        "center": "Tu propio widget en el centro en lugar del título (un buscador, Run y Stop…); la barra sigue arrastrándose a ambos lados.",
                        "end": "Elementos antes de los botones de ventana.",
                        "style": '`"macos"`, `"windows"`, `"gnome"`, `"ubuntu"` o `"kde"`. Por defecto el `frame` de la ventana, o el del sistema.',
                        "window": "La ventana sobre la que actúan los botones. Por defecto aquella cuyo `view()` se está ejecutando.",
                        "height": "Alto de la barra. Por defecto el de la plataforma.",
                        "resize_border": "Ancho en píxeles de los bordes que cambian el tamaño de la ventana.",
                        "resize_edges": "`False` deja los bordes de redimensionar a tu cargo (`pz.window_edges`), para ponerlos encima de menús y diálogos.",
                    },
                    "example": 'class Notes(pz.App):\n    frame = "custom"\n\n    def view(self):\n        return ui.window_frame(self.editor(), menus=[ui.Menu("Archivo", [ui.MenuItem("Abrir", self.open)])],\n                               end=[ui.icon_button("settings", self.settings)])',
                },
                "pyzed.ui.window_title_bar": {
                    "desc": "La barra de título de una ventana, sola: botones de ventana con el estilo de `style` (a la izquierda en macOS), elementos `start`, el título y elementos `end`. Sin callbacks solo se muestra, que es como Pyzed Design previsualiza un formulario con el marco de cada plataforma.",
                    "params": {
                        "title": "Título (centrado, o a la izquierda en Windows).",
                        "style": '`"macos"`, `"windows"`, `"gnome"`, `"ubuntu"` o `"kde"` (`None`: el del sistema).',
                        "start": "Elementos al principio.", "center": "Widget en el centro en lugar del título; la barra sigue arrastrándose a ambos lados.",
                        "end": "Elementos al final.",
                        "on_drag": "Se llama al arrastrar la parte vacía de la barra (devuelve `Command.drag_window()`).",
                        "on_minimize": "Botón de minimizar.", "on_maximize": "Botón de maximizar y doble clic en la barra.",
                        "on_close": "Botón de cerrar.", "on_menu": "Clic derecho en la barra.",
                        "maximized": "Muestra el símbolo de restaurar.", "focused": "`False` la atenúa como una ventana en segundo plano.",
                        "height": "Alto. Por defecto el de la plataforma.", "border": "Línea bajo la barra.",
                    },
                },
                "pyzed.ui.window_controls": {
                    "desc": "Los botones de minimizar, maximizar y cerrar con el estilo de una plataforma. Un botón sin callback se dibuja pero no hace nada.",
                    "params": {
                        "style": '`"macos"`, `"windows"`, `"gnome"`, `"ubuntu"` o `"kde"` (`None`: el del sistema).',
                        "on_minimize": "Botón de minimizar.", "on_maximize": "Botón de maximizar.", "on_close": "Botón de cerrar.",
                        "maximized": "Muestra el símbolo de restaurar.", "focused": "`False` los atenúa.", "height": "Alto.",
                    },
                },
                "pyzed.ui.Menu": {
                    "desc": "Un menú de la barra de menús de un marco de ventana: un nombre y sus elementos (`ui.MenuItem`, `ui.SEPARATOR` o un texto de cabecera).",
                    "params": {"label": "El nombre del menú.", "items": "Sus elementos: `ui.MenuItem`, `ui.SEPARATOR` o un texto de cabecera."},
                    "example": 'ui.Menu("Archivo", [ui.MenuItem("Abrir…", self.open, keys="ctrl-o"), ui.SEPARATOR, ui.MenuItem("Salir", self.close)])',
                },
                "pyzed.ui.system_platform": {
                    "desc": 'El estilo de los botones de ventana de este sistema: `"macos"`, `"windows"`, `"kde"`, `"ubuntu"` o `"gnome"` (otros escritorios Linux). En WSL es `"windows"`.',
                },
            }),
            ("Overlays", {
                "pyzed.ui.layer": {
                    "desc": "Apila `overlay` sobre `base`. Hacer clic fuera envía `on_dismiss`. Con `overlay=None` solo se ve `base`; envuelve la vista siempre, así `base` conserva su desplazamiento y lo que se está escribiendo cuando algo se abre.",
                    "params": {
                        "base": "La interfaz de debajo.",
                        "overlay": "Lo que flota encima (modal, paleta, menú).",
                        "backdrop": "Color del fondo que oscurece la interfaz.",
                        "offset": "Distancia desde arriba cuando `align_y` es `\"start\"`.",
                        "modal": "Si el foco se queda en `overlay` y `base` no se puede usar mientras tanto (por defecto, cuando hay `on_dismiss` o `backdrop`).",
                    },
                },
                "pyzed.ui.modal": {
                    "desc": "Un diálogo. Úsalo como `overlay` de `ui.layer`.",
                    "params": {"footer": "Botones del pie, alineados a la derecha."},
                },
                "pyzed.ui.PaletteItem": {
                    "desc": "Una entrada de `command_palette` o `picker`.",
                    "params": {"detail": "Texto secundario (por ejemplo, la ruta de un archivo)."},
                },
                "pyzed.ui.command_palette": {
                    "desc": "Una paleta de comandos: filtra `commands` por `query` con búsqueda difusa y muestra sus atajos.",
                    "params": {
                        "query": "Texto buscado.",
                        "on_query": "Callable que recibe el texto nuevo.",
                        "commands": "Lista de `PaletteItem`.",
                        "selected": "Índice resaltado (para navegar con flechas).",
                        "input_id": "Id del campo (para `Command.focus`).",
                        "kwargs": "Los de `picker`.",
                    },
                },
                "pyzed.ui.picker": {
                    "desc": "Una lista con buscador en una superficie flotante. Es la base de la paleta y del buscador de archivos.",
                    "params": {
                        "query": "Texto buscado.",
                        "on_query": "Callable que recibe el texto nuevo.",
                        "items": "Pares `(PaletteItem, posiciones)`, por ejemplo de `fuzzy_filter`.",
                        "selected": "Índice resaltado.",
                        "input_id": "Id del campo.",
                        "empty_text": "Texto cuando no hay resultados.",
                        "on_move": "Se llama con el índice al que mueven las flechas (y RePág/AvPág) con el foco en el campo; guárdalo en `selected`.",
                    },
                },
                "pyzed.ui.fuzzy_match": {
                    "desc": "Devuelve `(puntuación, posiciones)` si todas las letras de `query` aparecen en orden en `candidate`; si no, `None`. Premia los inicios de palabra y las letras consecutivas.",
                    "params": {"query": "Texto buscado.", "candidate": "Texto candidato."},
                },
                "pyzed.ui.fuzzy_filter": {
                    "desc": "Filtra y ordena `items` por puntuación difusa. Devuelve `[(item, posiciones), ...]`.",
                    "params": {"query": "Texto buscado.", "items": "Elementos.", "key": "Función que da el texto de cada elemento."},
                },
                "pyzed.ui.highlighted": {
                    "desc": "Texto con los caracteres de `positions` resaltados (coincidencias de la búsqueda difusa).",
                    "params": {"text": "Texto.", "positions": "Índices a resaltar.", "match_color": "Color de las coincidencias.", "weight": "Peso del texto."},
                },
                "pyzed.ui.toast": {
                    "desc": "Una notificación.",
                    "params": {"message": "Texto secundario.", "kind": '`"info"`, `"success"`, `"warning"` o `"error"`.'},
                },
                "pyzed.ui.toasts": {
                    "desc": "Muestra `items` (normalmente `toast(...)`) apilados en la esquina inferior derecha sobre `base`.",
                    "params": {"base": "La interfaz de debajo.", "items": "Lista de toasts."},
                },
            }),
            ("Código", {
                "pyzed.ui.editor": {
                    "desc": "Un editor de código: resaltado con los colores del tema, números de línea y marcadores de git.",
                    "params": {
                        "id": "Identifica el buffer (usa la ruta del archivo).",
                        "text": "Texto inicial.",
                        "language": "Lenguaje. Si falta, se deduce de `path`.",
                        "markers": '`{línea: "created" | "modified" | "deleted"}`.',
                        "on_cursor": "Callable que recibe `(línea, columna)`.",
                        "font_size": "Tamaño de la fuente (por defecto, el del tema).",
                        "font": 'Tipografía: `"mono"` por defecto; `"sans"` hace un cuadro de texto de varias líneas, como el cuadro de mensaje de un chat.',
                        "line_height": "Alto de línea.",
                        "gutter": "Muestra los números de línea.",
                        "wrap": "Ajuste de línea.",
                        "annotations": '`{línea: "texto"}` o `{línea: ("texto", color)}`: texto virtual al final de la línea (code lens, diagnósticos).',
                        "show_whitespace": "Dibuja los espacios como `·` y los tabuladores como `→`.",
                        "tab_size": "Tab inserta espacios hasta el siguiente múltiplo; Enter mantiene la sangría (un nivel más tras `:`); Backspace quita un nivel.",
                        "hard_tabs": "Con `tab_size`: Tab, Enter y sangrar (Ctrl+]) usan tabulaciones en vez de espacios.",
                        "backspace_unindent": "Con `tab_size`: Backspace en los espacios iniciales quita un nivel entero (`False`: un espacio).",
                        "repeat_delay": "Milisegundos que esperan Backspace y Suprimir, mantenidos, antes de repetirse (`None`: los del sistema).",
                        "repeat_rate": "Borrados por segundo como máximo mientras se mantiene Backspace o Suprimir (`None`: el ritmo del sistema).",
                        "capture_keys": 'Teclas que el editor deja al `on_key` de la app (`"up"`, `"enter"`…), por ejemplo con una lista de autocompletado abierta.',
                        "auto_close": "Cierra paréntesis, corchetes, llaves y comillas al escribir (y envuelve la selección).",
                        "folding": "Flechas de plegado en el margen; Ctrl+Shift+[ pliega y Ctrl+Shift+] despliega.",
                        "minimap": "`True` (o un ancho en píxeles) muestra un minimapa a la derecha.",
                        "cursor_shape": '`"bar"`, `"block"`, `"underline"` o `"hollow"`.',
                        "cursor_blink": "Si el cursor parpadea.",
                        "cursor_width": "Ancho del cursor de barra.",
                        "cursor_color": "Color del cursor (por defecto, el color de jugador del tema).",
                        "on_zoom": "Callable que recibe `1`, `-1` o `0` con Ctrl+= / Ctrl+- / Ctrl+0 y Ctrl+rueda.",
                        "on_action": "Callable que recibe el nombre de cada acción del editor que se ejecuta (`\"undo\"`, `\"select_next\"`…), por ejemplo para contarlas.",
                        "on_paste": "Se llama después de que Ctrl+V (Cmd+V, Mayús+Insert) pegue el texto del portapapeles, si lo tiene: un chat lee una imagen del portapapeles con `Command.paste_image`.",
                        "highlights": "Rangos pintados detrás del texto con el color de búsqueda del tema: `[(línea, columna, línea_final, columna_final)]`, desde 1, con el final excluido.",
                        "match_brackets": "Remarca el corchete pareja del que está junto al cursor (Ctrl+M salta a él).",
                        "selection_highlight": "Resalta las demás apariciones del texto seleccionado (Ctrl+D añade la siguiente como cursor).",
                        "keymap": 'Diccionario `{atajo: acción}` al estilo de Zed (`{"ctrl-shift-d": "duplicate_line_down"}`); `None` como acción quita una tecla por defecto. Créalo a partir de cambios por acción con `pyzed.ui.editor.keymap_for`.',
                        "scrollbar": '`False` oculta las barras de desplazamiento.',
                        "readonly": '`True` deja seleccionar y copiar el texto, pero no cambiarlo (un log, un traceback).',
                        "on_hover": "Función que recibe `{line, column, start, end, x, y, height}` (la palabra bajo el ratón, desde 1, y su lugar en el editor) cuando el ratón se detiene sobre ella, y `None` cuando se va (tarjetas de información).",
                        "hover_delay": "Milisegundos que el ratón debe quedarse sobre una palabra antes de llamar a `on_hover`.",
                        "sticky_scroll": "Cuántas líneas de los bloques que rodean al código visible (`class`, `def`, `if`…) quedan fijas arriba al desplazarse (`0`: ninguna).",
                        "indent_guides": '`True` dibuja una línea fina en cada nivel de sangría (la del bloque donde está el cursor resalta); `"rainbow"` da a cada profundidad su propio color.',
                        "diagnostics": 'Problemas como `(line, column, end_line, end_column, severity)` desde 1 (`"error"`, `"warning"`, `"info"`, `"hint"` o 1–4 de LSP): se marcan en el minimapa y se subrayan con una línea ondulada.',
                        "diagnostic_underlines": "`False` quita el subrayado ondulado (el minimapa sigue marcando los problemas).",
                        "hover_keys": "Teclas que dejan abierta la tarjeta de información en vez de ocultarla (Ctrl+Espacio para ver más).",
                        "vim": "`True` edita como Vim (el `vim_mode` de Zed): modos Normal, Insertar y Visual; `on_action` recibe el modo y lo que Vim pide a la app.",
                    },
                },
                "pyzed.ui.language_token": {
                    "desc": 'Devuelve el token de lenguaje del resaltador para una ruta (`"main.rs"` → `"rs"`).',
                },
                "pyzed.ui.terminal": {
                    "desc": "Una vista de terminal de solo lectura con colores ANSI. Se mantiene desplazada al final.",
                    "params": {"lines": "Texto con escapes ANSI o lista de líneas de segmentos `(texto, color)`.", "font_size": "Tamaño de la fuente."},
                },
                "pyzed.ui.ansi": {
                    "desc": "Convierte texto con colores ANSI en líneas de segmentos `(texto, nombre_de_color)`.",
                    "params": {"text": "Texto con escapes ANSI."},
                },
            }),
        ],
    },
    # --------------------------------------------------------------- Theme
    {
        "slug": "theme",
        "title": "Temas",
        "description": "Referencia de la API de Theme en Pyzed: los temas incluidos, los tokens de color, cómo derivar temas propios y utilidades de color.",
        "order": 5,
        "intro": """
            Ver la guía de [temas](/pyzed/es/theming/themes/) para la lista de tokens y cómo crear los tuyos.
        """,
        "sections": [
            ("Theme", {
                "pyzed.Theme": {
                    "desc": "Un tema: un dataclass inmutable con los tokens de color (superficies, bordes, elementos, texto, estado, editor, sintaxis, colores de colaboradores y ANSI) y métricas (`radius`, `radius_sm`, `ui_font_size`, `buffer_font_size`). La propiedad `is_dark` indica si es oscuro.",
                    "no_signature": True,
                },
                "pyzed.Theme.derive": {
                    "desc": "Devuelve una copia con algunos tokens cambiados. Los diccionarios `syntax` y `ansi` se combinan en lugar de reemplazarse.",
                    "params": {"changes": "Tokens a cambiar."},
                    "example": 'oceano = pz.themes.ONE_DARK.derive(name="Océano", accent="#4fb3ff", syntax={"keyword": "#ff79c6"})',
                },
                "pyzed.Theme.color": {
                    "desc": 'Resuelve un token (`"accent"`, `"text_muted"`…) a su color. Los colores hex y `"transparent"` pasan tal cual. También acepta nombres cortos (`"muted"`, `"primary"`, `"danger"`…), los nombres de Zed (`"text.muted"`) y los colores de terminal (`"red"`…); cualquier otro lanza `ValueError`.',
                    "params": {"name": "Token o color."},
                },
                "pyzed.Theme.find_color": {
                    "desc": "Como `color`, pero devuelve `None` con un nombre que el tema no conoce en vez de lanzar un error.",
                    "params": {"name": "Token o color."},
                },
                "pyzed.Theme.tokens": {"desc": "Todos los tokens como diccionario."},
                "pyzed.Theme.syntax_scopes": {"desc": "Traduce los tokens de sintaxis del tema a scopes de TextMate para el resaltador."},
                "pyzed.Theme.palette": {"desc": "La paleta base que se pasa a Iced para sus estilos internos. De uso interno."},
            }),
            ("Temas incluidos", {
                "pyzed.themes": {
                    "desc": "Espacio de nombres con los temas incluidos: `themes.ONE_DARK`, `themes.ONE_LIGHT` y `themes.GRUVBOX_DARK`.",
                    "no_signature": True,
                },
                "pyzed.themes.all": {"desc": "Lista con todos los temas incluidos."},
            }),
            ("Utilidades (pyzed.theme)", {
                "pyzed.theme.current": {"desc": "El tema que usan los componentes cuando no se pasa `theme=`."},
                "pyzed.theme.use": {"desc": "Cambia el tema actual. `App` lo hace antes de cada `view()`, así que normalmente no lo necesitas.", "params": {"theme": "El tema."}},
                "pyzed.theme.alpha": {
                    "desc": "Devuelve `color` con su opacidad multiplicada por `value`.",
                    "params": {"color": "Color hex.", "value": "Factor de 0 a 1."},
                    "example": 'pz.theme.alpha("#74ade8", 0.2)  # "#74ade833"',
                },
                "pyzed.theme.mix": {
                    "desc": "Mezcla dos colores: `amount=0` es `a` y `amount=1` es `b`.",
                    "params": {"a": "Primer color.", "b": "Segundo color.", "amount": "Proporción de `b`."},
                },
            }),
        ],
    },
    # --------------------------------------------------------------- Icons
    {
        "slug": "icons",
        "title": "Iconos",
        "description": "Referencia de la API de pyzed.icons: el conjunto de iconos de Lucide incluido, sus nombres y las utilidades de iconos por tipo de archivo.",
        "order": 6,
        "intro": """
            Pyzed incluye la fuente de [Lucide](https://lucide.dev) (licencia ISC) con unos 2000 iconos.
            Busca nombres con `pyzed icons <filtro>` o en la web de Lucide.
        """,
        "sections": [
            ("pyzed.icons", {
                "pyzed.icons.icon": {
                    "desc": "Un widget de icono. También está en `pyzed.icon`.",
                    "params": {"name": "Nombre del icono.", "size": "Tamaño.", "color": "Color (por defecto, el del texto)."},
                },
                "pyzed.icons.glyph": {
                    "desc": 'Devuelve el carácter de un icono, para usarlo en cualquier texto con `font="icons"`. Lanza `ValueError` si no existe.',
                    "params": {"name": "Nombre del icono."},
                },
                "pyzed.icons.names": {"desc": "Lista ordenada de todos los nombres de iconos."},
                "pyzed.icons.search": {
                    "desc": 'Los iconos que coinciden con una búsqueda por nombre y etiqueta, los mejores primero: nombres exactos, luego los que empiezan por la búsqueda, los que tienen todas las palabras y los encontrados por sus etiquetas (`search("person")` encuentra `user`).',
                    "params": {"query": "Palabras que deben aparecer todas en el nombre o las etiquetas.", "among": "Buscar solo en estos nombres (por defecto, todos los iconos)."},
                    "example": 'icons.search("arrow up")[:3]  # ["arrow-up", "arrow-up-01", "arrow-up-10"]',
                },
                "pyzed.icons.tags": {"desc": 'Las etiquetas de búsqueda de un icono, de Lucide (`tags("user")` es `["person", "account", "contact"]`).',
                                     "params": {"name": "Nombre del icono."}},
                "pyzed.icons.category": {"desc": "Los iconos de una categoría de `CATEGORIES`, ordenados. Un icono puede estar en varias.",
                                         "params": {"key": 'Una clave de `CATEGORIES` (`"arrows"`, `"files"`, `"people"`...).', "among": "Mirar solo estos nombres."}},
                "pyzed.icons.CATEGORIES": {"desc": "Grupos para explorar iconos (flechas, texto, archivos, diseño, multimedia, comunicación, personas, dispositivos, desarrollo, formas, clima, comercio, mapas, estado), cada uno con las palabras de nombres y etiquetas que meten un icono en él.", "no_signature": True},
                "pyzed.icons.for_file": {
                    "desc": 'Devuelve `(icono, color_o_None)` para un nombre de archivo, como en el panel de proyecto de un editor de código.',
                    "params": {"name": "Nombre del archivo."},
                },
                "pyzed.icons.language_for": {
                    "desc": 'Nombre legible del lenguaje de un archivo (`"main.py"` → `"Python"`), útil para la barra de estado.',
                    "params": {"name": "Nombre del archivo."},
                },
            }),
        ],
    },
]


# ---------------------------------------------------------------------------
# 0.2: multi-window, async, new widgets and components
# ---------------------------------------------------------------------------

COMMON.update({
    "font": "Fuente del fragmento o del texto (nombre de familia, p. ej. `\"IBM Plex Mono\"`).",
    "weight": "Grosor de la fuente: `\"normal\"`, `\"medium\"`, `\"semibold\"` o `\"bold\"`.",
    "italic": "Si es `True`, el fragmento se dibuja en cursiva.",
    "wrap": "Ajuste de línea / pasa los hijos a una nueva fila cuando no caben.",
    "line_spacing": "Separación entre filas cuando `wrap=True`.",
    "gradient": "Degradado lineal de fondo: `(ángulo, [colores])` o `(ángulo, [(posición, color), ...])`.",
    "on_scroll": "Se llama al desplazar.",
    "on_move": "Se llama con `(x, y)` al mover el ratón.",
    "on_middle_press": "Clic con el botón central.",
    "on_middle_release": "Se suelta el botón central (para desplazar la vista, por ejemplo).",
    "on_release": "Se llama al soltar.",
    "vertical": "Orientación vertical.",
    "content_fit": '`"contain"`, `"cover"`, `"fill"`, `"none"` o `"scale-down"`.',
    "opacity": "Opacidad de 0 a 1.",
    "rotation": "Rotación en grados.",
    "active_line": "Color de fondo de la línea del cursor.",
    "scrollbar_color": "Color de la barra de desplazamiento.",
    "key": "Clave que identifica la suscripción (por defecto, el mensaje o la función).",
    "filter": '`"linear"` (suave) o `"nearest"` (píxeles nítidos, para pixel art).',
    "source": "Ruta del archivo, `bytes` del archivo codificado, o píxeles RGBA crudos con `size=(ancho, alto)`.",
    "description": "Texto secundario.",
    "options": "Lista de opciones.",
    "on_menu": "Mensaje o callable del botón del menú.",
    "handle": "Ancho de la zona que se puede arrastrar.",
    "text_size": "Tamaño del texto.",
})


def _page(slug):
    return next(p for p in PAGES if p["slug"] == slug)


def _section(slug, title, items, before=None):
    page = _page(slug)
    sections = page["sections"]
    for i, (name, existing) in enumerate(sections):
        if name == title:
            existing.update(items)
            return
    index = next((i for i, (n, _) in enumerate(sections) if n == before), len(sections))
    sections.insert(index, (title, items))


# -- App, windows and async ------------------------------------------------
_page("app")["intro"] += """

Ver también [varias ventanas](/pyzed/es/guides/windows/) y [async y suscripciones](/pyzed/es/guides/async/).
"""
_page("app")["sections"][0][1]["pyzed.App"]["desc"] = """
Clase base de las aplicaciones (arquitectura Elm, como Iced). Es también la **ventana
principal**, así que hereda todo lo de [`Window`](#window). Sobrescribe `view()` y, si usas
mensajes, `update(message)`. El estado vive en atributos de la instancia.

| Atributo de clase | Por defecto | Descripción |
| --- | --- | --- |
| `title` | `"Pyzed"` | Título de la ventana. Puede ser un callable (o propiedad) que devuelva el texto. |
| `size` | `(1280, 800)` | Tamaño inicial de la ventana. |
| `font_size` | `14` | Tamaño de texto por defecto. |
| `theme` | `themes.PYZED_DARK` | Un `Theme`, el nombre de un tema registrado o `themes.auto(claro, oscuro)`. Cámbialo en cualquier momento. |
| `style` | `None` | El estilo global: un `pz.Style` para toda la ventana. Su color de texto, tamaño, fondo, color de borde y radio se vuelven tokens del tema. Ver [Estilos](/pyzed/es/theming/styles/#el-estilo-global). |
| `system_dark` | `True` | Si el sistema está en modo oscuro (lo actualiza el runtime). |
| `tab_focus` | `True` | Tab y Shift+Tab mueven el foco entre los campos de la ventana. Ver [Accesibilidad](/pyzed/es/guides/accessibility/). |
| `arrow_focus` | `False` | Las flechas que ningún control usó mueven el foco al control más cercano en esa dirección (mandos, ruedas giratorias). |
| `device` | `None` | El perfil de dispositivo: un nombre (`"touch"`, `"automotive"`, `"mobile"`, `"kiosk"`, `"tv"`) o un `pz.Device`. Ver [Dispositivos](/pyzed/es/guides/devices/). |
| `splash` | `None` | Una ventana [`Splash`](#splash) que se muestra antes de abrir la ventana principal. |
| `rendering` | `None` | Un [`Rendering`](#rendering): GPU o CPU, API gráfica, GPU y vsync. `None` lee `[tool.pyzed.rendering]` del `pyproject.toml` del proyecto. |

El resto de opciones de ventana (`min_size`, `resizable`, `decorations`, `icon`, `scale`…) están en `Window`.

| Método | Descripción |
| --- | --- |
| `view()` | Devuelve el árbol de widgets. Se llama después de cada mensaje. |
| `update(message)` | Recibe los mensajes. Puede devolver un `Command`, una lista de ellos, una corrutina, un generador (normal o async) u otro mensaje. |
| `on_start()` | Opcional. Se ejecuta una vez al arrancar; puede devolver un `Command` o una corrutina. |
| `on_key(combo)` | Opcional. Recibe cada tecla como `"ctrl-shift-p"`, `"escape"`, `"up"`… Devuelve `pz.UNCHANGED` para las teclas que no cambian nada. |
| `on_key_up(key)` | Opcional. Recibe las teclas al soltarlas, por nombre (`"left"`, `"space"`). |
| `subscriptions()` | Opcional. Devuelve las suscripciones activas (`pz.every`, `pz.listen`). Se reevalúa tras cada `update`. |
| `resolved_theme()` | El `Theme` concreto en uso (resuelve nombres y `themes.auto`). |
| `run()` | Abre la ventana y bloquea hasta que la app termina. |
| `screenshot(path, *, size=None, scale=2.0, wait=0.1)` | Renderiza el estado actual a un PNG sin ventana. |

Si `view()` lanza una excepción, la ventana muestra el traceback en lugar de cerrarse.
"""
_section("app", "Ventanas", {
    "pyzed.Window": {
        "desc": """
Una ventana extra con su propio `view()`, título, tamaño y tema. Se abre devolviendo
`ventana.open()` (o `Command.open_window(ventana)`). Dentro, `self.app` es la app, así que las
ventanas comparten estado; los mensajes que produce van a su `update()`, que por defecto los
reenvía a `app.update()`.

| Atributo | Por defecto | Descripción |
| --- | --- | --- |
| `title` | `"Pyzed"` | Texto o callable. |
| `size` | `(800, 600)` | Tamaño inicial. |
| `min_size`, `max_size` | `None` | Límites de tamaño. |
| `position` | `None` | `"center"` o `(x, y)`. |
| `resizable` | `True` | Si se puede redimensionar. |
| `decorations` | `True` | `False` quita el marco del sistema (barra de título propia con `drag()`). |
| `transparent`, `maximized`, `fullscreen` | `False` | Estado inicial. `fullscreen = "exclusive"` toma la pantalla con su propio modo de vídeo (Windows, X11, macOS). |
| `monitor` | `None` | La pantalla donde se abre: un índice de `pz.monitors()`. |
| `always_on_top`, `always_on_bottom` | `False` | `True` la mantiene sobre (o bajo) las demás ventanas. |
| `closable`, `minimizable` | `True` | `False` quita esos botones. |
| `skip_taskbar` | `False` | No aparece en la barra de tareas (Windows). |
| `hide_cursor` | `False` | Oculta el puntero sobre ella (paneles táctiles). |
| `kiosk` | `False` | Pantalla completa, sin marco ni botones, sobre las demás, y el usuario no puede cerrarla. Ver [Pantallas y quioscos](/pyzed/es/guides/windows/#pantallas-y-quioscos). |
| `design_size`, `stretch` | `None`, `"expand"` | Maqueta la vista para `design_size` y la escala a la ventana: `"expand"` crece en el espacio que sobra, `"fit"` mantiene el diseño centrado. Ver [Resolución de diseño](/pyzed/es/guides/devices/#resolución-de-diseño). |
| `scale` | `1.0` | Escala de la interfaz. |
| `theme` | `None` | Tema propio; `None` usa el de la app. |
| `style` | `None` | Estilo global propio; `None` usa el de la app. |
| `icon` | `None` | El icono de la ventana (barra de título, barra de tareas): una ruta a una imagen o sus bytes. Fíjalo en `pz.Window` para dar el mismo a todas las ventanas. Ver [Iconos y metadatos](/pyzed/es/packaging/icons-metadata/#el-icono-de-la-ventana). |
| `app_id` | `None` | Linux: el id de la app que el escritorio empareja con un archivo `.desktop` (`com.acme.shop`). |
| `app` | — | La app dueña de la ventana (se asigna al abrirla). |
| `window_size` | — | Tamaño actual en píxeles lógicos (lo actualiza el runtime). |
| `window_position` | — | Dónde está la ventana en la pantalla, su esquina superior izquierda exterior (lo actualiza el runtime; `None` en Wayland). |
| `isolated` | `False` | `True` promete que solo sus propios mensajes cambian lo que muestra: los mensajes de otras ventanas y los temporizadores de la app no llaman a su `view()` ni la vuelven a maquetar o dibujar. Ver [Muchas ventanas](/pyzed/es/guides/performance/#muchas-ventanas). |
| `direction` | `None` | Dirección de escritura: `"ltr"`, `"rtl"` (árabe, hebreo...), `"auto"` (según el idioma de `pz.i18n`) o `None` para usar la de la app y luego la de `pz.set_direction`. `set_direction()` la cambia. Ver [Derecha a izquierda](/pyzed/es/guides/rtl/). |

| Método | Descripción |
| --- | --- |
| `view()` | Obligatorio. Devuelve el árbol de widgets de la ventana. |
| `update(message)` | Recibe los mensajes de la ventana (por defecto los reenvía a la app). |
| `open()` / `close()` / `drag()` | Comandos para abrirla, cerrarla o empezar a moverla. |
| `is_open` | Si está abierta. |
| `resolved_theme()` | El `Theme` concreto que usa. |
| `on_open()` | Al abrirse. |
| `on_close()` | Cuando el usuario pide cerrarla; devuelve `False` para impedirlo. |
| `on_resize(width, height)` | Al cambiar de tamaño. |
| `on_key(combo)`, `subscriptions()` | Como en `App`. |
| `refresh()` | Vuelve a dibujar una ventana `isolated` en la próxima actualización (desde cualquier hilo). |
| `set_fullscreen(fullscreen=True, monitor=None, exclusive=False)`, `set_window_level(level)` | Comandos para la pantalla completa (en una pantalla, quizá exclusiva) y para quedarse sobre o bajo las demás. |
| `on_file_hover(path)`, `on_file_drop(path)`, `on_file_leave()` | Archivos arrastrados desde el sistema sobre la ventana, soltados en ella (una vez por archivo) o retirados. Por defecto van a la `ui.DropZone` donde caen. |
""",
        "no_signature": True,
    },
    "pyzed.Splash": {
        "desc": "Una pantalla de inicio: una ventana sin marco con una imagen, centrada en la pantalla, que se muestra mientras arranca la app. Dásela a `App.splash`; se queda al menos `duration` segundos, luego se abre la ventana principal y la pantalla se cierra. Ver [Pantalla de inicio](/pyzed/es/packaging/build/#pantalla-de-inicio).",
        "params": {
            "image": "Ruta a la imagen (PNG, JPEG...) o sus bytes.",
            "duration": "Segundos que se queda, como mínimo.",
            "size": "Tamaño de la ventana; por defecto, el de la imagen, reducido para caber en 900 × 600.",
            "text": "Texto escrito sobre la parte inferior de la imagen (por ejemplo `\"Cargando…\"`).",
            "color": "Color del texto.",
            "background": "Color detrás de la imagen (para imágenes con transparencia).",
            "title": "Título de la ventana (lo muestra la barra de tareas).",
            "icon": "Icono de la ventana.",
        },
        "example": """
            class Shop(pz.App):
                splash = pz.Splash("assets/splash.png", duration=1.5, text="Cargando…")
        """,
    },
    "pyzed.Rendering": {
        "desc": "Cómo dibuja la app sus ventanas: en la GPU o en la CPU, con qué API gráfica y qué GPU, vsync, antialiasing y límites de frames por segundo. Cada campo es `\"auto\"` por defecto (decide Pyzed). Dásela a `App.rendering`, o pon las mismas claves en `[tool.pyzed.rendering]` del `pyproject.toml` del proyecto, que leen `pz.run`, el diseñador y `pyzed build`. Ver [Renderizado](/pyzed/es/editor/settings/#renderizado).",
        "params": {
            "renderer": "`\"auto\"`, `\"gpu\"` (la necesitan los shaders) o `\"cpu\"` (tiny-skia: arranca antes, menos memoria, funciona en todas partes).",
            "gpu_api": "`\"auto\"`, `\"vulkan\"`, `\"metal\"`, `\"dx12\"` o `\"gl\"`.",
            "power": "`\"auto\"`, `\"high\"` (la GPU dedicada) o `\"low\"` (la integrada, ahorra batería).",
            "vsync": "`\"auto\"`, `\"on\"` (sin cortes) u `\"off\"` (dibuja lo más rápido posible).",
            "present": "Cómo llegan los frames a la pantalla, por encima de `vsync`: `\"auto\"`, `\"fifo\"` (menos consumo), `\"fifo_relaxed\"`, `\"mailbox\"` (poca latencia sin cortes) o `\"immediate\"` (la menor latencia, puede cortar).",
            "antialiasing": "Bordes de dibujos de canvas, gráficos y curvas: `\"auto\"` (4x), `\"off\"`, `\"2x\"`, `\"4x\"`, `\"8x\"` o `\"16x\"`.",
            "frame_latency": "Frames que la GPU puede preparar por adelantado: `\"auto\"` (1, responde antes), `\"1\"`, `\"2\"` o `\"3\"`.",
            "memory": "`\"auto\"` (poca), `\"low\"` o `\"performance\"`: cómo reserva memoria el renderizador de GPU.",
            "gpu": "Parte del nombre de la GPU a usar (`\"nvidia\"`, `\"intel\"`); `\"\"` deja decidir a `power`.",
            "max_fps": "Los frames por segundo máximos de las animaciones (`0` sigue a la pantalla). La entrada y el contenido nuevo se dibujan al momento.",
            "background_fps": "Lo mismo para ventanas sin el foco: `0` pausa sus animaciones, `None` usa `max_fps`.",
        },
        "example": """
            class Game(pz.App):
                rendering = pz.Rendering(renderer="gpu", vsync="off")

            class Kiosco(pz.App):
                rendering = pz.Rendering(max_fps=30, background_fps=0, antialiasing="off")
        """,
    },
    "pyzed.safe_area": {
        "desc": "Las partes de la pantalla que dibuja el sistema, en píxeles lógicos: `(arriba, derecha, abajo, izquierda)`. En Android: las barras de estado y de navegación, el recorte de la cámara y el teclado en pantalla mientras está abierto; ceros en escritorio. Las ventanas las dejan libres salvo con `safe_area = False`.",
    },
    "pyzed.monitors": {
        "desc": "Las pantallas conectadas como lista de `pz.Monitor`: `index`, `name`, `x`, `y`, `width`, `height` (píxeles lógicos en el escritorio), `scale`, `refresh_rate` en hercios y `primary`. Se lee al abrir una ventana (vacía antes de la primera) y con `Command.list_monitors`.",
        "example": """
            class Trasera(pz.Window):
                monitor = 1
                fullscreen = True

            def on_start(self):
                if len(pz.monitors()) > 1:
                    return Trasera().open()
        """,
    },
    "pyzed.Monitor": {
        "desc": "Una pantalla de `pz.monitors()`. `size` y `position` dan `(ancho, alto)` y `(x, y)`.",
        "no_signature": True,
    },
    "pyzed.Device": {
        "desc": "Un perfil de dispositivo: cómo se usa (táctil, puntero, flechas) y cómo se dibuja en él (escala, tamaño de diseño, calidad). Pyzed completa las opciones de ventana y de renderizado que la app deja por defecto. Ver [Dispositivos](/pyzed/es/guides/devices/).",
        "params": {
            "name": "Su nombre, para `pz.media(\"device: ...\")`.",
            "touch": "Se toca más de lo que se hace clic: `pz.media(\"pointer: coarse\")` es verdadero.",
            "pointer": "`False` oculta el puntero sobre las ventanas.",
            "kiosk": "La ventana principal se abre como quiosco.",
            "fullscreen": "La ventana principal se abre a pantalla completa.",
            "arrow_focus": "Las flechas mueven el foco.",
            "scale": "Escala de la interfaz de las ventanas que dejan `scale` en 1.",
            "min_target": "El control más pequeño cómodo en píxeles lógicos.",
            "design_size": "El tamaño de ventana para el que se diseñó la app.",
            "stretch": '`"expand"`, `"fit"` o `"none"`.',
            "quality": '`"high"`, `"medium"` o `"low"`: valores de renderizado.',
            "reduced_motion": "`True` apaga las animaciones, `None` sigue al sistema.",
            "rendering": "Campos de `pz.Rendering` encima del nivel de calidad.",
        },
        "example": """
            class Panel(pz.App):
                device = pz.Device("panel", touch=True, kiosk=True, quality="low")
        """,
    },
    "pyzed.device": {
        "desc": "El perfil de dispositivo con el que corre la app (`desktop` antes de que `pz.run` elija uno).",
        "example": """
            if pz.device().touch:
                padding = 20
        """,
    },
    "pyzed.set_device": {
        "desc": "Usa un perfil desde ahora (un nombre o un `pz.Device`; `None` vuelve a elegir como hace `pz.run`) y lo devuelve.",
        "params": {"choice": "El nombre de un perfil o un `pz.Device`."},
    },
    "pyzed.background": {
        "desc": "Hace que una función devuelva un comando que la ejecuta fuera del hilo de la interfaz: en un hilo aparte (un `async def` en el bucle asyncio de Pyzed) o, con `process=True`, en otro proceso. El resultado llega a `then` en el hilo de la interfaz. Ver [Fuera del hilo de la interfaz](/pyzed/es/guides/async/#fuera-del-hilo-de-la-interfaz-pzbackground).",
        "params": {
            "function": "La función (como `@pz.background` o `@pz.background(...)`).",
            "then": "Un callable, o el nombre de un método del mismo objeto, que recibe el resultado (cada valor de un generador); sin él el resultado va a `update`.",
            "latest": "`True` entrega solo el resultado de la llamada más nueva (búsquedas mientras se escribe).",
            "process": "`True` la ejecuta en un proceso aparte, para Python puro que exprime la CPU: una función del nivel superior de un módulo, con argumentos y resultado serializables con pickle.",
        },
        "example": """
            @pz.background(then="mostrar", latest=True)
            def buscar(self, texto):
                return base.buscar(texto)
        """,
    },
    "pyzed.renderer_info": {
        "desc": "La GPU y la API gráfica que dibujan las ventanas, como `(\"NVIDIA GeForce RTX 4060\", \"Vulkan\")`, o `(\"CPU\", \"tiny-skia\")` con el renderizador de CPU; `None` hasta que se abre la primera ventana.",
        "example": """
            def on_start(self):
                print(pz.renderer_info())
        """,
    },
})
_section("app", "Async y suscripciones", {
    "pyzed.every": {
        "desc": "Una suscripción que envía `message` a `update` cada `seconds` segundos (como `time::every` de Iced). Si `message` es un callable, se llama. Devuélvela desde `subscriptions()`.",
        "params": {"seconds": "Intervalo en segundos (mayor que 0)."},
        "example": """
            def subscriptions(self):
                return [pz.every(1, "tick")] if self.running else []
        """,
    },
    "pyzed.listen": {
        "desc": "Una suscripción que ejecuta `function()` (un generador o generador async) mientras esté activa y envía cada valor que produce a `update`. Ideal para websockets y streams.",
        "params": {"function": "Función generadora (normal o `async def`)."},
        "example": """
            async def feed():
                async for message in websocket:
                    yield message

            def subscriptions(self):
                return [pz.listen(feed)]
        """,
    },
    "pyzed.frames": {
        "desc": "Una suscripción que llama a `callback(dt)` una vez por fotograma (sincronizada con la pantalla, normalmente 60 veces por segundo), con `dt` los segundos desde el fotograma anterior (como mucho 0,25). Pensada para juegos y simulaciones: mueve las cosas `velocidad * dt`. Ver [Crear videojuegos](/pyzed/es/games/).",
        "params": {"callback": "Callable que recibe `dt` (un `float`).",
                   "max_fps": "Tasa máxima donde la pantalla no espera a la sincronización vertical (renderizado por software). 240 por defecto."},
        "example": """
            def subscriptions(self):
                return [] if self.paused else [pz.frames(self.tick)]

            def tick(self, dt):
                self.x += game.axis("left", "right") * 300 * dt
        """,
    },
    "pyzed.pressed": {
        "desc": "Las teclas pulsadas ahora mismo, como un `frozenset` de nombres sin modificadores (`\"left\"`, `\"space\"`, `\"a\"`…). Vacío si no hay ventana abierta. Consúltalo en cada fotograma para movimiento continuo; `on_key` es para pulsaciones puntuales.",
    },
    "pyzed.is_pressed": {
        "desc": "Si alguna de `keys` está pulsada. `held` sustituye a `pressed()` (útil en tests).",
        "params": {"keys": "Nombres de teclas, como `\"left\"`, `\"a\"`.", "held": "Conjunto opcional de teclas en lugar de `pressed()`."},
        "example": """
            if pz.is_pressed("space") and self.cooldown <= 0:
                self.fire()
        """,
    },
    "pyzed.Subscription": {"desc": "Lo que devuelven `every` y `listen`. Se identifica por su `key`: mientras `subscriptions()` siga devolviendo una con la misma clave, sigue en marcha; cuando desaparece, se detiene.", "no_signature": True},
    "pyzed.spawn": {
        "desc": "Programa una corrutina en el loop de asyncio de Pyzed sin esperar su resultado y devuelve un `concurrent.futures.Future`. Para recibir el resultado en la interfaz, devuelve la corrutina desde `update` o usa `Command.perform`.",
        "params": {"awaitable": "La corrutina."},
    },
    "pyzed.asyncio_loop": {"desc": "El loop de asyncio (en un hilo en segundo plano) donde Pyzed ejecuta todas las corrutinas. Se arranca al usarlo por primera vez."},
})

# -- Command ---------------------------------------------------------------------
_win = "La ventana (`pz.Window`). Sin ella, la que produjo el mensaje."
_page("command")["sections"][0][1].update({
    "pyzed.Command.scroll_to": {
        "desc": "Desplaza el `scrollable` con ese `id` a una posición absoluta en píxeles.",
        "params": {"id": "El `id` del scrollable.", "x": "Desplazamiento horizontal.", "y": "Desplazamiento vertical."},
    },
    "pyzed.Command.copy": {"desc": "Copia `text` al portapapeles del sistema.", "params": {"text": "El texto."}},
    "pyzed.Command.paste": {"desc": "Lee el portapapeles y llama a `then(texto)` (cadena vacía si está vacío).", "params": {"then": "Callable que recibe el texto."}},
    "pyzed.Command.paste_image": {"desc": "Lee una imagen del portapapeles (una captura, una imagen copiada) y llama a `then(png)` con sus bytes PNG, o a `then(None)` si el portapapeles no tiene una imagen.", "params": {"then": "Callable que recibe los bytes PNG o `None`."}},
    "pyzed.Command.capture_window": {"desc": "Captura lo que muestra la ventana y llama a `then(png)` con sus bytes PNG (`then(None)` si no se pudo capturar). La app vuelve a dibujar la ventana en una imagen, así que funciona igual en todos los sistemas, aunque otras ventanas la tapen.", "params": {"then": "Callable que recibe los bytes PNG o `None`.", "window": "La ventana (por defecto, la actual)."}},
    "pyzed.Command.pick_files": {"desc": "Abre el diálogo de archivos del sistema y llama a `then(rutas)` con las rutas elegidas (una lista vacía si se cancela).", "params": {"then": "Callable que recibe la lista de rutas.", "title": "El título del diálogo.", "filters": "Una lista de pares `(nombre, extensiones)`, como `[(\"Imágenes\", [\"png\", \"jpg\"])]`.", "directory": "La carpeta en la que se abre.", "multiple": "`False` elige un solo archivo.", "folder": "`True` elige carpetas en vez de archivos."}},
})
_page("command")["sections"][0][1]["pyzed.Command.perform"]["desc"] = (
    "Ejecuta `function()` en segundo plano y entrega el resultado a `then(resultado)` en el hilo de la "
    "interfaz. `function` puede ser normal (corre en un hilo) o `async def` (corre en el loop de asyncio de "
    "Pyzed). Si devuelve un generador (normal o async), `then` se llama con cada valor. También acepta una "
    "corrutina o un generador ya creados (`fetch(url)` en lugar de `fetch`). Sin `then`, los resultados van a "
    "`update`. Si `function` lanza, se imprime el error."
)
_section("command", "Ventanas y portapapeles", {
    "pyzed.Command.open_window": {"desc": "Abre una ventana nueva para esa instancia de `pz.Window`.", "params": {"window": "La ventana."}},
    "pyzed.Command.close_window": {"desc": "Cierra la ventana.", "params": {"window": _win}},
    "pyzed.Command.drag_window": {"desc": "Empieza a mover la ventana con el ratón (úsalo al pulsar una barra de título propia).", "params": {"window": _win}},
    "pyzed.Command.minimize_window": {"desc": "Minimiza la ventana.", "params": {"window": _win}},
    "pyzed.Command.toggle_maximize_window": {"desc": "Maximiza la ventana o la restaura si ya lo está.", "params": {"window": _win}},
    "pyzed.Command.maximize_window": {"desc": "Maximiza la ventana, o la restaura con `maximized=False`.", "params": {"maximized": "`False` la restaura.", "window": _win}},
    "pyzed.Command.drag_resize_window": {"desc": "Empieza a cambiar el tamaño de la ventana con el ratón desde un borde o una esquina (para ventanas sin decoraciones del sistema; `ui.window_frame` y `pz.window_edges` ya lo hacen).", "params": {"direction": '`"n"`, `"s"`, `"e"`, `"w"`, `"ne"`, `"nw"`, `"se"` o `"sw"`.', "window": _win}},
    "pyzed.Command.show_window_menu": {"desc": "Muestra el menú de ventana del sistema (mover, tamaño, cerrar…) bajo el puntero. Solo Windows tiene uno.", "params": {"window": _win}},
    "pyzed.Command.set_fullscreen": {"desc": "Pone o quita la pantalla completa, en la pantalla que elijas y quizá exclusiva. Ver [Pantallas y quioscos](/pyzed/es/guides/windows/#pantallas-y-quioscos).", "params": {"fullscreen": "`True` para pantalla completa, `False` vuelve a ventana.", "window": _win, "monitor": "Un índice de `pz.monitors()`; `None` deja la pantalla actual.", "exclusive": "`True` toma la pantalla con su propio modo de vídeo (menos latencia en Windows y X11; Wayland se queda con una ventana sin bordes)."}},
    "pyzed.Command.set_window_level": {"desc": "Mantiene la ventana sobre o bajo las demás.", "params": {"level": '`"top"`, `"bottom"` o `"normal"`.', "window": _win}},
    "pyzed.Command.hide_cursor": {"desc": "Oculta el puntero sobre la ventana pida lo que pida cada widget (paneles táctiles, quioscos).", "params": {"hidden": "`False` lo vuelve a mostrar.", "window": _win}},
    "pyzed.Command.list_monitors": {"desc": "Pide al sistema sus pantallas y llama a `then(monitores)` con una lista de `pz.Monitor` (también la guarda para `pz.monitors()`).", "params": {"then": "Se llama con la lista."}},
    "pyzed.Command.resize_window": {"desc": "Cambia el tamaño de la ventana (píxeles lógicos).", "params": {"width": "Ancho.", "height": "Alto.", "window": _win}},
    "pyzed.Command.move_window": {"desc": "Mueve la ventana a una posición de la pantalla.", "params": {"x": "Posición horizontal.", "y": "Posición vertical.", "window": _win}},
    "pyzed.Command.focus_window": {"desc": "Trae la ventana al frente y le da el foco.", "params": {"window": _win}},
})

# -- Widgets ----------------------------------------------------------------------
_w = _page("widgets")["sections"]
dict(_w)["Layout"].update({
    "pyzed.grid": {
        "desc": "Coloca los hijos en una rejilla. Con `columns=3` las columnas son iguales (o `max_width` mete tantas como quepan). Con listas de pistas (`columns=[200, \"1fr\", \"auto\"]`, `rows=...`) funciona como un grid de CSS: los números son píxeles, `\"auto\"` se ajusta al contenido y `\"<n>fr\"` reparte el espacio que sobra. Envuelve los hijos en `pz.cell` para colocarlos y hacer que ocupen varias celdas; el resto llena las celdas libres fila a fila. Ver [Layout](/pyzed/es/guides/layout/#rejillas).",
        "params": {
            "columns": "Número de columnas iguales, o pistas: una lista (`[200, \"1fr\", \"auto\"]`) o un texto (`\"200 1fr auto\"`).",
            "rows": "Pistas de las filas, como `columns`. Las filas que no están en la lista son `\"auto\"`.",
            "spacing": "Espacio entre celdas.", "row_spacing": "Espacio entre filas, si es distinto.",
            "height": "Con `columns=<int>`: alto de cada fila. Con pistas: alto de la rejilla.",
            "width": "Con `columns=<int>`: píxeles. Con pistas: ancho de la rejilla (por defecto `\"fill\"`).",
            "aspect_ratio": "Mantiene las celdas en esta proporción ancho/alto (solo con `columns=<int>`).",
            "max_width": "Mete tantas columnas de como mucho este ancho como quepan (solo con `columns=<int>`).",
            "padding": "Espacio alrededor de las celdas.",
            "align_x": "Alineación horizontal de cada elemento en su celda: `\"start\"`, `\"center\"`, `\"end\"`.",
            "align_y": "Alineación vertical de cada elemento en su celda.",
        },
        "example": """
            pz.grid([pz.cell(header, column=0, row=0, column_span=2), sidebar, content],
                    columns=[200, "1fr"], rows=[48, "1fr"], spacing=8, height="fill")
        """,
    },
    "pyzed.cell": {
        "desc": "Coloca un hijo en una rejilla con pistas: su columna y fila (desde 0) y cuántas ocupa. Los hijos sin celda llenan las celdas libres fila a fila. Fuera de una rejilla es solo el hijo.",
        "params": {
            "content": "El widget.", "column": "Índice de columna (desde 0).", "row": "Índice de fila (desde 0).",
            "column_span": "Columnas que ocupa.", "row_span": "Filas que ocupa.",
            "align_x": "Alineación horizontal en la celda.", "align_y": "Alineación vertical en la celda.",
        },
        "example": 'pz.cell(ui.button("Guardar"), column=2, row=3, align_x="end")',
    },
    "pyzed.box": {
        "desc": "Un contenedor para cualquier cosa, como un `div` de HTML: coloca sus hijos (`display` `\"block\"`, `\"flex\"`, `\"grid\"` o `\"stack\"`) y acepta todas las propiedades de estilo, clases de la hoja de estilo y un id. Los hijos con `position=\"absolute\"` se colocan con `top`/`right`/`bottom`/`left` por encima del resto. Ver [Cajas](/pyzed/es/guides/layout/#cajas).",
        "params": {
            "children": "Los widgets, uno a uno o en listas. `None` y `False` se ignoran.",
            "display": "`\"block\"` (uno debajo de otro, tan anchos como la caja), `\"flex\"`, `\"grid\"` o `\"stack\"`.",
            "direction": "Con `display=\"flex\"`: `\"row\"` o `\"column\"`.",
            "gap": "Espacio entre hijos.", "wrap": "En filas `\"flex\"`: pasa a nuevas líneas.",
            "justify": "Con `\"flex\"`: `\"start\"`, `\"center\"`, `\"end\"`, `\"between\"`, `\"around\"` o `\"evenly\"`.",
            "align": "`\"start\"`, `\"center\"`, `\"end\"` o `\"stretch\"` (por defecto en `\"block\"`).",
            "columns": "Con `\"grid\"`: un número de columnas iguales o pistas (`\"200 1fr auto\"`).",
            "rows": "Con `\"grid\"`: pistas de filas.",
            "overflow": "`\"visible\"`, `\"hidden\"`, `\"scroll\"`, `\"scroll_x\"` o `\"scroll_y\"`.",
            "class_": "Clases de la hoja de estilo (`\"card selected\"` o una lista).", "id": "El id para las reglas `#id`.",
            "style": "Un `pz.Style`, dict o nombre de estilo.", "props": "Propiedades de estilo, encima del resto.",
        },
        "example": 'pz.box(title, pz.box(cancel, save, display="flex", justify="end", gap=8), class_="card", gap=12)',
    },
    "pyzed.flex": {
        "desc": "Coloca los hijos a lo largo de un eje, como flexbox de CSS, con `justify` en el eje principal y `align` en el transversal. Usa `pz.flex_item` para que un hijo crezca o tenga un tamaño fijo.",
        "params": {
            "children": "Los widgets, o `pz.flex_item(...)` para hijos con su propio tamaño.",
            "direction": "`\"row\"` o `\"column\"`.",
            "justify": "`\"start\"`, `\"center\"`, `\"end\"`, `\"between\"`, `\"around\"` o `\"evenly\"`. No tiene efecto si algún hijo crece.",
            "align": "Alineación transversal: `\"start\"`, `\"center\"` o `\"end\"`.",
            "gap": "Espacio entre hijos.", "wrap": "Pasa a nuevas líneas (solo filas con `justify=\"start\"`).",
            "padding": "Espacio alrededor de los hijos.", "width": "Ancho.", "height": "Alto.",
        },
        "example": 'pz.flex([logo, titulo, pz.flex_item(buscador, grow=1), avatar], justify="between", align="center", gap=8)',
    },
    "pyzed.flex_item": {
        "desc": "Da tamaño a un hijo de `pz.flex`.",
        "params": {
            "content": "El widget.", "grow": "Parte del espacio libre en el eje principal (`0` mantiene su tamaño natural).",
            "basis": "Un tamaño fijo en píxeles en el eje principal, en lugar de crecer.", "align": "Alineación transversal de este hijo.",
        },
    },
    "pyzed.anchor": {
        "desc": "Coloca un hijo de `pz.anchor_layout` en `x`, `y` con `width` y `height` (en el tamaño de diseño de la disposición) y dice cómo sigue a un cambio de tamaño.",
        "params": {
            "content": "El widget.", "x": "Borde izquierdo en el tamaño de diseño.", "y": "Borde superior en el tamaño de diseño.",
            "width": "Ancho en el tamaño de diseño.", "height": "Alto en el tamaño de diseño.",
            "anchor": "Un preset de `pyzed.anchors.PRESETS` (`\"top_right\"`, `\"bottom_wide\"`, `\"center\"`, `\"full\"`...), palabras (`\"left right bottom\"`) o una tupla de bordes.",
            "min_width": "Ancho mínimo al estirarse (`0`: sin límite).", "min_height": "Alto mínimo al estirarse.",
            "max_width": "Ancho máximo al estirarse (`0`: sin límite).", "max_height": "Alto máximo al estirarse.",
            "pivot": "`(x, y)` de `0` a `1`: el punto que queda fijo cuando un límite lo frena, y alrededor del que gira `rotate`.",
            "rotate": "Grados en sentido horario.",
        },
        "example": 'pz.anchor(ui.button("Cerrar", on_close), x=284, y=252, width=100, height=32, anchor="bottom_right")',
    },
    "pyzed.anchor_layout": {
        "desc": "Coloca libremente hijos hechos con `pz.anchor`, como un formulario diseñado: al cambiar de tamaño, cada hijo mantiene su distancia a los bordes a los que está anclado, se estira entre bordes opuestos y se queda centrado en los demás casos. Los últimos hijos se dibujan encima. Ver [Disposiciones ancladas](/pyzed/es/guides/layout/#disposiciones-ancladas).",
        "params": {"children": "Hijos hechos con `pz.anchor(...)` (`None` se ignora).",
                   "design": "`(ancho, alto)` en el que se colocaron los hijos; por defecto, el más pequeño que los contiene.",
                   "width": "Ancho.", "height": "Alto."},
        "example": """
            pz.anchor_layout([
                pz.anchor(ui.heading("Informe"), x=16, y=12, width=368, height=28, anchor="top_wide"),
                pz.anchor(ui.button("Cerrar", on_close), x=284, y=252, width=100, height=32, anchor="bottom_right"),
            ], design=(400, 300))
        """,
    },
    "pyzed.anchors.place": {
        "desc": "Dónde va una caja diseñada en un padre de tamaño `design` dentro de un padre de tamaño `actual`, siguiendo su anclaje, con límites de tamaño y un pivote. La cuenta detrás de `pz.anchor_layout` y de los formularios diseñados.",
        "params": {"rect": "`(x, y, ancho, alto)` en el tamaño de diseño.", "anchor": "Un preset, palabras o bordes.",
                   "design": "El tamaño de diseño del padre.", "actual": "El tamaño actual del padre.",
                   "min_size": "Límites inferiores `(ancho, alto)` (`0`: ninguno).", "max_size": "Límites superiores `(ancho, alto)` (`0`: ninguno).",
                   "pivot": "El punto que queda fijo cuando un límite frena el estiramiento."},
        "example": 'anchors.place((20, 20, 100, 30), "top_right", design=(400, 300), actual=(600, 300))  # (220, 20, 100, 30)',
    },
    "pyzed.anchors.PRESETS": {"desc": "Los 16 presets de anclaje por nombre (`top_left`, `top_center`, `top_right`, `top_wide`, `center_left`, `center`, `center_right`, `center_wide`, `bottom_left`, `bottom_center`, `bottom_right`, `bottom_wide`, `left_tall`, `center_tall`, `right_tall`, `full`), cada uno con la tupla de bordes a los que ancla.", "no_signature": True},
    "pyzed.anchors.edges": {"desc": "Los bordes de un anclaje dado como nombre de preset, palabras o bordes. Lanza `ValueError` con cualquier otra cosa.", "params": {"anchor": "Lo que se lee."}},
    "pyzed.anchors.preset_of": {"desc": "El nombre del preset que corresponde a un conjunto de bordes (todo conjunto es uno de los 16).", "params": {"edges": "Bordes."}},
    "pyzed.anchors.preset": {"desc": "El preset colocado `horizontal` (`left`, `center`, `right`, `wide`) y `vertical` (`top`, `center`, `bottom`, `tall`).", "params": {"horizontal": "Colocación en el eje x.", "vertical": "Colocación en el eje y."}},
    "pyzed.anchors.axes": {"desc": "La colocación `(horizontal, vertical)` de un conjunto de bordes, como `(\"right\", \"top\")`.", "params": {"edges": "Bordes."}},
    "pyzed.anchors.snap_to": {"desc": "Una caja movida (y redimensionada en los ejes estirados) adonde apunta un anclaje: contra los bordes anclados, centrada o llenando el padre, a `margin` píxeles.", "params": {"anchor": "Un preset, palabras o bordes.", "rect": "La caja.", "parent": "El tamaño del padre.", "margin": "Distancia a los bordes."}},
    "pyzed.anchors.offsets": {"desc": "Las distancias `(izquierda, arriba, derecha, abajo)` de cada lado del padre a una caja.", "params": {"rect": "La caja.", "parent": "El tamaño del padre."}},
    "pyzed.anchors.pivot_offset": {"desc": "La traslación que hace que una rotación y una escala (que giran alrededor del centro de la caja) giren alrededor de `pivot`.", "params": {"size": "El tamaño de la caja.", "pivot": "`(x, y)` de `0` a `1`.", "rotate": "Grados en sentido horario.", "scale": "Factor de escala."}},
    "pyzed.focus_group": {
        "desc": "Deja que las flechas muevan el foco entre los botones de `content`, que juntos son una sola parada de Tab: ↑ y ↓ (← y → con `axis=\"horizontal\"`), Inicio, Fin y, en vertical, las primeras letras de una opción. Tab entra por el `current`. Lo usan `ui.menu`, `ui.table` y `ui.tab_bar`.",
        "params": {
            "content": "Una fila, columna o cuadrícula con botones.",
            "axis": "`\"vertical\"` u `\"horizontal\"`.",
            "current": "Índice del botón por el que entra Tab (el elegido).",
        },
        "example": 'pz.focus_group(pz.row([pz.button(name, lambda n=name: self.show(n)) for name in NAMES]), axis="horizontal", current=2)',
    },
    "pyzed.autofocus": {
        "desc": "Da el foco del teclado al primer campo de `content` cuando aparece y cada vez que `when` pasa a ser verdadero: un buscador que se abre, un nombre que se edita. En un diálogo elige el campo que empieza con el foco.",
        "params": {
            "content": "Lo que contiene el campo.",
            "when": "Si pide el foco.",
        },
        "example": 'pz.autofocus(ui.input(self.name, self.rename))',
    },
    "pyzed.scroll_into_view": {
        "desc": "Lleva `content` a la vista cuando aparece y cada vez que `when` pasa a ser verdadero: los `scrollable` que lo rodean se mueven lo justo para mostrarlo.",
        "params": {
            "content": "Lo que hay que mostrar.",
            "when": "Si pide verse (es el elegido).",
        },
        "example": 'pz.scroll_into_view(row, when=item.id == self.selected)',
    },
    "pyzed.focusable": {
        "desc": "Deja que cualquier widget tome el foco del teclado como un campo de texto: un clic o Tab lo enfocan (`Command.focus(id)` también) y, mientras lo tiene, las combinaciones de `keys` llaman a `on_key(combo)` en vez de llegar al `on_key` de la app. Al usar el teclado sobre él se dibuja un anillo alrededor. Los interruptores, casillas, deslizadores, segmentados y grupos de radios de la librería lo usan.",
        "params": {
            "content": "El control.",
            "on_key": "Se llama con la combinación (`\"space\"`, `\"shift-right\"`…) de cada tecla de `keys` pulsada mientras tiene el foco. `None` deja `content` sin foco.",
            "keys": "Las combinaciones que toma (por defecto Espacio, Enter, las flechas, Inicio y Fin); `\"*\"` toma todas. Tab queda libre para mover el foco.",
            "ring_color": "Color del anillo de foco (ninguno por defecto).",
            "ring_radius": "Radio de las esquinas del anillo.",
            "ring_offset": "Píxeles entre el control y el anillo.",
            "tab_index": "Su lugar (y el de cada campo que contiene) en el orden en que Tab mueve el foco: primero los números más bajos y después los campos sin número, en el orden en que se dibujan. Funciona también sin `on_key`.",
            "on_escape": "Mensaje o función para Escape mientras el foco está dentro. Sin `on_key` sirve para cualquier cosa con campos o botones.",
        },
        "example": 'pz.focusable(estrellas, lambda combo: self.puntuar(+1 if combo == "right" else -1), keys=["left", "right"], ring_color="#528bff")',
    },
    "pyzed.window_edges": {
        "desc": "Envuelve la vista entera de una ventana sin decoraciones del sistema para que pulsar cerca de sus bordes cambie el tamaño de la ventana (las esquinas ocupan el doble). `ui.window_frame` ya lo usa.",
        "params": {"content": "La vista entera de la ventana.", "border": "Ancho en píxeles de la zona que redimensiona.", "enabled": "`False` lo desactiva (para una ventana maximizada)."},
        "example": "pz.window_edges(view, enabled=not self.window_maximized)",
    },
    "pyzed.resizable": {
        "desc": "Un panel cuyo borde `edge` se arrastra para cambiar su tamaño. Conserva el tamaño al que lo arrastra el usuario; `on_resize(size)` se llama al terminar de arrastrar para que puedas guardarlo. Si `size` cambia después, vuelve a ese valor.",
        "params": {
            "content": "El contenido del panel.",
            "edge": "El borde con el asa: `\"right\"` (una barra lateral izquierda), `\"left\"`, `\"top\"` (un panel inferior) o `\"bottom\"`.",
            "size": "Ancho inicial (alto con los bordes top/bottom).",
            "min_size": "Tamaño mínimo.", "max_size": "Tamaño máximo.",
            "on_resize": "Se llama con el nuevo tamaño al terminar de arrastrar.",
            "color": "Color de la línea.", "hover_color": "Color de la línea al pasar el ratón o arrastrar.",
            "thickness": "Grosor de la línea.", "handle": "Ancho de la zona que se puede agarrar.",
            "width": "Ancho con los bordes top/bottom.", "height": "Alto con los bordes left/right.",
        },
        "example": 'pz.row([pz.resizable(barra, edge="right", size=240, on_resize=self.guardar_ancho), editor])',
    },
    "pyzed.split": {
        "desc": "Dos paneles con un divisor que se arrastra. Para el estilo del tema usa `ui.split`.",
        "params": {
            "first": "Primer panel.", "second": "Segundo panel.",
            "ratio": "Proporción del primer panel (0–1). El divisor conserva la proporción a la que lo arrastra el usuario hasta que esto cambia.",
            "on_resize": "Callable que recibe la nueva proporción mientras se arrastra.",
            "vertical": "Apila los paneles arriba/abajo.",
            "min_size": "Tamaño mínimo del primer panel.", "min_size_second": "Tamaño mínimo del segundo panel.",
            "color": "Color del divisor.", "hover_color": "Color del divisor al pasar el ratón o arrastrar.",
            "thickness": "Grosor de la línea.",
        },
    },
    "pyzed.pin": {
        "desc": "Coloca `content` en `(x, y)` dentro de una caja. Úsalo en un `stack` para posicionar popovers y menús contextuales.",
        "params": {"x": "Posición horizontal.", "y": "Posición vertical."},
    },
    "pyzed.responsive": {
        "desc": "Construye su contenido con `function(ancho, alto)` usando el espacio realmente disponible, para que el layout se adapte (por ejemplo, ocultar una barra lateral si la ventana es estrecha).",
        "params": {"function": "Función que recibe `(ancho, alto)` y devuelve un widget."},
    },
})
_section("widgets", "Imágenes y contenido", {
    "pyzed.image": {
        "desc": "Una imagen de mapa de bits (PNG, JPEG, GIF, BMP, WebP…) desde una ruta o `bytes`, o píxeles RGBA crudos.",
        "params": {"radius": "Radio de las esquinas.", "scale": "Escala.", "size": "`(ancho, alto)` cuando `source` son píxeles RGBA crudos.", "background": "Decodificar en un hilo aparte: `None` (por defecto) lo hace con archivos desde 256 KB, `True` siempre, `False` nunca. Hasta que esté lista la imagen no muestra nada, así que dale `width` y `height` para conservar su espacio."},
        "example": 'pz.image("foto.jpg", width=320, content_fit="cover", radius=8)',
    },
    "pyzed.image_viewer": {
        "desc": "Una imagen que se puede desplazar (arrastrando) y ampliar (rueda del ratón), como el visor de Iced.",
        "params": {"min_scale": "Zoom mínimo.", "max_scale": "Zoom máximo.", "scale_step": "Cuánto cambia el zoom por paso de rueda.", "size": "`(ancho, alto)` para píxeles RGBA crudos."},
    },
    "pyzed.markdown": {
        "desc": "Renderiza Markdown (títulos, listas, bloques de código, citas, tablas, enlaces…). Para los colores del tema usa `ui.markdown`.",
        "params": {"source": "El texto Markdown.", "link_color": "Color de los enlaces.", "code_color": "Color del código.", "code_bg": "Fondo del código.", "on_link": "Callable que recibe la URL al pulsar un enlace.", "selectable": "`True` deja seleccionar el texto con el ratón (arrastrar, doble clic en una palabra, triple clic en un bloque) y copiarlo con Ctrl+C. Una cadena nombra un grupo de selección: los textos y el Markdown de un mismo grupo forman una sola selección, en el orden en que se dibujan (las líneas de un log, los mensajes de un chat).", "selection_color": "Color detrás del texto seleccionado."},
    },
    "pyzed.rich_text": {
        "desc": "Texto hecho de fragmentos con estilos distintos. Los textos sueltos son fragmentos sin estilo.",
        "params": {"spans": "Lista de `span(...)` o textos.", "line_height": "Alto de línea."},
        "example": 'pz.rich_text(["Pulsa ", pz.span("aquí", color="#74ade8", underline=True, link=self.abrir), " para abrir."])',
    },
    "pyzed.span": {
        "desc": "Un fragmento con estilo para `rich_text`. Con `link`, al pulsarlo se envía (o se llama) ese valor.",
        "params": {"text": "El texto.", "radius": "Radio del fondo.", "underline": "Subrayado.", "strikethrough": "Tachado.", "link": "Mensaje o callable al pulsarlo."},
    },
    "pyzed.Span": {"desc": "El tipo de los fragmentos que crea `pz.span`.", "no_signature": True},
    "pyzed.qr_code": {
        "desc": "Un código QR que codifica `data`.",
        "params": {"data": "El texto o URL a codificar.", "cell_size": "Tamaño de cada módulo en píxeles."},
    },
    "pyzed.shader": {
        "desc": "Un widget que pinta la GPU con tu función WGSL `fn shade(uv, px, size, time) -> vec4<f32>`, que devuelve el color de cada píxel, o con un grafo de shader hecho de nodos (una ruta `.pzshad` o un `Graph` o `Shader` de [`pyzed.shading`](/pyzed/es/reference/shading/)). Cada entrada de `uniforms` se convierte en una función con su nombre (`{\"speed\": 2}` -> `speed()`); `mouse()` da la posición del puntero. Sin GPU el widget muestra `fallback`. Lanza `ValueError` con el mensaje del compilador si el código no es válido. Ver la guía de [shaders](/pyzed/es/shading/shaders/).",
        "params": {
            "code": "Código WGSL que define `shade` (y las funciones auxiliares que quieras), o una ruta `.pzshad`, un `Graph` o un `Shader`.",
            "uniforms": "Hasta 32 valores con nombre: un número, de 2 a 4 números o un color. Con un `.pzshad`, las variables mutables del shader por nombre.",
            "textures": "Hasta 8 imágenes, `{nombre: ruta}`: cada una se convierte en `nombre(uv)`, el color de la imagen en `uv`.",
            "width": "Ancho (`\"fill\"` por defecto).",
            "height": "Alto (`\"fill\"` por defecto).",
            "animate": "Redibuja en cada frame para que avance `time` (`True`).",
            "time": "Un `time` fijo en segundos, para un fotograma quieto.",
            "fallback": "Color o degradado que se muestra sin GPU.",
        },
    },
    "pyzed.canvas": {
        "desc": "Una superficie de dibujo 2D. `shapes` es una lista creada con [`pyzed.draw`](/pyzed/es/reference/draw/). Los callbacks del ratón reciben coordenadas relativas al canvas. Con un `id`, la geometría se cachea entre frames y solo se recalcula cuando cambian las formas. Ver la guía de [dibujo con canvas](/pyzed/es/guides/canvas/).",
        "params": {
            "shapes": "Lista de formas de `pyzed.draw` (se aceptan listas anidadas).",
            "id": "Activa la caché de geometría.",
            "on_press": "Callable que recibe `(x, y)` al pulsar.",
            "on_release": "Callable que recibe `(x, y)` al soltar.",
            "on_right_press": "Callable que recibe `(x, y)` con clic derecho.",
            "on_scroll": "Callable que recibe `(dx, dy)` en líneas al usar la rueda.",
            "cursor": "Cursor del ratón (`\"crosshair\"`, `\"pointer\"`…).",
            "spin": "Vueltas por segundo: el dibujo gira solo alrededor de su centro, sin volver a llamar a `view()` (un spinner).",
        },
    },
}, before="Interacción")
dict(_w)["Controles"].update({
    "pyzed.vertical_slider": {"desc": "Un deslizador vertical (`slider(..., vertical=True)`).", "params": {"min": "Mínimo.", "max": "Máximo.", "kwargs": "Los de `slider`."}},
    "pyzed.pick_list": {
        "desc": "Un desplegable para elegir una de `options`. `on_select(opción)` recibe la elegida. Para el desplegable con tema usa `ui.select`. Toma el foco del teclado como un campo de texto (un clic, Tab o `Command.focus(id)`) y lo mantiene después de elegir: ↑/↓ eligen la opción anterior o la siguiente sin abrirlo, Inicio/Fin la primera y la última y al escribir salta a una opción; Enter, Espacio, Alt+↓ o F4 abren el menú, donde ↑/↓ se mueven, Enter elige y Esc cierra.",
        "params": {
            "selected": "Opción actual.", "handle": "Carácter del icono de la flecha.", "handle_size": "Tamaño de la flecha.",
            "menu_height": "Alto máximo del menú.", "font": "Familia de la fuente.",
            "placeholder_color": "Color del placeholder.", "handle_color": "Color de la flecha.",
            "on_open": "Se envía al abrir el menú.", "on_close": "Se envía al cerrar el menú.",
            "menu_bg": "Fondo del menú.", "menu_color": "Texto del menú.", "menu_border_color": "Borde del menú.",
            "selected_bg": "Fondo de la opción resaltada.", "selected_color": "Texto de la opción resaltada.",
            "focus_border_color": "Color del borde mientras tiene el foco del teclado.",
        },
    },
    "pyzed.radio": {
        "desc": "Un botón de radio. Agrupa varios tú mismo (o usa `ui.radio_group`); `on_select` se envía al pulsarlo.",
        "params": {"selected": "Si está marcado.", "on_select": "Mensaje o callable al pulsarlo.", "spacing": "Separación entre el círculo y el texto."},
    },
})
dict(_w)["Interacción"]["pyzed.mouse_area"]["params"]["on_scroll"] = "Callable que recibe `(dx, dy)` en líneas al usar la rueda."
dict(_w)["Layout"]["pyzed.scrollable"]["params"]["on_scroll"] = "Callable que recibe un dict con `x`, `y`, `relative_x`, `relative_y`, `width`, `height`, `content_width` y `content_height`."
dict(_w)["Controles"]["pyzed.slider"]["params"]["on_release"] = "Se envía al soltar el tirador."

# -- UI -----------------------------------------------------------------------------
_section("ui", "Controles", {
    "pyzed.ui.select": {
        "desc": "Un desplegable con el estilo del tema. Las opciones se muestran con `str()`, así que sirven textos, enums, dataclasses o modelos de base de datos; `on_select` recibe el objeto elegido, no su texto.",
        "params": {"selected": "Opción actual.", "size": '`"sm"`, `"md"` o `"lg"`.', "disabled": "Lo atenúa.", "invalid": "Pinta el borde con el color de error.", "on_open": "Se envía al abrir el menú.", "on_close": "Se envía al cerrar el menú."},
    },
    "pyzed.ui.radio_group": {
        "desc": "Opciones mutuamente excluyentes como botones de radio.",
        "params": {"options": "Textos o pares `(valor, etiqueta)`.", "selected": "Valor actual.", "on_select": "Callable que recibe el valor elegido.", "horizontal": "En fila en lugar de columna.", "disabled": "`True`, o los valores a desactivar.", "descriptions": "Asocia valores a una línea atenuada bajo su etiqueta."},
    },
    "pyzed.ui.number_field": {
        "desc": "Un campo numérico con botones −/+ que también se puede arrastrar, como en Figma. `on_change(valor)` recibe el número ya limitado a `min`/`max`; lo que no se puede leer como número se ignora. Mantén pulsado y mueve el ratón de lado a lado sobre el número para cambiarlo (sigue aunque salgas de la ventana); haz doble clic para escribir un valor, y Enter, Escape o un clic fuera para terminar. Tras pulsarlo, ↑/↓ lo mueven un paso (con Shift, diez) e Inicio/Fin saltan a `min`/`max`.",
        "params": {"steppers": "Muestra los botones −/+ (`False`: un campo compacto, como en una rejilla de propiedades).", "drag": "Deja cambiarlo arrastrando el ratón (`False`: un campo de texto normal).", "placeholder": "Se muestra en lugar del número cuando `value` es `None` (un número sin fijar, `\"Auto\"`).", "start": "El número del que parten el arrastre y los botones cuando `value` es `None`.", "drag_step": "Cuánto suma cada píxel arrastrado (por defecto `step`, hasta 1; los pasos menores de 1 piden tres píxeles cada uno).", "min": "Mínimo.", "max": "Máximo.", "step": "Paso de los botones.", "suffix": "Unidad que se muestra al final (`\"px\"`, `\"%\"`…).", "align": 'Dónde va el número entre los botones: `"center"` (por defecto), `"start"` o `"end"`.', "prefix": "Texto antes del número (`\"$\"`…).", "decimals": "Decimales que muestra (por defecto, los de `step`).", "disabled": "Lo atenúa.", "invalid": "Pinta el borde con el color de error.", "on_submit": "Se envía con Enter."},
    },
    "pyzed.ui.split_button": {
        "desc": "Un botón con una flecha aparte para más opciones. `on_press` ejecuta la acción principal y `on_menu` normalmente abre un `ui.menu` en un `ui.popover`.",
        "params": {"content": "Texto del botón.", "variant": "Como en `ui.button`.", "size": _SIZES, "tint": "Como en `ui.button`.", "disabled": "Desactiva las dos mitades.", "tooltip": "Tooltip de la mitad principal."},
    },
    "pyzed.ui.toggle_group": {
        "desc": "Un control segmentado solo con iconos.",
        "params": {"options": "`(valor, nombre_de_icono)` o `(valor, nombre_de_icono, tooltip)`.", "selected": "Valor actual (una colección con `multiple`).", "multiple": "Cada botón activa o desactiva su valor.", "disabled": "`True`, o los valores a desactivar."},
    },
    "pyzed.ui.chip": {
        "desc": "Una etiqueta compacta, opcionalmente pulsable (filtros) y con botón para quitarla.",
        "params": {"content": "Texto.", "on_remove": "Muestra una ✕ que envía esto al pulsarla.", "tint": "Color cuando está seleccionada (un token del tema).", "disabled": "La atenúa e ignora las pulsaciones."},
    },
    "pyzed.ui.disclosure": {
        "desc": "Una sección plegable: cabecera con flecha que muestra u oculta `content`. El estado abierto es tuyo: cámbialo en `on_toggle`.",
        "params": {"title": "Título (texto o widget).", "content": "Contenido.", "open": "Si está abierta.", "on_toggle": "Mensaje o callable al pulsar la cabecera."},
    },
    "pyzed.ui.AccordionSection": {
        "desc": "Una sección de `ui.accordion`: `key`, `title`, `content` y, opcionales, `icon` y un widget `end` en la cabecera.",
    },
    "pyzed.ui.accordion": {
        "desc": "Secciones plegables apiladas y separadas por divisores, como los paneles de una pantalla de ajustes. Cada cabecera ocupa todo el ancho, así que el contenido queda alineado con el resto del panel. El estado abierto es tuyo: cámbialo en `on_toggle`.",
        "params": {"sections": "Elementos `ui.AccordionSection(key, title, content, icon=None, end=None)` (o tuplas `(key, title, content)`).", "open": "El conjunto de ids abiertos, un dict `{id: bool}` o `True` para todos.", "on_toggle": "Se llama con la clave de la cabecera pulsada.", "icons": "`{id: icono}`: un icono de Lucide para cada cabecera.", "spacing": "Espacio alrededor de los divisores entre secciones.", "padding": "Relleno alrededor del contenido de una sección abierta."},
        "example": """
            ui.accordion([
                ui.AccordionSection("layout", "Layout", layout_rows, icon="ruler"),
                ui.AccordionSection("events", "Events", event_rows, icon="zap"),
            ], open=self.open_sections, on_toggle=lambda key: self.open_sections.symmetric_difference_update({key}))
        """,
    },
}, before="Listas, árbol y menús")
_section("ui", "Datos y feedback", {
    "pyzed.ui.callout": {
        "desc": "Un aviso en línea (un callout o banner).",
        "params": {"title": "Título (texto o widget).", "tint": '`"info"`, `"success"`, `"warning"`, `"error"` o `"hint"`: elige el color y el icono.', "on_dismiss": "Añade un botón de cerrar."},
    },
    "pyzed.ui.empty_state": {
        "desc": "Un marcador centrado para listas vacías, búsquedas sin resultados, etc.",
        "params": {"title": "Título."},
    },
    "pyzed.ui.settings_group": {
        "desc": "Un bloque con título de filas `ui.field` separadas por líneas, como una pantalla de ajustes.",
        "params": {"title": "Título del grupo.", "rows": "Las filas (normalmente `ui.field`)."},
    },
    "pyzed.ui.Column": {
        "desc": 'Una columna de `ui.table`. `key` es una clave de dict, un nombre de atributo o una función de la fila; `render` (opcional) convierte el valor en un widget. `width` es `"fill"`, un número o una porción como `"fill:2"`.',
        "params": {"title": "Encabezado (y nombre para ordenar).", "key": "Cómo obtener el valor de cada fila.", "align": '`"start"`, `"center"` o `"end"`.', "render": "Función valor → widget.", "sortable": "Si el encabezado se puede pulsar para ordenar."},
    },
    "pyzed.ui.table": {
        "desc": "Una tabla de datos con encabezado fijo, orden opcional y selección de filas. El orden se hace aquí cuando `sort_by` nombra una columna: pulsar un encabezado llama a `on_sort(título)` y tú cambias `sort_by`/`descending` en tu estado. Las filas están virtualizadas: solo se construyen las visibles, así que cientos de miles de filas se desplazan con fluidez. Tab llega a los encabezados y a las filas; ↑ y ↓ se mueven entre las filas y Enter pulsa una.",
        "params": {
            "columns": "`ui.Column` o claves simples.", "rows": "Dicts u objetos.", "sort_by": "Título de la columna por la que se ordena.",
            "descending": "Orden descendente.", "on_sort": "Callable que recibe el título pulsado.", "on_row_press": "Callable que recibe la fila pulsada.",
            "selected": "La fila resaltada.", "striped": "Filas alternas sombreadas.", "row_height": "Alto de cada fila.",
        },
    },
    "pyzed.ui.stat": {
        "desc": "Un número de panel: título, valor grande, variación opcional (`+4.2%`) y sparkline.",
        "params": {"title": "Título.", "delta": "Variación en %; verde si es positiva, roja si no.", "trend": "Valores para la sparkline."},
    },
    "pyzed.ui.sparkline": {
        "desc": "Un gráfico de línea diminuto para tendencias.",
        "params": {"values": "Valores.", "fill": "Rellena el área bajo la línea."},
    },
    "pyzed.ui.bar_chart": {
        "desc": "Un gráfico de barras vertical con etiquetas opcionales.",
        "params": {"values": "Valores.", "labels": "Etiquetas bajo cada barra.",
                   "colors": "Un color (o token del tema) por barra; `None` usa `tint`.",
                   "show_values": "Escribe cada valor sobre su barra; con una función, a tu manera (`lambda v: f\"{v}%\"`)."},
    },
    "pyzed.ui.donut": {
        "desc": "Un gráfico de anillo; `label` se dibuja en el centro.",
        "params": {"values": "Valores.", "colors": "Colores (por defecto, los del tema).", "thickness": "Grosor del anillo.", "label": "Texto central."},
    },
    "pyzed.ui.spinner": {
        "desc": "Un arco que gira para estados de carga. Gira solo (`speed` vueltas por segundo): no necesita suscripción.",
        "params": {"speed": "Vueltas por segundo."},
    },
    "pyzed.ui.count_badge": {
        "desc": "Un contador redondo (notificaciones, problemas…). Muestra `99+` por encima de `max`.",
        "params": {"count": "El número.", "max": "Máximo antes de mostrar `N+`."},
    },
    "pyzed.ui.facepile": {
        "desc": "Avatares superpuestos de colaboradores, como en la barra de título de un editor colaborativo. Los que pasan de `max_shown` se agrupan en `+N`.",
        "params": {"people": "Iniciales o nombres.", "overlap": "Solapamiento en píxeles.", "max_shown": "Cuántos mostrar."},
    },
    "pyzed.ui.diff_stat": {
        "desc": "`+12 −3` con bloques de colores al estilo de GitHub.",
        "params": {"added": "Líneas añadidas.", "removed": "Líneas eliminadas.", "blocks": "Número de bloques."},
    },
    "pyzed.ui.keybinding_hint": {
        "desc": "Una pista atenuada como «Abrir archivo Ctrl P» para pies y estados vacíos.",
        "params": {"text": "Texto."},
    },
    "pyzed.ui.markdown": {
        "desc": "`pz.markdown` con los colores de texto, enlaces y código del tema.",
        "params": {"source": "El texto Markdown.", "on_link": "Callable que recibe la URL al pulsar un enlace.", "selectable": "Igual que en `pz.markdown`; la selección usa el color `selection` del tema."},
    },
    "pyzed.ui.split": {
        "desc": "`pz.split` con el divisor del color de borde del tema (acento al arrastrarlo).",
        "params": {"first": "Primer panel.", "second": "Segundo panel.", "ratio": "Proporción del primero (0–1).", "on_resize": "Callable que recibe la nueva proporción.", "min_size": "Tamaño mínimo de cada panel.", "kwargs": "Los de `pz.split`."},
    },
}, before="Listas, árbol y menús")
dict(_page("ui")["sections"])["Overlays"]["pyzed.ui.popover"] = {
    "desc": "Muestra `content` (un `ui.menu`, una tarjeta…) sobre `base` en `(x, y)`. Hacer clic en cualquier otro sitio llama a `on_dismiss`. Para un menú de clic derecho, guarda la posición del ratón con `mouse_area(on_move=...)` y abre el popover desde `on_right_press` (ver `examples/context_menu.py`).",
    "params": {"base": "La interfaz de debajo.", "content": "Lo que flota (o `None`).", "x": "Posición horizontal.", "y": "Posición vertical."},
}

# -- Theme ------------------------------------------------------------------------------
_t = _page("theme")
_t["sections"][0][1].update({
    "pyzed.Theme.with_accent": {"desc": "Una copia con otro color de acento y todo lo que depende de él (foco, selección, enlaces, botones principales, texto sobre acento).", "params": {"accent": "El color."}},
    "pyzed.Theme.generate": {
        "desc": "Crea un tema completo a partir de unos pocos colores. Superficies, bordes, estados de hover y textos atenuados se mezclan a partir de `background` y `text`; la apariencia se deduce del brillo del fondo si no se indica.",
        "params": {"name": "Nombre.", "background": "Color del editor/fondo.", "text": "Color del texto.", "accent": "Color de acento.", "appearance": '`"dark"` o `"light"`.', "error": "Color de error.", "warning": "Color de aviso.", "success": "Color de éxito.", "syntax": "Colores de sintaxis extra.", "radius": "Radio de las esquinas."},
        "example": 'pz.Theme.generate("Propio", background="#1b1d23", text="#e6e6e6", accent="#ff8a65")',
    },
    "pyzed.Theme.from_zed": {
        "desc": "Lee un tema de un archivo de familia de temas de Zed (`.json`) o un dict. Una familia suele tener varios (Ayu Dark/Light/Mirage); `name` elige uno (por defecto, el primero).",
        "params": {"source": "Ruta, texto JSON o dict.", "name": "Nombre del tema dentro de la familia."},
    },
    "pyzed.Theme.to_dict": {"desc": "Un dict apto para JSON; `Theme.from_dict` lo vuelve a leer."},
    "pyzed.Theme.from_dict": {"desc": "Crea un tema a partir de `to_dict`. Los tokens que falten salen de `base` (One Dark u One Light según `appearance`).", "params": {"data": "Los tokens.", "base": "Tema base."}},
    "pyzed.Theme.save": {"desc": "Guarda el tema como JSON (formato propio de Pyzed).", "params": {"path": "Ruta del archivo."}},
    "pyzed.Theme.load": {"desc": "Lee un tema escrito con `save` (para temas de Zed usa `from_zed`).", "params": {"path": "Ruta del archivo."}},
})
dict(_t["sections"])["Temas incluidos"].update({
    "pyzed.themes.names": {"desc": "Nombres de todos los temas registrados."},
    "pyzed.themes.get": {"desc": "Busca un tema por nombre (sin distinguir mayúsculas). Lanza `KeyError` si no existe.", "params": {"name": "Nombre."}},
    "pyzed.themes.register": {"desc": "Añade (o reemplaza) un tema para poder usarlo por su nombre.", "params": {"theme": "El tema."}},
    "pyzed.themes.load_zed": {"desc": "Carga y registra todos los temas de un archivo de familia de Zed.", "params": {"source": "Ruta, texto JSON o dict."}},
    "pyzed.themes.auto": {"desc": "Un tema que sigue el modo claro/oscuro del sistema.", "params": {"light": "Tema (o nombre) para modo claro.", "dark": "Tema (o nombre) para modo oscuro."}},
    "pyzed.AutoTheme": {"desc": "Lo que devuelve `themes.auto`: un par `(light, dark)`. `pick(dark)` devuelve el que toca.", "no_signature": True},
})
_t["sections"][1][1]["pyzed.themes"]["desc"] = (
    "Espacio de nombres con los temas incluidos (los de Pyzed y las familias One, Ayu y Gruvbox) y el registro de "
    "temas. Los incluidos también están como atributos: `themes.PYZED_DARK` (el predeterminado), "
    "`themes.PYZED_LIGHT`, `themes.ONE_DARK`, `themes.ONE_LIGHT`, "
    "`themes.AYU_DARK`, `themes.AYU_LIGHT`, `themes.AYU_MIRAGE`, `themes.GRUVBOX_DARK`, `themes.GRUVBOX_LIGHT`…"
)
dict(_t["sections"])["Utilidades (pyzed.theme)"].update({
    "pyzed.theme.resolve": {"desc": "Convierte un valor de `App.theme` (tema, nombre, `AutoTheme` o `None`) en un `Theme`.", "params": {"value": "El valor.", "dark": "Si el sistema está en modo oscuro."}},
    "pyzed.theme.lighten": {"desc": "Aclara un color.", "params": {"color": "Color hex.", "amount": "Cantidad de 0 a 1."}},
    "pyzed.theme.darken": {"desc": "Oscurece un color.", "params": {"color": "Color hex.", "amount": "Cantidad de 0 a 1."}},
    "pyzed.theme.luminance": {"desc": "Luminancia relativa (WCAG) de un color, de 0 a 1.", "params": {"color": "Color hex."}},
    "pyzed.theme.contrast": {"desc": "Relación de contraste WCAG entre dos colores (1 a 21).", "params": {"a": "Primer color.", "b": "Segundo color."}},
    "pyzed.theme.readable_on": {"desc": "Devuelve `light` u `dark`, el que más contraste tenga sobre `background`.", "params": {"background": "Color de fondo.", "light": "Texto claro.", "dark": "Texto oscuro."}},
})

# -- Draw ---------------------------------------------------------------------------------
_paint = {"fill": "Color de relleno.", "stroke": "Color del trazo.", "width": "Grosor del trazo.", "dash": "Patrón de guiones, p. ej. `[6, 4]`.", "cap": '`"round"`, `"square"` o `"butt"`: forma de los extremos.'}
PAGES.append({
    "slug": "draw",
    "title": "Dibujo (pyzed.draw)",
    "description": "Referencia de la API de pyzed.draw: formas, trazados, texto y transformaciones para dibujar gráficos 2D propios en un pz.canvas de tu app.",
    "order": 7,
    "intro": """
        Las formas de `pyzed.draw` son diccionarios simples que se pasan a [`pz.canvas`](/pyzed/es/reference/widgets/#canvas).
        Los ángulos van en grados y `y` crece hacia abajo. Ver la guía de [dibujo con canvas](/pyzed/es/guides/canvas/).

        ```python
        from pyzed import draw

        pz.canvas([
            draw.background("#1e2127"),
            draw.circle(100, 100, 40, fill="#74ade8"),
            draw.text(100, 180, "Hola", color="#dce0e5", align_x="center"),
        ], width=200, height=200)
        ```
    """,
    "sections": [
        ("Formas", {
            "pyzed.draw.background": {"desc": "Rellena todo el canvas.", "params": {"color": "Color."}},
            "pyzed.draw.rect": {"desc": "Un rectángulo, relleno y/o con trazo.", "params": {**_paint, "x": "Izquierda.", "y": "Arriba.", "w": "Ancho.", "h": "Alto.", "radius": "Radio de las esquinas."}},
            "pyzed.draw.rects": {"desc": "Muchos rectángulos rellenos de un color en una sola forma (rápido para rejillas y barras).", "params": {"items": "Tuplas `(x, y, w, h)`.", "fill": "Color."}},
            "pyzed.draw.circle": {"desc": "Un círculo centrado en `(x, y)`.", "params": {**_paint, "x": "Centro x.", "y": "Centro y.", "r": "Radio."}},
            "pyzed.draw.line": {"desc": "Una línea recta.", "params": {**_paint, "x1": "Inicio x.", "y1": "Inicio y.", "x2": "Fin x.", "y2": "Fin y."}},
            "pyzed.draw.polyline": {"desc": "Une `points` con líneas rectas (`closed=True` cierra la figura).", "params": {**_paint, "points": "Lista de `(x, y)`.", "closed": "Cierra la figura."}},
            "pyzed.draw.polygon": {"desc": "Una figura cerrada que pasa por `points`.", "params": {**_paint, "points": "Lista de `(x, y)`."}},
            "pyzed.draw.arc": {"desc": "Un arco de circunferencia de `start` a `end` grados (0 = las 3 en punto, sentido horario). `pie=True` lo cierra por el centro (porción de tarta).", "params": {**_paint, "x": "Centro x.", "y": "Centro y.", "r": "Radio.", "start": "Ángulo inicial.", "end": "Ángulo final.", "pie": "Cierra por el centro."}},
            "pyzed.draw.path": {
                "desc": "Un trazado libre con operaciones tipo SVG: `(\"M\", x, y)` mover, `(\"L\", x, y)` línea, `(\"Q\", cx, cy, x, y)` curva cuadrática, `(\"C\", c1x, c1y, c2x, c2y, x, y)` curva cúbica, `(\"A\", cx, cy, r, inicio, fin)` arco, `(\"Z\",)` cerrar.",
                "params": {**_paint, "ops": "Lista de operaciones."},
            },
            "pyzed.draw.text": {"desc": "Texto anclado en `(x, y)`; `align_x`/`align_y` eligen qué lado del texto queda en ese punto.", "params": {"x": "Posición x.", "y": "Posición y.", "content": "El texto.", "color": "Color.", "size": "Tamaño.", "font": "Familia.", "weight": "Peso.", "align_x": '`"start"`, `"center"` o `"end"`.', "align_y": '`"top"`, `"center"` o `"bottom"`.'}},
            "pyzed.draw.image": {"desc": "Un mapa de bits (sprite) dibujado en la caja `(x, y, w, h)`. Se decodifica una vez por origen y queda en caché, así que dibujarlo en cada fotograma es barato. Ver [Crear videojuegos](/pyzed/es/games/).", "params": {"source": "Una ruta, bytes de una imagen (PNG, JPEG…) o bytes RGBA con `size`.", "x": "Izquierda.", "y": "Arriba.", "w": "Ancho.", "h": "Alto.", "rotation": "Grados, alrededor de su centro.", "opacity": "De 0 a 1.", "pixelated": "Escalado por vecino más cercano, para pixel art.", "size": "`(ancho, alto)` de los bytes RGBA."}},
        }),
        ("Transformaciones", {
            "pyzed.draw.translate": {"desc": "Desplaza las formas que vienen después.", "params": {"x": "Horizontal.", "y": "Vertical."}},
            "pyzed.draw.rotate": {"desc": "Gira las formas que vienen después alrededor del origen actual.", "params": {"degrees": "Grados."}},
            "pyzed.draw.scale": {"desc": "Escala las formas que vienen después.", "params": {"x": "Factor horizontal.", "y": "Factor vertical (por defecto, igual que `x`)."}},
            "pyzed.draw.save": {"desc": "Guarda la transformación actual (úsalo con `restore`)."},
            "pyzed.draw.restore": {"desc": "Vuelve a la transformación guardada por el último `save`."},
            "pyzed.draw.group": {"desc": "Dibuja `shapes` desplazadas, giradas y escaladas sin afectar a las formas siguientes. Devuelve una lista: expándela con `*`.", "params": {"shapes": "Las formas.", "x": "Desplazamiento x.", "y": "Desplazamiento y.", "rotation": "Grados.", "scale_by": "Escala."}},
        }),
    ],
})
for p in PAGES:
    if p["slug"] == "icons":
        p["order"] = 8


# -- Hot reload, eventos y componentes -----------------------------------------
_page("app")["sections"][0][1]["pyzed.run"].setdefault("params", {}).update({
    "reload": "Hot reload: al guardar un archivo del proyecto se actualiza la ventana sin perder el estado. `None` sigue a `PYZED_RELOAD` (lo define `pyzed dev`).",
    "watch": "Carpetas o archivos extra a vigilar para el hot reload.",
})
_section("app", "Eventos y componentes", {
    "pyzed.on": {
        "desc": "Añade handlers de eventos comunes a un widget; igual que `widget.on(...)`. Eventos: `click`, `double_click`, `right_click`, `middle_click`, `mouse_down`, `mouse_up`, `mouse_enter`, `mouse_leave`, `mouse_move`, `scroll`, `drag_start`, `drag`, `drag_end`, `focus`, `blur`, `key_down`, `key_up`, `resize`. Ver [Eventos](/pyzed/es/guides/events/).",
        "params": {
            "widget": "El widget (un texto se envuelve en un container).",
            "cursor": 'Cursor del ratón sobre el widget, como `"pointer"` o `"grab"`.',
            "handlers": "Pares `evento=handler`. Un handler con un argumento recibe un `pz.Event`; un valor no invocable es un mensaje para `update`; `None` lo quita.",
        },
        "example": """
            pz.container(tarjeta, padding=12).on(click=self.seleccionar, drag=lambda e: self.mover(e.dx, e.dy))
        """,
    },
    "pyzed.Event": {
        "desc": "Lo que pasó, se le pasa a los handlers: `type`, `x`, `y` (relativos al widget), `dx`, `dy` (scroll o movimiento del arrastre), `width`, `height`, `button`, `key`, `shift`, `ctrl`, `alt`, `logo`, `window_x`, `window_y`, `screen_x`, `screen_y` (el puntero en la ventana y en la pantalla), y `value`/`source` en eventos propios.",
    },
    "pyzed.Dock": {
        "desc": "Un espacio de trabajo estilo editor: un `center` con `pz.DockPanel` acoplados a la izquierda, derecha, abajo o arriba. El usuario cambia el tamaño de un lado arrastrando su borde interior y mueve un panel arrastrando su pestaña a una zona de destino (o desde el menú del clic derecho de la pestaña). `on_layout` recibe la disposición como un dict para guardarla; pásala de vuelta en `layout=`. Ver [Layout](/pyzed/es/guides/layout/#paneles-acoplables-y-redimensionables).",
        "params": {
            "args": "Props por posición: `center`, `panels`, `layout`.", "kwargs": "Props y handlers por nombre, además de `key=`.",
            "center": "El área principal.", "panels": "Una lista de `pz.DockPanel`.",
            "layout": "Una disposición guardada (de `on_layout`) para restaurarla.",
            "on_layout": "Se llama con `event.value` = `{positions, sizes, active, hidden}` cuando los paneles se mueven, cambian de tamaño o de pestaña.",
        },
        "example": """
            pz.Dock(center=editor, panels=[
                pz.DockPanel("project", "Proyecto", arbol, icon="folder", side="left"),
                pz.DockPanel("terminal", "Terminal", terminal, icon="terminal", side="bottom"),
            ], layout=self.disposicion, on_layout=lambda e: setattr(self, "disposicion", e.value))
        """,
    },
    "pyzed.DockPanel": {
        "desc": "Un panel para `pz.Dock`.",
        "params": {
            "id": "Id estable (se usa en la disposición guardada).", "title": "Título de la pestaña.", "content": "El widget del panel.",
            "icon": "Icono de Lucide para la pestaña.", "side": 'Lado inicial: `"left"`, `"right"`, `"bottom"` o `"top"`.',
        },
    },
    "pyzed.Component": {
        "desc": "Clase base de los componentes propios, como en React: los atributos de clase anotados son props, los demás atributos son estado que se conserva entre renders, `render()` devuelve widgets y `events` declara eventos propios que se lanzan con `self.emit(nombre, valor)`. Llamar a la clase devuelve un widget. Aparecen en la biblioteca del diseñador. Ver [Componentes propios](/pyzed/es/guides/components/).",
        "example": """
            class Rating(pz.Component):
                value: int = 0
                events = {"change": "Se eligió una estrella."}

                def render(self):
                    return pz.row([pz.text("★").on(click=lambda i=i: self.emit("change", i)) for i in range(1, 6)])

            Rating(value=3, on_change=lambda e: print(e.value))
        """,
    },
    "pyzed.Color": {
        "desc": "Anotación para un prop de componente que guarda un color (un token del tema o `\"#rrggbb\"`): el diseñador muestra un selector de color. En ejecución es un `str` normal.",
        "example": 'tint: pz.Color = "accent"',
    },
    "pyzed.Icon": {
        "desc": "Anotación para un prop de componente que guarda el nombre de un icono de Lucide: el diseñador muestra un selector de icono. En ejecución es un `str` normal.",
        "example": 'mark: pz.Icon = "star"',
    },
    "pyzed.Multiline": {
        "desc": "Anotación para un prop de componente con texto largo: el diseñador muestra un área de texto. En ejecución es un `str` normal.",
        "example": 'notes: pz.Multiline = ""',
    },
    "pyzed.FilePath": {
        "desc": "Anotación para un prop de componente con la ruta de un archivo: el diseñador muestra la ruta con un botón que abre el diálogo de archivos del sistema (una anotación `pathlib.Path` hace lo mismo). En ejecución es un `str` normal.",
        "example": 'logo: pz.FilePath = ""',
    },
    "pyzed.FolderPath": {
        "desc": "Anotación para un prop de componente con una carpeta: el diseñador muestra la ruta con un botón que abre el diálogo de carpetas del sistema. En ejecución es un `str` normal.",
        "example": 'output: pz.FolderPath = ""',
    },
    "pyzed.Range": {
        "desc": "Límites de un prop numérico, con `typing.Annotated`: el diseñador muestra un campo numérico limitado a ellos. Ver [Componentes propios](/pyzed/es/guides/components/#en-el-diseñador).",
        "params": {"min": "Valor mínimo.", "max": "Valor máximo.", "step": "Paso de los botones + y -."},
        "example": 'level: Annotated[int, pz.Range(0, 10)] = 3',
    },
    "pyzed.provide": {
        "desc": "Un gestor de contexto que comparte valores con todos los componentes que se dibujan dentro, como el contexto de React. Se leen con `pz.use_context(nombre)` o `self.context(nombre)`. El método `provide()` de un componente hace lo mismo con lo que dibuja. Ver [Hijos, contexto y estilos](/pyzed/es/guides/components/#hijos-contexto-y-estilos).",
        "params": {"values": "Los valores, por nombre."},
        "example": """
            with pz.provide(user=self.user):
                page = Dashboard()
        """,
    },
    "pyzed.use_context": {"desc": "El valor más cercano compartido como `name` con `pz.provide` o el `provide()` de un componente.",
                          "params": {"name": "El nombre del valor.", "default": "Lo que devuelve si nadie lo comparte."}},
    "pyzed.state": {
        "desc": 'Declara una variable de estado privada en la clase de un componente: el padre no puede pasarla y cada instancia empieza con su propia copia del valor (listas y diccionarios son seguros). El diseñador la muestra junto a las props. Ver [Componentes propios](/pyzed/es/guides/components/).',
        "params": {'default': 'Valor inicial, copiado para cada instancia.', 'doc': 'Descripción que muestra el diseñador.'},
        "example": """
            class Counter(pz.Component):
                step: int = 1
                count: int = pz.state(0)
        """,
    },
})
_page("app")["sections"][-1][1]["pyzed.Event"]["params"] = {
    "type": "Nombre del evento.", "x": "X del puntero, relativa al widget.", "y": "Y del puntero, relativa al widget.",
    "dx": "Scroll horizontal (líneas) o movimiento del arrastre.", "dy": "Scroll vertical (líneas) o movimiento del arrastre.",
    "width": "Ancho del widget.", "height": "Alto del widget.", "button": '`"left"`, `"right"`, `"middle"`...',
    "key": 'Combinación de teclas, como `"ctrl-s"`.', "shift": "Shift pulsado.", "ctrl": "Control pulsado.", "alt": "Alt pulsado.",
    "logo": "Tecla Cmd/Windows pulsada.", "value": "Valor de un evento propio.", "source": "Componente que lo emitió.",
    "window_x": "X del puntero en la ventana (fuera de ella si un arrastre se suelta fuera).",
    "window_y": "Y del puntero en la ventana.",
    "screen_x": "X del puntero en la pantalla, o `None` donde la plataforma no dice dónde están las ventanas (Wayland). `event.screen` da `(screen_x, screen_y)`.",
    "screen_y": "Y del puntero en la pantalla, o `None`.",
    "screen": "`(screen_x, screen_y)`, o `None` cuando la plataforma no informa de la posición de las ventanas.",
}
_page("app")["sections"][-1][1]["pyzed.Component"]["params"] = {
    "args": "Props, en el orden en que se declaran (o los hijos, si la clase tiene una prop `children`).",
    "kwargs": "Props por nombre, handlers `on_<evento>=` (propios, de ciclo de vida o comunes), `key=` para conservar el estado cuando los elementos se mueven, y `style=`, `class_=`, `id=` y `animate=`.",
}

# -- Diálogos y traducciones --------------------------------------------------
_section("ui", "Diálogos", {
    "pyzed.ui.dialog_layer": {
        "desc": "Muestra un diálogo centrado sobre `base` con un fondo oscurecido. Con `dialog=None` solo se ve `base`, así que puede envolver siempre la vista. Ver [Diálogos](/pyzed/es/guides/i18n/#diálogos).",
        "params": {"base": "La interfaz de debajo.", "dialog": "Un diálogo de las funciones de abajo, o `ui.modal`.",
                   "on_dismiss": "Se envía al hacer clic en el fondo."},
        "example": """
            ui.dialog_layer(self.vista_principal(), ui.confirm("¿Eliminar 3 archivos?", self.eliminar, self.cancelar,
                            danger=True) if self.preguntando else None, on_dismiss=self.cancelar)
        """,
    },
    "pyzed.ui.alert": {
        "desc": "Un mensaje con un botón.",
        "params": {"message": "Texto o widget.", "on_close": "El botón y el icono de cerrar.",
                   "kind": '`"info"`, `"success"`, `"warning"` o `"error"` añade un icono.', "ok_label": "Texto del botón (por defecto: Aceptar, traducido)."},
    },
    "pyzed.ui.confirm": {
        "desc": "Hace una pregunta de sí o no.",
        "params": {"message": "Texto o widget.", "on_confirm": "El botón de confirmar.", "on_cancel": "Cancelar, el icono de cerrar.",
                   "danger": "Pinta el botón de rojo y lo llama Eliminar.", "kind": "Añade un icono, como en `alert`.",
                   "confirm_label": "Texto del botón de confirmar.", "cancel_label": "Texto del botón de cancelar."},
    },
    "pyzed.ui.prompt": {
        "desc": "Pide una línea de texto.",
        "params": {"value": "Texto actual.", "on_input": "Recibe cada edición.", "on_submit": "Enter o el botón de aceptar.",
                   "on_cancel": "Cancelar, el icono de cerrar.", "message": "Texto sobre el campo.", "id": "Id del campo (para `Command.focus`).",
                   "submit_label": "Texto del botón de aceptar.", "cancel_label": "Texto del botón de cancelar."},
    },
    "pyzed.ui.choice": {
        "desc": "Un mensaje con tus propios botones.",
        "params": {"options": "Pares `(texto, on_press)`; el último es el botón principal.", "on_cancel": "El icono de cerrar."},
    },
    "pyzed.ui.unsaved_changes": {
        "desc": "«¿Guardar los cambios de *nombre* antes de cerrar?» con No guardar, Cancelar y Guardar.",
        "params": {"name": "Nombre del archivo o documento.", "on_save": "Guardar.", "on_discard": "No guardar.", "on_cancel": "Cancelar."},
    },
}, before="Controles")

_section("app", "Idiomas", {
    "pyzed.t": {
        "desc": "El texto de `key` en el idioma actual, formateado con `values`. Si falta, prueba de `\"es_AR\"` a `\"es\"`, luego el idioma de respaldo y por último devuelve la clave. Ver [Idiomas](/pyzed/es/guides/i18n/).",
        "params": {"key": "Clave con puntos, como `\"menu.open\"`.", "language": "Busca en otro idioma.",
                   "default": "Lo que devuelve si falta la clave (por defecto, la clave).",
                   "values": "Valores para los `{nombre}`; `count=` además elige el plural."},
        "example": """
            i18n.add("es", {"greeting": "¡Hola, {name}!", "files": {"one": "{count} archivo", "other": "{count} archivos"}})
            i18n.set_language("es")
            pz.t("greeting", name="Kev"), pz.t("files", count=3)
        """,
    },
    "pyzed.i18n.add": {"desc": "Añade o reemplaza textos de un idioma. Las tablas anidadas se vuelven claves con puntos; las tablas `{\"one\": ..., \"other\": ...}` son plurales.",
                       "params": {"language": "Código de idioma, como `\"es\"` o `\"pt_BR\"`.", "catalog": "Dict de textos."}},
    "pyzed.i18n.load": {"desc": "Carga todos los `<idioma>.json` y `<idioma>.toml` de `folder`; devuelve los idiomas encontrados.", "params": {"folder": "Carpeta con los catálogos."}},
    "pyzed.i18n.set_language": {"desc": "Cambia el idioma. La app lo muestra en el siguiente render, así que llámalo desde un handler.", "params": {"language": "Código de idioma, como `\"es\"`."}},
    "pyzed.i18n.language": {"desc": "El idioma actual, normalizado (`\"es_ar\"`)."},
    "pyzed.i18n.languages": {"desc": "Los idiomas con catálogo."},
    "pyzed.i18n.set_fallback": {"desc": "El idioma que se usa cuando falta un texto (por defecto `\"en\"`).", "params": {"language": "Código de idioma."}},
    "pyzed.i18n.on_change": {"desc": "Llama a `listener(idioma)` tras cada cambio; devuelve una función que lo quita.", "params": {"listener": "Función que recibe el nuevo idioma."}},
    "pyzed.i18n.system_language": {"desc": "El idioma del sistema operativo (`LANG`, `LC_ALL` o el locale).", "params": {"default": "Lo que devuelve si el sistema no informa ninguno."}},
    "pyzed.i18n.has": {"desc": "Si `key` tiene texto en el idioma o sus respaldos.", "params": {"key": "Clave con puntos.", "language": "Idioma a consultar (por defecto, el actual)."}},
})

_section("ui", "Consola, errores y ayuda", {
    "pyzed.ui.Log": {
        "desc": "Las entradas de un `ui.console`: seguro entre hilos, limitado a `limit` y con las líneas repetidas agrupadas. `write(level, text)` añade una línea; `capture()` (o `with log:`) copia la salida de `print` y los tracebacks; `pipe(stream)` lee la salida de un subproceso en segundo plano; `text()` devuelve todo para copiarlo (`text(ids)` solo esas líneas). `write` también acepta el `source` de la línea, su `detail` (un traceback) y su `origin` (`(ruta, línea)`) y devuelve la entrada; `find(id)` busca una.",
        "params": {"limit": "Máximo de entradas guardadas.", "on_write": "Se llama tras cada escritura (desde cualquier hilo)."},
        "example": """
            log = ui.Log()
            with log:
                print("hola")           # sigue llegando a la terminal
            ui.console(log.entries, on_clear=log.clear)
        """,
    },
    "pyzed.ui.LogEntry": {"desc": "Una línea de un `ui.Log`: `level`, `text`, `time`, `count` (líneas idénticas seguidas), `source`, `detail`, `origin`, su número `id`, `clock` (`HH:MM:SS`) y `line()` (la entrada como texto).", "params": {"level": "Nivel.", "text": "La línea.", "time": "Cuándo se escribió (`time.time()`).", "count": "Líneas idénticas seguidas.", "source": "De dónde viene (`\"project\"`, `\"agent\"`...); `ui.console` puede mostrarlo y filtrarlo.", "detail": "Más texto que se ve bajo la línea mientras está seleccionada (un traceback).", "origin": "`(ruta, línea)` del código al que se refiere.", "id": "Su número en el log (lo que guarda un `ui.LogSelection`)."}},
    "pyzed.ui.LogSelection": {
        "desc": "Las líneas seleccionadas de un `ui.console`, como en una lista de archivos: un clic selecciona una línea, Shift+clic un rango desde la última pulsada y Ctrl+clic (Cmd en macOS) añade o quita una. Guarda una en tu app y pásala a `ui.console(selection=...)`; `select(ids)` selecciona justo esas (Ctrl+A), `clear()` ninguna, `keep(entries)` olvida las líneas que ya no están e `ids` son los `id` de las seleccionadas para `log.text(ids)`.",
        "example": """
            self.selection = ui.LogSelection()
            ...
            ui.console(self.log.entries, selection=self.selection, on_context=self.abrir_menu)
            # Ctrl+C en on_key:
            return pz.Command.copy(self.log.text(self.selection.ids))
        """,
    },
    "pyzed.ui.LOG_LEVELS": {"desc": "Los niveles que colorea `ui.console`, en el orden de sus filtros: debug, info, event, stdout, stderr, warning, error."},
    "pyzed.ui.console": {
        "desc": "Una vista de registro como la consola de las herramientas de desarrollo del navegador: filtro, un botón por nivel con su cuenta, copiar y limpiar, y las entradas en monoespaciada, siempre desplazada a la más nueva.",
        "params": {"entries": "Elementos `ui.LogEntry` (`log.entries`).", "query": "Texto del filtro.", "on_query": "Recibe cada edición del filtro.",
                   "hidden": "Niveles ocultos.", "on_toggle_level": "Se llama con el nivel del botón pulsado.",
                   "on_clear": "Añade el botón Limpiar.", "on_copy": "Añade el botón Copiar.", "actions": "Widgets extra al final de la barra.",
                   "font_size": "Tamaño de las entradas.", "id": "Id del scrollable.",
                   "selection": "Un `ui.LogSelection`: las líneas se pueden seleccionar con el ratón y una línea seleccionada con `detail` lo muestra debajo.",
                   "on_context": "Se llama con la línea del clic derecho (`None` bajo las líneas): abre un menú ahí (copiar, ir al origen, limpiar...).",
                   "on_open": "Se llama con la línea del doble clic.", "sources": "Pares `(valor, etiqueta)`: añade un desplegable que muestra las líneas de un `source`.",
                   "source": "El origen que se muestra (`None` para todos).", "on_source": "Recibe el origen elegido en el desplegable (`None` para todos).",
                   "show_source": "Etiqueta cada línea con su origen.", "placeholder": "Texto del filtro vacío.", "empty": "Lo que se ve mientras no hay líneas."},
    },
    "pyzed.ui.ErrorInfo": {
        "desc": "Un error tal como lo muestran `ui.error_card` y `ui.error_dialog`: `kind` (el tipo de la excepción), `message`, el `traceback` completo, el `origin` `(ruta, línea)` del que viene (el último frame fuera de la librería estándar, los paquetes instalados y Pyzed), `where` pasó y `time`. `ErrorInfo.from_exception(err, where=...)` crea uno (`prefer=` elige qué frames pueden ser el origen); `ErrorInfo.current()` describe la excepción que se está manejando. `summary` es `Tipo: mensaje`, `location` es `archivo.py:12` y `report()` es todo como texto para un informe de error.",
        "params": {"kind": "El nombre del tipo de la excepción.", "message": "Su mensaje.", "traceback": "El traceback completo, como lo imprime Python.",
                   "origin": "`(ruta, línea)` del código del que viene, o `None`.", "where": "Qué se estaba ejecutando.", "time": "Cuándo pasó (`time.time()`)."},
        "example": """
            try:
                guardar(datos)
            except Exception as err:
                self.error = ui.ErrorInfo.from_exception(err, where="Guardar")
        """,
    },
    "pyzed.ui.error_boundary": {
        "desc": "Dibuja `build()`, o una tarjeta de error si falla, para que una parte de la vista que falla nunca tumbe la ventana entera (como los error boundaries de React). `on_error(info)` se entera del error cada vez que la parte se dibuja y falla, así que regístralo una sola vez (compara `info.traceback`).",
        "params": {"build": "Una función que devuelve el widget de la parte.", "on_error": "Recibe el `ui.ErrorInfo`.",
                   "title": "Título de la tarjeta (y el `where` del error).", "where": "Qué es la parte, para el informe.",
                   "on_details": "Añade el botón Detalles; recibe el `ui.ErrorInfo` (abre un `ui.error_dialog`).",
                   "fallback": "Tu propio widget para el error: `fallback(info)`.", "theme": "Tema a usar."},
        "example": """
            lateral = ui.error_boundary(lambda: self.lateral(), on_error=self.registrar, title="Lateral",
                                        on_details=self.ver_error)
        """,
    },
    "pyzed.ui.error_card": {
        "desc": "La tarjeta que dibuja `ui.error_boundary` en lugar de lo que falló: el error, de dónde viene y el botón Copiar el error (y Detalles con `on_details`).",
        "params": {"info": "Un `ui.ErrorInfo`.", "title": "Título.", "on_details": "Añade el botón Detalles.", "actions": "Más botones tras ellos.", "theme": "Tema a usar."},
    },
    "pyzed.ui.error_dialog": {
        "desc": "Un diálogo con un error: su mensaje, dónde pasó, el archivo y la línea de los que viene y el traceback en un editor de solo lectura (selecciona y copia cualquier parte), con botones para copiarlo todo, ir al origen, verlo en los logs y cerrar. Muéstralo con `ui.dialog_layer` o `ui.layer`.",
        "params": {"info": "Un `ui.ErrorInfo`.", "on_close": "Botón Cerrar y Escape.", "title": "Título (\"Algo salió mal\").",
                   "on_go_to": "Añade el botón de ir al origen (abre el archivo en la línea).", "go_to_label": "Su texto (\"Ir al origen\").",
                   "on_logs": "Añade el botón Ver en Logs.", "more": "Cuántos errores más llegaron después (una línea lo dice).",
                   "width": "Ancho en píxeles o un tamaño de modal.", "theme": "Tema a usar."},
        "example": """
            dialogo = ui.error_dialog(self.error, self.cerrar_error, on_go_to=self.abrir_origen) if self.error else None
            return ui.dialog_layer(self.vista_principal(), dialogo, on_dismiss=self.cerrar_error)
        """,
    },
    "pyzed.ui.shortcuts": {
        "desc": "Una lista de atajos de teclado agrupada y con búsqueda (para un diálogo de atajos).",
        "params": {"groups": "`[(título, [(etiqueta, teclas), ...]), ...]`, teclas como `\"ctrl-s\"`.", "query": "Texto del filtro.", "on_query": "Añade un buscador.", "height": "Alto de la lista."},
    },
    "pyzed.ui.about": {
        "desc": "Un cuadro Acerca de: icono, nombre, versión, una descripción, algunos detalles y botones de enlace.",
        "params": {"name": "Nombre de la app.", "version": "Versión.", "description": "Una o dos frases.", "icon": "Icono de Lucide.",
                   "details": "Filas `(etiqueta, valor)`.", "links": "Botones `(etiqueta, on_press)`."},
    },
}, before="Datos y feedback")

# -- Estilos ------------------------------------------------------------------
_section("widgets", "Estilos", {
    "pyzed.Style": {
        "desc": "Un conjunto reutilizable de propiedades de estilo para `widget.style(...)`, el `style=` de un componente o `App.style`. Combina estilos con `|` (gana el de la derecha). Ver [Estilos](/pyzed/es/theming/styles/).",
        "params": {"styles": "Estilos, dicts o nombres de estilo de partida.",
                   "props": "Propiedades: `background`, `color`, `font`, `weight`, `italic`, `size`, `line_height`, `border_color`, `border_width`, `border` (`(ancho, color)`), `radius`, `shadow`, `padding`, `margin`, `width`, `height`, `max_width`, `max_height`, `min_width`, `min_height`, `align_x`, `align_y`, `clip`. Efectos: `opacity`, `translate` (`(x, y)`, píxeles o `\"50%\"`), `scale`, `glow` (un color, un tamaño o `(color, tamaño)`), `bloom` (un color o `(color, intensidad)`) y `glass` (`True`, un tinte o `{\"tint\", \"strength\"}`). Estados: `hover`, `pressed` (o `active`) y `focus`, cada uno con las propiedades que se muestran entonces. `transition`: milisegundos, `True` o `{\"duration\", \"easing\", \"delay\"}`. `media`: `{consulta: estilo}` que se aplica cuando la ventana la cumple. Los colores pueden ser tokens del tema."},
        "example": """
            tarjeta = pz.Style(background="panel", border=(1, "border"), radius=8, padding=12)
            pz.column([...]).style(tarjeta | pz.Style(shadow=("#0006", (0, 4), 12)))
        """,
    },
    "pyzed.define_style": {"desc": "Pone nombre a un estilo para usarlo así: `widget.style(\"card\")`. Lo devuelve.",
                           "params": {"name": "Nombre del estilo.", "styles": "Estilos a combinar.", "props": "Propiedades encima."}},
    "pyzed.stylesheet": {"desc": "Añade reglas como en CSS, `{selector: estilo}`, que los widgets reciben con `widget.classes(...)` y los componentes con `class_=`/`id=`. Selectores: `.clase`, `.a.b`, `#id`, el nombre de la clase de un componente (`\"Rating\"`), un `:hover`, `:pressed`/`:active` o `:focus` opcional y listas con comas. Ganan los selectores más específicos (ids, luego clases, luego nombres) y después las reglas posteriores. Un selector repetido reemplaza su regla. Devuelve todas las reglas. Ver [Hojas de estilo](/pyzed/es/theming/styles/#hojas-de-estilo).",
                         "params": {"rules": "Un dict `{selector: estilo}`.", "classes": "Clases por palabra clave: `card={...}` es `\".card\"`."},
                         "example": """
                             pz.stylesheet({
                                 ".card": {"background": "panel", "padding": 16, "radius": 8},
                                 ".card:hover": {"border_color": "accent"},
                             })
                             pz.column([...]).classes("card")
                         """},
    "pyzed.clear_stylesheet": {"desc": "Quita todas las reglas añadidas con `pz.stylesheet`."},
    "pyzed.media": {"desc": "Si la ventana que se dibuja cumple una media query, como `@media` en CSS. Ver [Estilos responsive](/pyzed/es/theming/styles/#estilos-responsive).",
                    "params": {"query": "`\"max_width: 600\"`, `\"(min_width: 768px) and (orientation: landscape)\"` o un breakpoint (`\"md\"`).",
                               "conditions": "Lo mismo por palabra clave: `min_width`, `max_width`, `min_height`, `max_height`, `orientation`, `theme`."},
                    "example": 'sidebar = None if pz.media("max_width: 600") else self.sidebar()'},
    "pyzed.viewport": {"desc": "El tamaño de la ventana que se dibuja, `(ancho, alto)` en píxeles lógicos, como `window.innerWidth` e `innerHeight`."},
    "pyzed.current_breakpoint": {"desc": "El breakpoint más ancho que alcanza la ventana: `\"xs\"` (menos de 640 px), `\"sm\"`, `\"md\"`, `\"lg\"`, `\"xl\"` o `\"xxl\"`."},
    "pyzed.set_style": {"desc": "Fija el estilo global de todas las ventanas, por debajo del `style` de cada una. Sin argumentos lo quita.",
                        "params": {"styles": "Estilos a combinar.", "props": "Propiedades encima."}},
    "pyzed.Gradient": {"desc": "Un gradiente lineal para fondos. Los ángulos siguen CSS: 0 arriba, 90 derecha, 180 (por defecto) abajo. Hasta 8 paradas.",
                       "params": {"stops": "Colores, repartidos por igual, o pares `(posición, color)` con posiciones de 0 a 1.", "angle": "Dirección en grados."},
                       "example": 'pz.container(None, height=80).style(background=pz.Gradient(["#f97316", "#7c3aed"], angle=90))'},
    "pyzed.Mask": {"desc": "Una máscara de opacidad para un `Paint`: cuánto se ve el relleno a lo largo de una dirección. Sobre un gradiente sigue su dirección.",
                   "params": {"stops": "Opacidades (0 a 1), repartidas por igual, o pares `(posición, opacidad)`.", "angle": "Dirección cuando el relleno es un color liso."}},
    "pyzed.Paint": {"desc": "Un relleno: un color o un `Gradient` con opacidad general y una `Mask` opcional. Sirve en cualquier fondo.",
                    "params": {"fill": "Un color o un `Gradient`.", "opacity": "De 0 a 1; multiplica el alfa del relleno.", "mask": "Una `pz.Mask`."},
                    "example": 'pz.Paint("#3b82f6", opacity=0.8, mask=pz.Mask([1, 0]))  # se desvanece hacia abajo'},
})

_section("ui", "Selector de color", {
    "pyzed.ui.ColorPicker": {
        "desc": "Un componente para elegir un color con alfa, un gradiente lineal (paradas que se añaden, arrastran y quitan, más un ángulo) o un relleno con máscara de opacidad. `on_change` recibe un texto `\"#rrggbb[aa]\"`, un `pz.Gradient` o un `pz.Paint`, todos válidos como `background`. Devuelve el valor elegido en `value`. Ver [Estilos](/pyzed/es/theming/styles/#selector-de-color).",
        "params": {"value": "Un color, token del tema, `pz.Gradient` o `pz.Paint`.", "alpha": "Muestra la barra y el campo de alfa.",
                   "gradients": "Muestra el cambio Sólido/Gradiente.", "masks": "Muestra el editor de máscara.",
                   "swatches": "Colores rápidos (por defecto: el acento y los colores de estado del tema).", "on_change": "Recibe `event.value`."},
        "example": """
            ui.ColorPicker(value=self.fill, on_change=lambda e: setattr(self, "fill", e.value))
        """,
    },
    "pyzed.ui.color_swatch": {"desc": "Un cuadrito que muestra un color, gradiente o pintura sobre un damero.",
                              "params": {"value": "Qué mostrar.", "size": "Lado en píxeles.", "on_press": "Lo hace pulsable."}},
    "pyzed.ui.checkerboard": {"desc": "Un damero claro/oscuro para dibujar bajo colores translúcidos.",
                              "params": {"width": "Ancho.", "height": "Alto.", "size": "Tamaño de celda."}},
})

_section("ui", "Fechas y horas", {
    "pyzed.ui.Calendar": {
        "desc": "Un componente con un mes donde elegir un día (`mode=\"single\"`), un rango (`\"range\"`: el primer clic lo empieza y el segundo lo termina) o varios días (`\"multiple\"`). El título abre una cuadrícula de meses y después de años. Tras un clic recibe el teclado: las flechas mueven, Enter elige y Re Pág/Av Pág cambian de mes. Ver la página [Calendario](/pyzed/es/library/calendar/).",
        "params": {"value": "Una fecha (`datetime.date` o `\"2026-10-22\"`), un par `(inicio, fin)` o una lista de fechas, según `mode`.",
                   "mode": '`"single"`, `"range"` o `"multiple"`.', "min": "El primer día que se puede elegir.",
                   "max": "El último día que se puede elegir.",
                   "disabled": 'Días que no se pueden elegir: fechas, nombres de día en inglés (`"sunday"`) o `"weekends"`.',
                   "first_weekday": '`"monday"`, `"sunday"` o `"saturday"`.', "months": "Meses que se ven uno al lado del otro.",
                   "week_numbers": "Muestra el número de semana ISO de cada fila.", "show_outside": "Muestra los días de los meses vecinos.",
                   "today_button": "Añade un enlace Hoy.", "on_change": "Recibe `event.value` (una fecha, una tupla o una lista).",
                   "on_month": "Recibe `event.value`, el `(año, mes)` que se muestra."},
        "members": False,
        "example": """
            ui.Calendar(self.day, on_change=lambda e: setattr(self, "day", e.value))
            ui.Calendar(self.stay, mode="range", months=2, on_change=lambda e: setattr(self, "stay", e.value))
        """,
    },
    "pyzed.ui.DatePicker": {
        "desc": "Un componente: un campo de fecha que abre un calendario debajo, en una ventana emergente que ningún panel recorta. Se puede escribir en `format` (Enter o salir del campo lo lee); tras un clic, ↑/↓ mueven la fecha un día y Re Pág/Av Pág un mes sin abrir nada, Alt+↓ abre el calendario y Escape lo cierra. Ver la página [Selector de fecha](/pyzed/es/library/date-picker/).",
        "params": {"value": "La fecha (`datetime.date`, texto ISO o `None`).", "format": 'Cómo se escribe: `"DD/MM/YYYY"`, `"MMM D, YYYY"`... (ver `format_date`).',
                   "placeholder": "Pista mientras está vacío (por defecto, el formato).", "min": "La primera fecha.", "max": "La última fecha.",
                   "disabled_dates": "Días que no se pueden elegir (como en `Calendar`).", "first_weekday": '`"monday"`, `"sunday"` o `"saturday"`.',
                   "week_numbers": "Muestra los números de semana en el calendario.", "clearable": "Muestra una x que lo vacía.",
                   "today_button": "Añade un enlace Hoy al calendario.", "disabled": "Lo atenúa.", "invalid": "Pinta el borde con el color de error.",
                   "on_change": "Recibe `event.value`: un `datetime.date` o `None`.", "on_open": "Se abrió el calendario.", "on_close": "Se cerró el calendario."},
        "members": False,
        "example": """
            ui.DatePicker(self.due, format="DD/MM/YYYY", on_change=lambda e: setattr(self, "due", e.value))
        """,
    },
    "pyzed.ui.DateRangePicker": {
        "desc": "Un componente: un campo para una fecha de inicio y otra de fin, con dos meses y rangos rápidos (Hoy, Últimos 7 días, Este mes...) en su ventana emergente. El texto escrito son dos fechas separadas por `separator`. Ver la página [Selector de rango de fechas](/pyzed/es/library/date-range-picker/).",
        "params": {"value": "`(inicio, fin)`: fechas, texto ISO o `None`.", "format": "Cómo se escribe cada fecha.", "separator": "Texto entre las dos fechas.",
                   "placeholder": "Pista mientras está vacío.", "min": "La primera fecha.", "max": "La última fecha.",
                   "disabled_dates": "Días que no se pueden elegir.", "first_weekday": '`"monday"`, `"sunday"` o `"saturday"`.',
                   "months": "Meses que se ven uno al lado del otro.", "presets": "Muestra los rangos rápidos.", "clearable": "Muestra una x que lo vacía.",
                   "disabled": "Lo atenúa.", "invalid": "Pinta el borde con el color de error.",
                   "on_change": "Recibe `event.value`: `(inicio, fin)`.", "on_open": "Se abrió el calendario.", "on_close": "Se cerró el calendario."},
        "members": False,
        "example": """
            ui.DateRangePicker(self.period, on_change=lambda e: setattr(self, "period", e.value))
        """,
    },
    "pyzed.ui.TimePicker": {
        "desc": "Un componente: un campo de hora con columnas de horas y minutos (y segundos, y AM/PM con un `format` de 12 horas) en una ventana emergente. Tras un clic, ↑/↓ la cambian `minute_step` minutos. Ver la página [Selector de hora](/pyzed/es/library/time-picker/).",
        "params": {"value": "La hora (`datetime.time`, `\"14:30\"` o `None`).", "format": '`"HH:mm"`, `"HH:mm:ss"`, `"h:mm A"`...',
                   "placeholder": "Pista mientras está vacío.", "minute_step": "Minutos entre los que se ofrecen.", "min": "La primera hora.",
                   "max": "La última hora.", "clearable": "Muestra una x que lo vacía.", "disabled": "Lo atenúa.",
                   "invalid": "Pinta el borde con el color de error.", "on_change": "Recibe `event.value`: un `datetime.time` o `None`.",
                   "on_open": "Se abrió la lista.", "on_close": "Se cerró la lista."},
        "members": False,
        "example": """
            ui.TimePicker(self.alarm, format="h:mm A", minute_step=15, on_change=lambda e: setattr(self, "alarm", e.value))
        """,
    },
    "pyzed.ui.format_date": {
        "desc": "Escribe una fecha con un patrón de marcas: `YYYY` 2026, `YY` 26, `MMMM` octubre, `MMM` oct, `MM` 10, `M` 10, `DD` 05, `D` 5, `dddd` lunes, `ddd` lun, `HH`/`hh` horas, `mm` minutos, `ss` segundos, `A` AM/PM y `[texto]` tal cual. Un patrón con `%` es de `strftime`. Los nombres de meses y días siguen el idioma de `pyzed.i18n`.",
        "params": {"value": "Una fecha, un datetime, texto ISO o `None` (da `\"\"`).", "fmt": "El patrón.", "language": "Un idioma para los nombres en lugar del actual."},
        "example": 'ui.format_date(day, "dddd, D [de] MMMM [de] YYYY")   # "lunes, 5 de octubre de 2026"',
    },
    "pyzed.ui.parse_date": {
        "desc": "Lee una fecha escrita con un patrón de `format_date` (meses en el idioma actual o en inglés); el ISO `YYYY-MM-DD` siempre funciona. Devuelve `None` si el texto no es una fecha.",
        "params": {"text": "El texto.", "fmt": "El patrón.", "language": "El idioma de los nombres."},
    },
    "pyzed.ui.format_time": {"desc": "Escribe una hora (o `\"14:30\"`) con un patrón como `\"h:mm A\"`.",
                             "params": {"value": "Un `datetime.time` o texto.", "fmt": "El patrón."}},
    "pyzed.ui.parse_time": {"desc": "Lee una hora: `\"14:30\"`, `\"2:30 PM\"`, `\"14:30:05\"`, primero con `fmt`. `None` si no lo es.",
                            "params": {"text": "El texto.", "fmt": "El patrón."}},
})

_section("ui", "Sistema", {
    "pyzed.ui.file_input": {
        "desc": "Un campo de ruta con un botón que abre el diálogo de archivos del sistema, para que nadie escriba una ruta a mano. Ver la página [Selector de archivos](/pyzed/es/library/file-input/).",
        "params": {"mode": '`"open"` (un archivo), `"open_many"` (una lista), `"save"` o `"folder"`.',
                   "filters": 'Archivos que se muestran: `{"Imágenes": "png jpg"}` o `"Imágenes: png, jpg"`.', "title": "El título del diálogo.",
                   "directory": "Dónde se abre el diálogo (por defecto, la carpeta de la ruta actual).", "file_name": "El nombre que propone al guardar.",
                   "button": "Texto para el botón en lugar de un icono de carpeta.", "editable": "`False` impide escribir la ruta.",
                   "invalid": "Pinta el borde con el color de error.", "on_change": "Recibe la ruta (una lista con `\"open_many\"`)."},
        "example": 'ui.file_input(self.photo, self.set_photo, filters={"Imágenes": "png jpg"})',
    },
    "pyzed.ui.system.pick": {
        "desc": "El diálogo de archivos del sistema como un `Command`: devuélvelo desde un callback y `then` recibe lo que eligió el usuario (una ruta, una lista de rutas con `\"open_many\"`, o `None` si cancela). `ui.file_input` lo usa.",
        "params": {"then": "Se llama con el resultado.", "mode": '`"open"`, `"open_many"`, `"save"` o `"folder"`.',
                   "title": "El título del diálogo.", "filters": 'Archivos que se muestran: `{"Imágenes": "png jpg"}` o `"Imágenes: png, jpg"`.',
                   "directory": "Dónde se abre el diálogo.", "file_name": "El nombre que propone al guardar."},
        "example": 'ui.button("Abrir…", lambda: ui.system.pick(self.cargar, filters="Texto: txt, md"))',
    },
    "pyzed.ui.DropZone": {
        "desc": "Un componente que recibe archivos arrastrados desde el explorador de archivos del sistema y soltados en la ventana, y abre el diálogo de archivos con un clic. Se ilumina mientras se arrastran archivos sobre la ventana y guarda las rutas soltadas en `files`. El gancho `on_file_drop` de la ventana entrega cada archivo a la zona bajo el puntero, si no a una cuyo `accept` incluya su tipo. Ver la página [Zona para soltar](/pyzed/es/library/drop-zone/).",
        "params": {"text": "El texto principal (por defecto: Suelta archivos aquí).", "hint": "La línea de debajo.", "icon_name": "Su icono.",
                   "accept": 'Extensiones (`["png", "jpg"]`), patrones (`"*.tar.gz"`) o `"folder"`; vacío acepta todo.',
                   "multiple": "`False` se queda solo con el último archivo.", "browse": "Un clic abre el diálogo de archivos.",
                   "show_files": "Lista los archivos bajo el texto (cada uno con una x).", "files": "Las rutas soltadas.",
                   "disabled": "No recibe nada.", "live": "`False` lo dibuja sin recibir archivos (el lienzo del diseñador).",
                   "on_drop": "Recibe `event.value`: una ruta soltada (una vez por archivo).", "on_files": "Recibe `event.value`: la lista de archivos.",
                   "on_reject": "Recibe una ruta que no acepta.", "on_enter": "Se arrastran archivos sobre la ventana.",
                   "on_leave": "El arrastre salió sin soltar."},
        "members": False,
        "example": 'ui.DropZone(accept=["png", "jpg"], on_drop=lambda e: self.photos.append(e.value))',
    },
})

_section("ui", "Agente", {
    "pyzed.ui.ToolCall": {
        "desc": "Un componente para una acción de un agente de IA, dibujada como en el panel Agent de Zed: una línea con su icono, lo que hace y dónde (se despliega para mostrar la entrada y la salida), o una tarjeta para las ediciones y los comandos, con el diff o la salida. Mientras `status` es `\"waiting\"` pregunta en la propia tarjeta: Permitir siempre, Permitir o Rechazar. Mira [Agentes de IA](/pyzed/es/editor/ai-agents/).",
        "params": {"title": "Lo que hace (\"Editar archivo\").", "detail": "Sobre qué trabaja, en letra monoespaciada.",
                   "kind": "El tipo de ACP: `read`, `edit`, `delete`, `move`, `search`, `execute`, `think`, `fetch` u `other` (su icono).",
                   "status": "`pending`, `running`, `waiting`, `done`, `failed`, `rejected` o `canceled`.",
                   "input": "Los argumentos (un dict o texto).", "output": "La respuesta (texto o un dict).",
                   "images": "Bytes PNG que se muestran bajo la salida.",
                   "diffs": "Los cambios que hizo: dicts `{\"path\", \"old\", \"new\"}`, que se muestran como diffs de colores (mira `ui.diff_view`).",
                   "progress": "Lo que imprimió hasta ahora (la salida de un comando); sus últimas líneas se ven bajo la cabecera mientras corre.",
                   "allow_always": "Muestra Permitir siempre.",
                   "theme": "Tema.", "on_allow": "Se pulsó Permitir.", "on_allow_always": "Se pulsó Permitir siempre.",
                   "on_deny": "Se pulsó Rechazar."},
        "example": """
            ui.ToolCall(title="Editar archivo", detail="ui/main.py", kind="edit", status=self.status,
                        on_allow=lambda e: self.answer(True), on_deny=lambda e: self.answer(False))
        """,
    },
    "pyzed.ui.Plan": {
        "desc": "Un componente para el plan de un agente: una lista de pasos con `hechos/total` en la cabecera, que la pliega.",
        "params": {"steps": "Dicts `{\"step\": texto, \"status\": \"pending\" | \"in_progress\" | \"done\"}`.",
                   "running": "Hace girar el paso en curso.", "theme": "Tema."},
        "example": 'ui.Plan(steps=[{"step": "Añadir el formulario", "status": "done"}, {"step": "Conectarlo", "status": "in_progress"}])',
    },
    "pyzed.ui.EditsBar": {
        "desc": "Un componente con los archivos que cambió un agente, como la barra de cambios de Zed: `3 archivos cambiados` con Rechazar todo y Conservar todo, que se despliega en una fila por archivo con sus líneas, Rechazar y Conservar.",
        "params": {"files": "Dicts u objetos con `path` y, opcionalmente, `added` y `removed` (líneas).", "theme": "Tema.",
                   "on_keep": "Conservar todo.", "on_reject": "Rechazar todo.", "on_keep_file": "Conservar en un archivo (`event.value` es su ruta).",
                   "on_reject_file": "Rechazar en un archivo.", "on_open": "Se hizo clic en un archivo."},
        "example": 'ui.EditsBar(files=[{"path": "ui/main.py", "added": 12, "removed": 3}], on_keep=lambda e: self.keep())',
    },
    "pyzed.ui.ThreadHistory": {
        "desc": "Un componente para conversaciones anteriores: un buscador y los hilos agrupados por día (Hoy, Ayer, Esta semana, Este mes, Antes), cada uno con un botón para eliminarlo.",
        "params": {"threads": "Dicts u objetos con `id`, `title`, `updated` (una marca de tiempo) y un `detail` opcional.",
                   "selected": "El id del hilo abierto.", "theme": "Tema.", "on_open": "Se eligió un hilo (`event.value` es su id).",
                   "on_delete": "Se pulsó eliminar en un hilo."},
        "example": "ui.ThreadHistory(threads=self.threads, on_open=lambda e: self.open(e.value))",
    },
    "pyzed.ui.AuthPrompt": {
        "desc": "Un componente que pide iniciar sesión, como Zed cuando un agente lo necesita: un botón por cada forma de entrar y, mientras una está en curso, qué pasa (el navegador o una terminal está abierto), un código para escribir si lo hay, Abrir la página otra vez y Cancelar.",
        "params": {"title": "El título.", "detail": "Una línea debajo.", "methods": "Dicts con `id`, `name` y, opcionalmente, `description` e `icon`; el primero es el principal.",
                   "waiting": "El id del método en curso (`\"\"` si no hay).", "waiting_text": "Lo que se muestra mientras espera.",
                   "code": "Un código para escribir (inicio de sesión por dispositivo).", "url": "La página que se abrió.", "error": "Un error a mostrar.",
                   "icon_name": "El icono.", "theme": "Tema.", "on_pick": "Se eligió un método (`event.value` es su id).",
                   "on_cancel": "Cancelar.", "on_open_url": "Abrir la página otra vez.", "on_copy": "Se copió el código."},
        "example": 'ui.AuthPrompt(title="Entrar en Gemini", methods=[{"id": "google", "name": "Entrar con Google"}], on_pick=self.sign_in)',
    },
    "pyzed.ui.ServiceRow": {
        "desc": "Un componente para algo que usa un agente (un servidor MCP, un agente externo, una skill), como las filas de los ajustes de agentes de Zed: un punto de estado, el nombre y el comando, un interruptor, un botón principal y un menú `⋯`.",
        "params": {"name": "Nombre.", "detail": "El comando o la URL, en letra monoespaciada.", "summary": "Una línea sobre él.",
                   "icon_name": "El icono.", "status": "`running`, `starting`, `error`, `off`, `installed`, `missing` o `update` (el color del punto).",
                   "status_text": "El tooltip del punto; se muestra bajo el nombre en errores y actualizaciones.", "version": "Una versión o un origen.",
                   "enabled": "El interruptor (`None` lo oculta).", "busy": "Muestra un indicador de carga.", "primary": "Texto del botón principal (Actualizar, Instalar…).",
                   "actions": "Entradas `ui.MenuItem` del menú `⋯`.", "theme": "Tema.", "on_toggle": "Se cambió el interruptor.",
                   "on_primary": "Se pulsó el botón principal."},
        "example": 'ui.ServiceRow(name="github", detail="npx -y @modelcontextprotocol/server-github", status="running", enabled=True)',
    },
    "pyzed.ui.Catalog": {
        "desc": "Un componente para cosas que instalar con un buscador (agentes de un registro, servidores, skills…): cada fila muestra Instalar, Instalado o Actualizar a una versión nueva.",
        "params": {"items": "Dicts u objetos con `id`, `name` y, opcionalmente, `version`, `description`, `installed` y `update`.",
                   "busy": "El id que se está instalando (un indicador de carga).", "height": "Alto de la lista.", "theme": "Tema.",
                   "on_install": "Se pulsó Instalar o Actualizar (`event.value` es el id)."},
        "example": "ui.Catalog(items=self.registry, busy=self.installing, on_install=lambda e: self.install(e.value))",
    },
    "pyzed.ui.context_meter": {"desc": "Cuánto se llenó la ventana de contexto de un modelo, como el contador de tokens de Zed: un anillo pequeño y `48k / 200k`, amarillo pasado el 80 % y rojo pasado el 95 %.",
                               "params": {"used": "Tokens en uso.", "limit": "La ventana del modelo.", "theme": "Tema."}},
    "pyzed.ui.format_tokens": {"desc": "Un número de tokens corto: `950`, `4.5k`, `48k`, `1.25M`.", "params": {"count": "Tokens."}},
    "pyzed.ui.diff_view": {"desc": "Un cambio tal como lo muestra Zed en un hilo: el nombre del archivo y las líneas cambiadas (en verde las añadidas, en rojo las quitadas) con unas pocas líneas alrededor.",
                           "params": {"diff": "Un dict con `path`, `old` y `new` (los textos antes y después).", "theme": "Tema.",
                                      "max_lines": "Líneas que se muestran antes de `… N líneas más`.",
                                      "height": "Lo más que crece, en píxeles; las demás líneas se desplazan dentro (las largas, de lado)."},
                           "example": 'ui.diff_view({"path": "main.py", "old": "x = 1\\n", "new": "x = 2\\n"})'},
})

_section("ui", "Instrumentos", {
    "pyzed.ui.led": {
        "desc": "Un LED redondo de la marca Pyzed: encendido con un brillo suave en el color `led` del tema (ámbar en los temas Pyzed) o apagado en `led_off`.",
        "params": {"on": "Encendido o no.", "color": "Token de color o hex en lugar de `led`.", "size": "Diámetro.",
                   "glow": "`False` lo dibuja sin brillo."},
        "example": """
            pz.row([ui.led(self.recording), ui.label("REC", mono=True)], spacing=6, align="center")
        """,
    },
    "pyzed.ui.led_toggle": {
        "desc": "Un interruptor que muestra su estado con un LED junto a una etiqueta mono en mayúsculas, como los de SNAP y GUÍAS del lienzo de Pyzed Design.",
        "params": {"label": "Texto (se muestra en mayúsculas).", "on": "El estado.", "on_toggle": "Recibe el estado nuevo.",
                   "color": "Token de color o hex del LED.", "tooltip": "Texto del tooltip.", "keys": "Atajo que muestra el tooltip.",
                   "height": "Alto."},
        "example": """
            ui.led_toggle("Snap", self.snap, lambda on: setattr(self, "snap", on))
        """,
    },
    "pyzed.ui.lcd": {
        "desc": "Un display LCD: las partes en mono ámbar sobre el color `display` del tema, separadas por barras tenues (`None` y `\"\"` se omiten).",
        "params": {"parts": "Textos o números.", "size": "Tamaño del texto.", "height": "Alto (`None` se ajusta al texto).",
                   "color": "Token de color o hex del texto en lugar de `display_text`."},
        "example": """
            ui.lcd(f"{self.fps} FPS", "wgpu")
        """,
    },
    "pyzed.ui.theme_rack": {
        "desc": "Temas para elegir como un rack de módulos: un LED encendido en el actual, su nombre, ocho muestras de sus colores y una luna o un sol para oscuro y claro. Lo usan los Ajustes de Pyzed Design.",
        "params": {"themes": "Objetos `Theme` (`pz.themes.all()`).", "current": "Nombre del tema actual.",
                   "on_pick": "Se llama con el nombre del tema pulsado.", "columns": "Módulos por fila."},
        "example": """
            ui.theme_rack(pz.themes.all(), self.theme.name, lambda name: setattr(self, "theme", name))
        """,
    },
})
_section("theme", "Logo (pyzed.brand)", {
    "pyzed.brand.mark": {
        "desc": "La marca de Pyzed (la pitón que dibuja la «p») como widget SVG teñido con un color del tema.",
        "params": {"size": "Alto en píxeles.", "color": "Token de color o hex (`text_accent` por defecto).", "theme": "Tema."},
        "example": """
            ui.title_bar([pz.brand.mark(16), ui.label("Mi app")], [])
        """,
    },
    "pyzed.brand.wordmark": {
        "desc": "El logotipo «pyzed», con la pitón como su «p»; la versión oscura en temas oscuros.",
        "params": {"height": "Alto en píxeles.", "theme": "Tema."},
    },
})


_section("ui", "Selector de iconos", {
    "pyzed.ui.IconPicker": {
        "desc": "Un componente para elegir un icono de Lucide: un buscador (nombres y etiquetas), un desplegable de categorías y una cuadrícula que solo construye las filas visibles. Enter elige la primera coincidencia. `on_change` recibe el nombre del icono (`\"\"` si se quita); devuélvelo en `value`. Ver la página [Selector de iconos](/pyzed/es/library/icon-picker/).",
        "params": {"value": "El nombre del icono elegido.", "columns": "Iconos por fila.", "height": "Alto de la cuadrícula.",
                   "clearable": "Muestra un botón que quita el icono.", "autofocus": "Da el foco al buscador al aparecer.",
                   "on_change": "Recibe `event.value`."},
        "example": """
            ui.IconPicker(value=self.icon, on_change=lambda e: setattr(self, "icon", e.value))
        """,
    },
    "pyzed.ui.icon_picker_dialog": {
        "desc": "Un diálogo con un `IconPicker` que elige con un clic; úsalo como diálogo de `ui.dialog_layer`. El buscador recibe el foco.",
        "params": {"value": "El icono actual.", "on_pick": "Se llama con el nombre del icono pulsado (`\"\"` si se quita).",
                   "on_close": "El botón de cerrar.", "title": "Por defecto: \"Elegir un icono\", traducido.", "columns": "Iconos por fila.",
                   "clearable": "Muestra el botón \"Sin icono\".", "key": "Clave del componente, para varios selectores en una vista.",
                   "theme": "Tema."},
        "example": """
            ui.dialog_layer(page, ui.icon_picker_dialog(self.icon, self.pick, on_close=self.close) if self.picking else None,
                            on_dismiss=self.close)
        """,
    },
    "pyzed.ui.icon_grid": {
        "desc": "La cuadrícula de iconos sola, virtualizada: solo se construyen las filas visibles, así que miles de iconos cuestan lo mismo que unos pocos.",
        "params": {"names": "Nombres de iconos, en orden.", "on_pick": "Se llama con el nombre pulsado.", "selected": "El nombre resaltado.",
                   "columns": "Iconos por fila.", "cell": "Lado de cada celda en píxeles.", "height": "Alto de la cuadrícula.",
                   "id": "Id del desplazable, para `Command.scroll_to`.", "theme": "Tema.",
                   "cursor": "El icono en el que está el teclado, con borde.",
                   "on_move": "Se llama con el icono al que mueven las flechas; con él la cuadrícula atiende el teclado."},
    },
})

# -- Todo lo demás, descrito por los docstrings del código ---------------------
# Las entradas con "docstring": True no muestran tabla de parámetros (se describen en el texto);
# en español cada una necesita su "desc", traducción del docstring completo.
_D = {"docstring": True}


def _d(desc, **extra):
    """Una entrada ``docstring`` con su traducción (sangría quitada)."""
    import inspect

    return {**_D, "desc": inspect.cleandoc(desc), **extra}


_section("app", "Hot reload", {
    "pyzed.hot_reload.enable": _d("Inicia el hot reload para `app` (una instancia de `App` en marcha) y devuelve el reloader."),
    "pyzed.hot_reload.current": _d("El `Reloader` activo, o `None` cuando el hot reload está apagado."),
    "pyzed.hot_reload.is_reloading": _d("`True` mientras una recarga vuelve a ejecutar los módulos."),
    "pyzed.hot_reload.enabled_by_env": _d("Si `PYZED_RELOAD` pide hot reload (`1`, `true`, `yes` u `on`)."),
    "pyzed.hot_reload.Reloader": _d("""
        Vigila los archivos del proyecto y recarga el código modificado en una app en marcha.

        `app` es la instancia de `App` en marcha. `paths` son carpetas o archivos extra que
        vigilar; por defecto se vigila la carpeta del módulo que define la clase de la app.
        `interval` es cada cuántos segundos se comprueba si hay cambios.

        La mayoría de los programas nunca crean uno a mano: lo hace `pz.run(app, reload=True)`.
    """),
    "pyzed.hot_reload.ReloadError": _d("Lo lanza `view()` mientras la última recarga haya fallado; la ventana muestra su mensaje."),
    "pyzed.hot_reload.Change": _d("""
        Lo que una recarga cambió en una clase (ver `Reloader.changes`): `name`, los métodos
        cambiados (`changed`), nuevos (`added`) y quitados (`removed`), los atributos que los objetos
        vivos recibieron del nuevo `__init__` (`new_state`) y los que tomaron su nuevo valor inicial
        (`updated_state`).
    """),
    "pyzed.hot_reload.remember": _d("""
        Guarda (una vez) los valores iniciales simples de `obj`, para que una recarga sepa qué cambió la app.

        El runtime lo llama para la app, cada ventana y cada componente; llámalo para otros objetos
        creados después de iniciar el hot reload solo si quieres que también se actualicen sus valores iniciales.
    """),
}, before="Idiomas")
_section("app", "Eventos y componentes", {
    "pyzed.component.State": _d("El valor por defecto de una variable de estado declarada en la clase (ver `state`)."),
    "pyzed.component.StateInfo": _d("Una variable de estado declarada con `pz.state`: su nombre, anotación, valor por defecto y descripción."),
    "pyzed.component.PropInfo": _d("Una prop: su nombre, anotación de tipo (puede ser un texto) y valor por defecto."),
    "pyzed.component.find": _d("La clase de componente registrada como `type_name` (ver `Component.type_name`)."),
    "pyzed.component.registered": _d("Todas las subclases de `Component` definidas hasta ahora que deben aparecer en el diseñador."),
    "pyzed.component.render_pass": _d("""
        Registra los componentes renderizados mientras `owner` (una ventana) ejecuta su `view()`.

        Los componentes que no se vuelven a renderizar se desmontan al final. El runtime lo hace
        en cada ventana; úsalo tú solo para renderizar componentes fuera de una ventana.
    """),
    "pyzed.events.EventInfo": _d("La documentación de un evento: su grupo y qué informa."),
    "pyzed.events.accepts_argument": _d("""
        Si `handler` recibe el evento: tiene un parámetro posicional obligatorio o `*args`.

        Los parámetros con valor por defecto no cuentan, así que `lambda i=i: ...` se llama sin nada.
        La respuesta se guarda en caché por función.
    """),
})
_section("app", "Eventos y componentes", {
    "pyzed.component.LIFECYCLE_EVENTS": {"desc": "Los nombres de los eventos de ciclo de vida que lanza todo componente (`mount`, `unmount`...).", "no_signature": True},
    "pyzed.events.CATALOG": {"desc": "Todos los nombres de evento que conoce Pyzed, con su `EventInfo` (qué lo lanza y qué contiene `event.value`).", "no_signature": True},
    "pyzed.events.COMMON": {"desc": "Los eventos que acepta todo widget con `widget.on(...)` (clic, hover, foco, teclas...).", "no_signature": True},
})
_section("app", "Idiomas", {
    "pyzed.i18n.normalize": _d('`"es-AR"`, `"es_AR.UTF-8"` -> `"es_ar"`.'),
})
_section("widgets", "Layout", {
    "pyzed.layout.FlexItem": _d("Un hijo de `pz.flex` con su propio tamaño; se crea con `pz.flex_item`."),
})
_section("app", "Referencia integrada", {
    "pyzed.reference.Browser": _d("""
        Lo que muestra un visor de la referencia: el texto buscado, la página abierta y el historial atrás/adelante.

        `ui.reference_browser(browser)` lo dibuja; sus botones y enlaces llaman a los métodos de abajo.
    """),
    "pyzed.reference.Entry": _d("Una página de la referencia, tal como la muestran los resultados de búsqueda y la lista de clases."),
    "pyzed.reference.Page": _d("Una página completa: la entrada a la que pertenece y su cuerpo en Markdown."),
    "pyzed.reference.Provider": _d("""
        Una sección de la referencia que viene de otro sitio que no son las páginas de la API de la librería.

        `entries(lang)` lista sus páginas, `page(id, lang)` construye una (`None` si el id no es suyo)
        y `lookup(symbol)` convierte un nombre escrito en código en uno de sus ids.
    """),
    "pyzed.reference.register": _d("Añade una sección a la referencia (reemplaza la que tenga el mismo `name`)."),
    "pyzed.reference.entries": _d("Todas las páginas de la referencia, en el orden de la lista de clases (primero los controles del diseñador, luego la librería)."),
    "pyzed.reference.sections": _d("La lista de clases: `[(sección, [(grupo, [entradas]), ...]), ...]` en orden."),
    "pyzed.reference.search": _d("""
        Las entradas que coinciden con `query`: primero los nombres exactos, luego los que empiezan por él y después el resto.

        Cada palabra debe aparecer en el título, el grupo o el resumen (`"tab bar"` encuentra `ui.tab_bar`).
    """),
    "pyzed.reference.page": _d("La página con `id` (`KeyError` si no existe)."),
    "pyzed.reference.lookup": _d('El id de la página sobre un nombre escrito en código (`"pz.text"`, `"ui.button"`, `"Theme"`...).'),
    "pyzed.reference.languages": _d("Los idiomas en los que están las descripciones de la API."),
    "pyzed.reference.tables_as_lists": _d("""
        Tablas de Markdown convertidas en listas (`- primera celda: las otras celdas`).

        Para visores cuyas tablas no parten las celdas largas, como `ui.reference_browser` en una pestaña estrecha.
        Los bloques de código no se tocan.
    """),
    "pyzed.reference.display_name": _d('`"pyzed.text"` -> `"pz.text"`, `"pyzed.ui.button"` -> `"ui.button"`.'),
    "pyzed.reference.summary": _d("La primera frase de un texto Markdown, sin formato (para listas y resultados de búsqueda)."),
})
_section("ui", "Consola, errores y ayuda", {
    "pyzed.ui.reference_browser": _d("""
        La referencia integrada, como la de Godot: una lista de clases con búsqueda junto a la página abierta.

        `browser` es un `pyzed.reference.Browser` (guárdalo en el estado de tu app); al hacer clic en entradas,
        enlaces y en los botones atrás/adelante cambia. `on_open_url(url)` recibe los enlaces que salen de la
        referencia (la web, GitHub...):

        ```python
        self.help = reference.Browser("pyzed.ui.button")
        ...
        ui.reference_browser(self.help, on_open_url=abrir_en_navegador)
        ```
    """),
})
_section("widgets", "Estilos", {
    "pyzed.style.global_style": _d("El estilo fijado con `set_style` (`None` si no hay)."),
    "pyzed.style.named_styles": _d("Los estilos definidos con `define_style`, por nombre."),
    "pyzed.style.apply_global": _d("`view` con el estilo global de una ventana: las propiedades de texto completan lo que los textos no fijan."),
    "pyzed.style.themed": _d("`theme` con el color de texto, el fondo, el color de borde, el tamaño y el radio de un estilo global."),
    "pyzed.style.to_hex": _d('Cualquier color como `"#rrggbb"` o `"#rrggbbaa"` (con los tokens del tema resueltos).'),
    "pyzed.style.paint_from_dict": _d("Reconstruye un `Gradient` o un `Paint` guardado con `to_dict()`."),
})

PAGES.append({
    "slug": "designer",
    "title": "Diseñador visual (pyzed.designer)",
    "description": "Referencia de la API de pyzed.designer: ejecuta, abre y crea formularios desde código Python, y registra componentes y plantillas.",
    "order": 10,
    "intro": """
        `pyzed.designer` es el lado en código del [diseñador visual](/pyzed/es/editor/): ejecuta archivos
        `.pzform`, abre formularios como ventanas, crea formularios en código y amplíal panel Insertar con
        tus propios componentes y plantillas. Los [componentes diseñados](/pyzed/es/editor/component-designer/)
        (`.pzcomp`) también se cargan desde aquí.

        ```python
        from pyzed import designer

        designer.run("ui/main.pzform", reload=True)
        ```
    """,
    "sections": [
        ("Ejecutar formularios", {
            "pyzed.designer.run": _d("""
                Ejecuta el formulario de `path` con toda la lógica conectada en el diseñador.

                `reload=True` activa el hot reload: guardar el formulario (desde el diseñador o a mano)
                o su módulo de handlers actualiza la ventana en marcha sin reiniciarla. `None`
                sigue a `PYZED_RELOAD`, como `pz.run`.
            """),
            "pyzed.designer.load": _d("Lee un archivo `.pzform`."),
            "pyzed.designer.open_form": _d("""
                Carga un `.pzform` y sus handlers en una `FormApp` lista para `run()` o `screenshot()`.

                Si el formulario pertenece a un proyecto (ver `pyzed.project`), primero se activa el proyecto
                para que sus handlers puedan importar el backend y los paquetes de su `.venv`.
            """),
            "pyzed.designer.open_window": _d("Un `Command` que abre `form` en una ventana nueva (los argumentos son los de `form_window`)."),
            "pyzed.designer.form_window": _d("""
                Una `FormWindow` para `form` (una ruta o nombre de `.pzform`, o un `Form`), lista para abrirse.

                Un formulario cargado de un archivo recibe su módulo de handlers; un `Form` creado en código usa
                `handlers` (un dict de funciones). `data` llega al formulario nuevo como `form.data`.
            """),
            "pyzed.designer.new_form": _d("""
                Crea `path` (se añade `.pzform` si falta) y su módulo de handlers a partir de `template`.

                El formulario toma el nombre del archivo (`order-details.pzform` -> `OrderDetails`).

                Devuelve la ruta del formulario. Lanza `FileExistsError` si ya existe, salvo con `overwrite`.
            """),
            "pyzed.designer.save": _d("Escribe `form` en `path` (se añade `.pzform` cuando no tiene extensión)."),
            "pyzed.designer.open_document": _d("Abre un `.pzform` como `Document` o un `.pzcomp` como `SceneDocument`."),
            "pyzed.designer.design": _d("Abre el diseñador visual, opcionalmente sobre un archivo `.pzform` (que se crea al guardar por primera vez)."),
        }),
        ("Formularios y controles", {
            "pyzed.designer.Form": _d("""
                Una ventana diseñada visualmente: sus ajustes, sus controles (en orden z) y sus eventos.

                `theme` es cualquier nombre de tema registrado; `accent`, `radius` y `font_size`
                lo ajustan sin escribir un archivo de tema. `style` es el estilo global del formulario
                (`pz.Style.to_dict()`), aplicado a toda la ventana. `grid` es el paso de ajuste del diseñador.
            """),
            "pyzed.designer.Control": _d("""
                Un componente colocado en un formulario.

                `x`, `y`, `width` y `height` están en píxeles lógicos relativos al área cliente del
                formulario, o a la esquina superior izquierda de `parent` cuando el control está dentro de un
                contenedor (un panel, un group box, una fila flex...). `props` guarda las propiedades propias
                del componente (`text`, `checked`...) y `events` asocia nombres de evento (`"click"`) a
                nombres de función handler. `layout` guarda opciones que lee el layout del padre, como
                `grow` en una fila flex o `span` en una grid. `style` guarda propiedades de estilo tipo CSS
                (`pz.Style.to_dict()`: fondo, borde, radio, fuente...) que se dibujan por encima de las props.
            """),
            "pyzed.designer.Event": _d("Lo que recibe un handler además del formulario: quién lo lanzó, qué evento y su valor."),
            "pyzed.designer.FormApp": _d("""
                Un formulario como ventana principal de la aplicación.

                `path` (lo fija `open_form`) es el archivo `.pzform`; con el hot reload activo, guardarlo
                o guardar su módulo de handlers actualiza la ventana en marcha.
            """),
            "pyzed.designer.FormWindow": _d("Un formulario en una ventana extra (`form.open(...)`, `designer.open_window` y la vista previa del diseñador)."),
            "pyzed.designer.Document": _d("""
                Un formulario abierto en el diseñador.

                `code` es el texto del módulo de handlers, guardado en memoria y escrito junto al
                formulario al hacer `save`. `selection` guarda nombres de controles, el principal primero.
            """),
        }),
        ("Enlace de datos y validación", {
            "pyzed.designer.binding.check": _d("""
                El mensaje de la primera regla que `value` incumple, o `None` si las cumple todas.

                `required` (una casilla marcada para casillas e interruptores), `min_length`, `max_length`, `pattern`
                (una expresión regular que todo el texto debe cumplir), `min` y `max`. `message`, si está, sustituye
                el mensaje predeterminado. Los valores vacíos solo incumplen `required`.
            """),
            "pyzed.designer.binding.translate": _d('`value` con los textos `@clave` buscados en el idioma actual (o el indicado); las listas se traducen elemento a elemento y `@@` representa una `@` literal.'),
            "pyzed.designer.binding.read": _d('El campo en `path` de `data` (dicts, listas y objetos), o `default` si falta.'),
            "pyzed.designer.binding.write": _d('Fija el campo en `path` de `data`, creando por el camino los dicts que falten.'),
            "pyzed.designer.binding.has": _d('Si `data` tiene un campo en `path`.'),
            "pyzed.designer.binding.evaluate": _d('El valor de `bind` para `data`: el campo si es una ruta, si no la expresión de Python evaluada sobre los campos de los datos. Lanza un error si falta el campo o la expresión es incorrecta.'),
            "pyzed.designer.binding.bound_prop": _d('La propiedad que enlaza un control de tipo `type_` (`None` si no se puede enlazar).'),
            "pyzed.designer.binding.two_way": _d('Si un control de tipo `type_` escribe en los datos lo que cambia el usuario.'),
            "pyzed.designer.binding.rules_for": _d('Las reglas de validación que tienen sentido para `type_` (ninguna para los controles de visualización).'),
            "pyzed.designer.binding.load_texts": _d('Carga los catálogos de traducción del formulario en `path`: `locales/` junto a él y en las carpetas superiores, hasta la raíz del proyecto. Devuelve los idiomas encontrados.'),
            "pyzed.designer.binding.BIND_PROPS": {"desc": "La propiedad que enlaza cada tipo de control y si el usuario la edita (en los dos sentidos): `{tipo: (propiedad, dos_sentidos)}`.", "no_signature": True},
        }),
        ("Componentes", {
            "pyzed.designer.Component": _d("Una entrada del panel Insertar: cómo se ve, se comporta y se configura un control de este `type`."),
            "pyzed.designer.Prop": _d("""
                Una propiedad que se muestra en la rejilla de propiedades del diseñador.

                `kind` elige el editor: text, multiline, number, bool, color, choice (de
                `choices`), list (un elemento por línea), rows (filas separadas por comas, la primera es la
                cabecera) o icon (un nombre de icono de Lucide).
            """),
            "pyzed.designer.RenderContext": _d("""
                Lo que necesita el `render` de un componente: el tema y una forma de lanzar eventos.

                `live` es `False` en el diseñador, donde los callbacks son marcadores inertes para que
                los controles se vean habilitados pero no hagan nada.
            """),
            "pyzed.designer.register": _d("Añade (o reemplaza) un componente en el panel Insertar."),
            "pyzed.designer.component": _d("Devuelve el componente registrado para `type_`; lanza `KeyError` con la lista de tipos conocidos."),
            "pyzed.designer.all_components": _d("Devuelve todos los componentes registrados, en orden de registro."),
            "pyzed.designer.categories": _d("Devuelve los componentes registrados agrupados por `category` (secciones del panel Insertar), en orden de registro."),
            "pyzed.designer.Template": _d("Un punto de partida para formularios nuevos."),
            "pyzed.designer.register_template": _d("Añade (o reemplaza, por nombre) una plantilla del diálogo \"Nuevo formulario\"; la devuelve."),
            "pyzed.designer.templates": _d("Devuelve las plantillas de formulario registradas, en orden de registro."),
        }),
        ("Componentes diseñados", {
            "pyzed.designer.new_component": _d("""
                Un componente diseñado nuevo (aún sin guardar; llama a `save()`): su escena y una clase vacía.

                `extends` es el `.pzcomp` de un componente del que heredar: la clase nueva deriva
                de él y empieza con sus controles, propiedades, eventos y métodos.
            """),
            "pyzed.designer.load_component": _d("""
                Importa la clase del componente guardado en `path` (de nuevo, para recoger los cambios).

                Definir la clase la registra en el panel Insertar, reemplazando una versión anterior. Devuelve
                la clase, o `None` (con el motivo en `errors`) si su código falla al importarse.
            """),
            "pyzed.designer.import_component": _d("""
                La clase del componente diseñado guardado en `scene`, para heredar de ella.

                Una ruta relativa es relativa al módulo que la llama, así que un componente puede extender
                otro que esté a su lado:

                ```python
                Rating = import_component("rating.pzcomp")

                class BigRating(Rating, scene="big_rating.pzcomp"):
                    ...
                ```

                La clase se importa una vez y se reutiliza hasta que cambia su código.
            """),
            "pyzed.designer.discover": _d("""
                Importa todos los componentes diseñados bajo `root` (por defecto, la carpeta actual).

                Los componentes pueden usarse entre sí, así que una importación fallida se reintenta cuando
                los demás ya cargaron (`errors` guarda lo que siga fallando).
            """),
            "pyzed.designer.SceneDocument": _d("""
                Un componente abierto en el diseñador: su escena, el código de su clase, la selección y el deshacer.

                Funcionan todos los comandos de `Document` (colocar, mover, alinear controles...). Los eventos
                de los controles se convierten en métodos de la clase (`def ok_click(self, event)`), y los
                eventos propios del componente son sus métodos de ciclo de vida (`setup`, `on_mount`...).
                Las propiedades y los eventos personalizados se leen de la clase y se escriben de vuelta en ella.
            """),
            "pyzed.designer.Scene": _d("""
                El layout de un componente diseñado: un `Form` cuyo `name` es el nombre de la clase.

                `bindings` asocia un nombre de control a `{propiedad del control: expresión}`; la
                expresión (normalmente una propiedad del componente, como `value`, o cualquier expresión de
                Python sobre ellas, como `f"{value} stars"`) se evalúa en cada render.
            """),
            "pyzed.designer.SceneComponent": _d("""
                Clase base de los componentes creados en el modo componente del diseñador.

                `scene` es el archivo `.pzcomp` con el layout, relativo al módulo. La etiqueta, el icono,
                la categoría, la descripción y el tamaño por defecto en el panel Insertar salen de la escena
                salvo que la clase los fije.
            """),
            "pyzed.designer.render": _d("Dibuja `control` a su tamaño (con sus props, o los valores por defecto del componente si faltan)."),
        }),
        ("Ayudas de layout", {
            "pyzed.designer.align": _d("""
                Alinea controles en `edge` (left, center, right, top, middle, bottom).

                Con `to` (p. ej. el rectángulo del formulario) se alinean a él; si no, a los límites de la
                selección, o al formulario cuando se pasa un solo control mediante `to`.
            """),
            "pyzed.designer.distribute": _d('Reparte tres o más controles con el mismo espacio en `"horizontal"` o `"vertical"`.'),
            "pyzed.designer.same_size": _d('Da a todos los controles el `"width"`, `"height"` o `"both"` de `reference` (el primero).'),
            "pyzed.designer.snap": _d("Redondea `value` al múltiplo más cercano de `grid` (sin cambios si está desactivado)."),
            "pyzed.designer.smart_guides": _d("""
                Ajusta un rectángulo en movimiento a los bordes y centros de `others` y del formulario.

                Devuelve `(dx, dy, lines)`: la corrección a aplicar y las líneas guía a dibujar
                (como cajas finas `(x1, y1, x2, y2)`), como las guías de alineación de Figma o Qt Designer.
            """),
            "pyzed.designer.anchored": _d("""
                Dónde va un control cuando su formulario pasa del tamaño `design` al tamaño `actual`.

                Como los anclajes de WinForms: un borde anclado al formulario mantiene su distancia a ese
                lado; anclado a ambos lados se estira; anclado a ninguno mantiene su posición
                relativa (los controles centrados siguen centrados).
            """),
        }),
        ("App del diseñador", {
            "pyzed.designer.Designer": _d("El editor visual de formularios.", members=False),
            "pyzed.designer.EditorSettings": _d(
                "Los ajustes del editor de código del diseñador (un dataclass): `theme`, `font_size`, `tab_size`, "
                "`hard_tabs`, `convert_indentation`, `backspace_unindent`, `repeat_delay`, `repeat_rate`, "
                "`show_whitespace`, `wrap`, `line_numbers`, `highlight_line`, `autocomplete`, `code_lens`, "
                "`inline_diagnostics`, `format_on_apply`, `auto_close`, `folding`, `minimap`, `cursor_shape`, "
                "`cursor_blink`, `ty` y `ruff`."
            ),
            "pyzed.designer.History": _d("Instantáneas de un formulario: `push` tras una edición, y luego `undo`/`redo` para moverse entre ellas."),
            "pyzed.designer.theme_for": _d("El tema con el que se ejecuta un formulario: su tema base más los ajustes de acento, radio, fuente y fondo."),
            "pyzed.designer.COMMON_EVENTS": {"desc": "Los eventos que cualquier control puede manejar en el panel Eventos del diseñador.", "no_signature": True},
            "pyzed.designer.FORM_EVENTS": {"desc": "Los eventos del propio formulario (`load`, `close`, `resize`, `key`...).", "no_signature": True},
        }),
    ],
})

_section("widgets", "Animaciones con línea de tiempo", {
    "pyzed.Clip": _d("""
        Una línea de tiempo con nombre de `length` segundos, con pistas (`tracks`) y llamadas (`calls`).

        `loop` es `"none"` (se reproduce una vez y se queda en el último fotograma), `"loop"` o
        `"pingpong"`. Por defecto `length` es el tiempo de la última key o llamada. Ver la guía
        [Animaciones con línea de tiempo](/pyzed/es/animation/timeline/).
    """),
    "pyzed.Track": _d("""
        Una propiedad que cambia con el tiempo: `Track("card:opacity", {0: 0, 0.5: 1})`.

        La ruta es `"objetivo:propiedad"` para una propiedad de widget o `":atributo"` para un
        atributo de la app. `keys` es `{tiempo: valor}`, una lista de tuplas `(tiempo, valor)` o
        `(tiempo, valor, easing)`, u objetos `Key`. `easing` es la curva por defecto entre keys
        (`"linear"`, como en Godot) e `interpolation="discrete"` mantiene cada valor hasta la
        siguiente key. Con `enabled=False` la pista queda en el clip sin reproducirse.
    """),
    "pyzed.Key": _d("Un valor en un tiempo de una pista; `easing` es la curva hasta la siguiente key (la de la pista si es `None`)."),
    "pyzed.Call": _d("""
        Un método que se llama a los `time` segundos: `Call(1.2, "play_sound", "ding")`.

        `method` es el nombre de un método de la app (el `owner` del reproductor) o una función; `args`
        se le pasan. Lo que devuelve (un `Command`, un mensaje...) se trata como lo que devuelve un callback.
    """),
    "pyzed.AnimationPlayer": _d("""
        Reproduce `Clip`s sobre widgets y el estado de la app, con reproducir, pausar, buscar, velocidad y cola.

        `sources` son clips, objetos `AnimationLibrary` y rutas `.pzanim`. Dale a cada widget su
        objetivo con `widget.animate(player["card"])`. Las pistas de atributos (`":score"`) y las
        `Call` usan el `owner` del reproductor: la app (o ventana) que lo guarda en un atributo, que
        se encuentra sola, o el que le pases.

        - `autoplay`: el clip que se reproduce al crear el reproductor.
        - `speed`: la velocidad de todos los clips (`play` la multiplica).
        - `on_started(name)`/`on_finished(name)`: se llaman cuando un clip empieza y cuando termina
          (nunca en clips en bucle); pueden no recibir argumentos.
        - `fps`: cada cuánto se actualizan los atributos mientras suena un clip con pistas de atributos.
    """),
    "pyzed.AnimationLibrary": _d("""
        Clips con nombre que se guardan juntos en un archivo `.pzanim` y se reutilizan.

        `AnimationLibrary([intro, idle], name="ui")`; `lib["intro"]`, `lib.add(clip)`,
        `lib.remove("idle")`, `lib.save("ui.pzanim")` y `AnimationLibrary.load(ruta)`. Un
        reproductor que recibe una biblioteca con `name` llama a sus clips `"ui/intro"`, como Godot.
    """),
    "pyzed.load_animations": _d("La biblioteca guardada en un archivo `.pzanim`."),
})

# -- Métodos y propiedades ------------------------------------------------------
# El texto de cada miembro de clase en "Métodos y propiedades" (en inglés sale del docstring).
_section("widgets", "Animación", {
    "pyzed.Animation": _d("""
        Una animación por keyframes, como una regla CSS `@keyframes` con su timing.

        `keyframes` es una lista de frames `{propiedad: valor}` (repartidos por igual; un frame puede
        fijar `offset` y `easing`) o un dict de offsets (`0` a `1`, `"50%"`, `"from"`, `"to"`) a
        frames. Una propiedad que falte al principio o al final sale del valor propio del widget o
        vuelve a él, y `None` nombra ese valor explícitamente:

        ```python
        pz.Animation([{"opacity": 0, "y": 12}, {"opacity": 1, "y": 0}], duration=250)
        pz.Animation({0: {"scale": 1}, "50%": {"scale": 1.1}, 1: {"scale": 1}}, repeat="infinite")
        ```

        Los demás campos son los valores por defecto que sobrescriben las opciones de `animate()`.
        `category` y `description` dicen a los editores dónde y cómo mostrar un preset.
    """),
    "pyzed.Trigger": _d("""
        Inicia una animación desde tu código, como un botón que pulsas en un manejador.

        Guarda uno en la app, pásalo a `animate(on=...)` en `view()` y llama a `fire()` cada vez que
        la animación deba reproducirse (desde el principio, aunque siga en marcha):

        ```python
        class Login(pz.App):
            def __init__(self):
                self.error = pz.Trigger()

            def view(self):
                return ui.input(self.clave, self.poner_clave).animate("shake", on=self.error)

            def enviar(self):
                if not self.comprobar():
                    self.error.fire()          # el campo tiembla ahora
        ```

        No se reproduce nada cuando el widget aparece: solo `fire()` la inicia. `count` dice cuántas
        veces se disparó. `fire` acepta e ignora cualquier argumento, así que puede ser un callback:
        `ui.button("Temblar", self.error.fire)`.
    """),
    "pyzed.define_animation": _d("""
        Da nombre a una animación para que `animate(nombre)` la reproduzca; la devuelve.

        `define_animation("wiggle", [{"x": 0}, {"x": -4}, {"x": 4}, {"x": 0}], duration=300)`
    """),
    "pyzed.presence": _d("""
        Muestra `content` y, cuando cambia `key`, anima la salida del contenido anterior (`exit`)
        mientras entra el nuevo (`enter`), como transiciones entre páginas:

        ```python
        pz.presence(self.vista_pagina(), key=self.pagina, enter="slide_in_right", exit="fade_out")
        ```

        `id` distingue unas presences de otras (por defecto es el lugar desde donde se llama, así que
        da uno cuando la misma línea crea varias). `duration` y `easing` sobrescriben los de ambas animaciones.
    """),
    "pyzed.stagger": _d("""
        `items` con la misma animación, cada uno empezando `step` milisegundos después del anterior
        (una lista que entra en cascada):

        ```python
        pz.column(pz.stagger([fila(i) for i in items], "fade_in_up", step=30))
        ```
    """),
    "pyzed.set_reduced_motion": _d("""
        Apaga el movimiento (`True`) o lo vuelve a encender: las animaciones muestran al instante su estado de reposo.

        Por defecto Pyzed sigue el ajuste de accesibilidad "reducir movimiento" del sistema (se lee al
        arrancar la app, ver `pyzed.system_reduced_motion`). `True` o `False` lo reemplazan (por ejemplo
        desde los ajustes de tu app, o en tests) y `None` vuelve a seguir al sistema. La variable de
        entorno `PYZED_REDUCED_MOTION` (`1` o `0`) también lo reemplaza.
    """),
    "pyzed.system_reduced_motion": _d("Si el sistema pide a las apps reducir el movimiento (`None` si no se sabe)."),
    "pyzed.animation.reduced_motion": _d("Si el movimiento reducido está encendido."),
    "pyzed.animation.animation": _d("La animación llamada `name` (un preset o una definida con `define_animation`)."),
    "pyzed.animation.presets": _d("Las animaciones con nombre (todas, o una `category`: entrance, exit, attention, interaction, loop)."),
    "pyzed.animation.ease": _d("""
        `easing` en `t` (0 a 1), la curva que usan las animaciones: `ease("ease_out", 0.5)`.

        Útil para animar tus propios dibujos (`pz.canvas`) con las mismas curvas.
    """),
    "pyzed.animation.window_animations": _d("La animación que reproduce una ventana al abrirse (o cerrarse), según su `transition` y `exit_transition` (una lista vacía si no tiene)."),
    "pyzed.animation.PRESETS": {"desc": "Todas las animaciones con nombre (los presets incluidos y los añadidos con `define_animation`), asociadas a su `Animation`. Ver [la lista de presets](/pyzed/es/animation/presets/).", "no_signature": True},
    "pyzed.animation.CATEGORIES": {"desc": "Categorías de presets: `entrance` (entrada), `exit` (salida), `attention` (atención), `interaction` (interacción) y `loop` (bucle).", "no_signature": True},
    "pyzed.animation.EASINGS": {"desc": "Nombres de easing (`linear`, `ease`, `ease_out_cubic`, `ease_out_back`, `spring`...). `animate()` también acepta Béziers cúbicas `(x1, y1, x2, y2)` y `\"steps(n)\"`.", "no_signature": True},
    "pyzed.animation.TRIGGERS": {"desc": "Qué reproduce una animación: `mount`, `hover`, `press`, `focus`, `click`, `active` y `manual` (cada vez que cambia `key`; un `pz.Trigger` pasado a `on=` lo usa).", "no_signature": True},
    "pyzed.animation.PROPERTIES": {"desc": "Las propiedades que cambian las animaciones y transiciones: `opacity`, `x`, `y`, `scale`, `background`, `border_color`, `color`, `radius`, `border_width`, `glow` y `glow_color`.", "no_signature": True},
    "pyzed.animation.WINDOW_TRANSITIONS": {"desc": "Nombres para `Window.transition` (`fade`, `zoom`, `pop`, `slide_up`, `slide_down`, `slide_left`, `slide_right`) asociados a sus presets `(apertura, cierre)`.", "no_signature": True},
})

MEMBERS = {
    # Referencia integrada
    "pyzed.reference.Browser.open": "Muestra la página `id` (devuelve `False` si no existe).",
    "pyzed.reference.Browser.open_symbol": "Muestra la página sobre un nombre escrito en código; devuelve si encontró una.",
    "pyzed.reference.Browser.back": "Vuelve a la página anterior.",
    "pyzed.reference.Browser.forward": "Va a la página siguiente después de volver atrás.",
    "pyzed.reference.Browser.set_query": "Cambia el texto buscado.",
    "pyzed.reference.Browser.toggle": "Pliega o despliega una sección de la lista de clases.",
    "pyzed.reference.Browser.results": "Las entradas que coinciden con el texto buscado.",
    "pyzed.reference.Browser.page": "La página mostrada (`None` antes de abrir una).",
    "pyzed.reference.Browser.follow": "Gestiona un enlace de una página: los internos abren su página; si no, devuelve la URL que hay que abrir.",
    "pyzed.reference.Page.id": "El id de la entrada.",
    "pyzed.reference.Page.title": "El título de la entrada.",
    "pyzed.Theme.is_dark": "Si el aspecto del tema es oscuro.",
    "pyzed.AutoTheme.pick": "Devuelve el tema oscuro si `dark` es verdadero; si no, el claro.",
    # App y Window
    "pyzed.App.subscriptions": "Temporizadores y streams que deben estar activos ahora mismo (se reevalúa tras cada update).",
    "pyzed.App.run": "Abre la ventana y bloquea hasta que la app termina.",
    "pyzed.App.screenshot": "Renderiza el estado actual fuera de pantalla (sin GPU ni display) en un PNG.",
    "pyzed.Window.view": "Devuelve el widget raíz de la ventana; las subclases deben sobrescribirlo.",
    "pyzed.Window.update": "Gestiona un mensaje producido en esta ventana (por defecto lo reenvía a la app).",
    "pyzed.Window.on_close": "Se llama cuando el usuario pide cerrar la ventana. Devuelve `False` para mantenerla abierta.",
    "pyzed.Window.on_file_hover": "Un archivo arrastrado desde el sistema está sobre la ventana: ilumina la `ui.DropZone` donde caería.",
    "pyzed.Window.on_file_drop": "Se soltó un archivo del sistema en la ventana (una vez por archivo): va a una `ui.DropZone`.",
    "pyzed.Window.on_file_leave": "Los archivos arrastrados sobre la ventana salieron sin soltarse.",
    "pyzed.Window.is_open": "Si la ventana está abierta ahora.",
    "pyzed.Window.open": "Un comando que abre esta ventana: `return settings.open()`.",
    "pyzed.Window.close": "Un comando que cierra esta ventana: `on_press=self.close`.",
    "pyzed.Window.drag": "Un comando que empieza a mover la ventana (para barras de título propias).",
    "pyzed.Window.minimize": "Un comando que minimiza la ventana.",
    "pyzed.Window.toggle_maximize": "Un comando que maximiza la ventana, o la restaura si está maximizada.",
    "pyzed.Window.frame_menus": "Los menús a la izquierda de la barra de título de un marco propio (`frame = \"custom\"`): una lista de `ui.Menu`.",
    "pyzed.Window.resolved_theme": "El tema concreto que usa ahora esta ventana (con los colores y tamaños de su estilo global).",
    "pyzed.Window.set_fullscreen": "Un comando que pone la ventana en pantalla completa (en `monitor`, un índice de `pz.monitors()`; `exclusive` toma la pantalla), o en ventana con `False`.",
    "pyzed.Window.set_window_level": "Un comando que mantiene la ventana sobre (`\"top\"`) o bajo (`\"bottom\"`) las demás, o la devuelve a `\"normal\"`.",
    "pyzed.Device.replace": "Una copia con algunos campos cambiados: `pz.devices.PROFILES[\"tv\"].replace(scale=1.5)`.",
    "pyzed.Device.window_defaults": "Las opciones de ventana que este perfil da a una ventana que las deja por defecto.",
    "pyzed.Device.tune": "`rendering` (un `pz.Rendering`) con el nivel de calidad y `self.rendering` completando los ajustes que deja por defecto.",
    "pyzed.Monitor.size": "`(ancho, alto)` en píxeles lógicos.",
    "pyzed.Monitor.position": "`(x, y)` de la esquina superior izquierda en el escritorio.",
    "pyzed.Window.refresh": "Vuelve a dibujar una ventana `isolated` en la próxima actualización (desde cualquier hilo); las demás ventanas se dibujan tras cada actualización de todos modos.",
    "pyzed.Window.set_direction": "Fija la dirección de escritura de la ventana (`\"ltr\"`, `\"rtl\"`, `\"auto\"` o `None`) y la vuelve a dibujar: `app.set_direction(\"rtl\")` refleja todo el diseño. Ver `pyzed.bidi`.",
    "pyzed.Window.resolved_direction": "La dirección de escritura que usa ahora esta ventana, `\"ltr\"` o `\"rtl\"`: su propia `direction`, si no la de la app y si no la de `pz.set_direction` (`\"auto\"` por defecto).",
    "pyzed.Window.resolved_style": "El estilo global de esta ventana: `pz.set_style` con su propio `style` (o el de la app) encima.",
    "pyzed.Event.position": "`(x, y)`.",
    "pyzed.Event.size": "`(width, height)`.",
    "pyzed.Event.screen": "`(screen_x, screen_y)`, o `None` cuando la plataforma no informa de dónde están las ventanas.",
    # Dock
    "pyzed.Dock.side_of": "Devuelve el lado en que está acoplado un panel: su posición guardada si es válida, si no `panel.side`.",
    "pyzed.Dock.groups": "Devuelve los paneles agrupados por lado (están todos los lados, quizá con una lista vacía).",
    "pyzed.Dock.snapshot": "Devuelve la disposición como un dict simple (`positions`, `sizes`, `active`, `hidden`).",
    "pyzed.Dock.changed": "Emite `layout` con la instantánea actual.",
    "pyzed.Dock.move": "Acopla un panel en otro lado y lo hace la pestaña activa allí.",
    "pyzed.Dock.select": "Hace de `panel_id` la pestaña activa en `side` (un clic en la pestaña) y emite `layout`.",
    "pyzed.Dock.toggle": "Muestra u oculta un lado entero.",
    "pyzed.Dock.resized": "Guarda el nuevo `size` (en píxeles) de `side` tras arrastrar su borde y emite `layout`.",
    "pyzed.Dock.start_drag": "Empieza a arrastrar la pestaña de un panel: aparecen las zonas de soltar y se cierra el menú de la pestaña.",
    "pyzed.Dock.end_drag": "Termina el arrastre de una pestaña y oculta las zonas de soltar, recordando el panel para un `drop` tardío.",
    "pyzed.Dock.drop": "Mueve el panel arrastrado a `side` al soltarlo en esa zona; no hace nada si no hay ninguno.",
    "pyzed.Dock.tab": "Construye la pestaña de un panel en la cabecera de un lado.",
    "pyzed.Dock.move_menu": "Construye el menú contextual que mueve `panel` a cualquier lado distinto de `side`.",
    "pyzed.Dock.side_view": "Construye un lado: una cabecera con las pestañas de los paneles sobre el contenido del panel activo.",
    "pyzed.Dock.drop_zones": "Construye las cuatro zonas de soltar (una por lado) que se muestran sobre el dock mientras se arrastra una pestaña.",
    # Component
    "pyzed.Component.create": "Una instancia suelta (sin renderizar ni ciclo de vida), útil en tests: `c.render()`.",
    "pyzed.Component.setup": "Se llama una vez antes del primer render (las props ya están puestas): inicializa aquí el estado.",
    "pyzed.Component.render": "Devuelve los widgets de este componente (se llama en cada render).",
    "pyzed.Component.on_mount": "Se llama tras el primer render; puede devolver un `Command` o un mensaje.",
    "pyzed.Component.on_unmount": "Se llama cuando el componente deja de renderizarse.",
    "pyzed.Component.emit": "Lanza el evento personalizado `name`: llama al handler que el padre pasó como `on_<name>`.",
    "pyzed.Component.provide": "Valores que comparte con todos los componentes que dibuja (se leen con `pz.use_context`).",
    "pyzed.Component.context": "El valor compartido más cercano llamado `name` (ver `pz.provide`).",
    "pyzed.Component.refresh": "Vuelve a dibujar el componente en el próximo `view()`, aunque sus props y su estado sean los mismos.",
    "pyzed.Component.handles": "Si el padre pasó un handler para el evento personalizado `name`.",
    "pyzed.Component.describe": "El primer párrafo del docstring (se muestra en el diseñador).",
    "pyzed.Component.designer_spec": "Este componente como entrada del panel Insertar del diseñador (`pyzed.designer.Component`).",
    "pyzed.component.PropInfo.required": "Si la prop no tiene valor por defecto y hay que pasarla.",
    # Hot reload
    "pyzed.hot_reload.Reloader.watch": "Llama a `callback(path)` en el hilo de la UI cada vez que cambia `path`.",
    "pyzed.hot_reload.Reloader.project_modules": "Los módulos cargados cuyos archivos pertenecen al proyecto, por ruta de archivo.",
    "pyzed.hot_reload.Reloader.scan": "Revisa una vez cada archivo vigilado y devuelve los que cambiaron.",
    "pyzed.hot_reload.Reloader.start": "Arranca el hilo vigilante y hace de este el reloader actual.",
    "pyzed.hot_reload.Reloader.stop": "Deja de vigilar archivos.",
    "pyzed.hot_reload.Reloader.reload": "Recarga ahora el código de los archivos de `changed` (llámalo en el hilo de la UI).",
    # Estilos
    "pyzed.Style.get": "Devuelve el valor de una propiedad (se aceptan alias), o `default` si no está fijada.",
    "pyzed.Style.merge": "Un estilo nuevo con `styles` y `props` encima de este.",
    "pyzed.Style.without": "Un estilo nuevo sin estas propiedades.",
    "pyzed.Style.text": "Solo las propiedades de texto (lo que un estilo pasa a los textos de dentro).",
    "pyzed.Style.to_dict": "Las propiedades en formato apto para JSON (los gradientes y pinturas pasan a ser dicts).",
    "pyzed.Style.from_dict": "Crea un estilo a partir de datos hechos con `to_dict` (se aceptan alias).",
    "pyzed.Gradient.to_value": '`(angle, [(offset, "#rrggbbaa"), ...])`, la forma que los widgets aceptan como `gradient=`.',
    "pyzed.Gradient.to_dict": 'Devuelve el gradiente como datos listos para JSON: `{"type": "linear", "angle", "stops"}`.',
    "pyzed.Mask.at": "Devuelve la opacidad (0 a 1) en `offset` (0 a 1), interpolando entre paradas.",
    "pyzed.Mask.to_dict": 'Devuelve la máscara como datos listos para JSON: `{"angle", "stops"}`.',
    "pyzed.Paint.resolve": "`(color, gradient)`: lo que dibuja un contenedor (uno de los dos es `None`).",
    "pyzed.Paint.to_dict": "Devuelve la pintura como datos listos para JSON: `fill`, `opacity` y `mask` cuando la hay.",
    # pyzed.ui
    "pyzed.ui.Log.write": "Añade una línea con nivel `level` (de `source`, con `detail` y `origin`), llama a `on_write` y devuelve la entrada.",
    "pyzed.ui.Log.find": "La entrada con número `entry_id`, o `None` si ya no está.",
    "pyzed.ui.LogEntry.line": "La entrada como una línea de texto (hora, nivel y origen, y `detail` debajo).",
    "pyzed.ui.LogSelection.click": "Selecciona tras un clic en la línea `entry_id`; `shown` son los ids de las líneas en pantalla, en orden.",
    "pyzed.ui.LogSelection.select": "Selecciona exactamente `ids` (todas las líneas visibles, para Ctrl+A).",
    "pyzed.ui.LogSelection.clear": "No selecciona nada.",
    "pyzed.ui.LogSelection.keep": "Olvida las líneas seleccionadas que ya no están en `entries` (limpiadas o descartadas).",
    "pyzed.ui.ErrorInfo.from_exception": "Describe `err`. `prefer(ruta)` elige los frames que pueden ser su origen (gana el último); por defecto, los que están fuera de la librería estándar, los paquetes instalados y Pyzed.",
    "pyzed.ui.ErrorInfo.current": "La excepción que se está manejando (dentro de un `except`), o `None`.",
    "pyzed.ui.ErrorInfo.summary": "`Tipo: mensaje` (solo el tipo si el mensaje está vacío).",
    "pyzed.ui.ErrorInfo.location": "`archivo.py:12` del origen, o `\"\"`.",
    "pyzed.ui.ErrorInfo.report": "Todo como texto plano, para pegarlo en un informe de error.",
    "pyzed.ui.Log.clear": "Quita todas las entradas.",
    "pyzed.ui.Log.counts": "Devuelve cuántas líneas hay por nivel, contando las repeticiones plegadas.",
    "pyzed.ui.Log.text": "Todo (o las entradas con número en `ids`) como texto plano, para copiar.",
    "pyzed.ui.Log.capturing": "Si `sys.stdout`/`sys.stderr` se están copiando al log.",
    "pyzed.ui.Log.capture": "Copia `sys.stdout`/`sys.stderr` al log (siguen llegando a la terminal).",
    "pyzed.ui.Log.release": "Deja de capturar y restaura los streams originales.",
    "pyzed.ui.Log.pipe": "Lee una tubería de un subproceso (bytes o texto) línea a línea hacia el log, en un hilo en segundo plano.",
    "pyzed.ui.LogEntry.clock": "La hora local de la entrada como `HH:MM:SS`.",
    "pyzed.ui.Column.value": "Devuelve el valor de esta columna para `row`: `key(row)`, un elemento de dict o un atributo.",
    "pyzed.ui.TreeNode.is_folder": "Si el nodo es una carpeta (tiene una lista `children`, aunque esté vacía).",
    "pyzed.ui.TreeNode.from_paths": 'Crea un árbol a partir de rutas del estilo `"src/main.rs"`. Las carpetas van primero.',
    "pyzed.ui.TreeNode.sort": "Ordena los hijos recursivamente: primero las carpetas, luego por nombre sin distinguir mayúsculas.",
    "pyzed.ui.Tab.for_file": "Una pestaña para el archivo `path`: su nombre como etiqueta y el icono y color de archivo correspondientes.",
    # ColorPicker
    # IconPicker
    "pyzed.ui.ToolCall.toggle": "Despliega o pliega la entrada y la salida de la herramienta.",
    "pyzed.ui.ToolCall.card": "Si se dibuja como tarjeta: una edición, un comando o una llamada que espera tu permiso.",
    "pyzed.ui.Plan.toggle": "Despliega o pliega la lista de pasos.",
    "pyzed.ui.EditsBar.toggle": "Despliega o pliega la lista de archivos cambiados.",
    "pyzed.ui.ThreadHistory.set_query": "Filtra el historial por `text`.",
    "pyzed.ui.ThreadHistory.visible": "Las conversaciones cuyo título tiene todas las palabras de la búsqueda.",
    "pyzed.ui.ServiceRow.toggle_menu": "Abre o cierra el menú de acciones de la fila.",
    "pyzed.ui.Catalog.set_query": "Filtra el catálogo por `text`.",
    "pyzed.ui.Catalog.visible": "Los elementos cuyo id, nombre o descripción tienen todas las palabras de la búsqueda.",
    "pyzed.ui.IconPicker.move": "Lleva el teclado al icono `name` de la cuadrícula.",
    "pyzed.ui.IconPicker.set_query": "Filtra la cuadrícula por `text` (nombres y etiquetas).",
    "pyzed.ui.IconPicker.set_group": "Muestra solo los iconos de la categoría `key` (`\"\"` para todos).",
    "pyzed.ui.IconPicker.matches": "Los iconos que se muestran: los de la categoría elegida que coinciden con la búsqueda, los mejores primero.",
    "pyzed.ui.IconPicker.pick": "Selecciona `name` y emite `change`.",
    "pyzed.ui.IconPicker.on_mount": "Desplaza la cuadrícula hasta el icono elegido y, con `autofocus`, da el foco al buscador.",
    "pyzed.ui.ColorPicker.parts": "`(stops, angle, mask, opacity)`: una sola parada y sin ángulo para un color liso.",
    "pyzed.ui.ColorPicker.build": "Convierte `(stops, angle, mask, opacity)` de nuevo en un color, un `Gradient` o un `Paint`.",
    "pyzed.ui.ColorPicker.publish": "Fija el valor a partir de las partes, descarta el texto hex a medio escribir y emite `change`.",
    "pyzed.ui.ColorPicker.current": "Devuelve el color hex que se está editando (el de la parada seleccionada).",
    "pyzed.ui.ColorPicker.set_color": "Cambia el color de la parada seleccionada por `color` y publica el resultado.",
    "pyzed.ui.ColorPicker.hsva": "Devuelve el color editado como `(h, s, v, a)`, cada uno de 0 a 1.",
    "pyzed.ui.ColorPicker.key_sv": "Mueve el marcador de saturación/valor con las flechas.",
    "pyzed.ui.ColorPicker.key_hue": "Mueve el tono un grado con las flechas.",
    "pyzed.ui.ColorPicker.key_alpha": "Mueve el alfa con las flechas.",
    "pyzed.ui.ColorPicker.end_hex": "Enter en el campo hex: muestra el color tal como se entendió.",
    "pyzed.ui.ColorPicker.key_stop": "Una tecla en una parada del gradiente: las flechas la mueven, Enter la elige y Supr la quita.",
    "pyzed.ui.ColorPicker.key_mask_stop": "Una tecla en una parada de la máscara: las flechas la mueven, Enter la elige y Supr la quita.",
    "pyzed.ui.ColorPicker.pick_sv": "Fija la saturación y el valor al pulsar o arrastrar en el área de saturación/valor.",
    "pyzed.ui.ColorPicker.pick_hue": "Fija el tono al pulsar o arrastrar en la barra de tono.",
    "pyzed.ui.ColorPicker.pick_alpha": "Fija el alfa al pulsar o arrastrar en la barra de alfa.",
    "pyzed.ui.ColorPicker.type_hex": "Gestiona lo que se escribe en el campo hex: aplica el texto en cuanto es un color hex válido.",
    "pyzed.ui.ColorPicker.set_alpha_percent": "Fija el alfa desde el campo de porcentaje (0 a 100).",
    "pyzed.ui.ColorPicker.set_mode": 'Cambia entre `"Solid"` y `"Gradient"`.',
    "pyzed.ui.ColorPicker.set_angle": "Fija el ángulo del gradiente en grados (o el de la máscara, sobre un color liso).",
    "pyzed.ui.ColorPicker.select_stop": "Selecciona para editar la parada del gradiente en `index`.",
    "pyzed.ui.ColorPicker.move_stop": "Mueve una parada del gradiente adonde se pulsa la barra o según el `dx` de un arrastre.",
    "pyzed.ui.ColorPicker.add_stop": "Añade una parada del gradiente donde se hace clic en la barra, con el color que el gradiente tiene ahí.",
    "pyzed.ui.ColorPicker.remove_stop": "Quita la parada del gradiente seleccionada (un gradiente conserva al menos dos).",
    "pyzed.ui.ColorPicker.toggle_mask": "Con `on` añade una máscara que va de opaco a transparente; si no, quita la máscara.",
    "pyzed.ui.ColorPicker.select_mask_stop": "Selecciona para editar la parada de la máscara en `index`.",
    "pyzed.ui.ColorPicker.move_mask_stop": "Mueve una parada de la máscara adonde se pulsa la barra o según el `dx` de un arrastre, manteniendo las paradas ordenadas.",
    "pyzed.ui.ColorPicker.add_mask_stop": "Añade una parada de la máscara donde se hace clic en la barra, con la opacidad que la máscara tiene ahí (como mucho 8).",
    "pyzed.ui.ColorPicker.set_mask_opacity": "Fija la opacidad de la parada de la máscara seleccionada (0 a 1).",
    "pyzed.ui.ColorPicker.remove_mask_stop": "Quita la parada de la máscara seleccionada (una máscara conserva al menos dos).",
    "pyzed.ui.ColorPicker.marker": "Un tirador redondo de color `color` centrado en `(x, y)`.",
    "pyzed.ui.ColorPicker.area": "Una franja redondeada de capas apiladas que informa de dónde se pulsa y se arrastra.",
    "pyzed.ui.ColorPicker.sv_area": "El cuadrado de saturación/valor del tono actual, con un marcador en el color actual.",
    "pyzed.ui.ColorPicker.hue_bar": "La barra de tono arcoíris con un marcador en el tono actual.",
    "pyzed.ui.ColorPicker.alpha_bar": "La barra de alfa (sobre un damero) con un marcador en el alfa actual.",
    "pyzed.ui.ColorPicker.stops_bar": "Una barra que previsualiza `preview` con un tirador arrastrable por cada punto `(offset, value)`.",
    # designer.Form y Control
    "pyzed.designer.Form.get": "Devuelve el control llamado `name`, o `None` si no hay ninguno.",
    "pyzed.designer.Form.names": "Devuelve los nombres de todos los controles, en orden z.",
    "pyzed.designer.Form.children": "Los controles directamente dentro de `name` (el propio formulario con `None`), en orden z.",
    "pyzed.designer.Form.descendants": "Todos los controles dentro de `name`, a cualquier profundidad (los padres antes que sus hijos).",
    "pyzed.designer.Form.ancestors": "Los contenedores que contienen a `name`, del más cercano al más lejano.",
    "pyzed.designer.Form.holders": "Los contenedores que contienen a `control`, del más cercano al más lejano (`ancestors` sin buscarlo por su nombre).",
    "pyzed.designer.Form.walk": "`(control, depth)` en orden de dibujo: cada control y luego lo que contiene.",
    "pyzed.designer.Form.is_inside": "Si el control `name` está dentro de `container`, a cualquier profundidad.",
    "pyzed.designer.Form.unique_name": "El primer `base1`, `base2`... libre (al estilo de Visual Basic).",
    "pyzed.designer.Form.add": "Añade `control` (encima del orden z) y lo devuelve.",
    "pyzed.designer.Form.remove": "Quita controles y todo lo que contienen.",
    "pyzed.designer.Form.rename": "Renombra un control y devuelve el nombre usado en realidad (único y válido).",
    "pyzed.designer.Form.reorder": 'Mueve controles en el orden z: al frente (`"front"`) o al fondo (`"back"`), o un paso adelante (`"forward"`) o atrás (`"backward"`) pasando al siguiente hermano (un control del mismo contenedor) que se solape o, si ninguno se solapa, al siguiente. Solo cuenta el orden entre hermanos: cada contenedor dibuja el suyo.',
    "pyzed.designer.Form.tab_sequence": "Los controles que recorre Tab, en orden: primero los de `tab_order` y después los demás de `eligible` (todos por defecto) en el orden en que se dibujan.",
    "pyzed.designer.Form.set_tab_order": "Guarda `names` como orden de tabulación (se quitan los nombres desconocidos y repetidos; vacío: el orden de dibujo).",
    "pyzed.designer.Form.to_dict": 'Devuelve el formulario como datos listos para JSON: `{"format", "form": ajustes, "controls": [...]}`.',
    "pyzed.designer.Form.from_dict": "Crea un formulario a partir de `data` guardados (ver `to_dict`), ignorando ajustes desconocidos y reparando padres rotos; lanza `ValueError` si no es un formulario de Pyzed.",
    "pyzed.designer.Form.to_json": "Devuelve el formulario como texto JSON indentado (el contenido de un archivo `.pzform`).",
    "pyzed.designer.Form.from_json": "Crea un formulario a partir del texto JSON `text` de un archivo `.pzform`.",
    "pyzed.designer.Form.copy": "Devuelve una copia profunda del formulario y sus controles.",
    "pyzed.designer.Control.min_size": "El `(ancho, alto)` mínimo cuando el control se estira (0: sin límite).",
    "pyzed.designer.Control.max_size": "El `(ancho, alto)` máximo cuando el control se estira (0: sin límite).",
    "pyzed.designer.Control.pivot": "El punto `(x, y)` de 0 a 1 alrededor del que giran la rotación y la escala, y que se queda quieto cuando un límite de tamaño frena el estiramiento.",
    "pyzed.designer.Control.rect": "El `(x, y, width, height)` del control, relativo a su padre (o al formulario).",
    "pyzed.designer.Control.to_dict": "Devuelve el control como datos listos para JSON; `parent`, `layout` y `style` vacíos se omiten.",
    "pyzed.designer.Control.from_dict": "Crea un control a partir de `data` guardados, ignorando claves desconocidas y anclajes no válidos.",
    "pyzed.designer.Control.copy": "Devuelve una copia profunda del control.",
    "pyzed.designer.FormApp.on_start": "Vigila el formulario y su módulo de handlers para el hot reload (si está activo) y luego lanza `load`.",
    "pyzed.designer.FormWindow.on_open": "Lanza el evento `load` del formulario al abrirse la ventana.",
    # designer.Document
    "pyzed.designer.Document.open": "Carga en un documento nuevo el formulario de `path` y el texto de su módulo de handlers (si el archivo existe).",
    "pyzed.designer.Document.code_path": "Dónde se guarda el módulo de handlers, o `None` mientras el formulario no tenga archivo.",
    "pyzed.designer.Document.display_name": "El nombre que se muestra para el documento: su nombre de archivo, o `<nombre del formulario>.pzform` si no está guardado.",
    "pyzed.designer.Document.save": "Escribe el formulario y su módulo de handlers; devuelve la ruta del formulario.",
    "pyzed.designer.Document.commit": "Guarda un paso de deshacer tras una edición (`group` une ediciones repetidas de un mismo campo).",
    "pyzed.designer.Document.undo": "Retrocede un paso; devuelve `False` si no había nada que deshacer.",
    "pyzed.designer.Document.redo": "Rehace un paso deshecho; devuelve `False` si no había nada que rehacer.",
    "pyzed.designer.Document.selected": "Los controles seleccionados, el principal primero (se saltan los nombres que ya no existen).",
    "pyzed.designer.Document.primary": "El control seleccionado principal (el primero), o `None` si no hay nada seleccionado.",
    "pyzed.designer.Document.select": "Selecciona los controles `names` (un nombre, varios, o `None` para ninguno); los nombres desconocidos se ignoran.",
    "pyzed.designer.Document.select_all": "Selecciona todos los controles del formulario.",
    "pyzed.designer.Document.is_selected": "Si el control `name` está seleccionado.",
    "pyzed.designer.Document.add": "Coloca un control nuevo de tipo `type_` (ajustado a la cuadrícula) y lo selecciona.",
    "pyzed.designer.Document.rects": "El rectángulo absoluto de cada control (ver `layout.resolve`).",
    "pyzed.designer.Document.can_contain": "Si el control `name` puede moverse dentro de `container` (`None` es el formulario, que admite cualquiera): debe ser un contenedor distinto del propio control y que no esté dentro de él.",
    "pyzed.designer.Document.reparent": "Mueve controles dentro de `parent` (o al formulario con `None`), dejándolos donde están.",
    "pyzed.designer.Document.wrap": "Mete controles (por defecto, la selección) dentro de un contenedor nuevo de tipo `type_` que los rodea.",
    "pyzed.designer.Document.ungroup": "Saca los hijos de los contenedores seleccionados (donde están en pantalla) y quita los contenedores; los hijos quedan seleccionados. Devuelve los nombres de los contenedores quitados.",
    "pyzed.designer.Document.move_out": "Saca un control de su contenedor y lo pasa al padre de ese contenedor.",
    "pyzed.designer.Document.parent_size": "El tamaño del padre del control `name` (su contenedor o el formulario).",
    "pyzed.designer.Document.set_anchor": "Ancla el control `name` con un preset, palabras o bordes; con `move=True` también lo lleva a ese sitio, a `margin` píxeles del borde.",
    "pyzed.designer.Document.set_anchors": "Ancla varios controles igual, cada uno donde está, en un solo paso de deshacer.",
    "pyzed.designer.Document.set_offset": "Fija la distancia de un lado (`left`, `top`, `right`, `bottom`) del control `name` al de su padre.",
    "pyzed.designer.Document.set_pivot": "Fija el pivote del control `name` (de 0 a 1 en cada eje).",
    "pyzed.designer.Document.reflow": "Tras cambiar el tamaño del formulario (`parent` `None`) o del contenedor `parent` desde `size`, mueve y dimensiona lo que hay dentro según sus anclajes (salvo con `follow_anchors` desactivado).",
    "pyzed.designer.Document.set_layout": "Fija una opción que lee el layout del padre (`grow`, `span`).",
    "pyzed.designer.Document.delete": "Quita los controles seleccionados (y lo que contienen); devuelve los nombres quitados.",
    "pyzed.designer.Document.copy": "Copia la selección, con lo que haya dentro de los contenedores seleccionados.",
    "pyzed.designer.Document.cut": "Copia la selección al portapapeles y la borra; devuelve cuántos controles se copiaron.",
    "pyzed.designer.Document.paste": "Añade copias del portapapeles (desplazadas `offset`) sin sus eventos; conservan su nombre si está libre en este formulario. Con `commit=False` el paso de deshacer lo guarda lo que venga después (un arrastre).",
    "pyzed.designer.Document.clipboard": "Los controles copiados (como datos de `Control.to_dict()`), compartidos por todos los documentos.",
    "pyzed.designer.Document.clipboard_text": "Los controles copiados como JSON para el portapapeles del sistema, para que otro formulario, otra ventana de Pyzed Design o un archivo de texto puedan tomarlos (ver `paste_text`).",
    "pyzed.designer.Document.parse_clipboard": "Los controles del texto del portapapeles escrito por `clipboard_text`, o `None` si contiene otra cosa. Se descartan los controles de un tipo que este Pyzed no conoce.",
    "pyzed.designer.Document.paste_text": "Pega los controles del texto del portapapeles del sistema (ver `clipboard_text`); devuelve los nombres nuevos, o `None` si el texto no contiene controles de Pyzed.",
    "pyzed.designer.Document.set_bind": "Enlaza el control `name` al campo (o, en los controles de visualización, a la expresión) `bind` de `form.data`; `None` o `\"\"` lo desenlaza.",
    "pyzed.designer.Document.set_rule": "Fija la regla de validación `rule` (`required`, `min_length`, `pattern`...) del control `name`; `None`, `\"\"` o `False` la quita.",
    "pyzed.designer.Document.duplicate": "Pega al momento una copia de la selección sin tocar el portapapeles; devuelve los nombres nuevos.",
    "pyzed.designer.Document.size": "El `(width, height)` del formulario en píxeles.",
    "pyzed.designer.Document.nudge": "Mueve `dx`, `dy` píxeles los controles seleccionados (los que no coloca un layout), sin salirse de su contenedor cuando comparten uno; los empujones repetidos se unen en un solo paso de deshacer.",
    "pyzed.designer.Document.align": "Alinea los controles seleccionados en `edge` (ver `geometry.align`): entre sí, al contenedor que lo tiene (o al formulario) cuando solo hay uno seleccionado, o al formulario con `to_form`.",
    "pyzed.designer.Document.center": "Centra la selección (como grupo) en el contenedor que la tiene, o en el formulario.",
    "pyzed.designer.Document.distribute": "Reparte los controles seleccionados con el mismo espacio a lo largo de `axis` (ver `geometry.distribute`).",
    "pyzed.designer.Document.same_size": "Da a los controles seleccionados el ancho, el alto o ambos (`which`) del principal.",
    "pyzed.designer.Document.snap_to_grid": "Ajusta a la cuadrícula del formulario los controles seleccionados (o todos si no hay selección).",
    "pyzed.designer.Document.reorder": "Mueve los controles seleccionados en el orden z (`where`: ver `Form.reorder`).",
    "pyzed.designer.Document.set_tab_order": "Guarda el orden en que Tab mueve el foco (ver `Form.tab_order`); `[]` vuelve al orden de dibujo. Las ediciones con el mismo `group` se unen en un paso de deshacer.",
    "pyzed.designer.Document.set_rect": "Fija la posición y el tamaño del control `name` a partir de `rect` `(x, y, width, height)`, redondeados a píxeles enteros; las ediciones con el mismo `group` se unen en un paso de deshacer.",
    "pyzed.designer.Document.set_prop": "Fija la propiedad `key` del control `name` a `value` (las ediciones repetidas se unen en un paso de deshacer).",
    "pyzed.designer.Document.rewind": "Vuelve a `snapshot` (un `history.snapshot` de antes de unos cambios) sin dejar un paso para rehacerlos; devuelve `False` si nada había cambiado.",
    "pyzed.designer.Document.set_text": "Pone las propiedades `values` del control `name` y el sitio `(x, y, ancho, alto)` que ocupa con ellas (o, sin nombre, los atributos del formulario), en un solo paso de deshacer con los demás cambios de `group`: un texto escrito en el lienzo.",
    "pyzed.designer.Document.set_props": "Pone `value` en la propiedad `key` de varios controles, en un solo paso de deshacer.",
    "pyzed.designer.Document.set_fields": "Cambia un atributo de `Control` (ver `set_field`) en varios controles, en un solo paso de deshacer.",
    "pyzed.designer.Document.change_type": "Convierte el control `name` en un `type_`: conserva su nombre, su sitio, su estilo, sus hijos y las propiedades y los eventos que tienen los dos tipos. Un control con el tamaño inicial de su tipo toma el del nuevo. Devuelve si cambió.",
    "pyzed.designer.Document.set_styles": "Cambia propiedades de estilo de varios controles (`None` en `names` es el estilo global del formulario), en un solo paso de deshacer; un valor `None` quita la propiedad.",
    "pyzed.Trigger.fire": "Reproduce desde el principio las animaciones que usan este disparador.",
    "pyzed.Rendering.from_table": "Crea los ajustes a partir de una tabla `[tool.pyzed.rendering]`, ignorando claves y valores desconocidos.",
    "pyzed.Rendering.to_table": "Los ajustes que no son `\"auto\"`, tal como se escriben en `pyproject.toml`.",
    "pyzed.Rendering.custom": "Si algún ajuste no es `\"auto\"`.",
    "pyzed.Rendering.env": "Las variables de entorno que llevan estos ajustes a Iced y wgpu.",
    "pyzed.Rendering.apply": "Define las variables de `env()` que aún no están definidas (las tuyas mandan); devuelve las que definió.",
    "pyzed.Animation.properties": "Las propiedades que cambian los keyframes, en orden de aparición.",
    "pyzed.Animation.total": "Milisegundos del principio al final (`inf` si se repite para siempre).",
    "pyzed.Animation.with_options": "Una copia con otro timing o disparador (`duration`, `easing`, `on`...).",
    "pyzed.Animation.compile": "Los datos simples que reproduce la parte nativa (los usa `animate()`).",
    "pyzed.Animation.to_dict": "Datos listos para JSON (`Animation.from_dict` los vuelve a leer).",
    "pyzed.Animation.from_dict": "Reconstruye una animación guardada con `to_dict`.",
    "pyzed.Key.to_dict": "Datos listos para JSON (`Key.from_dict` los vuelve a leer).",
    "pyzed.Key.from_dict": "Reconstruye una key guardada con `to_dict`.",
    "pyzed.Track.target": "El objetivo de widget (`\"\"` para un atributo de la app).",
    "pyzed.Track.property": "La propiedad o la ruta del atributo que cambia.",
    "pyzed.Track.value_at": "El valor de la pista a los `time` segundos (`None` si no tiene keys).",
    "pyzed.Track.with_keys": "Una copia con otras keys.",
    "pyzed.Track.to_dict": "Datos listos para JSON (`Track.from_dict` los vuelve a leer).",
    "pyzed.Track.from_dict": "Reconstruye una pista guardada con `to_dict`.",
    "pyzed.Call.to_dict": "Datos listos para JSON (solo se pueden guardar llamadas a métodos por nombre).",
    "pyzed.Call.from_dict": "Reconstruye una llamada guardada con `to_dict`.",
    "pyzed.Clip.targets": "Los objetivos de widget que animan sus pistas, en orden.",
    "pyzed.Clip.attributes": "Los atributos de la app que animan sus pistas (`\":score\"` -> `\"score\"`).",
    "pyzed.Clip.track": "La pista con `path` (`None` si no hay ninguna).",
    "pyzed.Clip.values": "`{ruta: valor}` de las pistas activas en `time` (solo las de `target`, como `{propiedad: valor}`).",
    "pyzed.Clip.with_track": "Una copia con `track` añadida, o reemplazando la pista con la misma ruta.",
    "pyzed.Clip.without_track": "Una copia sin la pista `path`.",
    "pyzed.Clip.with_key": "Una copia con una key en `time` sobre `path` (reemplaza la que haya en ese tiempo; añade la pista).",
    "pyzed.Clip.without_key": "Una copia sin la key en `time` de `path`.",
    "pyzed.Clip.retarget": "Una copia cuyas pistas animan otros widgets: `clip.retarget({\"card\": \"panel\"})`.",
    "pyzed.Clip.animation": "Las pistas de `target` como una `pz.Animation` (para reproducirla sin reproductor, o con `define_animation`).",
    "pyzed.Clip.to_dict": "Datos listos para JSON (`Clip.from_dict` los vuelve a leer).",
    "pyzed.Clip.from_dict": "Reconstruye un clip guardado con `to_dict`.",
    "pyzed.AnimationLibrary.add": "Añade `clip` (reemplazando el que tenga su nombre) y lo devuelve.",
    "pyzed.AnimationLibrary.remove": "Quita el clip `name` (no pasa nada si no existe).",
    "pyzed.AnimationLibrary.rename": "Renombra el clip `old` a `new` y lo devuelve.",
    "pyzed.AnimationLibrary.names": "Los nombres de sus clips, en orden.",
    "pyzed.AnimationLibrary.to_dict": "Los datos del `.pzanim` (`AnimationLibrary.from_dict` los vuelve a leer).",
    "pyzed.AnimationLibrary.from_dict": "Reconstruye una biblioteca a partir de datos `.pzanim`.",
    "pyzed.AnimationLibrary.save": "Escribe la biblioteca como JSON (un archivo `.pzanim`) y devuelve la ruta.",
    "pyzed.AnimationLibrary.load": "Lee un archivo `.pzanim` (lanza `ValueError` si no lo es).",
    "pyzed.AnimationPlayer.add": "Añade un clip, una biblioteca (sus clips como `\"nombre/clip\"` si tiene nombre) o una ruta `.pzanim`.",
    "pyzed.AnimationPlayer.remove": "Quita el clip `name` (y lo detiene si es el actual).",
    "pyzed.AnimationPlayer.names": "Los nombres de los clips que puede reproducir.",
    "pyzed.AnimationPlayer.has": "Si tiene un clip llamado `name`.",
    "pyzed.AnimationPlayer.clip": "El clip llamado `name` (por defecto el actual).",
    "pyzed.AnimationPlayer.target": "Igual que `player[target]`; `only` deja solo algunas propiedades (`(\"opacity\", \"x\", \"y\")`), por ejemplo para mover con él lo que está dentro de un contenedor animado.",
    "pyzed.AnimationPlayer.current": "El clip que se reproduce o está en pausa (`None` si está detenido).",
    "pyzed.AnimationPlayer.playing": "Si el tiempo avanza.",
    "pyzed.AnimationPlayer.paused": "Si un clip está en pausa (los detenidos y los terminados no).",
    "pyzed.AnimationPlayer.finished": "Si el clip actual llegó al final.",
    "pyzed.AnimationPlayer.length": "La duración del clip actual en segundos (0 si no hay ninguno).",
    "pyzed.AnimationPlayer.position": "Segundos transcurridos del clip actual.",
    "pyzed.AnimationPlayer.queued": "Los clips que se reproducen después del actual, en orden.",
    "pyzed.AnimationPlayer.value": "El valor que el clip actual da a `path` (`\"card:opacity\"`, `\":score\"`) ahora mismo.",
    "pyzed.AnimationPlayer.play": "Reproduce `name` (por defecto el clip actual o en pausa) desde donde está. Un clip que ya se reproduce sigue salvo con `restart`; uno terminado vuelve a empezar. `backwards` lo reproduce al revés (`from_end` empieza en el final).",
    "pyzed.AnimationPlayer.play_backwards": "Reproduce `name` al revés desde el final (o el clip actual desde donde está).",
    "pyzed.AnimationPlayer.pause": "Detiene el tiempo donde está (`play()` o `resume()` siguen).",
    "pyzed.AnimationPlayer.resume": "Sigue desde donde se pausó el clip.",
    "pyzed.AnimationPlayer.toggle": "Pausa si se está reproduciendo y reproduce si no.",
    "pyzed.AnimationPlayer.stop": "Vuelve al principio del clip (mostrando su primer fotograma); con `reset` los widgets recuperan sus propios valores y se olvida el clip. Vacía la cola.",
    "pyzed.AnimationPlayer.seek": "Salta a `seconds` dentro del clip actual (las llamadas del camino no se ejecutan).",
    "pyzed.AnimationPlayer.advance": "Avanza el clip actual `seconds` (se ejecutan las llamadas y se actualiza el estado), como `advance` de Godot.",
    "pyzed.AnimationPlayer.queue": "Reproduce `name` cuando termine el clip actual (o ahora si no suena nada).",
    "pyzed.AnimationPlayer.clear_queue": "Olvida los clips en cola.",
    "pyzed.AnimationPlayer.subscriptions": "Lo que mantiene en marcha las llamadas, las pistas de atributos y la cola del reproductor (se añade solo cuando el reproductor es un atributo de la app o de una ventana).",
    "pyzed.designer.Document.set_clip": "Guarda el `pz.Clip` `clip` en el formulario (en lugar del clip `old` cuando se renombra).",
    "pyzed.designer.Document.remove_clip": "Quita el clip `name` (y deja de reproducirse al abrir el formulario).",
    "pyzed.designer.Document.set_autoplay": "Reproduce el clip `name` al abrir el formulario (`\"\"`: ninguno).",
    "pyzed.designer.Document.set_animations": "Fija la lista de animaciones del control `name` (dicts con `preset` y, opcionalmente, `on`, `duration`, `delay`, `easing` y `repeat`); las ediciones con el mismo `group` se unen en un paso de deshacer.",
    "pyzed.designer.Document.set_style": "Fija una propiedad de estilo de un control, o del estilo global del formulario si `name` es `None`; `None` la quita.",
    "pyzed.designer.Document.clear_style": "Quita todas las propiedades de estilo de un control (o del estilo global del formulario).",
    "pyzed.designer.Document.set_field": "Fija un atributo de `Control` (x, y, width, height, visible, enabled, locked, anchor).",
    "pyzed.designer.Document.toggle_anchor": "Añade `edge` a los anclajes del control `name`, o lo quita si ya estaba.",
    "pyzed.designer.Document.set_form": "Fija el atributo `key` del formulario (un `name` nuevo se convierte antes en un identificador válido).",
    "pyzed.designer.Document.rename": "Renombra un control, su entrada en la selección y los handlers que siguen la convención de nombres.",
    "pyzed.designer.Document.owner": "El nombre visible y el mapa de eventos de un control, o del formulario si `name` es `None`.",
    "pyzed.designer.Document.events_of": "Devuelve los eventos del control `name`, o los del formulario si `name` es `None`.",
    "pyzed.designer.Document.wire": "Conecta `event` a un handler (creando su esqueleto si hace falta) y devuelve el nombre de la función.",
    "pyzed.designer.Document.unwire": "Desconecta `event`; con `delete_code` también quita el esqueleto si no se ha tocado.",
    "pyzed.designer.Document.handler_source": "Devuelve el código de `handler`, o un esqueleto nuevo si aún no existe.",
    "pyzed.designer.Document.rename_handler": "Hace que los eventos conectados al manejador `old` apunten a `new` (después de renombrar su función en el código); devuelve si algún evento lo usaba.",
    "pyzed.designer.Document.set_handler_source": "Reemplaza el código de un handler (lanza `SyntaxError` y no cambia nada si no es válido).",
    "pyzed.designer.Document.set_code": "Reemplaza todo el texto del módulo de handlers y marca el documento como modificado.",
    # designer: caja de herramientas
    "pyzed.designer.Component.default_event": "El evento que se abre al hacer doble clic en el control en el diseñador.",
    "pyzed.designer.Component.all_events": "Los eventos propios del control seguidos, en los componentes visuales, de los eventos de ratón comunes.",
    "pyzed.designer.Component.defaults": "Devuelve un dict nuevo con el valor por defecto de cada propiedad, por nombre.",
    "pyzed.designer.Component.prop": "Devuelve la propiedad llamada `name`, o `None` si el componente no la tiene.",
    "pyzed.designer.Component.create": "Un control nuevo de este tipo con las propiedades por defecto.",
    "pyzed.designer.Prop.title": "La etiqueta que se muestra en la rejilla de propiedades: `label`, o el nombre con espacios en lugar de guiones bajos.",
    "pyzed.designer.RenderContext.on": "Un callback para `event`; si se da `prop`, el valor también se guarda ahí.",
    "pyzed.designer.RenderContext.set": "Guarda `value` en `prop` de un control en ejecución sin lanzar ningún evento (las carpetas abiertas de un árbol).",
    "pyzed.designer.RenderContext.key": "Un id estable para widgets con estado interno (editores, campos de texto).",
    # designer: componentes diseñados
    "pyzed.designer.SceneDocument.scene": "La escena del componente (el `form` del documento, tipado como `Scene`).",
    "pyzed.designer.SceneDocument.base_file": "El `.pzcomp` que extiende este componente, o `None`.",
    "pyzed.designer.SceneDocument.base": "La escena que extiende este componente, con todo lo que ella misma hereda (`None` si no hay).",
    "pyzed.designer.SceneDocument.inherited": "`True` para un control que viene del componente base.",
    "pyzed.designer.SceneDocument.own_scene": "Lo que guarda el `.pzcomp` propio de este componente: sus controles y los heredados que cambió.",
    "pyzed.designer.SceneDocument.set_base": "Hace que este componente herede del guardado en `path` (`None` no hereda de nada).",
    "pyzed.designer.SceneDocument.base_info": "Las clases de las que hereda este componente (la más cercana primero) como `(nombre del archivo de escena, info de la clase)`.",
    "pyzed.designer.SceneDocument.all_members": "Las propiedades de este componente y las que hereda (los bindings pueden usar ambas).",
    "pyzed.designer.SceneDocument.info": "La clase tal como se analizó por última vez (el último análisis correcto mientras el código tenga un error de sintaxis).",
    "pyzed.designer.SceneDocument.code_ok": "Si el código de la clase se puede analizar ahora (si no, `info` recurre al último análisis correcto).",
    "pyzed.designer.SceneDocument.members": "Las propiedades y el estado privado del componente tal como se declaran en su clase, en orden (una copia).",
    "pyzed.designer.SceneDocument.member": "Devuelve la propiedad o el estado declarado llamado `name`, o `None`.",
    "pyzed.designer.SceneDocument.unique_member": "Devuelve `base` (convertido en identificador), o `base2`, `base3`... si ya lo usa un miembro, método, control o nombre reservado.",
    "pyzed.designer.SceneDocument.add_member": "Declara una propiedad nueva (`public=False` la convierte en estado privado).",
    "pyzed.designer.SceneDocument.update_member": "Cambia una propiedad (`name`, `type`, `default`, `public`, `description`); devuelve su nombre.",
    "pyzed.designer.SceneDocument.set_member_source": "Pone como valor por defecto de la propiedad `name` la expresión de Python `source` (`[1, 2]`, `Point(x=1)`...).",
    "pyzed.designer.SceneDocument.remove_member": "Quita la propiedad `name` de la clase.",
    "pyzed.designer.SceneDocument.move_member": "Mueve la propiedad `name` `offset` posiciones en el orden de declaración de la clase (dentro de los límites).",
    "pyzed.designer.SceneDocument.custom_events": "Los eventos que declara el componente, como `{nombre: descripción}` (una copia).",
    "pyzed.designer.SceneDocument.add_event": "Declara un evento nuevo llamado `name` (hecho único) con `description`; devuelve su nombre.",
    "pyzed.designer.SceneDocument.update_event": "Renombra el evento `name` a `new_name` (si es válido y está libre) y/o cambia su `description`, manteniendo su posición; devuelve el nombre del evento. Lanza `KeyError` si no existe.",
    "pyzed.designer.SceneDocument.remove_event": "Quita de la clase el evento declarado `name`.",
    "pyzed.designer.SceneDocument.set_class_name": "Renombra la clase del componente (convertido en un nombre de clase válido) en el código y la escena; devuelve el nombre nuevo.",
    "pyzed.designer.SceneDocument.set_description": "Fija la descripción del componente, también como docstring de su clase.",
    "pyzed.designer.SceneDocument.set_scene": "Fija cómo aparece el componente en el panel Insertar (`label`, `icon`, `category`) o su tamaño.",
    "pyzed.designer.SceneDocument.set_binding": "Hace que `prop` de `control` siga a `expression` (`None` o `\"\"` quita el binding).",
    "pyzed.designer.SceneDocument.add_method": "Añade a la clase un método reutilizable (no un handler de evento); devuelve su nombre.",
    "pyzed.designer.Scene.class_name": "El nombre de la clase del componente (el `name` de la escena).",
    "pyzed.designer.Scene.bound": "Devuelve los bindings de `control` como `{propiedad: expresión}` (vacío si no tiene).",
    "pyzed.designer.SceneComponent.scene_path": "Devuelve el archivo `.pzcomp` al que está ligada la clase, o `None`.",
    "pyzed.designer.SceneComponent.scene_model": "La escena tal como está guardada (o previsualizada por el diseñador), o `None`.",
    "pyzed.designer.SceneComponent.ctx": "Un contexto de render para esta instancia, con el tema de su escena (lo que necesita `ControlProxy.focus()`).",
    # designer: app del diseñador
    "pyzed.designer.EditorSettings.key_repeat": "Los `repeat_delay` y `repeat_rate` del editor (`None` donde se mantiene la repetición de teclas del sistema).",
    "pyzed.designer.EditorSettings.to_dict": "Devuelve los ajustes como un dict listo para JSON.",
    "pyzed.designer.EditorSettings.from_dict": "Crea los ajustes a partir de `data` guardados, con los valores por defecto para los que falten o no sean válidos, y limitando el tamaño de tabulación, el de fuente y la forma del cursor a valores válidos.",
    "pyzed.designer.History.snapshot": "El formulario tal como se guardó por última vez (JSON): instantáneas iguales indican que nada cambió entre medias.",
    "pyzed.designer.History.push": "Guarda el estado actual del formulario; devuelve `False` si nada cambió.",
    "pyzed.designer.History.steps": "Cuántos pasos de deshacer hay (una marca para `merge`).",
    "pyzed.designer.History.merge": "Convierte en un solo paso de deshacer todo lo guardado desde `mark` (`steps` antes de una tanda de cambios).",
    "pyzed.designer.History.rewind": "Vuelve a `snapshot` (lo que era `snapshot` antes de unos cambios) y olvida esos cambios, como si no se hubieran hecho; `None` cuando no había ninguno.",
    "pyzed.designer.History.reset": "Olvida todos los pasos de deshacer y rehacer y empieza de nuevo desde el estado actual de `form`.",
    "pyzed.designer.History.can_undo": "Si hay un paso que deshacer.",
    "pyzed.designer.History.can_redo": "Si hay un paso deshecho que rehacer.",
    "pyzed.designer.History.undo": "Retrocede una instantánea; devuelve el formulario anterior (un objeto nuevo) o `None` si no hay.",
    "pyzed.designer.History.redo": "Avanza una instantánea; devuelve el formulario restaurado (un objeto nuevo) o `None` si no hay.",
}


# -- Muchos datos: virtualización y memoización -----------------------------
_section("widgets", "Muchos datos", {
    "pyzed.virtual_column": {
        "desc": "Una columna de `count` filas de la misma altura que solo construye las filas visibles: `item(índice)` se llama cuando la fila entra en la vista, y las que salen se descartan. Una columna de un millón de filas cuesta lo mismo que una de cincuenta. Ponla dentro de un `scrollable` (se virtualiza contra el área visible del más cercano, o de la ventana).",
        "params": {
            "count": "Número de filas.",
            "item": "Función que recibe el índice de una fila y devuelve su widget.",
            "item_height": "Altura de cada fila, en píxeles.",
            "spacing": "Espacio entre filas, en píxeles.",
            "overscan": "Filas extra construidas por encima y por debajo de las visibles, para que el scroll rápido no deje huecos.",
            "reveal": "Fila que debe verse, como la elegida: el `scrollable` se mueve lo justo cuando cambia.",
        },
        "example": """rows = load_logs()          # una lista con 500 000 entradas

pz.scrollable(
    pz.virtual_column(len(rows), lambda i: pz.text(rows[i]), item_height=20),
    id="logs", height="fill",
)""",
    },
    "pyzed.memo": {
        "desc": "Decorador que guarda lo que devuelve una función de la vista según sus argumentos, para que el siguiente `view()` reutilice el mismo árbol de widgets mientras no cambien. Pasa como argumentos todo lo que usa el subárbol. Las listas, dicts y sets se comparan por contenido y otros objetos no hashables por identidad; el tema y el idioma actuales siempre forman parte de la clave. `funcion.cache_clear()` vacía su caché.",
        "params": {
            "function": "La función a memoizar (al usarlo como `@pz.memo`).",
            "maxsize": "Cuántos resultados guardar por función (se descartan los usados hace más tiempo).",
        },
        "example": """@pz.memo
def sidebar(files: tuple, selected: str):
    return pz.column([ui.list_item(f, selected=f == selected) for f in files])""",
    },
    "pyzed.clear_memos": {"desc": "Vacía la caché de todas las funciones `@pz.memo`."},
    "pyzed.memo_stats": {"desc": "Devuelve `{\"hits\": n, \"misses\": m}`: cuántas llamadas a funciones memoizadas se respondieron desde la caché y cuántas construyeron su resultado."},
})
_section("ui", "Listas, árbol y menús", {
    "pyzed.ui.virtual_list": {
        "desc": "Una lista con scroll que solo construye las filas visibles, para miles o millones de elementos. `render(elemento)` devuelve el widget de un elemento y se llama cuando entra en la vista. Todas las filas tienen la misma altura.",
        "params": {
            "items": "Los elementos: una lista o cualquier secuencia (otros iterables se convierten en lista).",
            "render": "Función que recibe un elemento y devuelve su widget.",
            "item_height": "Altura de cada fila, en píxeles.",
            "overscan": "Filas extra construidas por encima y por debajo de las visibles.",
            "on_scroll": "Callable que recibe el viewport del scroll, como en `pz.scrollable`.",
            "reveal": "Índice de una fila que debe verse (la elegida).",
        },
    },
})
_section("app", "Formularios y validación", {
    "pyzed.validation_errors": {
        "desc": "Convierte un error de validación en `{campo: mensaje}`, listo para `ui.field(..., error=)`. Acepta un `ValidationError` de Pydantic o SQLModel, un `ValidationError` de Django, el JSON de una respuesta 422 de FastAPI (`{\"detail\": [...]}`) o su lista `detail`. Los campos anidados se unen con puntos y los errores que no son de ningún campo usan la clave `\"\"`. Se guarda solo el primer mensaje de cada campo. Mira [Integraciones](/pyzed/es/integrations/overview/#errores-de-validación-en-cada-campo).",
        "params": {"error": "El error, o el JSON de la respuesta."},
        "example": """try:
    item = ItemIn.model_validate(self.draft)
except ValidationError as error:
    self.errors = pz.validation_errors(error)

ui.field("Precio", ui.input(self.draft["price"], self.set_price), error=self.errors.get("price"))""",
    },
})

# -- Juegos ---------------------------------------------------------------------------------
_G = {"docstring": True, "members": False}
PAGES.append({
    "slug": "game",
    "title": "Juegos (pyzed.game)",
    "description": "Referencia de la API de pyzed.game: teclas mantenidas, movimiento, colisiones, sprites de píxeles, partículas y temblor de pantalla para juegos en un pz.canvas.",
    "order": 11,
    "intro": """
        `pyzed.game` reúne pequeñas ayudas para juegos en tiempo real: teclas mantenidas, movimiento,
        colisiones, sprites de píxeles, partículas y temblor de pantalla. Son Python puro sobre
        [`pyzed.draw`](/pyzed/es/reference/draw/), así que también funcionan en capturas y tests. Mira
        [Crear videojuegos](/pyzed/es/games/) para ver ejemplos completos.

        ```python
        from pyzed import draw, game

        def tick(self, dt):                      # pz.frames(self.tick) en subscriptions()
            self.x += game.axis(("left", "a"), ("right", "d")) * 300 * dt
            self.chispas.update(dt)

        def view(self):
            return pz.canvas([draw.background("#0b0e14"), *game.glow(self.x, 200, 18, "#74ade8"),
                              *self.chispas.shapes()], width=400, height=300)
        ```
    """,
    "sections": [
        ("Teclado", {
            "pyzed.game.pressed": {**_G, "desc": 'Las teclas pulsadas ahora mismo, como un `frozenset` de nombres sin modificadores (`"left"`, `"space"`, `"a"`…). También está disponible como `pz.pressed()`.'},
            "pyzed.game.is_pressed": {**_G, "desc": "Si alguna de las teclas de `keys` está pulsada (`held` sustituye a `pressed()`, para tests). También está disponible como `pz.is_pressed()`."},
            "pyzed.game.axis": {**_G, "desc": '`-1`, `0` o `1` a partir de dos grupos de teclas: `axis(("left", "a"), ("right", "d"))`.'},
            "pyzed.game.vector": {**_G, "desc": "Una dirección `(x, y)` de longitud 0 o 1 a partir de cuatro grupos de teclas (flechas y WASD por defecto); las diagonales se normalizan."},
        }),
        ("Cálculo", {
            "pyzed.game.clamp": {**_G, "desc": "`value` limitado a `[low, high]`."},
            "pyzed.game.lerp": {**_G, "desc": "El valor que está a una fracción `t` del camino de `a` a `b` (`t` de 0 a 1)."},
        }),
        ("Colisiones", {
            "pyzed.game.Rect": {**_G, "desc": "Una caja alineada con los ejes (`x`, `y` es la esquina superior izquierda) con `left`, `right`, `top`, `bottom`, `center`, `overlaps(other)`, `contains(x, y)`, `moved(dx, dy)` y `shape(**paint)` (un `draw.rect`)."},
            "pyzed.game.circle_rect": {**_G, "desc": "Dónde choca un círculo con un `Rect`: la dirección hacia la que empujarlo `(nx, ny)`, o `None`. Una pelota rebota con `if nx: vx = abs(vx) * nx` y `if ny: vy = abs(vy) * ny`."},
        }),
        ("Dibujo", {
            "pyzed.game.rgba": {**_G, "desc": '`color` (`"#rrggbb[aa]"` o una tupla) como una tupla `(r, g, b, a)` con `alpha` aplicado.'},
            "pyzed.game.glow": {**_G, "desc": "Una luz suave: círculos translúcidos que crecen alrededor de `(x, y)` (bloom en un lienzo). `strength` es la opacidad del halo interior; `core=False` omite el círculo sólido."},
            "pyzed.game.sprite": {**_G, "desc": "Pixel art a partir de texto: cada carácter de `rows` es un píxel con el color de `palette` (los caracteres que no están son transparentes). Una forma por color, así que un sprite sigue siendo barato sea cual sea su tamaño."},
        }),
        ("Efectos", {
            "pyzed.game.Particles": {**_G, "desc": "Chispas, humo, explosiones: puntos de vida corta que se mueven, caen y se desvanecen. Llama a `burst(x, y, …)` cuando pase algo, a `update(dt)` en cada fotograma y dibuja `shapes()`; `gravity`, `drag` y `limit` los ajustan."},
            "pyzed.game.Shake": {**_G, "desc": "Temblor de pantalla: `kick(8)` al recibir un golpe, `update(dt)` en cada fotograma, y empieza las formas del lienzo con `*shake.shapes()` (un translate) para que todo se mueva a la vez."},
        }),
    ],
})

# -- Servicios -------------------------------------------------------------------------------
_V = {"docstring": True, "members": False}
PAGES.append({
    "slug": "services",
    "title": "Servicios (pyzed.services)",
    "description": "Referencia de la API de pyzed.services: temporizadores, atajos, vigilantes de archivos, procesos, tareas en segundo plano, peticiones web, portapapeles, ajustes, diálogos de archivos, notificaciones e iconos de bandeja.",
    "order": 10.5,
    "intro": """
        Los servicios lanzan eventos pero no dibujan nada: son los componentes no visuales de Pyzed
        Design ([la bandeja bajo el formulario](/pyzed/es/editor/non-visual-components/)) y funcionan
        igual en un `pz.App` o en un script. Los handlers van en `on_<evento>=`; los eventos que lanza un
        hilo en segundo plano les llegan en el hilo de la app. Mira la [guía de servicios](/pyzed/es/guides/services/).

        ```python
        watcher = pz.FileWatcher("inbox", pattern="*.csv", on_created=self.import_file)
        watcher.start()
        ```
    """,
    "sections": [
        ("Tiempo y teclas", {
            "pyzed.Timer": {**_V, "desc": "Lanza `tick` (con la cuenta) cada `interval` milisegundos mientras está en marcha; con `repeat=False` hace un solo tick. Devuelve `subscriptions()` desde el `subscriptions` de tu app."},
            "pyzed.Shortcut": {**_V, "desc": 'Lanza `activate` al pulsar una de sus `keys` (`"ctrl-s"`, `"Ctrl+S"`, varias separadas por comas; `mod-` es Cmd en macOS y Ctrl en el resto). Llama a `handle(combo)` desde `on_key`.'},
        }),
        ("Archivos y programas", {
            "pyzed.FileWatcher": {**_V, "desc": "Vigila una carpeta o un archivo y lanza `created`, `modified` y `deleted` (una ruta) y `change` (las rutas cambiadas), revisando cada `interval` milisegundos. `start()`, `stop()`, `running`."},
            "pyzed.Process": {**_V, "desc": "Ejecuta un programa y lanza `output` y `error_output` por cada línea que imprime, `finished` con su código de salida, `started` y `failed`. `start()`, `write()`, `kill()`, `wait()`."},
            "pyzed.Worker": {**_V, "desc": "Ejecuta `work(value)` en un hilo aparte con `run(value)`; `report()` lanza `progress`, el resultado llega en `done` y una excepción en `failed`. `cancel()` activa `cancelled`."},
        }),
        ("Red", {
            "pyzed.HttpRequest": {**_V, "desc": "Llama a una dirección web en segundo plano: `send()` lanza `response` con un `HttpResponse` (también con estados de error) o `failed` si no hubo respuesta. `json=` envía JSON."},
            "pyzed.HttpResponse": {**_V, "desc": "La respuesta de un servidor web: `status`, `ok`, `headers`, `content` (bytes), `text` y `json()`."},
        }),
        ("Sistema", {
            "pyzed.Clipboard": {**_V, "desc": "El portapapeles del sistema: `copy(text)` y `paste()` devuelven comandos; con `watch=True` lanza `change` cuando se copia algo nuevo."},
            "pyzed.Settings": {**_V, "desc": "Valores que se guardan entre ejecuciones: un diccionario guardado como JSON en la carpeta de ajustes del usuario en cada cambio, con `defaults`; lanza `change` con `(clave, valor)`."},
            "pyzed.FileDialog": {**_V, "desc": 'El diálogo de archivos del sistema: `show()` devuelve el comando que lo abre en el modo `"open"`, `"open_many"`, `"save"` o `"folder"`; lanza `chosen` o `cancelled`.'},
            "pyzed.Notification": {**_V, "desc": "Una notificación de escritorio: `show(text)` la muestra y devuelve si pudo; lanza `shown` o `failed`."},
            "pyzed.TrayIcon": {**_V, "desc": "Un icono en la bandeja del sistema con `tooltip` y `menu` (una lista, o un texto con un elemento por línea: `-` separador, `[x]` casilla, con sangría un submenú): `show()` devuelve si pudo, `hide()`, `checked(item)`; lanza `click`, `double_click` (Windows), `menu` y `failed`. En Linux es un StatusNotifierItem, sin GTK."},
            "pyzed.TrayItem": {**_V, "desc": "Un elemento del menú de un `TrayIcon`: `text`, `id` (lo que recibe `menu`), `enabled`, `checked` e `items` para un submenú."},
        }),
        ("Sistema operativo (pyzed.system)", {
            "pyzed.SystemInfo": {**_V, "desc": 'Qué es el equipo: `os` (`"Windows"`, `"macOS"`, `"Linux"`), `os_version`, `machine`, `hostname`, `user`, `home`, `language`, `cpu_count`, `python_version`, `memory_total`, más `memory_available`, `disk_free` y `disk_total`, que se leen al pedirlos. `env(name)` lee una variable de entorno y `folder("documents")` encuentra las carpetas del usuario. Con `interval` mayor que 0, `start()` lanza `update` con `snapshot()` cada cierto tiempo.'},
            "pyzed.Launcher": {**_V, "desc": "Abre archivos, carpetas y enlaces con la aplicación que usa el sistema para ellos: `open(target)`, `reveal(path)` (seleccionado en el explorador de archivos) y `email(to, subject, body)`; lanza `opened` o `failed`."},
            "pyzed.NetworkMonitor": {**_V, "desc": "Avisa cuando el equipo se conecta o se desconecta probando `host` cada `interval` milisegundos en segundo plano: `online`, `check()`, `start()`, `stop()`; lanza `change`, `online` y `offline`."},
            "pyzed.PowerMonitor": {**_V, "desc": "La batería: `percent`, `plugged` y `has_battery`; cada `interval` milisegundos lanza `change`, `low` (por debajo de `low_level` sin enchufar), `plugged` y `unplugged`."},
        }),
    ],
})
_page("command")["sections"][0][1]["pyzed.Command.save_file"] = {
    "desc": "Abre el diálogo «Guardar como» del sistema y llama a `then(rutas)` con la ruta elegida en una lista (una lista vacía si se cancela).",
    "params": {"then": "Callable que recibe la lista con la ruta.", "title": "El título del diálogo.",
               "filters": "Una lista de pares `(nombre, extensiones)`, como `[(\"Imágenes\", [\"png\", \"jpg\"])]`.",
               "directory": "La carpeta en la que se abre.", "file_name": "El nombre que sugiere."},
}

# -- IoT -------------------------------------------------------------------------------------
PAGES.append({
    "slug": "iot",
    "title": "IoT y dispositivos (pyzed.iot)",
    "description": "Referencia de la API de pyzed.iot: puertos serie y serie USB, MQTT, WebSocket, sockets UDP y TCP, Modbus TCP y RTU, descubrimiento en la red con mDNS/SSDP y Bluetooth LE para apps de escritorio en Python.",
    "order": 10.6,
    "intro": """
        Servicios que hablan con dispositivos: placas en un puerto serie, brokers MQTT, WebSockets,
        sockets UDP y TCP, PLC y medidores Modbus, aparatos Bluetooth LE y lo que responde en la red
        local. Funcionan como los [servicios](/pyzed/es/reference/services/): los manejadores van en
        `on_<evento>=`, la conexión corre en un hilo propio y los eventos llegan a los manejadores en
        el hilo de la app. En Pyzed Design son los componentes de la categoría IoT. Mira la
        [guía de IoT](/pyzed/es/guides/iot/).

        ```python
        placa = pz.SerialPort(match="arduino", baud_rate=115200, on_line=self.lectura)
        placa.connect()

        mqtt = pz.MqttClient("broker.local", subscribe="casa/#", on_message=self.recibido)
        mqtt.connect()
        mqtt.publish("casa/lampara/set", "on")
        ```

        Toda conexión tiene `connect()`, `disconnect()`, `connected`, `running` y los eventos
        `connected`, `disconnected` y `failed`; con `reconnect` (milisegundos) vuelve sola.
    """,
    "sections": [
        ("Puertos serie", {
            "pyzed.SerialPort": {**_V, "desc": 'Un puerto serie o serie USB (Arduino, ESP32, Pico, GPS...): `port` lo nombra (`"COM3"`, `"/dev/ttyUSB0"`) o, vacío, se usa el primero que nombre `match` (`"arduino"`, `"2341:0043"`; vacío: el primer puerto USB). Lanza `data` (bytes) y `line` (texto); `write()`, `send_line()`, `reset()` (DTR), `set_baud_rate()`. `SerialPort.ports(match)` lista los puertos. Vuelve a abrir el dispositivo cuando regresa (`reconnect`, 1000 ms por defecto).'},
            "pyzed.SerialWatcher": {**_V, "desc": "Avisa cuando se enchufan y desenchufan dispositivos serie, cada `interval` milisegundos: `plugged` y `unplugged` con un `PortInfo` (`name`, `kind`, `vid`, `pid`, `usb_id`, `manufacturer`, `product`, `description`), `change` con la lista; `ports` es la última lista."},
        }),
        ("Mensajes y sockets", {
            "pyzed.MqttClient": {**_V, "desc": 'Un cliente MQTT 3.1.1 (Mosquitto, Home Assistant, EMQX...): `publish(tema, datos, qos, retain)`, `subscribe(tema)`, `unsubscribe()` y `on_topic(patrón, manejador)` con los comodines `+` y `#`. Cada mensaje lanza `message` con un `MqttMessage` (`topic`, `payload`, `text`, `value`, `json()`); `last` guarda el último de cada tema. TLS, usuario y contraseña, QoS 0, 1 y 2, último deseo (will) y las suscripciones se mantienen tras cada reconexión (2000 ms por defecto).'},
            "pyzed.WebSocket": {**_V, "desc": "Un cliente WebSocket (`ws://`, `wss://`): `send()` texto, bytes o JSON; cada mensaje lanza `message` (texto, bytes o, con `json=True`, los datos ya leídos). `headers`, `protocols` y un ping cada `ping_interval` milisegundos."},
            "pyzed.UdpSocket": {**_V, "desc": "Envía y recibe datagramas UDP: `start()` escucha en `port` y cada uno lanza `message` con un `UdpMessage` (`data`, `text`, `json()`, `host`, `port`); `send(datos, host, puerto)`, `reply(mensaje, datos)`, `broadcast` y `multicast_group`."},
            "pyzed.TcpClient": {**_V, "desc": "Una conexión TCP (con TLS si se quiere) a un dispositivo o servidor: lanza `data` y `line`; `write()` y `send_line()`."},
        }),
        ("Industrial", {
            "pyzed.ModbusClient": {**_V, "desc": 'Un cliente Modbus por TCP (`host`) o RTU (`serial_port`, RS-485): `read_coils`, `read_discrete_inputs`, `read_holding_registers`, `read_input_registers`, `read(tabla, dirección, formato)` (`"float32"`, `"int32"`...), `write_coil`, `write_register`, `write_coils`, `write_registers` y `write(dirección, valor, formato)`. Las líneas de `poll` (`nombre tabla dirección [formato] [cantidad]`) se leen cada `interval` milisegundos y lanzan `update` con un dict. Lanza `ModbusError` si el dispositivo rechaza la petición o no responde.'},
        }),
        ("Descubrimiento y Bluetooth", {
            "pyzed.DeviceDiscovery": {**_V, "desc": 'Encuentra los dispositivos de la red local con mDNS/Bonjour (`service`: `"_http._tcp"`, `"_esphomelib._tcp"`...; vacío: todos) y SSDP/UPnP: `scan()`, `start()`; lanza `found` y `lost` con un `Device` (`name`, `host`, `port`, `address`, `kind`, `service`, `hostname`, `properties`, `url`), `change` y `done`. `pyzed.iot.resolve_local("esp32.local")` busca una dirección.'},
            "pyzed.BluetoothScanner": {**_V, "desc": "Busca dispositivos Bluetooth LE cercanos durante `timeout` milisegundos, filtrados por `match` (nombre o dirección) y `services`: `scan()`, `start()`, `devices` (el más cercano primero); lanza `found` con un `BleDevice` (`address`, `name`, `rssi`, `uuids`, `manufacturer_data`), `change`, `done` y `failed`. Necesita `pip install \"pyzed-ui[bluetooth]\"` (bleak)."},
            "pyzed.BluetoothDevice": {**_V, "desc": 'Una conexión a un dispositivo Bluetooth LE por `address` o `name`: `read(uuid)`, `write(uuid, datos, response)`, `subscribe(uuid)`, `services()`; las características de `notify` lanzan `notification` con un `BleNotification` (`uuid`, `data`, `text`, `value`). Los UUID pueden ser cortos (`"2a37"`) o nombres (`"heart_rate_measurement"`, `"battery_level"`, `"nordic_uart_tx"`).'},
        }),
    ],
})

# -- Grafos de shaders -----------------------------------------------------------------------
_S = {"docstring": True, "members": False}
_SM = {"docstring": True, "members": False}
PAGES.append({
    "slug": "shading",
    "title": "Grafos de shaders (pyzed.shading)",
    "description": "Referencia de la API de pyzed.shading: carga grafos de shaders .pzshad, cambia sus variables y crea grafos de nodos en código que se compilan al WGSL de pz.shader.",
    "order": 11.5,
    "intro": """
        `pyzed.shading` es el sistema de shaders por nodos que hay detrás de la
        [vista de shaders](/pyzed/es/shading/shader-designer/) del diseñador: grafos `.pzshad` de nodos que se
        compilan al WGSL de [`pz.shader`](/pyzed/es/reference/widgets/). Mira
        [Grafos de shaders](/pyzed/es/shading/shader-graphs/) para un recorrido.

        ```python
        from pyzed import shading

        fuego = shading.load("shaders/fuego.pzshad")
        fuego["speed"] = 2.0                       # una variable mutable: no recompila
        pz.shader(fuego, width=320, height=200)    # o pz.shader("shaders/fuego.pzshad")
        ```
    """,
    "sections": [
        ("Usar shaders", {
            "pyzed.shading.load": {**_S, "desc": "El `Shader` de un archivo `.pzshad`, en caché por ruta (`fresh=True` lo vuelve a leer). Se recarga solo cuando el archivo cambia."},
            "pyzed.shading.Shader": {**_SM, "desc": "Un grafo de shader listo para dibujar, con sus propios valores de las variables: `shader[\"speed\"] = 2`, `shader.set(...)`, `shader.variables`, `shader.wgsl` y `shader.widget(...)`. `pz.shader` lo acepta directamente."},
            "pyzed.shading.widget": {**_S, "desc": "Un widget `pz.shader` para una ruta `.pzshad`, un `Graph` o un `Shader`."},
        }),
        ("Crear grafos", {
            "pyzed.shading.Graph": {**_SM, "desc": "Un grafo de shader: variables, nodos y las conexiones entre ellos. Llama a un tipo de nodo sobre él para añadirlo (`g.noise(scale=4)`, `g.sin(x)`), elige salidas con `nodo[\"nombre\"]` y combínalas con aritmética. `save`, `compile`, `arrange`, `connect` y los métodos de variables lo editan."},
            "pyzed.shading.new": {**_S, "desc": "Un grafo nuevo con UV alimentando un degradado hacia el nodo Output: la plantilla Blank del diseñador."},
            "pyzed.shading.load_graph": {**_S, "desc": "El `Graph` de un archivo `.pzshad`, para editarlo."},
            "pyzed.shading.Variable": {**_S, "desc": "Una variable de un shader: `name`, `type` (float, int, bool, vec2, vec3, vec4, color, texture), `value`, `mutable` (un uniform) o constante, `min`, `max`, `step` y `description`."},
            "pyzed.shading.Node": {**_S, "desc": "Un nodo de un grafo: su `type`, su posición, `inputs` (valores fijos de las entradas sin conectar), `params` (ajustes), `title` y si se muestra su `preview`."},
            "pyzed.shading.NodeRef": {**_S, "desc": "Lo que devuelve `Graph.add`: `ref[\"puerto\"]` es una salida para conectar en otro sitio; la aritmética usa su primera salida."},
            "pyzed.shading.GraphError": {**_S, "desc": "Se lanza con conexiones imposibles (tipos, ciclos), tipos de nodo desconocidos y nombres de variable no válidos."},
        }),
        ("Compilar", {
            "pyzed.shading.compile": {**_S, "desc": "Compila un grafo (o la salida de un nodo, para su vista previa) a WGSL: el código `Compiled`, uniforms, texturas y problemas por nodo."},
            "pyzed.shading.Compiled": {**_S, "desc": "El resultado de `compile`: `code`, `uniforms`, `textures`, `names` (el uniform de cada variable), `errors` por id de nodo, `uses_time`, y `check()`, que ejecuta el compilador de la GPU y pone sus mensajes en el nodo que escribió la línea."},
        }),
        ("El catálogo de nodos", {
            "pyzed.shading.register": {**_S, "desc": "Añade un tipo de nodo propio al catálogo (y a la barra Shading del diseñador)."},
            "pyzed.shading.NodeType": {**_S, "desc": "Un tipo de nodo: id, título, categoría, entradas, salidas, ajustes y cómo escribe su WGSL."},
            "pyzed.shading.Preset": {**_S, "desc": "Una entrada de la barra Shading: un tipo de nodo con algunos ajustes (`func:sin` es el nodo Function con sin)."},
        }),
    ],
})


def _entry(name):
    """La entrada que documenta ``name``, esté donde esté en ``PAGES``."""
    for page in PAGES:
        for _title, items in page["sections"]:
            if name in items:
                return items[name]
    raise KeyError(name)


def _params(name, **params):
    _entry(name).setdefault("params", {}).update(params)


# Estados y eventos de botones, avatares, listas, árboles, menús, pestañas y migas de pan.
_params("pyzed.ui.button", loading="Muestra un spinner en lugar del icono e ignora las pulsaciones (gira solo).",
        tooltip="Texto que aparece al pasar el ratón.")
_params("pyzed.ui.icon_button", keys="Atajo que se muestra en el tooltip.", tint='Lo colorea (`"error"`, `"accent"`…).',
        loading="Cambia el icono por un spinner e ignora las pulsaciones.", indicator="Añade un punto de este color arriba a la derecha (sin leer, cambios…).")
_params("pyzed.ui.badge", size='`"sm"`, `"md"` o `"lg"`.', on_press="La hace pulsable.")
_params("pyzed.ui.avatar", image="Una imagen (ruta o bytes) en lugar de las iniciales.",
        status='Punto de presencia: `"online"`, `"away"`, `"busy"`, `"offline"` o un color.', tooltip="Texto al pasar el ratón (el nombre de la persona).")
_params("pyzed.ui.divider", label='Texto atenuado en el centro de una línea horizontal (`"o"`, una fecha…).', spacing="Espacio a ambos lados de la línea.")
_params("pyzed.ui.list_item", description="Una segunda línea atenuada (la fila crece a 40 px salvo que fijes `height`).",
        on_double_press="Se envía con un doble clic (abrir, renombrar…).", tooltip="Texto al pasar el ratón.")
_params("pyzed.ui.tree", selected="Un id o una colección de ids (selección múltiple).", on_open="Recibe el id del archivo al que se hace doble clic.",
        on_context="Recibe el id de la fila en la que se hace clic derecho (muestra un `ui.menu` ahí).", focused="Resalta el borde de la fila en la que está el teclado.")
_params("pyzed.ui.MenuItem", description="Una segunda línea atenuada.", submenu="Termina la fila con una flecha; abre el siguiente menú al lado en `on_press`.")
_params("pyzed.ui.menu", max_height="Desplaza un menú más alto que esto.")
_params("pyzed.ui.Tab", pinned="Muestra solo el icono, no tiene botón de cerrar y va primera en `tab_bar`.", tooltip="Texto al pasar el ratón (la ruta completa…).")
_params("pyzed.ui.tab_bar", on_context="Recibe el id de la pestaña en la que se hace clic derecho.", on_new="Se envía con un doble clic en el espacio vacío tras las pestañas.")
_params("pyzed.ui.breadcrumbs", max_items="Conserva la primera parte y las últimas y muestra `…` en lugar del resto.", on_more="Hace pulsable el `…`.")
_params("pyzed.ui.toolbar", center="Se mantiene en el centro de la barra sean cuales sean los anchos de los lados.")

# Estados y eventos de tablas, tarjetas, estadísticas, barras de progreso, grupos de ajustes, modales, avisos y estados vacíos.
_params("pyzed.ui.table", selected="La fila a resaltar, o una lista o conjunto de filas (selección múltiple).",
        on_row_double_press="Recibe la fila con un doble clic (abrir, editar…).", on_row_context="Recibe la fila con un clic derecho (un menú contextual).",
        empty="Texto o widget que se muestra en lugar de las filas cuando no hay ninguna.")
_params("pyzed.ui.card", footer="Widgets abajo a la derecha (botones).", on_press="Hace pulsable toda la tarjeta.",
        selected="La resalta con el color de acento.", elevated="Añade una sombra.")
_params("pyzed.ui.stat", icon="Icono antes del título.", inverse="Pinta de verde una bajada y de rojo una subida (errores, latencia…).", on_press="Hace pulsable la tarjeta.")
_params("pyzed.ui.progress", value="Progreso, o `None` para una barra indeterminada (mantén una suscripción `pz.every(1/30, ...)` mientras se ve).",
        label="Texto sobre la barra.", show_value="Añade el porcentaje a su derecha.")
_params("pyzed.ui.settings_group", end="Widget a la derecha del título (un botón Restablecer…).")
_params("pyzed.ui.modal", width='Píxeles o `"sm"` (360), `"md"` (480), `"lg"` (640) o `"xl"` (820).', description="Línea atenuada bajo el título.",
        icon="Icono antes del título.", max_height="Desplaza el contenido más alto que esto, sin ocultar la cabecera ni el pie.",
        on_close="El botón de cerrar; también lo envía Escape mientras el diálogo tiene el foco.")
_params("pyzed.ui.toast", progress="De 0 a 1: una barra fina abajo (tiempo restante, una descarga).", on_press="Hace pulsable la tarjeta.")
_params("pyzed.ui.empty_state", size='`"sm"`, `"md"` o `"lg"`.', height='`"fill"` (por defecto), píxeles o `"shrink"`.')
_params("pyzed.ui.count_badge", show_zero="Con `False`, un 0 no dibuja nada.")

# -- Arrastrar y soltar ----------------------------------------------------------------------------
_D = {"docstring": True, "members": False}
PAGES.append({
    "slug": "dnd",
    "title": "Arrastrar y soltar (pyzed.dnd)",
    "description": "Referencia de la API de pyzed.dnd: widgets draggable, droppable y sortable, asas de arrastre, el DragEvent y las ayudas move y reorder para arrastrar y soltar en apps de escritorio con Python.",
    "order": 10.7,
    "intro": """
        Agarra cosas, muévelas y suéltalas en otro sitio: tableros Kanban, listas y cuadrículas
        ordenables, creadores de formularios y de páginas, lienzos al estilo de Figma y cables de
        nodos. El movimiento, las vistas previas, los huecos y las animaciones son nativos; Python se
        entera de la suelta. Mira la [guía de arrastrar y soltar](/pyzed/es/dnd/).

        ```python
        pz.sortable(items=self.tareas, item=self.fila, id="tareas",
                    on_reorder=lambda e: pz.dnd.move(self.tareas, e))
        ```
    """,
    "sections": [
        ("Widgets", {
            "pyzed.sortable": {**_D, "desc": 'Una lista (o fila, o cuadrícula que salta de fila) cuyos elementos se reordenan arrastrando. Da los hijos con `keys` (ids estables), o `items` con `item(x)` para dibujar uno y `key(x)` para nombrarlo. `on_reorder(event)` dice adónde fue un elemento (`event.from_index` → `event.index`, contados en la lista final) y `pz.dnd.reorder`/`pz.dnd.move` lo aplican. Mientras tanto los demás se apartan, un `placeholder` (`"shadow"`, `"ghost"`, `"none"`) marca el destino y los elementos se deslizan a su sitio en `animation` ms. `direction` es `"vertical"`, `"horizontal"` o `"wrap"`, con `spacing`, `line_spacing`, `width`, `height`, `padding` y `align`. Entre listas: mismo `group`; `accepts` recibe otros grupos o tipos; `pull=False` / `"clone"`, `put=False`, `sort=False`, `max_items`, `can_drop(event)`, `locked`; `combine=True` deja soltar sobre otro elemento (`event.combine`). Elementos: `handle`, `lock_axis`, `source`, `preview`, `lift`, `shadow`, `opacity`, `radius`, `threshold`, `delay`, `drop_animation`; `keyboard=True` mueve el elemento con foco con Alt+flechas. Eventos: `on_reorder` (`on_drop`), `on_enter`, `on_over`, `on_leave`, `on_drag_start`, `on_drag_end`.',
                               "example": 'pz.sortable(items=self.cards["todo"], item=self.card, id="todo", group="cards",\n            on_reorder=lambda e: pz.dnd.move(self.cards, e))'},
            "pyzed.draggable": {**_D, "desc": 'Deja que el puntero agarre `content` y lo suelte en un `droppable` o `sortable`. `id` lo nombra (único en la ventana), `data` es lo que reciben los destinos en `event.data` y `type` lo que comparan con `accepts`. Aspecto: `preview` (otro widget, `"wire"` o `"none"`), `lift`, `shadow`, `opacity`, `radius`, `source` (`"ghost"`, `"hide"`, `"keep"`, con `source_opacity`), `wire_color`, `wire_width` y `drop_animation`. Límites: `handle`, `axis`, `bounds` (`"parent"`, `"window"`), `grid`, `threshold`, `delay`, `from_children`, `disabled`, `cursor`. Eventos: `on_drag_start`, `on_drag_move`, `on_drag_end` (`event.dropped`).',
                                "example": 'pz.draggable(ui.card(ui.label("Informe.pdf")), "archivo-7", data=archivo, type="archivo")'},
            "pyzed.droppable": {**_D, "desc": 'Convierte `content` en un sitio donde soltar. `accepts` lista los tipos que acepta (`None` o `"*"`: todos), `can_drop(event)` añade tu regla y `disabled` rechaza todo. Lienzos: `event.item_x`/`item_y` es dónde cae la esquina del elemento; `snap` lo ajusta a una cuadrícula y `guides=True` lo alinea con los demás (en `guide_color`); `snap_preview` mueve la vista previa allí. Aspecto: `over_style`, `active_style`, `placeholder` (`"shadow"`, `"ghost"`), `placeholder_style`, `ghost_opacity`. Eventos: `on_drop`, `on_enter`, `on_over`, `on_leave`.',
                                "example": 'pz.droppable(papelera, "papelera", accepts="archivo", on_drop=lambda e: self.borrar(e.data))'},
            "pyzed.drag_handle": {"desc": 'La parte de un elemento que empieza el arrastre cuando el draggable o el sortable tiene `handle=True` (el agarre de una fila, el título de un nodo). Muestra `cursor` (`"grab"` por defecto) al pasar por encima.', "params": {"content": "El aspecto del asa.", "cursor": 'El cursor encima: `"grab"`, `"move"`, `"pointer"`...'}},
        }),
        ("Eventos y ayudas", {
            "pyzed.DragEvent": {**_D, "desc": 'Lo que recibe una función de arrastrar y soltar. `type`: `"start"`, `"move"`, `"enter"`, `"over"`, `"leave"`, `"drop"`, `"end"`, `"cancel"` (`"check"` en `can_drop`). Del elemento: `source`, `data` (`item`), `types`, `from_list`, `from_index`, `width`, `height`, `copy`. Del destino: `target`, `index`, `combine`, `x`, `y` (`position`), `item_x`, `item_y` (`item_position`). Además `window_x`, `window_y`, `dx`, `dy`, `dropped`, `within` y los modificadores `shift`, `ctrl`, `alt`, `logo`.'},
            "pyzed.dnd.move": {**_D, "desc": 'Aplica una suelta a tus listas y devuelve el elemento que cayó. `lists` asocia el id de cada sortable con su lista (o es la única lista). El elemento sale de `lists[event.from_list]` (salvo copias) y entra en `lists[event.target]` en `event.index`; las copias y los draggables sueltos son `make(event.data)` o una copia profunda. Las sueltas con `event.combine` no se mueven (devuelve `None`).',
                               "example": "pz.dnd.move({\"pendiente\": self.pendiente, \"hecho\": self.hecho}, event)"},
            "pyzed.dnd.reorder": {**_D, "desc": "Mueve `items[from_index]` a `to_index` (en la misma lista) y devuelve `items`."},
            "pyzed.dnd.current": {**_D, "desc": "El arrastre en curso como `DragEvent`, o `None`."},
            "pyzed.dnd.cancel": {**_D, "desc": "Cancela el arrastre en curso, como Escape."},
        }),
    ],
})

# -- Rutas ---------------------------------------------------------------------------------------
_R = {"docstring": True, "members": False}
PAGES.append({
    "slug": "routing",
    "title": "Rutas (pyzed.routing)",
    "description": "Referencia de la API de pyzed.routing: rutas en carpetas al estilo de Next.js para apps de escritorio en Python, con RouterApp, Router, enlaces, hooks de navegación, not_found y redirect.",
    "order": 10.8,
    "intro": """
        Páginas como carpetas de `app/`, como el App Router de Next.js: `page.py`, `layout.py`,
        `template.py`, `loading.py`, `error.py`, `not_found.py`, `[id]`, `[...slug]`, `[[...slug]]` y
        `(grupo)`. Mira la [sección Rutas](/pyzed/es/routing/).

        ```python
        pz.run(pz.RouterApp("app", title="Tienda"))
        ```
    """,
    "sections": [
        ("El router", {
            "pyzed.RouterApp": {**_R, "desc": "Una app cuya ventana muestra sus rutas: `routes` es la carpeta `app/` (junto al archivo que define la clase) o un dict de rutas en código. El título de la ventana sigue el de la página (`title`, `title(data)` o `metadata`, con el `title_template` del layout más cercano) y usa el `title` de la app cuando la página no tiene. Alt+Izquierda/Derecha, los botones laterales del ratón y el botón atrás de Android se mueven por el historial; `on_navigate(location)` se llama después de cada navegación.",
                                "example": 'class Tienda(pz.RouterApp):\n    routes = "app"\n    title = "Tienda"'},
            "pyzed.Router": {**_R, "desc": "Las rutas de una carpeta `app/` (una ruta relativa se busca junto al archivo que crea el router) o de un dict como `{\"/\": inicio, \"/users/[id]\": usuario}`. `view()` dibuja la ubicación actual con sus layouts, templates, carga, errores y no encontrado. Navega con `push`, `replace`, `back`, `forward`, `go`, `refresh` y `prefetch`; lee `location`, `pathname`, `params`, `query`, `url`, `history`, `title` y `pending`. `initial` es la primera ubicación y `stale_time` los segundos que los datos de una página siguen frescos.",
                             "example": 'self.router = pz.Router("app")\n# en view(): return self.router.view()'},
        }),
        ("Enlaces y hooks", {
            "pyzed.link": {**_R, "desc": "Un enlace a `href` (`<Link>` en Next.js): un texto en el color de acento, o cualquier widget, que navega al pulsarlo. `href` es una ruta (`\"/products/3\"`), relativa a la página actual (`\"../\"`, `\"reviews\"`), una query (`\"?page=2\"`) o `(\"/users/[id]\", {\"id\": 7})`. `replace` reemplaza la entrada del historial; `prefetch` empieza el `load` de la página cuando el ratón pasa por encima.",
                           "example": 'pz.link("/products/3", "Ver el monitor")'},
            "pyzed.nav_link": {**_R, "desc": "Una fila de barra lateral o menú (`ui.list_item`) que va a `href` y se ve seleccionada mientras esa página, o una que cuelga de ella, está abierta (`exact=True`: solo esa página; la raíz `/` es exacta).",
                               "example": 'pz.nav_link("/settings", "Ajustes", icon="settings")'},
            "pyzed.use_router": {**_R, "desc": "El router que dibuja esta vista (`useRouter()`). Fuera de una vista (un callback, un manejador de formulario) es el último router que dibujó.", "example": 'pz.use_router().push("/cart")'},
            "pyzed.use_pathname": {**_R, "desc": "La ruta actual, como `/products/3` (`usePathname()`)."},
            "pyzed.use_params": {**_R, "desc": "Los parámetros de la página actual: `{\"id\": \"3\"}` en `/products/[id]` (`useParams()`)."},
            "pyzed.use_search_params": {**_R, "desc": "La query actual como dict, con `get_all(clave)` para claves repetidas (`useSearchParams()`)."},
        }),
        ("Dentro de las páginas", {
            "pyzed.not_found": {**_R, "desc": "Deja de dibujar la página (o su `load`) y muestra el `not_found` más cercano, como `notFound()` de Next.js."},
            "pyzed.redirect": {**_R, "desc": "Va a `href` en lugar de la página que se está dibujando (desde una página, un layout o un `load`). Reemplaza la entrada actual del historial; `push=True` añade una.", "example": 'pz.redirect("/login")'},
            "pyzed.routing.Location": {**_R, "desc": "Dónde está el router: `pathname` (`/products/3`), la query `search` sin `?` y el `hash` sin `#`. Las mismas partes que una URL del navegador, así que una ruta se corresponde tal cual con una dirección web. `query` la da como dict y `href` como texto."},
            "pyzed.routing.SearchParams": {**_R, "desc": "La query de la URL (`?tab=reviews&tag=a&tag=b`) como dict de los primeros valores. `get_all(\"tag\")` da todos los valores de una clave repetida y `str()` la query codificada."},
        }),
        ("Middleware", {
            "pyzed.middleware": {**_R, "desc": "Marca una función como middleware para `Router(middleware=[...])` o `RouterApp.middleware`, con las direcciones donde corre (`matcher`: `\"/admin/:path*\"`, `\"/products/[id]\"`, una lista o una función). Una función normal también sirve; `matcher` solo limita dónde corre.",
                                 "example": '@pz.middleware(matcher="/admin/:path*")\ndef solo_admins(request):\n    if not session.is_admin:\n        return request.redirect("/")'},
            "pyzed.rewrite": {**_R, "desc": "Desde un middleware: muestra la ruta de `href` mientras la dirección sigue igual (devuélvelo o lánzalo), como `NextResponse.rewrite`.", "example": 'return pz.rewrite("/maintenance")'},
            "pyzed.routing.Request": {**_R, "desc": "Una navegación que el middleware puede dejar pasar, mandar a otro sitio o parar. `location` es adónde va (`pathname`, `query`, `hash` y `href` son sus partes), `previous` dónde está ahora (`None` al arrancar), `action` qué la empezó (`\"start\"`, `\"push\"`, `\"replace\"`, `\"back\"`, `\"forward\"` o `\"refresh\"`), `route` el patrón que la responde y `params` sus valores. `locals` es un dict que reciben como `locals` las páginas, layouts y `load` de esa dirección. `redirect(href)`, `rewrite(href)` y `matches(*patrones)` deciden."},
        }),
        ("Datos y estado", {
            "pyzed.action": {**_R, "desc": "Convierte una función que cambia datos en una `Action` (las server actions de Next.js con `useActionState`): corre fuera del hilo de la interfaz, `pending` es `True` mientras tanto y al terminar recarga la página actual (`refresh=True`) y marca como viejas las de `invalidate`. `on_done(result)` y `on_error(error)` corren en el hilo de la interfaz.",
                             "example": '@pz.action(invalidate="/orders")\nasync def pedir(item):\n    await api.place(item)'},
            "pyzed.Action": {**_R, "desc": "Una función que cambia datos, con su estado: `pending`, `result`, `error` y `calls`. Llamarla la empieza y devuelve un `concurrent.futures.Future`; `run(...)` la llama y espera (tests y scripts). `reset()` borra `result` y `error`. Es un `pz.Store`: quien lee su estado se vuelve a dibujar cuando cambia."},
            "pyzed.Store": {**_R, "desc": "Valores que comparte toda la app (estado global). Los campos son atributos de clase anotados con su valor por defecto (cada instancia recibe su copia); `Cart(items=[...])` pone algunos. Solo se vuelven a dibujar los componentes que leyeron un campo que cambió, también si cambió en otro hilo. `update(**valores)` y `batch()` agrupan cambios, `subscribe(callback)` avisa tras cada uno, `changed()` tras cambiar una lista en su sitio, `reset()` vuelve a los valores por defecto y `to_dict()` los da. `persist = \"nombre\"` los guarda entre ejecuciones como JSON.",
                            "example": 'class Cart(pz.Store):\n    items: list = []\n\ncart = Cart()'},
        }),
        ("Notificaciones", {
            "pyzed.notify": {**_R, "desc": "Muestra una notificación nativa del escritorio (toasts en Windows, el Centro de notificaciones en macOS, el servidor de notificaciones por D-Bus en Linux) y la devuelve. `icon` e `image` son rutas o bytes PNG; `actions` son botones, como `{id: texto}` o una lista de textos (un id que empieza por `/` o `?` abre esa página); `href` es la página que abre un clic. `on_click(notificación)`, `on_action(id)` y `on_close(motivo)` corren en el hilo de la interfaz. `urgency` es `\"low\"`, `\"normal\"` o `\"critical\"`, `sound` `True`, `False` o el nombre de un sonido, `timeout` los segundos en pantalla y `tag` reemplaza a una notificación anterior con la misma etiqueta.",
                             "example": 'pz.notify("Pedido enviado", "Va de camino", href="/orders/3")'},
            "pyzed.DesktopNotification": {**_R, "desc": "Una notificación mostrada con `pz.notify`: `close()` la quita y `update(...)` la cambia. `native` es `False` cuando se mostró sin las notificaciones del sistema (sin botones ni clics), `closed` cuando salió de la pantalla y `reason` por qué: `\"expired\"`, `\"dismissed\"`, `\"closed\"` o `\"unknown\"`."},
        }),
    ],
})

# -- Más componentes: valoraciones, rangos, etiquetas, pasos, páginas, carga y datos ---------------
_section("ui", "Controles", {
    "pyzed.ui.rating": {
        "desc": "Una fila de estrellas (o cualquier icono) para dar o mostrar una puntuación. Al pulsar una estrella se envía su número; con `clearable`, pulsar la encendida envía 0. Sin `on_change` solo muestra el valor, redondeado a la estrella más cercana. Con el foco, las flechas lo cambian de uno en uno.",
        "params": {"value": "Cuántas estrellas están encendidas (redondeado).", "on_change": "Función que recibe el número de estrellas elegido (de 0 a `max`).",
                   "max": "Cuántas estrellas hay.", "icon": "Icono de Lucide de cada estrella.", "size": "Tamaño del icono en píxeles.",
                   "tint": "Color de las estrellas encendidas (un token del tema o un color hex).", "clearable": "Pulsar el valor actual envía 0."},
        "example": "ui.rating(self.stars, lambda n: setattr(self, \"stars\", n))",
    },
    "pyzed.ui.range_slider": {
        "desc": "Un deslizador con dos tiradores que elige un rango. Al pulsar la barra se mueve allí el tirador más cercano y al arrastrar sigue moviéndose; los tiradores nunca se cruzan.",
        "params": {"value": "`(bajo, alto)`.", "on_change": "Función que recibe el nuevo `(bajo, alto)`.", "min": "Valor más pequeño.", "max": "Valor más grande.",
                   "step": "Los valores se ajustan a múltiplos de esto.", "min_gap": "Distancia mínima entre los dos tiradores.",
                   "on_release": "Se envía al soltar el tirador (guarda o aplica ahí).", "tint": "Color del rango entre los tiradores.",
                   "show_value": "Añade `bajo – alto` al lado: `True` o un formato para cada extremo, como `\"{:.0f} €\"`."},
        "example": "ui.range_slider(self.price, lambda v: setattr(self, \"price\", v), min=0, max=500, step=5, show_value=\"{:.0f} €\")",
    },
    "pyzed.ui.tag_input": {
        "desc": "Una caja de fichas que se pueden quitar, con un campo para escribir más. Intro o una coma convierten el texto en etiqueta; `on_change` recibe la lista nueva, igual que al pulsar la x de una ficha.",
        "params": {"tags": "Tu lista de etiquetas.", "on_change": "Función que recibe la nueva lista de etiquetas.", "text": "Lo que se está escribiendo (también es tu estado).",
                   "on_input": "Función que recibe el texto que se escribe.", "suggestions": "Etiquetas que se ofrecen bajo el campo mientras el texto coincide.",
                   "max_tags": "Oculta el campo cuando la lista llega a este número.", "unique": "Una etiqueta que ya está en la lista no se vuelve a añadir.",
                   "tint": "Color de las fichas."},
        "example": "ui.tag_input(self.tags, lambda tags: setattr(self, \"tags\", tags), text=self.typing,\n             on_input=lambda text: setattr(self, \"typing\", text), placeholder=\"Añade una etiqueta…\")",
    },
    "pyzed.ui.stepper": {
        "desc": "Los pasos de un asistente o de una compra: los hechos llevan una marca, el actual va rodeado y la línea entre ellos se llena al avanzar.",
        "params": {"steps": "Títulos o tuplas `(título, descripción)`.", "current": "Índice del paso en curso (`len(steps)` cuando están todos hechos).",
                   "on_select": "Se llama con el índice del paso pulsado.", "linear": "Solo se pueden pulsar los pasos hechos y el actual.",
                   "errors": "Índices de pasos pintados con el color de error.", "vertical": "Apila los pasos, con la descripción bajo cada título.",
                   "tint": "Color de los pasos hechos y de la línea."},
        "example": "ui.stepper([\"Cuenta\", \"Dirección\", \"Pago\"], self.step, lambda i: setattr(self, \"step\", i))",
    },
    "pyzed.ui.pagination": {
        "desc": "Números de página con flechas de anterior y siguiente (`‹ 1 … 4 5 6 … 20 ›`). Las páginas empiezan en 1.",
        "params": {"page": "La página actual, desde 1.", "pages": "Cuántas páginas hay.", "on_change": "Se llama con la página pulsada.",
                   "siblings": "Páginas a cada lado de la actual.", "boundaries": "Páginas que siempre se ven en cada extremo.",
                   "size": '`"sm"`, `"md"` o `"lg"`.', "compact": "Muestra `4 / 20` entre las flechas en lugar de los números."},
        "example": "ui.pagination(self.page, 20, lambda n: setattr(self, \"page\", n))",
    },
})
_section("ui", "Datos y feedback", {
    "pyzed.ui.line_chart": {
        "desc": "Un gráfico de líneas con ejes: una lista de números, varias listas o `{nombre: valores}` (que añade una leyenda). El eje y muestra cuatro pasos entre `min` y `max`.",
        "params": {"series": "Una lista de números, una lista de listas o un dict `{nombre: valores}`.", "labels": "Etiquetas bajo el eje x (se aclaran si no caben).",
                   "colors": "Colores de las líneas (por defecto, los del tema).", "fill": "Sombrea bajo cada línea.", "points": "Marca cada valor con un punto.",
                   "grid": "Dibuja las líneas horizontales.", "legend": "Con un dict, `False` oculta los nombres bajo el gráfico.",
                   "min": "Base del eje y (sale de los datos con `None`).", "max": "Tope del eje y (sale de los datos con `None`)."},
        "example": "ui.line_chart({\"Visitas\": [12, 18, 15, 24], \"Ventas\": [4, 6, 5, 9]}, labels=[\"T1\", \"T2\", \"T3\", \"T4\"])",
    },
    "pyzed.ui.gauge": {
        "desc": "Un medidor de media circunferencia para un número, como un velocímetro. `thresholds` cambia el color del arco al subir el valor.",
        "params": {"value": "El número que se muestra.", "min": "Valor del extremo izquierdo.", "max": "Valor del extremo derecho.", "size": "Ancho en píxeles.",
                   "thickness": "Grosor del arco.", "unit": "Texto tras el número (`\"%\"`, `\"°C\"`).", "label": "Texto bajo el número.",
                   "thresholds": 'Pares `(desde_valor, color)`, como `[(70, "warning"), (90, "error")]`.'},
        "example": "ui.gauge(self.cpu, unit=\"%\", label=\"CPU\", thresholds=[(70, \"warning\"), (90, \"error\")])",
    },
    "pyzed.ui.progress_ring": {
        "desc": "Una barra de progreso redonda que se llena en el sentido de las agujas del reloj desde arriba. `value=None` gira.",
        "params": {"value": "Progreso hasta `max`, o `None` para que gire.", "max": "El valor del anillo lleno.", "size": "Diámetro en píxeles.",
                   "thickness": "Grosor del anillo.", "show_value": "Escribe el porcentaje en el centro.", "label": "Otro texto en el centro (`\"3/8\"`)."},
        "example": "ui.progress_ring(0.6, show_value=True, size=48)",
    },
    "pyzed.ui.skeleton": {
        "desc": "Un marcador gris que late donde el contenido aún está cargando. `lines` hace un párrafo y `circle` un avatar.",
        "params": {"height": "Alto de cada barra (el diámetro con `circle`).", "lines": "Apila varias barras, la última más corta.",
                   "circle": "Un marcador redondo de `height`.", "animated": "Late (se queda quieto si el sistema pide reducir el movimiento)."},
        "example": "ui.skeleton(lines=3)",
    },
    "pyzed.ui.TimelineItem": {
        "desc": "Una entrada de `ui.timeline`.",
        "params": {"title": "Título.", "description": "Texto atenuado bajo el título.", "time": "Texto a la derecha del título (una fecha, una hora).",
                   "icon": "Icono dentro del punto.", "tint": "Color del punto.", "content": "Cualquier widget bajo el texto."},
    },
    "pyzed.ui.timeline": {
        "desc": "Sucesos en orden a lo largo de una línea: un historial, un registro de cambios, los pasos de un envío. Cada entrada lleva un punto unido al siguiente.",
        "params": {"items": "Objetos `ui.TimelineItem`, dicts con las mismas claves o títulos sueltos.", "on_press": "Se llama con el índice de la entrada pulsada.",
                   "dense": "Puntos pequeños y menos espacio."},
        "example": "ui.timeline([ui.TimelineItem(\"Pedido hecho\", time=\"09:12\", icon=\"shopping-cart\"),\n             ui.TimelineItem(\"Enviado\", \"En camino.\", time=\"14:30\", icon=\"truck\")])",
    },
    "pyzed.ui.description_list": {
        "desc": "Pares de nombre y valor, uno por fila: los detalles de un archivo, un pedido o un dispositivo. Un valor puede ser texto o cualquier widget.",
        "params": {"items": "Un dict o pares `(nombre, valor)`.", "label_width": "Ancho de la columna de nombres.", "vertical": "Pone cada nombre sobre su valor.",
                   "dividers": "Líneas entre filas.", "mono_values": "Valores de texto en fuente monoespaciada (ids, hashes).",
                   "selectable": "Los valores de texto se pueden seleccionar y copiar."},
        "example": "ui.description_list({\"Nombre\": \"informe.pdf\", \"Tamaño\": \"2,4 MB\", \"Estado\": ui.badge(\"Sincronizado\", tint=\"success\")})",
    },
})

_section("app", "Dirección de escritura", {
    "pyzed.direction": {
        "desc": "Maqueta `content` en una dirección de escritura. De derecha a izquierda refleja el diseño: las filas empiezan por la derecha, la alineación `\"left\"`, el relleno y los márgenes pasan al lado del inicio, los pop-ups y tooltips a la `\"left\"` se abren a la derecha, los sliders y barras de progreso crecen desde la derecha y las flechas y chevrones apuntan al otro lado. El texto conserva su propio orden (el algoritmo bidireccional de Unicode) y se alinea a la derecha. `widget.direction(\"rtl\")` hace lo mismo. Ver [Derecha a izquierda](/pyzed/es/guides/rtl/).",
        "params": {"content": "La parte a maquetar.", "direction": "`\"rtl\"`, `\"ltr\"` (una parte que sigue de izquierda a derecha dentro de una ventana de derecha a izquierda) o `\"auto\"` (según el idioma de `pz.i18n`)."},
        "example": """
            pz.column([pz.text("مرحبا"), pz.row([pz.icon("chevron-right"), pz.text("التالي")])]).direction("rtl")
            pz.text("+1 555 0100").direction("ltr")
        """,
    },
    "pyzed.set_direction": {
        "desc": "Fija la dirección de escritura de todas las ventanas que no fijan la suya. Empieza en `\"auto\"`: de derecha a izquierda cuando el idioma de `pz.i18n` se escribe así.",
        "params": {"direction": "`\"ltr\"`, `\"rtl\"` o `\"auto\"`."},
    },
    "pyzed.get_direction": {"desc": "La dirección que usan las ventanas que no fijan la suya: `\"ltr\"` o `\"rtl\"` (con `\"auto\"` ya resuelto)."},
    "pyzed.is_rtl": {"desc": "Si la ventana que se está dibujando es de derecha a izquierda (dentro de `view`); si no, si lo son las ventanas por defecto. Para componentes que colocan cosas por su cuenta (un canvas, un pin en una x calculada)."},
    "pyzed.bidi.is_rtl_language": {"desc": "Si un idioma se escribe de derecha a izquierda: `\"ar\"`, `\"he-IL\"`, `\"fa_IR\"`, `\"ur\"`...", "params": {"language": "Un código de idioma."}},
    "pyzed.bidi.mirrored_icon": {"desc": "El icono que se muestra en lugar de `name` en una parte de derecha a izquierda: `\"chevron-left\"` por `\"chevron-right\"`, `\"redo\"` por `\"undo\"`; el propio `name` si el icono no se refleja.", "params": {"name": "Un nombre de icono de Lucide."}},
    "pyzed.bidi.RTL_LANGUAGES": {"desc": "Los códigos de los idiomas que se escriben de derecha a izquierda: árabe, hebreo, persa, urdu, pastún, sindhi, kurdo sorani, uigur, dhivehi, ídish, siríaco y n'ko.", "no_signature": True},
}, before="Referencia integrada")

# -- Hoja de cálculo -----------------------------------------------------------------------------
_SHEET_EVENTS = {
    "on_change": "Recibe un dict cuando el usuario cambia celdas, formatos o la estructura: `action` (`\"edit\"`, `\"paste\"`, `\"fill\"`, `\"clear\"`, `\"format\"`, `\"sort\"`, `\"undo\"`...), `range` y `sheet`.",
    "on_select": "Recibe un dict cuando cambia la selección (lee `book.selection`).",
    "on_context": "Recibe, con un clic derecho, `kind` (`\"cell\"`, `\"row\"` o `\"column\"`), `cell`, `x` e `y` (relativas a la cuadrícula): muestra ahí un menú.",
    "on_dropdown": "Se llama cuando debe abrirse la lista de una celda: `cell`, `options`, `x`, `y`, `width`.",
    "on_filter": "Se llama al pulsar un botón de filtro de la cabecera: `column`, `x`, `y`.",
    "on_find": "Se llama con Ctrl+F o Ctrl+H: `mode` (`\"find\"` o `\"replace\"`).",
    "on_invalid": "Se llama cuando un valor escrito incumple una validación estricta: `cell`, `value`, `message`.",
    "on_edit": "Se llama cuando empieza o termina la escritura en una celda: `editing`.",
}
PAGES.append({
    "slug": "spreadsheet",
    "title": "Hoja de cálculo (pz.Workbook, ui.Spreadsheet)",
    "description": "Referencia de la API de la hoja de cálculo de Pyzed: pz.Workbook (celdas, fórmulas, formatos, archivos), la cuadrícula pz.sheet y el componente ui.Spreadsheet.",
    "order": 10.9,
    "intro": """
        Una hoja de cálculo como Google Sheets o Excel. `pz.Workbook` guarda los datos y calcula las
        fórmulas, `pz.sheet` dibuja la cuadrícula y `ui.Spreadsheet` añade barra de herramientas,
        menús y pestañas de hojas. Ver la [sección Hoja de cálculo](/pyzed/es/spreadsheet/).

        ```python
        book = pz.Workbook()
        book["A1"], book["A2"], book["A3"] = 2, 3, "=A1*A2"
        ui.Spreadsheet(book=book)
        ```
    """,
    "sections": [
        ("Libro", {
            "pyzed.Workbook": {
                "desc": "Un libro de hoja de cálculo: hojas de celdas con valores, fórmulas y formatos. Las celdas se leen y escriben por su dirección (`book[\"B2\"] = \"=SUM(A1:A9)\"`; `book[\"A1:C3\"]` da filas de valores); además da formato, ordena, filtra, deshace y abre y guarda archivos CSV y Excel. Se muestra (y edita) con `ui.Spreadsheet(book=book)` o `pz.sheet(book)`. Las direcciones pueden nombrar una hoja (`\"Ventas!A1\"`); sin ella usan la hoja activa. Las filas y columnas empiezan en 1, como en la cuadrícula; las columnas también se aceptan como letras (`\"C\"`).",
                "params": {"sheets": "Nombres de las hojas con que empieza (una `\"Sheet1\"` si no se indica)."},
                "example": """
                    book = pz.Workbook(sheets=["Ventas", "Equipo"])
                    book["Ventas!B2"] = "=SUM(C2:C9)"
                    book.format("A1:G1", bold=True, fill="#e8f0fe")
                    book.save("informe.xlsx")
                """,
                "extra": "Cada método se explica en [El libro en Python](/pyzed/es/spreadsheet/workbook/), [Formato](/pyzed/es/spreadsheet/formatting/), [Ordenar, filtrar y validar](/pyzed/es/spreadsheet/data/), [Filas, columnas y hojas](/pyzed/es/spreadsheet/structure/) y [Archivos](/pyzed/es/spreadsheet/files/); `help(pz.Workbook)` los lista con su documentación.",
            },
        }),
        ("Mostrarlo", {
            "pyzed.ui.Spreadsheet": {
                "desc": "Un componente: la hoja de cálculo entera, con la cuadrícula y su barra de fórmulas, una barra de herramientas, menús con el clic derecho, una barra de búsqueda, paneles de formato condicional, validación y notas, pestañas de hojas y una barra de estado con la suma de la selección. Todo lo que hace el usuario va a `book`. Ver [El componente Spreadsheet](/pyzed/es/spreadsheet/component/).",
                "params": {"book": "El `pz.Workbook` que muestra y edita (uno nuevo y vacío si es `None`). Guárdalo en tu app para que sus datos sobrevivan a las reconstrucciones de la vista.",
                           "toolbar": "Muestra la barra de herramientas.", "formula_bar": "Muestra el cuadro de nombres y la barra de fórmulas.",
                           "tabs": "Muestra las pestañas de hojas y la barra de estado.", "headers": "Muestra las letras de columna y los números de fila.",
                           "readonly": "Se puede seleccionar, copiar y buscar, pero no cambiar nada.",
                           "text_size": "Tamaño en píxeles del texto de 10 pt.",
                           "on_change": "Recibe `event.value` con `action`, `range` y `sheet` cuando el usuario cambia algo.",
                           "on_select": "Recibe `event.value` con `range` y `sheet` cuando cambia la selección."},
                "members": False,
                "example": "ui.Spreadsheet(book=self.book, on_change=lambda e: print(e.value.action, e.value.range))",
            },
            "pyzed.sheet": {
                "desc": "La cuadrícula de la hoja de cálculo sola: celdas, cabeceras y barra de fórmulas, con selección, edición, fórmulas, el controlador de relleno, copiar y pegar y los atajos de Sheets y Excel. Solo dibuja las celdas visibles. No dibuja menús: sus eventos dicen dónde pulsó el usuario. Ver [La cuadrícula sola](/pyzed/es/spreadsheet/grid/).",
                "params": {"book": "El `pz.Workbook` que muestra.", "colors": "Un dict de colores (`background`, `grid`, `header`, `text`, `accent`, `selection`...); `ui.sheet_colors(theme)` crea uno a partir de un tema.",
                           "text_size": "Tamaño en píxeles del texto de 10 pt.", "formula_bar": "Muestra el cuadro de nombres y la barra de fórmulas.",
                           "headers": "Muestra las letras de columna y los números de fila.", "readonly": "Solo seleccionar y copiar.", **_SHEET_EVENTS},
                "example": "pz.sheet(self.book, formula_bar=False, on_change=lambda e: print(e[\"action\"], e[\"range\"]))",
            },
            "pyzed.ui.sheet_colors": {
                "desc": "Los colores que `ui.Spreadsheet` da a su cuadrícula para un tema, como el dict que recibe `pz.sheet(colors=...)`.",
                "params": {"theme": "Un tema (el actual si no se indica)."},
            },
        }),
    ],
})

MEMBERS.update({
    "pyzed.Workbook.open": "Abre un archivo: `.xlsx`, `.xlsm`, `.xls`, `.ods`, `.csv`, `.tsv` o `.txt`.",
    "pyzed.Workbook.from_bytes": "Un libro a partir de los bytes de un archivo de Excel u OpenDocument.",
    "pyzed.Workbook.from_csv": "Un libro con el texto CSV en su hoja (el separador se detecta si no se indica).",
    "pyzed.Workbook.from_rows": "Un libro con filas (listas o dicts; los dicts escriben una fila de cabecera).",
    "pyzed.Workbook.functions": "Las funciones que pueden usar las fórmulas: `[(nombre, argumentos, descripción), ...]`.",
    "pyzed.Workbook.column_name": "Las letras de una columna a partir de su número, empezando en 1 (`column_name(28) == \"AB\"`).",
})
