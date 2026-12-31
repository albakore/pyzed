---
title: El agente de Pyzed Design
description: "Los agentes de IA de Pyzed Design de un vistazo: Claude Code, Codex, Gemini CLI o cualquier agente ACP crea formularios, componentes y apps completas con tu propia cuenta, ve imágenes y usa servidores MCP."
sidebar:
  order: 2
  label: Agente en Pyzed Design
---

Pyzed Design, el diseñador visual, tiene un agente de IA en su panel derecho: Claude Code, Codex, Gemini CLI, GitHub
Copilot o cualquier agente del [Agent Client Protocol](https://agentclientprotocol.com), con tu propia cuenta y tu
plan. Describes una pantalla con palabras y el agente coloca los controles, conecta los eventos, escribe los handlers en Python, crea formularios, componentes o
un proyecto entero, mira el resultado y comprueba su propio código. Cada cambio en el formulario abierto es un paso
normal de deshacer, y **Rechazar** devuelve todo lo que tocó una ejecución.

![El agente añadió un interruptor y conectó su evento](../../../../../screenshots/designer-agent.png)

Esta página es un resumen. El manual completo, con cada botón, comando y ajuste, está en
[Pyzed Design → Agentes de IA](/pyzed/es/editor/ai-agents/).

## De un vistazo

| Función | Qué hace | Detalles |
| --- | --- | --- |
| **Compositor** | Un cuadro de mensaje: <kbd>@</kbd> adjunta la selección, el formulario, su código, un control o un archivo; <kbd>/</kbd> ejecuta comandos como `/app`, `/fix`, `/tidy` y `/look`. | [El panel](/pyzed/es/editor/ai-agents/#el-panel) |
| **Cualquier agente ACP** | Claude Code, Codex, Gemini CLI y GitHub Copilot con un clic, o cualquier agente del registro ACP. Cada uno entra con tu cuenta (Claude Pro o Max, ChatGPT, Google, GitHub); sus propias opciones (modo, modelo, esfuerzo) están en el cuadro de mensaje. | [Agentes externos](/pyzed/es/editor/ai-agents/#agentes-externos) |
| **Permisos** | **Preguntar antes de escribir** (por defecto), **Omitir permisos**, **Solo lectura** y **Solo conversación**. Los cambios en el formulario abierto nunca preguntan, porque se pueden deshacer. | [Permisos](/pyzed/es/editor/ai-agents/#el-panel) |
| **Imágenes** | Adjunta o pega imágenes, o una captura del formulario; el agente también mira el formulario por su cuenta con `screenshot_form`. | [Imágenes](/pyzed/es/editor/ai-agents/#imágenes) |
| **Apps completas** | `/app` crea un proyecto, añade paquetes, escribe formularios y componentes, los mira y ejecuta las comprobaciones. | [Crear una aplicación](/pyzed/es/editor/ai-agents/#crear-una-aplicación) |
| **Servidores MCP** | Dale al agente cualquier servidor del Model Context Protocol (comando local o URL); sus secretos van al llavero. | [Servidores MCP](/pyzed/es/editor/ai-agents/#servidores-mcp) |
| **Todo el editor** | El agente recibe por MCP las herramientas del editor y el conocimiento de Pyzed en sus instrucciones; los agentes de fuera de Pyzed Design llegan al editor abierto por el servidor MCP de Pyzed. | [Agentes externos](/pyzed/es/editor/ai-agents/#agentes-externos) |
| **Asistente en línea** | <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>I</kbd> en el editor de código reescribe un handler o el archivo en su sitio. | [Asistente en línea](/pyzed/es/editor/ai-agents/#asistente-en-línea) |
| **Credenciales** | Sin claves de API: cada agente entra con tu cuenta. Los secretos de agentes y servidores MCP viven en el llavero del sistema, nunca en los ajustes ni en el proyecto. | [Claves de API y credenciales](/pyzed/es/ai/api-keys/) |

![Añadir contexto con @](../../../../../screenshots/designer-agent-mention.png)

## Una primera sesión

1. Abre el panel: la pestaña **Agente** del dock derecho, o <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>A</kbd>.
2. Elige un agente: **Claude Code**, **Codex**, **Gemini CLI** o **GitHub Copilot** (necesitan
   [Node.js](https://nodejs.org) 22 o posterior), o cualquier otro agente ACP. La primera vez te pide entrar con tu
   cuenta.
3. Pide una pantalla: *"Un formulario de cliente: nombre, email, un desplegable de país y Guardar / Cancelar; Guardar
   valida el email y muestra un aviso"*. Luego afínala: selecciona controles y pide, adjunta un boceto o ejecuta
   `/look` y `/fix`.
4. Revisa la ejecución con **Conservar** o **Rechazar** y pulsa <kbd>F5</kbd> para ejecutar el formulario.

Hay consejos para buenos prompts en
[Cómo obtener buenos resultados](/pyzed/es/editor/ai-agents/#cómo-obtener-buenos-resultados) y en la
[guía de prompts](/pyzed/es/ai/prompting/).

## El mismo agente en tu propia app

El panel funciona sobre `pyzed.agents`, que cualquier app de Pyzed puede usar: agentes ACP, un bucle de agente con
los principales proveedores de modelos, el llavero, imágenes, servidores MCP, herramientas escritas como funciones de
Python y eventos en streaming.
Consulta [Crear apps con IA](/pyzed/es/ai/ai-apps/) y [Agentes de IA en tu app](/pyzed/es/guides/agents/).
