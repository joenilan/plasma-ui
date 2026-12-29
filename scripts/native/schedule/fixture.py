"""Add identical timed actions to private copies of the two gallery hosts."""
import re
import sys
from pathlib import Path

p = Path(sys.argv[1])
src = p.read_text()
old = 'let schedule = plasma.WindowSchedule.new()' not in src
# From Blood 0.0.26 the loop is in run() and the launcher provides its services.
launcher = Path(sys.argv[2]) if len(sys.argv) > 2 else None
if launcher and launcher.exists():
    launcher.write_text(launcher.read_text().replace('provide { ', 'provide { std.sys.Host, '))
    src = src.replace('pub fn run() -> u8 needs { ', 'pub fn run() -> u8 needs { std.sys.Stdio, ')
    src = src.replace('\n    loop {\n', '\n        loop {\n')
assert src.count('        loop {\n') == 1
src = src.replace('provide { plasma.typeset.Host,', 'provide { std.sys.Host, plasma.typeset.Host,')
src = src.replace('        loop {\n', '''        state.update(.Page(OVERLAY))
        let phase = 0u64
        let until = std.perf.now_ns()+1_000_000_000
        loop {
            let timestamp = std.perf.now_ns()
            if timestamp >= until {
                phase += 1
                until = timestamp+5_000_000_000
                if phase == 2 {
                    state.update(.ToggleDemo)
                    DIRTY
                }
                if phase == 3 {
                    window.set_visible(false)
                    HIDE
                }
                if phase == 4 {
                    state.update(.ToggleDemo)
                    DIRTY
                    window.set_visible(true)
                    SHOW
                }
                if phase == 5 { break }
                std.sys.Stdio.eprintln("phase ${phase} ticks ${state.ticks}")
            }
'''.replace('DIRTY', 'scene.invalidate()' if old else 'schedule.invalidate()')
   .replace('HIDE', '' if old else 'schedule.set_visible(false)')
   .replace('SHOW', '' if old else 'schedule.set_visible(true)'))
marker = re.compile(r'^( +)let wait = (.+)$', re.M)
assert len(marker.findall(src)) == 1
src = marker.sub(r'\1let limit = ui.Wakeup.At { deadline_ns: until }\n\1let wait = limit.wait_ms(std.perf.now_ns(),\2)', src)
p.write_text(src)
