# Command Pages

`CommandPages` is a command search whose results can arrive later and open further pages. Open **Slider & Toggle → More → Command Pages**, or read the [demo](../../examples/gallery/command_pages.blood). For a fixed list with groups and shortcuts, use the [command palette](../api.md#command-palette).

The [quick-open example](../desktop-example.md#quick-open) uses a single palette across files, views and commands. The [native host](../../examples/desktop/panes.blood) passes events to the dismiss handler first and uses the search deadline to limit how long it sleeps.

## In an application

```blood
namespace demo

pub fn answer(mut c: plasma.CommandPages, now: u64) {
    match move c.advance(now) {
        .Search(ticket, page, text) => {
            // Start the request. Answer with the same ticket.
            let _ = (page, text.len)
            let _ = c.resolve(ticket, [
                plasma.CommandResult { id: 1, label: "Mute audio" },
                plasma.CommandResult { id: 2, label: "Audio output", child: .Some(plasma.CommandPage { id: 2, title: "Output" }) }
            ])
        }
        _ => ()
    }
}

pub fn update<Msg>(mut c: plasma.CommandPages, mut root: plasma.RootView, mut cmds: ui.Cmds<Msg>,
    move e: plasma.CommandPageEvent, order: [plasma.FocusTarget], now: u64) -> u64 {
    if move c.handle(mut root, mut cmds, move e, order, now) is .Run(_, id) { return id }
    0
}
```

## API and states

- Create it with `CommandPages.new(host, key)` and call `open` with the first page, the opener and its focus order.
- Call `advance` after `open` and `handle`, and again at `wakeup()`. A search starts 180 ms after typing stops. Change that with the third argument of `new`.
- Answer each search with `resolve` or `fail`. An answer to an older search is ignored. A failed search offers Retry.
- `Run` arrives after the dialog has closed and focus has returned.
- Draw with `render` in the root's Layer plane. Pass host events to `host`, and send the result of `settle` back to `handle`.
- Announce `announcement()`. Focus stays in the search field, and Orca does not repeat a note that changes there.

IDs must be above zero, and labels unique within a page. Going back restores the earlier search and highlight.

## Keyboard

| Key | Result |
| --- | --- |
| Up, Down, Tab | Change the highlighted command. |
| Enter | Run it or open its page. After a failure, try again. |
| Backspace in an empty field | Go back a page. |
| Escape | Close every page. |

Pages can nest eight deep.

[Tests](../../examples/gallery/command_pages_tests.blood) · [Window, speech and cost checks](../desktop-checks.md)
