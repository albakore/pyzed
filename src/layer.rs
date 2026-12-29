//! Dialogs and notifications over a part of the window (`ui.layer`, `ui.dialog_layer`,
//! `ui.toasts`).
//!
//! `pz.layer(base, content)` draws `content` over `base`, inside its area. While a modal layer is
//! open it has the pointer and the keyboard for itself: presses, the wheel and typing don't reach
//! what is under it, the focus moves into it when it opens (and back when it closes), Tab stays
//! among its fields, and Escape or a press outside sends `on_dismiss`.
//!
//! Layers around each other (`toasts(dialog_layer(page, dialog))`) are built as one `Layers`
//! widget whose first child is always the page, and the root of a window always is one. A dialog
//! that opens or closes then never moves the page to another place in the tree, so it keeps its
//! scroll positions, its text cursors and its animations.

use iced::advanced::layout::{self, Layout};
use iced::advanced::renderer::{self, Renderer as _};
use iced::advanced::widget::{self, Tree, Widget, tree};
use iced::advanced::{Clipboard, Shell, mouse, overlay};
use iced::alignment::{Horizontal, Vertical};
use iced::{
    Background, Color, Element, Event, Length, Padding, Point, Rectangle, Size, Vector, keyboard,
    touch,
};

use crate::app::Message;
use crate::focus::{self, Note};

type Theme = iced::Theme;
type Renderer = iced::Renderer;

/// Where a layer puts its content and what it does with the events around it.
#[derive(Debug, Clone)]
pub struct LayerProps {
    pub on_dismiss: Option<crate::widget::PyMsg>,
    pub backdrop: Option<Color>,
    /// Keeps the pointer and the keyboard from what is under it.
    pub modal: bool,
    pub align_x: Horizontal,
    pub align_y: Vertical,
    pub padding: Padding,
}

/// One layer over the page.
pub struct Layer<'a> {
    /// `None`: closed.
    pub content: Option<Element<'a, Message>>,
    pub props: LayerProps,
}

/// The page and the layers over it, from the lowest to the highest.
pub struct Layers<'a> {
    page: Element<'a, Message>,
    layers: Vec<Layer<'a>>,
}

/// What each layer remembers, by its place from the page up.
#[derive(Debug, Default)]
struct State(Vec<Opened>);

#[derive(Debug, Default, Clone, Copy)]
struct Opened {
    /// The layer opened and took the focus.
    entered: bool,
    /// The field under it that had the focus then: in the page (0) or a lower layer (1...), and
    /// its place among the fields there.
    focused: Option<(usize, usize)>,
}

impl<'a> Layers<'a> {
    pub fn new(page: Element<'a, Message>, layers: Vec<Layer<'a>>) -> Self {
        Self { page, layers }
    }

    /// The highest layer that takes every event, if one is open.
    fn modal(&self) -> Option<usize> {
        self.layers
            .iter()
            .rposition(|layer| layer.props.modal && layer.content.is_some())
    }

    /// The page (0) and what each open layer shows (1...).
    fn part(&mut self, i: usize) -> Option<&mut Element<'a, Message>> {
        match i {
            0 => Some(&mut self.page),
            _ => self.layers.get_mut(i - 1)?.content.as_mut(),
        }
    }

    /// Moves the focus into the layers that opened since the last event, and back to where it was
    /// from the ones that closed.
    fn follow_focus(&mut self, tree: &mut Tree, layout: Layout<'_>, renderer: &Renderer) {
        let Tree {
            state, children, ..
        } = tree;
        let state = state.downcast_mut::<State>();
        state.0.resize(self.layers.len(), Opened::default());
        let places: Vec<Layout<'_>> = layout.children().collect();
        // The highest first: a dialog over a dialog gives the focus back to the lower one.
        for i in (0..self.layers.len()).rev() {
            let open = self.layers[i].props.modal && self.layers[i].content.is_some();
            let was = state.0[i];
            if open && !was.entered {
                let mut focused = None;
                for below in 0..=i {
                    if let Some(part) = self.part(below) {
                        let left =
                            focus::leave(part, &mut children[below], places[below], renderer);
                        focused = left.map(|field| (below, field)).or(focused);
                    }
                }
                state.0[i] = Opened {
                    entered: true,
                    focused,
                };
                if let Some(content) = self.part(i + 1) {
                    focus::enter(content, &mut children[i + 1], places[i + 1], renderer);
                }
            } else if !open && was.entered {
                state.0[i] = Opened::default();
                let covered = self.modal().is_some_and(|top| top >= i);
                if let Some((below, field)) = was.focused.filter(|_| !covered)
                    && let Some(part) = self.part(below)
                {
                    focus::restore(field, part, &mut children[below], places[below], renderer);
                }
            }
        }
    }
}

fn is_press(event: &Event) -> bool {
    matches!(
        event,
        Event::Mouse(mouse::Event::ButtonPressed(_))
            | Event::Touch(touch::Event::FingerPressed { .. })
    )
}

impl Widget<Message, Theme, Renderer> for Layers<'_> {
    fn tag(&self) -> tree::Tag {
        tree::Tag::of::<State>()
    }

    fn state(&self) -> tree::State {
        tree::State::new(State::default())
    }

    fn children(&self) -> Vec<Tree> {
        std::iter::once(Tree::new(&self.page))
            .chain(
                self.layers
                    .iter()
                    .map(|layer| layer.content.as_ref().map_or_else(Tree::empty, Tree::new)),
            )
            .collect()
    }

    fn diff(&self, tree: &mut Tree) {
        tree.children
            .resize_with(self.layers.len() + 1, Tree::empty);
        tree.children[0].diff(&self.page);
        for (layer, tree) in self.layers.iter().zip(&mut tree.children[1..]) {
            match &layer.content {
                Some(content) => tree.diff(content),
                None => *tree = Tree::empty(),
            }
        }
    }

    fn size(&self) -> Size<Length> {
        // Something to show over the page takes the room there is, like a stack that fills.
        if self.layers.iter().any(|layer| layer.content.is_some()) {
            Size::new(Length::Fill, Length::Fill)
        } else {
            self.page.as_widget().size()
        }
    }

    fn size_hint(&self) -> Size<Length> {
        self.size()
    }

    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        let page = self
            .page
            .as_widget_mut()
            .layout(&mut tree.children[0], renderer, limits);
        let size = if self.layers.iter().any(|layer| layer.content.is_some()) {
            limits.width(Length::Fill).height(Length::Fill).resolve(
                Length::Fill,
                Length::Fill,
                page.size(),
            )
        } else {
            page.size()
        };
        let mut nodes = vec![page];
        for (layer, tree) in self.layers.iter_mut().zip(&mut tree.children[1..]) {
            let Some(content) = &mut layer.content else {
                nodes.push(layout::Node::new(Size::ZERO));
                continue;
            };
            let padding = layer.props.padding;
            let room = Size::new(
                (size.width - padding.x()).max(0.0),
                (size.height - padding.y()).max(0.0),
            );
            let limits = layout::Limits::new(Size::ZERO, room);
            let node = content.as_widget_mut().layout(tree, renderer, &limits);
            let free = Size::new(
                room.width - node.size().width,
                room.height - node.size().height,
            );
            let x = match layer.props.align_x {
                Horizontal::Left => 0.0,
                Horizontal::Center => free.width / 2.0,
                Horizontal::Right => free.width,
            };
            let y = match layer.props.align_y {
                Vertical::Top => 0.0,
                Vertical::Center => free.height / 2.0,
                Vertical::Bottom => free.height,
            };
            // On whole pixels: a centered dialog would draw blurred lines otherwise.
            nodes.push(node.move_to(Point::new(
                (padding.left + x.max(0.0)).round(),
                (padding.top + y.max(0.0)).round(),
            )));
        }
        layout::Node::with_children(size, nodes)
    }

    fn operate(
        &mut self,
        tree: &mut Tree,
        layout: Layout<'_>,
        renderer: &Renderer,
        operation: &mut dyn widget::Operation,
    ) {
        let mut trees = tree.children.iter_mut();
        let mut places = layout.children();
        let (Some(page_tree), Some(place)) = (trees.next(), places.next()) else {
            return;
        };
        self.page
            .as_widget_mut()
            .operate(page_tree, place, renderer, operation);
        for ((layer, tree), place) in self.layers.iter_mut().zip(trees).zip(places) {
            let Some(content) = &mut layer.content else {
                continue;
            };
            let modal = layer.props.modal;
            if modal {
                operation.custom(None, place.bounds(), &mut Note::TrapStart);
            }
            content
                .as_widget_mut()
                .operate(tree, place, renderer, operation);
            if modal {
                operation.custom(None, place.bounds(), &mut Note::TrapEnd);
            }
        }
    }

    fn update(
        &mut self,
        tree: &mut Tree,
        event: &Event,
        layout: Layout<'_>,
        mut cursor: mouse::Cursor,
        renderer: &Renderer,
        clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
        viewport: &Rectangle,
    ) {
        if !self.layers.is_empty() || !tree.state.downcast_ref::<State>().0.is_empty() {
            self.follow_focus(tree, layout, renderer);
        }
        let mut trees = tree.children.iter_mut();
        let mut places = layout.children();
        let (Some(page_tree), Some(page_place)) = (trees.next(), places.next()) else {
            return;
        };
        let layers = self.layers.iter_mut().zip(trees).zip(places);
        for ((layer, tree), place) in layers.collect::<Vec<_>>().into_iter().rev() {
            let Some(content) = &mut layer.content else {
                continue;
            };
            let over = cursor.is_over(place.bounds());
            content.as_widget_mut().update(
                tree, event, place, cursor, renderer, clipboard, shell, viewport,
            );
            if shell.is_event_captured() {
                return;
            }
            let dismiss = |shell: &mut Shell<'_, Message>| {
                if let Some(message) = &layer.props.on_dismiss {
                    shell.publish(Message::Py(message.clone()));
                }
            };
            let modal = layer.props.modal;
            match event {
                Event::Keyboard(keyboard::Event::KeyPressed { key, .. }) if modal => {
                    let escape = keyboard::Key::Named(keyboard::key::Named::Escape);
                    if *key == escape
                        && layer.props.on_dismiss.is_some()
                        && !crate::app::is_claimed(&escape)
                    {
                        dismiss(shell);
                        crate::app::claim_key(&escape);
                        shell.capture_event();
                    }
                    // Not captured: Tab and the app's `on_key` still get it. The page does not.
                    return;
                }
                Event::Mouse(mouse::Event::WheelScrolled { .. }) if over || modal => {
                    shell.capture_event();
                    return;
                }
                _ if is_press(event) && over => {
                    shell.capture_event();
                    return;
                }
                _ if is_press(event) && modal => {
                    dismiss(shell);
                    shell.capture_event();
                    return;
                }
                _ => {}
            }
            // Nothing below is under the pointer.
            if modal || over {
                cursor = cursor.levitate();
            }
        }
        self.page.as_widget_mut().update(
            page_tree, event, page_place, cursor, renderer, clipboard, shell, viewport,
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
        let places: Vec<Layout<'_>> = layout.children().collect();
        for (i, layer) in self.layers.iter().enumerate().rev() {
            let Some(content) = &layer.content else {
                continue;
            };
            let place = places[i + 1];
            let interaction = content.as_widget().mouse_interaction(
                &tree.children[i + 1],
                place,
                cursor,
                viewport,
                renderer,
            );
            if interaction != mouse::Interaction::None {
                return interaction;
            }
            // Anything but None: the pointer is over the layer, not over the page.
            if cursor.is_over(place.bounds())
                || layer.props.modal && cursor.is_over(layout.bounds())
            {
                return mouse::Interaction::Idle;
            }
        }
        self.page.as_widget().mouse_interaction(
            &tree.children[0],
            places[0],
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
        let places: Vec<Layout<'_>> = layout.children().collect();
        let modal = self.modal();
        let covered =
            modal.is_some()
                || self.layers.iter().zip(&places[1..]).any(|(layer, place)| {
                    layer.content.is_some() && cursor.is_over(place.bounds())
                });
        self.page.as_widget().draw(
            &tree.children[0],
            renderer,
            theme,
            style,
            places[0],
            if covered { cursor.levitate() } else { cursor },
            viewport,
        );
        let Some(clip) = layout.bounds().intersection(viewport) else {
            return;
        };
        for (i, layer) in self.layers.iter().enumerate() {
            let Some(content) = &layer.content else {
                continue;
            };
            let below = modal.is_some_and(|top| i < top);
            renderer.with_layer(clip, |renderer| {
                if let Some(color) = layer.props.backdrop {
                    renderer.fill_quad(
                        renderer::Quad {
                            bounds: layout.bounds(),
                            ..renderer::Quad::default()
                        },
                        Background::Color(crate::animation::fade(color)),
                    );
                }
                content.as_widget().draw(
                    &tree.children[i + 1],
                    renderer,
                    theme,
                    style,
                    places[i + 1],
                    if below { cursor.levitate() } else { cursor },
                    &clip,
                );
            });
        }
    }

    fn overlay<'b>(
        &'b mut self,
        tree: &'b mut Tree,
        layout: Layout<'b>,
        renderer: &Renderer,
        viewport: &Rectangle,
        translation: Vector,
    ) -> Option<overlay::Element<'b, Message, Theme, Renderer>> {
        // What the page opened (a menu, a tooltip) would be drawn over the dialog.
        let first = self.modal().map_or(0, |i| i + 1);
        let page = std::iter::once(Some(&mut self.page));
        let layers = self.layers.iter_mut().map(|layer| layer.content.as_mut());
        let overlays: Vec<_> = page
            .chain(layers)
            .zip(&mut tree.children)
            .zip(layout.children())
            .skip(first)
            .filter_map(|((content, tree), place)| {
                content?
                    .as_widget_mut()
                    .overlay(tree, place, renderer, viewport, translation)
            })
            .collect();
        (!overlays.is_empty()).then(|| overlay::Group::with_children(overlays).overlay())
    }
}

impl<'a> From<Layers<'a>> for Element<'a, Message> {
    fn from(layers: Layers<'a>) -> Self {
        Element::new(layers)
    }
}
