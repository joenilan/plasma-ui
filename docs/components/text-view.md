# Text View

`TextView` shows Markdown or HTML as text people can select and copy. Open **Slider & Toggle → More → Text View**, or read the [demo](../../examples/gallery/text_view.blood).

## In a view

```blood
namespace demo

pub enum Msg { Notes(plasma.TextViewEvent) }

pub fn notes() -> plasma.TextView {
    plasma.TextView.new("# Sound check\n**Voice** first.\n[Mix guide](https://example.org/mix)", .Markdown)
}

pub fn draw(mut v: ui.View<Msg>, d: plasma.TextView, p: plasma.Palette) {
    d.render(mut v, "notes", 320.0, p, |e| .Notes(e))
}

pub fn update(mut d: plasma.TextView, e: plasma.TextViewEvent) -> Option<str> {
    match d.handle(e) {
        .Copy => .Some(d.selected()) // Write this to the clipboard.
        .Open(link) => d.url(link)   // Decide whether to open it.
        _ => .None
    }
}
```

## API and states

Before layout, call `fit` with the same width you draw at. The [demo](../../examples/gallery/text_view.blood) shows how to pass the window's text measurement. `replace` updates the source. When Markdown only grows at the end, earlier lines keep their layout, so it suits streamed text.

Supported: headings, paragraphs, bold, italic, strikethrough, inline code, code blocks, lists, tasks, quotes, tables, rules and links. For italics, load an italic font and set `italic_face`. Without one, italic text uses the medium weight.

## Safety

Scripts, styles, frames and embedded objects are dropped. Images initially show their description. No image data is downloaded. Only `http`, `https` and `mailto` links work. The view never opens a link itself.

## Keyboard

Tab moves between blocks and links. Arrows move the caret and Shift extends a selection. Use Shift+Up or Shift+Down to extend across blocks. Ctrl+A selects the focused block or cell. Ctrl+C copies the selected text. Escape clears the range.

Drag in either direction from prose through a table and into code. `selected()` returns plain text in reading order, with tabs between cells and newlines between rows and blocks. Decorative rules disappear. The endpoints are grapheme boundaries in the laid-out text. Changing the document clears the range. Call `clear_selection()` when two different documents have identical text.

## Inline content

In Markdown, use `inline_range(block,index)` to identify an image occurrence. Its half-open byte ranges are `start..end` in the source and `first..last` in the displayed text. Pass a window-local `.Picture(source)`, a themed `.Badge(tone)` or `.Text` to `set_inline(block,index,content,width,height)` and refit after a size change. `inline_hit(block,x,y)` uses block-local coordinates measured from the start edge. The painted object occupies one selection step. Copy preserves its text description. HTML images keep their textual fallback.

For animation, create a [FrameTrack](../../plasma/animated_media.blood) with a fresh nonzero key, start time and uploaded frames with positive durations in nanoseconds. Share the track within one window. Give each pane a separate `MediaCursor`. Call `advance` with the track, clock, bounds, clip and reduced-motion flag. On change use `source` to update the occurrence and schedule `wakeup()`. Hidden panes request no timer. Reduced motion holds the first frame. The application decodes, uploads and releases images.

## Streaming Markdown

Start with `TextView.new("",.Markdown)`. Pass each complete UTF-8 chunk to `append_markdown`. A successful call returns the byte offset where parsing resumed. Complete lines outside code fences keep their measured layouts and selections. An incomplete line or open fence can be reparsed. An oversized chunk, HTML input or a previously truncated document returns `.None` without modifying the document.

## Limits

One-shot `new` and `replace` accept up to 16 KiB and 256 blocks. Streaming accepts up to 256 KiB and 4,096 blocks. Check `truncated` after parsing for structural limits, including tables wider than eight cells. `replace` resets the one-shot limits. Layout still visits the document. Selection works within one view and does not autoscroll between virtualized messages.

[Tests](../../examples/gallery/text_view_tests.blood) · [Window, speech and cost checks](../desktop-checks.md)
