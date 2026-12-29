# What Plasma covers

**Measured on 2026-12-29** · The [framework audit](PARITY.md) covers 153 capabilities across 36 milestones. All passed on Linux with Blood 0.0.26 and the staged gallery host. The [progress tracker](PROGRESS.md) records the checks and remaining consumer work. This result does not establish Windows or macOS support.

## Choose the right package

- Start with [`plasma`](getting-started.md) for controls, layout, focus and keyboard behavior. Keep the resolved commit in `package.lock`. Older revisions can report the same package version.
- For native window operations and external drops, use [`plasma.desktop`](platform.md#git-consumers) with a [compatible Linux host](desktop-integration.md). Check service availability at runtime.
- The gallery stages [mixed-direction text layout](text.md#shared-linux-layout) in a temporary SDK copy. A core dependency alone leaves the stock renderer in place.
- Use the [Linux accessibility bridge](semantics.md) for AT-SPI delivery. [Speech](speech.md) is a separate controller for app-provided dictation and readback.

## Usable now

Find common APIs below. The [full catalog](PARITY.md#ordered-roadmap) links the evidence for each capability.

| Need | Plasma API |
| --- | --- |
| [Feedback and loading](loading.md) | `InlineAlert`, `progress`, `spinner`, `skeleton`, `shimmer` |
| [Layout and panels](content.md) | `separator`, `aspect_ratio`, `card`, `group_box`, `description_list` |
| [Selectable rows and recovery](content.md) | `Item`, `Empty` |
| [Status and count badges, tags, keyboard hints](labels.md) | `badge`, `count_badge`, `tag`, `removable_tag`, `kbd` |
| [Typography and links](labels.md) | `typography`, `link` |
| [Icons and reader text](media.md) | `Glyph`, `Icon`, `visually_hidden` |
| [Images and avatars](media.md) | `Image`, `ImageCache`, `Avatar`, `avatar_group` |
| [Buttons and groups](actions.md) | `button`, `button_with`, `Button`, `actions`, `button_group`, `toggle_group` |
| [Switches and settings rows](switch.md) | `Switch`, `setting`, `setting_row`, `switch_row` |
| [Checkboxes, including mixed](checkbox.md) | `checkbox`, `checkbox_with`, `check_summary`, `check_all` |
| [Exclusive choices](radio.md) | `radio`, `radio_group`, `radio_handle` |
| [Page tabs](api.md#tabs) | `tabs`, `tabs_with`, `tab_panel` |
| [Localized numeric draft and bounded steps](number.md#exact-decimal-drafts) | `NumberInput`, `NumberSpec` |
| [Validation and submission](number.md#validation-and-submission) | `Form`, `FormErrors`, `Submission` |
| [Labeled text input with help or error](inputs.md#field-and-label) | `Field`, `label`, `LabelGesture` |
| [Single-line input with optional adornments](inputs.md#input-and-group) | `input`, `input_with_clear`, `InputGroup` |
| [Resizable multiline text](inputs.md#textarea) | `Textarea`, `TextareaRows`, `textarea` |
| [Copy button with success and refusal](copy-button.md) | `CopyButton` |
| [Sections](accordion.md) | `Collapsible`, `accordion` |
| [Paths](breadcrumb.md), [pages](pagination.md) and [steps](stepper.md) | `breadcrumb`, `pagination`, `stepper` |
| [Scores](rating.md) and [colors](color-picker.md) | `rating`, `ColorPicker` |
| [Scrolling](scroll-area.md) | `ScrollArea`, `Scrollbar`, `ScrollFade` |
| [Toolbars and menu bars](toolbar.md) | `toolbar`, `menubar`, `Bar` |
| [Navigation](navigation-menu.md), [page stacks](nav-stack.md) and [sidebars](sidebar.md) | `NavigationMenu`, `NavStack`, `Sidebar` |
| [Split panes](resizable.md) and [status bars](status-bar.md) | `resizable`, `status_bar` |
| [Trees](tree.md) and [long lists](virtual-list.md) | `Tree`, `file_tree`, `VirtualList`, `List` |
| [Code](code-block.md) and [changes](diff.md) | `CodeBlock`, `Diff` |
| [Conversations](messages.md) and [files](attachment.md) | `Message`, `Bubble`, `Marker`, `MessageScroller`, `Attachment` |
| [Tasks, tools and queues](agent-steps.md) | `Task`, `Plan`, `ToolCall`, `Queue`, `Reasoning`, `chain_of_thought` |
| [Run output](results.md) | `StackTrace`, `TestResults`, `Terminal`, `Subagent`, `Trace` |
| [Prompts and sources](prompt.md) | `PromptInput`, `suggestions`, `ContextUsage`, `ModelSelector`, `sources`, `InlineCitation`, `Checkpoint` |
| [Conversations](chat.md) | `Chat`, `ChatMessage` |
| [Settings pages](settings-page.md) and [question forms](questionnaire.md) | `SettingsPage`, `Questionnaire` |
| [Slides](carousel.md) and [dashboards](grid-layout.md) | `Carousel`, `GridLayout` |
| [Menu buttons](api.md#menu) | `Menu.trigger`, `Menu.split` |
| [Intervals](range-slider.md) | `range_slider` |
| [Select](components/select.md) and [combobox](components/combobox.md) | `SelectMenu`, `Combobox` |
| [Dates](date-picker.md) and [times](time-field.md) | `DateRange`, `TimeEntry` |
| [Notifications](api.md#notifications) | `ToastQueue`, `Toast` |
| [Confirmation and Retry](api.md#alert-dialog) | `AlertDialog`, `AlertState` |
| [Hover surfaces and side panels](surfaces.md) | `Tooltip`, `HoverCard`, `Sheet`, `Drawer` |
| [Charts](components/chart.md) and [plot helpers](components/plot.md) | `Chart`, `PlotLinear`, `PlotBand`, `PlotMark` |
| [Dock](components/dock.md), [editor](components/editor.md) and [text view](components/text-view.md) | `DockLayout`, `Editor`, `TextView` |
| [Command palette](api.md#command-palette) and [command pages](components/command-pages.md) | `CommandPalette`, `CommandPages` |
| [Data Grid](components/data-grid.md) | `DataGrid` |
| [Title bar](components/title-bar.md) | `TitleBar` |
| [Moving items between lists](components/item-transfer.md) | `ItemTransfer` |
| Focus trap, scopes and return | `focus_trap`, `FocusTrap`, `FocusScopes` |
| Arrow-key groups and shortcuts | `KeyGroup`, `RovingFocus`, `shortcuts` |
| [Sliders and meters](slider.md) | `slider`, `SliderSpec`, `level` |
| [Calendar](api.md#calendar) and [date picker](date-picker.md) | `Calendar`, `date_picker` |
| [One-time codes](otp.md) and [passwords](password.md) | `InputOtp`, `PasswordField` |
| [Speech](speech.md) | `Speech` |
| [Segmented choices](api.md) | `choice`, `segments` |
| [Inline pickers](api.md#searchable-device-lists) | `select`, `search_select`, `picker` |
| [Inline notices and activity](api.md) | `notice`, `activity` |

## Application responsibilities

The application owns data, device access, audio, network requests and effects. See the [consumer migration map](consumer.md#component-migration-map) for examples of what stays in an app.

## Comparing Plasma with Blood’s `ui.kit`

- Record the Plasma commit from `package.lock` with your results, so someone else can reproduce them.
- Compare controls that exist on both sides: button, switch, checkbox, segments, field, select and dialog or focus trap. The [starter app](getting-started.md#create-the-app) already puts three of them side by side.
- Count Plasma's focus management and arrow-key navigation separately. They are shared behavior rather than visual controls.
- Use the same Blood renderer, staging options and installed fonts for both sides.

## Check an application before migration

Test one representative screen with realistic data before replacing a working control. The following are integration checks outside the original framework inventory.

| Need | What to verify |
| --- | --- |
| Long interactive feeds | [Chat](chat.md#long-conversations) initially follows 128 messages. Backscroll mounts more. [Virtual lists](virtual-list.md#limits) support variable heights but require noninteractive rows. Check focus, stable scroll position and bounded memory as rows expand, arrive and disappear. |
| Rich text and images | [Text View](components/text-view.md) renders image descriptions. Test actual inline media, source selection across rows, link activation and screen-reader order separately. |
| Drafts during streaming | [Prompt Input](prompt.md) suppresses submission while running. Check queued sends, IME, mention insertion and per-tab draft restoration before adopting it. |
| Editors and terminals | [Editor](components/editor.md) caps source at 524,288 bytes. [Terminal](results.md#limits) displays log output. Interactive terminal input, cell painting and scrollback require additional integration. |
| Multiple windows | [Dock](components/dock.md#limits) arranges panels within one window. Test native focus, drag handoff, closing and restoring detached panels independently. |
| Live control panels | [Data Grid](components/data-grid.md) stores text cells. Check interactive routing matrices separately. [Number Input](number.md) supports typed drafts and steps. Test drag scrubbing, mixed values and undo as one transaction if required. |
