//! What someone is typing in a field whose value is not text (`pz.text_input(draft=True)`).
//!
//! A number or a date goes through the app on every key: the text is parsed, limited and written
//! back. Halfway there it is often not valid yet ("-", "1." or the "1" of "15" in a field that
//! starts at 10), and writing the app's value back would fight with the person typing. `Draft`
//! keeps the typed text on the screen while the field has the focus and goes back to `value` when
//! it loses it, on Enter, or when the value changes for another reason (the arrow keys, a button).

use std::cell::RefCell;
use std::rc::Rc;

use iced::advanced::layout::{self, Layout};
use iced::advanced::widget::{self, Tree, Widget, tree};
use iced::advanced::{Clipboard, Shell, mouse, renderer};
use iced::keyboard::{self, key};
use iced::{Element, Event, Length, Rectangle, Size};

use crate::app::Message;

type Theme = iced::Theme;
type Renderer = iced::Renderer;

/// Where the field leaves the text of each key press.
pub type Typed = Rc<RefCell<Option<String>>>;

#[derive(Debug, Default)]
struct State {
    /// The text on the screen, while it is not the value's.
    text: Option<String>,
    /// The value the app answered to `text` with. Another one replaces the text.
    answer: Option<String>,
}

/// Builds the field with a text, telling `Typed` what is written in it.
type Build<'a> = Box<dyn Fn(&str, &Typed) -> Element<'a, Message> + 'a>;

pub struct Draft<'a> {
    field: Element<'a, Message>,
    /// The field with another text.
    build: Build<'a>,
    typed: Typed,
    value: String,
    /// The text `field` was built with.
    shown: String,
}

impl<'a> Draft<'a> {
    pub fn new(value: &str, build: impl Fn(&str, &Typed) -> Element<'a, Message> + 'a) -> Self {
        let typed = Typed::default();
        Self {
            field: build(value, &typed),
            build: Box::new(build),
            typed,
            value: value.to_owned(),
            shown: value.to_owned(),
        }
    }

    /// Shows the draft, or the value without one.
    fn sync(&mut self, tree: &mut Tree) {
        let text = tree
            .state
            .downcast_ref::<State>()
            .text
            .as_ref()
            .unwrap_or(&self.value);
        if *text != self.shown {
            self.shown = text.clone();
            self.field = (self.build)(&self.shown, &self.typed);
            tree.children[0].diff(&self.field);
        }
    }
}

impl Widget<Message, Theme, Renderer> for Draft<'_> {
    fn tag(&self) -> tree::Tag {
        tree::Tag::of::<State>()
    }

    fn state(&self) -> tree::State {
        tree::State::new(State::default())
    }

    fn children(&self) -> Vec<Tree> {
        vec![Tree::new(&self.field)]
    }

    fn diff(&self, tree: &mut Tree) {
        let state = tree.state.downcast_mut::<State>();
        if state.text.is_some() {
            match &state.answer {
                None => state.answer = Some(self.value.clone()),
                Some(answer) if *answer != self.value => *state = State::default(),
                Some(_) => {}
            }
        }
        tree.diff_children(std::slice::from_ref(&self.field));
    }

    fn size(&self) -> Size<Length> {
        self.field.as_widget().size()
    }

    fn size_hint(&self) -> Size<Length> {
        self.field.as_widget().size_hint()
    }

    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        self.sync(tree);
        self.field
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
        self.field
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
        self.field.as_widget_mut().update(
            &mut tree.children[0],
            event,
            layout,
            cursor,
            renderer,
            clipboard,
            shell,
            viewport,
        );
        if let Some(text) = self.typed.take() {
            *tree.state.downcast_mut::<State>() = State {
                text: Some(text),
                answer: None,
            };
            shell.invalidate_layout();
            return;
        }
        if tree.state.downcast_ref::<State>().text.is_none() {
            return;
        }
        let entered = matches!(
            event,
            Event::Keyboard(keyboard::Event::KeyPressed {
                key: keyboard::Key::Named(key::Named::Enter),
                ..
            })
        );
        if entered
            || !crate::focus::within(&mut self.field, &mut tree.children[0], layout, renderer)
        {
            *tree.state.downcast_mut::<State>() = State::default();
            shell.invalidate_layout();
            shell.request_redraw();
        }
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
        self.field.as_widget().draw(
            &tree.children[0],
            renderer,
            theme,
            style,
            layout,
            cursor,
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
        self.field.as_widget().mouse_interaction(
            &tree.children[0],
            layout,
            cursor,
            viewport,
            renderer,
        )
    }
}

impl<'a> From<Draft<'a>> for Element<'a, Message> {
    fn from(widget: Draft<'a>) -> Self {
        Element::new(widget)
    }
}
