//! `pz.tooltip`: a small label next to what the pointer rests on.
//!
//! Iced's tooltip appears the moment the pointer enters. This one waits (`delay`), so moving
//! across a toolbar doesn't flash one label after another; once one is shown, the next ones come
//! right away. A press, a key or the wheel hides it until the pointer comes back, and the keyboard
//! focus shows it too (Tab to an icon button tells what it does).

use std::cell::Cell;
use std::time::{Duration, Instant};

use iced::advanced::layout::{self, Layout};
use iced::advanced::widget::{self, Tree, Widget, tree};
use iced::advanced::{Clipboard, Shell, mouse, overlay, renderer};
use iced::{Element, Event, Length, Point, Rectangle, Size, Vector, touch, window};

use crate::app::Message;
use crate::popup::Place;

type Theme = iced::Theme;
type Renderer = iced::Renderer;

/// After one tooltip hides, the next ones show without waiting for this long.
const WARM: Duration = Duration::from_millis(300);

thread_local! {
    /// When a tooltip was last on the screen.
    static SHOWN: Cell<Option<Instant>> = const { Cell::new(None) };
}

#[derive(Debug, Default, Clone, Copy, PartialEq)]
enum State {
    #[default]
    Idle,
    /// The pointer rests on the content since then.
    Waiting(Instant),
    Open,
    /// Hidden by a press or a key until the pointer leaves.
    Muted,
}

#[derive(Debug, Default)]
struct Tip {
    state: State,
    cursor: Point,
    /// The focus moves seen last (`focus::moves`), and whether the focus is inside.
    moves: u64,
    focused: bool,
}

pub struct Tooltip<'a> {
    content: Element<'a, Message>,
    tip: Element<'a, Message>,
    /// `None`: it follows the pointer.
    place: Option<Place>,
    gap: f32,
    delay: Duration,
}

impl<'a> Tooltip<'a> {
    pub fn new(
        content: Element<'a, Message>,
        tip: Element<'a, Message>,
        place: Option<Place>,
        gap: f32,
        delay: Duration,
    ) -> Self {
        Self {
            content,
            tip,
            place,
            gap,
            delay,
        }
    }
}

impl Widget<Message, Theme, Renderer> for Tooltip<'_> {
    fn tag(&self) -> tree::Tag {
        tree::Tag::of::<Tip>()
    }

    fn state(&self) -> tree::State {
        tree::State::new(Tip {
            moves: crate::focus::moves(),
            ..Tip::default()
        })
    }

    fn children(&self) -> Vec<Tree> {
        vec![Tree::new(&self.content), Tree::new(&self.tip)]
    }

    fn diff(&self, tree: &mut Tree) {
        tree.diff_children(&[self.content.as_widget(), self.tip.as_widget()]);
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
        self.content
            .as_widget_mut()
            .layout(&mut tree.children[0], renderer, limits)
    }

    fn operate(
        &mut self,
        tree: &mut Tree,
        layout: Layout<'_>,
        renderer: &Renderer,
        operation: &mut dyn widget::Operation,
    ) {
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
        renderer: &Renderer,
        clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
        viewport: &Rectangle,
    ) {
        let now = crate::recorder::now();
        let tip = tree.state.downcast_mut::<Tip>();
        let was = tip.state;
        match event {
            Event::Mouse(mouse::Event::CursorMoved { .. } | mouse::Event::CursorLeft)
            | Event::Window(window::Event::RedrawRequested(_)) => {
                if tip.moves != crate::focus::moves() {
                    tip.moves = crate::focus::moves();
                    tip.focused = crate::focus::from_keyboard()
                        && crate::focus::within(
                            &mut self.content,
                            &mut tree.children[0],
                            layout,
                            renderer,
                        );
                    if !tip.focused && tip.state == State::Muted {
                        tip.state = State::Idle;
                    }
                }
                let over = cursor
                    .position_over(layout.bounds())
                    .filter(|at| viewport.contains(*at));
                if let Some(at) = over {
                    if self.place.is_none() && at != tip.cursor && tip.state == State::Open {
                        shell.request_redraw();
                    }
                    tip.cursor = at;
                }
                let warm = SHOWN
                    .get()
                    .is_some_and(|at| now.saturating_duration_since(at) < WARM);
                tip.state = match (tip.state, over.is_some() || tip.focused) {
                    (State::Muted, true) => State::Muted,
                    (_, false) => State::Idle,
                    (State::Idle, true) if warm || self.delay.is_zero() => State::Open,
                    (State::Idle, true) => State::Waiting(now),
                    (State::Waiting(since), true)
                        if now.saturating_duration_since(since) >= self.delay =>
                    {
                        State::Open
                    }
                    (state, true) => state,
                };
                if let State::Waiting(since) = tip.state {
                    shell.request_redraw_at(since + self.delay);
                }
                if tip.state == State::Open {
                    SHOWN.set(Some(now));
                }
            }
            Event::Mouse(mouse::Event::ButtonPressed(_) | mouse::Event::WheelScrolled { .. })
            | Event::Touch(touch::Event::FingerPressed { .. })
            | Event::Keyboard(iced::keyboard::Event::KeyPressed { .. })
                if tip.state != State::Idle =>
            {
                tip.state = State::Muted;
                tip.focused = false;
                SHOWN.set(None);
            }
            _ => {}
        }
        if (was == State::Open) != (tip.state == State::Open) {
            if was == State::Open && tip.state == State::Idle {
                SHOWN.set(Some(now));
            }
            shell.invalidate_layout();
            shell.request_redraw();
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
        renderer: &Renderer,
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
        renderer: &mut Renderer,
        theme: &Theme,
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
        renderer: &Renderer,
        viewport: &Rectangle,
        translation: Vector,
    ) -> Option<overlay::Element<'b, Message, Theme, Renderer>> {
        let tip = tree.state.downcast_ref::<Tip>();
        let (open, cursor) = (tip.state == State::Open, tip.cursor);
        let mut children = tree.children.iter_mut();
        let (content_tree, tip_tree) = (children.next()?, children.next()?);
        let content = self.content.as_widget_mut().overlay(
            content_tree,
            layout,
            renderer,
            viewport,
            translation,
        );
        let tip = open.then(|| {
            overlay::Element::new(Box::new(Overlay {
                tip: &mut self.tip,
                tree: tip_tree,
                anchor: layout.bounds() + translation,
                cursor: cursor + translation,
                place: self.place,
                gap: self.gap,
            }))
        });
        match (content, tip) {
            (None, None) => None,
            (Some(one), None) | (None, Some(one)) => Some(one),
            (Some(content), Some(tip)) => {
                Some(overlay::Group::with_children(vec![content, tip]).overlay())
            }
        }
    }
}

impl<'a> From<Tooltip<'a>> for Element<'a, Message> {
    fn from(tooltip: Tooltip<'a>) -> Self {
        Element::new(tooltip)
    }
}

struct Overlay<'a, 'b> {
    tip: &'b mut Element<'a, Message>,
    tree: &'b mut Tree,
    anchor: Rectangle,
    cursor: Point,
    place: Option<Place>,
    gap: f32,
}

impl overlay::Overlay<Message, Theme, Renderer> for Overlay<'_, '_> {
    fn layout(&mut self, renderer: &Renderer, bounds: Size) -> layout::Node {
        let limits = layout::Limits::new(Size::ZERO, bounds);
        let node = self
            .tip
            .as_widget_mut()
            .layout(self.tree, renderer, &limits);
        let size = node.size();
        let at = match &self.place {
            Some(place) => place.of(self.anchor, size, bounds),
            None => {
                let below = self.cursor.y + 16.0 + self.gap;
                let y = if below + size.height > bounds.height {
                    self.cursor.y - self.gap - size.height
                } else {
                    below
                };
                let x = self.cursor.x.min(bounds.width - size.width);
                Point::new(x.max(0.0), y.max(0.0))
            }
        };
        node.move_to(Point::new(at.x.round(), at.y.round()))
    }

    fn draw(
        &self,
        renderer: &mut Renderer,
        theme: &Theme,
        style: &renderer::Style,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
    ) {
        self.tip.as_widget().draw(
            self.tree,
            renderer,
            theme,
            style,
            layout,
            cursor,
            &layout.bounds(),
        );
    }
}
