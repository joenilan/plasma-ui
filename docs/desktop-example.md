# Desktop gallery

Run `./run.sh --desktop` on Linux. Use `./run.sh --desktop --build` to compile without opening a window. The [example](../examples/gallery/desktop_demo.blood) uses local drafts, fixture attachments, and synthetic audio. It never contacts a provider, opens a terminal or requests a microphone. Copy writes the displayed snippet to the system clipboard. Closing the window discards the session.

Blood 0.0.26 permits these native services in `main`. The [desktop launcher](../examples/desktop/main.blood) uses the accessible entry package in the temporary Linux build directory. Install development headers for ATK 2.50 or later, atk-bridge-2.0 and gio-2.0. The ordinary gallery stays separate and uses its original dependencies. Both launchers use the same package resolver, gallery sources and tests.

Private Xvfb captures, 1360 × 880, dark mode and regular density

[![Conversation and editor](screenshots/desktop-example/conversation.png)](screenshots/desktop-example/conversation.png)

## Conversation and navigation

- Search thread names in the left rail. Collapse a project, change theme or density, or use the previous and next buttons. At widths up to 820 points, **Threads** opens a full-width list. It expands the selected group, clears a search only when it hides the selection, and scrolls the selected row into view. Press Space to reopen the conversation and resume editing. Widen to return to the split view. The list footer contains the theme controls. The thread model retains a separate document, draft, attachment batch and pending queue.
- Type in the composer. Enter submits and Shift+Enter adds a newline. Enter while working queues another message. Ctrl+Shift+Enter or **Send now** sends a new draft immediately. **Finish turn** takes the next queued item, or returns to idle. **Stop** leaves drafts and queued items intact. The **Keyboard shortcuts** page lets you record a second shortcut for immediate delivery.
- The [composer](../plasma/haiwire_composer.blood) supplies the input and grouped footer. The application supplies the status strip, model menus, queue and turn state. The **Full access** option is a fixture label with no effect on permissions.
- The conversation page illustrates bylines, an outlined reply, a copyable code block, expandable detail and document position buttons.

[![Selected thread in the private 620 × 570 window](screenshots/desktop-example/narrow-threads.png)](screenshots/desktop-example/narrow-threads.png)

## Detached documents

Run `./run.sh --panes` on Linux. The [Podcast Studio example](../examples/gallery/pane_workspace.blood) opens six documents with an excerpt of synthetic audio. Try dragging **Notes** after **Chapters** or pressing Alt+Right on the tab. Pin moves the tab into the protected group. An asterisk indicates a changed draft. Save or Ctrl+S updates only the in-memory copy. Middle-click or Delete asks before closing. Escape keeps the draft. Use **All tabs** to select a hidden document or reopen a closed one.

Choose **Detach** on an unpinned tab with a neighbor. Type in the new window, change its scale and close it. The tab returns with the draft and keyboard focus. Closing the original window instead promotes the companion to the main workspace. **Dock again** returns the document explicitly. Closing the last window ends the session.

The [host](../examples/desktop/panes.blood) owns each window, scene and accessibility bridge. [Dock and document tabs](components/dock.md#detach-and-return) own ordering and return placement. This example supports one companion. The private Xvfb driver assigns top-level input focus and sends native close requests. It verifies editing without clicking the field again. Switching software scale from 100% to 125% exercises layout and rendering. Physical monitor changes, window-manager focus policy, dragging between windows and speech in the detached window remain unverified.

[![Private Linux windows with separate scales](screenshots/desktop-example/panes-scale.png)](screenshots/desktop-example/panes-scale.png)

## Quick open

In `./run.sh --panes`, press **Ctrl+P** or click **Quick open**. Type a name to search all three categories, or choose one with the arrow keys and Enter.

- **Files** opens or reopens any of the six session documents. Their Markdown filenames are examples. The application never accesses the filesystem.
- **Views** switches between the editor with or without the waveform, or opens All tabs. The waveform also requires at least 390 points of window height.
- **Commands** saves the current note, changes its pin state or cycles the theme. Save is disabled for an unchanged note.

Use Backspace in an empty search to return to the previous list. Escape dismisses the entire picker, returning focus to the invoking control. From the keyboard, the active editor keeps its draft. The example offers quick open when the main window is docked and neither All tabs nor a close confirmation is open.

The [workspace implementation](../examples/gallery/pane_quick.blood) uses [Command Pages](components/command-pages.md) with a 110 ms debounce. A new query invalidates the previous ticket immediately. The [tests](../examples/gallery/panes_tests.blood) delay an old reply and attempt to activate it before the current results arrive.

[![Files over a draft in a private Xvfb window](screenshots/desktop-example/quick-open.png)](screenshots/desktop-example/quick-open.png)

## Document board

In the docked editor, press **Ctrl+B** or choose **Board**. Arrow keys follow the visible cards. From Outline in a wide window, press Right twice to reach Chapters, skipping the unavailable Mixdown. Enter opens the document. Return to the board to focus the last choice. Escape takes you back to the invoking control.

Resize the window to see four columns become two. Tab and the accessibility tree keep the same order. The three dots filter the board to **All documents**, **Script** or **Production**. Each button has a spoken page name and position. On the dots, use Left, Right, Home or End.

Choose **Tour** to highlight cards in the current filter. **Next** skips absent or disabled cards. Resize while a hint is open to see it follow its card. Escape returns focus to Tour. The **+** button opens **Board actions**. Up and Down cycle through the actions. Escape or a click outside closes the menu without activating the card underneath.

The [board](../examples/gallery/pane_board.blood) supplies logical rectangles to [spatial navigation](../plasma/spatial.blood). Tests inject controller directions on the same clock as key presses. The window uses keyboard and pointer input. No physical controller or touch device was tested.

[![Narrow document board](screenshots/desktop-example/board-small.png)](screenshots/desktop-example/board-small.png)

[Tour after resizing](screenshots/desktop-example/tour.png) · [Floating actions](screenshots/desktop-example/actions.png)

## Notification inbox

On the [board](#document-board), open **+** and choose **Inbox**. Wait for the two-second toast to disappear. History stays in place. Drag a message left, press Shift+F10 or choose **Actions**. Mark a message read or dismiss all entries from its source. Focus moves to the next surviving message, the previous one or Back when empty. Up and Down move through messages. Vertical drags scroll on release. This example mounts three messages at once.

**Sync** simulates two simultaneous refreshes and an audio error. The shell sends the urgent error to the reader, then the final status once. The example keeps the visual summary separate from the explicit reader announcements.

Choose a destination and type a reply. Studio accepts 48 graphemes and Script accepts 12. Switch between them with the draft intact. **Queue** stores one local pending message per destination. **Edit queued** restores it into an empty field. This fixture sends nothing and forgets both replies on exit.

[![Swipe actions in the private window](screenshots/desktop-example/swipe.png)](screenshots/desktop-example/swipe.png)

[Destination limit in the narrow window](screenshots/desktop-example/inbox-limit.png)

## Compact window

In the docked editor press **Ctrl+J** or choose **Compact**. The X11 example requests the top right of the usable display. Choose **Full window** or press Escape to go back to the draft. A window manager can decline a move or resize. On a host without window placement the compact content stays inside the existing window.

The [Linux host](../linux/desktop/tray.blood) also requests a tray icon from an existing XEmbed manager. An icon click uses the pointer display. Return or Space uses the window display. The shortcut remains available without a tray. Losing the tray leaves the window open. Restart the demo to register a newly started manager. No Wayland tray protocol is implemented.

[![Compact view](screenshots/desktop-example/compact.png)](screenshots/desktop-example/compact.png)

## Source connections

Choose **+** on the board and open **Sources**. Filter by name or switch between All, Favorites and Recent. A disconnected source stays selectable for recovery. Choose a row and press F6 to change its connection. Use **Reply** to finish a simulated request. Switch user before Reply to see a stale result rejected. **Mute** and **Pad press** use the same command. The pad, account and device events are synthetic. Neither control changes real audio.

[![Source recovery with keyboard focus](screenshots/desktop-example/retry-source.png)](screenshots/desktop-example/retry-source.png)

## Script editor

Press **Ctrl+E** in the docked document window. Click within the first line to try shaped text. **Two carets** previews insertions and **Rectangle** selects a column across three lines. **Apply** commits one undoable command. Pick **Original** or a history label and type to branch.

[![Column selection](screenshots/desktop-example/rectangle.png)](screenshots/desktop-example/rectangle.png)

Choose **Review** to fold the cue and find a hidden match. **Check** starts a synthetic analysis request. Choose **Reply** and step between diagnostics with **Next** or **Previous**. An edit before Reply invalidates the response. **Large log** opens a read-only buffer. Jump to **Last line** to see the end without indexing every row. See the [editor limits](components/editor.md#limits).

[![Review and parameter hints](screenshots/desktop-example/findings.png)](screenshots/desktop-example/findings.png)

## Project review

Open **Script → Project**. This session has three sample files. Edit the literal search and replacement fields, choose **Preview** and inspect each file. **Exclude file** affects that file only. Choose **Original** or **Incoming** and type a comment for the highlighted hunk. Previous and Next move through the changes. Switch between split and unified views without losing the reading position. Use **Disk edit** to invalidate one result before **Apply**. A new preview discards old review choices and notes.

[![Per-hunk review](screenshots/desktop-example/project.png)](screenshots/desktop-example/project.png)

Choose **Paths** to browse modified and added files. Include some paths and refresh. Existing paths keep their choices within each group. Newly added paths start excluded.

[![Paths after refresh](screenshots/desktop-example/paths.png)](screenshots/desktop-example/paths.png)

Choose **Recovery** to try a different draft. **Disk edit** simulates an external write. Saving a stale draft opens a comparison. **Keep draft** accepts the current disk revision as a base for a later save. **Reload** replaces local text. Both check the compared revision again. This demonstration has no filesystem access. The consumer owns indexing, file permissions and atomic writes.

[![Blocked draft save](screenshots/desktop-example/recovery.png)](screenshots/desktop-example/recovery.png)

## Console

Choose **Script → Console**. The terminal displays cells from the example, including a two-column glyph. Drag or hold Shift while moving the selection. **Ctrl+C** copies the selected text. Use Page Up and Page Down to move through scrollback. The sample displays typed text without executing it. The external application owns the emulator and PTY.

[![Selected wide glyph](screenshots/desktop-example/terminal.png)](screenshots/desktop-example/terminal.png)

Under **Logs**, combine a case-insensitive text filter with **Errors**. Pause following, append a message and copy the selected line. The example retains six lines and reports how many have dropped out. If the selected line is discarded it chooses the closest earlier match or the first remaining match.

Under **Captions**, choose **Next phrase** to deliver one more synthetic transcript update. **Large text** changes only the captions. Orca receives each completed phrase once in the private test. No microphone or transcription service is used.

[![Completed and interim captions](screenshots/desktop-example/captions.png)](screenshots/desktop-example/captions.png)

## External preview

In an X11 session, choose **Script → Console → Preview**. Start the [offline example guest](../examples/desktop/preview.py) with `python3 examples/desktop/preview.py SOCKET`. Substitute the displayed decimal socket ID. The helper uses PyGObject, GTK 3, VTE 2.91 and Xlib. It feeds local text into the terminal without a PTY. It runs no commands. Use application-owned guests only.

Choose **Focus preview**, type into VTE and press Tab to reach Details. Shift+Tab from VTE returns to Focus preview. Details hides the child before displaying its dialog. Escape restores the slot and focus. Back detaches the guest. The [private window check](../scripts/native/panes.py) verifies focus, geometry, visibility and guest exit. It disables the guest's accessibility bridge to isolate the host tree. The guest's own screen reader behavior, Wayland embedding and arbitrary third-party guests remain unverified.

[![Embedded offline VTE](screenshots/desktop-example/guest-active.png)](screenshots/desktop-example/guest-active.png)

## Studio tools

[Browse the private Xvfb captures](screenshots/README.md#desktop-example).

In `./run.sh --panes`, press **Ctrl+G** or choose **Tools** at full width. Run `./scripts/test-panes --workbench` under the shared lock for a private Xvfb and Orca session. The example opens at 930 × 480 logical points. At the 540 × 400 minimum, Ctrl+G still opens all twelve tools. Tab through the launcher and press Return to choose one. Escape returns focus to its button. Escape again returns to **Tools** at 792 points or wider and **Quick open** below that width.

The [launcher](screenshots/desktop-example/tools-light-compact-menu.png) groups tools by planning and analysis, automation and operations, production, and design and routing. **Theme** cycles through Dark, Light and High contrast for Documents. **Density** changes only the Studio tools. The window remembers the choice when you leave and reopen them. From Channel grid, press Shift+Tab three times to reach Theme. Space changes the setting and Tab moves to Density.

The [designer mode buttons](screenshots/desktop-example/tools-small-modes.png) show which constraints are active. When the [designer canvas](screenshots/desktop-example/tools-light-compact-design.png) has a colored edge, the arrow keys move the object. Tab into Overlay label to edit the caption. Shift+Tab returns to the canvas. In the [heatmap](screenshots/desktop-example/tools-contrast-compact-heatmap.png), focus changes a high cell to a neutral background with a colored edge. The exclamation mark and spoken warning remain.

[![Guest heatmap cell focused at 540 × 400](screenshots/desktop-example/tools-small-heatmap.png)](screenshots/desktop-example/tools-small-heatmap.png)

- **Channel grid** expands Studio with Return. The [light channel tree](screenshots/desktop-example/tools-light-compact-channels.png) shows the selected row behind the branch name and its detail line. Down moves to a child and Left collapses its parent. Select a channel, enter a gain and stage it. Apply and reject two changes together. Sort by a header, swap columns and save or restore the in-memory layout. Extra width is shared between columns without overwriting saved widths.
- **Schedule** shows the date above the time zone in the local time card. Switch between US and UK date order without changing local wall time. The example supplies a repeated hour, maintenance window and closed Sunday. Toggle weekdays and skip the exception date. Real time zone rules come from the application.
- **Insights** uses two slider thumbs, two plots with different timestamps and a keyboard heatmap. A dash means missing, zero is a measured value and an exclamation mark signals the threshold. Short windows give both plots the same reduced height so the Guest row stays visible.
- **Rules and presets** uses simulated controls. Try a collision, Escape, then a free input. Alt+Up or Alt+Down on the operator moves its validation with the rule. Restore both overrides together.
- **Timeline and goals** inserts a late failure. Jump to the prior failure, edit the middle reward threshold, then scroll the reading outline or use Up and Down on a section.

**Measured on Linux.** The Documents binary grew from 1,944,160 to 2,120,288 bytes. In three paired private launches with two seconds of warmup, both versions used 0 ms of process CPU during the following two seconds at scheduler tick resolution. Median resident memory changed from 180.4 to 180.7 MiB. All five new pages had zero allocations per 1,000 forced redraws in the headless profile. These measurements cover the fixtures only.

### Playback and session tools

- **Control room** uses simulated replies. Retry guest audio, step through the update flow, join or leave a call and connect the microphone to enable **Go live** and start the countdown. Abort waits for the simulated cleanup reply. Below 864 points wide the actions sit beneath the status in each group, including during a download or countdown.
- **Preferences** searches nested labels, keywords and requirements. Search for “mic”, open Noise reduction and enable its prerequisite. Escape returns to the result. Color preview changes one subtree only.
- **Control desk** uses F6 to simulate external fader automation. Take requests are versioned. The application supplies elapsed seconds, cue lines and the result of the static weighted display. At 800 × 460 or larger, the segment chart sits beside the mixer. In smaller windows choose **Segments** and explore the chart with the arrow keys. **Next outcome** updates the result independently. Escape or **Back** returns focus to the gain slider and preserves a pending take.
- **[Clip timeline](screenshots/desktop-example/tools-small-transport.png)** uses a five-second grid. The overview shows the current playhead, trim intervals and keyframe times beside their sliders. **Zoom in** gives the readout space to the sliders without changing the selected times. Trim either track or move its keyframe. Accept or reject a seek and try a live source without a known duration. Artwork is generated locally. No video engine, hardware, updater or conferencing service is connected.

**Measured on Linux.** The four added views had zero allocations per 1,000 headless redraws. Documents grew from 2,120,288 to 2,230,880 bytes. In three paired Xvfb launches per build, median RSS changed from 180.4 to 180.7 MiB. Both used 0 ms idle process CPU in the two seconds after a two-second warmup, at scheduler tick resolution.

### Artwork and routing

- **Artwork** compares two small rasters through one camera. Drag the divider or use the slider’s arrow keys. Place the pointer over a detail and use the wheel to zoom. Drag empty space or use arrows on the picture to pan. Fit and Actual reset the view. The [X11 clipboard](platform.md#png-clipboard-on-x11) can replace the first image. A failed paste preserves it.
- **Overlay designer** uses a 480 × 270 preview for 1920 × 1080 output and 360 × 270 for 1440 × 1080. Drag an edge to resize. Turn on **Crop** to trim instead. **Lock ratio** keeps the aspect ratio and **Snap** toggles alignment. A short accent line marks each pressed toggle. Turn the object with the top handle. Drag the background to pan. Frame centers the object. Escape restores the gesture snapshot. The four directional buttons move the label by 40 output units. Save and Restore hold its position in memory. Click inside the relocated field to place the caret. Commit creates one undo entry for the whole edit.
- **Layers and routing** keeps selection by key as siblings move with Alt+Up or Alt+Down. Try placing Foreground in its own descendant. A locked or hidden parent affects its children. Choose Microphone to preview a route and Master audio to connect. Monitor video rejects the incompatible signal. Remove master during preview to exercise disconnect recovery.

## Desktop alerts

Open **Script → Console → Alerts**. Quiet and Private start enabled. A visible summary remains even with sound muted. Private replaces the document name before the text reaches either the operating system or the accessibility tree. Quiet asks the notification provider to suppress sound. The provider decides how to present alerts.

**Send alert** requests a real desktop notification for the sample Chapters document. The default action selects its tab while the document is still open and accessible. The app ignores expired or mismatched actions. It also refuses to interrupt a modal, detached pane or unrelated editor. Close the tab before activation to exercise recovery. No system permission or real desktop notification is required by the [isolated driver](../scripts/native/panes.py).

[![Private alert without a document name](screenshots/desktop-example/alert-redacted.png)](screenshots/desktop-example/alert-redacted.png)

**F8** toggles Quiet in Alerts, pauses or resumes Logs, and opens Details in Preview. The app leaves the shortcut alone in a text field, during composition and inside a modal. Closing the dialog restores the preview binding. The [Linux API](platform.md#linux-notification-actions) is separate from the SDK's in-memory notification provider.

## Attachments and media

Click **+** in the composer to browse twelve local prints. Search by name, filter favorites or page through six tiles at a time. Click a tile or press Space to preview. Arrow keys move between tiles, including across pages. Press Enter on the active tile or choose **Attach**. Escape returns to the draft. The illustration arrives after a short delay without resetting the active tile.

[![Private Xvfb, artwork picker at 570 × 470](screenshots/desktop-example/art-picker-small.png)](screenshots/desktop-example/art-picker.png)

Paste `/tmp/Blue hour.png` or a single absolute file URI into the editor. Choose **Attach reference**, **Paste text** or **Cancel**. The default is cancellation. Try attaching the same name twice, moving the second file above the first and removing just one. Each has a unique number. The [paste test](../examples/gallery/desktop_files_tests.blood) checks that a changed selection or composition prevents a stale insertion.

The [demo](../examples/gallery/desktop_files.blood) accepts up to eight filenames ending in PNG, JPG, JPEG or WebP per draft. Choose **Nightfall** from the picker to simulate a failed first attempt. Retry it without restarting any successful neighbors. Sending waits until all remaining files are ready. This is a local simulation with generated images and suffix checks. It never opens a pasted path, validates file contents or uploads data.

[Paste choices](screenshots/desktop-example/file-offer.png) · [Reordered duplicate attachments](screenshots/desktop-example/file-moved.png) · [Control contracts](components/desktop-input.md)

## Interactive history

Open **Live message history**. The [offline archive](../examples/gallery/desktop_history.blood) starts with 10,000 stable message IDs and repeats a short studio conversation. Only visible rows and one extra row at either end mount controls.

- **View artwork** opens a placeholder. After a simulated 900 ms delay the window uploads a local illustration on first use and measures the larger row. Scroll down just after opening it. Later messages should stay in place when the cover loads. Hiding, deleting or paging out the preview cancels it.
- **Pin** adds a status line. Wheel away and back to restore the same keyboard target. Focusing another control cancels that return. **Load earlier** and **Load newer** shift the window by 20 IDs, retaining a surviving reading anchor where the scroll limits permit.
- **Remove** deletes a message from this session, including when paging back. Focus moves to the next Pin button, or the preceding one at the end. Space now pins that message. An empty archive returns focus to Conversation.

[![Private Xvfb capture of the pinned message and cover](screenshots/desktop-example/history.png)](screenshots/desktop-example/history.png)

**Measured on Linux, 2026-12-29.** After removing message 1001, AT-SPI reported focus on “Pin 1002, 1 of 9999”. Orca spoke the same label and button role. The [bridge](../linux/atspi/bridge.blood) exposes the virtual viewport as a named scroll pane. This prevents a second, misleading announcement of the mounted child count. Ordinary lists retain their existing roles.

### Search and restore

Press Ctrl+F and type **artwork**. The header previews the current match. Up and Down change the preview. Enter or **Jump** reveals the row and opens the cover. Escape or **Clear** returns to the original reading position, including the offset into a surviving row. The strip at the right groups nearby matches. Activating a crowded marker cycles its matches. The arrow buttons reach every match.

**Save** remembers one query and one stable message ID in this session. After clearing, **Restore search** runs the query against the current archive. If the message disappeared, the first remaining result becomes the preview. Restoring never jumps by an old row number. Results are rebuilt on edits and archive changes. The [document map](../plasma/document_map.blood) renders at most 32 marker slots.

[![Private Xvfb search capture](screenshots/desktop-example/revealed.png)](screenshots/desktop-example/revealed.png)

## Design review

Open **Design review** and select **Review**. Cancel or Escape returns to the opener. **New revision** replaces that record and focuses the surviving row. An action from the previous card cannot approve its replacement. Expand **Design checks** and **Check layout**, finish the running check, reverse the order and collapse the group. Reopening preserves each child's disclosure. The [review example](../examples/gallery/desktop_review.blood) uses local data and inline decisions. It does not authorize external actions.

[![Private Xvfb capture of a review and grouped checks](screenshots/desktop-example/decision.png)](screenshots/desktop-example/decision.png)

## Labels

Open **Scratchpad**. Paste `mix, bad name, mix` into **Add labels** and press Enter. The example flags spaces on the middle label. With an empty field, Up or Backspace focuses the last removal button. Use arrows to navigate, then Delete, Backspace or Space to remove that occurrence. The next token receives focus, or the editor if no token follows. In private Xvfb, Orca spoke “Remove mix, 3 of 3” and the button role.

The [token field](components/token-field.md) accepts plain comma or line delimiters without CSV quoting. Submission trims values, skips blanks and calls the application's validator for each token. A nonempty result is its error message. Inspect `len()` and `item(i)` before using the values. The model limits each batch to 16 KiB and the total to 64 tokens. An over-limit batch remains editable. Pass the same root ID to `handle` that `render` creates. Use `token_target(root,id)` for focus, with zero for the editor.

[![Private Xvfb capture of two identical labels and a validation error](screenshots/desktop-example/label-target.png)](screenshots/desktop-example/label-target.png)

Hold **Hold to clear labels** for 900 ms to remove committed tokens while retaining the draft. Release early, move outside or leave the page to cancel. With the keyboard, activate once and then choose **Confirm clear**. Escape disarms the button. In private Xvfb, Orca spoke “Hold to clear labels”, “Activate again to confirm or Escape to cancel” and “Confirm clear”. After confirmation, focus returned to **Add labels**. See the [private capture during a hold](screenshots/desktop-example/clearing.png).

## Color and layout

The desktop example uses Plasma’s [standard theme](theme.md) with Dark, Lilac and Regular as the defaults. Click the accent name next to the density control to cycle through Lilac, Blue, Mint, Amber and Rose. On narrow layouts the accent moves to the header. The choice stays local to this window.

Tabs and thread rows use the palette’s focus border inside the target. Blood 0.0.26 paints an additional ring 3.5 points outside a `focus_for` target, where adjacent controls can cover it. These controls use the focused button state alone. A selected tab keeps its accent underline when keyboard focus moves away.

For a continuous tree guide, set the list gap to zero and pass the row spacing as `RailItem.gap_before`. A nested guide spans the full row, including this space. The button starts below the space, with the same height and hit area in either density. A flat, filtered list omits the guides.

Haiwire informs the spacing, grouping, corner radii, shadows and interaction states. The application owns branding. Pass the palette from `Theme.palette()` to `DesktopSurfaces.from_palette` and the controls. To customize an app, change the relevant fields on its local palette before resolving surfaces. Keep focus and status colors independent of the accent. High contrast replaces soft shadows with solid edges.

## Appearance

Choose **Appearance** in the desktop rail. These changes affect the type specimen and color strip. The application theme stays independent.

- **Font family** previews five results at once. Choose Serif as the page opens to compare [the temporary fallback](screenshots/desktop-example/family-pending.png) with [the registered font](screenshots/desktop-example/family-loaded.png). Studio Script is a missing-family fixture. Both states identify the fallback.
- **Color wheel** accepts drag and arrow keys. Drag to the center, turn hue with Left or Right, then press Up to bring the color back. Tab through Value to reach eight named swatches.
- **Presets** loads children on expansion. Open Editorial, activate the failed row to retry, and choose Night shift. Open Studio for a second Night shift. The [Editorial preset](screenshots/desktop-example/preset-first.png) selects Serif and Amber. The [Studio preset](screenshots/desktop-example/preset-second.png) selects Monospace and Mint. Both display their full path.

[![Private Xvfb, 570 × 470 font picker](screenshots/desktop-example/small-families.png)](components/appearance.md#font-family)
[![Private Xvfb, 570 × 470 color wheel](screenshots/desktop-example/small-wheel.png)](components/appearance.md#wheel-and-swatches)

## Workspace setup

The [offline wizard](../examples/gallery/desktop_setup.blood) combines a [form](components/form.md), a [stepper](stepper.md), an account picker and a [questionnaire](questionnaire.md). It uses fictitious accounts. No directory is created and no access is granted.

1. Leave both workspace fields empty and press **Continue**. Focus returns to the first missing field. Enter a name, continue and type a folder label. Clear **Choose an account** to skip that step. **Previous step** follows the same route back and retains both values.
2. With the account step enabled, hover over **Reveal**. The address stays concealed in the caption, hover text and accessible description until activation. Switch accounts or leave the page to conceal it again. The avatar always uses an account letter. This is a display preference. Applications still own secret storage and logging.
3. Enter a local review note, try advancing without a decision, then choose **Keep private** or **Allow once**. Review the answer before submitting. Submission disables the completed request. **New request** starts another with a fresh ID. The [event tests](../examples/gallery/desktop_setup_tests.blood) replay an earlier submission against a new review and check that it has no effect.

The request ID belongs to this local session. Leaving review invalidates outstanding messages. Returning to the same workspace preserves the draft. Changing workspace fields or account clears the previous answers. A production host should also check request ownership at its effect boundary.

[![Private Xvfb, account switch with concealed hover text](screenshots/desktop-example/wizard-hidden.png)](screenshots/desktop-example/wizard-hidden.png)
[![Private Xvfb, reviewing the local permission answer](screenshots/desktop-example/wizard-submit.png)](screenshots/desktop-example/wizard-submit.png)

## Studio

**Routing matrix** has four sources and four buses. Toggle one intersection with Space. Disconnect Music to disable its row, then reconnect it to see the same routes. Source and bus IDs determine focus and routing. Each switch has both names, even when its face only shows On or Off. With Music disconnected, Tab from Microphone → Preview skips to Voice chat → Live. Reconnect Music and the same Tab goes to Music → Live.

**Timeline and levels** shows supplied peak pairs. Choose a channel, adjust the region, zoom and seek. The region handles and position slider always use full-clip coordinates. Adjust the gain dial with arrows or Page Up and Page Down, drag it vertically, type a percentage and apply it, or press Backspace on the dial to reset. Start the signal monitor to sample synthetic data. Sampling stops when paused or on another page.

Drag the **Gain** label horizontally for a [live preview](screenshots/desktop-example/scrub.png). Each step takes four points, or forty with Shift. Escape restores the initial gain. Releasing commits one undo entry. Enter opens exact entry.

**Channel levels** shows an editable snapshot. Select a channel, choose **Edit gain** and reverse the rows before saving. The draft follows the original channel ID. A value outside 0–100 leaves the editor open. Escape cancels.

Select two channels with different gains and choose **Edit selected**. The inspector shows [mixed values](screenshots/desktop-example/mixed-levels.png). Type a new gain and press Enter to change the selected gains together. Each channel keeps its original output. The [inspector tests](../examples/gallery/desktop_files_tests.blood) also cover an empty value, a uniform value, invalid input and a changed selection.

[![Studio controls in the private Xvfb window](screenshots/desktop-example/studio.png)](screenshots/desktop-example/studio.png)

## Reusable APIs

| Source | Contract |
| --- | --- |
| [Quick open](../examples/gallery/pane_quick.blood) | Use one `CommandPages` instance for the picker. Dispatch by stable document ID and restore the invoking control on cancellation. |
| [Dock return](components/dock.md#detach-and-return) | Pair each `undock` with one `redock`. Keep the ticket with the application-owned window. |
| [Document tabs](components/dock.md#document-tabs) | Keep a draft per ID. Use `mark` for dirty state, `panel` for the selected tab relationship and the result of `handle` for confirmed closure. |
| [Toolbar shortcuts](toolbar.md#shortcuts-and-overflow) | Bind all logical tools with `bind_tools`. Recheck with `shortcut_pick` before applying the action. |
| [Appearance](components/appearance.md) | Family choices survive face registration. Color coordinates survive neutral edits. Path selection uses unique keys and attempt-specific requests. |
| [Desktop input](components/desktop-input.md) | Stable transfer tickets, a deferred clipboard read, a paged media grid, hold confirmation, numeric previews and atomic property edits. |
| [Desktop surfaces](../plasma/desktop_surface.blood) | `Surface.style` sets fill, edge, stroke, radius, optional individual corners and shadow. `DesktopSurfaces.from_palette` provides pane, group, selection, bubble, code, dock and popup styles. `MessageLine` shows a compact byline, optional monogram and one line of body text. `RailItem`, `Chip`, `thread_byline`, `status_dot`, `snippet` and `document_marks` take app data and messages. Set `Chip.glyph` to draw an [icon](icon.md) instead of text. The label then becomes the accessible name. |
| [Interactive rows](../plasma/interactive_rows.blood) | `VirtualList.actions` mounts keyed children. Call `ActionFocus.settle` after layout. Clear it on navigation. After a removal, sync the geometry and call `VirtualList.recover_action` for the displaced keyboard target. It reveals the surviving key chosen by `recover_row`. The app focuses a safe child after layout or a fallback when none survive. |
| [Reading position](../plasma/message_scroller.blood) | Set `MessageScroller.hold` flags independently for hover, selection and manual pause. Latest releases the manual hold. Use `VirtualRows.measure` on variable rows, then `VirtualList.sync` after measurements or reordering. |
| [Rich text](components/text-view.md) | `TextView.selected` copies across blocks within one document. Append UTF-8 Markdown using `append_markdown`. Resolve embedded media by occurrence, using `set_inline` before fitting. |
| [Matches](../plasma/document_map.blood) | `DocumentMap.collect` accepts one stable key per matching row. Use `preview` and `step` before revealing `current`. Save the original `VirtualList.bookmark` and call `restore_position` after restoring the previous measurements. |
| [Text input](../plasma/textarea.blood) | `position()` returns revision and selection in UTF-8 bytes, with caret bounds after focused layout. `completion()` recognizes a whitespace-delimited @mention or /command. `replace_range` checks owner, revision, focus, selection, composition and grapheme edges before one splice. The app supplies suggestions. |
| [Shortcuts](../plasma/keyboard.blood) | Set `ShortcutRecorder.status` to `.Listening`, route keyboard input through `capture` before normal shortcuts and pass the other active bindings. Escape cancels, Backspace clears, Tab cancels and passes through. The app owns global registration. |
| [Queue](../plasma/queue.blood) | Use `revise` for a keyed draft, `insert_at` to apply a final drop position and `dispatch` after acceptance. Locked items cannot be moved or crossed. |
| [Grid edits](../plasma/grid_edits.blood) | `DataGrid.edit` accepts a row index and visible column index. `CellEdit.number` validates a numeric draft. `rectangle` and `preview` use plain rectangular TSV and skip hidden columns. Quoted values and embedded line breaks within cells require a separate importer. Treat spreadsheet formulas as untrusted. `commit` validates all stable IDs, prior values and app rules before writing the snapshot. Persist changes in the app model before replacing the snapshot again. |
| [Routing](../plasma/routing.blood) | Supply distinct stable `Endpoint.id` values per axis. `routing_matrix` reads and emits pairs of IDs. `route_id` identifies the native switch. Retain unavailable endpoints to preserve placement. |
| [Studio](../plasma/studio.blood) | `Waveform.render` reads at most 2,048 normalized peak pairs. Supply the peak resolution for the visible time range. `knob` shares slider range, step and action ID. `Scope.push` accepts at most the last 256 values per batch and ignores hidden or paused input. No audio decoding occurs in a view. |
| [Dock](components/dock.md) | Supply up to eight unique panels. `equalize(id)` resets just the enclosing split. The layout remains a single window. |

## Verification boundary

See [desktop tests](../examples/gallery/desktop_tests.blood) and [text input tests](../examples/gallery/textarea_tests.blood). The [115 desktop checks](desktop-backlog.md) are a separate work list from the completed [framework audit](PARITY.md). A model test alone cannot establish native accessibility, performance or adoption in a real application.

- **History** covers keyed controls, measurements and holds. Delayed artwork and focus recovery use a local fixture. The [Text View tests](../examples/gallery/text_view_tests.blood) cover selection within one document. [Playback tests](../examples/gallery/animated_media_tests.blood) use synthetic handles and a simulated clock. Real decoding, delivery and selection across virtualized messages remain open.
- **Input** covers draft state, local queue actions, shortcut conflicts and checked range replacement. The attachment tray and media picker use fixtures. OS file ingestion, upload transport, the anchored suggestion popup, queue undo and full input-method transitions across threads remain open.
- **Workspace setup** exercises conditional navigation, masked presentation and local answer handling. No real permission service or persistent account store is connected.
- **Appearance** uses a supplied catalog and a simulated folder service. System font discovery, real storage and reader speech for these three controls remain unverified.
- **Workspace and data** cover nested splits, identity-based edits, rectangular previews and switch state. The separate document example covers two native windows. The [Linux reader check](../scripts/native/desktop.py) listens for both routing headers and the checked state. A [fresh AT-SPI client](../scripts/native/atspi/routes.py) checks all 16 intersections before and after reconnecting Music.
- **Studio** uses deterministic fixture data. Device audio, production streaming and native reader output remain unverified. The scope currently reports the latest sample and count.
- **Developer tools** cover application-supplied terminal cells and a separate XEmbed guest. The input fixture does not launch a shell. The notification test uses a private bus and a test-owned service.
- **Studio tools** use bounded fixtures. Linux AT-SPI checks exercise names, values, focus and selections. Orca samples cover branch levels, a single retry, a high heatmap cell and the segment chart. Full narration in every view, physical devices, native Wayland clipboard support, Windows and macOS remain unverified.

## Reproduce the checks

Run one command at a time from the repository root.

```sh
flock --close "$HOME/.cache/blood-heavy.lock" ./run.sh --test
flock --close "$HOME/.cache/blood-heavy.lock" ./scripts/test-panes --reader
flock --close "$HOME/.cache/blood-heavy.lock" ./scripts/test-panes --workbench
flock --close "$HOME/.cache/blood-heavy.lock" ./scripts/test-panes --appearance
flock --close "$HOME/.cache/blood-heavy.lock" ./scripts/test-desktop
flock --close "$HOME/.cache/blood-heavy.lock" ./scripts/test-desktop --reader
flock --close "$HOME/.cache/blood-heavy.lock" ./scripts/native/desktop-profile
```

The [Studio tools driver](../scripts/native/workbench.py) runs the individual tools in separate Documents processes. The narrow test then visits all twelve in one 540 × 400 window. It checks named controls against the window bounds with AT-SPI and verifies launcher focus on return. During a simulated download, it compares the widths of all three action buttons at 540, 863, 864 and 930 points and checks that Advance keeps focus. Set `PLASMA_TOOL=narrow` before the workbench command to run that sequence alone. The private GTK peer owns its own test selections. Captures go to `build/panes-check`. In the headless probe, pages 40–44 cover the five data views, 45–48 cover the control room, preferences, control desk and clip timeline, and 49–51 cover artwork, design and routing. Pages 52–63 repeat those twelve tools at 540 × 400. Page 64 measures the separate segment chart. Pages 65–77 repeat pages 52–64 in compact spacing and light mode.

The `--appearance` option runs that narrow sequence separately in all three themes at both densities. To repeat one combination, append e.g. `light-compact` or `contrast-regular`. Each session has a private home, Xvfb display and accessibility bus. The check measures named button targets against a 24-point minimum and samples pixels along the focused launcher tile, tree branch, heatmap cell and designer canvas. It checks the background inside an unselected channel button against the page surface, which catches the host’s dark default fill in light mode. It also checks that Tab clears the canvas ring. Additional states cover the selected sort header, maintenance warning, appended sample and nested layer. Each combination writes its own folder under `build/panes-check`.

The [window test](../scripts/native/desktop.py) uses Python with Pillow, Tk for private clipboard ownership, Xlib, XTest and a private Xvfb display. With `--reader`, it starts a private bus, Orca and a file-backed speech sink to test the focused neighbor, token position, two-step label confirmation and routing switches. The regular check runs without a reader. Both check delayed font registration, wheel center and keyboard selection, and two same-named presets. They also verify setup field focus, concealment after switching accounts and a local review submission. They exercise the artwork picker at two sizes, reorder duplicate attachments, retry a failed transfer, open the history artwork, remove the first message, pin the next one, resize to 620 × 570, compare the reading area after clearing search, recall the saved result, dismiss a review, paste and remove duplicate labels, cancel and complete a pointer hold, scrub and restore gain, change routes and channels, cycle the five waveform accents and verify that the starting color returns, compare the selected region before and after zoom, update two gains while preserving their outputs, open a cell editor and check that a second message can be typed without refocusing. It saves local screenshots under `build/desktop-check`. The [headless probe](../scripts/native/desktop-profile) uses a 1360 × 880 scene with OutlineText and FakeShell. Page indices 0 through 4 correspond to conversation, history, routing, studio and channel levels. Pages 5 and 6 measure the expanded cover with a pin and the last page with five-digit IDs. Pages 7 and 8 show active search and expanded review. Pages 9 through 12 show the artwork picker, duplicate attachments, mixed gains and an in-progress hold. Pages 13 through 15 cover family previews, the wheel and the collapsed preset picker. Pages 16 through 18 cover the three setup steps. The headless probe uses a synthetic image handle. Each run warms up with 40 redraws, times 1,000 invalidated frames per page and fails if they make a heap allocation. A paused signal monitor is used. These are redraw measurements, excluding native rendering and screen-reader work.

The [document window test](../scripts/native/panes.py) also needs GTK 3, VTE 2.91, Python GI and a build with systemd development headers and libsystemd available for the [mock notification service](../scripts/native/notification_service.py). It exercises an offline emulator on X11 and verifies notifications only on its private session bus.

## Linux measurements

**Measured on 2026-12-29** with Blood 0.0.26. The gallery suite went from 667 to 683 passing tests with the first desktop examples, then to 686 with interactive history and 701 with rich selection, review, search and token entry. The [desktop input tests](../examples/gallery/desktop_files_tests.blood) raised the total to 711. [Appearance tests](../examples/gallery/desktop_style_tests.blood) brought it to 717 and [setup tests](../examples/gallery/desktop_setup_tests.blood) to 721. The working-tree Input Overlay check used Blood 0.0.25 with 67 passing tests and an offline private demo. The working-tree run does not establish a Git dependency. The private reader check covers the history transition, token position, hold confirmation and routing switches. Separate AT-SPI clients check the account name and description before reveal, after reveal and after switching accounts. Other new controls still need a full reader review.

Three release runs of the headless probe with the standard Plasma palette, each with 1,000 redraws per view, produced these ranges. All timed loops made zero heap allocations. The first version of the expanded history allocated 17 times per redraw at the end of the list. Writing the position separately with `node_label` removed that cost. The earlier studio fixture made three per redraw when formatting longer labels.

| View | Mean time per redraw across the three runs |
| --- | ---: |
| Conversation | 100.2–124.6 µs |
| History before adding bylines, artwork and removal | 90.1–93.1 µs |
| History with message text, bylines and actions | 151.3–157.6 µs |
| History with the cover open and one pinned row | 140.8–142.2 µs |
| History at the last message | 153.4–155.9 µs |
| Routing | 90.9–93.4 µs |
| Studio | 102.5–104.9 µs |
| Channel levels | 88.8–89.4 µs |

The initial size and idle comparison, before the palette update, used one release build per executable and three alternating launches per executable on a private 1360 × 880 Xvfb display. Sample process RSS after two seconds of warmup and two seconds of idle time. None of the idle intervals registered a process CPU tick in Linux procfs. These are idle samples, not peak memory or interactive CPU measurements.

| Launch | Release bytes | RSS range |
| --- | ---: | ---: |
| Existing gallery before desktop changes | 3,684,896 | 179.7–230.9 MiB |
| Existing gallery after desktop changes | 3,688,992 | 179.6–230.8 MiB |
| Separate desktop example | 1,710,624 | 207.1–257.9 MiB |

**Measured on 2026-12-29** before and after adding interactive history and linking the reader bridge. The desktop executable built by `./run.sh --desktop --build` grew from 1,710,624 to 1,808,992 bytes. In three paired launches per version on private 1360 × 880 Xvfb, process RSS on the initial conversation page ranged from 207.2–258.0 MiB before and 207.9–259.1 MiB after. With the reader bus absent, neither version registered a process CPU tick in the two idle seconds after a two-second warmup. These samples exclude image upload and active scrolling.

**Measured on Linux, 2026-12-29** after adding search, review and token entry. Three release runs of 1,000 invalidated redraws per view after 40 warmups made zero heap allocations in all nine views. On this build the initial history took 152.9–154.7 µs per redraw. Search over the same fixture with crowded markers visible at the end of the archive took 203.6–207.8 µs, compared with 153.7–155.2 µs there before typing a query. An open decision with an expanded check took 104.7–106.2 µs. These loops exclude rebuilding matches on a keystroke.

The desktop binary grew from 1,808,992 to 1,874,528 bytes, one release build per version. Three paired launches per build on private 1360 × 880 Xvfb without a reader bus measured RSS of 208.0–259.5 MiB before and 208.0–259.4 MiB after. After a two-second warmup, procfs showed 0, 0 and 10 ms of CPU time in the baseline two-second idle samples and 0 ms in each new sample. The sampling resolution is 10 ms. This measures the initial conversation page.

**Measured on Linux, 2026-12-29** after adding desktop input controls. All 13 views recorded zero heap allocations during the timed redraws. Three release runs per view, each with 40 warmups and 1,000 invalidated frames, gave these ranges for the four added views.

| View | Mean time per redraw across the three runs |
| --- | ---: |
| Media picker, six synthetic image handles | 125.2–130.0 µs |
| Duplicate filenames, one failed transfer | 106.5–107.9 µs |
| Four channels with mixed gain | 94.2–96.6 µs |
| Label confirmation halfway through a hold | 89.3–93.1 µs |

One release build per version measured 1,874,528 bytes before and 1,944,160 bytes after. In three paired launches per build on a private 1360 × 880 Xvfb display without a reader bus, initial conversation RSS ranged from 207.9–259.1 MiB before and 208.0–259.4 MiB after. Neither version registered a CPU tick during the two idle seconds following a two-second warmup. These samples exclude active transfers and artwork generation.

**Measured on Linux, 2026-12-29** after adding Appearance. The release executable grew from 1,944,160 bytes to 2,075,232 bytes. The initial conversation used 207.8–259.5 MiB RSS before and 208.1–259.2 MiB after. Neither build registered a CPU tick in the idle samples. This comparison used one release build and three paired launches per version, with the same Xvfb configuration and two-second warmup and idle intervals described above.

**Measured on Linux, 2026-12-29** with the workspace wizard and Appearance in the same release. All 19 views made zero heap allocations in the timed loops. These six additional views used the same 1360 × 880 headless scene, 40 warmup redraws and three release runs of 1,000 invalidated redraws per view. Font registration, folder responses, typing and native rasterization are outside the loops.

| View | Mean time per redraw across the three runs |
| --- | ---: |
| Five family previews | 82.3–84.1 µs |
| Wheel and eight named samples | 97.5–99.7 µs |
| Two closed preset folders | 81.3–84.2 µs |
| Workspace form | 81.0–81.6 µs |
| Concealed identity | 82.2–83.0 µs |
| First review question | 85.9–86.4 µs |

The desktop executable grew from 2,075,232 to 2,136,672 bytes with setup. One release build and three paired launches per version on a private 1360 × 880 Xvfb display without a reader bus measured initial conversation RSS of 208.1–259.1 MiB before and 208.5–259.5 MiB after. In the two idle seconds following a two-second warmup, procfs recorded 0, 0, 0 ms of CPU time before and 0, 0, 0 ms after, at 10 ms resolution. These samples exclude active interaction.

**Measured on Linux, 2026-12-29** with the two-window example. The headless release probe performed 40 warmup draws followed by 1,000 invalidations per view, repeated three times on Blood 0.0.26. All 22 views recorded zero heap allocations in each timed loop. The table gives the range of the three mean times. It excludes the compositor, native polling and AT-SPI.

| View | Logical size | Time per redraw |
| --- | ---: | ---: |
| Six documents, Notes selected | 930 × 480 | 48.9–50.7 µs |
| All tabs list | 930 × 480 | 30.0–30.6 µs |
| Detached editor | 580 × 410 | 34.5–35.3 µs |

**Measured launch costs** on private 1360 × 880 Xvfb without a reader bus. Three launches of each Linux build used a two-second warmup followed by two seconds idle. The original desktop and the version with narrow thread navigation were each 2,136,672 bytes. The initial conversation used 208.2–259.5 MiB RSS before and 208.3–259.9 MiB after. Idle CPU time was 0–10 ms before and below one 10 ms accounting tick after. The separate document executable was 1,518,176 bytes. With one window open it used 180.1–231.2 MiB RSS and less than one tick in each sample. These measurements exclude two simultaneous native windows.

**Measured after adding quick open and updating tab and thread focus**, with the same headless release setup. All 23 views recorded zero heap allocations during each of three 1,000-redraw loops. The initial document view took 51.9–53.3 µs per redraw, All tabs took 30.9–32.6 µs and the companion took 35.4–36.2 µs. The new quick-open list took 69.6–70.4 µs at 930 × 480. Filtering a query and building its results happen outside this redraw measurement.

The Linux document executable grew from 1,518,176 to 1,600,096 bytes. The desktop example stayed at 2,136,672 bytes. Three paired launches of each build under the same private display conditions gave these RSS ranges. Each sample recorded less than one 10 ms CPU tick during the two idle seconds. The starting RSS varied across launches, so these samples do not establish a memory saving.

| Initial view | Before | After |
| --- | ---: | ---: |
| Conversation | 208.4–259.3 MiB | 208.2–208.6 MiB |
| Notes, one window | 180.0–231.1 MiB | 179.9–180.4 MiB |

**Measured after adding the document board** on the same headless release setup. Each of 26 views recorded zero allocations in three loops of 1,000 redraws after 40 warmups. At 930 × 480 the board took 27.3–28.7 µs per redraw, the tour 19.4–20.1 µs and the open fan 33.0–34.3 µs. The Linux document executable grew from 1,600,096 to 1,645,152 bytes. Three paired private Xvfb launches used 180.0–231.5 MiB RSS before and 180.3–180.5 MiB after for one editor window. All six samples used less than one 10 ms CPU tick in two idle seconds after two seconds of warmup.

**Measured after adding the inbox** with three more runs of 1,000 redraws after 40 warmups per view. The 28 views still allocated nothing during timed redraws. The inbox took 22.7–23.7 µs at 930 × 480 and 22.4–23.1 µs with actions open. The Linux document executable grew from 1,645,152 to 1,677,920 bytes. Three paired Xvfb launches of the editor used 180.0–231.2 MiB RSS before and 180.1–180.5 MiB after. All six samples used less than one 10 ms CPU tick during two idle seconds after two seconds of warmup.

The [private document driver](../scripts/native/panes.py) uses Python with Pillow, PyGObject, Xlib and XTest on a test-owned Xvfb display with a private accessibility bus. It checks document order and the tab-to-panel relationship in both directions, verifies draft text through AT-SPI, exercises Ctrl+S, and checks the scaled companion's pixel dimensions. The [toolbar driver](../scripts/native/theme/more.py) covers physical Ctrl+Shift+L in a separate gallery.

**Measured on Linux, 2026-12-29** with the same 40 warmup redraws and three runs of 1,000 redraws per view. The compact view took 5.4–5.5 µs and Sources took 18.8–19.7 µs. The script took 31.9–32.9 µs and the archive took 30.7–31.1 µs. All 30 views after Sources and all 32 after Script recorded zero heap allocations during those loops. The headless script probe uses the grid fallback without native shaping.

In three paired launches per change under private Xvfb, with a two-second warmup and two seconds idle on Notes, CPU was below one 10 ms tick in every sample. The executable grew from 1,677,920 to 1,706,592 bytes with compact mode and Sources, then to 1,817,184 with Script. Resident memory ranges in MiB were 180.3–231.4 → 180.1–180.5 and 180.1–231.3 → 180.2–180.5 respectively. The high first samples make a memory improvement inconclusive.

**Measured on Linux, 2026-12-29** after adding Project and Console and forwarding diff events directly. The same probe found zero Blood heap allocations in three runs of 1,000 warm redraws per view, up from 32 to 38 views. The first project build had allocated once per redraw. Project review took 59–61 µs, draft recovery 26–27 µs and path selection 32–34 µs. The terminal took 116–118 µs, filtered logs 20–22 µs and captions 8–9 µs. The document executable grew from 1,817,184 to 1,923,680 bytes. Three paired launches under the same Xvfb conditions showed resident memory of 180.2–231.4 MiB before and 180.1–180.4 MiB after with CPU below one 10 ms tick during each two-second idle sample. These numbers precede the separate Code Block and embedded preview changes.

**Measured on Linux, 2026-12-29** with the same warm-up and three runs of 1,000 redraws per view. All 39 views with Preview and all 40 with Alerts recorded zero Blood heap allocations. The empty preview slot took 9.5–10.1 µs per redraw and Alerts took 11.0–11.4 µs. The headless probe excludes rendering by VTE and message delivery on D-Bus.

In three paired Xvfb launches per change on Notes, the Linux executable grew from 1,923,680 to 1,935,968 bytes with the Code Block and preview changes, then to 1,944,160 with Alerts. Resident memory ranged from 180.2–231.7 to 180.4–180.6 MiB in the first comparison and from 180.5–231.3 to 180.6–180.9 MiB in the second. The initial launch varied. CPU stayed below one 10 ms tick in all two-second idle samples.

**Measured after adding the three canvas views** on Linux, 2026-12-29. The Documents executable grew from 2,230,880 to 2,292,320 bytes. Three headless runs of 1,000 forced redraws after 40 warmups recorded zero allocations per view across 52 views. In three paired private Xvfb launches on Notes, the median resident set was 180.8 MiB for both builds. Neither build recorded an idle process CPU tick in the two seconds after a two-second warmup. The native host test used a separate GTK selection owner. A 6 × 4 image replaced the current pixels. A 17 × 4 image and a text selection left the 6 × 4 pixels intact.

**Measured at the 540 × 400 minimum** on Linux with Blood 0.0.26, 2026-12-29. Across three headless runs of 1,000 forced redraws after 40 warmups per view, all 65 views recorded zero heap allocations during redraw. At minimum size, Insights took 36.5–37.4 µs per redraw, Control room 20.0–20.5 µs and the standalone segment chart 15.0–15.6 µs. The Documents executable grew from 2,292,320 to 2,296,416 bytes. In three paired private Xvfb launches on Notes, median RSS was 180.9 MiB before (180.7–231.9) and 180.8 MiB after (180.8–181.1). Neither build recorded an idle CPU tick during the two seconds after a two-second warmup.

**Measured after adding Studio appearance controls** on Linux with Blood 0.0.26, 2026-12-29. All 78 views recorded zero heap allocations in three runs of 1,000 forced redraws per view after 40 warmups. At 540 × 400, the designer took 18.1–19.2 µs per redraw in dark regular and 18.1–20.2 µs in light compact. Insights took 36.3–38.2 µs and 36.3–39.8 µs respectively. These samples change both theme and density together.

The Documents executable grew from 2,296,416 to 2,300,512 bytes. In three paired Xvfb launches on Notes, median RSS was 231.8 MiB before (180.8–232.1) and 231.9 MiB after (180.9–232.0). CPU time over two idle seconds after a two-second warmup was 0 ms in all baseline samples and 10, 0 and 0 ms in the new build, at 10 ms resolution. The third pair ran separately after an interrupted measurement. The sample is too small to infer a change in idle cost.

**Measured after the Studio visual audit** on Linux with Blood 0.0.26, 2026-12-29. The Documents executable grew by 8 KiB, from 2,300,512 to 2,308,704 bytes. In three paired launches on Notes under private Xvfb, median resident memory was 181.0 MiB before (180.7–232.2) and 180.9 MiB after (180.6–181.1). Both versions used less than one 10 ms CPU tick over two idle seconds after a two-second warmup. The spread in the original build makes a memory improvement inconclusive.

All 78 views recorded zero heap allocations across three runs per view of 1,000 forced redraws after 40 warmups. At 540 × 400 the channel grid took 17.6–20.3 µs per redraw in dark regular and 16.6–17.4 µs in light compact. Designer timings varied more than in the prior run, at 19.9–29.5 µs in dark regular and 18.2–26.8 µs in light compact. The runs were on a shared machine and do not establish the cause of that variation.

**Measured after the shared control and Studio polish pass** on Linux with Blood 0.0.26, 2026-12-29. Compared with the preceding Studio audit build, the Documents executable grew from 2,308,704 to 2,316,896 bytes (+8 KiB). In three paired launches on private 1360 × 880 Xvfb, median resident memory was 181.0 MiB before (180.7–231.8) and 180.9 MiB after (180.7–180.9). Both builds used less than one 10 ms tick of process CPU over two idle seconds after two seconds of warmup. The measurements do not establish a change in memory use.

All 78 views recorded zero Blood heap allocations in three runs of 1,000 headless redraws per view after 40 warmups. At 540 × 400 the channel grid took 17.5–18.8 µs per redraw in dark regular and 17.1–18.7 µs in light compact. The clip timeline took 34.7–46.6 µs and 31.9–38.4 µs respectively. The private window checks covered 30 narrow states in each of these two appearances and five wide tools (Channel grid, Control room, Control desk, Clip timeline and Overlay designer).

## Desktop checks with implementation evidence

**Measured on 2026-12-29** · 115 of 115 proposals have code or an example and a focused test in this checkout, up from 106. The last column names a unique test prefix or a screenshot taken by the native driver. Run `./scripts/check-desktop` to check those links. This count measures implementation evidence in Plasma. Each application still needs its own integration and acceptance tests.

| ID | Entry point | What the test exercises | Test prefix or native capture |
| --- | --- | --- | --- |
| FEED-01 | [`VirtualList.actions`](../plasma/interactive_rows.blood) | Tab, Space, focus return after scrolling | [`desktop children keep`](../examples/gallery/desktop_tests.blood) |
| FEED-02 | [`VirtualRows.measure`](../plasma/virtual_list.blood) | Delayed artwork, resize, prepend, eviction and fractional offset | [`delayed artwork above`](../examples/gallery/desktop_tests.blood) |
| FEED-03 | [`ReadingHold`](../plasma/interactive_rows.blood) | Overlapping pause reasons and unread updates | [`conversation holds`](../examples/gallery/desktop_tests.blood) |
| FEED-04 | [`TextView.selected`](../plasma/text_view_selection.blood) | Real clipboard in both directions across prose, table and code, plus reset on replacement | [`rich text drags`](../examples/gallery/text_view_tests.blood) |
| FEED-05 | [`TextView.append_markdown`](../plasma/text_view_parse.blood) | Resume offsets for 340 lines, split fences and combining marks, byte and block budgets | [`rich stream keeps a parsed prefix`](../examples/gallery/text_view_tests.blood) |
| FEED-06 | [`TextView.inline_hit`](../plasma/inline_media.blood) | Wrapped source hit, fallback copy and selection after resizing artwork | [`rich wrapped pictures`](../examples/gallery/text_view_tests.blood) |
| FEED-07 | [`MediaCursor.advance`](../plasma/animated_media.blood) | Two simulated panes, clipping, reduced motion and bounded frame deadlines | [`feed playback shares`](../examples/gallery/animated_media_tests.blood) |
| FEED-08 | [`HistorySearch`](../examples/gallery/desktop_history.blood) | Reveal a folded artwork result and restore the original viewport on Escape | [`feed find previews`](../examples/gallery/desktop_tests.blood) |
| FEED-09 | [`DocumentMap`](../plasma/document_map.blood) | Keyboard navigation across crowded markers, preview before jumping | [`document map groups`](../examples/gallery/desktop_tests.blood) |
| FEED-10 | [`ReviewDesk`](../examples/gallery/desktop_review.blood) | Reject an old approval after replacement and focus the surviving row | [`feed review rejects`](../examples/gallery/desktop_tests.blood) |
| FEED-11 | [`ReviewEvent`](../examples/gallery/desktop_review.blood) | Complete, reorder, collapse and reopen a keyed group | [`feed grouped events`](../examples/gallery/desktop_tests.blood) |
| FEED-12 | [`SavedSearch`](../examples/gallery/desktop_history.blood) | Restore a saved query by ID after paging and handle a deleted result | [`feed saved search`](../examples/gallery/desktop_tests.blood) |
| INPUT-01 | [`Textarea.replace_range`](../plasma/textarea.blood) | Reject stale revisions and broken grapheme edges | [`completion replaces`](../examples/gallery/textarea_tests.blood) |
| INPUT-02 | [`Textarea.completion`](../plasma/textarea.blood) | Recognize and replace tokens, skip preedit | [`completion replaces`](../examples/gallery/textarea_tests.blood) |
| INPUT-03 | [`TokenField`](../plasma/token_field.blood) | Paste duplicates with an invalid value, announce position, navigate and remove by ID | [`feed token field edits`](../examples/gallery/desktop_tests.blood) |
| INPUT-04 | [`DeskThread`](../examples/gallery/desktop_demo.blood) | Switching threads retains attachment and work state | [`desk queues, steers`](../examples/gallery/desktop_tests.blood) |
| INPUT-05 | [`DeskDemo`](../examples/gallery/desktop_demo.blood) | Queue, steer, stop and finish a turn | [`desk queues, steers`](../examples/gallery/desktop_tests.blood) |
| INPUT-06 | [`Queue.dispatch`](../plasma/queue.blood) | Revise and reorder by ID, then consume once | [`queue insertion`](../examples/gallery/desktop_tests.blood) |
| INPUT-07 | [`AttachmentBatch`](../plasma/attachment_batch.blood) | Distinguish duplicate files and ignore stale attempts after reorder or cancel | [`files duplicate names`](../examples/gallery/desktop_files_tests.blood) |
| INPUT-08 | [`MediaPicker`](../plasma/media_picker.blood) | Keep the active tile through delayed artwork and page changes | [`files picker retains keyed focus`](../examples/gallery/desktop_files_tests.blood) |
| INPUT-09 | [`ShortcutRecorder`](../plasma/keyboard.blood) | Reject a conflict, cancel, rebind and clear | [`shortcut capture keeps`](../examples/gallery/desktop_tests.blood) |
| INPUT-10 | [`HoldButton`](../plasma/hold_button.blood) | Cancel early, confirm once or use two keyboard activations | [`files hold confirmation`](../examples/gallery/desktop_files_tests.blood) |
| INPUT-11 | [`NumberScrub`](../plasma/scrub.blood) | Preview, cancel, fine tune and undo a gain gesture | [`files scrub previews gain`](../examples/gallery/desktop_files_tests.blood) |
| INPUT-12 | [`PropertyField`](../plasma/property_field.blood) | Separate mixed, empty and uniform values and validate selected edits together | [`files property inspector`](../examples/gallery/desktop_files_tests.blood) |
| INPUT-13 | [`FontPicker`](../plasma/font_picker.blood) | Keep family and focus through late registration, show fallback | [`appearance font picker keeps`](../examples/gallery/desktop_style_tests.blood) |
| INPUT-14 | [`ColorPicker.render_wheel`](../plasma/color_picker.blood) | Move between named swatches and adjust hue from gray | [`appearance named swatches`](../examples/gallery/desktop_style_tests.blood) |
| INPUT-15 | [`DeskDemo.attach`](../examples/gallery/desktop_files.blood) | Reject unsupported names and retry just one failed transfer | [`files validated transfers`](../examples/gallery/desktop_files_tests.blood) |
| INPUT-16 | [`PathPicker`](../plasma/path_picker.blood) | Load a folder, retry and distinguish identical labels by path | [`appearance path picker retries`](../examples/gallery/desktop_style_tests.blood) |
| INPUT-17 | [`DeskSetup`](../examples/gallery/desktop_setup.blood) | Focus the first invalid field and keep drafts through conditional steps | [`setup flow wizard focuses`](../examples/gallery/desktop_setup_tests.blood) |
| INPUT-18 | [`SetupIdentity`](../examples/gallery/desktop_setup.blood) | Hide the label, accessible name and hover hint after switching | [`setup flow identity masks`](../examples/gallery/desktop_setup_tests.blood) |
| INPUT-19 | [`WorkspaceRequest`](../examples/gallery/desktop_setup.blood) | Retain text on invalid answers and accept a request only once | [`setup flow request preserves`](../examples/gallery/desktop_setup_tests.blood) |
| PANE-01 | [`DockLayout.equalize`](../plasma/dock_layout.blood) | Restore nested splits and reset one divider | [`eight-panel recursive`](../examples/gallery/desktop_tests.blood) |
| PANE-02 | [`DockLayout.undock`](../plasma/dock_return.blood) | Restore tab position and reject stale tickets after scale changes | [`panes rejoin a middle tab`](../examples/gallery/panes_tests.blood) |
| PANE-03 | [`DocumentTabs`](../plasma/document_tabs.blood) | Reorder, pin and open a hidden document by keyboard | [`panes document tabs pin`](../examples/gallery/panes_tests.blood) |
| PANE-04 | [`DeskDemo.settle_threads`](../examples/gallery/desktop_demo.blood) | Keep draft focus when narrowing and reveal the selected row on return | [`panes narrow threads`](../examples/gallery/desktop_tests.blood) |
| PANE-05 | [`Bar.bind_tools`](../plasma/toolbar.blood) | Keep shortcut, order, focus and disabled state as tools enter and leave More | [`toolbar chords follow overflow`](../examples/gallery/toolbar_tests.blood) |
| PANE-06 | [`PaneWorkspace.advance_quick`](../examples/gallery/pane_quick.blood) | Filter files, reject a stale reply and return to the focused draft | [`panes quick open rejects stale`](../examples/gallery/panes_tests.blood) |
| PANE-07 | [`SpatialFocus`](../plasma/spatial.blood) | Follow physical directions and merge duplicate directional events | [`panes spatial movement`](../examples/gallery/panes_tests.blood) |
| PANE-08 | [`Tour`](../plasma/tour.blood) | Follow a resized card and skip missing and unavailable steps | [`panes tour skips`](../examples/gallery/panes_tests.blood) |
| PANE-09 | [`SwipeRow`](../plasma/swipe_row.blood) | Lock the first motion axis and share actions across drag, keys and menu | [`panes swipe locks`](../examples/gallery/pane_inbox_tests.blood) |
| PANE-10 | [`PaneInbox`](../examples/gallery/pane_inbox.blood) | Keep expired alerts and focus a surviving group after dismissal | [`panes inbox preserves`](../examples/gallery/pane_inbox_tests.blood) |
| PANE-11 | [`page_dots`](../plasma/page_dots.blood) | Read the current page and navigate from both writing directions | [`panes page dots expose`](../examples/gallery/panes_tests.blood) |
| PANE-12 | [`ActionFan`](../plasma/action_fan.blood) | Move through actions, dismiss and restore focus | [`panes floating actions`](../examples/gallery/panes_tests.blood) |
| PANE-13 | [`Masonry`](../plasma/spatial.blood) | Repack uneven heights in unchanged keyboard order | [`panes masonry preserves`](../examples/gallery/panes_tests.blood) |
| PANE-14 | [`Button.vector`](../plasma/button.blood) | Draw app strokes on a labelled button with theme contrast and focus | [`panes vector mark`](../examples/gallery/panes_tests.blood) |
| PANE-15 | [`PaneWorkspace.flyout`](../examples/gallery/pane_tray.blood) | Open on the active X11 display, preserve the draft and restore geometry | [`panes compact flyout`](../examples/gallery/panes_tests.blood) |
| PANE-16 | [`Connection.finish`](../plasma/connection.blood) | Keep the selected source on disconnect and announce one recovery | [`panes device identity`](../examples/gallery/pane_sources_tests.blood) |
| EDIT-01 | [`PagedEditor.jump`](../plasma/editor_page.blood) | Open a bounded read-only tail and retain original byte offsets | [`panes archive caps`](../examples/gallery/script_tests.blood) |
| EDIT-02 | [`Editor.prepare_line`](../plasma/editor_shape.blood) | Round-trip mixed text and tabs through host caret geometry | [`panes shaped code`](../examples/gallery/script_tests.blood) |
| EDIT-03 | [`EditRanges.replace`](../plasma/editor_ranges.blood) | Preview multiple carets and apply a column in one step | [`panes multiple carets`](../examples/gallery/script_tests.blood) |
| EDIT-04 | [`Editor.folded`](../plasma/editor_model.blood) | Reveal nested matches and keep folds when lines shift | [`panes nested folds`](../examples/gallery/script_tests.blood) |
| EDIT-05 | [`Findings.resolve`](../plasma/editor_diagnostics.blood) | Reject stale responses and navigate parameter hints | [`panes diagnostic navigation`](../examples/gallery/script_tests.blood) |
| EDIT-06 | [`PaneProject.update`](../examples/gallery/pane_project.blood) | Exclude a file, skip stale results and apply the others | [`panes find previews`](../examples/gallery/project_tests.blood) |
| EDIT-07 | [`DiffReview.result`](../plasma/diff_review.blood) | Keep hunk comments and choices and reject stale revisions | [`panes merge preserves`](../examples/gallery/project_tests.blood) |
| EDIT-08 | [`TerminalGrid.render`](../plasma/terminal_grid.blood) | Clip wide cells at resize, copy a selection and keep preedit separate | [`panes terminal covers`](../examples/gallery/console_tests.blood) |
| EDIT-09 | [`PaneConsole.append`](../examples/gallery/pane_console.blood) | Pause, filter by severity and text, report evicted lines and copy | [`panes searchable output`](../examples/gallery/console_tests.blood) |
| EDIT-10 | [`PanePreview.refresh`](../examples/gallery/pane_preview.blood) | Resize an external VTE, transfer focus both ways and hide it for a dialog | [`panes preview hands`](../examples/gallery/console_tests.blood) |
| EDIT-11 | [`Editor.checkout`](../plasma/editor_model.blood) | Return to a named edit and branch the history | [`panes history labels`](../examples/gallery/script_tests.blood) |
| EDIT-12 | [`PaneProject.update`](../examples/gallery/pane_project.blood) | Preserve a draft across conflicts and compare again before saving | [`panes recover blocks`](../examples/gallery/project_tests.blood) |
| DATA-01 | [`CellEdit`](../plasma/grid_edits.blood) | Validate and commit by stable ID after reordering | [`level editor shows`](../examples/gallery/desktop_tests.blood) |
| DATA-02 | [`routing_matrix`](../plasma/routing.blood) | Switch state, disconnected route and neighboring focus | [`route switch toggles`](../examples/gallery/desktop_tests.blood) |
| DATA-03 | [`TreeGrid.handle`](../plasma/tree_grid.blood) | Expand and edit children, expose levels and restore focus to the parent | [`panes tracks DATA-03`](../examples/gallery/tracks_tests.blood) |
| DATA-04 | [`DataGrid.preview`](../plasma/grid_edits.blood) | Rectangular validation and hidden columns | [`rectangular preview`](../examples/gallery/desktop_tests.blood) |
| DATA-05 | [`TreeGrid.restore`](../plasma/tree_grid.blood) | Filter by name and bus, restore width and sort against a changed schema | [`panes tracks DATA-05`](../examples/gallery/tracks_tests.blood) |
| DATA-06 | [`TreeGrid.toggle`](../plasma/tree_grid.blood) | Keep the expanded detail attached to its row across sorting | [`panes tracks DATA-06`](../examples/gallery/tracks_tests.blood) |
| DATA-07 | [`TreeGrid.apply`](../plasma/tree_grid.blood) | Stage, validate and conditionally roll back multiple cells | [`panes tracks DATA-07`](../examples/gallery/tracks_tests.blood) |
| DATA-08 | [`BindingCapture.receive`](../plasma/rules.blood) | Cancel after a device collision and retain the original mapping | [`panes rules DATA-08`](../examples/gallery/tool_rules_tests.blood) |
| DATA-09 | [`PaneSchedule.update`](../examples/gallery/pane_schedule.blood) | Preserve civil dates and surface ambiguous and unavailable times | [`panes schedule DATA-09`](../examples/gallery/tool_schedule_tests.blood) |
| DATA-10 | [`Recurrence.after`](../plasma/recurrence.blood) | Edit weekdays and skip closed dates without discarding the draft | [`panes schedule DATA-10`](../examples/gallery/tool_schedule_tests.blood) |
| DATA-11 | [`RuleSet.move_by`](../plasma/rules.blood) | Move a rule with Alt+Down while preserving validation by ID | [`panes rules DATA-11`](../examples/gallery/tool_rules_tests.blood) |
| DATA-12 | [`count_summary`](../plasma/insights.blood) | Distinguish zero from missing readings and label the interval | [`panes insights DATA-12`](../examples/gallery/tool_insights_tests.blood) |
| DATA-13 | [`TimeBrush.select`](../plasma/insights.blood) | Adjust both ends and keep the domain after new readings arrive | [`panes insights DATA-13`](../examples/gallery/tool_insights_tests.blood) |
| DATA-14 | [`TimeBrush.nearest`](../plasma/insights.blood) | Share a cursor and report the nearest sample for each series | [`panes insights DATA-14`](../examples/gallery/tool_insights_tests.blood) |
| DATA-15 | [`HeatCell.prepare`](../plasma/insights.blood) | Navigate missing, zero and threshold cells by keyboard | [`panes insights DATA-15`](../examples/gallery/tool_insights_tests.blood) |
| DATA-16 | [`EventTimeline.previous`](../plasma/events.blood) | Insert late events, keep groups open and jump to earlier failures | [`panes events DATA-16`](../examples/gallery/events_tests.blood) |
| DATA-17 | [`milestone_threshold`](../plasma/events.blood) | Reject duplicate thresholds and preserve earned rewards | [`panes events DATA-17`](../examples/gallery/events_tests.blood) |
| DATA-18 | [`ReadingAnchor.step`](../plasma/events.blood) | Keep the top line while a preceding section expands | [`panes events DATA-18`](../examples/gallery/events_tests.blood) |
| MEDIA-01 | [`ArtCamera.zoom`](../plasma/artwork.blood) | Zoom at a pointer and preserve world center on resize | [`panes artwork MEDIA-01`](../examples/gallery/artwork_tests.blood) |
| MEDIA-02 | [`picture`](../linux/desktop/picture.blood) | Keep pixels during clipboard exchange and verify PNG reception in Xvfb | [`panes artwork MEDIA-02`](../examples/gallery/artwork_tests.blood) |
| MEDIA-03 | [`TransformBox.hit`](../plasma/transform_box.blood) | Snap and frame a world object while keeping screen-sized handles | [`panes design MEDIA-03`](../examples/gallery/design_tests.blood) |
| MEDIA-04 | [`TransformBox.adjust`](../plasma/transform_box.blood) | Crop each edge with aspect lock, rotate and cancel | [`panes design MEDIA-04`](../examples/gallery/design_tests.blood) |
| MEDIA-05 | [`LayerStack.nest`](../examples/gallery/pane_patch.blood) | Block cycles and honor inherited locks during reordering | [`panes patch MEDIA-05`](../examples/gallery/patch_tests.blood) |
| MEDIA-06 | [`PatchBay.commit`](../plasma/patch.blood) | Reject incompatible or vanished destinations and undo a connection | [`panes patch MEDIA-06`](../examples/gallery/patch_tests.blood) |
| MEDIA-07 | [`ClipSpan.trim`](../plasma/transport.blood) | Snap independent trims, scrub and move markers without seeking on zoom | [`panes transport MEDIA-07`](../examples/gallery/transport_tests.blood) |
| MEDIA-08 | [`Waveform`](../plasma/studio.blood) | Channel and zoom transitions in a private window | [`zoomed`](../scripts/native/desktop.py) |
| MEDIA-09 | [`knob`](../plasma/studio.blood) | Fine and coarse steps, reset and value text | [`rotary gain`](../examples/gallery/desktop_tests.blood) |
| MEDIA-10 | [`MixerStrip.draw`](../plasma/broadcast.blood) | Retire an active fader after external gain and hold valid stereo peaks | [`panes broadcast MEDIA-10`](../examples/gallery/broadcast_tests.blood) |
| MEDIA-11 | [`Scope`](../plasma/studio.blood) | Bounded batches, pause, hide and sample order | [`scope retains`](../examples/gallery/desktop_tests.blood) |
| MEDIA-12 | [`ProgramSwitch.reply`](../plasma/broadcast.blood) | Avoid promoting an obsolete preview | [`panes broadcast MEDIA-12`](../examples/gallery/broadcast_tests.blood) |
| MEDIA-13 | [`PaneDesign.output`](../examples/gallery/pane_design.blood) | Restore a label in output units when changing aspect ratio | [`panes design MEDIA-13`](../examples/gallery/design_tests.blood) |
| MEDIA-14 | [`ArtCamera.compare`](../plasma/artwork.blood) | Keep the divider percentage while after content is missing | [`panes artwork MEDIA-14`](../examples/gallery/artwork_tests.blood) |
| MEDIA-15 | [`ProgramClock.advance`](../plasma/broadcast.blood) | Accumulate app time without counting paused intervals | [`panes broadcast MEDIA-15`](../examples/gallery/broadcast_tests.blood) |
| MEDIA-16 | [`PaneBroadcast.update`](../examples/gallery/pane_broadcast.blood) | Keep the same authored cue through resizing, play and pause | [`panes broadcast MEDIA-16`](../examples/gallery/broadcast_tests.blood) |
| MEDIA-17 | [`PaneBroadcast.update`](../examples/gallery/pane_broadcast.blood) | Explore unequal static sectors without changing the chosen result | [`panes broadcast MEDIA-17`](../examples/gallery/broadcast_tests.blood) |
| MEDIA-18 | [`Transport.settle`](../plasma/transport.blood) | Reject speculative seeks and invalidate old source replies | [`panes transport MEDIA-18`](../examples/gallery/transport_tests.blood) |
| ACCESS-01 | [`VirtualList.recover_action`](../plasma/interactive_rows.blood) | Removal, safe focus recovery, AT-SPI focus and spoken position in Orca | [`remove a focused message`](../examples/gallery/desktop_tests.blood) |
| ACCESS-02 | [`AnnouncementBatch`](../plasma/announcement_batch.blood) | Deliver the error first and suppress duplicate refresh messages | [`panes announcement burst`](../examples/gallery/pane_inbox_tests.blood) |
| ACCESS-03 | [`PaneWorkspace.shortcut`](../examples/gallery/pane_alerts.blood) | Route F8 by pane, input focus, composition and modal state | [`panes contextual accelerator`](../examples/gallery/alerts_tests.blood) |
| ACCESS-04 | [`PaneConsole.caption`](../examples/gallery/pane_console.blood) | Replace interim captions by ID and announce only the final text | [`panes caption ids`](../examples/gallery/console_tests.blood) |
| ACCESS-05 | [`PaneWorkspace.alert`](../examples/gallery/pane_alerts.blood) | Verify public summaries and sound suppression on the private bus | [`panes quiet private`](../examples/gallery/alerts_tests.blood) |
| ACCESS-06 | [`PaneWorkspace.alert`](../examples/gallery/pane_alerts.blood) | Select a live document and ignore stale IDs and closed targets | [`panes system alert`](../examples/gallery/alerts_tests.blood) |
| ACCESS-07 | [`Connection.press`](../plasma/connection.blood) | Share the mute command and reject held and stale presses | [`panes device pad`](../examples/gallery/pane_sources_tests.blood) |
| ACCESS-08 | [`WorkItem.finish`](../plasma/operations.blood) | Announce just the recovered item and retain its keyboard target | [`panes operations ACCESS-08`](../examples/gallery/operations_tests.blood) |
| APP-01 | [`PaneSettings.update`](../examples/gallery/pane_settings.blood) | Search by keyword or dependency and restore the result in context | [`panes settings APP-01`](../examples/gallery/operations_tests.blood) |
| APP-02 | [`PaneSources.update`](../examples/gallery/pane_sources.blood) | Ignore completion from a previous account | [`panes source account`](../examples/gallery/pane_sources_tests.blood) |
| APP-03 | [`PaneSources.key_at`](../examples/gallery/pane_sources.blood) | Distinguish favorites, recent and unavailable entries while filtering | [`panes source favorites`](../examples/gallery/pane_sources_tests.blood) |
| APP-04 | [`PaneInbox.can_queue`](../examples/gallery/pane_inbox.blood) | Recheck the destination limit and keep pending replies separate | [`panes inbox destinations`](../examples/gallery/pane_inbox_tests.blood) |
| APP-05 | [`UpdateFlow.report`](../plasma/operations.blood) | Cancel and restart a versioned transfer and ignore outdated progress | [`panes operations APP-05`](../examples/gallery/operations_tests.blood) |
| APP-06 | [`PaneOperations.update`](../examples/gallery/pane_operations.blood) | Reject actions belonging to a disconnected participant session | [`panes operations APP-06`](../examples/gallery/operations_tests.blood) |
| APP-07 | [`PaneDesign.update`](../examples/gallery/pane_design.blood) | Restore selection on cancel and undo the entire committed label | [`panes design APP-07`](../examples/gallery/design_tests.blood) |
| APP-08 | [`ParameterBank.restore`](../plasma/rules.blood) | Show overrides and restore the group to the active preset | [`panes rules APP-08`](../examples/gallery/tool_rules_tests.blood) |
| APP-09 | [`LaunchGate.tick`](../plasma/operations.blood) | Honor prerequisites and wait for cleanup after cancel | [`panes operations APP-09`](../examples/gallery/operations_tests.blood) |
| APP-10 | [`ChangeBrowser.refresh`](../examples/gallery/pane_changes.blood) | Keep the inspected path after refresh and exclude arrivals | [`panes path refresh`](../examples/gallery/project_tests.blood) |
| APP-11 | [`PaneSettings.preview`](../examples/gallery/pane_settings.blood) | Preview a local palette and check contrast on cancellation | [`panes settings APP-11`](../examples/gallery/operations_tests.blood) |
| APP-12 | [`PaneTransport.update`](../examples/gallery/pane_transport.blood) | Retain playback across library order and artwork updates | [`panes transport APP-12`](../examples/gallery/transport_tests.blood) |
