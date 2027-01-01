---
title: Agentes de IA
description: "El panel del agente de Pyzed Design: Claude Code, Codex, Gemini CLI o cualquier agente del Agent Client Protocol crea formularios y componentes y escribe su código Python, con asistente en línea."
sidebar:
  order: 10.5
---

El panel **Agente** (dock derecho, junto a Propiedades y Eventos) es un agente de IA.
Describe lo que quieres y lee el formulario abierto, añade y ordena controles, conecta eventos, escribe los
manejadores, crea formularios y componentes nuevos y revisa su propio código. Cada cambio que hace es un paso
normal de deshacer, y puedes rechazar toda la ejecución de una vez.

El agente es **cualquier agente que hable el [Agent Client Protocol](https://agentclientprotocol.com)** (ACP):
Claude Code, Codex (ChatGPT), Gemini CLI, GitHub Copilot o cualquiera del [registro ACP](#agentes-externos), con tu
propia cuenta y tu plan. Pyzed le da todo el editor y todo el conocimiento de Pyzed. No hay claves de API que pegar:
cada agente entra con tu cuenta.

![El agente añadió un interruptor y conectó su evento](../../../../../screenshots/designer-agent.png)

## Primeros pasos

1. Abre el panel: la pestaña **Agente** del dock derecho, **Ver → Paneles → Agente** o <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>A</kbd>.
2. La primera vez el panel te pide **elegir un agente de IA**. **Claude Code**, **Codex**, **Gemini CLI** y
   **GitHub Copilot** están a un clic: Pyzed añade el agente y empieza una conversación con él, y el agente te pide
   entrar con tu cuenta la primera vez ([cómo](#agentes-externos)). Necesitan [Node.js](https://nodejs.org) 22 o
   posterior. **Cualquier otro agente ACP…** abre el registro.
3. Escribe lo que quieres y pulsa <kbd>Intro</kbd>.

![La primera vez: Claude Code, Codex, Gemini CLI o GitHub Copilot con un clic, o cualquier otro agente ACP](../../../../../screenshots/designer-agent-pick.png)

![Una conversación vacía: todo el panel es el editor de mensajes](../../../../../screenshots/designer-agent-empty.png)

## El panel

El panel se ve y funciona como el Agent Panel de Zed, con cualquier [agente ACP](#agentes-externos) como Claude
Code, Codex o Gemini CLI.

| Parte | Qué hace |
| --- | --- |
| **Barra superior** | El icono del agente y el título de la conversación (**Hilo nuevo con Claude Code**, con el nombre del agente, mientras está vacía). Pulsa el título para renombrarla. A la derecha: **+** (una conversación nueva con cualquiera de tus [agentes](#agentes-externos), los listos para usar que aún no añadiste, y **Añadir más agentes**), **pantalla completa** (el panel ocupa toda la ventana; púlsalo otra vez para devolverlo a su dock) y **⋯**. |
| **Menú ⋯** | **Hilo actual** (**Renombrar hilo**, **Copiar el hilo como Markdown**, **Abrir el hilo como Markdown**), **Servidores MCP** (**Añadir servidor…**), **Contexto** (**Skills** y **Abrir las reglas del proyecto** / **Crear reglas del proyecto**, el `AGENTS.md` del proyecto), **Ajustes**, **Historial de hilos** y **Mostrar el razonamiento**. **Volver a iniciar sesión** y **Reiniciar el agente** (su programa arranca de nuevo). |
| **Tus mensajes** | Tarjetas del color del editor. El agente guarda su propio historial de la conversación, así que no se pueden editar, como en Zed; un [punto de control](#puntos-de-control) devuelve los documentos. |
| **La respuesta del agente** | Markdown. Su razonamiento queda plegado bajo **Pensamiento** (púlsalo para leerlo). Arrastra sobre cualquier texto de la conversación para seleccionarlo (doble clic elige una palabra, triple clic un párrafo) y pulsa <kbd>Ctrl</kbd>+<kbd>C</kbd>. Con clic derecho sobre la conversación: **Copiar**, **Seleccionar todo**, **Copiar esta respuesta**, **Copiar el hilo como Markdown** e **Ir arriba**. |
| **Llamadas a herramientas** | Una línea por cada paso, en el momento en que ocurre: el icono del tipo de paso, qué hace el agente (**Añadiendo controles**, **Read file**…) y sobre qué trabaja. Pulsa una línea para ver su entrada y su salida. Las ediciones y los comandos son tarjetas: el diff, o la salida del comando mientras corre. Un diff largo muestra sus primeras líneas y **… N líneas más** lo despliega; las líneas largas se desplazan de lado y un diff alto tiene su propia barra de desplazamiento. Un comando que no cabe en su cabecera se corta ahí; despliega la tarjeta para leerlo entero (y copiarlo) encima de su salida. Una llamada que espera tu permiso lo pide en su tarjeta: **Permitir siempre**, **Permitir** o **Rechazar**. Una llamada fallida muestra una ✕ roja. |
| **Fin de un turno** | Cuánto tardó el agente y cuántos tokens escribió (`42s • 3.8k tokens`), **Copiar esta respuesta** y, en el último turno, **Ir arriba**. Mientras trabaja, un indicador con el tiempo y los tokens hasta ahora. |
| **Barra de actividad** | Pegada encima del editor de mensajes, lo que necesita tu atención: una llamada **Esperando confirmación**, el **Plan** (`Actual: …  quedan 2`; púlsalo para ver todos los pasos), las **Ediciones** (`2 archivos • +12 -3`, con **Revisar los cambios**, **Rechazar todo** y **Mantener todo**; despliégalo para **Conservar** o **Rechazar** cada archivo) y los [mensajes en cola](#mensajes-en-cola). |
| **Editor de mensajes** | Crece con el texto. <kbd>Intro</kbd> envía y <kbd>Mayús</kbd>+<kbd>Intro</kbd> empieza otra línea. Escribe <kbd>@</kbd> para [añadir contexto](#añadir-contexto-con-) y <kbd>/</kbd> para [comandos](#comandos-con-); en su lista <kbd>↑</kbd> <kbd>↓</kbd> te mueven, <kbd>Intro</kbd> elige y <kbd>Esc</kbd> la cierra. Las flechas de arriba a la derecha lo hacen más alto. Una conversación vacía es todo editor de mensajes, como en Zed. |
| **Izquierda de la fila inferior** | **+** (**Añadir contexto**: archivos, el formulario, su código, controles, **Adjuntar imágenes…**, **Pegar imagen** y **Captura del formulario**; ver [Imágenes](#imágenes)) y **Seguir al agente** (la mira: ver [Ver trabajar al agente](#ver-trabajar-al-agente)). |
| **Derecha de la fila inferior** | Un pequeño anillo con cuánto ocupa la ventana de contexto del agente (`48k / 1M`; amarillo pasado el 80 % y rojo pasado el 95 %), las [opciones del agente](#agentes-externos) (o el selector de agentes, antes de que arranque) y **Enviar**. Mientras el agente trabaja, **Enviar** pasa a ser **Detener**, o **Poner en cola** cuando hay texto. |
| **Opciones del agente** | Las opciones que ofrece el agente, como en Zed: sus modos (los de Claude Code: **Default**, **Accept edits**, **Plan mode**…), sus modelos (**Fable 5.1**, **Opus 5.5**, **Sonnet 5.5**, **Haiku 5.5**), su esfuerzo o nivel de razonamiento y todo lo demás que liste. Claude Code y Codex usan la última versión de su adaptador, así que los modelos nuevos aparecen solos. Pyzed recuerda lo que eliges para las próximas conversaciones con ese agente. |

**Ajustes → Permisos** dice qué puede hacer el agente sin preguntar, como los perfiles de Zed. Cuando el agente
pide un permiso, Pyzed responde según eso:

| Permiso | Qué puede hacer el agente |
| --- | --- |
| **Preguntar antes de escribir** | Edita libremente el formulario abierto (cada cambio se puede deshacer); pregunta antes de crear documentos, escribir archivos o ejecutar código. Por defecto. |
| **Omitir permisos** | Nunca pregunta: escribe archivos y crea documentos por su cuenta. |
| **Solo lectura** | Solo lee: responde preguntas y sugiere código sin cambiar nada. |
| **Solo conversación** | Sin herramientas: una conversación simple con el agente. |

### Puntos de control

Cuando el agente cambió documentos después de un mensaje, encima de él aparece **Restaurar punto de control**.
Deja esos formularios y su código como estaban cuando enviaste ese mensaje, sin tocar la conversación. Los puntos
de control duran mientras Pyzed Design está abierto.

### Mensajes en cola

Puedes seguir escribiendo mientras el agente trabaja: <kbd>Intro</kbd> pone el mensaje en una cola, que se ve en la
barra de actividad (**1 mensaje en cola**), y se envía cuando el agente termina. Despliégala para editar un mensaje
(vuelve al editor de mensajes) o quitarlo. **Enviar ya** detiene al agente para que el siguiente mensaje salga en el
momento; **Vaciar** borra la cola. Una ejecución que se para con un error o que espera un inicio de sesión deja la
cola esperando.

![El selector de agentes: tus agentes, y Claude Code, Codex, Gemini CLI y GitHub Copilot para añadir con un clic](../../../../../screenshots/designer-agent-models.png)

Cada mensaje lleva una nota breve de dónde estás (el proyecto y su entorno, el documento abierto con sus controles y
su código, los controles seleccionados, el manejador del editor de código), así que "alinea estos" o "valida este
campo" se refieren a lo que tienes delante. El agente además empieza sabiendo los controles (cada tipo
con sus props y eventos), los temas, los componentes de `pz.ui` y las buenas prácticas de Pyzed, así que construye
enseguida en lugar de buscarlos primero.

### Añadir contexto con @

Escribe <kbd>@</kbd> (o pulsa **+**) y elige qué adjuntar: la **selección**, el **formulario** abierto, su
**código**, uno de sus **controles**, un **archivo** del proyecto (un archivo de imagen va como imagen) o una
**captura** del formulario abierto. Sigue escribiendo para filtrar la lista;
<kbd>Intro</kbd> elige la fila resaltada. Lo que elijas aparece como una etiqueta sobre el mensaje y su contenido
va con el mensaje, así el agente no tiene que buscarlo. Los archivos que pueden tener secretos (`.env`, claves…)
nunca se ofrecen.

![Añadir contexto con @](../../../../../screenshots/designer-agent-mention.png)

### Comandos con /

Escribe <kbd>/</kbd> al principio del mensaje:

| Comando | Hace |
| --- | --- |
| `/new` | Empieza una conversación nueva. |
| `/app` | Empieza una petición para [crear una aplicación completa](#crear-una-aplicación). |
| `/history` | Muestra las conversaciones pasadas. |
| `/settings` | Abre los ajustes de los agentes de IA. |
| `/form`, `/component` | Empieza una petición para generar un formulario o un componente. |
| `/explain` | Explica el formulario abierto y sus manejadores. |
| `/fix` | Revisa el código del formulario con `validate_code` y corrige lo que encuentre. |
| `/tidy` | Alinea los controles e iguala los márgenes. |
| `/look` | Hace una captura del formulario, la mira y mejora su distribución y su diseño. |

El agente añade sus propios comandos a la lista (`/compact` o `/review` de Claude Code,
por ejemplo): al elegir uno se envía al agente, o espera su texto si lleva.

### Qué puede hacer el agente

Pyzed le da al agente las herramientas del editor por MCP (ver [Agentes externos](#agentes-externos)); sus propias
herramientas (archivos, la terminal, la web) siguen siendo suyas.

| Herramienta | Hace |
| --- | --- |
| `get_document` | Lee el formulario o componente abierto: ajustes, cada control con su rect, anclaje, props, eventos y estilo, lo que no cabe en [otros tamaños](/pyzed/es/editor/several-sizes/), la selección y el código. |
| `add_controls`, `add_control`, `update_control`, `remove_controls` | Coloca un diseño entero de una vez, o un control; cambia, [ancla](/pyzed/es/editor/layouts/#anclajes-disposiciones-libres-que-se-adaptan), mueve a un contenedor, renombra y borra controles. Tipos y props se comprueban contra los reales. |
| `set_form`, `select_controls` | Cambia el título, tamaño, tema o estilo del formulario y los otros tamaños en los que lo ves; selecciona controles para que los veas. |
| `wire_event`, `set_handler`, `set_code` | Conecta eventos y escribe un manejador o el módulo entero (debe ser Python válido). |
| `new_document`, `save_document` | Crea un formulario o componente junto al abierto y lo abre en una pestaña; guarda. |
| `list_components`, `describe_component`, `search_icons`, `list_themes`, `read_docs`… | El mismo conocimiento que el [servidor MCP](/pyzed/es/guides/mcp/): componentes, iconos, temas y esta documentación. |
| `validate_code`, `validate_form` | Revisan código y formularios antes de devolverlos. |
| `screenshot_form` | Dibuja el formulario abierto en una imagen y la mira, para revisar la distribución tal como la ves, en su tamaño o en una ventana más estrecha o más grande. |
| `run_app` | Ejecuta la app (el formulario principal del proyecto u otro) en el entorno del propio proyecto sin mostrar ninguna ventana, y devuelve lo que imprimió (errores y trazas incluidos) y una imagen de su ventana. |
| `update_plan` | Muestra el plan del agente como una lista sobre el cuadro de mensaje y lo mantiene al día. |
| `list_commands`, `run_command` | Ejecuta cualquier comando de los menús y de la paleta de comandos que trabaje sobre el diseño: deshacer y rehacer, agrupar la selección en una fila, columna o cuadrícula, traer al frente, añadir auto layout, zoom, [Varios tamaños](/pyzed/es/editor/several-sizes/), mostrar u ocultar docks, la cuadrícula o la barra rápida. Guardar, ejecutar y los diálogos tienen sus propias herramientas o siguen siendo tuyos. |
| `list_tabs`, `switch_tab`, `close_tab` | Ve las pestañas abiertas, trae una al frente o cierra una (nunca una con cambios sin guardar). |
| `try_form` | [Prueba el formulario en el lienzo](/pyzed/es/editor/try-on-the-canvas/) con su código, o vuelve a su diseño. Ejecuta código, así que pregunta antes. |
| `update_control` con `animations` | Da a un control sus [animaciones](/pyzed/es/editor/animations-and-effects/): un preset y un disparador (al aparecer, al pasar el ratón, un clic, un valor nuevo, el evento de otro control...). |
| `set_component_property`, `set_component_event`, `bind_property` | En un [componente](/pyzed/es/editor/component-designer/): añade, cambia o quita sus propiedades y eventos, y enlaza la prop de un control con ellas. |
| `get_project`, `create_project`, `add_dependency`, `check_project`, `open_document` | Leen el proyecto abierto (formularios, componentes, dependencias, punto de entrada), crean uno nuevo y lo abren, añaden un paquete con uv, ejecutan las comprobaciones del proyecto y abren cualquiera de sus archivos en una pestaña. |
| `list_examples`, `read_example`, `new_form` | Los ejemplos de Pyzed para aprender de ellos, y un formulario inicial escrito a partir de una descripción. |
| `read_skill`, `read_skill_file` | Leen las [skills](#skills) activadas. |
| Los [servidores MCP](#servidores-mcp) que añadiste | Sus herramientas: el agente se conecta a ellos por su cuenta. |

Con el permiso **Preguntar antes de escribir**, las herramientas que **crean o escriben archivos** preguntan
antes: su tarjeta muestra **Permitir siempre**, **Permitir** y **Rechazar**. **Permitir siempre** se recuerda:
**Ajustes → Permisos** lista esas herramientas y **Volver a preguntar** lo deshace. **Omitir permisos** no pregunta. Los
cambios al documento abierto nunca preguntan, porque se pueden deshacer.

El código que escribió el agente solo se ejecuta con tu permiso. `screenshot_form` ejecuta el formulario para
mirarlo, así que pregunta mientras tenga código del agente que aún no se ha ejecutado; deja de preguntar cuando lo
permites, ejecutas el formulario o conservas los cambios. Un formulario o un componente que
[estás probando en el lienzo](/pyzed/es/editor/try-on-the-canvas/) vuelve a **Diseño** cuando el agente cambia su
código. En un proyecto en [modo restringido](/pyzed/es/editor/projects/#modo-restringido) el
agente no ejecuta nada, y las reglas y habilidades del propio proyecto se dejan fuera.

## Imágenes

El agente puede mirar imágenes: una maqueta que reconstruir, una captura de un error, el formulario tal como se ve
ahora. Añádelas con **+**:

- **Adjuntar imágenes…** abre el diálogo de archivos del sistema (PNG, JPEG, GIF o WebP, hasta 5 MB cada una).
- **Pegar imagen** toma la imagen que copiaste (una captura, una imagen del navegador). **Ctrl+V** (**Cmd+V** en
  macOS) en el cuadro de mensaje hace lo mismo cuando el portapapeles tiene una imagen y no texto.
- **Captura del formulario** dibuja el formulario abierto y la adjunta.

El formulario se dibuja fuera de pantalla en un proceso propio, con los paquetes del proyecto. Si el controlador
gráfico no puede dibujar sin ventana, el formulario se abre un momento en una ventana y se captura esa ventana, igual
en Windows, macOS y Linux. Si el código del formulario falla, el agente recibe el error y puede corregirlo.

Aparecen como miniaturas sobre el mensaje y en la conversación. Las herramientas también pueden responder con
imágenes: `screenshot_form` y las de los servidores MCP que devuelven imágenes. El agente tiene que admitir
imágenes (Claude Code, Codex y Gemini CLI lo hacen); uno que no, recibe una nota de que se adjuntó una imagen.

## Crear una aplicación

`/app` o una petición normal ("Crea una app para llevar mis gastos")
empiezan una aplicación entera, no solo un formulario. El agente conoce el editor (proyectos, formularios,
componentes, estilos, enlace de datos, el [servidor MCP](/pyzed/es/guides/mcp/) y esta documentación) y, en cada
mensaje, lo que está abierto: el proyecto y sus archivos, el formulario, la selección y las demás pestañas. Luego:

1. Hace un plan con `update_plan`: una tarjeta **Plan** sobre el cuadro de mensaje muestra cada paso, lo marca al
   terminarlo y se pliega cuando todo está hecho (pulsa su cabecera para plegarla tú).
2. Crea un [proyecto](/pyzed/es/editor/projects/) con `create_project` (o usa el abierto) y añade los paquetes que
   necesita con `add_dependency`.
3. Escribe los formularios y componentes, coloca sus controles, conecta los eventos y escribe el código, leyendo
   los ejemplos y la documentación de Pyzed cuando los necesita, y los guarda.
4. Mira cada formulario con `screenshot_form`, y ejecuta `check_project` y `validate_code` hasta que pasan.
5. Ejecuta la app con `run_app`, lee sus errores y la imagen de su ventana, arregla lo que falla y la vuelve a
   ejecutar hasta que arranca sin errores. Luego te dice qué construyó y cómo ejecutarla (<kbd>F5</kbd>).

Trabaja solo de principio a fin. Para que no se interrumpa, elige **Omitir permisos** en **Ajustes → Permisos**;
con **Preguntar antes de escribir**, pregunta antes de escribir archivos y antes de ejecutar la app.

## Generar formularios y componentes

**☰ → Generar con IA** ofrece un formulario o un componente (también en la paleta de comandos):
los dos abren el panel con el principio de la petición ya escrito: termina la frase y pulsa <kbd>Intro</kbd>. Por ejemplo:

> Crea un formulario nuevo para un cliente: nombre, correo, un desplegable de país y botones Guardar / Cancelar;
> Guardar valida el correo y muestra un aviso.

El agente crea `customer.pzform` y `customer.py`, los abre, coloca y alinea los controles, conecta los botones y
escribe los manejadores. Con un componente crea el `.pzcomp` y su clase, que luego aparece en el panel Insertar como cualquier [componente](/pyzed/es/editor/component-designer/).

## Asistente en línea

En el editor de código, <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>I</kbd> (o el botón ✦ de su cabecera) abre una barra
sobre el código. Describe el cambio y pulsa <kbd>Intro</kbd>: el agente de la conversación (o el de por defecto),
en una sesión propia sin herramientas, reescribe el manejador (o el archivo entero, en modo archivo completo) y el
editor muestra el resultado. **Deshacer** devuelve el código anterior y
**Conservar** cierra la barra. Nada se aplica al formulario hasta que pulses **Aplicar**, como con tus propias
ediciones.

![Asistente en línea sobre un manejador](../../../../../screenshots/designer-agent-inline.png)

## Ajustes

Los ajustes se abren dentro del panel, como en Zed: **⋯ → Ajustes del agente**, **Ajustes → Agentes de IA →
Ajustes de los agentes de IA…** o **Ajustes de los agentes de IA…** en la paleta de comandos. La flecha de la
cabecera vuelve a la conversación. Primero están los de cada día: el agente por defecto (sus propias opciones están
en la caja de mensajes), **Preguntar antes de escribir archivos** y los permisos. **Avanzado** despliega los agentes,
los servidores MCP, las skills, las reglas, el MCP de Pyzed en tus agentes y más opciones.

![El agente por defecto, los permisos y la parte Avanzado](../../../../assets/editor/agent-settings.png)

### Servidores MCP

**Servidores MCP** le da al agente cualquier servidor del
[Model Context Protocol](https://modelcontextprotocol.io): el agente lo arranca y usa sus herramientas por su cuenta.
**Añadir un servidor MCP** pide:

- un **Nombre**;
- el **Comando**, como lo escribirías en una terminal (`npx -y @modelcontextprotocol/server-github`,
  `uvx mcp-server-fetch`…), **o la URL** de un servidor remoto (Streamable HTTP);
- **Secretos**: pares `NOMBRE=valor` separados por `;`, que se pasan como variables de entorno (o como cabeceras
  para una URL). Van al llavero del sistema, nunca a `agents.json`.

**Probar** arranca el servidor y lista sus herramientas; el interruptor lo apaga sin quitarlo. Que una herramienta
pregunte antes depende del agente y de los [permisos](#el-panel).

### Agentes externos

El panel ejecuta Claude Code, Gemini CLI, Codex o cualquier agente que hable el
[Agent Client Protocol](https://agentclientprotocol.com), como en Zed. **Agentes externos**, en los ajustes, añade más:

- **Instalar desde el registro** lista los agentes del [registro de ACP](https://agentclientprotocol.com/registry)
  con un buscador. **Instalar** descarga el agente para tu sistema (un programa, o un paquete que se ejecuta con
  `npx` o `uvx`) en la carpeta de ajustes de Pyzed y lo añade. Cuando el registro tiene una versión más nueva, su
  fila ofrece **Actualizar**; **Desinstalar** lo quita junto con sus archivos.
- **Añadir agente propio** acepta cualquier comando, sus argumentos y sus secretos.

Empieza una conversación con un agente desde el menú **+**, o elígelo en el selector de agentes del cuadro de
mensaje. El interruptor de cada fila lo oculta sin quitarlo.

El agente corre como su propio programa en la carpeta del proyecto e inicia sesión a su manera. Cuando necesita
iniciar sesión, la conversación muestra **Inicia sesión en …** con un botón por cada forma que ofrece el agente,
como en Zed:

- **En el navegador** (un globo): el agente abre su página de inicio de sesión y el panel espera; cuando lo
  apruebas, Pyzed vuelve al frente y envía tu mensaje.
- **En una terminal**: el inicio de sesión del agente (por ejemplo `claude /login`, o `gemini` con su opción de
  inicio de sesión) se abre en una terminal; el panel comprueba cada pocos segundos y sigue solo cuando ya has
  iniciado sesión.
- **Con una clave**: el agente lee una clave de una variable; Pyzed abre la página para conseguirla y los
  **Secretos** del agente, donde se guarda en el llavero.

En WSL, el navegador y la terminal son los de Windows.

Pyzed responde a sus peticiones: lee y escribe archivos solo dentro del
proyecto y nunca los que pueden tener secretos, y pregunta antes de actuar según los [permisos](#el-panel)
(**Solo lectura** solo permite leer, **Solo conversación** rechaza todas las herramientas).

El menú **+** y el selector de agentes muestran **Claude Code**, **Codex**, **Gemini CLI** y **GitHub Copilot**
aunque todavía no los hayas añadido: un clic añade el agente y empieza una conversación con él. Codex entra con tu
cuenta de ChatGPT, Gemini CLI con tu cuenta de Google y Copilot con tu cuenta de GitHub, en su primer mensaje.

Lo que cuenta el agente se ve en el panel: sus propios comandos `/` en la
[lista de comandos](#comandos-con-), lo lleno que está su contexto en el medidor bajo el cuadro de mensaje, el
título que le da a la conversación y sus avisos. Una conversación guarda la sesión del agente: cuando vuelves a
ella (también tras cerrar Pyzed Design), el agente sigue con su propia memoria de la conversación si puede (ACP
`session/resume` o `session/load`); si no, la sesión nueva recibe como contexto lo dicho hasta entonces.

Con **Dejar que los agentes externos controlen el editor** activado (por defecto), el agente recibe por MCP las
herramientas del editor: lee y cambia el formulario abierto y su código, crea formularios y componentes,
ejecuta cualquier comando del editor, prueba el formulario en el lienzo, ejecuta la app con `run_app`, lleva un plan
y conoce los componentes y la documentación de Pyzed. Lo que sabe Pyzed (cómo funciona el editor, los tipos del
panel Insertar, los temas, los componentes y las buenas prácticas de Pyzed) va en las instrucciones del agente
cuando las admite (ACP `systemPrompt`), y con el servidor MCP si no; las [skills](#skills) activadas y tus
[reglas](#opciones-del-agente) van con ello. Sus cambios se ven en vivo en el editor, y **Conservar** y **Rechazar**
los deshacen o los conservan. Pyzed sirve estas
herramientas en `127.0.0.1`, en una dirección de un solo uso y con un token que solo recibe ese agente (los agentes
que solo arrancan servidores locales reciben un pequeño programa puente). Sus propias herramientas de archivos y de
terminal siguen siendo suyas. El plan que sigue el agente se ve en la tarjeta **Plan**.

### Agentes fuera de Pyzed Design

Un agente que usas en otro sitio (Claude Code o Codex en una terminal, Zed, Cursor, VS Code...) también puede
controlar el diseñador abierto, a través del [servidor MCP de Pyzed](/pyzed/es/ai/mcp/#controlar-el-diseñador-abierto).
Con **Dejar que agentes de fuera de Pyzed controlen el editor** activado (por defecto), Pyzed Design sirve sus
herramientas en `127.0.0.1` con un token de un solo uso y escribe dónde en un archivo de su carpeta de ajustes que
solo tu usuario puede leer. Las herramientas `designer_status` y `designer` del servidor MCP lo encuentran y usan las
mismas herramientas que los agentes del panel: lo que cambian se ve en vivo, y **Conservar** y **Rechazar** funcionan
igual. Escribir archivos y ejecutar código preguntan aquí antes, en el panel del agente; sus pasos están en
**Logs**. Apaga el interruptor y ningún agente de fuera llega al editor.

### El MCP de Pyzed en tus agentes

Al arrancar, Pyzed Design busca los agentes de IA instalados en este equipo (Claude Code, Claude Desktop, Cursor,
Windsurf, Gemini CLI, Codex, VS Code y Zed) y añade el [servidor MCP de Pyzed](/pyzed/es/guides/mcp/) a los que
todavía no lo tienen, así conocen los componentes, la documentación y las comprobaciones de Pyzed allí donde los
uses. Luego un mensaje te pide reiniciarlos: un agente lee sus servidores MCP al arrancar. **Reiniciar agentes**
reinicia los agentes externos que corren en Pyzed; los demás, ciérralos y ábrelos.

**Ajustes → El MCP de Pyzed en tus agentes** lista cada agente con **Añadir** o **Quitar**. Pyzed añade el servidor
una sola vez a cada agente: si lo quitas, Pyzed no lo vuelve a poner. Solo cambia la entrada `pyzed` de los ajustes
de cada agente, se guarda una copia del archivo al lado (`.pyzed-backup`) y se conservan los comentarios de los archivos
de ajustes (los de Zed y VS Code los tienen). Apaga **Añadirlo a los agentes nuevos al iniciar** para que no lo haga. Los
agentes arrancan el servidor con [uv](https://docs.astral.sh/uv/) (`uvx --from "pyzed-ui[mcp]" pyzed mcp`; Pyzed
Design trae su propio `uv`).

### Ver trabajar al agente

Con **Seguir al agente** activado (la mira abajo en el editor de mensajes, activada por defecto), los archivos que escribe el
agente se abren mientras trabaja: los formularios y componentes en su pestaña, el código y otros archivos de texto
en el editor de código y, con un agente externo, el archivo que está editando. El cuadro de mensaje conserva el
teclado, así que puedes seguir escribiendo.

Todo lo que cambia el agente se ve mientras trabaja, tanto si usa las herramientas del editor como si escribe
los archivos él mismo (con sus propias herramientas, un script o `uv`), y también con un agente fuera de Pyzed
Design:

- **El formulario o componente abierto** cambia en el lienzo al instante cuando el agente usa las herramientas
  del editor. Cuando su archivo cambia en el disco, la pestaña lo vuelve a abrir en medio segundo y conserva la
  selección.
- **El código del formulario y el editor de código** muestran el texto nuevo de un archivo que cambió en el
  disco.
- **La pestaña Proyecto** muestra los archivos que el agente crea, mueve o borra, con sus colores de git.

Una pestaña con cambios tuyos sin guardar los conserva, y un aviso dice que su archivo cambió en el disco:
guarda para quedarte con los tuyos, o cierra la pestaña sin guardar para ver la versión nueva. Guardar en Pyzed
Design nunca vuelve a abrir una pestaña, así que deshacer sigue funcionando.

Cuando el agente termina, se detiene por un error, pide tu confirmación o espera un inicio de sesión mientras Pyzed
Design está en segundo plano, te avisa una notificación del escritorio. Desactívala con **Avisar cuando el agente
termine** en los ajustes.

### Tu suscripción de Claude

**Claude Code** (lo primero en un panel vacío y en el selector de agentes) usa tu plan Claude Pro o Max a través
de Claude Code, el agente de Anthropic:

1. Necesita [Node.js](https://nodejs.org/en/download) 22 o posterior; si no está, Pyzed abre la página de descarga.
   Pyzed encuentra Node también si se instaló con nvm, volta, fnm o en `~/.local/bin`, aunque Pyzed Design se haya
   abierto desde el menú del escritorio. Si una respuesta falla porque falta Node.js, **Instalar Node.js** abre la
   página de descarga.
2. Añade Claude Code como agente externo, lo elige y le deja controlar el editor.
3. Si Claude Code todavía no inició sesión, se abre en una terminal: elige iniciar sesión con tu cuenta de Claude y
   termina en el navegador. Pyzed detecta el inicio de sesión, vuelve al frente y queda listo.

Claude Code guarda su propio inicio de sesión; Pyzed nunca lo ve. El uso cuenta para tu plan. Si una respuesta
falla porque Claude Code cerró la sesión, **Iniciar sesión en Claude** vuelve a abrir la terminal.

### Skills

Una skill es una carpeta con un archivo `SKILL.md` (un `name` y una `description` en su cabecera, y después
instrucciones) y los archivos que necesite, el mismo formato que usan Claude Code y otros agentes. El agente ve el
nombre y la descripción de cada skill y lee el resto cuando una tarea lo necesita.

Pyzed busca skills en el proyecto (`.claude/skills/` y `.agents/skills/`), en tu carpeta personal
(`~/.claude/skills/` y `~/.agents/skills/`) y en su propia carpeta de ajustes. **Skills** las lista con un
interruptor para desactivar cada una. Pega la dirección de un repositorio Git y pulsa **Instalar**, o **Desde una
carpeta…**, para añadir skills; las instaladas desde Git ofrecen **Actualizar**. **Mostrar en la carpeta** abre la
carpeta de la skill.

Las skills activadas van al agente con las herramientas del editor (`read_skill` y `read_skill_file`); Claude Code
además lee las suyas.

### Dónde se guardan las claves

Los secretos de los agentes (una clave que un agente lee de una variable) y los de los servidores MCP van al
**llavero del sistema operativo**: Llavero en macOS, Administrador de credenciales en
Windows, Secret Service (GNOME Keyring, KWallet) en Linux, bajo el servicio `pyzed`. Nunca se escriben en los
archivos de ajustes de Pyzed, en las conversaciones ni en el proyecto. Si no hay llavero, un secreto que escribas se
conserva en memoria hasta que cierres el diseñador, y los ajustes lo indican; en ese caso usa una variable de
entorno.

Las variables de entorno, las apps abiertas desde el Finder o el menú Inicio, los secretos de MCP y las buenas
prácticas están en [Claves de API y credenciales](/pyzed/es/ai/api-keys/).

El resto también se queda en tu equipo: los ajustes en `agents.json` y las conversaciones en `agents/threads/`,
ambos en la [carpeta de ajustes de Pyzed](/pyzed/es/editor/settings/#dónde-se-guardan). Pyzed no envía nada a ningún
sitio: cada agente habla con su propio servicio con tu cuenta.

### Opciones del agente

| Ajuste | Qué hace |
| --- | --- |
| **Agente por defecto** | El agente con el que empiezan las conversaciones nuevas. Sus propias opciones (modo, modelo, esfuerzo) están en el cuadro de mensaje. |
| **Preguntar antes de escribir archivos** | Crear formularios y componentes y guardar archivos esperan tu permiso. Activado por defecto. |
| **Mostrar el razonamiento** | Muestra el razonamiento del agente en la conversación. |
| **Seguir al agente** | Abre los archivos que escribe el agente mientras trabaja. |
| **Avisar cuando el agente termine** | Una notificación del escritorio mientras la ventana está en segundo plano. |
| **Reglas** | Instrucciones añadidas a cada conversación: "Responde en español", "Nombra los botones con el sufijo `_button`"… |
| **Reglas del proyecto** | El archivo de reglas propio del proyecto, como en Zed: el primero de `.rules`, `.cursorrules`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md`, `AGENT.md`, `AGENTS.md`, `CLAUDE.md` o `GEMINI.md` en su raíz. **Abrir** lo edita y **Crear AGENTS.md** empieza uno. Los agentes lo leen por su cuenta (Codex `AGENTS.md`, Claude Code `CLAUDE.md`, Gemini CLI `GEMINI.md`). |

## Cómo obtener buenos resultados

- **Empieza por la pantalla, no por los widgets.** *"Un formulario de cliente: nombre, email, un desplegable de país y
  Guardar / Cancelar; Guardar valida el email y muestra un aviso"* le da al agente el objetivo y las reglas a la vez.
- **Selecciona y luego pide.** Selecciona un grupo de controles y di *"ponlos en una fila con 8 px de separación"*.
- **Usa @ para ser preciso.** `@email_input` más *"acepta solo direcciones de empresa"* no deja dudas sobre el control.
- **Enséñale una imagen.** Adjunta un boceto o una captura del error, o pide `/look` para que revise el formulario.
- **Deja que se compruebe solo.** Termina las peticiones con *"y luego ejecuta /fix"*, o pídele que valide antes de
  responder.
- **Guarda las reglas en los ajustes.** Las *Reglas* se añaden a cada conversación: *"Responde en español"*, *"Usa el
  tema Gruvbox Dark"*.
- **Revisa y luego conserva.** Tras una ejecución, **Cambios del agente** ofrece **Conservar** o **Rechazar** para toda
  la ejecución.

Hay más prompts que funcionan bien en la [guía de prompts](/pyzed/es/ai/prompting/).

## Historial

**Historial de hilos** en el menú **⋯** (o `/history`) lista tus conversaciones agrupadas por fecha (hoy, ayer, esta semana…), con un
buscador y el agente de cada una. Pulsa una para continuarla (el agente recuerda toda la conversación) o bórrala.
Se guardan las últimas 200.

## Trabajar sobre el proyecto activo

Los agentes trabajan sobre el proyecto que tienes abierto: su carpeta es donde leen y escriben archivos, donde
arrancan los agentes externos y los servidores MCP, y donde se buscan las skills y las reglas del proyecto. Cada
mensaje les dice además dónde vive el proyecto (este equipo, o una distribución de WSL como Ubuntu, donde los
comandos corren en Linux), su rama de Git y los otros proyectos de la ventana, así que un proyecto en WSL se trata
como Linux desde el principio.

Cada proyecto tiene sus propios hilos, como en Zed: al cambiar a otro proyecto (el selector de proyectos de la barra
de título) se abre un hilo nuevo allí y el historial muestra los hilos de ese proyecto. El hilo en el que estabas
queda en el historial de su propio proyecto. Una ejecución que sigue en marcha termina en el proyecto donde empezó.

## Usar agentes en tu propia app

Los agentes no están atados al diseñador: `pyzed.agents` da a cualquier app agentes ACP, el llavero y un bucle de
agente con los principales proveedores de modelos. Consulta [Agentes de IA en tu app](/pyzed/es/guides/agents/).
