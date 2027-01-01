"""Carry the Linux field layout into declarative paint and pointer routing."""
from pathlib import Path
import sys

ui = Path(sys.argv[1])


def edit(name, marker, replacement):
    p = ui / name
    s = p.read_text()
    if s.count(marker) != 1:
        raise SystemExit(f'Unexpected Blood scene source {name}: {marker!r}')
    p.write_text(s.replace(marker, replacement.replace('@MARK@', marker)))


edit('authority/contract.blood', 'pub struct GlyphStop { pub byte: u64, pub x: f32 }',
     'pub struct GlyphStop { pub byte: u64, pub x: f32, pub leading: f32 = -1.0, pub trailing: f32 = -1.0 }')
edit('view.blood', '    field_stops: Vec<ui.authority.GlyphStop>',
     '@MARK@\n    run_scratch: ui.engine.RunScratch = ui.engine.RunScratch {}')
# Supply caller stops before Blood 0.0.29 syncs its field cache. The SDK
# preserves these runs and fills the remaining unshaped fields itself.
edit('step.blood', '    provide { LiveHostText(text), LiveEditorWrap(text) } {\n        ui.step_finish_host_stops(',
     '''    if ctx.kind is ui.engine.FrameKind.Rebuild { cause: _ } {
        prepare_scene_runs(mut w.slab.v,text.handle)
    }
@MARK@''')
slab = 'slab/field.blood'
edit(slab, 'priv fn field_text_band_unscaled(', Path(__file__).with_name('scene-runs.inc').read_text() + '\n@MARK@')
# refresh_field_chrome_with may not allocate. Blood 0.0.29 traps if it does, so
# reserve for the added geometry where the SDK reserves its own preedit text.
edit(slab, '            if need > used { shown.field_text.reserve(need - used) }', '''@MARK@
            reserve_runs(mut shown,need)''')
edit(slab, '    let .Some(pre) = eph.preedit else { return }\n    if pre.len == 0u32 { return }\n    for f in fields {',
     '''    if eph.selection is .Some(sel) && sel.anchor != sel.head {
        for f in fields {
            // A selection across directions paints one mark per separate piece.
            if f.id == sel.field { shown.field_paints.reserve(f.stop_count.to_u64()+4u64) }
        }
    }
@MARK@''')
edit(slab, '    let best_k: u64 = 0u64', '''    if stops[f].leading >= 0.0 {
        for k in 0..(n-1u64) {
            let g = stops[f+k]
            if local_x > std.f32.min(g.leading,g.trailing) && local_x < std.f32.max(g.leading,g.trailing) {
                let next = std.f32.abs(local_x-g.leading) >= std.f32.abs(local_x-g.trailing)
                return field_u64_to_u32(if next { stops[f+k+1u64].byte } else { g.byte })
            }
        }
    }
@MARK@''')
edit(slab, '        if anchor != head {\n            let ax = field_x_at(',
     '''        if anchor != head && field_stops_valid(stops,f.first_stop,f.stop_count) &&
            stops[f.first_stop.to_u64()].leading >= 0.0 {
            let start = f.first_stop.to_u64()
            mark_runs(mut shown.field_paints,f.node,stops[start..start+f.stop_count.to_u64()],
                sel_lo,sel_hi,ox-scroll,oy,h,selection_color,false)
        } else if anchor != head {
            let ax = field_x_at(''')

# Provisional preedit geometry belongs to Shown. Never route pointer or
# accessibility events against bytes which have not been committed yet.
edit('slab/slab.blood', '    pub field_text: Vec<u8> = []', '''@MARK@
    pre_scratch: ui.engine.RunScratch = ui.engine.RunScratch {}
    pre_stops: Vec<ui.authority.GlyphStop> = []''')
signature = 'fn pre_runs(font: ui.Font, bytes: [u8], mut scratch: RunScratch, mut stops: Vec<ui.authority.GlyphStop>) -> u32'
edit('host/text.blood', 'service HostTextOps {', '@MARK@\n    ' + signature)
edit('host/text.blood', 'layer LiveHostText(text: ui.engine.HostText): HostTextOps needs { ui.WindowHost } {',
     '@MARK@\n    ' + signature + ' { scene_runs(text.handle,font,bytes,mut scratch,mut stops) }')
edit('host/text.blood', 'layer NoHostText: HostTextOps {', '@MARK@\n    ' + signature + ' { 0u32 }')
edit(slab, '            let raw_comp_w = preedit_x_at(text, run_font, shown.field_text, comp_len)',
     '''            shown.pre_stops.clear()
            let runs = HostTextOps.pre_runs(run_font,shown.field_text.view_of(),mut shown.pre_scratch,mut shown.pre_stops)
@MARK@''')
edit(slab, '            let scroll = ui.field_reveal_scroll(prev_scroll, caret_x_raw, comp_w, tr.w)',
     '''            if runs > 0 {
                comp_w = field_stops_width(shown.pre_stops.view_of(),0,runs)
                caret_x_raw = field_stop_x(shown.pre_stops.view_of(),0,runs,clause_hi,0.0)
            }
@MARK@''')
edit(slab, '            if clause_lo < clause_hi {\n                let cx0 = cx0_raw - scroll',
     '''            if runs > 0 {
                mark_runs(mut shown.field_paints,f.node,shown.pre_stops.view_of(),clause_lo,clause_hi,
                    ox-scroll,oy,h,selection_color,false)
            } else if clause_lo < clause_hi {
                let cx0 = cx0_raw - scroll''')
edit(slab, '            if ux1 > ux0 && uh > 0.0 {',
     '''            if runs > 0 {
                mark_runs(mut shown.field_paints,f.node,shown.pre_stops.view_of(),lo,mark_hi,
                    ox-scroll,uy,uh,caret_color,true)
            } else if ux1 > ux0 && uh > 0.0 {''')
