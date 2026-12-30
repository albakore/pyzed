//! Texts of one line that end in "…" when they do not fit, and rows where such a text gives way to
//! the rest: the icons and buttons after it keep their size instead of being pushed out.

use std::cell::Cell;
use std::rc::Rc;

use iced::advanced::layout::{self, Layout};
use iced::advanced::text::{self, Paragraph as _, Renderer as _, paragraph};
use iced::advanced::widget::{self, Tree, Widget, tree};
use iced::advanced::{Clipboard, Shell, mouse, overlay, renderer};
use iced::{Element, Event, Length, Rectangle, Size, Vector};

use crate::app::Message;

type Paragraph = <iced::Renderer as text::Renderer>::Paragraph;
type Plain = paragraph::Plain<Paragraph>;

/// Rounding of the layout: a text this much wider than its space still fits.
const SLACK: f32 = 0.5;

/// `text` cut so that with "…" it takes at most `max`, or `None` when it fits whole.
pub fn cut(whole: &Plain, max: f32) -> Option<String> {
    let content = whole.content();
    let width = whole.min_width();
    if width <= max + SLACK {
        return None;
    }
    let measure = |content: &str| {
        Paragraph::with_text(text::Text {
            bounds: Size::INFINITE,
            ..whole.as_text().with_content(content)
        })
        .min_width()
    };
    if max <= 0.0 || measure("…") > max + SLACK {
        return Some(String::new());
    }
    // How many characters fit, between `low` (they do) and `high` (they do not). The guess is the
    // share of the text its space allows, so a few measures are enough.
    let ends: Vec<usize> = content.char_indices().map(|(i, _)| i).collect();
    let (mut low, mut high) = (0, ends.len());
    let mut guess = ((max / width) * ends.len() as f32) as usize;
    let mut best = String::from("…");
    while high - low > 1 {
        let n = guess.clamp(low + 1, high - 1);
        let candidate = format!("{}…", content[..ends[n]].trim_end());
        let taken = measure(&candidate);
        if taken <= max + SLACK {
            (low, best) = (n, candidate);
        } else {
            high = n;
        }
        let missing = (max - taken) / (width / ends.len() as f32);
        guess = (n as f32 + missing).max(0.0) as usize;
        if guess <= low || guess >= high {
            guess = usize::midpoint(low, high);
        }
    }
    Some(best)
}

/// What a row leaves to one of its children, and what that child would take whole.
#[derive(Debug)]
pub struct Cap {
    max: Cell<f32>,
    natural: Cell<f32>,
}

impl Default for Cap {
    fn default() -> Self {
        Self {
            max: Cell::new(f32::INFINITY),
            natural: Cell::new(0.0),
        }
    }
}

#[derive(Default)]
struct State {
    whole: Plain,
    /// The text cut for `space`, kept while a row tries others.
    cut: Option<Plain>,
    space: f32,
    /// Whether the last layout shows `cut`.
    shows_cut: bool,
}

impl State {
    fn shown(&self) -> &Plain {
        match &self.cut {
            Some(cut) if self.shows_cut => cut,
            _ => &self.whole,
        }
    }
}

/// A text of one line that ends in "…" when it does not fit.
pub struct Ellipsis {
    pub content: String,
    pub format: widget::text::Format<iced::Font>,
    pub color: Option<iced::Color>,
}

impl Widget<Message, iced::Theme, iced::Renderer> for Ellipsis {
    fn tag(&self) -> tree::Tag {
        tree::Tag::of::<State>()
    }

    fn state(&self) -> tree::State {
        tree::State::new(State::default())
    }

    fn size(&self) -> Size<Length> {
        Size::new(self.format.width, self.format.height)
    }

    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &iced::Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        let state = tree.state.downcast_mut::<State>();
        let format = self.format;
        layout::sized(limits, format.width, format.height, |limits| {
            let space = limits.max().width.max(0.0);
            let definition = |content| text::Text {
                content,
                bounds: Size::INFINITE,
                size: format.size.unwrap_or_else(|| renderer.default_size()),
                line_height: format.line_height,
                font: format.font.unwrap_or_else(|| renderer.default_font()),
                align_x: format.align_x,
                align_y: format.align_y,
                shaping: format.shaping,
                wrapping: text::Wrapping::None,
                letter_spacing: format.letter_spacing,
            };
            if state.whole.update(definition(self.content.as_str())) {
                // Here and not where it is cut: a row measures it first with all the room.
                state.cut = None;
            }
            let whole = state.whole.min_bounds();
            state.shows_cut = whole.width > space + SLACK;
            if !state.shows_cut {
                return whole;
            }
            if space <= 0.0 {
                return Size::new(0.0, whole.height);
            }
            if state.cut.is_none() || state.space != space {
                state.space = space;
                state.cut = cut(&state.whole, space)
                    .map(|content| Plain::new(definition("").with_content(content)));
            }
            Size::new(state.shown().min_width().min(space), whole.height)
        })
    }

    fn draw(
        &self,
        tree: &Tree,
        renderer: &mut iced::Renderer,
        _theme: &iced::Theme,
        defaults: &renderer::Style,
        layout: Layout<'_>,
        _cursor: mouse::Cursor,
        viewport: &Rectangle,
    ) {
        let state = tree.state.downcast_ref::<State>();
        if layout.bounds().width <= 0.0 {
            return;
        }
        widget::text::draw(
            renderer,
            defaults,
            layout.bounds(),
            state.shown().raw(),
            widget::text::Style {
                color: self.color.map(crate::animation::fade),
            },
            viewport,
        );
    }

    fn operate(
        &mut self,
        _tree: &mut Tree,
        layout: Layout<'_>,
        _renderer: &iced::Renderer,
        operation: &mut dyn widget::Operation,
    ) {
        operation.text(None, layout.bounds(), &self.content);
    }
}

impl<'a> From<Ellipsis> for Element<'a, Message> {
    fn from(widget: Ellipsis) -> Self {
        Element::new(widget)
    }
}

/// A child of a [`GiveWay`] row that takes at most what the row leaves it.
pub struct Capped<'a> {
    content: Element<'a, Message>,
    cap: Rc<Cap>,
}

impl<'a> Capped<'a> {
    pub fn new(content: Element<'a, Message>, cap: Rc<Cap>) -> Self {
        Self { content, cap }
    }
}

impl Widget<Message, iced::Theme, iced::Renderer> for Capped<'_> {
    fn tag(&self) -> tree::Tag {
        self.content.as_widget().tag()
    }

    fn state(&self) -> tree::State {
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
        renderer: &iced::Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        let max = self.cap.max.get();
        let limits = layout::Limits::with_compression(
            Size::new(0.0, limits.min().height),
            Size::new(max, limits.max().height),
            limits.compression(),
        );
        let node = self.content.as_widget_mut().layout(tree, renderer, &limits);
        if max.is_infinite() {
            self.cap.natural.set(node.size().width);
        }
        node
    }

    fn operate(
        &mut self,
        tree: &mut Tree,
        layout: Layout<'_>,
        renderer: &iced::Renderer,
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
        renderer: &iced::Renderer,
        clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
        viewport: &Rectangle,
    ) {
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
        renderer: &iced::Renderer,
    ) -> mouse::Interaction {
        self.content
            .as_widget()
            .mouse_interaction(tree, layout, cursor, viewport, renderer)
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
        self.content
            .as_widget()
            .draw(tree, renderer, theme, style, layout, cursor, viewport);
    }

    fn overlay<'b>(
        &'b mut self,
        tree: &'b mut Tree,
        layout: Layout<'b>,
        renderer: &iced::Renderer,
        viewport: &Rectangle,
        translation: Vector,
    ) -> Option<overlay::Element<'b, Message, iced::Theme, iced::Renderer>> {
        self.content
            .as_widget_mut()
            .overlay(tree, layout, renderer, viewport, translation)
    }
}

impl<'a> From<Capped<'a>> for Element<'a, Message> {
    fn from(widget: Capped<'a>) -> Self {
        Element::new(widget)
    }
}

/// What a child of a [`GiveWay`] row does when there is not enough room.
pub enum Child {
    /// It has a text that ends in "…" sooner.
    Gives(Rc<Cap>),
    /// It takes whatever is left, if anything.
    Fills,
    /// It keeps its size.
    Keeps,
}

/// A row whose texts with "…" (also the ones in its buttons) take only what the other children leave.
pub struct GiveWay<'a> {
    row: Element<'a, Message>,
    children: Vec<Child>,
    spacing: f32,
    /// The horizontal padding of `row`.
    padding: f32,
}

impl<'a> GiveWay<'a> {
    pub fn new(
        row: impl Into<Element<'a, Message>>,
        children: Vec<Child>,
        spacing: f32,
        padding: f32,
    ) -> Self {
        Self {
            row: row.into(),
            children,
            spacing,
            padding,
        }
    }

    fn giving(&self) -> impl Iterator<Item = &Rc<Cap>> {
        self.children.iter().filter_map(|child| match child {
            Child::Gives(cap) => Some(cap),
            _ => None,
        })
    }
}

/// Shares `space` among texts that would take `natural`: the short ones stay whole and the long ones
/// get the same.
fn share(natural: &[f32], space: f32) -> Vec<f32> {
    let mut order: Vec<usize> = (0..natural.len()).collect();
    order.sort_by(|a, b| natural[*a].total_cmp(&natural[*b]));
    let mut left = space.max(0.0);
    let mut shares = vec![0.0; natural.len()];
    for (done, i) in order.into_iter().enumerate() {
        shares[i] = natural[i].min(left / (natural.len() - done) as f32);
        left -= shares[i];
    }
    shares
}

impl Widget<Message, iced::Theme, iced::Renderer> for GiveWay<'_> {
    fn tag(&self) -> tree::Tag {
        self.row.as_widget().tag()
    }

    fn state(&self) -> tree::State {
        self.row.as_widget().state()
    }

    fn children(&self) -> Vec<Tree> {
        self.row.as_widget().children()
    }

    fn diff(&self, tree: &mut Tree) {
        self.row.as_widget().diff(tree);
    }

    fn adopt(&self, tree: &mut Tree) -> bool {
        self.row.as_widget().adopt(tree)
    }

    fn size(&self) -> Size<Length> {
        self.row.as_widget().size()
    }

    fn size_hint(&self) -> Size<Length> {
        self.row.as_widget().size_hint()
    }

    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &iced::Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        for cap in self.giving() {
            cap.max.set(f32::INFINITY);
        }
        // Each child that gives way tells what it takes whole.
        let node = self.row.as_widget_mut().layout(tree, renderer, limits);
        let gaps = self.spacing * self.children.len().saturating_sub(1) as f32;
        let used: f32 = node.children().iter().map(|child| child.size().width).sum();
        let room = limits.width(self.size().width).max().width - self.padding - gaps;
        // Everything fits: the usual case, laid out once.
        if !room.is_finite() || used <= room + SLACK {
            return node;
        }
        // The first of them took it all. What do the others need when these take nothing?
        let natural: Vec<f32> = self.giving().map(|cap| cap.natural.get()).collect();
        for cap in self.giving() {
            cap.max.set(0.0);
        }
        let without = self.row.as_widget_mut().layout(tree, renderer, limits);
        let others: f32 = without
            .children()
            .iter()
            .zip(&self.children)
            .filter(|(_, child)| matches!(child, Child::Keeps))
            .map(|(node, _)| node.size().width)
            .sum();
        for (cap, share) in self.giving().zip(share(&natural, room - others)) {
            cap.max.set(share);
        }
        self.row.as_widget_mut().layout(tree, renderer, limits)
    }

    fn operate(
        &mut self,
        tree: &mut Tree,
        layout: Layout<'_>,
        renderer: &iced::Renderer,
        operation: &mut dyn widget::Operation,
    ) {
        self.row
            .as_widget_mut()
            .operate(tree, layout, renderer, operation);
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
        self.row.as_widget_mut().update(
            tree, event, layout, cursor, renderer, clipboard, shell, viewport,
        );
    }

    fn mouse_interaction(
        &self,
        tree: &Tree,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
        renderer: &iced::Renderer,
    ) -> mouse::Interaction {
        self.row
            .as_widget()
            .mouse_interaction(tree, layout, cursor, viewport, renderer)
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
        self.row
            .as_widget()
            .draw(tree, renderer, theme, style, layout, cursor, viewport);
    }

    fn overlay<'b>(
        &'b mut self,
        tree: &'b mut Tree,
        layout: Layout<'b>,
        renderer: &iced::Renderer,
        viewport: &Rectangle,
        translation: Vector,
    ) -> Option<overlay::Element<'b, Message, iced::Theme, iced::Renderer>> {
        self.row
            .as_widget_mut()
            .overlay(tree, layout, renderer, viewport, translation)
    }
}

impl<'a> From<GiveWay<'a>> for Element<'a, Message> {
    fn from(widget: GiveWay<'a>) -> Self {
        Element::new(widget)
    }
}

#[cfg(test)]
mod tests {
    use super::share;

    #[test]
    fn short_texts_stay_whole_and_long_ones_share_the_rest() {
        assert_eq!(share(&[10.0, 20.0], 100.0), [10.0, 20.0]);
        assert_eq!(share(&[300.0, 20.0, 200.0], 120.0), [50.0, 20.0, 50.0]);
        assert_eq!(share(&[30.0, 20.0], -5.0), [0.0, 0.0]);
        assert!(share(&[], 10.0).is_empty());
    }
}
