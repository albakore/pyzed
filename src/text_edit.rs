//! Text edited right where it is drawn (`_core.text_edit`): the designer's double click on a label.
//!
//! The control is built as always, with the text being edited between two marks (`START` and `END`,
//! noncharacters that no real text has). The first text that carries them is drawn by a `Field`
//! instead: the same font, size, color, wrapping and alignment, with a caret and a selection. The
//! rest of the control stays as it is, so what is typed is seen as it will look.
//!
//! What is typed lives here and not in the widget tree (`Session`): a change can rebuild the whole
//! control (a label that gets a box when it is aligned) and the caret must stay where it was.

use std::cell::RefCell;
use std::sync::Arc;

use iced::advanced::input_method::{self, InputMethod, Preedit};
use iced::advanced::layout::{self, Layout};
use iced::advanced::mouse::click::{self, Click};
use iced::advanced::renderer::{self, Renderer as _};
use iced::advanced::text::paragraph::Plain;
use iced::advanced::text::{self as core_text, Paragraph as _, Renderer as _};
use iced::advanced::widget::text::Format;
use iced::advanced::widget::{Operation, Tree, Widget, tree};
use iced::advanced::{Clipboard, Shell, clipboard, mouse, overlay};
use iced::keyboard::{self, key};
use iced::time::{Duration, Instant};
use iced::{
    Color, Element, Event, Font, Length, Pixels, Point, Rectangle, Size, Vector, touch, window,
};
use iced_graphics::text::Paragraph;
use iced_graphics::text::cosmic_text;
use unicode_segmentation::UnicodeSegmentation;

use crate::app::Message;
use crate::widget::PyMsg;

type Renderer = iced::Renderer;

/// Before the text being edited, and after it.
pub const START: char = '\u{FDD0}';
pub const END: char = '\u{FDD1}';
/// Between the key of a text to pick from and the text (`_core.text_pick`).
pub const KEY: char = '\u{FDD2}';

/// How long the caret stays on, and off.
const BLINK: Duration = Duration::from_millis(500);
/// How soon after a double click opens a text another click makes it a triple one.
const TRIPLE_CLICK: Duration = Duration::from_millis(400);
/// The width of the caret, and of what a selected line break shows.
const CARET: f32 = 1.5;
const BREAK: f32 = 4.0;
/// How much of the text's color its selection has.
const SELECTED: f32 = 0.3;
/// Steps of undo that are kept.
const UNDO: usize = 200;
/// How far from a text a press is still on it, when the control has more than that text.
const REACH: f32 = 6.0;

/// What Enter does besides ending the edit.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Lines {
    /// One line: pasted line breaks turn into spaces.
    One,
    /// Shift+Enter starts a new line.
    Shift,
    /// Enter starts a new line; Ctrl+Enter ends the edit.
    Enter,
}

impl Lines {
    pub fn parse(name: &str) -> Option<Self> {
        match name {
            "one" => Some(Self::One),
            "shift" => Some(Self::Shift),
            "enter" => Some(Self::Enter),
            _ => None,
        }
    }
}

#[derive(Debug)]
pub struct Props {
    pub id: String,
    pub value: String,
    pub lines: Lines,
    pub on_change: Option<PyMsg>,
    pub on_submit: Option<PyMsg>,
    pub on_cancel: Option<PyMsg>,
    pub on_blur: Option<PyMsg>,
    pub on_next: Option<PyMsg>,
    pub on_room: Option<PyMsg>,
    /// Only the text and what is around it take the pointer, not the whole control.
    pub tight: bool,
    /// The color of the text instead of the one it has (the text of an empty input).
    pub color: Option<Color>,
    /// The color of the selection instead of the one of the text, see-through.
    pub selection_color: Option<Color>,
    pub caret_color: Option<Color>,
    /// Behind the text when the control does not show it anywhere.
    pub cover: Color,
}

/// What kind of change the last one was: the ones that follow it join it in one undo step.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Run {
    None,
    Typing,
    Erasing,
}

#[derive(Debug, Clone)]
struct Step {
    text: String,
    cursor: usize,
    anchor: usize,
}

/// The edit under way. There is one at a time.
#[derive(Debug)]
struct Session {
    id: String,
    text: String,
    /// Bytes of `text`; the selection runs between both.
    cursor: usize,
    anchor: usize,
    undo: Vec<Step>,
    redo: Vec<Step>,
    run: Run,
    /// Where Up and Down aim at, while they are pressed in a row.
    goal: Option<f32>,
    /// How far a text that does not fit is moved to show the caret.
    scroll: Vector,
    /// The pointer over the control (its own widgets do not get to see it).
    pointer: Option<Point>,
    /// Where the text is.
    field: Rectangle,
    /// What a drag started with: it selects by characters, words or everything.
    drag: Option<(click::Kind, usize, usize)>,
    click: Option<Click>,
    modifiers: keyboard::Modifiers,
    preedit: Option<Preedit>,
    /// When the caret was last moved: it shows at once and blinks from there.
    since: Instant,
    now: Instant,
    opened: Instant,
    window_focused: bool,
    /// How many places of the widget trees hold it.
    mounted: usize,
}

thread_local! {
    static SESSION: RefCell<Option<Session>> = const { RefCell::new(None) };
    static BUILDING: RefCell<Building> = const { RefCell::new(Building::None) };
    /// The texts to pick from and where they are.
    static SPOTS: RefCell<Vec<(String, Rectangle)>> = const { RefCell::new(Vec::new()) };
}

/// What the marks of the control being built are for.
#[derive(Clone)]
enum Building {
    None,
    /// The text to edit, and whether it was found.
    Edit(Arc<Props>, Found),
    /// The texts that can be edited.
    Pick,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Found {
    No,
    /// Not yet, but part of the control is built later: its rows, once they are seen.
    Later,
    Yes,
}

/// Goes on looking for the marks in a part of the control that is built later.
pub struct Later(Building);

impl Later {
    pub fn new() -> Self {
        BUILDING.with_borrow_mut(|building| {
            if let Building::Edit(_, found @ Found::No) = building {
                *found = Found::Later;
            }
            Self(building.clone())
        })
    }

    pub fn build<T>(&self, part: impl FnOnce() -> T) -> T {
        let outer = BUILDING.replace(self.0.clone());
        let out = part();
        BUILDING.set(outer);
        out
    }
}

/// Whether a text is being edited in its place: the keys are for it.
pub fn is_active() -> bool {
    SESSION.with_borrow(|s| s.as_ref().is_some_and(|s| s.mounted > 0))
}

fn with<T>(id: &str, f: impl FnOnce(&mut Session) -> T) -> Option<T> {
    SESSION.with_borrow_mut(|s| s.as_mut().filter(|s| s.id == id).map(f))
}

/// The text with `\n` as its only line break.
fn normal(text: &str) -> String {
    text.replace("\r\n", "\n").replace('\r', "\n")
}

/// Builds a control with its marked text turned into a field.
pub fn build<'a>(
    props: &Arc<Props>,
    control: impl FnOnce() -> Element<'a, Message>,
) -> Element<'a, Message> {
    let now = crate::recorder::now();
    SESSION.with_borrow_mut(|session| {
        if session.as_ref().is_none_or(|s| s.id != props.id) {
            let text = normal(&props.value);
            *session = Some(Session {
                id: props.id.clone(),
                cursor: text.len(),
                anchor: 0,
                text,
                undo: Vec::new(),
                redo: Vec::new(),
                run: Run::None,
                goal: None,
                scroll: Vector::ZERO,
                pointer: None,
                field: Rectangle::default(),
                drag: None,
                click: None,
                modifiers: keyboard::Modifiers::empty(),
                preedit: None,
                since: now,
                now,
                opened: now,
                window_focused: true,
                mounted: 0,
            });
        }
    });
    let outer = BUILDING.replace(Building::Edit(Arc::clone(props), Found::No));
    let content = control();
    let content = if !matches!(BUILDING.replace(outer), Building::Edit(_, Found::No)) {
        content
    } else {
        // Nowhere to be seen (a component that draws it in its own way): under the control.
        let cover = props.cover;
        let field = Field {
            props: Arc::clone(props),
            before: String::new(),
            after: String::new(),
            format: Format::default(),
            color: props.color,
            in_place: false,
        };
        iced::widget::column![
            content,
            iced::widget::container(field)
                .padding(4)
                .style(move |_| iced::widget::container::background(cover))
        ]
        .into()
    };
    Edited {
        content,
        props: Arc::clone(props),
    }
    .into()
}

/// Builds a control with every marked text noted, to find the one a double click is on.
pub fn pick<'a>(
    id: &str,
    at: Point,
    on_pick: Option<PyMsg>,
    control: impl FnOnce() -> Element<'a, Message>,
) -> Element<'a, Message> {
    let outer = BUILDING.replace(Building::Pick);
    let content = control();
    BUILDING.set(outer);
    Pick {
        content,
        id: id.to_owned(),
        at,
        on_pick,
    }
    .into()
}

/// What a text of the control being built is.
pub enum Marked<'a> {
    /// Not the one being edited.
    No,
    /// The same text a second time: without its marks.
    Again(String),
    /// The one being edited, with what the control writes around it.
    Here(Arc<Props>, &'a str, &'a str),
    /// One to pick from: its key, and the text without its marks.
    Spot(String, String),
}

pub fn marked(content: &str) -> Marked<'_> {
    BUILDING.with_borrow_mut(|building| {
        if matches!(building, Building::None) {
            return Marked::No;
        }
        let Some((before, rest)) = content.split_once(START) else {
            return Marked::No;
        };
        // A control may cut its text (the initials of an avatar): the end is then its end.
        let (inside, after) = rest.split_once(END).unwrap_or((rest, ""));
        match building {
            Building::Edit(_, Found::Yes) | Building::None => {
                Marked::Again(content.replace([START, END], ""))
            }
            Building::Edit(props, found) => {
                *found = Found::Yes;
                Marked::Here(Arc::clone(props), before, after)
            }
            Building::Pick => {
                let (key, text) = inside.split_once(KEY).unwrap_or((inside, ""));
                Marked::Spot(key.to_owned(), format!("{before}{text}{after}"))
            }
        }
    })
}

impl Session {
    fn selection(&self) -> (usize, usize) {
        (self.cursor.min(self.anchor), self.cursor.max(self.anchor))
    }

    fn selected(&self) -> &str {
        let (a, b) = self.selection();
        &self.text[a..b]
    }

    fn place(&mut self, cursor: usize, select: bool) {
        self.cursor = cursor;
        if !select {
            self.anchor = cursor;
        }
        self.run = Run::None;
    }

    /// Replaces the selection with `with`, in one undo step with what came before when both are
    /// of the same `run`.
    fn replace(&mut self, with: &str, run: Run) {
        let (a, b) = self.selection();
        self.replace_range(a, b, with, run);
    }

    fn replace_range(&mut self, a: usize, b: usize, with: &str, run: Run) {
        // A space ends the step of the word before it.
        let joins = run != Run::None && run == self.run && !with.starts_with(char::is_whitespace);
        if !joins {
            self.keep();
        }
        self.redo.clear();
        self.text.replace_range(a..b, with);
        self.cursor = a + with.len();
        self.anchor = self.cursor;
        self.run = run;
    }

    fn step(&self) -> Step {
        Step {
            text: self.text.clone(),
            cursor: self.cursor,
            anchor: self.anchor,
        }
    }

    fn keep(&mut self) {
        if self.undo.len() >= UNDO {
            self.undo.remove(0);
        }
        self.undo.push(self.step());
    }

    /// Goes back one step (or forward again); whether there was one.
    fn travel(&mut self, back: bool) -> bool {
        let now = self.step();
        let (from, to) = if back {
            (&mut self.undo, &mut self.redo)
        } else {
            (&mut self.redo, &mut self.undo)
        };
        let Some(step) = from.pop() else {
            return false;
        };
        to.push(now);
        self.text = step.text;
        self.cursor = step.cursor;
        self.anchor = step.anchor;
        self.run = Run::None;
        true
    }

    /// Erases the selection, or up to `to` when there is none; whether it changed.
    fn erase(&mut self, to: usize) -> bool {
        if self.cursor != self.anchor {
            self.replace("", Run::None);
        } else if to != self.cursor {
            let (a, b) = (to.min(self.cursor), to.max(self.cursor));
            self.replace_range(a, b, "", Run::Erasing);
        } else {
            return false;
        }
        true
    }

    fn before(&self, index: usize) -> usize {
        self.text[..index]
            .grapheme_indices(true)
            .next_back()
            .map_or(0, |(i, _)| i)
    }

    fn after(&self, index: usize) -> usize {
        self.text[index..]
            .graphemes(true)
            .next()
            .map_or(index, |g| index + g.len())
    }

    fn word_before(&self, index: usize) -> usize {
        self.text
            .unicode_word_indices()
            .map(|(i, _)| i)
            .take_while(|i| *i < index)
            .last()
            .unwrap_or(0)
    }

    fn word_after(&self, index: usize) -> usize {
        self.text
            .unicode_word_indices()
            .map(|(i, word)| i + word.len())
            .find(|end| *end > index)
            .unwrap_or(self.text.len())
    }

    /// The word under `index`, or the character when it is on none.
    fn word_at(&self, index: usize) -> (usize, usize) {
        self.text
            .split_word_bound_indices()
            .map(|(i, word)| (i, i + word.len()))
            .find(|(start, end)| (*start..*end).contains(&index))
            .or_else(|| {
                // At the end of the text: its last word.
                self.text
                    .split_word_bound_indices()
                    .next_back()
                    .map(|(i, word)| (i, i + word.len()))
            })
            .unwrap_or((index, index))
    }

    fn caret_shown(&self) -> bool {
        self.window_focused
            && self.cursor == self.anchor
            && self.preedit.is_none()
            && (self.now.saturating_duration_since(self.since).as_millis() / BLINK.as_millis())
                .is_multiple_of(2)
    }
}

/// The line (cut at `\n`) of a byte of `text`, and the byte in it.
fn line_of(text: &str, index: usize) -> cosmic_text::Cursor {
    let before = &text[..index];
    let start = before.rfind('\n').map_or(0, |i| i + 1);
    cosmic_text::Cursor::new(before.matches('\n').count(), index - start)
}

/// The byte of `text` at a line and a byte in it.
fn index_of(text: &str, at: cosmic_text::Cursor) -> usize {
    let mut start = 0;
    for (n, line) in text.split('\n').enumerate() {
        if n == at.line {
            return start + at.index.min(line.len());
        }
        start += line.len() + 1;
    }
    text.len()
}

/// The laid out text, and the room there is for it.
#[derive(Default)]
struct Laid {
    paragraph: Plain<Paragraph>,
    /// The same text without anything to stop it.
    free: Plain<Paragraph>,
    room: Size,
    /// What `on_room` was told last.
    told: Option<(Size, Size)>,
}

/// How much of a text does not fit in its place.
fn hidden(paragraph: &Paragraph, room: Size) -> Vector {
    let text = paragraph.min_bounds();
    let x = text.width - room.width;
    let y = text.height - room.height;
    let lines = paragraph.buffer().layout_runs().count();
    Vector::new(
        if x > 0.5 { x + CARET } else { 0.0 },
        if y > 0.5 && lines > 1 { y } else { 0.0 },
    )
}

/// The laid out text and where it goes.
struct Placed<'a> {
    paragraph: &'a Paragraph,
    origin: Vector,
    /// What the control writes around the text, in bytes.
    before: usize,
    end: usize,
}

impl<'a> Placed<'a> {
    fn new(field: &Field, paragraph: &'a Paragraph, bounds: Rectangle, session: &Session) -> Self {
        let anchor = bounds.anchor(
            paragraph.min_bounds(),
            field.format.align_x,
            field.format.align_y,
        );
        // What does not fit starts at the corner, wherever it is aligned, and follows the caret.
        let hidden = hidden(paragraph, bounds.size());
        let start = bounds.position() - session.scroll;
        let x = if hidden.x > 0.0 { start.x } else { anchor.x };
        let y = if hidden.y > 0.0 { start.y } else { anchor.y };
        Self {
            paragraph,
            origin: Vector::new(x, y),
            before: field.before.len(),
            end: field.before.len() + session.text.len(),
        }
    }

    /// Where the caret goes in a line with nothing in it.
    fn start_of_empty(&self) -> f32 {
        let width = self.paragraph.min_width();
        match self.paragraph.align_x() {
            core_text::Alignment::Center => width / 2.0,
            core_text::Alignment::Right => width,
            _ => 0.0,
        }
    }

    /// The caret at a byte of the whole text, without the origin.
    fn caret(&self, whole: &str, index: usize) -> Rectangle {
        let at = line_of(whole, index);
        let mut found = None;
        for run in self.paragraph.buffer().layout_runs() {
            if run.line_i != at.line {
                continue;
            }
            let spot = |x: f32| {
                Rectangle::new(
                    Point::new(x, run.line_top),
                    Size::new(CARET, run.line_height),
                )
            };
            if run.glyphs.is_empty() {
                return spot(self.start_of_empty());
            }
            for glyph in run.glyphs {
                if at.index < glyph.start || at.index > glyph.end {
                    continue;
                }
                // Inside a ligature: at its part of the width.
                let cluster = &run.text[glyph.start..glyph.end];
                let total = cluster.graphemes(true).count().max(1) as f32;
                let part = run.text[glyph.start..at.index.min(run.text.len())]
                    .graphemes(true)
                    .count() as f32;
                let part = glyph.w * (part / total).min(1.0);
                let x = if glyph.level.is_rtl() {
                    glyph.x + glyph.w - part
                } else {
                    glyph.x + part
                };
                if at.index < glyph.end {
                    return spot(x);
                }
                found = Some(spot(x)); // its end: unless another one starts there
            }
        }
        found.unwrap_or_else(|| {
            Rectangle::new(Point::ORIGIN, Size::new(CARET, self.paragraph.min_height()))
        })
    }

    /// The byte of the edited text at a point (without the origin).
    fn hit(&self, whole: &str, point: Point) -> usize {
        let last = (self.paragraph.min_height() - 1.0).max(0.0);
        let index = self
            .paragraph
            .buffer()
            .hit(point.x.max(0.0), point.y.clamp(0.0, last))
            .map_or(whole.len(), |at| index_of(whole, at));
        index.clamp(self.before, self.end) - self.before
    }
}

/// The text being edited, drawn as the text it takes the place of.
pub struct Field {
    pub props: Arc<Props>,
    pub before: String,
    pub after: String,
    pub format: Format<Font>,
    pub color: Option<Color>,
    /// Whether it is where the control shows the text: only then its size matters to it.
    in_place: bool,
}

impl Field {
    pub fn new(
        props: Arc<Props>,
        (before, after): (&str, &str),
        format: Format<Font>,
        color: Option<Color>,
    ) -> Self {
        Self {
            color: props.color.or(color),
            props,
            before: before.to_owned(),
            after: after.to_owned(),
            format,
            in_place: true,
        }
    }

    fn whole(&self, session: &Session) -> String {
        format!("{}{}{}", self.before, session.text, self.after)
    }

    fn size(&self, renderer: &Renderer) -> Pixels {
        self.format
            .size
            .unwrap_or_else(|| core_text::Renderer::default_size(renderer))
    }

    /// Lays out the text in the room it has. Its height does not count: what does not fit in it
    /// is still there, to scroll to it or to grow.
    fn fit(&self, laid: &mut Laid, whole: &str, renderer: &Renderer) {
        if self.in_place && self.props.on_room.is_some() {
            let _ = (laid.free).update(self.text(whole, Size::INFINITE, renderer));
        }
        let bounds = Size::new(laid.room.width, f32::INFINITY);
        let _ = (laid.paragraph).update(self.text(whole, bounds, renderer));
    }

    /// The text as it is laid out in `bounds`.
    fn text<'a>(
        &self,
        whole: &'a str,
        bounds: Size,
        renderer: &Renderer,
    ) -> core_text::Text<&'a str, Font> {
        let format = self.format;
        core_text::Text {
            content: whole,
            bounds,
            size: self.size(renderer),
            line_height: format.line_height,
            font: format
                .font
                .unwrap_or_else(|| core_text::Renderer::default_font(renderer)),
            align_x: format.align_x,
            align_y: format.align_y,
            shaping: format.shaping,
            wrapping: format.wrapping,
            letter_spacing: format.letter_spacing,
        }
    }

    /// Tells how much more room than it has the text needs, when it is not what was told last.
    fn tell_room(&self, laid: &mut Laid, shell: &mut Shell<'_, Message>) {
        let Some(on_room) = self.props.on_room.as_ref().filter(|_| self.in_place) else {
            return;
        };
        let more = Size::new(
            laid.free.min_width() + CARET - laid.room.width,
            laid.paragraph.min_height() - laid.room.height,
        );
        let finite = more.width.is_finite() && more.height.is_finite();
        if finite && laid.told != Some((more, laid.room)) {
            laid.told = Some((more, laid.room));
            shell.publish(Message::Point(on_room.clone(), more.width, more.height));
        }
    }

    /// Moves a text that does not fit in its place so the caret is seen.
    fn reveal(&self, session: &mut Session, paragraph: &Paragraph, bounds: Rectangle) {
        let hidden = hidden(paragraph, bounds.size());
        if hidden == Vector::ZERO {
            session.scroll = hidden;
            return;
        }
        let caret = Placed::new(self, paragraph, bounds, session)
            .caret(&self.whole(session), self.before.len() + session.cursor);
        let follow = |scroll: f32, start: f32, size: f32, room: f32, hidden: f32| {
            let least = start + size - room;
            scroll.clamp(least, start.max(least)).clamp(0.0, hidden)
        };
        let Vector { x, y } = session.scroll;
        session.scroll = Vector::new(
            follow(x, caret.x, CARET, bounds.width, hidden.x),
            follow(y, caret.y, caret.height, bounds.height, hidden.y),
        );
    }

    /// A key of the text; `None` when it is not for it.
    fn key(
        &self,
        session: &mut Session,
        placed: &Placed<'_>,
        press: &Press<'_>,
        clipboard: &mut dyn Clipboard,
    ) -> Option<Answer> {
        use key::Named;

        let Press {
            key,
            latin,
            text,
            modifiers,
        } = *press;
        let (command, shift, jump) = (modifiers.command(), modifiers.shift(), modifiers.jump());
        let goal = session.goal.take();
        let (from, to) = session.selection();
        let whole = self.whole(session);
        let line_start = |s: &Session| {
            let caret = placed.caret(&whole, placed.before + s.cursor);
            placed.hit(&whole, Point::new(0.0, caret.center_y()))
        };
        let line_end = |s: &Session| {
            let caret = placed.caret(&whole, placed.before + s.cursor);
            placed.hit(&whole, Point::new(f32::MAX, caret.center_y()))
        };
        if let keyboard::Key::Named(named) = key {
            let moved = match named {
                Named::Enter => {
                    let breaks = match self.props.lines {
                        Lines::One => false,
                        Lines::Shift => shift,
                        Lines::Enter => !command,
                    };
                    if !breaks {
                        return Some(Answer::Submit);
                    }
                    session.replace("\n", Run::None);
                    return Some(Answer::Changed);
                }
                Named::Escape => return Some(Answer::Cancel),
                Named::Tab if !command => return Some(Answer::Next(shift)),
                Named::Backspace => {
                    let to = if modifiers.macos_command() {
                        line_start(session)
                    } else if jump {
                        session.word_before(session.cursor)
                    } else {
                        session.before(session.cursor)
                    };
                    return Some(Answer::changed(session.erase(to)));
                }
                Named::Delete => {
                    let to = if jump {
                        session.word_after(session.cursor)
                    } else {
                        session.after(session.cursor)
                    };
                    return Some(Answer::changed(session.erase(to)));
                }
                Named::ArrowLeft if modifiers.macos_command() => line_start(session),
                Named::ArrowRight if modifiers.macos_command() => line_end(session),
                Named::ArrowUp if modifiers.macos_command() => 0,
                Named::ArrowDown if modifiers.macos_command() => session.text.len(),
                Named::ArrowLeft if jump => session.word_before(session.cursor),
                Named::ArrowRight if jump => session.word_after(session.cursor),
                Named::ArrowLeft if from != to && !shift => from,
                Named::ArrowRight if from != to && !shift => to,
                Named::ArrowLeft => session.before(session.cursor),
                Named::ArrowRight => session.after(session.cursor),
                Named::Home if command => 0,
                Named::End if command => session.text.len(),
                Named::Home => line_start(session),
                Named::End => line_end(session),
                Named::ArrowUp | Named::ArrowDown => {
                    let up = *named == Named::ArrowUp;
                    let caret = placed.caret(&whole, placed.before + session.cursor);
                    let x = goal.unwrap_or(caret.x);
                    let y = caret.center_y() + if up { -caret.height } else { caret.height };
                    let to = if y < 0.0 {
                        0
                    } else if y > placed.paragraph.min_height() {
                        session.text.len()
                    } else {
                        placed.hit(&whole, Point::new(x, y))
                    };
                    session.goal = Some(x);
                    to
                }
                Named::PageUp => 0,
                Named::PageDown => session.text.len(),
                Named::Space if !command => {
                    session.replace(" ", Run::Typing);
                    return Some(Answer::Changed);
                }
                _ => return None,
            };
            session.place(moved, shift);
            return Some(Answer::Moved);
        }
        if command && !modifiers.alt() {
            return match latin? {
                'a' => {
                    session.anchor = 0;
                    session.cursor = session.text.len();
                    session.run = Run::None;
                    Some(Answer::Moved)
                }
                'c' => {
                    if from != to {
                        clipboard.write(clipboard::Kind::Standard, session.selected().to_owned());
                    }
                    Some(Answer::Nothing)
                }
                'x' => {
                    if from == to {
                        return Some(Answer::Nothing);
                    }
                    clipboard.write(clipboard::Kind::Standard, session.selected().to_owned());
                    Some(Answer::changed(session.erase(from)))
                }
                'v' => {
                    let text = clipboard
                        .read(clipboard::Kind::Standard)
                        .unwrap_or_default();
                    let text = self.clean(&text);
                    if text.is_empty() {
                        return Some(Answer::Nothing);
                    }
                    session.replace(&text, Run::None);
                    Some(Answer::Changed)
                }
                'z' => Some(Answer::changed(session.travel(!shift))),
                'y' => Some(Answer::changed(session.travel(false))),
                _ => None,
            };
        }
        let typed: String = text?.chars().filter(|c| !c.is_control()).collect();
        if typed.is_empty() {
            return None;
        }
        let run = if from == to { Run::Typing } else { Run::None };
        session.replace(&typed, run);
        session.run = Run::Typing;
        Some(Answer::Changed)
    }

    /// Text from outside as this one can hold it.
    fn clean(&self, text: &str) -> String {
        let text = normal(text).replace([START, END], "");
        let breaks = self.props.lines == Lines::One;
        text.trim_end_matches('\n')
            .chars()
            .filter_map(|c| match c {
                '\n' if breaks => Some(' '),
                '\n' | '\t' => Some(c),
                c if c.is_control() => None,
                c => Some(c),
            })
            .collect()
    }
}

struct Press<'a> {
    key: &'a keyboard::Key,
    latin: Option<char>,
    text: Option<&'a str>,
    modifiers: keyboard::Modifiers,
}

/// What a key did.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Answer {
    Nothing,
    Moved,
    Changed,
    Submit,
    Cancel,
    /// To the next text of the control (`true`: to the one before).
    Next(bool),
}

impl Answer {
    fn changed(changed: bool) -> Self {
        if changed {
            Self::Changed
        } else {
            Self::Nothing
        }
    }
}

impl Widget<Message, iced::Theme, Renderer> for Field {
    fn tag(&self) -> tree::Tag {
        tree::Tag::of::<Laid>()
    }

    fn state(&self) -> tree::State {
        tree::State::new(Laid::default())
    }

    fn size(&self) -> Size<Length> {
        Size::new(self.format.width, self.format.height)
    }

    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        let laid = tree.state.downcast_mut::<Laid>();
        let whole = with(&self.props.id, |s| self.whole(s)).unwrap_or_default();
        let format = self.format;
        let node = layout::sized(limits, format.width, format.height, |limits| {
            laid.room = limits.max();
            self.fit(laid, &whole, renderer);
            let line = format.line_height.to_absolute(self.size(renderer));
            let least = Size::new(CARET, line.0);
            laid.paragraph.min_bounds().max(least)
        });
        with(&self.props.id, |s| {
            self.reveal(s, laid.paragraph.raw(), node.bounds())
        });
        node
    }

    fn draw(
        &self,
        tree: &Tree,
        renderer: &mut Renderer,
        _theme: &iced::Theme,
        defaults: &renderer::Style,
        layout: Layout<'_>,
        _cursor: mouse::Cursor,
        viewport: &Rectangle,
    ) {
        let bounds = layout.bounds();
        if !bounds.intersects(viewport) {
            return;
        }
        let paragraph = tree.state.downcast_ref::<Laid>().paragraph.raw();
        let color = crate::animation::fade(self.color.unwrap_or(defaults.text_color));
        let size = self.size(renderer);
        with(&self.props.id, |session| {
            let placed = Placed::new(self, paragraph, bounds, session);
            let whole = self.whole(session);
            let clip = if hidden(paragraph, bounds.size()) == Vector::ZERO {
                *viewport
            } else {
                let place = Rectangle {
                    width: bounds.width + CARET,
                    ..bounds
                };
                place.intersection(viewport).unwrap_or_default()
            };
            let mut quad = |bounds: Rectangle, color: Color| {
                if let Some(bounds) = bounds.intersection(&clip) {
                    renderer.fill_quad(
                        renderer::Quad {
                            bounds,
                            ..renderer::Quad::default()
                        },
                        color,
                    );
                }
            };
            let (from, to) = session.selection();
            if from != to {
                let start = line_of(&whole, placed.before + from);
                let end = line_of(&whole, placed.before + to);
                let fill = self
                    .props
                    .selection_color
                    .map_or(color.scale_alpha(SELECTED), crate::animation::fade);
                for run in paragraph.buffer().layout_runs() {
                    if run.line_i < start.line || run.line_i > end.line {
                        continue;
                    }
                    let (x, mut w) = match run.highlight(start, end) {
                        Some(part) => part,
                        None if run.glyphs.is_empty() => (placed.start_of_empty(), 0.0),
                        None => (0.0, 0.0),
                    };
                    if run.line_i < end.line
                        && run.glyphs.last().is_none_or(|g| g.end >= run.text.len())
                    {
                        w += BREAK; // the line break is selected too
                    }
                    if w > 0.0 {
                        quad(
                            Rectangle::new(
                                Point::new(x, run.line_top) + placed.origin,
                                Size::new(w, run.line_height),
                            ),
                            fill,
                        );
                    }
                }
            }
            if session.caret_shown() {
                let caret = placed.caret(&whole, placed.before + session.cursor);
                let height = caret.height.min((size.0 * 1.3).round());
                quad(
                    Rectangle {
                        y: caret.center_y() - height / 2.0,
                        height,
                        ..caret
                    } + placed.origin,
                    self.props.caret_color.unwrap_or(color),
                );
            }
            let at = Point::ORIGIN + placed.origin;
            renderer.fill_paragraph(paragraph, at, color, clip);
        });
    }

    fn update(
        &mut self,
        tree: &mut Tree,
        event: &Event,
        layout: Layout<'_>,
        _cursor: mouse::Cursor,
        renderer: &Renderer,
        clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
        _viewport: &Rectangle,
    ) {
        let bounds = layout.bounds();
        let laid = tree.state.downcast_mut::<Laid>();
        if matches!(event, Event::Window(window::Event::RedrawRequested(_))) {
            self.tell_room(laid, shell);
        }
        let paragraph = laid.paragraph.raw();
        let size = self.size(renderer);
        let changed = with(&self.props.id, |session| {
            session.field = bounds;
            let placed = Placed::new(self, paragraph, bounds, session);
            let mut answer = None;
            match event {
                Event::Window(window::Event::RedrawRequested(now)) => {
                    session.now = *now;
                    if !session.window_focused {
                        return None;
                    }
                    let shown = now.saturating_duration_since(session.since).as_millis();
                    let left = BLINK.as_millis() - shown % BLINK.as_millis();
                    shell.request_redraw_at(*now + Duration::from_millis(left as u64));
                    let caret =
                        placed.caret(&self.whole(session), placed.before + session.selection().0);
                    shell.request_input_method(&InputMethod::Enabled {
                        cursor: caret + placed.origin,
                        purpose: input_method::Purpose::Normal,
                        preedit: session.preedit.as_ref().map(|p| Preedit {
                            content: p.content.as_str(),
                            selection: p.selection.clone(),
                            text_size: Some(size),
                        }),
                    });
                }
                Event::Window(window::Event::Focused) => {
                    session.window_focused = true;
                    session.since = crate::recorder::now();
                    shell.request_redraw();
                }
                Event::Window(window::Event::Unfocused) => {
                    session.window_focused = false;
                    shell.request_redraw();
                }
                Event::InputMethod(event) => match event {
                    input_method::Event::Opened | input_method::Event::Closed => {
                        session.preedit = None;
                        shell.request_redraw();
                    }
                    input_method::Event::Preedit(content, selection) => {
                        session.preedit = (!content.is_empty()).then(|| Preedit {
                            content: content.clone(),
                            selection: selection.clone(),
                            text_size: None,
                        });
                        shell.capture_event();
                        shell.request_redraw();
                    }
                    input_method::Event::Commit(text) => {
                        session.preedit = None;
                        session.replace(&self.clean(text), Run::None);
                        answer = Some(Answer::Changed);
                    }
                },
                Event::Keyboard(keyboard::Event::ModifiersChanged(modifiers)) => {
                    session.modifiers = *modifiers;
                }
                Event::Keyboard(keyboard::Event::KeyPressed {
                    key,
                    text,
                    physical_key,
                    modifiers,
                    ..
                }) if !shell.is_event_captured() => {
                    session.modifiers = *modifiers;
                    let press = Press {
                        key,
                        latin: key.to_latin(*physical_key),
                        text: text.as_deref(),
                        modifiers: *modifiers,
                    };
                    answer = self.key(session, &placed, &press, clipboard);
                    if answer.is_some() {
                        crate::app::claim_key(key);
                    }
                }
                Event::Mouse(mouse::Event::ButtonPressed(mouse::Button::Left))
                | Event::Touch(touch::Event::FingerPressed { .. }) => {
                    let opening = session.click.is_none()
                        && crate::recorder::now().saturating_duration_since(session.opened)
                            < TRIPLE_CLICK;
                    if session.pointer.is_some() && opening {
                        // The third click after the two that opened it: everything stays selected.
                        shell.capture_event();
                    } else if let Some(point) = session.pointer {
                        let click = Click::new(point, mouse::Button::Left, session.click);
                        session.click = Some(click);
                        let whole = self.whole(session);
                        let at = placed.hit(&whole, point - placed.origin);
                        let (a, b) = match click.kind() {
                            click::Kind::Single if session.modifiers.shift() => {
                                (session.anchor, at)
                            }
                            click::Kind::Single => (at, at),
                            click::Kind::Double => session.word_at(at),
                            click::Kind::Triple => (0, session.text.len()),
                        };
                        session.drag = Some((click.kind(), a, b));
                        session.anchor = a;
                        session.cursor = b;
                        session.run = Run::None;
                        session.goal = None;
                        answer = Some(Answer::Moved);
                    }
                }
                Event::Mouse(mouse::Event::CursorMoved { position })
                | Event::Touch(touch::Event::FingerMoved { position, .. }) => {
                    if let Some((kind, a, b)) = session.drag {
                        let whole = self.whole(session);
                        let at = placed.hit(&whole, *position - placed.origin);
                        let (anchor, cursor) = match kind {
                            click::Kind::Single => (session.anchor, at),
                            click::Kind::Double => {
                                let (start, end) = session.word_at(at);
                                if at < a { (b, start) } else { (a, end.max(b)) }
                            }
                            click::Kind::Triple => (a, b),
                        };
                        if (anchor, cursor) != (session.anchor, session.cursor) {
                            (session.anchor, session.cursor) = (anchor, cursor);
                            answer = Some(Answer::Moved);
                        }
                    }
                }
                Event::Mouse(mouse::Event::WheelScrolled { delta, .. }) => {
                    let hidden = hidden(paragraph, bounds.size()).y;
                    if session.pointer.is_some() && hidden > 0.0 && !session.modifiers.command() {
                        let by = match *delta {
                            mouse::ScrollDelta::Lines { y, .. } => y * 40.0,
                            mouse::ScrollDelta::Pixels { y, .. } => y,
                        };
                        session.scroll.y = (session.scroll.y - by).clamp(0.0, hidden);
                        shell.capture_event();
                        shell.request_redraw();
                    }
                }
                Event::Mouse(mouse::Event::ButtonReleased(mouse::Button::Left))
                | Event::Touch(
                    touch::Event::FingerLifted { .. } | touch::Event::FingerLost { .. },
                ) => session.drag = None,
                _ => {}
            }
            let answer = answer?;
            session.since = crate::recorder::now();
            session.now = session.since;
            shell.capture_event();
            shell.request_redraw();
            if answer == Answer::Moved {
                self.reveal(session, paragraph, bounds);
            }
            Some((answer, session.text.clone()))
        });
        let Some((answer, text)) = changed.flatten() else {
            return;
        };
        let props = &self.props;
        if answer == Answer::Changed && props.on_room.is_some() && self.in_place {
            // Its control grows with it at once, not after a frame where it does not fit.
            let whole = format!("{}{text}{}", self.before, self.after);
            self.fit(laid, &whole, renderer);
        }
        let message = match answer {
            Answer::Changed => {
                shell.invalidate_layout();
                (props.on_change.clone()).map(|cb| Message::Input(cb, text))
            }
            Answer::Submit => props.on_submit.clone().map(Message::Py),
            Answer::Cancel => props.on_cancel.clone().map(Message::Py),
            Answer::Next(back) => (props.on_next.clone()).map(|cb| Message::Toggle(cb, back)),
            Answer::Nothing | Answer::Moved => None,
        };
        if let Some(message) = message {
            shell.publish(message);
        }
        if answer == Answer::Changed {
            self.tell_room(laid, shell);
        }
    }
}

impl<'a> From<Field> for Element<'a, Message> {
    fn from(field: Field) -> Self {
        Element::new(field)
    }
}

/// Counts the places of the widget trees that show the edit: it may move from one to another.
struct Mount(String);

impl Mount {
    fn new(id: &str) -> Self {
        with(id, |s| s.mounted += 1);
        Self(id.to_owned())
    }
}

impl Drop for Mount {
    fn drop(&mut self) {
        // The threads' own data may be gone when the app ends.
        let _ = SESSION.try_with(|s| {
            if let Ok(mut s) = s.try_borrow_mut()
                && let Some(s) = s.as_mut().filter(|s| s.id == self.0)
            {
                s.mounted = s.mounted.saturating_sub(1);
            }
        });
    }
}

/// The control around the text: the pointer edits its text and nothing else in it.
struct Edited<'a> {
    content: Element<'a, Message>,
    props: Arc<Props>,
}

impl Widget<Message, iced::Theme, Renderer> for Edited<'_> {
    fn tag(&self) -> tree::Tag {
        tree::Tag::of::<Mount>()
    }

    fn state(&self) -> tree::State {
        tree::State::new(Mount::new(&self.props.id))
    }

    fn children(&self) -> Vec<Tree> {
        vec![Tree::new(&self.content)]
    }

    fn diff(&self, tree: &mut Tree) {
        let mount = tree.state.downcast_mut::<Mount>();
        if mount.0 != self.props.id {
            *mount = Mount::new(&self.props.id);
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
        renderer: &Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        let node = (self.content.as_widget_mut()).layout(&mut tree.children[0], renderer, limits);
        layout::Node::with_children(node.size(), vec![node])
    }

    /// Only the text: nothing else in the control can take the focus meanwhile.
    fn operate(
        &mut self,
        _tree: &mut Tree,
        layout: Layout<'_>,
        _renderer: &Renderer,
        operation: &mut dyn Operation,
    ) {
        if let Some(text) = with(&self.props.id, |s| s.text.clone()) {
            operation.text(None, layout.bounds(), &text);
        }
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
        let bounds = layout.bounds();
        let over = with(&self.props.id, |session| {
            let area = if self.props.tight {
                session.field.expand(REACH)
            } else {
                bounds
            };
            session.pointer = cursor.position_over(area);
            session.pointer
        })
        .flatten();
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
        if matches!(
            event,
            Event::Mouse(mouse::Event::ButtonPressed(_))
                | Event::Touch(touch::Event::FingerPressed { .. })
        ) && !shell.is_event_captured()
        {
            if over.is_some() {
                shell.capture_event();
            } else if let Some(on_blur) = self.props.on_blur.clone() {
                shell.publish(Message::Py(on_blur));
            }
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
        let area = if self.props.tight {
            with(&self.props.id, |s| s.field.expand(REACH)).unwrap_or_default()
        } else {
            layout.bounds()
        };
        if cursor.is_over(area) {
            mouse::Interaction::Text
        } else {
            mouse::Interaction::default()
        }
    }

    fn draw(
        &self,
        tree: &Tree,
        renderer: &mut Renderer,
        theme: &iced::Theme,
        style: &renderer::Style,
        layout: Layout<'_>,
        _cursor: mouse::Cursor,
        viewport: &Rectangle,
    ) {
        self.content.as_widget().draw(
            &tree.children[0],
            renderer,
            theme,
            style,
            layout.child(0),
            mouse::Cursor::Unavailable,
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
    ) -> Option<overlay::Element<'b, Message, iced::Theme, Renderer>> {
        self.content.as_widget_mut().overlay(
            &mut tree.children[0],
            layout.child(0),
            renderer,
            viewport,
            translation,
        )
    }
}

impl<'a> From<Edited<'a>> for Element<'a, Message> {
    fn from(edited: Edited<'a>) -> Self {
        Element::new(edited)
    }
}

/// A text that can be picked: it notes where it is.
pub struct Spot<'a> {
    pub content: Element<'a, Message>,
    pub key: String,
}

impl Widget<Message, iced::Theme, Renderer> for Spot<'_> {
    fn children(&self) -> Vec<Tree> {
        vec![Tree::new(&self.content)]
    }

    fn diff(&self, tree: &mut Tree) {
        tree.diff_children(std::slice::from_ref(&self.content));
    }

    fn size(&self) -> Size<Length> {
        self.content.as_widget().size()
    }

    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        (self.content.as_widget_mut()).layout(&mut tree.children[0], renderer, limits)
    }

    fn update(
        &mut self,
        _tree: &mut Tree,
        _event: &Event,
        layout: Layout<'_>,
        _cursor: mouse::Cursor,
        _renderer: &Renderer,
        _clipboard: &mut dyn Clipboard,
        _shell: &mut Shell<'_, Message>,
        _viewport: &Rectangle,
    ) {
        SPOTS.with_borrow_mut(|spots| spots.push((self.key.clone(), layout.bounds())));
    }

    fn draw(
        &self,
        tree: &Tree,
        renderer: &mut Renderer,
        theme: &iced::Theme,
        style: &renderer::Style,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
    ) {
        (self.content.as_widget()).draw(
            &tree.children[0],
            renderer,
            theme,
            style,
            layout,
            cursor,
            viewport,
        );
    }
}

impl<'a> From<Spot<'a>> for Element<'a, Message> {
    fn from(spot: Spot<'a>) -> Self {
        Element::new(spot)
    }
}

/// Tells which text of a control is the closest to a point, once.
struct Pick<'a> {
    content: Element<'a, Message>,
    id: String,
    at: Point,
    on_pick: Option<PyMsg>,
}

impl Widget<Message, iced::Theme, Renderer> for Pick<'_> {
    fn tag(&self) -> tree::Tag {
        tree::Tag::of::<Option<String>>()
    }

    /// The `id` it told of already.
    fn state(&self) -> tree::State {
        tree::State::new(None::<String>)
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

    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        let node = (self.content.as_widget_mut()).layout(&mut tree.children[0], renderer, limits);
        layout::Node::with_children(node.size(), vec![node])
    }

    fn update(
        &mut self,
        tree: &mut Tree,
        event: &Event,
        layout: Layout<'_>,
        _cursor: mouse::Cursor,
        renderer: &Renderer,
        clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
        viewport: &Rectangle,
    ) {
        let told = tree.state.downcast_mut::<Option<String>>();
        if told.as_ref() == Some(&self.id) {
            return;
        }
        *told = Some(self.id.clone());
        SPOTS.take();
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
        let at = self.at + (layout.position() - Point::ORIGIN);
        let key = SPOTS
            .take()
            .into_iter()
            .map(|(key, bounds)| (bounds.distance(at), key))
            .min_by(|a, b| a.0.total_cmp(&b.0))
            .map(|(_, key)| key)
            .unwrap_or_default();
        if let Some(on_pick) = self.on_pick.clone() {
            shell.publish(Message::Input(on_pick, key));
        }
    }

    fn draw(
        &self,
        tree: &Tree,
        renderer: &mut Renderer,
        theme: &iced::Theme,
        style: &renderer::Style,
        layout: Layout<'_>,
        _cursor: mouse::Cursor,
        viewport: &Rectangle,
    ) {
        self.content.as_widget().draw(
            &tree.children[0],
            renderer,
            theme,
            style,
            layout.child(0),
            mouse::Cursor::Unavailable,
            viewport,
        );
    }
}

impl<'a> From<Pick<'a>> for Element<'a, Message> {
    fn from(pick: Pick<'a>) -> Self {
        Element::new(pick)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn session(text: &str) -> Session {
        Session {
            id: String::new(),
            text: text.to_owned(),
            cursor: text.len(),
            anchor: text.len(),
            undo: Vec::new(),
            redo: Vec::new(),
            run: Run::None,
            goal: None,
            scroll: Vector::ZERO,
            pointer: None,
            field: Rectangle::default(),
            drag: None,
            click: None,
            modifiers: keyboard::Modifiers::empty(),
            preedit: None,
            since: Instant::now(),
            now: Instant::now(),
            opened: Instant::now(),
            window_focused: true,
            mounted: 0,
        }
    }

    #[test]
    fn typing_is_undone_by_words() {
        let mut s = session("");
        for c in ["H", "i", " ", "y", "o", "u"] {
            s.replace(c, Run::Typing);
        }
        assert_eq!(s.text, "Hi you");
        assert!(s.travel(true));
        assert_eq!(s.text, "Hi");
        assert!(s.travel(true));
        assert_eq!(s.text, "");
        assert!(!s.travel(true));
        assert!(s.travel(false));
        assert!(s.travel(false));
        assert_eq!((s.text.as_str(), s.cursor), ("Hi you", 6));
    }

    #[test]
    fn erases_whole_characters_and_words() {
        let mut s = session("Olá 👩‍💻");
        s.erase(s.before(s.cursor));
        assert_eq!(s.text, "Olá ");
        assert!(s.erase(s.word_before(s.cursor)));
        assert_eq!(s.text, "");
        assert!(!s.erase(s.before(s.cursor)));
        s.travel(true);
        assert_eq!(s.text, "Olá 👩‍💻");
        assert_eq!(
            s.cursor, s.anchor,
            "undoing brings the caret, not a selection"
        );
    }

    #[test]
    fn words() {
        let s = session("Save the file");
        assert_eq!(s.word_at(6), (5, 8));
        assert_eq!(s.word_at(13), (9, 13));
        assert_eq!((s.word_before(8), s.word_after(4)), (5, 8));
    }

    #[test]
    fn lines() {
        let text = "ab\n\ncdé";
        for index in [0, 2, 3, 4, 5, text.len()] {
            assert_eq!(index_of(text, line_of(text, index)), index);
        }
        assert_eq!(line_of(text, 4).line, 2);
    }
}
