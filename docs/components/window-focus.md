# Window focus and tooltips

Three helpers for a whole window. `FocusRing` draws one keyboard ring outside whichever control has focus. `WindowTips` shows one tooltip for every control. `RegionFocus` moves between the main parts of the window with F6. Use any of them alone.

## In a window

```blood
namespace demo

pub enum Msg { Mute, Save, Part(bool) }

pub struct App {
    ring: plasma.FocusRing = plasma.FocusRing.new()
    tips: plasma.WindowTips = plasma.WindowTips.new()
    parts: plasma.RegionFocus = plasma.RegionFocus.new()
}

fn page() -> ui.Id { ui.key("root").child("page") }

pub fn draw(app: App, mut v: ui.View<Msg>) {
    // Controls leave out their own focus marks.
    let p = plasma.Palette {}.app_focus()
    v.stack("root", ui.Box.fill()) { mut v =>
        v.col("page", ui.Box { h: .Fill }) { mut v =>
            v.row("top", ui.Box { gap: 8.0 }) { mut v =>
                plasma.Button { help: "Nobody hears you", shortcut: "Ctrl+M" }.icon(mut v, "mute", "Mute", "×", p, .Mute)
            }
            v.row("status", ui.Box { gap: 8.0 }) { mut v =>
                plasma.Button { help: "Saved to this computer" }.render(mut v, "save", "Save", p, .Save)
            }
        }
        app.tips.render(mut v, "tips", p)
        app.ring.render(mut v, "ring", p)
    }
    plasma.RegionFocus.bind(mut v, { back => .Part(back) })
}

pub fn update(mut app: App, move msg: Msg, move cmds: ui.Cmds<Msg>) -> ui.Cmds<Msg> {
    if msg is .Part(back) { let _ = app.parts.step(mut cmds, back) }
    move cmds
}

/// Call with each host event, before Blood routes it.
pub fn event(mut app: App, ev: ui.engine.HostEvent) {
    app.ring.input(ev)
    app.tips.input(ev)
}

/// Call after each scene step. Invalidate the scene when it returns true.
pub fn follow(mut app: App, scene: ui.Scene<Msg>, now_ns: u64) -> bool {
    app.parts.follow(scene, [page().child("top"), page().child("status")])
    let ring = app.ring.follow(scene)
    let tips = app.tips.follow(scene, ui.key("root"), "tips", now_ns)
    ring || tips
}
```

Join `tips.wakeup()` with the other deadlines of the window, as in [window scheduling](../api.md#window-scheduling).

## Focus ring

The ring is 2 points wide in the palette's `focus` color and follows the corner radius of the control. In a scroll area it goes around the part of the control that still shows. A control that marks its own current row keeps that mark and gets no ring. A day in a calendar is a control of its own and gets the ring.

The ring follows the last frame, so a control that moves takes one more redraw. Scrolling redraws the whole view while a ring is visible.

After a click, focus that the application moves itself gets no ring until the next key. This covers a menu that closes back to its button and a tab focused by its handler. A text field always keeps its ring. Leave out `input` and those cases show the ring as well.

## Tooltips

| Control | What the tooltip shows |
| --- | --- |
| Icon `Button` | Name and `shortcut`, then `help` |
| Text `Button` | `help` |
| Shortened breadcrumb | The whole name |
| `plasma.tip_for(mut v,id,text,shortcut,named)` | Whatever you pass, for a Plasma control by the ID that takes focus, such as `slider_id(root)`. `named` puts its name first. |
| `plasma.tip(mut v,text,shortcut,named)` | The same for a single native control just declared, such as `v.button_box` or a text field. A Plasma control has several parts, so use `tip_for` there. |

It opens after the pointer rests for half a second, or at once when the keyboard arrives. It also opens over a disabled control, so `help` can say what is missing. A press, `dismiss()` or a switch to another window puts it away. Call `follow` after every step, also an idle one, since that is when a waiting tooltip opens. Call `dismiss()` for Escape when no menu or dialog is open, and use the key up when it returns true.

Tooltips are for the eye and add nothing to the accessibility tree. `Button` reads its `help` and `shortcut` itself. For other controls, also `describe` what matters.

## Parts of the window

Pass the container IDs in F6 order. F6 goes forward and Shift+F6 back. Without focus in any part, F6 starts at the first one and Shift+F6 at the last. Each part gets back the control that had focus there last, and a part that is closed or has no enabled control is passed over. Don't bind the keys while a modal dialog is open.

[Ring](../../plasma/focus_ring.blood) · [Tooltips](../../plasma/window_tips.blood) · [Parts](../../plasma/region_focus.blood) · [Tests](../../examples/gallery/window_tools_tests.blood)
