"""Monitor the isolated test processes from outside their event loops."""
import argparse
import contextlib
import ctypes
import json
import math
import mmap
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import time

from PIL import ImageGrab

if os.environ.get("PLASMA_PRIVATE_XVFB") != "1" or os.getenv("WAYLAND_DISPLAY"):
    raise SystemExit("Use scripts/native/idle/run on its private display.")
tools = Path.home()
bridge = os.getenv("PLASMA_BRIDGE_TEST")
counts = struct.Struct("=6Q" if bridge else "=4Q")


def pixel(x, y):
    return ImageGrab.grab(bbox=(x, y, x+1, y+1), xdisplay=os.environ["DISPLAY"]).getpixel((0, 0))[:3]


def expect_cancel_focus(ring):
    # Centered panels can land between pixels. Require two long cyan edges
    # around Cancel, away from the text and the adjacent destructive action.
    # At 1x the Regular button starts on a half pixel. These are the
    # two reference colors at half coverage over the focused fill. Bright
    # backgrounds change the RGB ratio, so a hue threshold is unreliable.
    blended = {(0, 229, 255): (29, 171, 190), (0, 108, 121): (164, 180, 187)}[ring]

    def cyan(rgb):
        return rgb[:3] == ring or all(abs(a-b) <= 2 for a, b in zip(rgb[:3], blended))

    until = time.monotonic() + 5
    while True:
        patch = ImageGrab.grab(bbox=(440, 254, 458, 293), xdisplay=os.environ["DISPLAY"])
        rows = [y for y in range(patch.height)
                if all(cyan(patch.getpixel((x, y))) for x in range(patch.width))]
        if rows and 22 <= rows[-1] - rows[0] <= 29:
            return
        if time.monotonic() > until:
            raise RuntimeError(f"Missing Cancel focus outline {ring}, cyan rows {rows}, edge {patch.getpixel((5,6))}")
        time.sleep(.05)


def expect_inline_focus(x, ring):
    # Font metrics can move the whole row by a pixel. Require both cyan
    # edges on the intended action, at the regular button's full height.
    until = time.monotonic() + 5
    while True:
        patch = ImageGrab.grab(bbox=(x-3, 270, x+4, 318), xdisplay=os.environ["DISPLAY"])
        rows = [y for y in range(patch.height)
                if all(patch.getpixel((col, y))[:3] == ring for col in range(patch.width))]
        if rows and 26 <= rows[-1] - rows[0] <= 28:
            return
        if time.monotonic() > until:
            raise RuntimeError(f"Missing inline focus at {x}, cyan rows {rows}")
        time.sleep(.05)


def expect(x, y, color):
    until = time.monotonic() + 5
    while pixel(x, y) != color:
        if time.monotonic() > until:
            raise RuntimeError(f"Unexpected UI at {x},{y}: {pixel(x,y)}, wanted {color}")
        time.sleep(.05)


@contextlib.contextmanager
def launch(binary, title):
    with tempfile.TemporaryFile() as f:
        f.truncate(counts.size)
        with mmap.mmap(f.fileno(), counts.size) as counters:
            p = subprocess.Popen([binary], pass_fds=(f.fileno(),), env=dict(
                os.environ, LD_PRELOAD=str(tools/"count.so"), PLASMA_IDLE_FD=str(f.fileno())))
            try:
                until = time.monotonic() + 12
                while not counts.unpack(counters)[0]:
                    if p.poll() is not None or time.monotonic() > until:
                        raise RuntimeError(f"Missing first successful present in {binary}, exit={p.poll()}")
                    time.sleep(.03)
                if bridge and not counts.unpack(counters)[4]:
                    raise RuntimeError("Allocation counter missed application startup")
                yield p, counters
                subprocess.run([tools/"control", title], check=True)
                if p.wait(timeout=6):
                    raise RuntimeError(f"{binary} did not close cleanly")
            finally:
                if p.poll() is None:
                    p.kill()
                    p.wait()


def check(app, binary, observe, seconds):
    gallery = app == "gallery"
    title = "Plasma UI for Blood" if gallery else "Input Overlay"
    start = (169, 156, 244)
    stop = (196, 64, 83)
    with launch(binary, title) as (p, counters):
        proc = Path("/proc") / str(p.pid)
        cpu = ctypes.c_int()
        if ctypes.CDLL(None).clock_getcpuclockid(p.pid, ctypes.byref(cpu)):
            raise RuntimeError("Could not read child CPU clock")

        def read():
            main = int((proc/"schedstat").read_text().split()[0])
            return (time.monotonic_ns(), time.clock_gettime_ns(cpu.value), main, *counts.unpack(counters))

        def sample(name, duration, active=False):
            before = read()
            time.sleep(duration)
            elapsed, ticks, main, frames, failed, waits, expired, *heap = (
                b-a for b, a in zip(read(), before))
            dt = elapsed/1e9
            rss = int((proc/"status").read_text().split("VmRSS:")[1].split()[0])
            extra = dict(bridge=bridge, allocs=heap[0], alloc_bytes=heap[1]) if bridge else {}
            print(json.dumps(dict(**extra, rss_kib=rss, binary=str(binary), app="drag" if args.drag else app, phase=name,
                                  seconds=round(dt, 5), presents=frames, failed=failed,
                                  fps=round(frames/dt, 4), wakes=waits, timeouts=expired,
                                  wakes_s=round(waits/dt, 4), cpu_pct=round(100*ticks/elapsed, 5),
                                  main_pct=round(100*main/elapsed, 5))))
            if failed or not waits or (active and not frames):
                raise RuntimeError(f"{app} {name} missing a valid poll or presentation")
            if observe:
                return
            # One boundary wake is allowed. Devices still samples once a second.
            interval = 1 if name == "devices_running" else 2
            if not active and (frames or waits > math.ceil(duration / interval) + 1):
                raise RuntimeError(f"{app} {name} failed the idle budget")
            if active and waits > 3 * frames + 6:
                raise RuntimeError(f"{app} {name} polled continuously between samples")

        def click(x, y, *gesture):
            subprocess.run([tools/"control", title, str(x), str(y), *map(str, gesture)], check=True)
            time.sleep(.28)

        if bridge == "--bridge":
            import gi
            gi.require_version("Atspi", "2.0")
            from gi.repository import Atspi, GLib
            Atspi.init()
            desktop = Atspi.get_desktop(0)
            until = time.monotonic() + 10
            while True:
                while GLib.MainContext.default().iteration(False):
                    pass
                apps = (desktop.get_child_at_index(i) for i in range(desktop.get_child_count()))
                if any(a and a.get_name() == title and a.get_child_count() for a in apps):
                    break
                if time.monotonic() > until:
                    raise RuntimeError("No live gallery on the private accessibility bus")
                time.sleep(.05)
        elif bridge == "--no-bus" and (os.getenv("AT_SPI_BUS_ADDRESS") or os.getenv("DBUS_SESSION_BUS_ADDRESS")):
            raise RuntimeError("Unexpected bus in the disconnected trial")
        time.sleep(1.2)
        sample("idle", seconds)
        if args.home_only:
            return
        if args.drag:
            args.drag.mkdir(parents=True, exist_ok=True)
            def board():
                return ImageGrab.grab(bbox=(0, 0, 520, 360), xdisplay=os.environ["DISPLAY"])

            def control(*events):
                subprocess.run([tools/"control", title, *map(str, events)], check=True)
                time.sleep(.18)

            for theme in ("dark", "light"):
                dark = theme == "dark"
                if not dark:
                    click(416, 40)
                    click(472, 40)
                expect(1, 1, (18, 18, 18) if dark else (255, 255, 255))
                accent = (169, 156, 244) if dark else (98, 76, 202)
                focus = (0, 229, 255) if dark else (0, 108, 121)
                success = (145, 215, 186) if dark else (18, 102, 71)
                baseline = board().crop((23, 302, 163, 330)).tobytes()
                board_initial = board().crop((84, 302, 163, 330)).tobytes()
                click(88, 144)
                control("ctrl", 156, 192)
                control("shift", 88, 240)
                # The selection ring stays visible when middle-click changes the center.
                for point in ((68, 144), (136, 192), (68, 240)):
                    expect(*point, accent)
                click(88, 240, 2)
                expect(88, 240, (235, 184, 115) if dark else (137, 80, 0))
                wheel = board().crop((170, 302, 264, 330)).tobytes()
                click(88, 240, 4)
                if board().crop((170, 302, 264, 330)).tobytes() == wheel:
                    raise RuntimeError("Wheel was ignored")
                for cancel in ("Escape", "blur"):
                    control("hold", 88, 144)
                    control("motion", 424, 148)
                    expect(423, 148, focus)
                    control(cancel)
                    control("release")
                    if board().crop((23, 302, 163, 330)).tobytes() != baseline:
                        raise RuntimeError(f"{cancel} committed a drop or dismissal")
                # Blood has one input grip. A second button cancels the first.
                control("hold", 88, 144)
                click(156, 192, 2)
                control("motion", 424, 148)
                control("release")
                expect(156, 192, (235, 184, 115) if dark else (137, 80, 0))
                click(156, 192, 2)
                click(88, 144, 560, 160)
                control("hold", 196, 263)
                control("motion", 55, 120)
                board().save(args.drag / f"{theme}-box.png")
                control("release")
                if board().crop((23, 302, 163, 330)).tobytes() != baseline:
                    raise RuntimeError("Invalid release or box selection committed a drop or dismissal")
                # The selection ring stays visible when middle-click changes the center.
                for point in ((68, 144), (136, 192), (68, 240)):
                    expect(*point, accent)
                control("hold", 156, 192)
                control("motion", 548, 180)
                control("motion", 424, 236)
                expect(423, 236, focus)
                board().save(args.drag / f"{theme}-group.png")
                control("release")
                expect(423, 236, success)
                if board().crop((23, 302, 163, 330)).tobytes() == baseline:
                    raise RuntimeError("Missing group drop")
                sample(f"{theme}_drop", seconds)
                click(275, 205)
                if board().crop((84, 302, 163, 330)).tobytes() == board_initial:
                    raise RuntimeError("Missing background click")
            return
        captures = args.focus or args.management or args.keyboard or args.semantics or args.readme or args.slider
        if captures:
            def key(name):
                subprocess.run([tools/"control", title, name], check=True)
                time.sleep(.20)

            def capture(name):
                frame = ImageGrab.grab(bbox=(0, 0, 820, 486), xdisplay=os.environ["DISPLAY"])
                if args.readme:
                    suffix = "-light" if theme == "light" else ""
                    frame.save(captures / f"{name}{suffix}.png")
                else:
                    frame.save(captures / f"{theme}-{name}.png")

            captures.mkdir(parents=True, exist_ok=True)
            for theme in ("dark", "light"):
                ring = (0, 229, 255) if theme == "dark" else (0, 108, 121)
                if theme == "light":
                    click(68, 97)
                    click(681, 101)
                if args.readme:
                    expect(674, 149, start if theme == "dark" else (98, 76, 202))
                    capture("gallery")
                    click(68, 121)
                    expect(250, 358, start if theme == "dark" else (98, 76, 202))
                    click(250, 358)
                    expect(250, 358, stop)
                    capture("overlay")
                    click(250, 358)
                    continue
                if args.slider:
                    click(68, 451)
                    click(775, 20)
                    key("Tab")
                    key("Up")
                    thumb = (237, 237, 237) if theme == "dark" else (23, 24, 28)
                    track = (115, 115, 125) if theme == "dark" else (113, 117, 128)
                    accent = start if theme == "dark" else (98, 76, 202)
                    expect(269, 101, ring)
                    expect(269, 129, thumb)  # Up from -12 to -11 dB.
                    level = (145, 215, 186) if theme == "dark" else (18, 102, 71)
                    hot = (255, 147, 167) if theme == "dark" else (161, 38, 67)
                    quiet = (56, 56, 56) if theme == "dark" else (202, 206, 214)
                    warning = (235, 184, 115) if theme == "dark" else (137, 80, 0)
                    expect(289, 195, level)  # Voice left meter, below warning threshold.
                    expect(289, 135, warning)
                    expect(289, 125, thumb)  # Peak.
                    expect(289, 117, accent)  # Hold.
                    expect(778, 55, warning)  # Horizontal output.
                    capture("slider")
                    plain = (32, 32, 32) if theme == "dark" else (236, 238, 241)
                    expect(269, 294, plain)
                    expect(422, 294, accent)
                    key("Tab")
                    key("space")
                    expect(269, 270, ring)
                    expect(269, 294, accent)
                    expect(289, 195, quiet)
                    expect(778, 55, quiet)
                    capture("toggle")
                    sample(f"{theme}_mixer", seconds)
                    key("Return")
                    key("Shift+Tab")
                    expect(269, 101, ring)
                    expect(269, 294, plain)
                    key("Home")
                    expect(269, 180, track)
                    key("End")
                    expect(269, 120, accent)
                    expect(289, 115, hot)
                    expect(800, 55, hot)
                    click(269, 173)
                    expect(269, 170, thumb)  # Midpoint.
                    click(269, 173, 4)  # The wheel belongs to the page, not the fader.
                    expect(269, 170, thumb)
                    expect(269, 167, track)
                    click(269, 173, 350, 275)  # Captured outside both axes.
                    expect(269, 220, track)
                    click(269, 173, 350, 68)
                    expect(269, 120, accent)
                    click(728, 115)  # Monitor stays locked.
                    expect(728, 182, (165, 165, 165) if theme == "dark" else (91, 96, 106))
                    click(350, 331)  # Set the balance left of center.
                    expect(470, 331, track)
                    click(269, 281)
                    expect(269, 294, accent)
                    click(728, 281)
                    expect(728, 294, (11, 11, 11) if theme == "dark" else (244, 245, 247))
                    if theme == "light":
                        click(775, 20)
                        key("Tab")
                        subprocess.run([tools/"control", title, "narrow"], check=True)
                        time.sleep(.5)
                        frame = ImageGrab.grab(bbox=(0, 0, 480, 470), xdisplay=os.environ["DISPLAY"])
                        frame.save(captures / "light-narrow.png")
                    continue
                if args.semantics:
                    dark = theme == "dark"
                    accent = start if dark else (98, 76, 202)
                    empty = (11, 11, 11) if dark else (244, 245, 247)
                    click(68, 187)
                    click(775, 20)
                    key("Tab")
                    if not observe:  # The baseline had only the Hidden files row.
                        expect(193, 114, ring)
                        expect(205, 111, accent)
                        expect(205, 114, (22, 18, 31) if dark else (255, 255, 255))
                        expect(205, 147, accent)
                        expect(205, 177, empty)
                    capture("checkbox")
                    sample(f"{theme}_checkbox", seconds)
                    if not observe:
                        key("space")
                        expect(205, 177, accent)
                        key("Return")
                        expect(205, 147, empty)
                        expect(205, 177, empty)
                        key("Tab")
                        expect(193, 147, ring)
                        key("space")
                        expect(205, 111, accent)
                        expect(205, 177, empty)
                        key("Tab")
                        expect(193, 177, ring)
                        click(205, 207)  # Disabled Protected files.
                        expect(205, 207, empty)
                        expect(205, 147, accent)
                    click(68, 259)
                    click(775, 20)
                    key("Tab")
                    key("Ctrl+a")
                    key("BackSpace")
                    expect(193, 140, ring)
                    # Check the note's foreground across the text run. A single
                    # glyph edge can be blended differently by the rasterizer.
                    def note_color(color):
                        note = ImageGrab.grab(bbox=(193, 160, 410, 183), xdisplay=os.environ["DISPLAY"])
                        if not any(rgb == color for _, rgb in note.convert("RGB").getcolors(10000)):
                            raise RuntimeError(f"Missing {theme} note foreground {color}")
                    note_color((255, 147, 167) if dark else (161, 38, 67))
                    capture("field")
                    key("x")
                    note_color((165, 165, 165) if dark else (91, 96, 106))
                    key("Tab")
                    sample(f"{theme}_field_blurred", seconds)
                    click(68, 283)
                    click(775, 20)
                    key("Tab")
                    key("Return")
                    expect(803, 128, ring)
                    expect(195, 128, (235, 184, 115) if dark else (137, 80, 0))
                    capture("status")
                    sample(f"{theme}_status", seconds)
                    continue
                if args.keyboard:
                    click(68, 427)
                    click(775, 20)  # Reset retained settings for the second theme.
                    key("Ctrl+k")
                    expect(225, 92, ring)
                    key("Right")
                    expect(400, 92, ring)  # Move has focus while Select is still active.
                    expect(225, 92, start if theme == "dark" else (98, 76, 202))
                    capture("manual")
                    sample(f"{theme}_manual", seconds)
                    key("Right")
                    expect(710, 92, ring)  # Skip Erase.
                    key("Return")
                    key("Tab")
                    expect(700, 168, ring)
                    expect(710, 92, start if theme == "dark" else (98, 76, 202))
                    key("Shift+Tab")
                    expect(710, 92, ring)
                    key("Alt+m")
                    expect(400, 92, ring)
                    key("Alt+e")
                    expect(400, 92, ring)
                    click(784, 181)  # RTL
                    click(696, 219)  # Automatic
                    click(769, 219)  # Clamp
                    key("Ctrl+k")
                    expect(551, 92, ring)
                    key("Left")
                    expect(225, 92, ring)  # Draw is now at the left edge.
                    key("Left")
                    expect(225, 92, ring)
                    key("Home")
                    expect(710, 92, ring)
                    key("Left")
                    expect(551, 92, ring)
                    click(717, 181)  # Vertical
                    key("Ctrl+k")
                    expect(803, 137, ring)
                    key("Down")
                    expect(803, 201, ring)
                    capture("automatic")
                    sample(f"{theme}_automatic", seconds)
                    key("Up")
                    expect(803, 137, ring)
                    key("End")
                    expect(803, 201, ring)
                    key("Shift+Tab")
                    expect(193, 60, ring)  # Focus tools moves to the left in RTL.
                    key("Tab")
                    expect(803, 201, ring)
                    click(530, 137)  # Move sets the remembered stop.
                    click(530, 170)  # Disabled Erase must leave it alone.
                    key("Ctrl+k")
                    expect(803, 137, ring)
                    continue
                if args.management:
                    click(68, 403)
                    click(769, 171)  # Manage Projects
                    key("Tab")
                    expect(242, 266, ring)
                    capture("manage")
                    key("Tab")
                    key("Return")
                    capture("confirm")
                    expect_cancel_focus(ring)  # Cancel first in the nested confirmation.
                    sample(f"{theme}_nested", seconds)
                    key("Escape")
                    expect(242, 295, ring)  # Back on Remove view.
                    key("Shift+Tab")
                    key("Return")
                    expect(803, 222, ring)  # Projects disabled, now on Archive.
                    capture("return")
                    sample(f"{theme}_return", seconds)
                    key("Delete")
                    expect(803, 116, ring)  # No successor, move back to Inbox.
                    key("Delete")
                    expect(803, 60, ring)   # Restore all is the last live action.
                    key("Return")
                    expect(803, 116, ring)
                    key("Return")
                    key("Shift+Tab")
                    key("Return")
                    expect_cancel_focus(ring)
                    key("Tab")
                    key("Return")
                    expect(803, 116, ring)  # Removed Inbox. Projects took its slot.
                    key("Shift+Tab")
                    expect(803, 60, ring)
                    key("Return")
                    expect(803, 116, ring)
                    continue
                click(68, 379)
                click(254, 152)
                key("Tab")
                expect(245, 236, ring)  # Navigation
                capture("modal")
                sample(f"{theme}_modal", seconds)
                key("Tab")
                expect(245, 305, ring)  # Workspace skips Editing.
                key("Shift+Tab")
                expect(245, 236, ring)
                key("Return")
                expect(577, 176, ring)  # Close in Navigation.
                key("Shift+Tab")
                expect(245, 305, ring)  # Pin group wraps from Close.
                key("Escape")
                expect(245, 236, ring)
                key("Tab")
                key("Return")
                key("Shift+Tab")
                expect(217, 375, ring)  # Back to groups, revealed below the fold.
                sample(f"{theme}_workspace", seconds)
                key("Escape")
                expect(245, 305, ring)
                key("Escape")
                click(223, 288)
                key("Shift+Tab")
                capture("inline")
                expect_inline_focus(351, ring)  # Done
                sample(f"{theme}_inline", seconds)
                key("Tab")
                expect_inline_focus(215, ring)  # Previous
                key("Escape")
                expect_inline_focus(215, ring)  # Browse restored
                key("Return")
                key("Shift+Tab")
                expect_inline_focus(351, ring)
                key("Return")
            return
        if gallery:
            click(68, 121)
        xy = (250, 358) if gallery else (27, 376)
        expect(*xy, start)
        click(*xy)
        expect(*xy, stop)
        sample("running", 2.5, True)
        if not gallery:
            click(359, 34)  # Diagnostics opens the static Devices tab.
            expect(27, 406, stop)
            expect(451, 405, start)
            sample("devices_running", seconds)
            click(211, 101)  # Activity needs live counts again.
            sample("activity_running", 2.5, True)
            click(424, 406)  # Back
            expect(*xy, stop)
        click(*xy)
        expect(*xy, start)
        time.sleep(.85)
        sample("stopped", seconds)


parser = argparse.ArgumentParser()
parser.add_argument("--gallery", type=Path)
parser.add_argument("--overlay", type=Path)
parser.add_argument("--observe", action="store_true", help="record baseline without idle budgets")
parser.add_argument("--seconds", type=float, default=6)
modes = parser.add_mutually_exclusive_group()
modes.add_argument("--drag", type=Path, help="exercise the standalone drag board and capture both themes")
modes.add_argument("--slider", type=Path, help="exercise controlled faders and capture both themes")
modes.add_argument("--readme", type=Path, help="capture the overview and simulated session in both themes")
modes.add_argument("--semantics", type=Path, help="check checkbox, field and status in both themes")
modes.add_argument("--keyboard", type=Path, help="exercise roving focus and shortcuts in both themes")
modes.add_argument("--management", type=Path, help="exercise managed focus return and save captures here")
modes.add_argument("--focus", type=Path, help="exercise the focus gallery and save captures here")
parser.add_argument("--home-only", action="store_true")
args = parser.parse_args()
if (args.drag or args.focus or args.management or args.keyboard or args.semantics or args.readme or args.slider) and (not args.gallery or args.overlay or args.home_only):
    parser.error("Use a capture directory with --gallery only")
if not (args.gallery or args.overlay) or args.seconds < 3:
    parser.error("Pass a release --gallery or --overlay and at least 3 seconds")
for key in ("gallery", "overlay"):
    if path := getattr(args, key):
        check(key, path.resolve(strict=True), args.observe, args.seconds)
