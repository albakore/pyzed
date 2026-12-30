//! The widget tree that Python builds on every `view()` call.
//!
//! Python never touches iced directly: it builds a tree of lightweight, immutable
//! `Widget` nodes, and `render.rs` turns that tree into real iced elements.

use std::sync::Arc;

use iced::alignment::{Horizontal, Vertical};
use iced::{Color, Font, Length, Padding};
use pyo3::IntoPyObjectExt;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::{PyDict, PyList, PyString, PyTuple};

use crate::extra;
use crate::style::{self, Any, BoxStyle};

/// A Python value used as a message (or a callable producing one).
#[derive(Clone)]
pub struct PyMsg(pub Arc<Py<PyAny>>);

impl PyMsg {
    pub fn new(obj: &Bound<'_, PyAny>) -> Self {
        Self(Arc::new(obj.clone().unbind()))
    }

    pub fn maybe(obj: &Any<'_>) -> Option<Self> {
        obj.as_ref().filter(|o| !o.is_none()).map(Self::new)
    }
}

impl std::fmt::Debug for PyMsg {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("PyMsg")
    }
}

#[derive(Debug, Clone, Default)]
pub struct Layout {
    pub width: Option<Length>,
    pub height: Option<Length>,
    pub padding: Option<Padding>,
    pub max_width: Option<f32>,
    pub max_height: Option<f32>,
}

impl Layout {
    fn new(width: &Any<'_>, height: &Any<'_>, padding: &Any<'_>) -> PyResult<Self> {
        Ok(Self {
            width: style::opt_length(width)?,
            height: style::opt_length(height)?,
            padding: style::opt_padding(padding)?,
            max_width: None,
            max_height: None,
        })
    }
}

#[derive(Debug, Clone)]
pub struct TextProps {
    pub content: String,
    pub size: Option<f32>,
    pub color: Option<Color>,
    pub font: Option<Font>,
    pub line_height: Option<f32>,
    pub align_x: Option<Horizontal>,
    pub align_y: Option<Vertical>,
    pub width: Option<Length>,
    pub height: Option<Length>,
    pub wrap: bool,
    /// One line that ends in "…" when it does not fit.
    pub ellipsis: bool,
    /// The selection group (`""`: one of its own) when the mouse can select the text.
    pub selectable: Option<String>,
    pub selection_color: Option<Color>,
}

impl TextProps {
    /// The same text with other words.
    pub fn with(&self, content: String) -> Self {
        Self {
            content,
            ..self.clone()
        }
    }
}

#[derive(Debug, Clone, Default)]
pub struct ButtonStyle {
    pub base: BoxStyle,
    pub hover_background: Option<Color>,
    pub hover_text_color: Option<Color>,
    pub hover_border_color: Option<Color>,
    pub pressed_background: Option<Color>,
    pub disabled_text_color: Option<Color>,
}

#[derive(Debug, Clone, Default)]
pub struct InputStyle {
    pub background: Option<Color>,
    pub border_color: Option<Color>,
    pub hover_border_color: Option<Color>,
    pub focus_border_color: Option<Color>,
    pub border_width: Option<f32>,
    pub radius: Option<iced::border::Radius>,
    pub text_color: Option<Color>,
    pub placeholder_color: Option<Color>,
    pub selection_color: Option<Color>,
    pub icon_color: Option<Color>,
}

#[derive(Debug, Clone, Default)]
pub struct ScrollStyle {
    pub rail: Option<Color>,
    pub scroller: Option<Color>,
    pub scroller_hover: Option<Color>,
    pub width: f32,
    pub scroller_width: f32,
    pub margin: f32,
}

#[derive(Debug, Clone, Default)]
pub struct ToggleStyle {
    pub accent: Option<Color>,
    pub background: Option<Color>,
    pub border_color: Option<Color>,
    pub foreground: Option<Color>,
    pub text_color: Option<Color>,
}

#[derive(Debug, Clone)]
pub struct EditorProps {
    pub id: Arc<str>,
    pub text: String,
    pub language: String,
    pub size: f32,
    pub line_height: f32,
    pub font: Font,
    pub layout: Layout,
    pub syntax: Vec<(String, Color, bool, bool)>,
    pub background: Option<Color>,
    pub text_color: Option<Color>,
    pub selection_color: Option<Color>,
    pub placeholder: Option<String>,
    pub placeholder_color: Option<Color>,
    pub gutter: bool,
    pub gutter_color: Option<Color>,
    pub gutter_active_color: Option<Color>,
    pub gutter_width: Option<f32>,
    pub markers: Vec<(usize, Color)>,
    pub wrap: bool,
    pub active_line: Option<Color>,
    pub scrollbar_color: Option<Color>,
    pub on_change: Option<PyMsg>,
    pub on_cursor: Option<PyMsg>,
    /// End-of-line virtual text (1-based line, text, color): diagnostics, code lens.
    pub annotations: Vec<(usize, String, Option<Color>)>,
    /// Draw spaces as `·` and tabs as `→` in this color.
    pub whitespace: Option<Color>,
    /// Tab inserts spaces up to the next multiple of `tab_size`; Enter keeps the indentation.
    pub tab_size: Option<usize>,
    /// With `tab_size`: Tab and Enter indent with tab characters.
    pub hard_tabs: bool,
    /// With `tab_size`: Backspace in leading spaces removes a whole level.
    pub backspace_unindent: bool,
    /// The pace of Backspace and Delete held down (`None`: the system's key repeat).
    pub key_repeat: Option<crate::editor::KeyRepeat>,
    /// Keys the editor ignores (handled by the app's `on_key` instead), e.g. `"up"`, `"enter"`.
    pub capture_keys: Vec<String>,
    pub on_scroll: Option<PyMsg>,
    /// Typing a bracket or quote also inserts its closing pair.
    pub auto_close: bool,
    /// Fold chevrons in the gutter and Ctrl+Shift+[ / ] to fold and unfold.
    pub folding: bool,
    pub minimap: Option<MinimapProps>,
    pub cursor: CursorProps,
    /// `on_zoom(step)` with +1, -1 or 0 (reset) for Ctrl+= / Ctrl+- / Ctrl+0 and Ctrl+wheel.
    pub on_zoom: Option<PyMsg>,
    /// `on_action(name)` after a named editor action runs (undo, select_next, move_line_up...).
    pub on_action: Option<PyMsg>,
    /// `on_paste()` after Ctrl/Cmd+V (or Shift+Insert) pastes the clipboard's text, if it holds any.
    pub on_paste: Option<PyMsg>,
    /// Ranges painted behind the text (search results): 1-based `(line, column, end_line,
    /// end_column)` with exclusive ends.
    pub highlights: Vec<crate::editor::TextRange>,
    pub highlight_color: Option<Color>,
    /// Outline the bracket matching the one next to the cursor.
    pub match_brackets: bool,
    /// Highlight the other occurrences of the selected text.
    pub selection_highlight: bool,
    /// The user's key bindings, checked before the default keys.
    pub keymap: Vec<crate::editor::keymap::KeyBinding>,
    /// Show the scrollbars.
    pub scrollbar: bool,
    /// The text can be selected and copied but not changed.
    pub readonly: bool,
    /// `on_hover(info)` when the mouse rests on a word (`None` when it leaves it).
    pub on_hover: Option<PyMsg>,
    /// How long the mouse rests on a word before `on_hover`.
    pub hover_delay: std::time::Duration,
    /// Most block headers pinned to the top while scrolling (0: no sticky scroll).
    pub sticky_scroll: usize,
    /// Indent guide colors by depth, taking turns (empty: no guides), and those of the guide
    /// of the block around the cursor.
    pub indent_guides: Vec<Color>,
    pub indent_guides_active: Vec<Color>,
    /// Problems in the text, underlined with a wavy line and marked on the minimap: 1-based
    /// `(line, column, end_line, end_column)` with exclusive ends, and their color. The last
    /// ones are drawn on top (the most severe go last).
    pub diagnostics: Vec<(crate::editor::TextRange, Color)>,
    /// Underline the diagnostics in the text (they are marked on the minimap either way).
    pub diagnostic_underlines: bool,
    /// Keys that keep the hover shown (the ones that expand it).
    pub hover_keys: Vec<crate::editor::keymap::Keystroke>,
    /// Vim's modal editing: Normal, Insert and Visual modes.
    pub vim: bool,
}

#[derive(Debug, Clone, Copy)]
pub struct MinimapProps {
    pub width: f32,
    pub thumb: Option<Color>,
}

#[derive(Debug, Clone, Copy)]
pub struct CursorProps {
    pub shape: crate::editor_widgets::CaretShape,
    pub width: f32,
    pub blink: bool,
    pub color: Option<Color>,
}

pub enum Kind {
    Text(TextProps),
    Column {
        children: Vec<Py<Widget>>,
        spacing: f32,
        layout: Layout,
        align: Option<Horizontal>,
        clip: bool,
    },
    Row {
        children: Vec<Py<Widget>>,
        spacing: f32,
        layout: Layout,
        align: Option<Vertical>,
        clip: bool,
        wrap: Option<f32>,
    },
    Container {
        child: Py<Widget>,
        layout: Layout,
        align_x: Option<Horizontal>,
        align_y: Option<Vertical>,
        style: BoxStyle,
        clip: bool,
    },
    Button {
        child: Py<Widget>,
        on_press: Option<PyMsg>,
        layout: Layout,
        style: Option<ButtonStyle>,
        clip: bool,
        /// `None`: the keyboard can't focus it.
        focus: Option<Box<ButtonFocus>>,
    },
    TextInput {
        value: String,
        placeholder: String,
        on_input: Option<PyMsg>,
        on_submit: Option<PyMsg>,
        id: Option<String>,
        size: Option<f32>,
        font: Option<Font>,
        layout: Layout,
        secure: bool,
        icon: Option<(char, f32)>,
        align_x: Option<Horizontal>,
        style: InputStyle,
        /// Keeps the typed text on the screen while the field has the focus.
        draft: bool,
    },
    Scrollable {
        child: Py<Widget>,
        direction: String,
        layout: Layout,
        id: Option<String>,
        anchor_bottom: bool,
        style: ScrollStyle,
        on_scroll: Option<PyMsg>,
        flip_wheel: bool,
    },
    Space {
        width: Length,
        height: Length,
    },
    Rule {
        horizontal: bool,
        thickness: f32,
        color: Option<Color>,
    },
    MouseArea {
        child: Py<Widget>,
        on_press: Option<PyMsg>,
        on_release: Option<PyMsg>,
        on_right_press: Option<PyMsg>,
        on_double_click: Option<PyMsg>,
        on_enter: Option<PyMsg>,
        on_exit: Option<PyMsg>,
        on_move: Option<PyMsg>,
        on_scroll: Option<PyMsg>,
        on_middle_press: Option<PyMsg>,
        on_middle_release: Option<PyMsg>,
        cursor: Option<iced::mouse::Interaction>,
    },
    Stack {
        children: Vec<Py<Widget>>,
        layout: Layout,
    },
    Opaque {
        child: Py<Widget>,
    },
    /// `pz.direction(content, "rtl")`: the content laid out right to left (or back to left to
    /// right inside a right-to-left part).
    Direction {
        child: Py<Widget>,
        rtl: bool,
    },
    TextEdit {
        child: Py<Widget>,
        props: Arc<crate::text_edit::Props>,
    },
    TextPick {
        child: Py<Widget>,
        id: String,
        at: iced::Point,
        on_pick: Option<PyMsg>,
    },
    Scrub {
        child: Py<Widget>,
        on_scrub: Option<PyMsg>,
        on_start: Option<PyMsg>,
        on_end: Option<PyMsg>,
    },
    Board {
        child: Py<Widget>,
        floating: Option<Py<Widget>>,
        props: crate::board::BoardProps,
    },
    Hover {
        base: Py<Widget>,
        top: Py<Widget>,
    },
    /// Content drawn over everything else next to `child` (`popup(...)`, see `popup.rs`).
    Popup {
        child: Py<Widget>,
        content: Option<Py<Widget>>,
        on_dismiss: Option<PyMsg>,
        side: crate::popup::Side,
        align: crate::popup::Align,
        gap: f32,
        at: Option<(f32, f32)>,
        modal: bool,
        keys: Vec<(String, PyMsg)>,
    },
    Tooltip {
        child: Py<Widget>,
        tip: Py<Widget>,
        position: String,
        gap: f32,
        style: BoxStyle,
        delay: f32,
    },
    Checkbox {
        checked: bool,
        label: Option<String>,
        on_toggle: Option<PyMsg>,
        size: Option<f32>,
        text_size: Option<f32>,
        style: ToggleStyle,
    },
    Toggler {
        checked: bool,
        label: Option<String>,
        on_toggle: Option<PyMsg>,
        size: Option<f32>,
        text_size: Option<f32>,
        style: ToggleStyle,
    },
    Slider {
        min: f32,
        max: f32,
        value: f32,
        step: f32,
        on_change: Option<PyMsg>,
        on_release: Option<PyMsg>,
        width: Option<Length>,
        height: Option<Length>,
        vertical: bool,
        style: ToggleStyle,
    },
    ProgressBar {
        min: f32,
        max: f32,
        /// `None`: how far it is is not known.
        value: Option<f32>,
        width: Option<Length>,
        height: Option<Length>,
        style: ToggleStyle,
        radius: f32,
    },
    Editor(Box<EditorProps>),
    Svg {
        source: SvgSource,
        width: Option<Length>,
        height: Option<Length>,
        color: Option<Color>,
        fit: Option<iced::ContentFit>,
        opacity: f32,
        rotation: f32,
    },
    Image(Box<extra::ImageProps>),
    Canvas(Arc<extra::CanvasProps>),
    RichText(Box<extra::RichProps>),
    Markdown(Box<extra::MarkdownProps>),
    QrCode(Box<extra::QrProps>),
    /// A spreadsheet grid (`pz.sheet`).
    Sheet(Arc<crate::sheet::view::SheetProps>),
    Shader(Box<crate::shader::ShaderProps>),
    PickList(Box<extra::PickListProps>),
    Radio(Box<extra::RadioProps>),
    Split(Box<extra::SplitProps>),
    Pin {
        child: Py<Widget>,
        x: f32,
        y: f32,
        width: Length,
        height: Length,
    },
    Grid {
        children: Vec<Py<Widget>>,
        columns: Option<usize>,
        max_width: Option<f32>,
        spacing: f32,
        height: Option<Length>,
        aspect_ratio: Option<f32>,
        width: Option<f32>,
    },
    Responsive(PyMsg),
    /// A column that builds only its visible rows (`virtual_column(...)`).
    Virtual {
        count: usize,
        item: PyMsg,
        item_height: f32,
        spacing: f32,
        overscan: usize,
        width: Option<Length>,
        /// The row to scroll into view when it changes.
        reveal: Option<usize>,
    },
    /// A grid with sized column and row tracks (`grid(columns=[...])`).
    TrackGrid(Box<crate::layout::TrackGridProps>),
    /// A child placed in a track grid cell (`cell(...)`).
    Cell {
        child: Py<Widget>,
        placement: crate::layout::Placement,
    },
    Resizable(Box<crate::layout::ResizableProps>),
    /// Borders that resize a window without system decorations (`window_edges(...)`).
    WindowEdges {
        child: Py<Widget>,
        border: f32,
    },
    /// Common events attached with `.on(...)` (see `events.rs`).
    Events {
        child: Py<Widget>,
        handlers: crate::events::Handlers,
        cursor: Option<iced::mouse::Interaction>,
    },
    Styled(Box<crate::styled::StyleProps>),
    /// Animations, transitions and transform/opacity effects (`.animate`, `.transition`).
    Animated {
        child: Py<Widget>,
        spec: Arc<crate::animation::Spec>,
    },
    /// Content that animates out while its replacement animates in (`presence(...)`).
    Presence(Box<crate::animation::PresenceProps>),
    /// A control that takes the keyboard focus and some keys (`focusable(...)`).
    Focus {
        child: Py<Widget>,
        props: Box<crate::focus::FocusProps>,
    },
    /// Buttons the arrow keys move in (`focus_group(...)`).
    FocusGroup {
        child: Py<Widget>,
        horizontal: bool,
        /// The one Tab enters at.
        current: Option<usize>,
    },
    /// Something that wants to be seen, or focused, when it appears (`scroll_into_view(...)`,
    /// `autofocus(...)`).
    Seeker {
        child: Py<Widget>,
        when: bool,
        focus: bool,
    },
    /// Something over its base, such as a dialog (`layer(...)`).
    Layer {
        base: Py<Widget>,
        content: Option<Py<Widget>>,
        props: Box<crate::layer::LayerProps>,
    },
    /// Something the pointer can pick up (`pz.draggable`, see `dnd.rs`).
    Draggable {
        child: Py<Widget>,
        preview: Option<Py<Widget>>,
        props: Arc<crate::dnd::DragProps>,
    },
    /// The part of a draggable that starts the drag (`pz.drag_handle`).
    DragHandle {
        child: Py<Widget>,
        cursor: Option<iced::mouse::Interaction>,
    },
    /// A place that takes dropped items (`pz.droppable`).
    Droppable {
        child: Py<Widget>,
        props: Arc<crate::dnd::DropProps>,
    },
    /// A list whose items reorder by dragging (`pz.sortable`).
    Sortable(Arc<crate::dnd::SortProps>),
}

/// How a button takes the keyboard focus.
pub struct ButtonFocus {
    pub id: Option<String>,
    pub ring: crate::focus::Ring,
}

pub enum SvgSource {
    Path(String),
    Bytes(Vec<u8>),
}

/// An immutable node of the UI tree. Create them with the functions in `pyzed`.
#[pyclass(module = "pyzed._core", frozen)]
pub struct Widget {
    pub kind: Kind,
}

#[pymethods]
impl Widget {
    fn __repr__(&self) -> String {
        let name = match &self.kind {
            Kind::Text(t) => return format!("<Widget text {:?}>", t.content),
            Kind::Column { children, .. } => {
                return format!("<Widget column [{}]>", children.len());
            }
            Kind::Row { children, .. } => return format!("<Widget row [{}]>", children.len()),
            Kind::Container { .. } => "container",
            Kind::Button { .. } => "button",
            Kind::TextInput { .. } => "text_input",
            Kind::Scrollable { .. } => "scrollable",
            Kind::Space { .. } => "space",
            Kind::Rule { .. } => "rule",
            Kind::MouseArea { .. } => "mouse_area",
            Kind::Stack { .. } => "stack",
            Kind::Opaque { .. } => "opaque",
            Kind::Direction { rtl: true, .. } => "direction rtl",
            Kind::Direction { rtl: false, .. } => "direction ltr",
            Kind::TextEdit { .. } => "text_edit",
            Kind::TextPick { .. } => "text_pick",
            Kind::Scrub { .. } => "scrub",
            Kind::Board { .. } => "board",
            Kind::Hover { .. } => "hover",
            Kind::Tooltip { .. } => "tooltip",
            Kind::Popup { .. } => "popup",
            Kind::Checkbox { .. } => "checkbox",
            Kind::Toggler { .. } => "toggler",
            Kind::Slider { .. } => "slider",
            Kind::ProgressBar { .. } => "progress_bar",
            Kind::Editor(_) => "code_editor",
            Kind::Svg { .. } => "svg",
            Kind::Image(_) => "image",
            Kind::Canvas(_) => "canvas",
            Kind::RichText(_) => "rich_text",
            Kind::Markdown(_) => "markdown",
            Kind::QrCode(_) => "qr_code",
            Kind::Sheet(_) => "sheet",
            Kind::Shader(_) => "shader",
            Kind::PickList(_) => "pick_list",
            Kind::Radio(_) => "radio",
            Kind::Split(_) => "split",
            Kind::Pin { .. } => "pin",
            Kind::Grid { .. } => "grid",
            Kind::Responsive(_) => "responsive",
            Kind::Virtual { count, .. } => return format!("<Widget virtual_column [{count}]>"),
            Kind::TrackGrid(props) => return format!("<Widget grid [{}]>", props.children.len()),
            Kind::Cell { child, .. } => {
                let inner = Python::attach(|py| child.bind(py).get().__repr__());
                return format!("<Widget cell {inner}>");
            }
            Kind::Resizable(_) => "resizable",
            Kind::WindowEdges { .. } => "window_edges",
            Kind::Focus { .. } => "focusable",
            Kind::FocusGroup { .. } => "focus_group",
            Kind::Seeker { focus: true, .. } => "autofocus",
            Kind::Seeker { .. } => "scroll_into_view",
            Kind::Layer { .. } => "layer",
            Kind::Draggable { child, props, .. } => {
                let inner = Python::attach(|py| child.bind(py).get().__repr__());
                return format!("<Widget draggable {:?} {inner}>", &*props.id);
            }
            Kind::DragHandle { .. } => "drag_handle",
            Kind::Droppable { props, .. } => return format!("<Widget droppable {:?}>", &*props.id),
            Kind::Sortable(props) => {
                return format!(
                    "<Widget sortable {:?} [{}]>",
                    &*props.target.id,
                    props.children.len()
                );
            }
            Kind::Presence(_) => "presence",
            Kind::Animated { child, spec } => {
                let inner = Python::attach(|py| child.bind(py).get().__repr__());
                let mut parts = Vec::new();
                if !spec.anims.is_empty() {
                    parts.push(format!("{} animation(s)", spec.anims.len()));
                }
                if !spec.transitions.is_empty() {
                    parts.push(format!("{} transition(s)", spec.transitions.len()));
                }
                return format!("{inner}.animate({})", parts.join(", "));
            }
            Kind::Styled(props) => {
                let inner = Python::attach(|py| props.child.bind(py).get().__repr__());
                return format!("{inner}.style()");
            }
            Kind::Events {
                child, handlers, ..
            } => {
                let names: Vec<&str> = handlers.0.iter().map(|(k, _)| k.name()).collect();
                let inner = Python::attach(|py| child.bind(py).get().__repr__());
                return format!("{inner}.on({})", names.join(", "));
            }
        };
        format!("<Widget {name}>")
    }

    /// Styles the widget like CSS and returns the wrapped widget.
    ///
    /// Accepts ``pz.Style`` objects, dicts and names given to ``pz.define_style``, then
    /// properties by keyword (later ones win): ``background``, ``color``, ``font``,
    /// ``weight``, ``italic``, ``size``, ``line_height``, ``border_color``,
    /// ``border_width``, ``radius``, ``shadow``, ``padding``, ``margin``, ``width``,
    /// ``height``, ``max_width``, ``max_height``, ``min_width``, ``min_height``, ``align_x``,
    /// ``align_y``, ``clip`` and the effects (see ``pyzed.style``). ``hover``, ``pressed``
    /// and ``focus`` take the properties to show in that state, and ``transition`` animates
    /// the change (milliseconds or ``{"duration", "easing", "delay"}``).
    /// Text properties apply to every text inside; with ``defaults=True`` they only fill in
    /// what texts don't set themselves (how ``App.style`` works). Calling ``style`` again merges.
    #[pyo3(signature = (*styles, defaults=false, **props))]
    fn style(
        slf: &Bound<'_, Self>,
        styles: &Bound<'_, pyo3::types::PyTuple>,
        defaults: bool,
        props: Option<&Bound<'_, PyDict>>,
    ) -> PyResult<Py<Widget>> {
        crate::styled::apply(slf, styles, defaults, props)
    }

    /// The width or height (``axis``) the widget was given, as ``style()`` takes it
    /// (``"fill"``, ``"fill:2"``, ``"shrink"`` or pixels), or ``None`` if it sets none.
    /// ``pz.box`` reads it to leave sized children as they are.
    fn _length(slf: &Bound<'_, Self>, axis: &str) -> PyResult<Option<Py<PyAny>>> {
        let py = slf.py();
        let width = match axis {
            "width" => true,
            "height" => false,
            _ => return Err(PyValueError::new_err("axis must be 'width' or 'height'")),
        };
        let pick = |w: Option<Length>, h: Option<Length>| if width { w } else { h };
        let length = match &slf.get().kind {
            Kind::Column { layout, .. }
            | Kind::Row { layout, .. }
            | Kind::Container { layout, .. }
            | Kind::Button { layout, .. }
            | Kind::TextInput { layout, .. }
            | Kind::Scrollable { layout, .. }
            | Kind::Stack { layout, .. } => pick(layout.width, layout.height),
            Kind::Space {
                width: w,
                height: h,
            }
            | Kind::Pin {
                width: w,
                height: h,
                ..
            } => pick(Some(*w), Some(*h)),
            Kind::Styled(props) => match pick(props.width, props.height) {
                Some(l) => Some(l),
                None => return Widget::_length(props.child.bind(py), axis),
            },
            Kind::Events { child, .. }
            | Kind::Animated { child, .. }
            | Kind::Focus { child, .. }
            | Kind::FocusGroup { child, .. }
            | Kind::Seeker { child, .. }
            | Kind::Direction { child, .. }
            | Kind::TextEdit { child, .. }
            | Kind::TextPick { child, .. }
            | Kind::Draggable { child, .. }
            | Kind::DragHandle { child, .. }
            | Kind::Droppable { child, .. } => {
                return Widget::_length(child.bind(py), axis);
            }
            Kind::Sortable(props) => pick(Some(props.width), Some(props.height)),
            _ => None,
        };
        length
            .map(|l| match l {
                Length::Fill => "fill".into_py_any(py),
                Length::Shrink => "shrink".into_py_any(py),
                Length::FillPortion(n) => format!("fill:{n}").into_py_any(py),
                Length::Fixed(v) => v.into_py_any(py),
            })
            .transpose()
    }

    /// Lays the widget out in a writing direction, ``"rtl"``, ``"ltr"`` or ``"auto"``, and returns the
    /// wrapped widget: ``pz.column(...).direction("rtl")``. See ``pz.direction``.
    #[pyo3(name = "direction")]
    fn with_direction(slf: &Bound<'_, Self>, direction: &str) -> PyResult<Py<Widget>> {
        let py = slf.py();
        new(
            py,
            Kind::Direction {
                child: slf.clone().unbind(),
                rtl: parse_direction(py, direction)?,
            },
        )
    }

    /// Gives the widget stylesheet classes (and an ``id``) and returns it styled by the
    /// matching rules of ``pz.stylesheet``, like HTML's ``class`` and ``id``.
    ///
    /// ``widget.classes("card", "selected")`` or ``widget.classes("card selected", id="main")``.
    /// Rules apply in CSS order (more specific selectors win, then the later rule), and a
    /// ``style()`` call afterwards goes on top. See ``pyzed.style``.
    #[pyo3(signature = (*names, id=None))]
    fn classes(
        slf: &Bound<'_, Self>,
        names: &Bound<'_, pyo3::types::PyTuple>,
        id: Option<String>,
    ) -> PyResult<Py<Widget>> {
        slf.py()
            .import("pyzed.style")?
            .getattr("_apply_classes")?
            .call1((slf, names.clone(), id))?
            .extract()
            .map_err(Into::into)
    }

    /// Animates the widget and returns the wrapped widget.
    ///
    /// Takes preset names (``"fade_in"``, ``"pulse"``...), ``pz.Animation`` objects and
    /// options: ``on`` (``"mount"``, ``"hover"``, ``"press"``, ``"focus"``, ``"click"`` or
    /// ``"active"``), ``duration`` and ``delay`` (milliseconds), ``easing``, ``repeat``
    /// (a count or ``"infinite"``), ``direction``, ``fill``, ``key`` (a new value restarts
    /// it), ``active`` (plays while true), ``on_start``/``on_end`` and property values
    /// (``opacity``, ``x``, ``y``, ``scale``, ``background``, ``border_color``, ``color``,
    /// ``radius``, ``border_width``, ``glow``, ``glow_color``). Calling it again adds more.
    /// See ``pyzed.animation``.
    #[pyo3(signature = (*animations, **options))]
    fn animate(
        slf: &Bound<'_, Self>,
        animations: &Bound<'_, PyTuple>,
        options: Option<&Bound<'_, PyDict>>,
    ) -> PyResult<Py<Widget>> {
        let py = slf.py();
        let compiled = py
            .import("pyzed.animation")?
            .getattr("_compile")?
            .call1((animations.clone(), options.cloned()))?;
        let anims = crate::animation::parse_anims(&compiled)?;
        wrap_animated(slf, |spec| spec.anims.extend(anims))
    }

    /// Animates property changes, like CSS transitions, and returns the wrapped widget.
    ///
    /// ``widget.transition(opacity=1 if shown else 0, duration=200, easing="ease_out")``:
    /// when a value differs from the last render, the widget moves to it over ``duration``
    /// milliseconds. Properties are the ones ``animate`` takes.
    #[pyo3(signature = (**props))]
    fn transition(
        slf: &Bound<'_, Self>,
        props: Option<&Bound<'_, PyDict>>,
    ) -> PyResult<Py<Widget>> {
        let py = slf.py();
        let compiled = py
            .import("pyzed.animation")?
            .getattr("_compile_transition")?
            .call1((props.cloned(),))?;
        let transitions = crate::animation::parse_transitions(&compiled)?;
        wrap_animated(slf, |spec| {
            spec.transitions
                .retain(|t| !transitions.iter().any(|n| n.same_prop(t)));
            spec.transitions.extend(transitions);
        })
    }

    /// The style properties set with ``style()`` (an empty dict if none), also through
    /// ``on()`` and ``animate()`` called afterwards.
    fn style_props<'py>(slf: &Bound<'py, Self>) -> PyResult<Bound<'py, PyDict>> {
        match &slf.get().kind {
            Kind::Styled(props) => Ok(props.source.bind(slf.py()).copy()?),
            Kind::Events { child, .. } | Kind::Animated { child, .. } => {
                Widget::style_props(child.bind(slf.py()))
            }
            _ => Ok(PyDict::new(slf.py())),
        }
    }

    /// Attaches common event handlers and returns the wrapped widget.
    ///
    /// Events: click, double_click, right_click, middle_click, mouse_down, mouse_up,
    /// mouse_enter, mouse_leave, mouse_move, scroll, drag_start, drag, drag_end, focus,
    /// blur, key_down, key_up and resize (names may also start with ``on_``). Each
    /// handler is a callable (called with a ``pyzed.Event`` if it takes an argument) or
    /// a message for ``update``; ``None`` removes a handler. ``cursor`` sets the mouse
    /// cursor shown over the widget. Calling ``on`` again merges the handlers.
    #[pyo3(signature = (*, cursor=None, **handlers))]
    fn on(
        slf: &Bound<'_, Self>,
        cursor: Option<&str>,
        handlers: Option<&Bound<'_, PyDict>>,
    ) -> PyResult<Py<Widget>> {
        let py = slf.py();
        let (child, mut merged, mut pointer) = match &slf.get().kind {
            Kind::Events {
                child,
                handlers,
                cursor,
            } => (child.clone_ref(py), handlers.clone(), *cursor),
            _ => (
                slf.clone().unbind(),
                crate::events::Handlers::default(),
                None,
            ),
        };
        if let Some(cursor) = cursor {
            pointer = extra::parse_cursor(Some(cursor))?;
        }
        if let Some(handlers) = handlers {
            for (name, handler) in handlers.iter() {
                let name: String = name.extract()?;
                let kind = crate::events::EventKind::parse(&name).ok_or_else(|| {
                    let known: Vec<&str> = crate::events::EventKind::ALL
                        .iter()
                        .map(|k| k.name())
                        .collect();
                    PyValueError::new_err(format!(
                        "unknown event {name:?}; available events: {}",
                        known.join(", ")
                    ))
                })?;
                if handler.is_none() {
                    merged.remove(kind);
                } else {
                    merged.set(kind, PyMsg::new(&handler));
                }
            }
        }
        new(
            py,
            Kind::Events {
                child,
                handlers: merged,
                cursor: pointer,
            },
        )
    }
}

/// `slf` inside an `Animated` node (reusing it when `slf` already is one), with `change`
/// applied to its spec.
fn wrap_animated(
    slf: &Bound<'_, Widget>,
    change: impl FnOnce(&mut crate::animation::Spec),
) -> PyResult<Py<Widget>> {
    let py = slf.py();
    let (child, mut spec) = match &slf.get().kind {
        Kind::Animated { child, spec } => (child.clone_ref(py), (**spec).clone()),
        _ => (slf.clone().unbind(), crate::animation::Spec::default()),
    };
    change(&mut spec);
    new(
        py,
        Kind::Animated {
            child,
            spec: Arc::new(spec),
        },
    )
}

/// The names of the common events, in catalog order.
#[pyfunction]
pub fn event_names() -> Vec<&'static str> {
    crate::events::EventKind::ALL
        .iter()
        .map(|k| k.name())
        .collect()
}

pub fn new(py: Python<'_>, kind: Kind) -> PyResult<Py<Widget>> {
    Py::new(py, Widget { kind })
}

fn plain_text(py: Python<'_>, content: String) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::Text(TextProps {
            content,
            size: None,
            color: None,
            font: None,
            line_height: None,
            align_x: None,
            align_y: None,
            width: None,
            height: None,
            wrap: true,
            ellipsis: false,
            selectable: None,
            selection_color: None,
        }),
    )
}

/// Accepts a Widget, a string (turned into text) or a number.
pub fn child(value: &Bound<'_, PyAny>) -> PyResult<Py<Widget>> {
    let py = value.py();
    if let Ok(w) = value.cast::<Widget>() {
        return Ok(w.clone().unbind());
    }
    if let Ok(s) = value.cast::<PyString>() {
        return plain_text(py, s.to_cow()?.into_owned());
    }
    if value.is_none() {
        return new(
            py,
            Kind::Space {
                width: Length::Shrink,
                height: Length::Shrink,
            },
        );
    }
    if value.extract::<f64>().is_ok() {
        return plain_text(py, value.str()?.to_cow()?.into_owned());
    }
    Err(PyValueError::new_err(format!(
        "expected a Widget or str, got {}",
        value.get_type().name()?
    )))
}

/// Flattens nested lists/tuples/iterables into a flat list, skipping `None` and `False`.
pub fn flatten<'py>(value: &Bound<'py, PyAny>) -> PyResult<Vec<Bound<'py, PyAny>>> {
    fn collect<'py>(value: &Bound<'py, PyAny>, out: &mut Vec<Bound<'py, PyAny>>) -> PyResult<()> {
        if value.is_none() {
            return Ok(());
        }
        if let Ok(flag) = value.cast::<pyo3::types::PyBool>()
            && !flag.is_true()
        {
            return Ok(());
        }
        if value.cast::<PyList>().is_ok() || value.cast::<PyTuple>().is_ok() {
            for item in value.try_iter()? {
                collect(&item?, out)?;
            }
            return Ok(());
        }
        out.push(value.clone());
        Ok(())
    }
    let mut out = Vec::new();
    collect(value, &mut out)?;
    Ok(out)
}

/// Flattens nested lists/tuples of children, skipping `None` and `False`.
pub fn children(value: &Any<'_>) -> PyResult<Vec<Py<Widget>>> {
    fn collect(value: &Bound<'_, PyAny>, out: &mut Vec<Py<Widget>>) -> PyResult<()> {
        // Widgets first: they are almost every child, and `hasattr` below raises (and
        // discards) an AttributeError for each one, which costs more than building the child.
        if let Ok(w) = value.cast::<Widget>() {
            out.push(w.clone().unbind());
            return Ok(());
        }
        if value.is_none() {
            return Ok(());
        }
        if let Ok(flag) = value.cast::<pyo3::types::PyBool>()
            && !flag.is_true()
        {
            return Ok(());
        }
        if value.cast::<PyList>().is_ok()
            || value.cast::<PyTuple>().is_ok()
            || (!value.is_instance_of::<PyString>() && value.hasattr("__iter__")?)
        {
            for item in value.try_iter()? {
                collect(&item?, out)?;
            }
            return Ok(());
        }
        out.push(child(value)?);
        Ok(())
    }
    let mut out = Vec::new();
    if let Some(value) = value {
        collect(value, &mut out)?;
    }
    Ok(out)
}

fn icon_char(value: &Any<'_>) -> PyResult<Option<char>> {
    match value {
        Some(v) if !v.is_none() => {
            let s: String = v.extract()?;
            Ok(s.chars().next())
        }
        _ => Ok(None),
    }
}

// ---------------------------------------------------------------------------
// Constructors exposed to Python
// ---------------------------------------------------------------------------

#[pyfunction]
#[pyo3(signature = (content, *, size=None, color=None, font=None, weight=None, italic=false,
    line_height=None, align_x=None, align_y=None, width=None, height=None, wrap=true,
    ellipsis=false, selectable=None, selection_color=None))]
#[allow(clippy::too_many_arguments)]
pub fn text(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    size: Option<f32>,
    color: Any<'_>,
    font: Option<&str>,
    weight: Any<'_>,
    italic: bool,
    line_height: Option<f32>,
    align_x: Option<&str>,
    align_y: Option<&str>,
    width: Any<'_>,
    height: Any<'_>,
    wrap: bool,
    ellipsis: bool,
    selectable: Any<'_>,
    selection_color: Any<'_>,
) -> PyResult<Py<Widget>> {
    let content = match content.cast::<PyString>() {
        Ok(s) => s.to_cow()?.into_owned(),
        Err(_) => content.str()?.to_cow()?.into_owned(),
    };
    new(
        py,
        Kind::Text(TextProps {
            content,
            size,
            color: style::opt_color(&color)?,
            font: style::font(font, &weight, italic)?,
            line_height,
            align_x: style::align_x(align_x)?,
            align_y: style::align_y(align_y)?,
            width: style::opt_length(&width)?,
            height: style::opt_length(&height)?,
            wrap: wrap && !ellipsis,
            ellipsis,
            selectable: style::selection_group(&selectable)?,
            selection_color: style::opt_color(&selection_color)?,
        }),
    )
}

#[pyfunction]
#[pyo3(signature = (children=None, *, spacing=0.0, padding=None, width=None, height=None,
    align=None, max_width=None, clip=false))]
#[allow(clippy::too_many_arguments)]
pub fn column(
    py: Python<'_>,
    children: Any<'_>,
    spacing: f32,
    padding: Any<'_>,
    width: Any<'_>,
    height: Any<'_>,
    align: Option<&str>,
    max_width: Option<f32>,
    clip: bool,
) -> PyResult<Py<Widget>> {
    let mut layout = Layout::new(&width, &height, &padding)?;
    layout.max_width = max_width;
    new(
        py,
        Kind::Column {
            children: self::children(&children)?,
            spacing,
            layout,
            align: style::align_x(align)?,
            clip,
        },
    )
}

#[pyfunction]
#[pyo3(signature = (children=None, *, spacing=0.0, padding=None, width=None, height=None,
    align=None, clip=false, wrap=false, line_spacing=None))]
#[allow(clippy::too_many_arguments)]
pub fn row(
    py: Python<'_>,
    children: Any<'_>,
    spacing: f32,
    padding: Any<'_>,
    width: Any<'_>,
    height: Any<'_>,
    align: Option<&str>,
    clip: bool,
    wrap: bool,
    line_spacing: Option<f32>,
) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::Row {
            children: self::children(&children)?,
            spacing,
            layout: Layout::new(&width, &height, &padding)?,
            align: style::align_y(align)?,
            clip,
            wrap: wrap.then_some(line_spacing.unwrap_or(spacing)),
        },
    )
}

#[pyfunction]
#[pyo3(signature = (content=None, *, padding=None, width=None, height=None, max_width=None,
    max_height=None, align_x=None, align_y=None, center=false, bg=None, color=None,
    border_color=None, border_width=0.0, radius=None, shadow=None, clip=false, gradient=None))]
#[allow(clippy::too_many_arguments)]
pub fn container(
    py: Python<'_>,
    content: Any<'_>,
    padding: Any<'_>,
    width: Any<'_>,
    height: Any<'_>,
    max_width: Option<f32>,
    max_height: Option<f32>,
    align_x: Option<&str>,
    align_y: Option<&str>,
    center: bool,
    bg: Any<'_>,
    color: Any<'_>,
    border_color: Any<'_>,
    border_width: f32,
    radius: Any<'_>,
    shadow: Any<'_>,
    clip: bool,
    gradient: Any<'_>,
) -> PyResult<Py<Widget>> {
    let mut layout = Layout::new(&width, &height, &padding)?;
    layout.max_width = max_width;
    layout.max_height = max_height;
    let (mut ax, mut ay) = (style::align_x(align_x)?, style::align_y(align_y)?);
    if center {
        ax = ax.or(Some(Horizontal::Center));
        ay = ay.or(Some(Vertical::Center));
        layout.width = layout.width.or(Some(Length::Fill));
        layout.height = layout.height.or(Some(Length::Fill));
    }
    let child = match &content {
        Some(c) => self::child(c)?,
        None => new(
            py,
            Kind::Space {
                width: Length::Shrink,
                height: Length::Shrink,
            },
        )?,
    };
    new(
        py,
        Kind::Container {
            child,
            layout,
            align_x: ax,
            align_y: ay,
            style: {
                let mut s =
                    style::box_style(&bg, &color, &border_color, border_width, &radius, &shadow)?;
                s.gradient = style::gradient(&gradient)?;
                s
            },
            clip,
        },
    )
}

/// A button with no predefined style. For the themed button use `ui.button`.
///
/// Tab gives it the keyboard focus (a click does not) and then Space or Enter press it; a ring in
/// `focus_color` (the theme's accent) shows it, or a background with `focus_bg`, or both inside
/// its edges for rows that touch each other. Use
/// `focusable=False` for one that repeats what a key already does, such as the arrows of a number
/// field. `id` names it for `Command.focus(id)`.
///
/// Events:
/// - `on_press()`: Message or callable sent on press. `None` disables the control.
#[pyfunction]
#[pyo3(signature = (content, on_press=None, *, padding=None, width=None, height=None, bg=None,
    color=None, border_color=None, border_width=0.0, radius=None, shadow=None, hover_bg=None,
    hover_color=None, hover_border_color=None, pressed_bg=None, disabled_color=None, clip=false,
    id=None, focusable=true, focus_color=None, focus_bg=None))]
#[allow(clippy::too_many_arguments)]
pub fn button(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    on_press: Any<'_>,
    padding: Any<'_>,
    width: Any<'_>,
    height: Any<'_>,
    bg: Any<'_>,
    color: Any<'_>,
    border_color: Any<'_>,
    border_width: f32,
    radius: Any<'_>,
    shadow: Any<'_>,
    hover_bg: Any<'_>,
    hover_color: Any<'_>,
    hover_border_color: Any<'_>,
    pressed_bg: Any<'_>,
    disabled_color: Any<'_>,
    clip: bool,
    id: Option<String>,
    focusable: bool,
    focus_color: Any<'_>,
    focus_bg: Any<'_>,
) -> PyResult<Py<Widget>> {
    use crate::focus::Ring;
    let ring = match (
        style::opt_color(&focus_bg)?,
        style::opt_color(&focus_color)?,
    ) {
        (Some(fill), Some(line)) => Ring::Row(fill, line),
        (Some(fill), None) => Ring::Fill(fill),
        (None, Some(line)) => Ring::Line(line),
        (None, None) => Ring::Theme,
    };
    let base = style::box_style(&bg, &color, &border_color, border_width, &radius, &shadow)?;
    let style = ButtonStyle {
        base,
        hover_background: style::opt_color(&hover_bg)?,
        hover_text_color: style::opt_color(&hover_color)?,
        hover_border_color: style::opt_color(&hover_border_color)?,
        pressed_background: style::opt_color(&pressed_bg)?,
        disabled_text_color: style::opt_color(&disabled_color)?,
    };
    let customized = !style.base.is_empty()
        || style.hover_background.is_some()
        || style.hover_text_color.is_some()
        || style.pressed_background.is_some();
    new(
        py,
        Kind::Button {
            child: self::child(content)?,
            on_press: PyMsg::maybe(&on_press),
            layout: Layout::new(&width, &height, &padding)?,
            style: customized.then_some(style),
            clip,
            focus: focusable.then(|| Box::new(ButtonFocus { id, ring })),
        },
    )
}

/// A controlled text field: it shows `value` and notifies you of changes through `on_input`. For
/// the themed field use `ui.input`.
///
/// `draft=True` is for values that are not text (a number, a date): what is typed stays as it is
/// while the field has the focus, whatever `on_input` does with it ("-" or "1." are not numbers
/// yet), and `value` comes back on Enter, when the focus leaves or when it changes elsewhere.
///
/// Events:
/// - `on_input(text)`: Callable that receives the new text on every keystroke.
/// - `on_submit()`: Message or callable sent when Enter is pressed.
#[pyfunction]
#[pyo3(signature = (value, *, placeholder="", on_input=None, on_submit=None, id=None, size=None,
    font=None, padding=None, width=None, secure=false, icon=None, icon_size=None, bg=None,
    border_color=None, hover_border_color=None, focus_border_color=None, border_width=None,
    radius=None, color=None, placeholder_color=None, selection_color=None, icon_color=None, align_x=None,
    draft=false))]
#[allow(clippy::too_many_arguments)]
pub fn text_input(
    py: Python<'_>,
    value: &str,
    placeholder: &str,
    on_input: Any<'_>,
    on_submit: Any<'_>,
    id: Option<String>,
    size: Option<f32>,
    font: Option<&str>,
    padding: Any<'_>,
    width: Any<'_>,
    secure: bool,
    icon: Any<'_>,
    icon_size: Option<f32>,
    bg: Any<'_>,
    border_color: Any<'_>,
    hover_border_color: Any<'_>,
    focus_border_color: Any<'_>,
    border_width: Option<f32>,
    radius: Any<'_>,
    color: Any<'_>,
    placeholder_color: Any<'_>,
    selection_color: Any<'_>,
    icon_color: Any<'_>,
    align_x: Option<&str>,
    draft: bool,
) -> PyResult<Py<Widget>> {
    let radius = match &radius {
        Some(r) if !r.is_none() => Some(style::radius(&Some(r.clone()))?),
        _ => None,
    };
    new(
        py,
        Kind::TextInput {
            value: value.to_owned(),
            placeholder: placeholder.to_owned(),
            on_input: PyMsg::maybe(&on_input),
            on_submit: PyMsg::maybe(&on_submit),
            id,
            size,
            font: style::font(font, &None, false)?,
            layout: Layout::new(&width, &None, &padding)?,
            secure,
            icon: icon_char(&icon)?.map(|c| (c, icon_size.unwrap_or(14.0))),
            align_x: style::align_x(align_x)?,
            style: InputStyle {
                background: style::opt_color(&bg)?,
                border_color: style::opt_color(&border_color)?,
                hover_border_color: style::opt_color(&hover_border_color)?,
                focus_border_color: style::opt_color(&focus_border_color)?,
                border_width,
                radius,
                text_color: style::opt_color(&color)?,
                placeholder_color: style::opt_color(&placeholder_color)?,
                selection_color: style::opt_color(&selection_color)?,
                icon_color: style::opt_color(&icon_color)?,
            },
            draft,
        },
    )
}

/// Makes its content scrollable.
///
/// With `flip_wheel` the mouse wheel moves a horizontal one sideways without holding Shift, for
/// rows that nobody expects to scroll the page from (a tab bar, a strip of thumbnails).
///
/// Events:
/// - `on_scroll(info)`: Callable that receives a dict with `x`, `y`, `relative_x`, `relative_y`,
///   `width`, `height`, `content_width` and `content_height`.
#[pyfunction]
#[pyo3(signature = (content, *, direction="vertical", width=None, height=None, padding=None,
    id=None, anchor_bottom=false, rail=None, scroller=None, scroller_hover=None,
    scrollbar_width=8.0, scroller_width=None, margin=0.0, on_scroll=None, flip_wheel=false))]
#[allow(clippy::too_many_arguments)]
pub fn scrollable(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    direction: &str,
    width: Any<'_>,
    height: Any<'_>,
    padding: Any<'_>,
    id: Option<String>,
    anchor_bottom: bool,
    rail: Any<'_>,
    scroller: Any<'_>,
    scroller_hover: Any<'_>,
    scrollbar_width: f32,
    scroller_width: Option<f32>,
    margin: f32,
    on_scroll: Any<'_>,
    flip_wheel: bool,
) -> PyResult<Py<Widget>> {
    if !matches!(direction, "vertical" | "horizontal" | "both") {
        return Err(PyValueError::new_err(
            "direction must be 'vertical', 'horizontal' or 'both'",
        ));
    }
    new(
        py,
        Kind::Scrollable {
            child: self::child(content)?,
            direction: direction.to_owned(),
            layout: Layout::new(&width, &height, &padding)?,
            id,
            anchor_bottom,
            style: ScrollStyle {
                rail: style::opt_color(&rail)?,
                scroller: style::opt_color(&scroller)?,
                scroller_hover: style::opt_color(&scroller_hover)?,
                width: scrollbar_width,
                scroller_width: scroller_width.unwrap_or(scrollbar_width),
                margin,
            },
            on_scroll: PyMsg::maybe(&on_scroll),
            flip_wheel,
        },
    )
}

#[pyfunction]
#[pyo3(signature = (width=None, height=None))]
pub fn space(py: Python<'_>, width: Any<'_>, height: Any<'_>) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::Space {
            width: style::opt_length(&width)?.unwrap_or(Length::Shrink),
            height: style::opt_length(&height)?.unwrap_or(Length::Shrink),
        },
    )
}

#[pyfunction]
#[pyo3(signature = (*, vertical=false, thickness=1.0, color=None))]
pub fn rule(
    py: Python<'_>,
    vertical: bool,
    thickness: f32,
    color: Any<'_>,
) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::Rule {
            horizontal: !vertical,
            thickness,
            color: style::opt_color(&color)?,
        },
    )
}

/// Detects mouse events over its content.
///
/// Events:
/// - `on_press()`: Left click (on press).
/// - `on_release()`: On releasing the left button.
/// - `on_right_press()`: Right click (context menus).
/// - `on_double_click()`: Double click.
/// - `on_enter()`: The mouse enters.
/// - `on_exit()`: The mouse leaves.
/// - `on_move(x, y)`: Called with `(x, y)` when the mouse moves.
/// - `on_scroll(dx, dy)`: Callable that receives `(dx, dy)` in lines when the wheel is used.
/// - `on_middle_press()`: Middle-button click.
/// - `on_middle_release()`: Middle button released (pan gestures, for example).
#[pyfunction]
#[pyo3(signature = (content, *, on_press=None, on_release=None, on_right_press=None,
    on_double_click=None, on_enter=None, on_exit=None, on_move=None, on_scroll=None,
    on_middle_press=None, on_middle_release=None, cursor=None))]
#[allow(clippy::too_many_arguments)]
pub fn mouse_area(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    on_press: Any<'_>,
    on_release: Any<'_>,
    on_right_press: Any<'_>,
    on_double_click: Any<'_>,
    on_enter: Any<'_>,
    on_exit: Any<'_>,
    on_move: Any<'_>,
    on_scroll: Any<'_>,
    on_middle_press: Any<'_>,
    on_middle_release: Any<'_>,
    cursor: Option<&str>,
) -> PyResult<Py<Widget>> {
    let cursor = extra::parse_cursor(cursor)?;
    new(
        py,
        Kind::MouseArea {
            child: self::child(content)?,
            on_press: PyMsg::maybe(&on_press),
            on_release: PyMsg::maybe(&on_release),
            on_right_press: PyMsg::maybe(&on_right_press),
            on_double_click: PyMsg::maybe(&on_double_click),
            on_enter: PyMsg::maybe(&on_enter),
            on_exit: PyMsg::maybe(&on_exit),
            on_move: PyMsg::maybe(&on_move),
            on_scroll: PyMsg::maybe(&on_scroll),
            on_middle_press: PyMsg::maybe(&on_middle_press),
            on_middle_release: PyMsg::maybe(&on_middle_release),
            cursor,
        },
    )
}

#[pyfunction]
#[pyo3(signature = (children=None, *, width=None, height=None))]
pub fn stack(
    py: Python<'_>,
    children: Any<'_>,
    width: Any<'_>,
    height: Any<'_>,
) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::Stack {
            children: self::children(&children)?,
            layout: Layout::new(&width, &height, &None)?,
        },
    )
}

/// Makes a widget block mouse interactions with whatever sits below it in a `stack`.
#[pyfunction]
pub fn opaque(py: Python<'_>, content: &Bound<'_, PyAny>) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::Opaque {
            child: child(content)?,
        },
    )
}

/// Lays `content` out in a writing direction: ``"rtl"`` (right to left: Arabic, Hebrew,
/// Persian, Urdu...), ``"ltr"`` (left to right) or ``"auto"`` (from `pz.i18n`'s language).
///
/// Right to left mirrors the layout: rows run from the right, ``"left"`` alignment, padding and
/// margins mean the start side, tooltips and pop-ups on the ``"left"`` open on the right, sliders
/// and progress bars grow from the right, and arrow and chevron icons point the other way. Text
/// keeps its own order (mixed Arabic, Latin and numbers follow the Unicode bidirectional
/// algorithm) and lines up on the right. A ``"ltr"`` part inside it goes back to left to right
/// (code, phone numbers, media controls); code editors always are. ``App.direction`` sets it for
/// a whole window.
#[pyfunction]
pub fn direction(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    direction: &str,
) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::Direction {
            child: child(content)?,
            rtl: parse_direction(py, direction)?,
        },
    )
}

/// `true` for ``"rtl"``, `false` for ``"ltr"``; ``"auto"`` follows `pz.i18n`'s language.
pub fn parse_direction(py: Python<'_>, direction: &str) -> PyResult<bool> {
    match direction.to_ascii_lowercase().as_str() {
        "rtl" => Ok(true),
        "ltr" => Ok(false),
        "auto" => Ok(py
            .import("pyzed.direction")?
            .getattr("is_rtl_language")?
            .call1((py.import("pyzed.i18n")?.getattr("language")?.call0()?,))?
            .is_truthy()?),
        _ => Err(PyValueError::new_err(format!(
            "direction must be 'ltr', 'rtl' or 'auto', not {direction:?}"
        ))),
    }
}

/// Edits a text of `content` in its place, as it is drawn: the same font, size, color and
/// wrapping, with a caret and a selection.
///
/// Build `content` with `value` between the characters U+FDD0 and U+FDD1: the first text that has
/// them is the one edited (when none has, the text goes under `content`, over the color `cover`).
/// It has the keyboard from the start, with all its text selected, and nothing else in `content`
/// takes the pointer. What is typed is kept under `id`, whatever changes in `content` meanwhile:
/// another `id` starts again from `value`.
///
/// Enter ends the edit and Escape gives it up. `lines` ``"one"`` has no line breaks, ``"shift"``
/// starts a line with Shift+Enter, and ``"enter"`` with Enter (Ctrl+Enter ends it then). `color`
/// is for a text that takes the place of another (the placeholder of an empty input), and
/// `selection_color` is the text's own, see-through, unless it is given. With `tight`
/// only the text takes the pointer, and not the whole `content` (a panel edited by its title).
///
/// Events:
/// - `on_change(text)`: Callable that receives the new text on every keystroke.
/// - `on_submit()`: Enter.
/// - `on_cancel()`: Escape.
/// - `on_blur()`: A press outside `content`.
/// - `on_next(back)`: Tab (`back` is true with Shift).
/// - `on_room(width, height)`: How much wider (on one line) and taller the text is than the room it
///   has, to make room for it; negative when there is some left. Sent as either changes.
#[pyfunction]
#[pyo3(signature = (content, value, *, id="text", lines="shift", tight=false, color=None,
    selection_color=None, caret_color=None, cover=None, on_change=None, on_submit=None,
    on_cancel=None, on_blur=None, on_next=None, on_room=None))]
#[allow(clippy::too_many_arguments)]
pub fn text_edit(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    value: &str,
    id: &str,
    lines: &str,
    tight: bool,
    color: Any<'_>,
    selection_color: Any<'_>,
    caret_color: Any<'_>,
    cover: Any<'_>,
    on_change: Any<'_>,
    on_submit: Any<'_>,
    on_cancel: Any<'_>,
    on_blur: Any<'_>,
    on_next: Any<'_>,
    on_room: Any<'_>,
) -> PyResult<Py<Widget>> {
    let Some(lines) = crate::text_edit::Lines::parse(lines) else {
        return Err(PyValueError::new_err(format!(
            "lines must be 'one', 'shift' or 'enter', not {lines:?}"
        )));
    };
    new(
        py,
        Kind::TextEdit {
            child: child(content)?,
            props: Arc::new(crate::text_edit::Props {
                id: id.to_owned(),
                value: value.to_owned(),
                lines,
                on_change: PyMsg::maybe(&on_change),
                on_submit: PyMsg::maybe(&on_submit),
                on_cancel: PyMsg::maybe(&on_cancel),
                on_blur: PyMsg::maybe(&on_blur),
                on_next: PyMsg::maybe(&on_next),
                on_room: PyMsg::maybe(&on_room),
                tight,
                color: style::opt_color(&color)?,
                selection_color: style::opt_color(&selection_color)?,
                caret_color: style::opt_color(&caret_color)?,
                cover: style::opt_color(&cover)?.unwrap_or(Color::from_rgb(0.15, 0.15, 0.17)),
            }),
        },
    )
}

/// Tells which of the texts of `content` is the closest to a point, to edit it with `text_edit`.
///
/// Each text to choose from goes in `content` as U+FDD0, its key, U+FDD2, the text and U+FDD1; it is
/// drawn without all that. `at` is the point ``(x, y)`` in `content`. It is told once for each `id`,
/// as soon as `content` is laid out.
///
/// Events:
/// - `on_pick(key)`: Callable that receives the key of the text, or ``""`` when none is drawn.
#[pyfunction]
#[pyo3(signature = (content, at, *, id="pick", on_pick=None))]
pub fn text_pick(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    at: (f32, f32),
    id: &str,
    on_pick: Any<'_>,
) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::TextPick {
            child: child(content)?,
            id: id.to_owned(),
            at: iced::Point::new(at.0, at.1),
            on_pick: PyMsg::maybe(&on_pick),
        },
    )
}

/// Lets the mouse change a number field by dragging over it, like Figma's.
///
/// Pressing the left button over `content` and moving sideways calls `on_scrub(dx)` with the
/// pixels moved since the last call (even outside the window), between `on_start()` and
/// `on_end()`. A double click focuses the text input inside with its text selected, to type
/// a value; Enter, Escape or a click outside end the typing. While the input has the focus,
/// every event goes to it.
///
/// Events:
/// - `on_scrub(dx)`: Callable that receives the horizontal movement, in pixels.
/// - `on_start()`: A drag begins.
/// - `on_end()`: The button is released after a drag.
#[pyfunction]
#[pyo3(signature = (content, on_scrub=None, *, on_start=None, on_end=None))]
pub fn scrub(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    on_scrub: Any<'_>,
    on_start: Any<'_>,
    on_end: Any<'_>,
) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::Scrub {
            child: child(content)?,
            on_scrub: PyMsg::maybe(&on_scrub),
            on_start: PyMsg::maybe(&on_start),
            on_end: PyMsg::maybe(&on_end),
        },
    )
}

/// A canvas you move around and zoom, like the ones of design tools: `content` at its own size,
/// moved and scaled inside a box that fills the space it gets.
///
/// The wheel scrolls it (Shift: sideways), the wheel with Ctrl (Cmd on macOS) and the pinch gesture
/// zoom towards the pointer, and dragging with the middle button, or with the space bar held, moves
/// it. None of that calls Python. What is inside gets the pointer in its own coordinates.
///
/// The first time (and until it is moved by hand) all the content is in view, `margin` pixels from
/// the sides and never larger than `fit_max`. A new `fit` number shows it all again, or only
/// `fit_area` ``(x, y, width, height)``; a new `zoom` changes the zoom around the center. Each `id`
/// keeps its own position, so one board can show several documents. With `inert` it is only a picture
/// of its content, made to fit (a thumbnail): it takes no input. `marquee` ``(x, y, width, height)`` draws a
/// rectangle over everything (what a dragged selection covers), outside the content too.
///
/// `floating` is a widget that goes next to a part of the content, `floating_at` ``(x, y, width, height)``: over
/// it, or under it where there is no room. It follows it at its own size whatever the zoom, and hides while that
/// part is out of sight. `floating_gap` ``(over, under)`` is the space left between them.
///
/// Events:
/// - `on_zoom(zoom)`: The zoom changed by the wheel, a pinch or a fit.
/// - `on_move(x, y)`: The pointer moved, in the content's coordinates (also outside it, and outside
///   the board while the button pressed on it is held).
/// - `on_press(x, y)`: A left press nothing inside used.
/// - `on_right_press(x, y)`: A right press nothing inside used.
/// - `on_release()`: The left button went up (anywhere, when it went down on the board).
#[pyfunction]
#[pyo3(signature = (content, *, id="board", zoom=1.0, fit=0, fit_area=None, fit_max=1.0, min_zoom=0.1,
    max_zoom=8.0, margin=32.0, inert=false, scrollbar_color=None, marquee=None,
    marquee_color=None, floating=None, floating_at=None, floating_gap=(10.0, 10.0), on_zoom=None, on_move=None, on_press=None,
    on_right_press=None, on_release=None))]
#[allow(clippy::too_many_arguments)]
pub fn board(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    id: &str,
    zoom: f32,
    fit: i64,
    fit_area: Option<(f32, f32, f32, f32)>,
    fit_max: f32,
    min_zoom: f32,
    max_zoom: f32,
    margin: f32,
    inert: bool,
    scrollbar_color: Any<'_>,
    marquee: Option<(f32, f32, f32, f32)>,
    marquee_color: Any<'_>,
    floating: Any<'_>,
    floating_at: Option<(f32, f32, f32, f32)>,
    floating_gap: (f32, f32),
    on_zoom: Any<'_>,
    on_move: Any<'_>,
    on_press: Any<'_>,
    on_right_press: Any<'_>,
    on_release: Any<'_>,
) -> PyResult<Py<Widget>> {
    if !(min_zoom > 0.0 && max_zoom >= min_zoom && zoom > 0.0) {
        return Err(PyValueError::new_err(
            "zoom and min_zoom must be over 0, and max_zoom at least min_zoom",
        ));
    }
    let marquee_color =
        crate::style::opt_color(&marquee_color)?.unwrap_or(iced::Color::from_rgb(0.3, 0.5, 1.0));
    new(
        py,
        Kind::Board {
            child: child(content)?,
            floating: floating.as_ref().map(child).transpose()?,
            props: crate::board::BoardProps {
                id: id.to_string(),
                zoom,
                fit: crate::board::Fit {
                    key: fit,
                    area: fit_area.map(|(x, y, w, h)| {
                        iced::Rectangle::new(iced::Point::new(x, y), iced::Size::new(w, h))
                    }),
                    max: fit_max,
                },
                range: (min_zoom, max_zoom),
                margin,
                inert,
                bar: crate::style::opt_color(&scrollbar_color)?
                    .unwrap_or(iced::Color::from_rgba(0.5, 0.5, 0.5, 0.7)),
                marquee: marquee.map(|(x, y, width, height)| {
                    (
                        iced::Rectangle::new(
                            iced::Point::new(x, y),
                            iced::Size::new(width, height),
                        ),
                        marquee_color,
                    )
                }),
                anchor: floating.as_ref().and(floating_at).map(|(x, y, w, h)| {
                    crate::board::Anchor {
                        area: iced::Rectangle::new(iced::Point::new(x, y), iced::Size::new(w, h)),
                        gap: floating_gap,
                    }
                }),
                on_zoom: PyMsg::maybe(&on_zoom),
                on_move: PyMsg::maybe(&on_move),
                on_press: PyMsg::maybe(&on_press),
                on_right_press: PyMsg::maybe(&on_right_press),
                on_release: PyMsg::maybe(&on_release),
            },
        },
    )
}

/// Shows `top` over `base` only while the mouse hovers it.
#[pyfunction]
pub fn hover(
    py: Python<'_>,
    base: &Bound<'_, PyAny>,
    top: &Bound<'_, PyAny>,
) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::Hover {
            base: child(base)?,
            top: child(top)?,
        },
    )
}

/// Shows `content` over everything else next to `base` (below it by default), like the menu of a
/// drop-down: it is not cut off by the panels `base` sits in, flips to the other side when it does
/// not fit and stays inside the window. A press outside it (and outside `base`) or Escape calls
/// `on_dismiss`. With `content=None` only `base` is shown.
///
/// `side` is ``"bottom"``, ``"top"``, ``"right"`` or ``"left"``; `align` lines it up with the start,
/// center or end of `base`; `gap` is the space between them.
///
/// `at=(x, y)` opens it at a point of `base` instead, measured from its top and its start (its end
/// with `align="end"`), moved back into the window if it does not fit. A `modal` one has the
/// keyboard while it is open, and the press that closes it does nothing else. `ui.popover` is both.
///
/// `keys` are messages or callables for keys pressed while it is open that nothing in it used, by
/// their combo: ``{"left": previous, "right": next}``.
#[pyfunction]
#[pyo3(signature = (base, content=None, *, on_dismiss=None, side="bottom", align="start", gap=4.0,
    at=None, modal=false, keys=None))]
#[allow(clippy::too_many_arguments)]
pub fn popup(
    py: Python<'_>,
    base: &Bound<'_, PyAny>,
    content: Option<&Bound<'_, PyAny>>,
    on_dismiss: Any<'_>,
    side: &str,
    align: &str,
    gap: f32,
    at: Option<(f32, f32)>,
    modal: bool,
    keys: Option<Bound<'_, PyDict>>,
) -> PyResult<Py<Widget>> {
    use crate::popup::{Align, Side};
    let side = match side {
        "bottom" => Side::Bottom,
        "top" => Side::Top,
        "right" => Side::Right,
        "left" => Side::Left,
        _ => {
            return Err(PyValueError::new_err(
                "side must be bottom, top, right or left",
            ));
        }
    };
    let align = match align {
        "start" => Align::Start,
        "center" => Align::Center,
        "end" => Align::End,
        _ => return Err(PyValueError::new_err("align must be start, center or end")),
    };
    let content = match content {
        Some(c) if !c.is_none() => Some(child(c)?),
        _ => None,
    };
    new(
        py,
        Kind::Popup {
            child: child(base)?,
            content,
            on_dismiss: PyMsg::maybe(&on_dismiss),
            side,
            align,
            gap,
            at,
            modal,
            keys: keys
                .iter()
                .flatten()
                .map(|(combo, message)| Ok((combo.extract()?, PyMsg::new(&message))))
                .collect::<PyResult<_>>()?,
        },
    )
}

/// Draws `content` over `base`, inside its area: the native part of `ui.layer`,
/// `ui.dialog_layer` and `ui.toasts`. With `content=None` only `base` is shown.
///
/// A `modal` layer keeps the pointer and the keyboard from `base` while it is open: the focus
/// moves into it (to the field in `pz.autofocus`, or the first one) and back when it closes, Tab
/// stays in it, and Escape or a press outside sends `on_dismiss`. `backdrop` is the color drawn
/// between both.
///
/// Whatever `content` is, `base` keeps its scroll positions and what is being typed in it.
///
/// Events:
/// - `on_dismiss()`: Escape or a press outside `content`.
#[pyfunction]
#[pyo3(signature = (base, content=None, *, on_dismiss=None, backdrop=None, modal=true,
    align_x="center", align_y="center", padding=None))]
#[allow(clippy::too_many_arguments)]
pub fn layer(
    py: Python<'_>,
    base: &Bound<'_, PyAny>,
    content: Option<&Bound<'_, PyAny>>,
    on_dismiss: Any<'_>,
    backdrop: Any<'_>,
    modal: bool,
    align_x: &str,
    align_y: &str,
    padding: Any<'_>,
) -> PyResult<Py<Widget>> {
    let (align_x, align_y) = (Some(align_x), Some(align_y));
    let content = match content {
        Some(c) if !c.is_none() => Some(child(c)?),
        _ => None,
    };
    new(
        py,
        Kind::Layer {
            base: child(base)?,
            content,
            props: Box::new(crate::layer::LayerProps {
                on_dismiss: PyMsg::maybe(&on_dismiss),
                backdrop: style::opt_color(&backdrop)?,
                modal,
                align_x: style::align_x(align_x)?.unwrap_or(Horizontal::Center),
                align_y: style::align_y(align_y)?.unwrap_or(Vertical::Center),
                padding: style::opt_padding(&padding)?.unwrap_or(iced::Padding::ZERO),
            }),
        },
    )
}

/// Shows `tip` next to `content` while the pointer rests on it, or while the keyboard focus is in
/// it. It waits `delay` seconds, so moving across a toolbar does not flash a label on each button;
/// once one is shown the next ones come right away, and a press or a key hides it.
#[pyfunction]
#[pyo3(signature = (content, tip, *, position="bottom", gap=4.0, bg=None, color=None,
    border_color=None, border_width=0.0, radius=None, shadow=None, delay=0.4))]
#[allow(clippy::too_many_arguments)]
pub fn tooltip(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    tip: &Bound<'_, PyAny>,
    position: &str,
    gap: f32,
    bg: Any<'_>,
    color: Any<'_>,
    border_color: Any<'_>,
    border_width: f32,
    radius: Any<'_>,
    shadow: Any<'_>,
    delay: f32,
) -> PyResult<Py<Widget>> {
    if !matches!(position, "top" | "bottom" | "left" | "right" | "cursor") {
        return Err(PyValueError::new_err(
            "position must be top, bottom, left, right or cursor",
        ));
    }
    new(
        py,
        Kind::Tooltip {
            child: child(content)?,
            tip: child(tip)?,
            position: position.to_owned(),
            gap,
            style: style::box_style(&bg, &color, &border_color, border_width, &radius, &shadow)?,
            delay: if delay.is_finite() {
                delay.clamp(0.0, 60.0)
            } else {
                0.0
            },
        },
    )
}

fn toggle_style(
    accent: &Any<'_>,
    bg: &Any<'_>,
    border_color: &Any<'_>,
    fg: &Any<'_>,
    color: &Any<'_>,
) -> PyResult<ToggleStyle> {
    Ok(ToggleStyle {
        accent: style::opt_color(accent)?,
        background: style::opt_color(bg)?,
        border_color: style::opt_color(border_color)?,
        foreground: style::opt_color(fg)?,
        text_color: style::opt_color(color)?,
    })
}

/// A checkbox.
///
/// Events:
/// - `on_toggle(checked)`: Callable that receives the new `bool` (or a message to send).
#[pyfunction]
#[pyo3(signature = (checked, label=None, *, on_toggle=None, size=None, text_size=None,
    accent=None, bg=None, border_color=None, check_color=None, color=None))]
#[allow(clippy::too_many_arguments)]
pub fn checkbox(
    py: Python<'_>,
    checked: bool,
    label: Option<String>,
    on_toggle: Any<'_>,
    size: Option<f32>,
    text_size: Option<f32>,
    accent: Any<'_>,
    bg: Any<'_>,
    border_color: Any<'_>,
    check_color: Any<'_>,
    color: Any<'_>,
) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::Checkbox {
            checked,
            label,
            on_toggle: PyMsg::maybe(&on_toggle),
            size,
            text_size,
            style: toggle_style(&accent, &bg, &border_color, &check_color, &color)?,
        },
    )
}

#[pyfunction]
#[pyo3(signature = (checked, label=None, *, on_toggle=None, size=None, text_size=None,
    accent=None, bg=None, border_color=None, knob_color=None, color=None))]
#[allow(clippy::too_many_arguments)]
pub fn toggler(
    py: Python<'_>,
    checked: bool,
    label: Option<String>,
    on_toggle: Any<'_>,
    size: Option<f32>,
    text_size: Option<f32>,
    accent: Any<'_>,
    bg: Any<'_>,
    border_color: Any<'_>,
    knob_color: Any<'_>,
    color: Any<'_>,
) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::Toggler {
            checked,
            label,
            on_toggle: PyMsg::maybe(&on_toggle),
            size,
            text_size,
            style: toggle_style(&accent, &bg, &border_color, &knob_color, &color)?,
        },
    )
}

/// A slider between `min` and `max`.
///
/// Events:
/// - `on_change(value)`: Callable that receives the new value.
/// - `on_release()`: Sent when the knob is released.
#[pyfunction]
#[pyo3(signature = (min, max, value, *, step=1.0, on_change=None, on_release=None, width=None,
    height=None, vertical=false, accent=None, bg=None, knob_color=None, border_color=None))]
#[allow(clippy::too_many_arguments)]
pub fn slider(
    py: Python<'_>,
    min: f32,
    max: f32,
    value: f32,
    step: f32,
    on_change: Any<'_>,
    on_release: Any<'_>,
    width: Any<'_>,
    height: Any<'_>,
    vertical: bool,
    accent: Any<'_>,
    bg: Any<'_>,
    knob_color: Any<'_>,
    border_color: Any<'_>,
) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::Slider {
            min,
            max,
            value,
            step,
            on_change: PyMsg::maybe(&on_change),
            on_release: PyMsg::maybe(&on_release),
            width: style::opt_length(&width)?,
            height: style::opt_length(&height)?,
            vertical,
            style: toggle_style(&accent, &bg, &border_color, &knob_color, &None)?,
        },
    )
}

/// A bar filled up to `value`, between `min` and `max`. `value=None` is for work whose end is not
/// known: a segment crosses the bar until there is a value (it moves by itself, without messages).
#[pyfunction]
#[pyo3(signature = (value=None, *, min=0.0, max=1.0, width=None, height=None, accent=None, bg=None, radius=2.0))]
#[allow(clippy::too_many_arguments)]
pub fn progress_bar(
    py: Python<'_>,
    value: Option<f32>,
    min: f32,
    max: f32,
    width: Any<'_>,
    height: Any<'_>,
    accent: Any<'_>,
    bg: Any<'_>,
    radius: f32,
) -> PyResult<Py<Widget>> {
    new(
        py,
        Kind::ProgressBar {
            min,
            max,
            value,
            width: style::opt_length(&width)?,
            height: style::opt_length(&height)?,
            style: toggle_style(&accent, &bg, &None, &None, &None)?,
            radius,
        },
    )
}

/// A code editor backed by iced's `text_editor`, with syntax highlighting and a gutter.
///
/// Editors are *uncontrolled*: `text` is only the initial value for a given `id`.
/// Use `Command.set_editor_text` to replace the contents later.
///
/// With `readonly=True` the text can be selected and copied but not changed.
///
/// Events:
/// - `on_change(text)`: Callable that receives the full text after each edit.
/// - `on_cursor(line, column)`: Callable that receives `(line, column)`, from 1.
/// - `on_scroll(info)`: Called on scroll.
/// - `on_zoom(step)`: Callable that receives `1`, `-1` or `0` for Ctrl+= / Ctrl+- / Ctrl+0 and
///   Ctrl+wheel.
/// - `on_action(name)`: Callable that receives the name of each editor action that runs (`"undo"`,
///   `"select_next"`…). Ctrl+click reports `"go_to_definition"` after moving the cursor.
/// - `on_paste()`: Called when Ctrl/Cmd+V (or Shift+Insert) is pressed, after the clipboard's text
///   (if it holds any) is pasted: a chat box reads an image from the clipboard with it.
/// - `on_hover(info)`: Called when the mouse rests on a word for `hover_delay` milliseconds, with
///   its `line`, `column`, `start` and `end` (1-based, byte columns) and where it is drawn (`x`,
///   `y`, `height`, relative to the editor); and with `None` when the mouse leaves it.
///
/// `sticky_scroll` pins up to that many headers of the blocks around the first visible line to
/// the top of the editor (0 turns it off); a click on one moves the cursor there.
///
/// `indent_guides` draws a guide at each level of indentation in these colors, taking turns by
/// depth (one color, or several for rainbow guides); the guide of the block around the cursor
/// takes the colors of `indent_guides_active`.
///
/// `diagnostics` lists problems as 1-based `(line, column, end_line, end_column, color)` with
/// exclusive ends, the most severe last: they get a wavy underline (unless
/// `diagnostic_underlines=False`) and marks on the minimap. Keys in `hover_keys` keep the hover
/// shown. `vim=True` edits like Vim (Normal, Insert and Visual modes; see `pyzed.ui.editor`).
///
/// Holding Ctrl (Cmd) over a name underlines it; Ctrl+click reports `"go_to_definition"`.
#[pyfunction]
#[pyo3(signature = (id, text="", *, language="txt", size=14.0, line_height=None, font=None,
    width=None, height=None, padding=None, syntax=None, bg=None, color=None, selection_color=None,
    placeholder=None, placeholder_color=None, gutter=true, gutter_color=None,
    gutter_active_color=None, gutter_width=None, markers=None, wrap=false, on_change=None,
    on_cursor=None, active_line=None, scrollbar_color=None, annotations=None, whitespace=None,
    tab_size=None, capture_keys=None, on_scroll=None, auto_close=false, folding=false,
    minimap=None, minimap_thumb=None, cursor_shape="bar", cursor_width=2.0, cursor_blink=true,
    cursor_color=None, on_zoom=None, on_action=None, on_paste=None, highlights=None,
    highlight_color=None, match_brackets=true, selection_highlight=true, keymap=None, scrollbar=true,
    readonly=false,
    hard_tabs=false, backspace_unindent=true, repeat_delay=None, repeat_rate=None, on_hover=None,
    hover_delay=500.0, sticky_scroll=0, indent_guides=None, indent_guides_active=None,
    diagnostics=None, diagnostic_underlines=true, hover_keys=None, vim=false))]
#[allow(clippy::too_many_arguments)]
pub fn code_editor(
    py: Python<'_>,
    id: &str,
    text: &str,
    language: &str,
    size: f32,
    line_height: Option<f32>,
    font: Option<&str>,
    width: Any<'_>,
    height: Any<'_>,
    padding: Any<'_>,
    syntax: Option<Bound<'_, PyDict>>,
    bg: Any<'_>,
    color: Any<'_>,
    selection_color: Any<'_>,
    placeholder: Option<String>,
    placeholder_color: Any<'_>,
    gutter: bool,
    gutter_color: Any<'_>,
    gutter_active_color: Any<'_>,
    gutter_width: Option<f32>,
    markers: Option<Bound<'_, PyDict>>,
    wrap: bool,
    on_change: Any<'_>,
    on_cursor: Any<'_>,
    active_line: Any<'_>,
    scrollbar_color: Any<'_>,
    annotations: Option<Bound<'_, PyDict>>,
    whitespace: Any<'_>,
    tab_size: Option<usize>,
    capture_keys: Option<Vec<String>>,
    on_scroll: Any<'_>,
    auto_close: bool,
    folding: bool,
    minimap: Option<f32>,
    minimap_thumb: Any<'_>,
    cursor_shape: &str,
    cursor_width: f32,
    cursor_blink: bool,
    cursor_color: Any<'_>,
    on_zoom: Any<'_>,
    on_action: Any<'_>,
    on_paste: Any<'_>,
    highlights: Option<Vec<crate::editor::TextRange>>,
    highlight_color: Any<'_>,
    match_brackets: bool,
    selection_highlight: bool,
    keymap: Option<Bound<'_, PyDict>>,
    scrollbar: bool,
    readonly: bool,
    hard_tabs: bool,
    backspace_unindent: bool,
    repeat_delay: Option<f32>,
    repeat_rate: Option<f32>,
    on_hover: Any<'_>,
    hover_delay: f32,
    sticky_scroll: usize,
    indent_guides: Option<Vec<Bound<'_, PyAny>>>,
    indent_guides_active: Option<Vec<Bound<'_, PyAny>>>,
    diagnostics: Option<Vec<Bound<'_, PyAny>>>,
    diagnostic_underlines: bool,
    hover_keys: Option<Vec<String>>,
    vim: bool,
) -> PyResult<Py<Widget>> {
    let colors = |list: Option<Vec<Bound<'_, PyAny>>>| -> PyResult<Vec<Color>> {
        list.unwrap_or_default().iter().map(style::color).collect()
    };
    // Held Backspace/Delete: kept after `repeat_delay` ms, then `repeat_rate` times a second.
    let key_repeat =
        (repeat_delay.is_some() || repeat_rate.is_some()).then(|| crate::editor::KeyRepeat {
            delay: std::time::Duration::from_secs_f32(
                repeat_delay.unwrap_or(0.0).max(0.0) / 1000.0,
            ),
            interval: match repeat_rate {
                Some(rate) if rate > 0.0 => std::time::Duration::from_secs_f32(1.0 / rate),
                _ => std::time::Duration::ZERO,
            },
        });
    let shape = crate::editor_widgets::CaretShape::parse(cursor_shape).ok_or_else(|| {
        pyo3::exceptions::PyValueError::new_err(format!(
            "cursor_shape must be \"bar\", \"block\", \"underline\" or \"hollow\", not {cursor_shape:?}"
        ))
    })?;
    // syntax: {"keyword": "#b477cf", "comment": ("#5d636f", "italic"), ...}
    let mut rules = Vec::new();
    if let Some(syntax) = syntax {
        for (scope, value) in syntax.iter() {
            let scope: String = scope.extract()?;
            let (color_value, flags) = match value.cast::<PyTuple>() {
                Ok(t) if t.len() == 2 => (t.get_item(0)?, t.get_item(1)?.extract::<String>()?),
                _ => (value.clone(), String::new()),
            };
            rules.push((
                scope,
                style::color(&color_value)?,
                flags.contains("italic"),
                flags.contains("bold"),
            ));
        }
    }
    let mut marker_list = Vec::new();
    if let Some(markers) = markers {
        for (line, value) in markers.iter() {
            marker_list.push((line.extract::<usize>()?, style::color(&value)?));
        }
    }
    // annotations: {3: "2 references", 7: ("undefined name", "#e06c75")}
    let mut annotation_list = Vec::new();
    if let Some(annotations) = annotations {
        for (line, value) in annotations.iter() {
            let (label, color) = match value.cast::<PyTuple>() {
                Ok(t) if t.len() == 2 => (
                    t.get_item(0)?.extract::<String>()?,
                    style::opt_color(&Some(t.get_item(1)?))?,
                ),
                _ => (value.extract::<String>()?, None),
            };
            annotation_list.push((line.extract::<usize>()?, label, color));
        }
    }
    // keymap: {"ctrl-shift-d": "duplicate_line_down", "ctrl-d": None}
    let mut bindings = Vec::new();
    if let Some(keymap) = keymap {
        for (keys, action) in keymap.iter() {
            let keys: String = keys.extract()?;
            let action: Option<String> = action.extract()?;
            bindings.push(
                crate::editor::keymap::KeyBinding::parse(&keys, action.as_deref())
                    .map_err(pyo3::exceptions::PyValueError::new_err)?,
            );
        }
    }
    // diagnostics: [(line, column, end_line, end_column, color), ...]
    let mut diagnostic_list = Vec::new();
    for item in diagnostics.unwrap_or_default() {
        let (line, column, end_line, end_column, color): (
            usize,
            usize,
            usize,
            usize,
            Bound<'_, PyAny>,
        ) = item.extract()?;
        diagnostic_list.push(((line, column, end_line, end_column), style::color(&color)?));
    }
    let hover_keys = hover_keys
        .unwrap_or_default()
        .iter()
        .flat_map(|keys| {
            keys.split_whitespace()
                .map(str::to_owned)
                .collect::<Vec<_>>()
        })
        .filter_map(|key| crate::editor::keymap::Keystroke::parse(&key))
        .collect();
    let font = style::font(Some(font.unwrap_or("mono")), &None, false)?.unwrap_or(Font::MONOSPACE);
    new(
        py,
        Kind::Editor(Box::new(EditorProps {
            id: Arc::from(id),
            text: text.to_owned(),
            language: language.to_owned(),
            size,
            line_height: line_height.unwrap_or((size * 1.6).round()),
            font,
            layout: Layout::new(&width, &height, &padding)?,
            syntax: rules,
            background: style::opt_color(&bg)?,
            text_color: style::opt_color(&color)?,
            selection_color: style::opt_color(&selection_color)?,
            placeholder,
            placeholder_color: style::opt_color(&placeholder_color)?,
            gutter,
            gutter_color: style::opt_color(&gutter_color)?,
            gutter_active_color: style::opt_color(&gutter_active_color)?,
            gutter_width,
            markers: marker_list,
            wrap,
            active_line: style::opt_color(&active_line)?,
            scrollbar_color: style::opt_color(&scrollbar_color)?,
            annotations: annotation_list,
            whitespace: style::opt_color(&whitespace)?,
            tab_size: tab_size.filter(|n| *n > 0),
            hard_tabs,
            backspace_unindent,
            key_repeat,
            capture_keys: capture_keys.unwrap_or_default(),
            on_scroll: PyMsg::maybe(&on_scroll),
            auto_close,
            folding,
            minimap: match minimap {
                Some(width) if width > 0.0 => Some(MinimapProps {
                    width,
                    thumb: style::opt_color(&minimap_thumb)?,
                }),
                _ => None,
            },
            cursor: CursorProps {
                shape,
                width: cursor_width,
                blink: cursor_blink,
                color: style::opt_color(&cursor_color)?,
            },
            on_zoom: PyMsg::maybe(&on_zoom),
            on_action: PyMsg::maybe(&on_action),
            on_paste: PyMsg::maybe(&on_paste),
            highlights: highlights.unwrap_or_default(),
            highlight_color: style::opt_color(&highlight_color)?,
            match_brackets,
            selection_highlight,
            keymap: bindings,
            scrollbar,
            readonly,
            on_change: PyMsg::maybe(&on_change),
            on_cursor: PyMsg::maybe(&on_cursor),
            on_hover: PyMsg::maybe(&on_hover),
            hover_delay: std::time::Duration::from_secs_f32(hover_delay.max(0.0) / 1000.0),
            sticky_scroll,
            indent_guides: colors(indent_guides)?,
            indent_guides_active: colors(indent_guides_active)?,
            diagnostics: diagnostic_list,
            diagnostic_underlines,
            hover_keys,
            vim,
        })),
    )
}

#[pyfunction]
#[pyo3(signature = (source, *, width=None, height=None, color=None, content_fit=None,
    opacity=1.0, rotation=0.0))]
#[allow(clippy::too_many_arguments)]
pub fn svg(
    py: Python<'_>,
    source: &Bound<'_, PyAny>,
    width: Any<'_>,
    height: Any<'_>,
    color: Any<'_>,
    content_fit: Option<&str>,
    opacity: f32,
    rotation: f32,
) -> PyResult<Py<Widget>> {
    let source = if let Ok(bytes) = source.cast::<pyo3::types::PyBytes>() {
        SvgSource::Bytes(bytes.as_bytes().to_vec())
    } else {
        let s: String = source.extract()?;
        if s.trim_start().starts_with('<') {
            SvgSource::Bytes(s.into_bytes())
        } else {
            SvgSource::Path(s)
        }
    };
    new(
        py,
        Kind::Svg {
            source,
            width: style::opt_length(&width)?,
            height: style::opt_length(&height)?,
            color: style::opt_color(&color)?,
            fit: match content_fit {
                None => None,
                Some("contain") => Some(iced::ContentFit::Contain),
                Some("cover") => Some(iced::ContentFit::Cover),
                Some("fill") => Some(iced::ContentFit::Fill),
                Some("none") => Some(iced::ContentFit::None),
                Some("scale-down" | "scale_down") => Some(iced::ContentFit::ScaleDown),
                Some(other) => {
                    return Err(PyValueError::new_err(format!(
                        "invalid content_fit {other:?}"
                    )));
                }
            },
            opacity,
            rotation,
        },
    )
}

pub fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<Widget>()?;
    m.add_function(wrap_pyfunction!(text, m)?)?;
    m.add_function(wrap_pyfunction!(column, m)?)?;
    m.add_function(wrap_pyfunction!(row, m)?)?;
    m.add_function(wrap_pyfunction!(container, m)?)?;
    m.add_function(wrap_pyfunction!(button, m)?)?;
    m.add_function(wrap_pyfunction!(text_input, m)?)?;
    m.add_function(wrap_pyfunction!(scrollable, m)?)?;
    m.add_function(wrap_pyfunction!(space, m)?)?;
    m.add_function(wrap_pyfunction!(rule, m)?)?;
    m.add_function(wrap_pyfunction!(mouse_area, m)?)?;
    m.add_function(wrap_pyfunction!(event_names, m)?)?;
    m.add_function(wrap_pyfunction!(stack, m)?)?;
    m.add_function(wrap_pyfunction!(opaque, m)?)?;
    m.add_function(wrap_pyfunction!(direction, m)?)?;
    m.add_function(wrap_pyfunction!(text_edit, m)?)?;
    m.add_function(wrap_pyfunction!(text_pick, m)?)?;
    m.add_function(wrap_pyfunction!(scrub, m)?)?;
    m.add_function(wrap_pyfunction!(board, m)?)?;
    m.add_function(wrap_pyfunction!(hover, m)?)?;
    m.add_function(wrap_pyfunction!(layer, m)?)?;
    m.add_function(wrap_pyfunction!(tooltip, m)?)?;
    m.add_function(wrap_pyfunction!(popup, m)?)?;
    m.add_function(wrap_pyfunction!(checkbox, m)?)?;
    m.add_function(wrap_pyfunction!(toggler, m)?)?;
    m.add_function(wrap_pyfunction!(slider, m)?)?;
    m.add_function(wrap_pyfunction!(progress_bar, m)?)?;
    m.add_function(wrap_pyfunction!(code_editor, m)?)?;
    m.add_function(wrap_pyfunction!(svg, m)?)?;
    Ok(())
}
