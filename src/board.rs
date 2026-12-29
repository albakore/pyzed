//! A canvas you move around, like the ones of Figma and other design tools.
//!
//! `Board` lays its content out at its own size and shows it moved and scaled: the wheel
//! scrolls it, the wheel with Ctrl (or Cmd) and the pinch gesture zoom towards the pointer, and
//! dragging with the middle button or with the space bar held moves it. All of that happens here,
//! without calling Python; only a new zoom is reported (`on_zoom`), so what is drawn at a fixed
//! size (selection handles) can follow it.
//!
//! What is inside sees the pointer in its own coordinates, so gestures work the same at any zoom.
//! `on_move` reports the pointer in those coordinates too, also outside the content and while a
//! button pressed on the board is held, past its edges.
//!
//! A second child can float next to a part of the content (the bar of the selected control). It
//! follows that part while the board moves, at its own size whatever the zoom.

use std::collections::HashMap;

use iced::advanced::input_method::InputMethod;
use iced::advanced::layout::{self, Layout};
use iced::advanced::widget::{self, Operation, Tree, Widget};
use iced::advanced::{self, Clipboard, Renderer as _, Shell, mouse, overlay, renderer};
use iced::keyboard::{self, key};
use iced::{
    Color, Element, Event, Length, Point, Rectangle, Size, Transformation, Vector, border, window,
};

use crate::app::Message;
use crate::widget::PyMsg;

/// Pixels a line of the mouse wheel scrolls.
const LINE: f32 = 60.0;
/// How much a line of the mouse wheel zooms.
const ZOOM_STEP: f32 = 1.12;
/// The least margin around what is fitted at its own size, before it is shown smaller.
const TIGHT_MARGIN: f32 = 8.0;
/// How many pixels of the content always stay in sight.
const KEEP: f32 = 48.0;
/// How far what floats stays from the edges of the board.
const EDGE: f32 = 8.0;
/// The zoom from which what floats shows.
const FLOATS_FROM: f32 = 0.4;
/// Thickness of the scroll bars and their distance to the edges.
const BAR: f32 = 6.0;
const BAR_GAP: f32 = 3.0;

/// Brings a part of the content (or all of it) into view when `key` changes.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Fit {
    pub key: i64,
    /// The part to show, in content coordinates; `None` is the whole content.
    pub area: Option<Rectangle>,
    /// The largest zoom it may use.
    pub max: f32,
}

/// What the floating child goes next to.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Anchor {
    /// In content coordinates.
    pub area: Rectangle,
    /// The space left between them when it goes over the area, and under it.
    pub gap: (f32, f32),
}

#[derive(Debug, Clone)]
pub struct BoardProps {
    /// Keeps a view (position and zoom) for each id, so switching documents goes back to each one's.
    pub id: String,
    pub zoom: f32,
    pub fit: Fit,
    pub range: (f32, f32),
    /// Only a picture of the content: it takes no input.
    pub inert: bool,
    pub margin: f32,
    pub bar: Color,
    /// A rectangle drawn over everything, in content coordinates, and its color: what a selection dragged on the
    /// board covers, also outside the content.
    pub marquee: Option<(Rectangle, Color)>,
    pub anchor: Option<Anchor>,
    pub on_zoom: Option<PyMsg>,
    pub on_move: Option<PyMsg>,
    pub on_press: Option<PyMsg>,
    pub on_right_press: Option<PyMsg>,
    pub on_release: Option<PyMsg>,
}

/// Where the content is in the board: `zoom`, then moved by `offset` (in the board's pixels).
#[derive(Debug, Clone, Copy)]
struct View {
    zoom: f32,
    offset: Vector,
    /// The zoom Python passed last: only a change of it moves the view.
    asked: f32,
    /// The zoom Python was told last.
    told: f32,
    fit: i64,
    /// Follows the size of the board (fits again when it changes) until it is moved by hand.
    auto: bool,
}

#[derive(Debug, Clone, Copy, PartialEq)]
enum Grab {
    /// The content, since the pointer's last position.
    Pan(Point),
    /// A scroll bar (`true`: the horizontal one).
    Bar(bool, Point),
}

#[derive(Default)]
struct State {
    id: String,
    view: Option<View>,
    /// The views of the other ids.
    kept: HashMap<String, View>,
    /// The board and content sizes of the last layout.
    size: Size,
    content: Size,
    /// The size of what floats.
    floating: Size,
    modifiers: keyboard::Modifiers,
    space: bool,
    grab: Option<Grab>,
    /// The left button went down here: its moves and release are ours, even outside.
    held: bool,
    over_bar: Option<bool>,
}

impl State {
    /// The transformation from the content's layout (placed at `at`) to the screen.
    fn transformation(&self, bounds: Rectangle, at: Point) -> Transformation {
        let view = self.view.unwrap_or(START);
        Transformation::translate(bounds.x + view.offset.x, bounds.y + view.offset.y)
            * Transformation::scale(view.zoom)
            * Transformation::translate(-at.x, -at.y)
    }

    /// The content's rectangle in the board (its top-left corner is the origin).
    fn shown(&self) -> Rectangle {
        let view = self.view.unwrap_or(START);
        Rectangle::new(
            Point::new(view.offset.x, view.offset.y),
            Size::new(
                self.content.width * view.zoom,
                self.content.height * view.zoom,
            ),
        )
    }

    /// Keeps a part of the content in sight.
    fn clamp(&mut self) {
        let shown = self.shown();
        let (size, Some(view)) = (self.size, self.view.as_mut()) else {
            return;
        };
        let inside = |offset: f32, length: f32, room: f32| {
            let keep = KEEP.min(length).min(room);
            offset.clamp((keep - length).min(room - keep), room - keep)
        };
        view.offset.x = inside(view.offset.x, shown.width, size.width);
        view.offset.y = inside(view.offset.y, shown.height, size.height);
    }

    fn pan(&mut self, by: Vector) {
        if let Some(view) = &mut self.view {
            view.offset += by;
            view.auto = false;
        }
        self.clamp();
    }

    /// Zooms to `zoom`, leaving what is at `anchor` (a point of the board) where it is.
    fn zoom_to(&mut self, zoom: f32, anchor: Point, range: (f32, f32)) {
        if let Some(view) = &mut self.view {
            let zoom = zoom.clamp(range.0, range.1);
            let ratio = zoom / view.zoom;
            view.offset.x = anchor.x - (anchor.x - view.offset.x) * ratio;
            view.offset.y = anchor.y - (anchor.y - view.offset.y) * ratio;
            view.zoom = zoom;
            view.auto = false;
        }
        self.clamp();
    }

    /// Centers `fit.area` and zooms out (or in, up to `fit.max`) until it fits with `margin` around.
    fn show(&mut self, fit: Fit, margin: f32, range: (f32, f32)) {
        let area = fit
            .area
            .unwrap_or(Rectangle::new(Point::ORIGIN, self.content));
        let Some(view) = &mut self.view else { return };
        if self.size.width <= 0.0 || area.width <= 0.0 || area.height <= 0.0 {
            return;
        }
        let room = |length: f32| (length - 2.0 * margin).max(length * 0.5);
        let zoom = (room(self.size.width) / area.width)
            .min(room(self.size.height) / area.height)
            .min(fit.max)
            .clamp(range.0, range.1);
        // Text is sharpest at its own size: with less margin around it before a hair smaller (97%).
        let whole = area.width + 2.0 * TIGHT_MARGIN <= self.size.width
            && area.height + 2.0 * TIGHT_MARGIN <= self.size.height;
        view.zoom = if zoom < 1.0 && whole { 1.0 } else { zoom };
        let center = area.center();
        view.offset = Vector::new(
            (self.size.width / 2.0 - center.x * view.zoom).round(),
            (self.size.height / 2.0 - center.y * view.zoom).round(),
        );
        view.auto = fit.area.is_none();
    }

    /// Where the floating child goes in the board: centered over its area, under it when there is no room over
    /// it, or inside its top edge when it takes all the height. `None` while the area is out of sight.
    fn beside(&self, anchor: Anchor) -> Option<Vector> {
        let view = self.view.unwrap_or(START);
        let area = Rectangle::new(
            Point::new(
                anchor.area.x * view.zoom + view.offset.x,
                anchor.area.y * view.zoom + view.offset.y,
            ),
            Size::new(
                anchor.area.width * view.zoom,
                anchor.area.height * view.zoom,
            ),
        );
        let (size, room) = (self.floating, self.size);
        let hidden = area.x > room.width
            || area.y > room.height
            || area.x + area.width < 0.0
            || area.y + area.height < 0.0;
        // over a tiny picture of the content, or in a board narrower than it, it would only be in the way
        let cramped = view.zoom < FLOATS_FROM || size.width + 2.0 * EDGE > room.width;
        if hidden || cramped || size.width <= 0.0 {
            return None;
        }
        let fits = |at: f32, length: f32, room: f32| at.min(room - length - EDGE).max(EDGE);
        let over = area.y - anchor.gap.0 - size.height;
        let under = area.y + area.height + anchor.gap.1;
        let y = if over >= EDGE {
            over
        } else if under + size.height + EDGE <= room.height {
            under
        } else {
            area.y + EDGE
        };
        Some(Vector::new(
            fits(area.center_x() - size.width / 2.0, size.width, room.width).round(),
            fits(y, size.height, room.height).round(),
        ))
    }

    /// The scroll bars' handles in the board (horizontal, vertical), where there is something out of sight.
    fn bars(&self) -> [Option<Rectangle>; 2] {
        let shown = self.shown();
        let handle = |start: f32, length: f32, room: f32| {
            // everything there is to scroll through: the content and what is in view around it
            let (from, to) = (start.min(0.0), (start + length).max(room));
            let total = to - from;
            if start >= -0.5 && start + length <= room + 0.5 {
                return None;
            }
            let track = room - 2.0 * BAR_GAP - BAR;
            let size = (track * room / total).max(24.0);
            let at = (track - size) * (-from / (total - room).max(1.0));
            Some((BAR_GAP + at, size))
        };
        let across = |room: f32| room - BAR - BAR_GAP;
        [
            handle(shown.x, shown.width, self.size.width).map(|(at, size)| {
                Rectangle::new(
                    Point::new(at, across(self.size.height)),
                    Size::new(size, BAR),
                )
            }),
            handle(shown.y, shown.height, self.size.height).map(|(at, size)| {
                Rectangle::new(
                    Point::new(across(self.size.width), at),
                    Size::new(BAR, size),
                )
            }),
        ]
    }

    /// Which scroll bar is under `point` (`true`: the horizontal one).
    fn bar_at(&self, point: Point) -> Option<bool> {
        let [horizontal, vertical] = self.bars();
        let near = |bar: Option<Rectangle>| bar.is_some_and(|b| b.expand(3.0).contains(point));
        if near(horizontal) {
            Some(true)
        } else if near(vertical) {
            Some(false)
        } else {
            None
        }
    }

    /// How far the content moves when a bar's handle moves by one pixel.
    fn bar_ratio(&self, horizontal: bool) -> f32 {
        let shown = self.shown();
        let (start, length, room) = if horizontal {
            (shown.x, shown.width, self.size.width)
        } else {
            (shown.y, shown.height, self.size.height)
        };
        let total = (start + length).max(room) - start.min(0.0);
        total / (room - 2.0 * BAR_GAP - BAR).max(1.0)
    }
}

const START: View = View {
    zoom: 1.0,
    offset: Vector::ZERO,
    asked: 1.0,
    told: 1.0,
    fit: 0,
    auto: true,
};

pub struct Board<'a> {
    content: Element<'a, Message>,
    floating: Element<'a, Message>,
    props: BoardProps,
}

impl<'a> Board<'a> {
    pub fn new(
        content: Element<'a, Message>,
        floating: Option<Element<'a, Message>>,
        props: BoardProps,
    ) -> Self {
        Self {
            content,
            floating: floating.unwrap_or_else(|| iced::widget::Space::new().into()),
            props,
        }
    }

    /// How far the floating child is moved from its layout, at the board's corner; `None` if it does not show.
    fn float_by(&self, state: &State) -> Option<Vector> {
        self.props.anchor.and_then(|anchor| state.beside(anchor))
    }
}

impl Widget<Message, iced::Theme, iced::Renderer> for Board<'_> {
    fn tag(&self) -> widget::tree::Tag {
        widget::tree::Tag::of::<State>()
    }

    fn state(&self) -> widget::tree::State {
        widget::tree::State::new(State {
            id: self.props.id.clone(),
            ..State::default()
        })
    }

    fn children(&self) -> Vec<Tree> {
        vec![Tree::new(&self.content), Tree::new(&self.floating)]
    }

    fn diff(&self, tree: &mut Tree) {
        let state = tree.state.downcast_mut::<State>();
        if state.id != self.props.id {
            let id = std::mem::replace(&mut state.id, self.props.id.clone());
            if let Some(view) = state.view.take() {
                state.kept.insert(id, view);
            }
            state.view = state.kept.remove(&state.id);
            state.grab = None;
            state.held = false;
        }
        tree.diff_children(&[self.content.as_widget(), self.floating.as_widget()]);
    }

    fn size(&self) -> Size<Length> {
        Size::new(Length::Fill, Length::Fill)
    }

    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &iced::Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        let size = limits.max();
        let node = self.content.as_widget_mut().layout(
            &mut tree.children[0],
            renderer,
            &layout::Limits::new(Size::ZERO, Size::INFINITE),
        );
        let floating = self.floating.as_widget_mut().layout(
            &mut tree.children[1],
            renderer,
            &layout::Limits::new(Size::ZERO, size),
        );
        let state = tree.state.downcast_mut::<State>();
        let resized = state.size != size;
        state.size = size;
        state.content = node.size();
        state.floating = floating.size();
        let BoardProps {
            zoom,
            fit,
            margin,
            range,
            ..
        } = self.props;
        match &mut state.view {
            None => {
                state.view = Some(View {
                    asked: zoom,
                    told: zoom,
                    fit: fit.key,
                    ..START
                });
                state.show(fit, margin, range);
            }
            Some(view) => {
                let asked = std::mem::replace(&mut view.asked, zoom);
                let shown = std::mem::replace(&mut view.fit, fit.key);
                if shown != fit.key {
                    state.show(fit, margin, range);
                } else if asked != zoom && (zoom - view.zoom).abs() > f32::EPSILON {
                    view.told = zoom;
                    let center = Point::new(size.width / 2.0, size.height / 2.0);
                    state.zoom_to(zoom, center, range);
                } else if resized && view.auto {
                    state.show(Fit { area: None, ..fit }, margin, range);
                } else if resized {
                    state.clamp();
                }
            }
        }
        layout::Node::with_children(size, vec![node, floating])
    }

    fn operate(
        &mut self,
        tree: &mut Tree,
        layout: Layout<'_>,
        renderer: &iced::Renderer,
        operation: &mut dyn Operation,
    ) {
        if self.props.inert {
            return; // its fields are not reached with Tab
        }
        operation.traverse(&mut |operation| {
            self.content.as_widget_mut().operate(
                &mut tree.children[0],
                layout.child(0),
                renderer,
                operation,
            );
            if self.props.anchor.is_some() {
                self.floating.as_widget_mut().operate(
                    &mut tree.children[1],
                    layout.child(1),
                    renderer,
                    operation,
                );
            }
        });
    }

    fn update(
        &mut self,
        tree: &mut Tree,
        event: &Event,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        renderer: &iced::Renderer,
        clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
        viewport: &Rectangle,
    ) {
        if self.props.inert {
            // Buttons decide how they look in this event: without it they would be drawn disabled.
            if matches!(event, Event::Window(window::Event::RedrawRequested(_))) {
                self.content.as_widget_mut().update(
                    &mut tree.children[0],
                    event,
                    layout.child(0),
                    mouse::Cursor::Unavailable,
                    renderer,
                    clipboard,
                    shell,
                    viewport,
                );
            }
            return;
        }
        let bounds = layout.bounds();
        let child = layout.child(0);
        let state = tree.state.downcast_mut::<State>();
        let props = &self.props;

        // What floats goes first: it is over the content.
        let mut cursor_inside = cursor;
        if let Some(by) = props.anchor.and_then(|anchor| state.beside(anchor)) {
            let floating = layout.child(1);
            let busy = state.held || state.grab.is_some();
            let on_it = !busy && cursor.is_over(floating.bounds() + by);
            let moved;
            let event = match event {
                Event::Mouse(mouse::Event::CursorMoved { position }) => {
                    moved = Event::Mouse(mouse::Event::CursorMoved {
                        position: *position - by,
                    });
                    &moved
                }
                _ => event,
            };
            self.floating.as_widget_mut().update(
                &mut tree.children[1],
                event,
                floating,
                if busy || !cursor.is_over(bounds) {
                    mouse::Cursor::Unavailable
                } else {
                    cursor * Transformation::translate(-by.x, -by.y)
                },
                renderer,
                clipboard,
                shell,
                &(viewport.intersection(&bounds).unwrap_or(bounds) - by),
            );
            if on_it {
                cursor_inside = mouse::Cursor::Unavailable;
                if matches!(event, Event::Mouse(mouse::Event::ButtonPressed(_))) {
                    shell.capture_event(); // between its buttons: not a press on the content under it
                }
                if shell.is_event_captured() {
                    return;
                }
            }
        }

        let over = cursor.position_over(bounds);
        let inside = over.map(|p| Point::new(p.x - bounds.x, p.y - bounds.y));

        match event {
            Event::Keyboard(keyboard::Event::ModifiersChanged(modifiers)) => {
                state.modifiers = *modifiers;
                // Noted before `on_move` is called below, which may ask for them.
                crate::app::hold_modifiers(*modifiers);
            }
            Event::Keyboard(keyboard::Event::KeyPressed {
                key: keyboard::Key::Named(key::Named::Space),
                ..
            }) if inside.is_some()
                && !shell.is_event_captured()
                && !crate::text_edit::is_active() =>
            {
                state.space = true
            }
            Event::Keyboard(keyboard::Event::KeyReleased {
                key: keyboard::Key::Named(key::Named::Space),
                ..
            })
            | Event::Window(window::Event::Unfocused) => state.space = false,
            // Zooming goes before the content: a list inside must not scroll instead.
            Event::Mouse(mouse::Event::WheelScrolled { delta, .. })
                if state.modifiers.command() && inside.is_some() =>
            {
                let amount = match delta {
                    mouse::ScrollDelta::Lines { y, .. } => *y,
                    mouse::ScrollDelta::Pixels { y, .. } => *y / LINE,
                };
                let zoom = state.view.unwrap_or(START).zoom * ZOOM_STEP.powf(amount);
                state.zoom_to(zoom, inside.unwrap_or_default(), props.range);
                shell.capture_event();
                shell.request_redraw();
            }
            Event::Mouse(mouse::Event::PinchGesture { delta }) if inside.is_some() => {
                let zoom = state.view.unwrap_or(START).zoom * (1.0 + delta);
                state.zoom_to(zoom, inside.unwrap_or_default(), props.range);
                shell.capture_event();
                shell.request_redraw();
            }
            Event::Mouse(mouse::Event::ButtonPressed(button)) => {
                if let Some(at) = inside {
                    let position = over.unwrap_or_default();
                    let bar = (*button == mouse::Button::Left)
                        .then(|| state.bar_at(at))
                        .flatten();
                    state.grab = match (button, bar) {
                        (_, Some(horizontal)) => Some(Grab::Bar(horizontal, position)),
                        (mouse::Button::Middle, _) => Some(Grab::Pan(position)),
                        (mouse::Button::Left, _) if state.space => Some(Grab::Pan(position)),
                        _ => None,
                    };
                    if state.grab.is_some() {
                        shell.capture_event();
                        shell.request_redraw();
                        return;
                    }
                    state.held |= *button == mouse::Button::Left;
                }
            }
            Event::Mouse(mouse::Event::ButtonReleased(_)) if state.grab.is_some() => {
                state.grab = None;
                shell.capture_event();
                shell.request_redraw();
                return;
            }
            Event::Mouse(mouse::Event::CursorMoved { position }) => {
                match state.grab {
                    Some(Grab::Pan(last)) => {
                        state.grab = Some(Grab::Pan(*position));
                        state.pan(*position - last);
                    }
                    Some(Grab::Bar(horizontal, last)) => {
                        state.grab = Some(Grab::Bar(horizontal, *position));
                        let by = (last - *position) * state.bar_ratio(horizontal);
                        state.pan(if horizontal {
                            Vector::new(by.x, 0.0)
                        } else {
                            Vector::new(0.0, by.y)
                        });
                    }
                    None => {}
                }
                if state.grab.is_some() {
                    shell.capture_event();
                    shell.request_redraw();
                    return;
                }
                let bar = inside.and_then(|at| state.bar_at(at));
                if bar != state.over_bar {
                    state.over_bar = bar;
                    shell.request_redraw();
                }
            }
            _ => {}
        }

        let inverse = state.transformation(bounds, child.position()).inverse();
        if !shell.is_event_captured() {
            // What is out of the board (cut off) must not take the pointer.
            let reach = if over.is_some() || state.held {
                cursor_inside * inverse
            } else {
                mouse::Cursor::Unavailable
            };
            let moved;
            let event = match event {
                Event::Mouse(mouse::Event::CursorMoved { position }) => {
                    moved = Event::Mouse(mouse::Event::CursorMoved {
                        position: *position * inverse,
                    });
                    &moved
                }
                _ => event,
            };
            let visible = viewport.intersection(&bounds).unwrap_or(bounds) * inverse;
            let had_input_method = shell.input_method().is_enabled();
            self.content.as_widget_mut().update(
                &mut tree.children[0],
                event,
                child,
                reach,
                renderer,
                clipboard,
                shell,
                &visible,
            );
            // The windows of an input method open where the text is seen.
            if !had_input_method
                && let InputMethod::Enabled { cursor, .. } = shell.input_method_mut()
            {
                *cursor = *cursor * inverse.inverse();
            }
        }

        // The pointer in the content's coordinates, for the gestures that leave it.
        let point = |cb: &Option<PyMsg>| {
            let p = cursor.position()? * inverse;
            let at = child.position();
            Some(Message::Point(cb.clone()?, p.x - at.x, p.y - at.y))
        };
        let message = match event {
            // Shift or Alt change what a drag does, also while the pointer stays still.
            Event::Mouse(mouse::Event::CursorMoved { .. })
            | Event::Keyboard(keyboard::Event::ModifiersChanged(_))
                if over.is_some() || state.held =>
            {
                point(&props.on_move)
            }
            Event::Mouse(mouse::Event::ButtonPressed(mouse::Button::Left))
                if over.is_some() && !shell.is_event_captured() =>
            {
                shell.capture_event();
                point(&props.on_press)
            }
            Event::Mouse(mouse::Event::ButtonPressed(mouse::Button::Right))
                if over.is_some()
                    && !shell.is_event_captured()
                    && props.on_right_press.is_some() =>
            {
                shell.capture_event();
                point(&props.on_right_press)
            }
            Event::Mouse(mouse::Event::ButtonReleased(mouse::Button::Left)) => {
                (std::mem::take(&mut state.held) || over.is_some())
                    .then(|| props.on_release.clone().map(Message::Py))
                    .flatten()
            }
            Event::Mouse(mouse::Event::WheelScrolled { delta, .. })
                if over.is_some() && !shell.is_event_captured() =>
            {
                let by = match delta {
                    mouse::ScrollDelta::Lines { x, y } => Vector::new(*x, *y) * LINE,
                    mouse::ScrollDelta::Pixels { x, y } => Vector::new(*x, *y),
                };
                state.pan(if state.modifiers.shift() && by.x == 0.0 {
                    Vector::new(by.y, 0.0)
                } else {
                    by
                });
                shell.capture_event();
                shell.request_redraw();
                None
            }
            _ => None,
        };
        if let Some(message) = message {
            shell.publish(message);
        }

        // Python learns the new zoom (from the wheel, or fitted to a new size of the board).
        if let Some(view) = &mut state.view
            && view.told != view.zoom
        {
            view.told = view.zoom;
            view.asked = view.zoom;
            if let Some(cb) = &props.on_zoom {
                shell.publish(Message::Slide(cb.clone(), view.zoom));
            }
        }
    }

    fn mouse_interaction(
        &self,
        tree: &Tree,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
        renderer: &iced::Renderer,
    ) -> mouse::Interaction {
        let bounds = layout.bounds();
        let state = tree.state.downcast_ref::<State>();
        if self.props.inert {
            return mouse::Interaction::None;
        }
        match state.grab {
            Some(Grab::Pan(_)) => return mouse::Interaction::Grabbing,
            Some(Grab::Bar(..)) => return mouse::Interaction::Idle,
            None => {}
        }
        if !cursor.is_over(bounds) {
            return mouse::Interaction::None;
        }
        if state.over_bar.is_some() {
            return mouse::Interaction::Idle;
        }
        if let Some(by) = self.float_by(state)
            && !state.held
            && cursor.is_over(layout.child(1).bounds() + by)
        {
            let shown = self.floating.as_widget().mouse_interaction(
                &tree.children[1],
                layout.child(1),
                cursor * Transformation::translate(-by.x, -by.y),
                &(viewport.intersection(&bounds).unwrap_or(bounds) - by),
                renderer,
            );
            return if shown == mouse::Interaction::None {
                mouse::Interaction::Idle
            } else {
                shown
            };
        }
        if state.space {
            return mouse::Interaction::Grab;
        }
        let child = layout.child(0);
        let inverse = state.transformation(bounds, child.position()).inverse();
        self.content.as_widget().mouse_interaction(
            &tree.children[0],
            child,
            cursor * inverse,
            &(viewport.intersection(&bounds).unwrap_or(bounds) * inverse),
            renderer,
        )
    }

    fn draw(
        &self,
        tree: &Tree,
        renderer: &mut iced::Renderer,
        theme: &iced::Theme,
        style: &renderer::Style,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
    ) {
        let bounds = layout.bounds();
        let Some(visible) = viewport.intersection(&bounds) else {
            return;
        };
        let state = tree.state.downcast_ref::<State>();
        let child = layout.child(0);
        let transformation = state.transformation(bounds, child.position());
        let inverse = transformation.inverse();
        let floating = self.float_by(state);
        let on_floating =
            floating.is_some_and(|by| !state.held && cursor.is_over(layout.child(1).bounds() + by));
        let free = cursor.is_over(bounds) && state.grab.is_none() && !self.props.inert;
        let reach = if free && !on_floating {
            cursor * inverse
        } else {
            mouse::Cursor::Unavailable
        };
        renderer.with_layer(visible, |renderer| {
            renderer.with_transformation(transformation, |renderer| {
                self.content.as_widget().draw(
                    &tree.children[0],
                    renderer,
                    theme,
                    style,
                    child,
                    reach,
                    &(visible * inverse),
                );
            });
        });
        if let Some(by) = floating {
            renderer.with_layer(visible, |renderer| {
                renderer.with_translation(by, |renderer| {
                    self.floating.as_widget().draw(
                        &tree.children[1],
                        renderer,
                        theme,
                        style,
                        layout.child(1),
                        if free && on_floating {
                            cursor * Transformation::translate(-by.x, -by.y)
                        } else {
                            mouse::Cursor::Unavailable
                        },
                        &(visible - by),
                    );
                });
            });
        }
        let bars = state.bars();
        if bars.iter().all(Option::is_none) && self.props.marquee.is_none() {
            return;
        }
        renderer.with_layer(visible, |renderer| {
            if let Some((area, color)) = self.props.marquee {
                let at = child.position();
                renderer.fill_quad(
                    advanced::renderer::Quad {
                        bounds: (area + Vector::new(at.x, at.y)) * transformation,
                        border: iced::Border {
                            color,
                            width: 1.0,
                            ..Default::default()
                        },
                        ..Default::default()
                    },
                    Color {
                        a: color.a * 0.12,
                        ..color
                    },
                );
            }
            for (bar, horizontal) in bars.into_iter().zip([true, false]) {
                let Some(bar) = bar else { continue };
                let active = state.over_bar == Some(horizontal)
                    || matches!(state.grab, Some(Grab::Bar(h, _)) if h == horizontal);
                let color = self.props.bar;
                renderer.fill_quad(
                    advanced::renderer::Quad {
                        bounds: bar + Vector::new(bounds.x, bounds.y),
                        border: border::rounded(BAR / 2.0),
                        ..Default::default()
                    },
                    Color {
                        a: if active { color.a } else { color.a * 0.6 },
                        ..color
                    },
                );
            }
        });
    }

    fn overlay<'b>(
        &'b mut self,
        tree: &'b mut Tree,
        layout: Layout<'b>,
        renderer: &iced::Renderer,
        viewport: &Rectangle,
        translation: Vector,
    ) -> Option<overlay::Element<'b, Message, iced::Theme, iced::Renderer>> {
        if self.props.inert {
            return None;
        }
        let state = tree.state.downcast_ref::<State>();
        let child = layout.child(0);
        let transformation = Transformation::translate(translation.x, translation.y)
            * state.transformation(layout.bounds(), child.position());
        let by = self.float_by(state);
        let (first, second) = tree.children.split_at_mut(1);
        let content = self
            .content
            .as_widget_mut()
            .overlay(
                &mut first[0],
                child,
                renderer,
                &(*viewport * transformation.inverse()),
                Vector::ZERO,
            )
            .map(|content| {
                overlay::Element::new(Box::new(Scaled {
                    content,
                    transformation,
                    node: layout::Node::default(),
                }))
            });
        let floating = by.and_then(|by| {
            self.floating.as_widget_mut().overlay(
                &mut second[0],
                layout.child(1),
                renderer,
                viewport,
                translation + by,
            )
        });
        match (content, floating) {
            (Some(content), Some(floating)) => {
                Some(overlay::Group::with_children(vec![content, floating]).overlay())
            }
            (content, floating) => content.or(floating),
        }
    }
}

/// An overlay of the content (a tooltip), scaled and moved like it.
struct Scaled<'a> {
    content: overlay::Element<'a, Message, iced::Theme, iced::Renderer>,
    transformation: Transformation,
    /// The layout of the overlay in the content's coordinates.
    node: layout::Node,
}

impl advanced::Overlay<Message, iced::Theme, iced::Renderer> for Scaled<'_> {
    fn layout(&mut self, renderer: &iced::Renderer, bounds: Size) -> layout::Node {
        let room = Rectangle::new(Point::ORIGIN, bounds) * self.transformation.inverse();
        self.node = self.content.as_overlay_mut().layout(
            renderer,
            Size::new(room.x + room.width, room.y + room.height),
        );
        let shown = self.node.bounds() * self.transformation;
        layout::Node::new(shown.size()).move_to(shown.position())
    }

    fn draw(
        &self,
        renderer: &mut iced::Renderer,
        theme: &iced::Theme,
        style: &renderer::Style,
        _layout: Layout<'_>,
        cursor: mouse::Cursor,
    ) {
        renderer.with_transformation(self.transformation, |renderer| {
            self.content.as_overlay().draw(
                renderer,
                theme,
                style,
                Layout::new(&self.node),
                cursor * self.transformation.inverse(),
            );
        });
    }

    fn operate(
        &mut self,
        _layout: Layout<'_>,
        renderer: &iced::Renderer,
        operation: &mut dyn Operation,
    ) {
        self.content
            .as_overlay_mut()
            .operate(Layout::new(&self.node), renderer, operation);
    }

    fn update(
        &mut self,
        event: &Event,
        _layout: Layout<'_>,
        cursor: mouse::Cursor,
        renderer: &iced::Renderer,
        clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
    ) {
        self.content.as_overlay_mut().update(
            event,
            Layout::new(&self.node),
            cursor * self.transformation.inverse(),
            renderer,
            clipboard,
            shell,
        );
    }

    fn mouse_interaction(
        &self,
        _layout: Layout<'_>,
        cursor: mouse::Cursor,
        renderer: &iced::Renderer,
    ) -> mouse::Interaction {
        self.content.as_overlay().mouse_interaction(
            Layout::new(&self.node),
            cursor * self.transformation.inverse(),
            renderer,
        )
    }

    fn index(&self) -> f32 {
        self.content.as_overlay().index()
    }
}

impl<'a> From<Board<'a>> for Element<'a, Message> {
    fn from(board: Board<'a>) -> Self {
        Element::new(board)
    }
}
