# Plasma UI for Blood 0.2.0 · Blood package candidate

**2026-12-29 · [412460a](https://github.com/zomlit/plasma-ui/commit/412460a823175d227571e1379946772dcd3c0d8b) · Unreleased**

Use this exact revision for Blood 0.0.26 integration trials. Older revisions also report 0.2.0. No release tag, compatibility guarantee or Rust package is implied.

## What changed

- The [framework audit](PARITY.md) now covers all 153 capabilities across 36 milestones on the staged Linux configuration. See the [changelog](../CHANGELOG.md#unreleased) for the complete list of changes.
- [Menus](api.md#menu) work inside dialogs. Escape dismisses one layer at a time. The [Linux accessibility bridge](semantics.md) exposes tabs, menu roles, calendar tables and numeric value requests.
- [Calendars](api.md#calendar) use nine regional profiles. US English day labels changed from “29 February 2024” to “February 29, 2024”. Update assertions and exhaustive matches on [Locale](api.md#localization).
- The [staged text host](text.md#shared-linux-layout) shares font selection and visual order across layout, drawing and single-line editing. It requires PangoCairo 1.50 or newer and fonts covering the text in use.
- [Desktop services](platform.md) expose window operations and availability. [Speech](speech.md) manages permission, cancellation and session state. Applications provide the actual service and audio.

## Blood 0.0.25 compatibility warning

**Measured on 2026-12-29** · Keep existing 0.0.25 consumers on their verified snapshots. A full consumer check of this Git revision failed on `View.describe_label` and the selection type in `NumberInput.value_change`. The offline overlay demo below did not exercise those definitions. The package version alone cannot identify a compatible build.

## Pin a consumer

In the [starter manifest](getting-started.md#create-the-app), replace the branch-based Plasma dependency with this entry. Keep the existing Blood UI dependency.

```blood
Dep { name: "plasma", source: .Git {
    url: "https://github.com/zomlit/plasma-ui.git",
    rev: "412460a823175d227571e1379946772dcd3c0d8b", path: "plasma"
} }
```

Use Blood 0.0.26. Save the previous manifest and lock together. Run `blood pkg lock`, inspect `blood --json pkg info plasma` and check that the resolved commit and path match. Run `blood --frozen pkg fetch --offline` and `blood --frozen check --offline` with the populated cache. Keep the new lock with the manifest. Restore both previous files to roll back.

**Measured using a local Git mirror** · The resolved core package hash was `blake3:dbb35ba32209aafa77c76be119a954ed54ca0e821633e18353db740a6a9719f3`. The core needs no FFI grant of its own. Use the same revision for optional packages. Follow the [desktop permission instructions](platform.md#git-consumers) for `plasma.desktop`. Installing the core leaves the consumer's renderer unchanged.

## Linux evidence

**Measured on 2026-12-29** with Blood 0.0.26, one local Linux x86-64 checkout and private Xvfb windows. Interactive checks used isolated data.

| Check | Outcome |
| --- | --- |
| `./scripts/test-overlay` | 67 of 67 tests and the private offline demo passed on Blood 0.0.25 with a temporary copy of the library. The consumer pin stayed in place. |
| [`./scripts/test-contracts`](screenshots/README.md#component-checks) | Eight private runs covered Checkbox and Switch in dark regular and light compact with and without AT-SPI. The hosts produced matching frames. All 64 edits passed. Each three-second idle interval had zero presentations and zero tracked allocations. |
| Frozen offline fetch and `blood check --offline` | Passed |
| `blood lint` on all eight workspace members | Passed with one existing parameter-order advisory on `button_face` |
| `BLOOD_JOBS=1 BLOOD_NO_VERDICT_CACHE=1 ./run.sh --test` | 667 of 667 passed, up from 648 before the desktop, speech and layout work |
| `./scripts/test-package 412460a --native` | 14 dependencies verified. One staged release run recorded 0 presentations in 3 idle seconds, 6 during 2.5 active seconds and 0 in 3 stopped seconds. No presentation failures. The [earlier package](consumer.md#verified-git-dependency) recorded the same counts. |

Blood disabled compiler caches after the Clang wrapper configuration probe. An earlier development run aborted inside Blood before reporting tests. The serial candidate run passed. The cause of that earlier abort remains unresolved.

The Linux runs used the default wgpu-native library. A concurrent change to the local compiler wrapper added an optional renderer directory. The override was unset for these builds.

The [desktop checks](desktop-integration.md) and [text probes](text.md#shared-linux-layout) record the separate virtual KWin, AT-SPI and Orca evidence and the limits of those fixtures. They do not establish physical GPU latency, real touch hardware, microphone behavior or full input method support.

## Other desktop systems

**Measured on Linux on 2026-12-29** · The README starter resolved the GitHub pin with 11 dependencies. Blood 0.0.26 emitted 73 LLVM modules per target. Clang 22.1.8 compiled each module. The check verified the target triples and object headers.

| Target | Object files | Native link and run |
| --- | --- | --- |
| Windows x64 | 73 COFF | Unverified |
| macOS Apple silicon | 73 Mach-O | Unverified |
| macOS Intel | 73 Mach-O | Unverified |

The cross-build covers the Blood code reached by the starter. It excludes the native C and Objective-C host sources, the full gallery, graphics drivers and assistive technology. Keep native validation open on both platforms.

Use the [validation script](../scripts/test-starter) from the checkout containing these notes. The cross-build requires Python 3, Git, Clang and Blood 0.0.26. It extracts the README app and starter manifest from the pinned revision and uses a temporary workspace.

```sh
python3 scripts/test-starter 412460a823175d227571e1379946772dcd3c0d8b --ir
```

On Windows, use [the developer shell](getting-started.md#prepare-windows) with Python 3 and Blood 0.0.26. On macOS, use the matching Blood compiler and Xcode Command Line Tools. Run the command without `--ir` on each OS to link and render two frames offscreen. A PNG signature only confirms file creation. Check [the live starter](getting-started.md#create-the-app) separately for visual appearance, keyboard activation, focus, pointer use, scaling, close and assistive technology on each system.

## Before migrating a desktop application

A framework check measures a specific interaction. For example, [Terminal](results.md#limits) shows output, [Chat](chat.md#limits) uses plain message bodies and [Dock](components/dock.md#limits) stays in one window. See the [application checklist](coverage.md#check-an-application-before-migration) before committing a large client to those controls.
