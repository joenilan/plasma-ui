"""Instrument a temporary, single-window Linux host. Fail on SDK drift."""
from pathlib import Path
import sys

ui = Path(sys.argv[1]) / 'pkg/ui'
gpu = ui / 'linux/wgpu_linux.c'
source = gpu.read_text()


def hook(anchor, before='', after=''):
    global source
    if source.count(anchor) != 1:
        raise RuntimeError(f"expected exactly one {anchor!r}")
    source = source.replace(anchor, before + anchor + after)


hook('#include <webgpu/wgpu.h>', after='\n' + Path(__file__).with_name('probe.h').read_text())
hook('    ddesc.requiredLimits = &want;', after='\n    request_timing(g->adapter, &ddesc);')
hook('    wgpuSurfaceConfigure(g->surface, &cfg);',
     before='    uint64_t cfg_start = now_ns();\n',
     after=r'''
    fprintf(stderr, "configure %lu %lu\n", cfg_start, now_ns());''')
hook('    uint32_t ic_prefix = g->icon_run_prefix;', before='    uint64_t enter = now_ns();\n')
hook('    WGPURenderPassEncoder rp = wgpuCommandEncoderBeginRenderPass(enc, &rpd);', before='''
    WGPUPassTimestampWrites ticks = WGPU_PASS_TIMESTAMP_WRITES_INIT;
    if (timed_pass) {
        if (!queries) setup_timing(g->device);
        ticks.querySet = queries;
        ticks.beginningOfPassWriteIndex = 0;
        ticks.endOfPassWriteIndex = 1;
        rpd.timestampWrites = &ticks;
    }
''')
hook('    wgpuRenderPassEncoderEnd(rp);', after='''
    if (timed_pass) {
        wgpuCommandEncoderResolveQuerySet(enc, queries, 0, 2, resolve_buf, 0);
        wgpuCommandEncoderCopyBufferToBuffer(enc, resolve_buf, 0, read_buf, 0, 16);
    }''')
hook('\n    wgpuQueueSubmit(g->queue, 1, &cb);',
     before='\n    uint64_t submit = now_ns();', after='\n    uint64_t queued = now_ns();')
hook('    bool presented = true;\n    if (!g->headless) {', before='    uint64_t present_ns = 0;\n')
hook('            presented = wgpuSurfacePresent(g->surface) == WGPUStatus_Success;',
     before='            uint64_t present_start = now_ns();\n',
     after='\n            present_ns = now_ns() - present_start;')
hook('    uint64_t t1 = now_ns();', after=r'''
    fprintf(stderr, "frame %lu %lu %lu %lu %lu %d %.0f %u %u %lu\n", enter, t0, submit, queued,
        t1, presented, timed_pass ? pass_ns(g->device, g->queue) : 0, g->width_pt, g->height_pt, present_ns);''')
hook('    // The swapchain is the device\'s', before='''
    if (queries) {
        wgpuBufferRelease(read_buf);
        wgpuBufferRelease(resolve_buf);
        wgpuQuerySetRelease(queries);
        queries = NULL;
    }
''')
gpu.write_text(source)

if sys.argv[2] == 'alloc':
    run = ui / 'window/core.blood'
    source = run.read_text()
    for name, old in [('launcher', 'provide { '), ('gallery', 'pub fn run() -> u8 needs { ')]:
        entry = ui.parents[1] / name / 'main.blood'
        code = entry.read_text()
        assert code.count(old) == 1
        entry.write_text(code.replace(old, old + ('std.sys.Host, ' if name == 'launcher' else 'std.sys.Stdio, ')))
    start = source.index('needs { ui.WindowHost }', source.index('pub fn Window.poll_inputs_with'))
    source = source[:start] + source[start:].replace('needs { ui.WindowHost }', 'needs { ui.WindowHost, std.sys.Stdio }', 1)
    # The gallery now routes events with poll_inputs_with. Count the view,
    # update and route driver on that path, including batched input.
    # Exclude string formatting and diagnostics from every scoped counter.
    for label, call in [
        ('draw', 'draw(app, mut w.draft)'),
        ('host', 'let (next_d, next_p) = ui.engine.RouteDriver.after_step_draw(move drv, mut sh, mut w)'),
        ('update', 'let sink2 = on(mut app, move msg, move sink)'),
    ]:
        start = source.index(call, source.index('pub fn Window.poll_inputs_with'))
        source = source[:start] + f'''
                let a{label} = std.perf.heap_allocs()
                let b{label} = std.perf.heap_bytes()
                {call}
                let n{label} = std.perf.heap_allocs()-a{label}
                let size{label} = std.perf.heap_bytes()-b{label}
                let stamp{label} = std.perf.now_ns()
                std.sys.Stdio.eprintln("{label} ${{stamp{label}}} ${{n{label}}} ${{size{label}}}")
''' + source[start+len(call):]
    run.write_text(source)
