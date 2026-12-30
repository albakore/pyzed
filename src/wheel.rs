//! A mouse wheel that moves a row sideways (`pz.scrollable(direction="horizontal", flip_wheel=True)`).
//!
//! Most wheels only turn one way, so a horizontal list (a tab bar, a strip of thumbnails) can't be
//! scrolled with them without holding Shift. `FlipWheel` hands the turn of the wheel to the list as
//! a sideways one; when there is nothing left to scroll, the page around it moves as usual.

use iced::advanced::layout::{self, Layout};
use iced::advanced::widget::{self, Tree, Widget};
use iced::advanced::{Clipboard, Shell, mouse, overlay, renderer};
use iced::mouse::ScrollDelta;
use iced::{Element, Event, Length, Rectangle, Size, Vector};

pub struct FlipWheel<'a, Message, Theme, Renderer> {
    content: Element<'a, Message, Theme, Renderer>,
}

impl<'a, Message, Theme, Renderer> FlipWheel<'a, Message, Theme, Renderer> {
    pub fn new(content: impl Into<Element<'a, Message, Theme, Renderer>>) -> Self {
        Self {
            content: content.into(),
        }
    }
}

/// The wheel event with its turn sideways, if it only goes up or down.
fn sideways(event: &Event) -> Option<Event> {
    let Event::Mouse(mouse::Event::WheelScrolled { delta, phase }) = event else {
        return None;
    };
    let delta = match *delta {
        ScrollDelta::Lines { x: 0.0, y } => ScrollDelta::Lines { x: y, y: 0.0 },
        ScrollDelta::Pixels { x: 0.0, y } => ScrollDelta::Pixels { x: y, y: 0.0 },
        _ => return None,
    };
    Some(Event::Mouse(mouse::Event::WheelScrolled {
        delta,
        phase: *phase,
    }))
}

impl<Message, Theme, Renderer> Widget<Message, Theme, Renderer>
    for FlipWheel<'_, Message, Theme, Renderer>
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
        let flipped = sideways(event);
        self.content.as_widget_mut().update(
            tree,
            flipped.as_ref().unwrap_or(event),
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

impl<'a, Message, Theme, Renderer> From<FlipWheel<'a, Message, Theme, Renderer>>
    for Element<'a, Message, Theme, Renderer>
where
    Message: 'a,
    Theme: 'a,
    Renderer: iced::advanced::Renderer + 'a,
{
    fn from(widget: FlipWheel<'a, Message, Theme, Renderer>) -> Self {
        Element::new(widget)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn only_vertical_turns_go_sideways() {
        let turn = |x, y| {
            Event::Mouse(mouse::Event::WheelScrolled {
                delta: ScrollDelta::Lines { x, y },
                phase: mouse::ScrollPhase::Moved,
            })
        };
        assert_eq!(sideways(&turn(0.0, -2.0)), Some(turn(-2.0, 0.0)));
        assert_eq!(sideways(&turn(1.0, -2.0)), None);
    }
}
