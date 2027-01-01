// Declarative fields have a separate render path from TextField.paint.
// Build the same grapheme map before publishing the frame's pointer routes.
struct RunScratch {
    bytes: Vec<u64> = []
    x: Vec<f32> = []
}

fn scene_runs(handle: u64, font: ui.Font, text: [u8], mut scratch: RunScratch,
    mut stops: Vec<ui.authority.GlyphStop>) -> u32 needs { ui.WindowHost } {
    if handle == 0 || text.len == 0 || text.len > 1048576 { return 0 }
    let first = 0u64
    while first < text.len && text[first] < 204u8 { first += 1 }
    if first == text.len { return 0 }
    scratch.bytes.clear()
    scratch.x.clear()
    let at = 0u64
    scratch.bytes.push(at)
    while at < text.len {
        let next = ui.next_utf8_cluster(text,at,text.len)
        if next <= at { return 0 }
        at = next
        scratch.bytes.push(at)
    }
    let count = scratch.bytes.len()
    let cap = 3u64 * count
    scratch.x.reserve(cap)
    for _ in 0..cap { scratch.x.push(0.0) }
    let got = {
        let xs: [f32] = scratch.x.view_of_mut()
        ui.WindowHost.field_offsets(handle,text,font.effective_pt(),font.measure_key().to_u64(),
            scratch.bytes.view_of(),mut xs)
    }
    if got != cap { return 0 }
    for k in 0..count {
        stops.push(ui.authority.GlyphStop {
            byte: scratch.bytes[k], x: scratch.x[k],
            leading: scratch.x[count+k], trailing: scratch.x[2u64*count+k]
        })
    }
    count.to_u32()
}

// Room for one line of `bytes` UTF-8 bytes. Vec.reserve counts past the length.
priv fn reserve_runs(mut shown: Shown, bytes: u64) {
    let count = bytes+1u64
    shown.pre_scratch.bytes.clear()
    shown.pre_scratch.bytes.reserve(count)
    shown.pre_scratch.x.clear()
    shown.pre_scratch.x.reserve(3u64*count)
    shown.pre_stops.clear()
    shown.pre_stops.reserve(count)
    // Each grapheme can be a separate clause or underline mark.
    shown.field_paints.reserve(2u64*count+4u64)
}

fn prepare_scene_runs<Msg>(mut v: ui.View<Msg>, handle: u64) needs { ui.WindowHost } {
    for j in 0..v.fields.len() {
        let f = v.fields[j]
        if !(f.kind is .SingleLine) || f.value_len == 0 { continue }
        let i = f.node.to_u64()
        if i >= v.decl.len() { continue }
        let start = v.decl.text_at[i].to_u64()
        let end = start + f.value_len.to_u64()
        if end > v.decl.bytes.len() { continue }
        let first = v.field_stops.len().to_u32()
        let count = scene_runs(handle,v.decl.font[i],v.decl.bytes.view_of()[start..end],
            mut v.run_scratch,mut v.field_stops)
        if count == 0 { continue }
        v.fields[j].first_stop = first
        v.fields[j].stop_count = count
    }
}

@budget(max_heap_allocs: 0)
priv fn mark_runs(mut paints: Vec<ui.engine.PaintAt>, node: u32, stops: [ui.authority.GlyphStop],
    lo: u32, hi: u32, x: f32, y: f32, h: f32, ink: ui.Color, underline: bool) {
    let left = 0.0f32
    let right = 0.0f32
    for k in 0..stops.len {
        let g = stops[k]
        if g.byte >= hi.to_u64() { break }
        if g.byte < lo.to_u64() || g.leading == g.trailing { continue }
        let a = std.f32.min(g.leading,g.trailing)
        let b = std.f32.max(g.leading,g.trailing)
        if right > left && a <= right && b >= left {
            left = std.f32.min(left,a)
            right = std.f32.max(right,b)
        } else {
            if right > left {
                paints.push(ui.engine.PaintAt { node, caret_ink: underline,
                    mark: ui.PaintRect { at: ui.Rect.new(x+left,y,right-left,h),fill: ink } })
            }
            left = a
            right = b
        }
    }
    if right > left {
        paints.push(ui.engine.PaintAt { node, caret_ink: underline,
            mark: ui.PaintRect { at: ui.Rect.new(x+left,y,right-left,h),fill: ink } })
    }
}
