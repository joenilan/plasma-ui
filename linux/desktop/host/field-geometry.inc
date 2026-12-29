// One byte per grapheme needs only the SDK's ordinary stop buffer.
// Otherwise let the host decide whether this line needs the extra planes.
fn field_layout_offsets(host: u64, text: Vec<u8>, size_pt: f32, face: u64, bytes: Vec<u64>, mut out: Vec<f32>) -> u64 needs { ui.WindowHost } {
    let count = bytes.len()
    if count == text.len() + 1u64 {
        return ui.host_field_offsets(host, text, size_pt, face, bytes, mut out)
    }
    let capacity = 3u64 * count
    out.clear()
    out.reserve(capacity)
    for _ in 0..capacity { out.push(0.0) }
    let got = {
        let xs: [f32] = out.view_of_mut()
        ui.WindowHost.field_offsets(host, text.view_of(), size_pt, face, bytes.view_of(), mut xs)
    }
    if got == capacity { return got }
    if got == count {
        out.truncate(count)
        return count
    }
    out.clear()
    provide { ui.HostSpanWidth(host, size_pt, face) } { ui.bidi_offsets(text, bytes, mut out) }
}

@budget(max_heap_allocs: 0)
fn FieldLine.has_edges(line: FieldLine) -> bool {
    line.bytes.len() > 0u64 && line.x.len() == 3u64 * line.bytes.len()
}

// Coalesce touching graphemes in either direction without filling visual gaps.
// The last stop is a sentinel, never a selectable grapheme.
fn field_edge_span(mut fb: ui.engine.FrameBuffers, line: FieldLine, clip: ui.Rect, span: ui.doc.Selection, y: f32, h: f32, color: ui.Color) {
    let count = line.bytes.len()
    let n = count - 1u64
    let start = span.start()
    let end = span.end()
    let left: f32 = 0.0
    let right: f32 = 0.0
    for i in 0..n {
        if line.bytes[i] >= end || start == end { break }
        if line.bytes[i + 1u64] <= start { continue }
        let a = line.x[count + i]
        let b = line.x[2u64 * count + i]
        if a == b { continue }
        let lo = std.f32.min(a, b)
        let hi = std.f32.max(a, b)
        if right > left && lo <= right && hi >= left {
            left = std.f32.min(left, lo)
            right = std.f32.max(right, hi)
        } else {
            if right > left {
                field_bar(mut fb, clip, clip.x + left - line.scroll, y, right - left, h, color)
            }
            left = lo
            right = hi
        }
    }
    if right > left {
        field_bar(mut fb, clip, clip.x + left - line.scroll, y, right - left, h, color)
    }
}
