<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/lockup-dark.svg">
  <img src="docs/brand/lockup-light.svg" alt="Plasma UI for Blood" width="340">
</picture>

**Plasma UI for Blood** is a GPUI-style framework for building native desktop apps in [Blood](https://github.com/anomalyco/blood).

Open a native window without a web view. Typed messages keep your app in control, with focus and keyboard navigation built in.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="docs/screenshots/density/after-appearance-light.png">
  <img src="docs/screenshots/density/after-appearance-dark.png" alt="The Plasma UI for Blood gallery showing theme, accent and density controls" width="760">
</picture>

## Your first window

Use the [starter files](docs/getting-started.md#create-the-app) and save this as `demo/demo.blood`.

```blood
namespace demo

@derive(Copy, Eq) pub enum Msg { Flip }
@derive(Copy) pub struct State { enabled: bool = false }

fn draw(s: State, mut v: ui.View<Msg>) {
    let p = plasma.Palette {}
    let root = v.style(ui.Style { bg: .Some(plasma.ink(p.background)), pad: ui.Insets.all(20.0) })
    v.col("root", ui.Box { h: .Fill, style: root }) { mut v =>
        plasma.setting(mut v, "save", "Auto save", s.enabled, p, .Flip)
    }
}
fn on(mut s: State, move msg: Msg, move cmds: ui.Cmds<Msg>) -> ui.Cmds<Msg> {
    match msg { .Flip => s.enabled = !s.enabled }
    move cmds
}
pub fn main() -> u8 {
    provide { ui.WindowHost } { ui.run("Preferences", 320.0, 120.0, State {}, draw, on) }
}
```

<img src="docs/screenshots/first-window/preferences.png" width="320" alt="Auto save switch in the Preferences window">

**Try it**<br>
The switch starts off. The picture shows it on. Try Tab and Space, or click Auto save. The switch sends `.Flip`. Your app changes one Boolean and redraws.

[Build and run](docs/getting-started.md#create-the-app)

## Explore the gallery

Run `./run.sh --desktop` on Linux for the [desktop example](docs/desktop-example.md). It uses synthetic data and includes the AT-SPI bridge.

- **Threads** opens the project list at narrow widths. Run `./run.sh --panes` to try [detachable document tabs](docs/desktop-example.md#detached-documents) in two Linux windows. Notes last for the session.
  - **Ctrl+P** opens [file and command search](docs/desktop-example.md#quick-open). **Ctrl+J** toggles the [compact window](docs/desktop-example.md#compact-window).
  - **Ctrl+B** opens the [document board](docs/desktop-example.md#document-board). Choose **+** for the [notification inbox](docs/desktop-example.md#notification-inbox) and [source recovery](docs/desktop-example.md#source-connections).
  - **Ctrl+G** opens [Studio tools](docs/desktop-example.md#studio-tools) for channel editing, scheduling, charts, rules and session review. Choose **Theme** for the Documents window or **Density** for the tools. Both controls work at the [540 × 400 minimum](docs/screenshots/desktop-example/tools-small-heatmap.png). Try the [control desk and clip timeline](docs/desktop-example.md#playback-and-session-tools) or the [artwork and overlay editors](docs/desktop-example.md#artwork-and-routing).
  - **Ctrl+E** opens the [script editor](docs/desktop-example.md#script-editor). Choose **Project** to [review changes](docs/desktop-example.md#project-review) or **Console** for the [terminal, logs and captions](docs/desktop-example.md#console). The [embedded preview](docs/desktop-example.md#external-preview) requires X11 and a cooperative guest.
  - **Console → Alerts** demonstrates [private notifications and contextual shortcuts](docs/desktop-example.md#desktop-alerts). **Send alert** asks your Linux desktop to display a notification.
- **Conversation** queues drafts, [browses local artwork and retries individual attachments](docs/desktop-example.md#attachments-and-media). Search [10,000 messages](docs/desktop-example.md#interactive-history) and see how keyboard focus recovers after a deletion.
- **Appearance** previews [font families, a color wheel and nested presets](docs/desktop-example.md#appearance). Click **Lilac** in the rail to [cycle through Plasma’s five accents](docs/desktop-example.md#color-and-layout).
- **Workspace setup** demonstrates [conditional steps, concealed accounts and permission review](docs/desktop-example.md#workspace-setup). The separate [design review](docs/desktop-example.md#design-review) and [Scratchpad](docs/desktop-example.md#labels) pages demonstrate decisions and multi-value entry.
- **Studio** includes a routing matrix, [draggable gain, multi-channel editing and a signal monitor](docs/desktop-example.md#studio).

In the main gallery, [Toolbar](docs/toolbar.md#shortcuts-and-overflow) keeps Ctrl+Shift+L bound to Loop when it moves into More. [Text View](docs/components/text-view.md) supports selection across formatted text, tables and code.

<table>
<tr>
<td width="50%"><a href="docs/slider.md"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/first-window/gain-dark.png">
  <img src="docs/screenshots/first-window/gain-light.png" alt="Voice, Music and Game gain" width="400">
</picture><br><strong>Sliders</strong></a></td>
<td width="50%"><a href="docs/dialog.md"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/first-window/shortcuts-dark.png">
  <img src="docs/screenshots/first-window/shortcuts-light.png" alt="Keyboard shortcuts dialog" width="400">
</picture><br><strong>Dialog</strong></a></td>
</tr>
<tr>
<td width="50%"><a href="docs/popover.md"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/first-window/columns-dark.png">
  <img src="docs/screenshots/first-window/columns-light.png" alt="Choose visible columns" width="400">
</picture><br><strong>Popover</strong></a></td>
<td width="50%"><a href="docs/semantics.md#scene-contracts"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/first-window/checks-dark.png">
  <img src="docs/screenshots/first-window/checks-light.png" alt="Mixed, selected and disabled boxes" width="400">
</picture><br><strong>Checkbox</strong></a></td>
</tr>
</table>

## Framework coverage

**Measured on Linux with Blood 0.0.28 on 2026-12-30** · [153 of 153 capabilities](docs/PARITY.md) · [36 of 36 milestones](docs/PROGRESS.md)

The audit includes the gallery’s [staged Linux host](docs/desktop-integration.md) and optional [screen-reader bridge](docs/semantics.md). Windows, macOS and physical hardware remain unverified for this release.

| Group | Controls and examples |
| --- | --- |
| [Navigation](docs/keyboard.md) | Keyboard navigation, Focus management, Focus Trap, Breadcrumb, Pagination, Stepper, Accordion, Collapsible, Scroll Area, Toolbar, Menubar, Navigation Menu, Nav Stack, Sidebar, Resizable, Status Bar, [Tabs](docs/api.md#tabs), Menu, Dropdown Menu, Dropdown Button, [Command](docs/components/command-pages.md), [Dock](docs/components/dock.md), [Context Menu](docs/api.md#menu), [Title Bar](docs/components/title-bar.md), [Drag and drop](docs/components/item-transfer.md) |
| [Forms](docs/semantics.md) | Button, Toggle, Switch, Checkbox, Radio, Input, Textarea, Number Input, Input OTP, Password Toggle Field, Copy button, Rating, Color Picker, [Settings](docs/settings-page.md), [Questionnaire](docs/questionnaire.md), [Select](docs/components/select.md), [Combobox](docs/components/combobox.md), [Date Picker](docs/date-picker.md), [Time Field](docs/time-field.md), [Slider](docs/slider.md), [Calendar](docs/api.md#calendar) |
| [Overlays](docs/stack.md) | Popup, Popover, Dialog, Alert Dialog, Tooltip, Hover Card, Sheet, Drawer, Toast |
| [Content](docs/api.md) | Card, Badge, Tag, Avatar, Image, Progress, Skeleton, Typography, Text Selection, History, Tree, File Tree, List, Virtual List, Code Block, Diff, Message, Bubble, Marker, Message Scroller, Attachment, [Carousel](docs/carousel.md), [Grid Layout](docs/grid-layout.md), [Chart](docs/components/chart.md), [Plot](docs/components/plot.md), [Editor](docs/components/editor.md), [Text View](docs/components/text-view.md), Table, [Data Table](docs/components/data-grid.md) |
| [Agent work](docs/agent-steps.md) | Task, Plan, Tool, Confirmation, Queue, Reasoning, Chain of Thought, Stack Trace, Test Results, Terminal, Subagent, Trace, Prompt Input, Suggestion, Context, Model Selector, Sources, Inline Citation, Checkpoint, [Chat](docs/chat.md) |
| [Desktop](docs/platform.md) | Window lifecycle, scale changes, menu export, [external file drops](docs/components/item-transfer.md#external-files) and [mixed-direction text](docs/text.md#shared-linux-layout) |
| [Speech](docs/speech.md) | Dictation and readback controls with an offline demo. The app supplies recognition and audio. |

[Component guide](docs/coverage.md) · [Desktop interactions](docs/desktop-backlog.md) · [115 desktop checks with local evidence](docs/desktop-example.md#desktop-checks-with-implementation-evidence) · [Gallery in light](docs/screenshots/density/after-appearance-light.png) · [Gallery in dark](docs/screenshots/density/after-appearance-dark.png)

## Accessibility

- [Navigate by keyboard](docs/keyboard.md) and skip disabled items.
- [Restore focus](docs/management.md) when a dialog closes or its opener disappears.
- [Announce changes](docs/api.md#live-announcements) after the app commits them.
- [Try the Linux screen-reader bridge](docs/semantics.md) with `./run.sh --accessible`.

<a name="use-plasma-in-a-blood-package"></a>

## Install

`main` targets Blood 0.0.29. Plasma UI for Blood 0.4.0 needs Blood 0.0.28. For the [tested release](CHANGELOG.md#040--2026-12-31), use `tag: "v0.4.0"` in place of `branch: "main"`. To follow development on `main`, add these dependencies to `package.blood`.

```blood
Dep { name: "plasma", source: .Git {
    url: "https://github.com/zomlit/plasma-ui.git",
    branch: "main", path: "plasma"
}, allow_ffi: true }
Dep { name: "ui", source: .Blood, allow_ffi: true, allow_callbacks: ["blood_ui_live_relayout_cb"] }
```

Run `blood pkg lock` and `blood check`. See [Linux setup](docs/getting-started.md#prepare-linux) or the [Windows starter](docs/getting-started.md#prepare-windows). For native window operations, add the optional [desktop package and permissions](docs/platform.md#git-consumers).

<a name="build-and-run-the-example"></a><a name="linux-prerequisites"></a><a name="verify"></a><a name="project-status"></a><a name="explore-the-controls"></a>

[Gallery and launcher](docs/gallery.md#build-and-run-the-example) · [Linux prerequisites](docs/gallery.md#linux-prerequisites) · [Verify](docs/gallery.md#verify) · [Project status](docs/gallery.md#project-status) · [API](docs/api.md) · [Screenshots](docs/screenshots/README.md)

## Contributors

Thank you to everyone whose work is in Plasma UI for Blood.

| Contributor | Work |
| --- | --- |
| [@joenilan](https://github.com/joenilan) | Original creator. Library, gallery and Linux support |
| [@thomaslittle](https://github.com/thomaslittle) | Menus, tables, calendars, the command palette, guides and tests ([pull requests](https://github.com/zomlit/plasma-ui/pulls?q=is%3Apr+is%3Amerged+author%3Athomaslittle)) |
| [@Traves-Theberge](https://github.com/Traves-Theberge) | Blood 0.0.26 support ([#43](https://github.com/zomlit/plasma-ui/pull/43)) |

To join them, start with the [contributor guide](CONTRIBUTING.md).

## License

Plasma UI for Blood is available under the [MIT License](LICENSE). Blood, wgpu-native and other dependencies have their own licenses.
