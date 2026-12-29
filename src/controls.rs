//! Controls drawn by Pyzed instead of Iced: a switch whose knob slides (`pz.toggler`) and a
//! progress bar with no known end (`pz.progress_bar(value=None)`).

use std::time::{Duration, Instant};

use iced::advanced::layout::{self, Layout};
use iced::advanced::renderer::{self, Renderer as _};
use iced::advanced::widget::{self, Tree, Widget, tree};
use iced::advanced::{Clipboard, Shell, mouse, text};
use iced::{
    Background, Border, Color, Element, Event, Length, Rectangle, Size, alignment, border, touch,
    window,
};

use crate::animation::fade;
use crate::app::Message;
use crate::widget::PyMsg;

type Theme = iced::Theme;
type Renderer = iced::Renderer;
type Paragraph = <Renderer as text::Renderer>::Paragraph;

/// How long the knob of a switch takes to slide.
const SLIDE: Duration = Duration::from_millis(140);
/// Between the switch and its label.
pub const LABEL_GAP: f32 = 8.0;

/// The colors of a switch; `None` takes the theme's.
#[derive(Debug, Clone, Copy, Default)]
pub struct SwitchStyle {
    pub on: Option<Color>,
    pub off: Option<Color>,
    pub border: Option<Color>,
    pub knob: Option<Color>,
    pub text: Option<Color>,
}

pub struct Switch {
    checked: bool,
    label: Option<String>,
    on_toggle: Option<PyMsg>,
    size: f32,
    text_size: Option<f32>,
    style: SwitchStyle,
}

#[derive(Default)]
struct SwitchState {
    label: widget::text::State<Paragraph>,
    /// Where the knob goes (`true`: on), and when it started to.
    target: Option<bool>,
    since: Option<Instant>,
    /// How far it was from there then (0–1).
    from: f32,
    /// Where it is drawn, from 0 (off) to 1 (on).
    at: f32,
    hovered: bool,
}

impl Switch {
    pub fn new(
        checked: bool,
        label: Option<String>,
        on_toggle: Option<PyMsg>,
        size: f32,
        text_size: Option<f32>,
        style: SwitchStyle,
    ) -> Self {
        Self {
            checked,
            label,
            on_toggle,
            size,
            text_size,
            style,
        }
    }
}

fn mix(a: Color, b: Color, t: f32) -> Color {
    Color {
        r: a.r + (b.r - a.r) * t,
        g: a.g + (b.g - a.g) * t,
        b: a.b + (b.b - a.b) * t,
        a: a.a + (b.a - a.a) * t,
    }
}

impl Widget<Message, Theme, Renderer> for Switch {
    fn tag(&self) -> tree::Tag {
        tree::Tag::of::<SwitchState>()
    }

    fn state(&self) -> tree::State {
        tree::State::new(SwitchState {
            target: Some(self.checked),
            at: f32::from(u8::from(self.checked)),
            ..SwitchState::default()
        })
    }

    fn size(&self) -> Size<Length> {
        Size::new(Length::Shrink, Length::Shrink)
    }

    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        let state = tree.state.downcast_mut::<SwitchState>();
        layout::next_to_each_other(
            limits,
            if self.label.is_some() { LABEL_GAP } else { 0.0 },
            |_| layout::Node::new(Size::new((self.size * 1.8).round(), self.size)),
            |limits| match self.label.as_deref() {
                Some(label) => widget::text::layout(
                    &mut state.label,
                    renderer,
                    limits,
                    label,
                    widget::text::Format {
                        width: Length::Shrink,
                        height: Length::Shrink,
                        size: self.text_size.map(Into::into),
                        align_y: alignment::Vertical::Top,
                        ..widget::text::Format::default()
                    },
                ),
                None => layout::Node::new(Size::ZERO),
            },
        )
    }

    fn update(
        &mut self,
        tree: &mut Tree,
        event: &Event,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        _renderer: &Renderer,
        _clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
        viewport: &Rectangle,
    ) {
        let state = tree.state.downcast_mut::<SwitchState>();
        let over = cursor.is_over(layout.bounds()) && cursor.is_over(*viewport);
        if over != state.hovered {
            state.hovered = over;
            shell.request_redraw();
        }
        match event {
            Event::Mouse(mouse::Event::ButtonPressed(mouse::Button::Left))
            | Event::Touch(touch::Event::FingerPressed { .. })
                if over =>
            {
                if let Some(on_toggle) = &self.on_toggle {
                    shell.publish(Message::Toggle(on_toggle.clone(), !self.checked));
                    shell.capture_event();
                }
            }
            Event::Window(window::Event::RedrawRequested(now)) => {
                let goal = f32::from(u8::from(self.checked));
                if state.target != Some(self.checked) {
                    state.target = Some(self.checked);
                    state.from = state.at;
                    state.since = Some(*now);
                }
                if let Some(since) = state.since {
                    let t = if crate::animation::settled() {
                        1.0
                    } else {
                        now.saturating_duration_since(since).as_secs_f32() / SLIDE.as_secs_f32()
                    };
                    if t >= 1.0 {
                        state.at = goal;
                        state.since = None;
                    } else {
                        let eased = 1.0 - (1.0 - t).powi(3);
                        state.at = state.from + (goal - state.from) * eased;
                        shell.request_redraw();
                    }
                }
            }
            _ => {}
        }
    }

    fn mouse_interaction(
        &self,
        _tree: &Tree,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        _viewport: &Rectangle,
        _renderer: &Renderer,
    ) -> mouse::Interaction {
        match (cursor.is_over(layout.bounds()), &self.on_toggle) {
            (true, Some(_)) => mouse::Interaction::Pointer,
            (true, None) => mouse::Interaction::NotAllowed,
            _ => mouse::Interaction::None,
        }
    }

    fn draw(
        &self,
        tree: &Tree,
        renderer: &mut Renderer,
        theme: &Theme,
        style: &renderer::Style,
        layout: Layout<'_>,
        _cursor: mouse::Cursor,
        viewport: &Rectangle,
    ) {
        let state = tree.state.downcast_ref::<SwitchState>();
        let palette = theme.extended_palette();
        let on = self.style.on.unwrap_or(palette.primary.strong.color);
        let off = self.style.off.unwrap_or(palette.background.strong.color);
        let knob = self.style.knob.unwrap_or(palette.primary.strong.text);
        let edge = self.style.border.unwrap_or(Color::TRANSPARENT);
        let text = self.style.text.unwrap_or(style.text_color);
        let mut track = mix(off, on, state.at);
        if state.hovered && self.on_toggle.is_some() {
            track = mix(track, text, 0.1);
        }
        let mut parts = layout.children();
        let Some(track_layout) = parts.next() else {
            return;
        };
        let bounds = track_layout.bounds();
        renderer.fill_quad(
            renderer::Quad {
                bounds,
                border: Border {
                    color: fade(mix(edge, Color { a: 0.0, ..on }, state.at)),
                    width: 1.0,
                    radius: border::radius(bounds.height / 2.0),
                    ..Border::default()
                },
                ..renderer::Quad::default()
            },
            Background::Color(fade(track)),
        );
        let room = (bounds.height * 0.14).round().max(2.0);
        let side = bounds.height - 2.0 * room;
        renderer.fill_quad(
            renderer::Quad {
                bounds: Rectangle {
                    x: bounds.x + room + (bounds.width - side - 2.0 * room) * state.at,
                    y: bounds.y + room,
                    width: side,
                    height: side,
                },
                border: border::rounded(side / 2.0),
                // The knob is between two pixels while it slides.
                snap: state.since.is_none(),
                ..renderer::Quad::default()
            },
            Background::Color(fade(knob)),
        );
        if self.label.is_some()
            && let Some(label) = parts.next()
        {
            iced::advanced::widget::text::draw(
                renderer,
                style,
                label.bounds(),
                state.label.raw(),
                widget::text::Style {
                    color: Some(fade(text)),
                },
                viewport,
            );
        }
    }
}

impl<'a> From<Switch> for Element<'a, Message> {
    fn from(switch: Switch) -> Self {
        Element::new(switch)
    }
}

/// How long the bar of `Busy` takes to cross.
const CROSSING: f32 = 1.4;

/// A progress bar for work whose end is not known: a segment that crosses it over and over. It
/// draws itself, without messages or new views, and only while it is on the screen.
pub struct Busy {
    pub width: Length,
    pub height: Length,
    pub radius: f32,
    pub bar: Option<Color>,
    pub rail: Option<Color>,
}

#[derive(Default)]
struct BusyState {
    start: Option<Instant>,
    /// From 0 to 1 along the way.
    at: f32,
}

impl Widget<Message, Theme, Renderer> for Busy {
    fn tag(&self) -> tree::Tag {
        tree::Tag::of::<BusyState>()
    }

    fn state(&self) -> tree::State {
        tree::State::new(BusyState::default())
    }

    fn size(&self) -> Size<Length> {
        Size::new(self.width, self.height)
    }

    fn layout(
        &mut self,
        _tree: &mut Tree,
        _renderer: &Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        layout::atomic(limits, self.width, self.height)
    }

    fn update(
        &mut self,
        tree: &mut Tree,
        event: &Event,
        layout: Layout<'_>,
        _cursor: mouse::Cursor,
        _renderer: &Renderer,
        _clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
        viewport: &Rectangle,
    ) {
        if let Event::Window(window::Event::RedrawRequested(now)) = event
            && layout.bounds().intersects(viewport)
        {
            let state = tree.state.downcast_mut::<BusyState>();
            let start = *state.start.get_or_insert(*now);
            if crate::animation::settled() {
                state.at = 0.5;
                return;
            }
            let t = now.saturating_duration_since(start).as_secs_f32() / CROSSING;
            state.at = t.fract();
            shell.request_redraw_at(*now + crate::animation::LOOP_FRAME);
        }
    }

    fn draw(
        &self,
        tree: &Tree,
        renderer: &mut Renderer,
        theme: &Theme,
        _style: &renderer::Style,
        layout: Layout<'_>,
        _cursor: mouse::Cursor,
        _viewport: &Rectangle,
    ) {
        let palette = theme.extended_palette();
        let bounds = layout.bounds();
        let mut fill = |bounds: Rectangle, color: Color| {
            if bounds.width > 0.0 && bounds.height > 0.0 {
                renderer.fill_quad(
                    renderer::Quad {
                        bounds,
                        border: border::rounded(self.radius),
                        snap: false,
                        ..renderer::Quad::default()
                    },
                    Background::Color(fade(color)),
                );
            }
        };
        fill(bounds, self.rail.unwrap_or(palette.background.strong.color));
        let state = tree.state.downcast_ref::<BusyState>();
        // It speeds up and slows down, and grows in from one end and out of the other.
        let ease = |t: f32| t * t * (3.0 - 2.0 * t);
        let (from, to) = (
            ease((state.at * 1.25 - 0.25).clamp(0.0, 1.0)),
            ease((state.at * 1.25).clamp(0.0, 1.0)),
        );
        let bar = Rectangle {
            x: bounds.x + bounds.width * from,
            width: bounds.width * (to - from),
            ..bounds
        };
        fill(bar, self.bar.unwrap_or(palette.primary.base.color));
    }
}

impl<'a> From<Busy> for Element<'a, Message> {
    fn from(busy: Busy) -> Self {
        Element::new(busy)
    }
}
