# Desktop input controls

These working-tree APIs use the application's palette and dispatch messages. The [offline gallery](../desktop-example.md#attachments-and-media) provides a complete example.

## Files and delayed paste

Give each draft a persistent [AttachmentBatch](../../plasma/attachment_batch.blood) and a distinct owner ID. Route callbacks with the entire ticket. A file name is a display label and a row index can change during a transfer.

```blood
namespace demo

pub fn retry_cover(mut batch: plasma.AttachmentBatch) -> Option<plasma.TransferTicket> {
    let .Some(first) = batch.add("cover.png", "Artwork") else { return .None }
    if !batch.update(first, .Failed) { return .None }
    batch.retry(first)
}
```

Send progress with `update(ticket, .Uploading(.Some(fraction)))` and finish with `.Ready` or `.Failed`. Retry keeps the file ID and increments the attempt. Use `shift` to reorder and `remove` to discard. Late completions for old attempts and removed files are ignored. Keep the same batch and call `clear` between sends so IDs keep advancing. The application handles validation, actual transfer and cancellation of any outstanding work. Check for a nonempty batch separately when enabling attachment-only submission.

Call [Textarea.inspect_paste](../../plasma/textarea.blood) before ordinary key handling. When it returns an offer, consume that event and inspect the normalized text once. After a choice, restore focus to the editor, then call `insert_paste` for text or check `DraftPaste.current` before applying a reference. Discard a stale offer if the owner, draft revision, selection, focus or composition state prevents the edit. A path string never grants file access.

## Picking media

Populate [MediaPicker](../../plasma/media_picker.blood) with uniquely keyed choices. Pass the same root ID to event handling that the view uses for the picker. Reserve 456 points of inner width for its three columns. The image callback supplies loading, ready or failed images. Keep handles alive while displayed and release them in the host. Publish an image change by redrawing the existing model so the query, page and focused tile survive. See the [gallery image provider and dispatch](../../examples/gallery/desktop_files.blood).

## Confirmation and numbers

Forward [HoldButton](../../plasma/hold_button.blood) events to `handle`. While `holding()`, request frames and pass monotonic nanoseconds to `tick`. Run the action only on a true result from either method. Call `cancel()` when removing the control or leaving its page. A keyboard or accessibility activation arms a separately named second action. Escape or focus loss disarms it.

Use [NumberScrub](../../plasma/scrub.blood) with the same number specification as the exact editor. Paint `value(committed)` during motion. Store the returned change in history once on release. Cancel the gesture on navigation and route Edit to the exact field. The [desktop actions](../../examples/gallery/desktop_actions.blood) also support undo and redo.

## Editing several rows

Call [DataGrid.property](../../plasma/property_field.blood) with the visible column index. No selection yields no editor. An empty value shared by all selected rows is different from a mixed selection. Use `state()` to label that difference. Call `edit` only when input changes. Pass the resulting field and an application validator to `apply_property`. A changed selection, changed original cell or validation failure prevents a partial write. Refresh the snapshot when the data changes.

The [focused tests](../../examples/gallery/desktop_files_tests.blood) cover stale events, duplicate filenames, input cancellation and atomic edits.
