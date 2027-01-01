"""Stage Linux grapheme geometry in the disposable Blood 0.0.29 UI package."""
from pathlib import Path
import sys


def change(source, anchor, replacement):
    if source.count(anchor) != 1:
        raise SystemExit(f'Unexpected Blood field layout at {anchor!r}')
    return source.replace(anchor, replacement)


layout = Path(sys.argv[1]) / 'field/layout.blood'
s = layout.read_text()
helpers = Path(__file__).with_name('field-geometry.inc').read_text()
anchor = 'pub fn FieldLine.shape('
s = change(s, anchor, helpers + '\n' + anchor)
call = '''        let got = ui.host_field_offsets(
            host, std.bytes.of_str(text), clean.size, face, line.bytes, mut line.x,
        )'''
s = change(s, call, call.replace('ui.host_field_offsets', 'field_layout_offsets'))
s = change(s, '        if got == count {', '''        if got == 3u64 * count {
            // Keep the complete run even when its strong carets happen to be ordered.
            line.ordered = false
            for i in 0..got {
                if line.x[i] > line.width { line.width = line.x[i] }
            }
        } else if got == count {''')
s = change(s, '    let count = line.x.len()', '''    let count = line.bytes.len()
    if line.has_edges() {
        // Inside a grapheme use its own edges, including the weak edge at a
        // direction change. At boundaries and outside, prefer strong carets.
        let n = count - 1u64
        for i in 0..n {
            let a = line.x[count + i]
            let b = line.x[2u64 * count + i]
            if target > std.f32.min(a, b) && target < std.f32.max(a, b) {
                return if std.f32.abs(target - a) < std.f32.abs(target - b) { i } else { i + 1u64 }
            }
        }
    }''')
s = change(s, '|| f.line.bytes.len() != f.line.x.len() {',
           '|| (f.line.bytes.len() != f.line.x.len() && !f.line.has_edges()) {')
anchor = '    let a = line.offset(span.anchor)'
s = change(s, anchor, '''    if line.has_edges() {
        field_edge_span(mut fb, line, clip, span, y, h, color)
        return
    }
''' + anchor)
layout.write_text(s)
