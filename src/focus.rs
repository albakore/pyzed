//! Keyboard focus: Tab and Shift+Tab move between the fields of a window.
//!
//! Iced 0.14 runs a widget operation over every open window as one tree, so its own
//! `focus_next` would jump from the last field of one window into another window.
//! `Scope` marks the root of each window's view and the operations here only count and move the
//! fields under the marker of the window where the key was pressed (and wrap around). They run
//! in two passes: `Survey` finds where the focus goes and `Apply` moves it there, scrolling the
//! field into view. While a dialog or a menu is open (`layer.rs`, `popup.rs`), only its fields
//! count.

use iced::Task;
use iced::advanced::layout::{self, Layout};
use iced::advanced::renderer;
use iced::advanced::widget::operation::{Focusable, Outcome};
use iced::advanced::widget::{self, Id, Operation, Tree, Widget};
use iced::advanced::{Clipboard, Shell, mouse, overlay};
use iced::{Color, Element, Event, Length, Rectangle, Size, Vector, window};
use pyo3::prelude::*;
use std::any::Any;
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering::Relaxed};

use crate::app::Message;
use crate::widget::PyMsg;

/// The marker a window's root reports to operations.
struct Marker(window::Id);

/// Reported around the content of a `focusable` with a `tab_index`: the fields inside come in
/// that place of the Tab order (`Start`) until the matching `End`.
enum TabGroup {
    Start(i32),
    End,
}

/// Wraps the root of a window's view so focus operations know which window they are in, or a
/// scrollable to tell them which way it measures. It takes no place of its own in the tree.
pub struct Scope<'a, Message, Theme, Renderer> {
    window: Option<window::Id>,
    anchored: (bool, bool),
    content: Element<'a, Message, Theme, Renderer>,
}

impl<'a, Message, Theme, Renderer> Scope<'a, Message, Theme, Renderer> {
    pub fn new(
        window: window::Id,
        content: impl Into<Element<'a, Message, Theme, Renderer>>,
    ) -> Self {
        Self {
            window: Some(window),
            anchored: (false, false),
            content: content.into(),
        }
    }

    /// A scrollable whose offset is measured from its end, across (`x`) or down (`y`).
    pub fn anchored(
        x: bool,
        y: bool,
        content: impl Into<Element<'a, Message, Theme, Renderer>>,
    ) -> Self {
        Self {
            window: None,
            anchored: (x, y),
            content: content.into(),
        }
    }
}

impl<Message, Theme, Renderer> Widget<Message, Theme, Renderer>
    for Scope<'_, Message, Theme, Renderer>
where
    Renderer: iced::advanced::Renderer,
{
    fn tag(&self) -> widget::tree::Tag {
        self.content.as_widget().tag()
    }

    fn state(&self) -> widget::tree::State {
        self.content.as_widget().state()
    }

    fn children(&self) -> Vec<Tree> {
        self.content.as_widget().children()
    }

    fn diff(&self, tree: &mut Tree) {
        self.content.as_widget().diff(tree);
    }

    fn adopt(&self, tree: &mut Tree) -> bool {
        self.content.as_widget().adopt(tree)
    }

    fn size(&self) -> Size<Length> {
        self.content.as_widget().size()
    }

    fn size_hint(&self) -> Size<Length> {
        self.content.as_widget().size_hint()
    }

    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        self.content.as_widget_mut().layout(tree, renderer, limits)
    }

    fn operate(
        &mut self,
        tree: &mut Tree,
        layout: Layout<'_>,
        renderer: &Renderer,
        operation: &mut dyn widget::Operation,
    ) {
        match self.window {
            Some(window) => operation.custom(None, layout.bounds(), &mut Marker(window)),
            None => {
                let (x, y) = self.anchored;
                operation.custom(None, layout.bounds(), &mut Note::Anchored(x, y));
            }
        }
        self.content
            .as_widget_mut()
            .operate(tree, layout, renderer, operation);
    }

    fn update(
        &mut self,
        tree: &mut Tree,
        event: &Event,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        renderer: &Renderer,
        clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
        viewport: &Rectangle,
    ) {
        if self.window.is_some() {
            note_input(event);
        }
        self.content.as_widget_mut().update(
            tree, event, layout, cursor, renderer, clipboard, shell, viewport,
        );
    }

    fn mouse_interaction(
        &self,
        tree: &Tree,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
        renderer: &Renderer,
    ) -> mouse::Interaction {
        self.content
            .as_widget()
            .mouse_interaction(tree, layout, cursor, viewport, renderer)
    }

    fn draw(
        &self,
        tree: &Tree,
        renderer: &mut Renderer,
        theme: &Theme,
        style: &renderer::Style,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
    ) {
        self.content
            .as_widget()
            .draw(tree, renderer, theme, style, layout, cursor, viewport);
    }

    fn overlay<'b>(
        &'b mut self,
        tree: &'b mut Tree,
        layout: Layout<'b>,
        renderer: &Renderer,
        viewport: &Rectangle,
        translation: Vector,
    ) -> Option<overlay::Element<'b, Message, Theme, Renderer>> {
        self.content
            .as_widget_mut()
            .overlay(tree, layout, renderer, viewport, translation)
    }
}

impl<'a, Message, Theme, Renderer> From<Scope<'a, Message, Theme, Renderer>>
    for Element<'a, Message, Theme, Renderer>
where
    Message: 'a,
    Theme: 'a,
    Renderer: iced::advanced::Renderer + 'a,
{
    fn from(scope: Scope<'a, Message, Theme, Renderer>) -> Self {
        Element::new(scope)
    }
}

/// Whether `state` is the marker of a window root, and whether it is `window`.
fn entered(state: &dyn Any, window: window::Id) -> Option<bool> {
    state
        .downcast_ref::<Marker>()
        .map(|marker| marker.0 == window)
}

/// Whether the user last pressed a key (and not a mouse button): the focus ring shows then, like
/// a browser's `:focus-visible`. Until the first press it does.
static KEYBOARD: AtomicBool = AtomicBool::new(true);
/// How many times an operation moved the focus (Tab, the arrows, `Command.focus`...).
static MOVES: AtomicU64 = AtomicU64::new(0);

/// Remembers whether the keyboard or a pointer was used last (see `KEYBOARD`).
pub fn note_input(event: &Event) {
    use iced::keyboard::{Event::KeyPressed, Key, key::Named};
    match event {
        Event::Keyboard(KeyPressed { key, .. })
            if !matches!(
                key,
                Key::Named(Named::Shift | Named::Control | Named::Alt | Named::Super | Named::Meta)
            ) =>
        {
            KEYBOARD.store(true, Relaxed);
        }
        Event::Mouse(mouse::Event::ButtonPressed(_))
        | Event::Touch(iced::touch::Event::FingerPressed { .. }) => {
            KEYBOARD.store(false, Relaxed);
        }
        _ => {}
    }
}

/// Whether the keyboard was used last, so the focus shows.
pub fn from_keyboard() -> bool {
    KEYBOARD.load(Relaxed)
}

/// How many times an operation moved the focus so far: a widget that compares it knows that
/// something else may have the focus now.
pub fn moves() -> u64 {
    MOVES.load(Relaxed)
}

/// Looks for the focused field in a part of the view.
#[derive(Default)]
struct Within(bool);

impl Operation for Within {
    fn traverse(&mut self, operate: &mut dyn FnMut(&mut dyn Operation)) {
        if !self.0 {
            operate(self);
        }
    }

    fn focusable(&mut self, _id: Option<&Id>, _bounds: Rectangle, state: &mut dyn Focusable) {
        self.0 |= state.is_focused();
    }
}

/// Whether a field inside `content` has the keyboard focus.
pub fn within<Message, Theme, Renderer>(
    content: &mut Element<'_, Message, Theme, Renderer>,
    tree: &mut Tree,
    layout: Layout<'_>,
    renderer: &Renderer,
) -> bool
where
    Renderer: iced::advanced::Renderer,
{
    let mut within = Within::default();
    content
        .as_widget_mut()
        .operate(tree, layout, renderer, &mut within);
    within.0
}

/// Whether an area has the focus, for `.on(focus=..., blur=..., key_down=...)` and styles that
/// follow it: a field inside has it (after a click, Tab or `Command.focus`) or, in an area
/// without fields, the last press was there.
#[derive(Debug, Default, Clone, Copy)]
pub struct Follow {
    pub on: bool,
    within: bool,
    moves: u64,
}

impl Follow {
    /// A button was pressed, `over` the area or not. Returns whether that changed the focus.
    pub fn press(&mut self, over: bool) -> bool {
        let changed = self.on != over;
        *self = Self {
            on: over,
            within: false,
            moves: moves(),
        };
        changed
    }

    /// Something else happened, and a field `within` the area has the focus or not. Returns
    /// whether that changed the focus.
    pub fn follow(&mut self, within: bool) -> bool {
        // It left the field it was in, or went to another one.
        let gone = self.within || self.moves != moves();
        let on = within || self.on && !gone;
        let changed = self.on != on;
        *self = Self {
            on,
            within,
            moves: moves(),
        };
        changed
    }
}

/// What a widget tells the focus operations (`Operation::custom`) before or around its fields.
pub enum Note {
    /// The next focusable is a button: Tab skips it with `App.tab_focus = "fields"`, and a dialog
    /// that opens looks for a field first.
    Button,
    /// The fields up to the matching `TrapEnd` belong to a dialog or a menu that is open: while
    /// it is, Tab stays among them.
    TrapStart,
    TrapEnd,
    /// The fields up to the matching `GroupEnd` are one stop of the Tab key, which enters at the
    /// one with this index: the arrows move among them (`pz.focus_group`).
    GroupStart(usize),
    GroupEnd,
    /// The next scrollable measures its offset from the end, on each axis.
    Anchored(bool, bool),
    /// The place `id` asks to be scrolled into view, and with `focus` its first field gets the
    /// focus (`pz.scroll_into_view`, `pz.autofocus`).
    Seek {
        id: u64,
        focus: bool,
    },
}

/// A scrollable the operation went through: what it takes to bring something inside into view.
#[derive(Debug, Clone)]
struct Frame {
    /// Its place among the scrollables of the view.
    index: usize,
    parent: Option<usize>,
    bounds: Rectangle,
    translation: Vector,
    anchored: (bool, bool),
}

/// The id of the fields that can't be edited: Tab skips them.
pub const INERT: Id = Id::new("pyzed-inert");

#[derive(Debug, Clone, Copy)]
struct Field {
    /// Its `tab_index` (`i32::MAX`: none, after the rest).
    key: i32,
    /// The open dialog it is in (0: none).
    trap: usize,
    /// The group it is in (`None`: it is a stop of its own), in `Survey::stops`.
    stop: Option<usize>,
    button: bool,
    inert: bool,
    bounds: Rectangle,
    /// The scrollable it is in, in `Survey::frames`.
    frame: Option<usize>,
}

/// Where the focus goes.
#[derive(Debug, Clone)]
enum Goal {
    /// The next (or previous) field; without the buttons with `fields`.
    Next { forward: bool, fields: bool },
    /// The nearest field in a direction.
    Toward(Direction),
    /// The field with this id. No such field: nothing keeps the focus.
    Id(Id),
    /// The first field of what asked for it (`Note::Seek`).
    Seek(u64),
    /// Nowhere: only the focused field is brought into view.
    Stay,
}

/// First pass: the fields of a window (or of all of them), in tree order, with their place in the
/// Tab order, the dialog they are in and the scrollables around them.
struct Survey {
    window: Option<window::Id>,
    goal: Goal,
    inside: bool,
    focused: Option<usize>,
    fields: Vec<Field>,
    /// The `tab_index` groups the operation is in, innermost last.
    groups: Vec<i32>,
    traps: Vec<usize>,
    opened: usize,
    /// The groups with one Tab stop: their first field and the one Tab enters at.
    stops: Vec<(usize, usize)>,
    stop: Option<usize>,
    frames: Vec<Frame>,
    frame: Option<usize>,
    /// The scrollable just reported, until the operation goes into its content.
    pending: Option<Frame>,
    scrollables: usize,
    anchored: (bool, bool),
    button: bool,
    /// What `Goal::Seek` found: its bounds and scrollable, and its first field (`None` if it
    /// only wants to be seen).
    found: Option<(Rectangle, Option<usize>, Option<usize>)>,
    /// The first field that asks for the focus when it appears (`pz.autofocus`).
    wanted: Option<usize>,
}

impl Survey {
    fn new(window: Option<window::Id>, goal: Goal) -> Self {
        Self {
            window,
            goal,
            inside: window.is_none(),
            focused: None,
            fields: Vec::new(),
            groups: Vec::new(),
            traps: Vec::new(),
            opened: 0,
            stops: Vec::new(),
            stop: None,
            frames: Vec::new(),
            frame: None,
            pending: None,
            scrollables: 0,
            anchored: (false, false),
            button: false,
            found: None,
            wanted: None,
        }
    }

    /// The fields the focus can move to: the ones of the last dialog opened, if there is one.
    fn reachable(&self, buttons: bool) -> Vec<usize> {
        (0..self.fields.len())
            .filter(|&i| {
                let field = &self.fields[i];
                field.trap == self.opened && !field.inert && (buttons || !field.button)
            })
            .collect()
    }

    /// The field the focus lands on when it goes to `field`: in a group, the one Tab enters at.
    fn landing(&self, field: usize) -> usize {
        let Some(stop) = self.fields.get(field).and_then(|f| f.stop) else {
            return field;
        };
        let (first, entry) = self.stops[stop];
        let last = (first..self.fields.len())
            .take_while(|&i| self.fields[i].stop == Some(stop))
            .last()
            .unwrap_or(first);
        (first + entry).min(last)
    }

    /// The fields Tab stops at: of each group, the one with the focus or the one it enters at.
    fn tab_stops(&self, buttons: bool) -> Vec<usize> {
        let mut list = self.reachable(buttons);
        list.retain(|&i| {
            let Some(stop) = self.fields[i].stop else {
                return true;
            };
            match self.focused {
                Some(focused) if self.fields[focused].stop == Some(stop) => i == focused,
                _ => i == self.landing(i),
            }
        });
        list
    }

    /// Where a field is on the screen: its bounds without the scrolling around it.
    fn on_screen(&self, field: &Field) -> Rectangle {
        let mut bounds = field.bounds;
        let mut at = field.frame;
        while let Some(frame) = at.and_then(|i| self.frames.get(i)) {
            bounds = bounds - frame.translation;
            at = frame.parent;
        }
        bounds
    }

    fn target(&self) -> Option<usize> {
        let pick = |list: &[usize], at: Option<usize>| at.map(|i| list[i]);
        let rank = |list: &[usize]| self.focused.and_then(|f| list.iter().position(|&i| i == f));
        match &self.goal {
            Goal::Next { forward, fields } => {
                let list = self.tab_stops(!fields);
                let keys: Vec<i32> = list.iter().map(|&i| self.fields[i].key).collect();
                let at = (!list.is_empty()).then(|| tab_target(&keys, rank(&list), *forward));
                pick(&list, at)
            }
            Goal::Toward(direction) => {
                let list = self.reachable(true);
                let bounds: Vec<Rectangle> = list
                    .iter()
                    .map(|&i| self.on_screen(&self.fields[i]))
                    .collect();
                pick(&list, direction_target(&bounds, rank(&list), *direction))
            }
            Goal::Id(_) => self.found.and_then(|(_, _, field)| field),
            Goal::Seek(_) => self
                .found
                .and_then(|(_, _, field)| field)
                .map(|field| self.landing(field)),
            Goal::Stay => self.focused,
        }
    }
}

impl Operation for Survey {
    fn traverse(&mut self, operate: &mut dyn FnMut(&mut dyn Operation)) {
        match self.pending.take() {
            Some(frame) => {
                self.frames.push(frame);
                let outer = self.frame.replace(self.frames.len() - 1);
                operate(self);
                self.frame = outer;
            }
            None => operate(self),
        }
    }

    fn container(&mut self, _id: Option<&Id>, _bounds: Rectangle) {
        self.pending = None;
    }

    fn scrollable(
        &mut self,
        _id: Option<&Id>,
        bounds: Rectangle,
        _content_bounds: Rectangle,
        translation: Vector,
        _state: &mut dyn widget::operation::Scrollable,
    ) {
        self.pending = Some(Frame {
            index: self.scrollables,
            parent: self.frame,
            bounds,
            translation,
            anchored: std::mem::take(&mut self.anchored),
        });
        self.scrollables += 1;
    }

    fn custom(&mut self, _id: Option<&Id>, bounds: Rectangle, state: &mut dyn Any) {
        self.pending = None;
        if let Some(window) = self.window
            && let Some(inside) = entered(state, window)
        {
            self.inside = inside;
            self.groups.clear();
            self.traps.clear();
        }
        if !self.inside {
            return;
        }
        match state.downcast_ref::<TabGroup>() {
            Some(TabGroup::Start(index)) => self.groups.push(*index),
            Some(TabGroup::End) => {
                self.groups.pop();
            }
            None => {}
        }
        match state.downcast_ref::<Note>() {
            Some(Note::Button) => self.button = true,
            Some(Note::TrapStart) => {
                self.opened += 1;
                self.traps.push(self.opened);
            }
            Some(Note::TrapEnd) => {
                self.traps.pop();
            }
            Some(Note::GroupStart(entry)) => {
                self.stops.push((self.fields.len(), *entry));
                self.stop = Some(self.stops.len() - 1);
            }
            Some(Note::GroupEnd) => self.stop = None,
            Some(Note::Anchored(x, y)) => self.anchored = (*x, *y),
            Some(Note::Seek { id, focus }) => {
                if *focus {
                    self.wanted.get_or_insert(self.fields.len());
                }
                if matches!(self.goal, Goal::Seek(wanted) if wanted == *id) {
                    let first = focus.then_some(self.fields.len());
                    self.found = Some((bounds, self.frame, first));
                }
            }
            None => {}
        }
    }

    fn focusable(&mut self, id: Option<&Id>, bounds: Rectangle, state: &mut dyn Focusable) {
        self.pending = None;
        let button = std::mem::take(&mut self.button);
        if !self.inside {
            return;
        }
        let here = self.fields.len();
        if state.is_focused() {
            self.focused = Some(here);
        }
        if let (Goal::Id(wanted), Some(id), None) = (&self.goal, id, &self.found)
            && wanted == id
        {
            self.found = Some((bounds, self.frame, Some(here)));
        }
        self.fields.push(Field {
            key: self.groups.last().copied().unwrap_or(i32::MAX),
            trap: self.traps.last().copied().unwrap_or(0),
            stop: self.stop,
            button,
            inert: id == Some(&INERT),
            bounds,
            frame: self.frame,
        });
    }

    fn finish(&self) -> Outcome<()> {
        let target = self.target().filter(|&target| target < self.fields.len());
        let place = match (target, &self.goal, self.found) {
            (Some(target), ..) => {
                let field = &self.fields[target];
                Some((field.bounds, field.frame))
            }
            (None, Goal::Seek(_), Some((bounds, frame, _))) => Some((bounds, frame)),
            _ => None,
        };
        let focus = match (&self.goal, target) {
            (Goal::Stay, _) => None,
            (Goal::Id(_), None) => Some(usize::MAX),
            (_, target) => target,
        };
        let scrolls = place
            .map(|(bounds, frame)| reveal(bounds, frame, &self.frames))
            .unwrap_or_default();
        if focus.is_none() && scrolls.is_empty() {
            return Outcome::None;
        }
        Outcome::Chain(Box::new(Apply {
            window: self.window,
            inside: self.window.is_none(),
            focus,
            fields: 0,
            scrolls,
            scrollables: 0,
        }))
    }
}

/// How far each scrollable around `bounds` has to move to show it, as `(scrollable, offset)`.
fn reveal(bounds: Rectangle, frame: Option<usize>, frames: &[Frame]) -> Vec<(usize, Vector)> {
    let mut out = Vec::new();
    let mut shown = bounds;
    let mut at = frame;
    while let Some(frame) = at.and_then(|i| frames.get(i)) {
        let inside = shown - frame.translation;
        let view = frame.bounds;
        let delta = Vector::new(
            nudge(inside.x, inside.width, view.x, view.width),
            nudge(inside.y, inside.height, view.y, view.height),
        );
        if delta != Vector::ZERO {
            let sign = |anchored: bool| if anchored { -1.0 } else { 1.0 };
            out.push((
                frame.index,
                Vector::new(
                    delta.x * sign(frame.anchored.0),
                    delta.y * sign(frame.anchored.1),
                ),
            ));
        }
        shown = inside - delta;
        at = frame.parent;
    }
    out
}

/// How far to scroll so that `length` at `start` is inside the view (`from`, `span`), with some
/// room around it.
fn nudge(start: f32, length: f32, from: f32, span: f32) -> f32 {
    let room = ((span - length) / 2.0).clamp(0.0, 8.0);
    let (end, to) = (start + length, from + span);
    if start >= from && end <= to || start <= from && end >= to {
        0.0
    } else if start < from || length > span {
        start - from - room
    } else {
        end - to + room
    }
}

/// Second pass: focuses the target field and unfocuses the rest, and scrolls it into view.
struct Apply {
    window: Option<window::Id>,
    inside: bool,
    /// The field that gets the focus (`None`: leave the focus alone).
    focus: Option<usize>,
    fields: usize,
    scrolls: Vec<(usize, Vector)>,
    scrollables: usize,
}

impl Operation for Apply {
    fn traverse(&mut self, operate: &mut dyn FnMut(&mut dyn Operation)) {
        operate(self);
    }

    fn custom(&mut self, _id: Option<&Id>, _bounds: Rectangle, state: &mut dyn Any) {
        if let Some(window) = self.window
            && let Some(inside) = entered(state, window)
        {
            self.inside = inside;
        }
    }

    fn scrollable(
        &mut self,
        _id: Option<&Id>,
        bounds: Rectangle,
        content_bounds: Rectangle,
        _translation: Vector,
        state: &mut dyn widget::operation::Scrollable,
    ) {
        if let Some((_, delta)) = self
            .scrolls
            .iter()
            .find(|(index, _)| *index == self.scrollables)
        {
            let offset = widget::operation::scrollable::AbsoluteOffset {
                x: delta.x,
                y: delta.y,
            };
            state.scroll_by(offset, bounds, content_bounds);
        }
        self.scrollables += 1;
    }

    fn focusable(&mut self, _id: Option<&Id>, _bounds: Rectangle, state: &mut dyn Focusable) {
        let Some(target) = self.focus.filter(|_| self.inside) else {
            return;
        };
        if self.fields == target {
            state.focus();
        } else {
            state.unfocus();
        }
        self.fields += 1;
    }

    fn finish(&self) -> Outcome<()> {
        if self.focus.is_some() {
            MOVES.fetch_add(1, Relaxed);
        }
        Outcome::None
    }
}

/// Runs a focus operation, then draws the windows again: an operation asks for no frame itself.
fn run(survey: Survey) -> Task<Message> {
    iced::advanced::widget::operate::<()>(survey)
        .discard()
        .chain(Task::done(Message::Noop))
}

/// Runs a focus operation right away in a part of the view (a menu that moves its own focus).
fn run_in<Theme, Renderer>(
    survey: &Survey,
    focus: usize,
    content: &mut Element<'_, Message, Theme, Renderer>,
    tree: &mut Tree,
    layout: Layout<'_>,
    renderer: &Renderer,
) where
    Renderer: iced::advanced::Renderer,
{
    let scrolls = survey
        .fields
        .get(focus)
        .map(|field| reveal(field.bounds, field.frame, &survey.frames))
        .unwrap_or_default();
    let mut apply = Apply {
        window: None,
        inside: true,
        focus: Some(focus),
        fields: 0,
        scrolls,
        scrollables: 0,
    };
    content
        .as_widget_mut()
        .operate(tree, layout, renderer, &mut apply);
    MOVES.fetch_add(1, Relaxed);
}

/// The field that gets the focus: the next (or previous) one, wrapping around; the first
/// (or last) one when nothing is focused.
pub fn next_index(focused: Option<usize>, total: usize, forward: bool) -> usize {
    match (focused, forward) {
        (None, true) => 0,
        (None, false) => total - 1,
        (Some(i), true) => (i + 1) % total,
        (Some(i), false) => (i + total - 1) % total,
    }
}

/// The tree position of the field that gets the focus: the fields go in the order of their
/// `tab_index` (`keys`), the ones with the same index (or none) in tree order.
pub fn tab_target(keys: &[i32], focused: Option<usize>, forward: bool) -> usize {
    let mut order: Vec<usize> = (0..keys.len()).collect();
    order.sort_by_key(|&i| (keys[i], i));
    let rank = focused.and_then(|f| order.iter().position(|&i| i == f));
    order[next_index(rank, keys.len(), forward)]
}

/// Moves the focus to the next (`forward`) or previous field of `window`; with `fields` it skips
/// the buttons.
pub fn cycle(window: window::Id, forward: bool, fields: bool) -> Task<Message> {
    run(Survey::new(Some(window), Goal::Next { forward, fields }))
}

/// Focuses the field `id`, in any window, and scrolls it into view (`Command.focus`).
pub fn focus(id: impl Into<Id>) -> Task<Message> {
    run(Survey::new(None, Goal::Id(id.into())))
}

/// Brings what asked for it with this id into view (`Note::Seek`), and focuses it if it wants to.
/// With `FOCUSED`, the field that has the focus.
pub fn seek(id: u64) -> Task<Message> {
    let goal = if id == FOCUSED {
        Goal::Stay
    } else {
        Goal::Seek(id)
    };
    run(Survey::new(None, goal))
}

/// For `seek`: whatever has the focus.
const FOCUSED: u64 = 0;

/// A direction for the arrow keys and `Command.focus_direction` (TV remotes, rotary knobs).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Direction {
    Up,
    Down,
    Left,
    Right,
}

impl Direction {
    pub fn parse(name: &str) -> Option<Self> {
        Some(match name {
            "up" => Self::Up,
            "down" => Self::Down,
            "left" => Self::Left,
            "right" => Self::Right,
            _ => return None,
        })
    }
}

/// The field nearest to the focused one in `direction`, by position on the screen: the gap
/// along the direction plus twice the offset across it, so fields in line win. Nothing
/// focused: the first field going down or right, the last going up or left. `None` when no
/// field lies that way.
pub fn direction_target(
    bounds: &[Rectangle],
    focused: Option<usize>,
    direction: Direction,
) -> Option<usize> {
    if bounds.is_empty() {
        return None;
    }
    let Some(current) = focused.and_then(|i| bounds.get(i).map(|b| (i, *b))) else {
        return Some(match direction {
            Direction::Down | Direction::Right => 0,
            Direction::Up | Direction::Left => bounds.len() - 1,
        });
    };
    let (index, from) = current;
    let center = from.center();
    let overlap = |a0: f32, a1: f32, b0: f32, b1: f32| (a1.min(b1) - a0.max(b0)).max(0.0);
    bounds
        .iter()
        .enumerate()
        .filter(|(i, _)| *i != index)
        .filter_map(|(i, to)| {
            let c = to.center();
            let (ahead, gap, across, shared) = match direction {
                Direction::Right => (
                    c.x > center.x + 0.5,
                    to.x - (from.x + from.width),
                    (c.y - center.y).abs(),
                    overlap(from.y, from.y + from.height, to.y, to.y + to.height),
                ),
                Direction::Left => (
                    c.x < center.x - 0.5,
                    from.x - (to.x + to.width),
                    (c.y - center.y).abs(),
                    overlap(from.y, from.y + from.height, to.y, to.y + to.height),
                ),
                Direction::Down => (
                    c.y > center.y + 0.5,
                    to.y - (from.y + from.height),
                    (c.x - center.x).abs(),
                    overlap(from.x, from.x + from.width, to.x, to.x + to.width),
                ),
                Direction::Up => (
                    c.y < center.y - 0.5,
                    from.y - (to.y + to.height),
                    (c.x - center.x).abs(),
                    overlap(from.x, from.x + from.width, to.x, to.x + to.width),
                ),
            };
            ahead.then(|| {
                let across = if shared > 0.0 { 0.0 } else { across };
                (i, gap.max(0.0) + 2.0 * across)
            })
        })
        .min_by(|a, b| a.1.total_cmp(&b.1))
        .map(|(i, _)| i)
}

/// Moves the focus of `window` to the nearest field in `direction` (arrow keys, remotes).
pub fn step(window: window::Id, direction: Direction) -> Task<Message> {
    run(Survey::new(Some(window), Goal::Toward(direction)))
}

/// A control that can have the keyboard focus (`pz.focusable`): a click or Tab gives it the
/// focus, and while it has it the keys in `keys` go to `on_key(combo)` instead of the rest of
/// the app. A ring is drawn around it once the keyboard is used on it, like a browser's
/// `:focus-visible`.
///
/// Every button is one too: Tab (not a click) focuses it, and Space or Enter press it.
pub struct KeyFocus<'a> {
    content: Element<'a, Message>,
    id: Option<Id>,
    keys: Arc<[String]>,
    on_key: Option<PyMsg>,
    /// What Space and Enter send: this is a button.
    press: Option<Message>,
    button: bool,
    /// Sent by Escape while it has the focus, or in an open dialog (`active`).
    escape: Option<PyMsg>,
    active: bool,
    ring: Ring,
    radius: iced::border::Radius,
    offset: f32,
    tab_index: Option<i32>,
}

/// How the keyboard focus shows.
#[derive(Debug, Clone, Copy, Default, PartialEq)]
pub enum Ring {
    /// Not at all: the content shows it.
    #[default]
    None,
    /// A line around the control in the theme's accent color.
    Theme,
    Line(Color),
    /// A background behind the content (menu items).
    Fill(Color),
    /// That background and a line inside the edges, for rows that touch each other.
    Row(Color, Color),
}

/// The accent color, lighter or darker if it is hard to see on the window's background (WCAG asks
/// for a contrast of 3 to 1).
fn ring_color(palette: iced::theme::Palette) -> Color {
    let towards = if palette.background.relative_luminance() < 0.5 {
        Color::WHITE
    } else {
        Color::BLACK
    };
    let mut color = palette.primary;
    for _ in 0..4 {
        if color.relative_contrast(palette.background) >= 3.0 {
            break;
        }
        color = Color::from_rgb(
            color.r + (towards.r - color.r) * 0.2,
            color.g + (towards.g - color.g) * 0.2,
            color.b + (towards.b - color.b) * 0.2,
        );
    }
    color
}

#[derive(Default)]
struct KeyState {
    focused: bool,
    /// Whether the ring shows: focus from the keyboard, or keys used since the click.
    visible: bool,
}

impl Focusable for KeyState {
    fn is_focused(&self) -> bool {
        self.focused
    }

    fn focus(&mut self) {
        self.focused = true;
        self.visible = KEYBOARD.load(Relaxed);
    }

    fn unfocus(&mut self) {
        self.focused = false;
        self.visible = false;
    }
}

impl<'a> KeyFocus<'a> {
    pub fn new(content: Element<'a, Message>, props: &FocusProps, active: bool) -> Self {
        Self {
            content,
            id: props.id.clone().map(Id::from),
            keys: props.keys.clone(),
            on_key: props.on_key.clone(),
            press: None,
            button: false,
            escape: props.on_escape.clone(),
            active,
            ring: props.ring.map_or(Ring::None, Ring::Line),
            radius: props.radius.into(),
            offset: props.offset,
            tab_index: props.tab_index,
        }
    }

    /// A button: `press` is what a click sends (`None`: disabled, it can't have the focus).
    pub fn button(
        content: Element<'a, Message>,
        press: Option<Message>,
        id: Option<String>,
        ring: Ring,
        radius: iced::border::Radius,
    ) -> Self {
        Self {
            content,
            id: id.map(Id::from),
            keys: Arc::from([]),
            on_key: None,
            press,
            button: true,
            escape: None,
            active: false,
            ring,
            radius,
            offset: 2.0,
            tab_index: None,
        }
    }

    fn takes(&self, combo: &str) -> bool {
        self.keys.iter().any(|k| k == combo || k == "*")
    }

    fn enabled(&self) -> bool {
        self.on_key.is_some() || self.press.is_some()
    }
}

type Rend = iced::Renderer;

impl Widget<Message, iced::Theme, Rend> for KeyFocus<'_> {
    fn tag(&self) -> widget::tree::Tag {
        widget::tree::Tag::of::<KeyState>()
    }

    fn state(&self) -> widget::tree::State {
        widget::tree::State::new(KeyState::default())
    }

    fn children(&self) -> Vec<Tree> {
        vec![Tree::new(&self.content)]
    }

    fn diff(&self, tree: &mut Tree) {
        tree.diff_children(std::slice::from_ref(&self.content));
    }

    fn size(&self) -> Size<Length> {
        self.content.as_widget().size()
    }

    fn size_hint(&self) -> Size<Length> {
        self.content.as_widget().size_hint()
    }

    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &Rend,
        limits: &layout::Limits,
    ) -> layout::Node {
        self.content
            .as_widget_mut()
            .layout(&mut tree.children[0], renderer, limits)
    }

    fn operate(
        &mut self,
        tree: &mut Tree,
        layout: Layout<'_>,
        renderer: &Rend,
        operation: &mut dyn Operation,
    ) {
        if let Some(index) = self.tab_index {
            operation.custom(None, layout.bounds(), &mut TabGroup::Start(index));
        }
        if self.enabled() {
            let state = tree.state.downcast_mut::<KeyState>();
            if self.button {
                operation.custom(None, layout.bounds(), &mut Note::Button);
            }
            operation.focusable(self.id.as_ref(), layout.bounds(), state);
        }
        self.content
            .as_widget_mut()
            .operate(&mut tree.children[0], layout, renderer, operation);
        if self.tab_index.is_some() {
            operation.custom(None, layout.bounds(), &mut TabGroup::End);
        }
    }

    fn update(
        &mut self,
        tree: &mut Tree,
        event: &Event,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        renderer: &Rend,
        clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
        viewport: &Rectangle,
    ) {
        use iced::keyboard::{Event::KeyPressed, Key, key::Named};
        let enabled = self.enabled();
        let state = tree.state.downcast_mut::<KeyState>();
        if state.focused && !enabled {
            state.unfocus();
        }
        if let Event::Keyboard(KeyPressed {
            key,
            modifiers,
            repeat,
            ..
        }) = event
            && state.focused
        {
            if let Some(on_key) = &self.on_key
                && let Some(combo) = crate::app::key_combo(key, *modifiers)
                && self.takes(&combo)
            {
                state.visible = true;
                shell.publish(Message::Input(on_key.clone(), combo));
                crate::app::claim_key(key);
                shell.capture_event();
                shell.request_redraw();
                return;
            }
            if let Some(press) = &self.press
                && matches!(key, Key::Named(Named::Space | Named::Enter))
                && modifiers.is_empty()
            {
                state.visible = true;
                if !repeat {
                    shell.publish(press.clone());
                }
                crate::app::claim_key(key);
                shell.capture_event();
                shell.request_redraw();
                return;
            }
        }
        if let Event::Mouse(mouse::Event::ButtonPressed(_))
        | Event::Touch(iced::touch::Event::FingerPressed { .. }) = event
        {
            // A click presses a button without giving it the focus, so the keys of the app keep
            // working after it.
            let focus = !self.button && cursor.is_over(layout.bounds());
            if focus != state.focused && enabled {
                state.focused = focus;
                state.visible = false;
                shell.request_redraw();
            }
        }
        // Whether the focus is inside has to be asked before the content hears the key: a text
        // field drops the focus with Escape.
        let escape = self.escape.as_ref().filter(|_| {
            matches!(
                event,
                Event::Keyboard(KeyPressed {
                    key: Key::Named(Named::Escape),
                    ..
                })
            )
        });
        let escape = escape.filter(|_| {
            self.active || within(&mut self.content, &mut tree.children[0], layout, renderer)
        });
        self.content.as_widget_mut().update(
            &mut tree.children[0],
            event,
            layout,
            cursor,
            renderer,
            clipboard,
            shell,
            viewport,
        );
        if let Some(escape) = escape
            && !crate::app::is_claimed(&Key::Named(Named::Escape))
        {
            shell.publish(Message::Py(escape.clone()));
            crate::app::claim_key(&Key::Named(Named::Escape));
            shell.capture_event();
        }
    }

    fn mouse_interaction(
        &self,
        tree: &Tree,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
        renderer: &Rend,
    ) -> mouse::Interaction {
        self.content.as_widget().mouse_interaction(
            &tree.children[0],
            layout,
            cursor,
            viewport,
            renderer,
        )
    }

    fn draw(
        &self,
        tree: &Tree,
        renderer: &mut Rend,
        theme: &iced::Theme,
        style: &renderer::Style,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
    ) {
        use iced::advanced::Renderer as _;
        let state = tree.state.downcast_ref::<KeyState>();
        let ring = if state.focused && state.visible {
            self.ring
        } else {
            Ring::None
        };
        if let Ring::Fill(color) | Ring::Row(color, _) = ring {
            renderer.fill_quad(
                renderer::Quad {
                    bounds: layout.bounds(),
                    border: iced::border::rounded(self.radius),
                    ..renderer::Quad::default()
                },
                iced::Background::Color(crate::animation::fade(color)),
            );
        }
        self.content.as_widget().draw(
            &tree.children[0],
            renderer,
            theme,
            style,
            layout,
            cursor,
            viewport,
        );
        let (color, offset) = match ring {
            Ring::Theme => (ring_color(theme.palette()), self.offset),
            Ring::Line(color) => (color, self.offset),
            Ring::Row(_, color) => (color, 0.0),
            Ring::None | Ring::Fill(_) => return,
        };
        let grow = |radius: f32| radius + offset;
        renderer.fill_quad(
            renderer::Quad {
                bounds: layout.bounds().expand(offset),
                border: iced::Border {
                    color: crate::animation::fade(color),
                    width: 1.5,
                    radius: iced::border::Radius {
                        top_left: grow(self.radius.top_left),
                        top_right: grow(self.radius.top_right),
                        bottom_right: grow(self.radius.bottom_right),
                        bottom_left: grow(self.radius.bottom_left),
                    },
                    ..Default::default()
                },
                ..renderer::Quad::default()
            },
            iced::Background::Color(Color::TRANSPARENT),
        );
    }

    fn overlay<'b>(
        &'b mut self,
        tree: &'b mut Tree,
        layout: Layout<'b>,
        renderer: &Rend,
        viewport: &Rectangle,
        translation: Vector,
    ) -> Option<overlay::Element<'b, Message, iced::Theme, Rend>> {
        self.content.as_widget_mut().overlay(
            &mut tree.children[0],
            layout,
            renderer,
            viewport,
            translation,
        )
    }
}

impl<'a> From<KeyFocus<'a>> for Element<'a, Message> {
    fn from(widget: KeyFocus<'a>) -> Self {
        Element::new(widget)
    }
}

/// Moves the focus into a dialog or a menu that just opened, right away: to the field that asks
/// for it (`pz.autofocus`), or to the first one that is not a button. Does nothing if a field in
/// it has the focus already.
pub fn enter(
    content: &mut Element<'_, Message>,
    tree: &mut Tree,
    layout: Layout<'_>,
    renderer: &Rend,
) {
    let mut survey = Survey::new(None, Goal::Stay);
    content
        .as_widget_mut()
        .operate(tree, layout, renderer, &mut survey);
    if survey.focused.is_some() {
        return;
    }
    let first = survey
        .fields
        .iter()
        .position(|field| !field.button && !field.inert);
    if let Some(target) = survey.wanted.map(|i| survey.landing(i)).or(first)
        && target < survey.fields.len()
    {
        run_in(&survey, target, content, tree, layout, renderer);
    }
}

/// Whether something in the menu that is getting a key press has the focus.
static IN_MENU: AtomicBool = AtomicBool::new(false);

/// Tells the lists of buttons in a menu, before it gets a key, whether something in it has the
/// focus: if nothing does, the arrows move in them anyway.
pub fn note_menu(
    content: &mut Element<'_, Message>,
    tree: &mut Tree,
    layout: Layout<'_>,
    renderer: &Rend,
) {
    IN_MENU.store(within(content, tree, layout, renderer), Relaxed);
}

/// Takes the focus away from the fields of `content`; returns which one had it.
pub fn leave(
    content: &mut Element<'_, Message>,
    tree: &mut Tree,
    layout: Layout<'_>,
    renderer: &Rend,
) -> Option<usize> {
    let mut survey = Survey::new(None, Goal::Stay);
    content
        .as_widget_mut()
        .operate(tree, layout, renderer, &mut survey);
    if survey.focused.is_some() {
        run_in(&survey, usize::MAX, content, tree, layout, renderer);
    }
    survey.focused
}

/// Gives the focus back to the field `leave` took it from, unless another one has it.
pub fn restore(
    field: usize,
    content: &mut Element<'_, Message>,
    tree: &mut Tree,
    layout: Layout<'_>,
    renderer: &Rend,
) {
    let mut survey = Survey::new(None, Goal::Stay);
    content
        .as_widget_mut()
        .operate(tree, layout, renderer, &mut survey);
    if survey.focused.is_none() && field < survey.fields.len() {
        run_in(&survey, field, content, tree, layout, renderer);
    }
}

/// How long typed letters keep adding up to one search in a menu.
const TYPE_AHEAD: std::time::Duration = std::time::Duration::from_millis(900);

/// A list of buttons the arrow keys move in (`pz.focus_group`): a menu or a toolbar. ↑/↓ (or
/// ←/→), Home and End move the focus among them and, down a menu, typing jumps to an item by its
/// first letters. Tab stops at one of them only: `current`, or the last one that had the focus.
/// In an open menu (`active`) the keys work without anything focused, and go on from the item
/// under the pointer.
pub struct FocusGroup<'a> {
    content: Element<'a, Message>,
    horizontal: bool,
    active: bool,
    rtl: bool,
    current: Option<usize>,
}

#[derive(Default)]
struct GroupState {
    /// The keyboard moved last: the pointer does not highlight what it happens to be over.
    keyboard: bool,
    /// The last one that had the focus.
    last: usize,
    /// The item under the pointer, in an open menu without the focus.
    over: Option<usize>,
    typed: String,
    typed_at: Option<std::time::Instant>,
}

/// The labels of the buttons of a group: the first text in each.
#[derive(Default)]
struct Labels {
    labels: Vec<String>,
}

impl Operation for Labels {
    fn traverse(&mut self, operate: &mut dyn FnMut(&mut dyn Operation)) {
        operate(self);
    }

    fn focusable(&mut self, _id: Option<&Id>, _bounds: Rectangle, _state: &mut dyn Focusable) {
        self.labels.push(String::new());
    }

    fn text(&mut self, _id: Option<&Id>, _bounds: Rectangle, text: &str) {
        // An icon is a text too: one private character.
        let words = text.chars().any(char::is_alphanumeric);
        if let Some(label) = self.labels.last_mut()
            && label.is_empty()
            && words
        {
            *label = text.to_lowercase();
        }
    }
}

impl<'a> FocusGroup<'a> {
    pub fn new(
        content: Element<'a, Message>,
        horizontal: bool,
        active: bool,
        rtl: bool,
        current: Option<usize>,
    ) -> Self {
        Self {
            content,
            horizontal,
            active,
            rtl,
            current,
        }
    }

    fn survey(&mut self, tree: &mut Tree, layout: Layout<'_>, renderer: &Rend) -> Survey {
        let mut survey = Survey::new(None, Goal::Stay);
        self.content
            .as_widget_mut()
            .operate(tree, layout, renderer, &mut survey);
        survey
    }
}

impl Widget<Message, iced::Theme, Rend> for FocusGroup<'_> {
    fn tag(&self) -> widget::tree::Tag {
        widget::tree::Tag::of::<GroupState>()
    }

    fn state(&self) -> widget::tree::State {
        widget::tree::State::new(GroupState::default())
    }

    fn children(&self) -> Vec<Tree> {
        vec![Tree::new(&self.content)]
    }

    fn diff(&self, tree: &mut Tree) {
        tree.diff_children(std::slice::from_ref(&self.content));
    }

    fn size(&self) -> Size<Length> {
        self.content.as_widget().size()
    }

    fn size_hint(&self) -> Size<Length> {
        self.content.as_widget().size_hint()
    }

    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &Rend,
        limits: &layout::Limits,
    ) -> layout::Node {
        self.content
            .as_widget_mut()
            .layout(&mut tree.children[0], renderer, limits)
    }

    fn operate(
        &mut self,
        tree: &mut Tree,
        layout: Layout<'_>,
        renderer: &Rend,
        operation: &mut dyn Operation,
    ) {
        let entry = self
            .current
            .unwrap_or(tree.state.downcast_ref::<GroupState>().last);
        operation.custom(None, layout.bounds(), &mut Note::GroupStart(entry));
        self.content
            .as_widget_mut()
            .operate(&mut tree.children[0], layout, renderer, operation);
        operation.custom(None, layout.bounds(), &mut Note::GroupEnd);
    }

    fn update(
        &mut self,
        tree: &mut Tree,
        event: &Event,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        renderer: &Rend,
        clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
        viewport: &Rectangle,
    ) {
        use iced::keyboard::{Event::KeyPressed, Key, key::Named};
        let state = tree.state.downcast_mut::<GroupState>();
        if self.active
            && let Event::Mouse(mouse::Event::CursorMoved { .. }) = event
        {
            state.keyboard = false;
            // The item under the pointer takes the focus from another one of the menu; a field
            // outside it (a search box above) keeps it. Between items nothing changes.
            if let Some(at) = cursor.position_over(layout.bounds()) {
                let survey = self.survey(&mut tree.children[0], layout, renderer);
                let over = survey
                    .fields
                    .iter()
                    .position(|field| field.button && survey.on_screen(field).contains(at));
                if over.is_some() {
                    tree.state.downcast_mut::<GroupState>().over = over;
                }
                if let Some(over) = over
                    && survey.focused.is_some_and(|focused| focused != over)
                {
                    KEYBOARD.store(false, Relaxed);
                    let tree = &mut tree.children[0];
                    run_in(&survey, over, &mut self.content, tree, layout, renderer);
                    shell.request_redraw();
                }
            }
        }
        let state = tree.state.downcast_mut::<GroupState>();
        let pointer = match (state.keyboard, event) {
            (true, Event::Mouse(_) | Event::Touch(_)) | (false, _) => cursor,
            (true, _) => mouse::Cursor::Unavailable,
        };
        self.content.as_widget_mut().update(
            &mut tree.children[0],
            event,
            layout,
            pointer,
            renderer,
            clipboard,
            shell,
            viewport,
        );
        let Event::Keyboard(KeyPressed { key, modifiers, .. }) = event else {
            return;
        };
        if shell.is_event_captured() || !(modifiers.is_empty() || modifiers.shift()) {
            return;
        }
        enum Move {
            By(isize),
            First,
            Last,
            Press,
            Typed(String),
        }
        let (back, forth) = match (self.horizontal, self.rtl) {
            (false, _) => (Named::ArrowUp, Named::ArrowDown),
            (true, false) => (Named::ArrowLeft, Named::ArrowRight),
            (true, true) => (Named::ArrowRight, Named::ArrowLeft),
        };
        let step = match key {
            Key::Named(named) if *named == back => Move::By(-1),
            Key::Named(named) if *named == forth => Move::By(1),
            Key::Named(Named::Home | Named::PageUp) => Move::First,
            Key::Named(Named::End | Named::PageDown) => Move::Last,
            Key::Character(c) if !self.horizontal => Move::Typed(c.to_lowercase()),
            // The highlighted item of a menu runs, though nothing has the focus.
            Key::Named(Named::Enter) if self.active => Move::Press,
            _ => return,
        };
        let survey = self.survey(&mut tree.children[0], layout, renderer);
        let count = survey.fields.len();
        // In a menu, unless something else in it has the focus (a search box, another list).
        let active = self.active && !IN_MENU.load(Relaxed);
        if count == 0 || !(active || survey.focused.is_some()) {
            return;
        }
        let state = tree.state.downcast_mut::<GroupState>();
        let from = survey.focused.or(state.over.filter(|&over| over < count));
        let target = match &step {
            Move::First => Some(0),
            Move::Last => Some(count - 1),
            Move::By(by) => Some(next_index(from, count, *by > 0)),
            Move::Press => from.filter(|_| survey.focused.is_none()),
            Move::Typed(c) => {
                let now = crate::recorder::now();
                if state
                    .typed_at
                    .is_none_or(|at| now.saturating_duration_since(at) > TYPE_AHEAD)
                {
                    state.typed.clear();
                }
                state.typed_at = Some(now);
                state.typed.push_str(c);
                let typed = state.typed.clone();
                let mut labels = Labels::default();
                self.content.as_widget_mut().operate(
                    &mut tree.children[0],
                    layout,
                    renderer,
                    &mut labels,
                );
                // The same letter again goes to the next item that starts with it.
                let from = survey
                    .focused
                    .map_or(0, |at| at + usize::from(typed.chars().count() == 1));
                (0..count)
                    .map(|i| (from + i) % count)
                    .find(|&i| labels.labels.get(i).is_some_and(|l| l.starts_with(&typed)))
            }
        };
        let press = matches!(step, Move::Press);
        let Some(target) = target else { return };
        KEYBOARD.store(true, Relaxed);
        let state = tree.state.downcast_mut::<GroupState>();
        state.keyboard = true;
        state.last = target;
        let tree = &mut tree.children[0];
        run_in(&survey, target, &mut self.content, tree, layout, renderer);
        if press {
            self.content.as_widget_mut().update(
                tree, event, layout, cursor, renderer, clipboard, shell, viewport,
            );
            return;
        }
        shell.publish(Message::Seek(FOCUSED));
        crate::app::claim_key(key);
        shell.capture_event();
        shell.request_redraw();
    }

    fn mouse_interaction(
        &self,
        tree: &Tree,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
        renderer: &Rend,
    ) -> mouse::Interaction {
        self.content.as_widget().mouse_interaction(
            &tree.children[0],
            layout,
            cursor,
            viewport,
            renderer,
        )
    }

    fn draw(
        &self,
        tree: &Tree,
        renderer: &mut Rend,
        theme: &iced::Theme,
        style: &renderer::Style,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
    ) {
        let cursor = if tree.state.downcast_ref::<GroupState>().keyboard {
            mouse::Cursor::Unavailable
        } else {
            cursor
        };
        self.content.as_widget().draw(
            &tree.children[0],
            renderer,
            theme,
            style,
            layout,
            cursor,
            viewport,
        );
    }

    fn overlay<'b>(
        &'b mut self,
        tree: &'b mut Tree,
        layout: Layout<'b>,
        renderer: &Rend,
        viewport: &Rectangle,
        translation: Vector,
    ) -> Option<overlay::Element<'b, Message, iced::Theme, Rend>> {
        self.content.as_widget_mut().overlay(
            &mut tree.children[0],
            layout,
            renderer,
            viewport,
            translation,
        )
    }
}

impl<'a> From<FocusGroup<'a>> for Element<'a, Message> {
    fn from(widget: FocusGroup<'a>) -> Self {
        Element::new(widget)
    }
}

/// Asks to be seen (`pz.scroll_into_view`) or focused (`pz.autofocus`) when it appears, and each
/// time `when` turns true: the scrollables around it move as little as needed.
pub struct Seeker<'a> {
    content: Element<'a, Message>,
    when: bool,
    focus: bool,
}

struct SeekState {
    id: u64,
    /// It asked since `when` turned true.
    asked: bool,
}

impl<'a> Seeker<'a> {
    pub fn new(content: Element<'a, Message>, when: bool, focus: bool) -> Self {
        Self {
            content,
            when,
            focus,
        }
    }
}

/// A number for something that asks to be brought into view.
pub fn seek_id() -> u64 {
    static NEXT: AtomicU64 = AtomicU64::new(1);
    NEXT.fetch_add(1, Relaxed)
}

impl Widget<Message, iced::Theme, Rend> for Seeker<'_> {
    fn tag(&self) -> widget::tree::Tag {
        widget::tree::Tag::of::<SeekState>()
    }

    fn state(&self) -> widget::tree::State {
        widget::tree::State::new(SeekState {
            id: seek_id(),
            asked: false,
        })
    }

    fn children(&self) -> Vec<Tree> {
        vec![Tree::new(&self.content)]
    }

    fn diff(&self, tree: &mut Tree) {
        if !self.when {
            tree.state.downcast_mut::<SeekState>().asked = false;
        }
        tree.diff_children(std::slice::from_ref(&self.content));
    }

    fn size(&self) -> Size<Length> {
        self.content.as_widget().size()
    }

    fn size_hint(&self) -> Size<Length> {
        self.content.as_widget().size_hint()
    }

    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &Rend,
        limits: &layout::Limits,
    ) -> layout::Node {
        self.content
            .as_widget_mut()
            .layout(&mut tree.children[0], renderer, limits)
    }

    fn operate(
        &mut self,
        tree: &mut Tree,
        layout: Layout<'_>,
        renderer: &Rend,
        operation: &mut dyn Operation,
    ) {
        if self.when {
            let id = tree.state.downcast_ref::<SeekState>().id;
            let focus = self.focus;
            operation.custom(None, layout.bounds(), &mut Note::Seek { id, focus });
        }
        self.content
            .as_widget_mut()
            .operate(&mut tree.children[0], layout, renderer, operation);
    }

    fn update(
        &mut self,
        tree: &mut Tree,
        event: &Event,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        renderer: &Rend,
        clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
        viewport: &Rectangle,
    ) {
        let state = tree.state.downcast_mut::<SeekState>();
        if self.when
            && !state.asked
            && matches!(event, Event::Window(window::Event::RedrawRequested(_)))
        {
            state.asked = true;
            shell.publish(Message::Seek(state.id));
        }
        self.content.as_widget_mut().update(
            &mut tree.children[0],
            event,
            layout,
            cursor,
            renderer,
            clipboard,
            shell,
            viewport,
        );
    }

    fn mouse_interaction(
        &self,
        tree: &Tree,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
        renderer: &Rend,
    ) -> mouse::Interaction {
        self.content.as_widget().mouse_interaction(
            &tree.children[0],
            layout,
            cursor,
            viewport,
            renderer,
        )
    }

    fn draw(
        &self,
        tree: &Tree,
        renderer: &mut Rend,
        theme: &iced::Theme,
        style: &renderer::Style,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
    ) {
        self.content.as_widget().draw(
            &tree.children[0],
            renderer,
            theme,
            style,
            layout,
            cursor,
            viewport,
        );
    }

    fn overlay<'b>(
        &'b mut self,
        tree: &'b mut Tree,
        layout: Layout<'b>,
        renderer: &Rend,
        viewport: &Rectangle,
        translation: Vector,
    ) -> Option<overlay::Element<'b, Message, iced::Theme, Rend>> {
        self.content.as_widget_mut().overlay(
            &mut tree.children[0],
            layout,
            renderer,
            viewport,
            translation,
        )
    }
}

impl<'a> From<Seeker<'a>> for Element<'a, Message> {
    fn from(widget: Seeker<'a>) -> Self {
        Element::new(widget)
    }
}

/// What `pz.focusable` keeps in its widget node.
pub struct FocusProps {
    pub id: Option<String>,
    pub keys: Arc<[String]>,
    pub on_key: Option<PyMsg>,
    pub on_escape: Option<PyMsg>,
    pub ring: Option<Color>,
    pub radius: f32,
    pub offset: f32,
    pub tab_index: Option<i32>,
}

/// Lets the arrow keys move the focus among the buttons in ``content``: ↑ and ↓ (← and → with
/// ``axis="horizontal"``), Home and End, and in a vertical group typing the first letters of an
/// item. ``ui.menu`` is one. In a menu opened with ``ui.popover`` or ``pz.popup`` they work as
/// soon as it opens; elsewhere, once one of the buttons has the focus.
///
/// Tab stops at the group once, not at each button: at the one with the index ``current`` (the
/// active tab, the chosen tool) or, without it, at the last one that had the focus.
#[pyfunction]
#[pyo3(signature = (content, *, axis="vertical", current=None))]
pub fn focus_group(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    axis: &str,
    current: Option<usize>,
) -> PyResult<Py<crate::widget::Widget>> {
    let horizontal = match axis {
        "vertical" => false,
        "horizontal" => true,
        _ => {
            return Err(pyo3::exceptions::PyValueError::new_err(
                "axis must be vertical or horizontal",
            ));
        }
    };
    crate::widget::new(
        py,
        crate::widget::Kind::FocusGroup {
            child: crate::widget::child(content)?,
            horizontal,
            current,
        },
    )
}

/// Scrolls ``content`` into view when it appears, and each time ``when`` turns true: the
/// ``scrollable``s around it move just enough to show it (the selected item of a list, the
/// active tab).
#[pyfunction]
#[pyo3(signature = (content, when=true))]
pub fn scroll_into_view(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    when: bool,
) -> PyResult<Py<crate::widget::Widget>> {
    crate::widget::new(
        py,
        crate::widget::Kind::Seeker {
            child: crate::widget::child(content)?,
            when,
            focus: false,
        },
    )
}

/// Gives the keyboard focus to the first field in ``content`` when it appears, and each time
/// ``when`` turns true: a search box that opens, a name to edit. In a dialog, this is the field
/// that starts with the focus (otherwise the first one does). Focus a field later with
/// ``Command.focus(id)``.
#[pyfunction]
#[pyo3(signature = (content, when=true))]
pub fn autofocus(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    when: bool,
) -> PyResult<Py<crate::widget::Widget>> {
    crate::widget::new(
        py,
        crate::widget::Kind::Seeker {
            child: crate::widget::child(content)?,
            when,
            focus: true,
        },
    )
}

/// Lets ``content`` have the keyboard focus like a text field: a click or Tab focuses it
/// (``Command.focus(id)`` too) and, while focused, the key combos in ``keys`` (``"space"``,
/// ``"up"``, ``"shift-right"``...; ``"*"`` for every key) call ``on_key(combo)`` instead of
/// reaching the app's ``on_key``. A ring in ``ring_color`` is drawn ``ring_offset`` pixels
/// around it once the keyboard is used on it. Without ``on_key`` it is just ``content``.
///
/// ``tab_index`` gives ``content`` (and every field inside it) its place in the order Tab moves
/// the focus in: lower numbers first, then the fields without one, each group in the order they
/// are drawn. It works with or without ``on_key``.
///
/// Events:
/// - `on_key(combo)`: Callable that receives one of ``keys`` pressed while it has the focus.
/// - `on_escape()`: Escape while something in it has the focus, or in an open dialog, that no
///   field used (``ui.modal`` closes with it).
#[pyfunction]
#[allow(clippy::too_many_arguments)]
#[pyo3(signature = (content, on_key=None, *, on_escape=None, keys=None, id=None, ring_color=None, ring_radius=4.0, ring_offset=2.0, tab_index=None))]
pub fn focusable(
    py: Python<'_>,
    content: &Bound<'_, PyAny>,
    on_key: crate::style::Any<'_>,
    on_escape: crate::style::Any<'_>,
    keys: Option<Vec<String>>,
    id: Option<String>,
    ring_color: crate::style::Any<'_>,
    ring_radius: f32,
    ring_offset: f32,
    tab_index: Option<i32>,
) -> PyResult<Py<crate::widget::Widget>> {
    let keys: Vec<String> = keys
        .unwrap_or_else(|| {
            [
                "space", "enter", "up", "down", "left", "right", "home", "end",
            ]
            .map(String::from)
            .to_vec()
        })
        .into_iter()
        .map(|k| normalize_combo(&k))
        .collect();
    crate::widget::new(
        py,
        crate::widget::Kind::Focus {
            child: crate::widget::child(content)?,
            props: Box::new(FocusProps {
                id,
                keys: keys.into(),
                on_key: PyMsg::maybe(&on_key),
                on_escape: PyMsg::maybe(&on_escape),
                ring: crate::style::opt_color(&ring_color)?,
                radius: ring_radius,
                offset: ring_offset,
                tab_index,
            }),
        },
    )
}

/// ``"Shift+Up"`` → ``"shift-up"``, with the modifiers in the order `key_combo` writes them.
fn normalize_combo(keys: &str) -> String {
    let lower = keys.trim().to_lowercase().replace('+', "-");
    if lower == "-" || lower == "*" {
        return lower;
    }
    let mut parts: Vec<&str> = lower.split('-').collect();
    let key = parts.pop().unwrap_or_default();
    let has = |m: &str| {
        parts
            .iter()
            .any(|p| *p == m || (m == "cmd" && (*p == "super" || *p == "meta")))
    };
    let mut out = String::new();
    for m in ["ctrl", "alt", "shift", "cmd"] {
        if has(m) {
            out.push_str(m);
            out.push('-');
        }
    }
    out.push_str(if key.is_empty() { "-" } else { key });
    out
}

pub fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(focusable, m)?)?;
    m.add_function(wrap_pyfunction!(focus_group, m)?)?;
    m.add_function(wrap_pyfunction!(scroll_into_view, m)?)?;
    m.add_function(wrap_pyfunction!(autofocus, m)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::{Direction, direction_target, next_index, normalize_combo, tab_target};
    use iced::Rectangle;

    #[test]
    fn arrows_move_to_the_nearest_field_that_way() {
        // a b c
        // d   e
        let cell =
            |x: f32, y: f32| Rectangle::new(iced::Point::new(x, y), iced::Size::new(80.0, 40.0));
        let fields = [
            cell(0.0, 0.0),
            cell(100.0, 0.0),
            cell(200.0, 0.0),
            cell(0.0, 60.0),
            cell(200.0, 60.0),
        ];
        assert_eq!(
            direction_target(&fields, Some(0), Direction::Right),
            Some(1)
        );
        assert_eq!(
            direction_target(&fields, Some(1), Direction::Right),
            Some(2)
        );
        assert_eq!(direction_target(&fields, Some(2), Direction::Right), None);
        assert_eq!(direction_target(&fields, Some(0), Direction::Down), Some(3));
        // equally far: the first one in the tree
        assert_eq!(direction_target(&fields, Some(1), Direction::Down), Some(3));
        assert_eq!(direction_target(&fields, Some(4), Direction::Up), Some(2));
        assert_eq!(direction_target(&fields, Some(4), Direction::Left), Some(3));
        assert_eq!(direction_target(&fields, None, Direction::Down), Some(0));
        assert_eq!(direction_target(&fields, None, Direction::Up), Some(4));
        assert_eq!(direction_target(&[], None, Direction::Up), None);
    }

    #[test]
    fn normalizes_combos() {
        assert_eq!(normalize_combo("Shift+Up"), "shift-up");
        assert_eq!(normalize_combo("shift-ctrl-a"), "ctrl-shift-a");
        assert_eq!(normalize_combo("space"), "space");
        assert_eq!(normalize_combo("*"), "*");
    }

    #[test]
    fn wraps_around() {
        assert_eq!(next_index(None, 3, true), 0);
        assert_eq!(next_index(None, 3, false), 2);
        assert_eq!(next_index(Some(2), 3, true), 0);
        assert_eq!(next_index(Some(0), 3, false), 2);
        assert_eq!(next_index(Some(1), 3, true), 2);
    }

    #[test]
    fn follows_tab_index() {
        // tree order: a(2) b(none) c(1) d(none) -> Tab order: c a b d
        let keys = [2, i32::MAX, 1, i32::MAX];
        assert_eq!(tab_target(&keys, None, true), 2);
        assert_eq!(tab_target(&keys, Some(2), true), 0);
        assert_eq!(tab_target(&keys, Some(0), true), 1);
        assert_eq!(tab_target(&keys, Some(1), true), 3);
        assert_eq!(tab_target(&keys, Some(3), true), 2);
        assert_eq!(tab_target(&keys, Some(2), false), 3);
        assert_eq!(tab_target(&keys, None, false), 3);
    }
}
