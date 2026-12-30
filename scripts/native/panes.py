"""Keyboard, pointer and capture smoke test for the isolated document tabs example."""
import ctypes as C
import os
from pathlib import Path
import subprocess
import time

from PIL import ImageGrab

if os.getenv("PLASMA_PRIVATE_XVFB") != "1" or os.getenv("PLASMA_PRIVATE_ATSPI") != "1" or os.getenv("WAYLAND_DISPLAY"):
    raise SystemExit("Use scripts/test-panes on its private display.")

out = Path("build/panes-check")
if os.getenv("PLASMA_STUDIO_APPEARANCE"):
    variant = os.environ["PLASMA_STUDIO_APPEARANCE"]
    if variant not in {f"{m}-{d}" for m in ("dark", "light", "contrast") for d in ("regular", "compact")}:
        raise ValueError("Invalid Studio appearance")
    out = out / variant
    out.mkdir(exist_ok=True)
x = C.CDLL("libX11.so.6")
xt = C.CDLL("libXtst.so.6")
x.XOpenDisplay.restype = C.c_void_p
display = C.c_void_p(x.XOpenDisplay(None))
if not display:
    raise RuntimeError("Cannot open private display")
x.XDefaultRootWindow.restype = C.c_ulong
root = C.c_ulong(x.XDefaultRootWindow(display))
x.XStringToKeysym.restype = C.c_ulong
x.XKeysymToKeycode.restype = C.c_ubyte


def sync(seconds=0.16):
    x.XSync(display, False)
    time.sleep(seconds)


def click(left, top, button=1):
    xt.XTestFakeMotionEvent(display, -1, left, top, 0)
    for pressed in (True, False):
        xt.XTestFakeButtonEvent(display, button, pressed, 0)
    sync()


def type_keys(keys):
    for key in keys:
        code = x.XKeysymToKeycode(display, x.XStringToKeysym(key.encode()))
        if not code:
            raise ValueError(key)
        for pressed in (True, False):
            xt.XTestFakeKeyEvent(display, code, pressed, 0)
    sync()


def capture(name, size=(1360, 880)):
    sync(.33)
    shot = ImageGrab.grab(bbox=(0, 0, *size), xdisplay=os.environ['DISPLAY']).convert("RGB")
    shot.save(out / (name + ".png"))
    return shot


def lookup(name, present=True):
    for _ in range(90):
        if process.poll() is not None:
            raise RuntimeError(f"Early exit {process.returncode}")
        count = C.c_uint()
        windows = C.POINTER(C.c_ulong)()
        parent, origin = C.c_ulong(), C.c_ulong()
        x.XQueryTree(display, root, C.byref(origin), C.byref(parent), C.byref(windows), C.byref(count))
        found = None
        try:
            for i in range(count.value):
                title = C.c_char_p()
                w = C.c_ulong(windows[i])
                if x.XFetchName(display, w, C.byref(title)):
                    try:
                        if title.value and name in title.value:
                            found = w
                            break
                    finally:
                        x.XFree(title)
        finally:
            if windows:
                x.XFree(windows)
        if bool(found) == present:
            return found
        sync(.08)
    raise RuntimeError(f"Window {name} present did not become {present}")


def position(window, left):
    x.XMoveWindow(display, window, left, 0)
    x.XSetInputFocus(display, window, 2, 0)
    sync(.5)


class ClientMessage(C.Structure):
    _fields_ = [('type', C.c_int), ('serial', C.c_ulong), ('send_event', C.c_int), ('display', C.c_void_p),
                ('window', C.c_ulong), ('message_type', C.c_ulong), ('format', C.c_int), ('data', C.c_long * 5),
                ('padding', C.c_long * 16)]


def close(window):
    message = ClientMessage()
    message.type = 33
    message.window = window.value
    message.display = display
    message.message_type = x.XInternAtom(display, b'WM_PROTOCOLS', 0)
    message.format = 32
    message.data[0] = x.XInternAtom(display, b'WM_DELETE_WINDOW', 0)
    x.XSendEvent(display, window, False, 0, C.byref(message))
    sync(.36)


def tree(target=None, bounds=False):
    # A new reader avoids testing a stale, cached accessibility tree.
    result = subprocess.run(["python3", "-B", "-c", """
import gi, sys
target = sys.argv[1]
gi.require_version("Atspi", "2.0")
from gi.repository import Atspi
def walk(obj):
    if sys.argv[2] == "1" and obj.get_component_iface() and obj.get_name() and obj.get_role() not in (
            Atspi.Role.APPLICATION, Atspi.Role.FRAME, Atspi.Role.DESKTOP_FRAME, Atspi.Role.PANEL):
        r = Atspi.Component.get_extents(obj, Atspi.CoordType.WINDOW)
        print("BOUNDS", r.x, r.y, r.width, r.height, obj.get_role_name(), obj.get_name())
    if target and target == obj.get_name() and obj.get_component_iface():
        r = Atspi.Component.get_extents(obj, Atspi.CoordType.WINDOW)
        print("LOCATION", r.x + r.width//2, r.y + r.height//2)
    print(obj.get_role_name(), obj.get_name() or "", obj.get_description() or "", Atspi.Text.get_text(obj, 0, -1) if obj.get_text_iface() else "")
    if obj.get_state_set().contains(Atspi.StateType.FOCUSED):
        print("focused", obj.get_name())
    if obj.get_role() == Atspi.Role.TOGGLE_BUTTON and obj.get_state_set().contains(Atspi.StateType.PRESSED):
        print("pressed", obj.get_name())
    if obj.get_state_set().contains(Atspi.StateType.SELECTED):
        print("selected", obj.get_name())
    if obj.get_role() == Atspi.Role.SLIDER and obj.get_value_iface():
        print("range",obj.get_name(),Atspi.Value.get_current_value(obj))
    if obj.get_role() == Atspi.Role.PAGE_TAB:
        for rel in obj.get_relation_set():
            if rel.get_relation_type() == Atspi.RelationType.CONTROLLER_FOR:
                for j in range(rel.get_n_targets()):
                    panel = rel.get_target(j)
                    for back in panel.get_relation_set():
                        if back.get_relation_type() == Atspi.RelationType.CONTROLLED_BY:
                            for k in range(back.get_n_targets()):
                                if back.get_target(k).get_name() == obj.get_name():
                                    print("linked panel", panel.get_name())
    for i in range(obj.get_child_count()):
        child = obj.get_child_at_index(i)
        if child:
            walk(child)
Atspi.init()
try:
    walk(Atspi.get_desktop(0))
finally:
    Atspi.exit()
""", target or "", "1" if bounds else "0"], check=True, text=True, stdout=subprocess.PIPE, timeout=4)
    return result.stdout


def check(*names):
    # Require the supplied strings in traversal order, including the draft text.
    report = tree()
    rest = report
    for name in names:
        _, found, rest = rest.partition(name)
        if not found:
            raise AssertionError(f"Expected {names} in order, got {report}")


def chord(modifier, key):
    mod = x.XKeysymToKeycode(display, x.XStringToKeysym(modifier))
    xt.XTestFakeKeyEvent(display, mod, True, 0)
    type_keys([key])
    xt.XTestFakeKeyEvent(display, mod, False, 0)
    sync()


def sources():
    home = lookup(b"Documents")
    position(home, 0)
    chord(b"Control_L", "b")
    click(892, 444)
    type_keys(["Up", "Up", "Up"])
    type_keys(["Return"])
    x.XResizeWindow(display, home, 540, 400)
    capture("sources", (540, 400))
    check("focused Find source", "Desk microphone Connected", "Remote guest Signed out", "Studio monitor Unavailable")
    click(140, 118)
    type_keys(["F6"])
    check("Desk microphone Unavailable", "focused Desk microphone", "selected Desk microphone")
    click(487, 346)
    check("button Mute")
    click(140, 118)
    type_keys(["F6"])
    capture("retry-source", (540, 400))
    check("Desk microphone Retrying", "focused Desk microphone", "button Reply")
    reader = None
    if os.getenv("PLASMA_ORCA") == "1":
        from atspi.speech import Speech
        reader = Speech()
    click(486, 115)
    sync(1.0)
    check("Desk microphone Connected", "focused Desk microphone")
    if reader:
        words = reader.read()
        print("Reconnected", words)
        assert sum(word.count("Desk microphone reconnected") for word in words) == 1, words
        reader.log.close()
    click(489, 346)
    check("button Unmute")
    click(423, 346)
    check("button Mute")
    click(130, 171)
    type_keys(["F6"])
    check("Remote guest Configured")
    type_keys(["F6"])
    check("Remote guest Retrying")
    click(359, 346)
    click(489, 172)
    check("Old reply ignored", "Remote guest Configured")
    click(424, 71)
    check("selected Favorites", "Studio monitor Unavailable")
    assert "button Desk microphone" not in tree()
    click(497, 71)
    check("selected Recent", "Remote guest Configured", "Desk microphone Connected")
    click(370, 71)
    click(103, 71)
    type_keys("monitor")
    check("button Studio monitor Unavailable")
    assert "button Desk microphone" not in tree()
    close(home)
    assert process.wait(timeout=4) == 0


def code():
    home = lookup(b"Documents")
    position(home, 0)
    reader = None
    if os.getenv("PLASMA_ORCA") == "1":
        from atspi.speech import Speech
        reader = Speech()
    chord(b"Control_L", "e")
    if reader:
        sync(1.0)
        words = reader.read()
        print("Script entry", words)
        assert any("session code" in word.lower() for word in words), words
        reader.log.close()
    capture("script", (930, 480))
    check("entry Session code", "First line uses shaped glyph positions")
    xs = []
    for byte in [0, 1, 2, 3, 4, 8, 9, 12, 13, 15, 17, 19, 21, 22, 23, 24, 25]:
        if byte:
            type_keys(["Right"])
        shot = ImageGrab.grab(bbox=(0, 0, 255, 110), xdisplay=os.environ["DISPLAY"]).convert("RGB")
        cyan = [x for x in range(38, 250) if shot.getpixel((x, 99))[1] > shot.getpixel((x, 99))[0]+70]
        assert cyan, (byte, xs)
        xs.append(cyan[0])
        click(cyan[0], 104)
        check(f"Byte {byte} ·")
    print("Shaped caret positions", xs)
    assert xs[4]-xs[3] > 0 and xs[5]-xs[4] > xs[1]-xs[0] and xs[10] < xs[9]
    click(52, 70)
    capture("carets", (930, 480))
    click(201, 70)
    check("mic A +", "mic B +", "History 1 of 1")
    click(126, 70)
    capture("rectangle", (930, 480))
    click(201, 70)
    check("bus A +", "bus B +", "bus C", "History 2 of 2", "selected Route buses")
    click(258, 70)
    check("mic A +", "mic B +", "mic C", "History 1 of 2")
    click(315, 70)
    check("History 2 of 2")
    click(42, 342)
    check("History 0 of 2")
    type_keys("x")
    check("History 1 of 1", "selected Typing")
    assert "button Route buses" not in tree()
    click(748, 32)
    click(46, 69)
    check("Session code, line 5, folded")
    click(118, 70)
    check("Session code, line 7")
    click(184, 70)
    type_keys("left")
    click(184, 70)
    check("Document changed")
    click(184, 70)
    click(184, 70)
    check("Warning. Check microphone level", "mic(channel, gain)")
    click(311, 69)
    capture("findings", (930, 480))
    check("Error. Left channel unavailable", "fade(left, right)")
    click(815, 31)
    check("Read only archive, line 1", "Studio archive")
    click(137, 70)
    capture("archive", (930, 480))
    check("Read only archive, line 9", "End of recording", "Byte 666015")
    type_keys("ignored")
    assert "ignored" not in tree()
    close(home)
    assert process.wait(timeout=4) == 0


def project():
    home = lookup(b"Documents")
    position(home, 0)
    chord(b"Control_L", "e")
    reader = None
    if os.getenv("PLASMA_ORCA") == "1":
        from atspi.speech import Speech
        sync(.65)
        reader = Speech()
    click(680, 31)
    sync(.35)
    check("focused Find in project")
    if reader:
        sync(.8)
        words = reader.read()
        print("Project query", words)
        assert any("find in project" in word.lower() for word in words), words
        reader.log.close()
    check("Find in project", "Replace with", "change 1 of 2", "mic left", "bus left")
    click(43, 421)
    click(260, 421)
    type_keys("keep")
    click(897, 151)
    check("change 2 of 2", "selected Incoming")
    click(764, 152)
    click(869, 150)
    capture("project", (930, 480))
    check("change 1 of 2", "Split", "selected Original", "Hunk comment", "keep")
    click(100, 111)
    click(227, 111)
    check("Include file")
    click(160, 111)
    click(751, 31)
    click(888, 69)
    check("Updated 1 · Skipped 1")
    click(826, 31)
    click(754, 31)
    click(744, 69)
    capture("recovery", (930, 480))
    check("take two", "External take 2", "Save blocked")
    click(806, 69)
    check("Draft kept")
    click(744, 69)
    check("Draft saved")
    click(753, 30)
    click(744, 69)
    click(889, 69)
    check("External take 4", "Reloaded from disk")
    click(826, 30)
    click(681, 30)
    click(207, 68)
    click(273, 68)
    check("Remove mix/main", "selected mix/cue", "Mic 1", "Mic 2")
    click(832, 32)
    capture("paths", (930, 480))
    check("Modified", "Remove mix/main", "selected mix/cue", "Added", "Include audio/room", "Include audio/send", "Mic 2")
    close(home)
    assert process.wait(timeout=4) == 0


def console():
    import tkinter
    home = lookup(b"Documents")
    position(home, 0)
    chord(b"Control_L", "e")
    click(606, 31)
    check("entry Terminal", "full width", "mix 🎧 ready", "focused Terminal")
    type_keys("z")
    check("Input · z")
    type_keys(["Page_Up"])
    check("input ready")
    type_keys(["Page_Down"])
    click(56,183)
    chord(b"Shift_L","Right")
    chord(b"Control_L","c")
    capture("terminal",(930,480))
    check("Copied")
    owner = tkinter.Tk()
    owner.withdraw()
    try:
        assert owner.clipboard_get() == "🎧"
        x.XResizeWindow(display,home,540,400)
        capture("terminal-narrow",(540,400))
        check("checking levels","mix 🎧 ready")
        assert "full width" not in tree()
        x.XResizeWindow(display,home,930,480)
        sync(.45)
        click(112,30)
        click(759,65)
        click(91,66)
        type_keys("input")
        click(812,68)
        click(879,68)
        capture("console-log",(930,480))
        check("Resume", "Discarded 1 · Matching 2", "Input muted", "Input lost")
        click(40,178)
        check("Copied")
        assert owner.clipboard_get() == "Error · Input muted"
    finally:
        owner.destroy()
    click(173,28)
    click(148,67)
    reader = None
    if os.getenv("PLASMA_ORCA") == "1":
        from atspi.speech import Speech
        reader = Speech()
    click(59,66)
    click(59,66)
    check("Room tone")
    click(59,66)
    sync(.85)
    if reader:
        words = reader.read()
        print("Final caption",words)
        assert [w for w in words if "Room" in w] == ["Room tone recorded"], words
        reader.log.close()
    click(59,66)
    capture("captions",(930,480))
    check("Regular text","Room tone recorded","Check")
    close(home)
    assert process.wait(timeout=4) == 0


def preview():
    import re
    import sys

    class Attributes(C.Structure):
        _fields_ = [(k, C.c_int) for k in ("x", "y", "width", "height", "border", "depth")] + [
            ("visual", C.c_void_p), ("root", C.c_ulong), ("klass", C.c_int), ("bit", C.c_int),
            ("win", C.c_int), ("backing", C.c_int), ("planes", C.c_ulong), ("pixel", C.c_ulong),
            ("save", C.c_int), ("colormap", C.c_ulong), ("installed", C.c_int), ("map_state", C.c_int),
            ("remaining", C.c_long * 8)]

    def focus():
        current, mode = C.c_ulong(), C.c_int()
        x.XGetInputFocus(display, C.byref(current), C.byref(mode))
        return current.value

    home = lookup(b"Documents")
    position(home, 0)
    chord(b"Control_L", "e")
    click(604, 32)
    click(250, 30)
    sync(.45)
    report = tree()
    match = re.search(r"Socket (\d+)", report)
    assert match, report
    socket = C.c_ulong(int(match.group(1)))
    guest = subprocess.Popen([sys.executable, "-Bu", "examples/desktop/preview.py", match.group(1)],
                             env=dict(os.environ, GDK_BACKEND="x11", NO_AT_BRIDGE="1"),
                             stdout=subprocess.PIPE, text=True)
    try:
        for _ in range(20):
            if "Emulator connected" in tree():
                break
            assert guest.poll() is None
            sync(.15)
        check("Emulator connected")
        assert focus() == home.value
        type_keys(["Tab"])
        check("focused Alerts")
        type_keys(["Tab"])
        check("focused Back")
        type_keys(["Tab"])
        check("focused Focus preview")
        type_keys(["Return"])
        sync(.4)
        child = C.c_ulong(focus())
        assert child.value not in (0, 1, socket.value, home.value)
        assert bounds(child)[2:] == bounds(socket)[2:]
        type_keys("test")
        capture("guest-active", (930,480))
        type_keys(["Tab"])
        sync(.38)
        assert focus() == home.value
        check("focused Details")
        click(74,91)
        sync(.3)
        assert focus() == child.value
        chord(b"Shift_L","Tab")
        sync(.35)
        check("focused Focus preview")
        assert focus() == home.value
        x.XResizeWindow(display,home,540,400)
        capture("guest-small",(540,400))
        assert bounds(child)[2:] == bounds(socket)[2:] and bounds(socket)[2] == 508
        click(150,90)
        capture("guest-dialog",(540,400))
        check("dialog ", "Preview details", "focused Return to preview")
        attrs = Attributes()
        assert x.XGetWindowAttributes(display, socket, C.byref(attrs))
        assert attrs.map_state == 0
        type_keys(["Escape"])
        sync(.4)
        check("focused Details")
        assert x.XGetWindowAttributes(display, socket, C.byref(attrs)) and attrs.map_state == 2
        click(490,28)
        assert guest.wait(timeout=4) == 0
        assert guest.stdout.read().count("Input received") == 4
        check("focused Console")
    finally:
        if guest.poll() is None:
            guest.terminate()
            guest.wait(timeout=4)
    close(home)
    assert process.wait(timeout=4) == 0


def alerts():
    import json
    import select
    import sys

    def read():
        assert select.select([server.stdout], [], [], 4)[0], tree()
        return server.stdout.readline().strip()

    home = lookup(b"Documents")
    position(home, 0)
    server = subprocess.Popen([sys.executable, "-Bu", "scripts/native/notification_service.py"],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    try:
        assert read() == "ready"
        chord(b"Control_L", "e")
        click(605, 32)
        click(317, 30)
        capture("alert-options",(930,480))
        check("selected Quiet","selected Private","Send alert")
        type_keys(["F8"])
        check("System sound allowed")
        type_keys(["F8"])
        check("Sound muted")
        reader = None
        if os.getenv("PLASMA_ORCA") == "1":
            from atspi.speech import Speech
            reader = Speech()
        click(186, 70)
        summary = json.loads(read())
        capture('alert-redacted',(930,480))
        check("Document ready", "Waiting for action")
        assert "Chapters" not in tree() and "Chapters" not in str(summary)
        assert summary[3] == "Document ready" and summary[5] == ["default","Open"] and summary[6]["suppress-sound"]
        if reader:
            words = reader.read()
            reader.log.close()
            assert not any("Chapters" in word for word in words), words
        server.stdin.write("1\n")
        server.stdin.flush()
        sync(.65)
        check("focused Chapters","selected Chapters","Chapter markers")
        capture("alert-open",(930,480))
        chord(b"Control_L", "e")
        click(605, 32)
        click(112, 29)
        click(72, 68)
        type_keys(["F8"])
        check("button Pause")
        click(110, 29)
        type_keys(["F8"])
        check("button Resume")
        click(245,30)
        type_keys(["F8"])
        check("focused Return to preview")
        type_keys(["F8"])
        check("focused Return to preview")
        type_keys(["Escape"])
        check("focused Details")
        click(313,30)
        type_keys(["F8"])
        click(102,68)
        click(180,68)
        normal = json.loads(read())
        assert normal[3] == "Chapters · rehearsal ready" and not normal[6]["suppress-sound"]
        server.stdin.write("1\n")
        server.stdin.flush()
        sync(.35)
        check("Waiting for action")
        click(890,29)
        click(890,29)
        click(407,72)
        type_keys(["Delete"])
        check("Close this tab?")
        type_keys(["Tab","Return"])
        check("page tab list")
        assert "page tab Chapters" not in tree()
        server.stdin.write("2\n")
        server.stdin.flush()
        sync(.65)
        assert "page tab Chapters" not in tree()
        chord(b"Control_L", "e")
        click(605,32)
        click(316,28)
        check("Target unavailable")
    finally:
        server.stdin.close()
        server.wait(timeout=4)
    close(home)
    assert process.wait(timeout=4) == 0


def bounds(window):
    geom = [C.c_ulong(), C.c_int(), C.c_int()] + [C.c_uint() for _ in range(4)]
    x.XGetGeometry(display, window, *[C.byref(i) for i in geom])
    return tuple(v.value for v in geom[1:5])


def compact_without_manager():
    home = lookup(b"Documents")
    position(home, 47)
    click(194, 201)
    type_keys("take")
    chord(b"Control_L", "j")
    sync(.36)
    check("No system tray", "Recording notes", "Unsaved changes", "focused Full window")
    assert bounds(home) == (1424, 12, 344, 168), bounds(home)
    type_keys(["Escape"])
    sync(.32)
    assert bounds(home) == (47, 0, 930, 480), bounds(home)
    type_keys("two")
    check("entry Add a note  taketwo")
    close(home)
    assert process.wait(timeout=4) == 0


def manager():
    # Only on the private X server. Never replace a pre-existing tray.
    selection = x.XInternAtom(display, b"_NET_SYSTEM_TRAY_S0", False)
    assert not x.XGetSelectionOwner(display, selection)
    x.XCreateSimpleWindow.restype = C.c_ulong
    host = C.c_ulong(x.XCreateSimpleWindow(display, root, 1100, 0, 30, 30, 0, 0, 0))
    x.XMapWindow(display, host)
    x.XSetSelectionOwner(display, selection, host, 0)
    sync()
    assert x.XGetSelectionOwner(display, selection) == host.value
    return host


def tray():
    home = lookup(b"Documents")
    position(home, 0)
    message = ClientMessage()
    assert x.XCheckTypedWindowEvent(display, manager_window, 33, C.byref(message))
    assert message.message_type == x.XInternAtom(display, b"_NET_SYSTEM_TRAY_OPCODE", False)
    assert message.format == 32 and message.data[1] == 0
    icon = C.c_ulong(message.data[2])
    x.XReparentWindow(display, icon, manager_window, 4, 4)
    x.XMapWindow(display, icon)
    sync(.35)
    click(1114, 15)
    sync(.45)
    assert bounds(home) == (1424, 12, 344, 168), bounds(home)
    report = tree()
    assert "No system tray" not in report and "button Full window" in report, report
    capture("tray", (1780, 188)).crop((1424, 12, 1768, 180)).save(out / "compact.png")
    click(1490, 148)
    sync(.32)
    assert bounds(home) == (0, 0, 930, 480), bounds(home)
    x.XSetInputFocus(display, icon, 2, 0)
    sync(.18)
    type_keys(["Return"])
    sync(.45)
    assert bounds(home) == (1424, 12, 344, 168), bounds(home)
    type_keys(["Return"])
    sync(.4)
    assert bounds(home) == (0, 0, 930, 480), bounds(home)
    check("focused Add a note")
    x.XDestroyWindow(display, manager_window)
    sync(.2)
    chord(b"Control_L", "j")
    sync(.4)
    check("No system tray", "button Full window")
    type_keys(["Escape"])
    close(home)
    assert process.wait(timeout=4) == 0


def drag_row(x0, y0, x1, y1):
    xt.XTestFakeMotionEvent(display, -1, x0, y0, 0)
    xt.XTestFakeButtonEvent(display, 1, True, 0)
    sync(.1)
    for k in range(1, 6):
        xt.XTestFakeMotionEvent(display, -1, x0 + (x1-x0)*k//5, y0 + (y1-y0)*k//5, 0)
        sync(.05)
    xt.XTestFakeButtonEvent(display, 1, False, 0)
    sync(.28)


def inbox():
    home = lookup(b"Documents")
    position(home, 0)
    chord(b"Control_L", "b")
    click(892, 444)
    type_keys(["Up", "Up"])
    type_keys(["Return"])
    check("Inbox updated", "focused Guest audio received")
    reader = None
    if os.getenv("PLASMA_ORCA") == "1":
        from atspi.speech import Speech
        reader = Speech()
    click(829, 31)
    sync(2.4)
    check("Guest audio received Unread", "Opening lines revised")
    if "label Inbox updated" in tree():
        raise AssertionError("Expired toast still visible")
    if reader:
        words = reader.read()
        print("Batched inbox speech", words)
        for expected in ("Audio source offline", "Inbox updated"):
            assert sum(word.count(expected) for word in words) == 1, words
        assert not any("refreshing" in word for word in words), words
    drag_row(400, 81, 180, 81)
    check("focused Mark read", "button Clear Studio")
    capture("swipe", (930, 480))
    type_keys(["Return"])
    check("Guest audio received Read", "focused Guest audio received")
    drag_row(222, 201, 220, 152)
    check("focused Opening lines revised", "Transcript approved")
    if "button Clear Studio" in tree():
        raise AssertionError("Vertical drag opened row actions")
    chord(b"Shift_L", "F10")
    check("focused Mark read", "button Clear Script")
    type_keys(["Escape"])
    click(859, 81)
    check("focused Mark read", "button Clear Script")
    type_keys(["Tab"])
    if reader:
        sync(.35)
        reader.read()
    type_keys(["Return"])
    check("focused Mix review ready", "Microphone check", "Master export ready")
    if "Opening lines revised" in tree():
        raise AssertionError("Dismissed group retained")
    if reader:
        sync(.55)
        words = reader.read()
        print("Group dismissal", words)
        assert sum(word.count("Mix review ready") for word in words) == 1, words
        assert not any("Inbox updated" in word for word in words), words
        reader.log.close()
    x.XResizeWindow(display, home, 540, 400)
    sync(.35)
    click(148, 367)
    type_keys("1234567890123")
    click(161, 324)
    check("selected Script", "Over limit by 1", "entry Local reply  1234567890123")
    capture("inbox-limit", (540, 400))
    click(480, 367)
    check("entry Local reply  1234567890123")
    click(102, 324)
    click(480, 367)
    check("button Edit queued")
    click(161, 324)
    click(122, 367)
    type_keys("ready")
    click(480, 367)
    click(102, 324)
    click(480, 367)
    check("selected Studio", "entry Local reply  1234567890123")
    close(home)
    if process.wait(timeout=4) != 0:
        raise RuntimeError("Unexpected exit status")


def document_board():
    home = lookup(b"Documents")
    position(home, 0)
    click(154, 201)
    type_keys("keep")
    chord(b"Control_L", "b")
    capture("board", (930, 480))
    order = ("button Outline", "button Notes", "button Mixdown", "button Chapters", "button Transcript",
             "button Clips", "button Credits")
    check("All documents, page 1 of 3", "Script, page 2 of 3", "Production, page 3 of 3", *order)
    check("focused Outline")
    reader = None
    if os.getenv("PLASMA_ORCA") == "1":
        from atspi.speech import Speech
        reader = Speech()
    type_keys(["Right"])
    check("focused Notes")
    type_keys(["Right"])
    check("focused Chapters")
    if reader:
        sync(.7)
        words = reader.read()
        print("Board navigation", words)
        assert "Chapters" in " ".join(words), words
    type_keys(["Escape"])
    type_keys("this")
    check("entry Add a note  keepthis")
    chord(b"Control_L", "b")
    check("focused Chapters")
    click(820, 32)
    check("button Next Start with the episode structure.")
    type_keys(["Return"])
    check("button Next Keep notes here during recording.")
    capture("tour-wide", (930, 480))
    x.XResizeWindow(display, home, 540, 400)
    sync(.35)
    capture("tour", (540, 400))
    check("button Next Keep notes here during recording.")
    type_keys(["Escape"])
    check("focused Tour", *order)
    type_keys(["Tab", "Tab", "Tab", "Tab"])
    check("focused Chapters")
    capture("board-small", (540, 400))
    click(341, 31)
    type_keys(["Home"])
    check("focused All documents, page 1 of 3")
    if reader:
        reader.read()
    type_keys(["Right"])
    check("focused Script, page 2 of 3", "selected Script, page 2 of 3")
    check("label Script", "button Outline", "button Chapters", "button Transcript")
    if "button Notes" in tree():
        raise AssertionError("Page did not change")
    if reader:
        sync(.7)
        words = reader.read()
        print("Board page", words)
        assert "Script" in " ".join(words), words
        reader.log.close()
    type_keys(["End"])
    check("label Production", "button Notes", "button Clips", "button Credits")
    click(504, 364)
    check("button Change theme", "focused Change theme", "button All documents", "button Back to editor")
    type_keys(["Up"])
    check("focused All documents\n")
    capture("actions", (540, 400))
    type_keys(["Escape"])
    check("focused Board actions")
    type_keys(["Return"])
    click(45, 87)
    check("label Production", "focused Board actions")
    type_keys(["Return"])
    type_keys(["Down"])
    type_keys(["Return"])
    check("button Board", "entry Add a note  keepthis")
    x.XResizeWindow(display, home, 930, 480)
    sync(.28)
    click(830, 29)
    capture("board-vector", (1163, 600))
    check("button Board", "button 125%")
    close(home)
    if process.wait(timeout=4) != 0:
        raise RuntimeError("Unexpected exit status")


def quick_open():
    home = lookup(b"Documents")
    position(home, 0)
    click(154, 201)
    type_keys("take")
    chord(b"Control_L", "p")
    capture("quick", (930, 480))
    check("Files", "Views", "Commands")
    type_keys(["Return"])
    capture("files", (930, 480))
    check("Outline.md", "Notes.md", "Chapters.md")
    type_keys("cre")
    capture("filtered", (930, 480))
    check("Credits.md")
    type_keys(["Escape"])
    type_keys("two")
    check("entry Add a note  taketwo")
    chord(b"Control_L", "p")
    type_keys("save")
    sync(.28)
    type_keys(["Return"])
    check("page tab Notes Saved", "entry Add a note  taketwo")
    chord(b"Control_L", "p")
    type_keys(["Down"])
    type_keys(["Return"])
    check("Editor only", "Editor and waveform", "All tabs")
    type_keys(["Return"])
    capture("quiet", (930, 480))
    if "image Episode excerpt" in tree():
        raise AssertionError("Editor only left waveform visible")
    chord(b"Control_L", "p")
    type_keys("credit")
    sync(.28)
    type_keys(["Return"])
    type_keys("names")
    check("heading Credits", "entry Add a note  names")
    close(home)
    if process.wait(timeout=4) != 0:
        raise RuntimeError("Unexpected exit status")


def lifecycle():
    home = lookup(b"Documents")
    position(home, 0)
    sync(.55)
    capture("start", (930, 480))
    click(154, 201)
    type_keys("studio")
    capture("typed", (930, 480))
    click(149, 241)
    other = lookup(b"Detached")
    position(other, 950)
    type_keys("memo")
    capture("two", (1530, 480))
    check("heading Episode structure", "frame Plasma UI for Blood · Detached", "heading Recording notes", "entry Add a note  studiomemo")
    click(1430, 32)
    sync(.38)
    scaled = capture("scale", (1675, 514))
    # On the dark fixture the focused tab has a cyan edge at y=56.
    # A second outer ring leaked above it and behind the next tab.
    if any(high > 50 for _, high in scaled.crop((13, 51, 185, 56)).getextrema()):
        raise AssertionError("Focus escaped the tab strip")
    r, g, b = scaled.getpixel((80, 56))
    if not (g > r + 60 and b > r + 60):
        raise AssertionError("Missing focus border")
    geom = [C.c_ulong(), C.c_int(), C.c_int()] + [C.c_uint() for _ in range(4)]
    x.XGetGeometry(display, other, *[C.byref(i) for i in geom])
    assert (geom[3].value, geom[4].value) == (725, 513)
    check("frame Plasma UI for Blood · Detached", "button 125%", "studiomemo")
    close(other)
    lookup(b"Detached", False)
    x.XSetInputFocus(display, home, 2, 0)
    sync()
    type_keys("home")
    capture("returned", (930, 480))
    check("page tab list", "page tab • Outline", "page tab Notes * Unsaved", "linked panel Notes", "page tab Chapters", "entry Add a note  studiomemohome")
    click(144, 243)
    temporary = lookup(b"Detached")
    position(temporary, 950)
    click(1357, 30)
    lookup(b"Detached", False)
    x.XSetInputFocus(display, home, 2, 0)
    sync()
    check("linked panel Notes", "entry Add a note  studiomemohome")
    click(144, 243)
    child = lookup(b"Detached")
    position(child, 950)
    type_keys("track")
    close(home)
    lookup(b"Detached", False)
    replacement = lookup(b"Documents")
    if replacement.value != child.value:
        raise RuntimeError("Wrong survivor")
    type_keys("next")
    capture("promoted", (1530, 470))
    check("frame Plasma UI for Blood · Documents", "heading Recording notes", "entry Add a note  studiomemohometracknext")
    chord(b"Control_L", "s")
    check("page tab Notes Saved", "heading Recording notes", "label Saved", "studiomemohometracknext")
    close(replacement)
    if process.wait(timeout=4) != 0:
        raise RuntimeError("Unexpected exit status")


def tabs():
    home = lookup(b"Documents")
    position(home, 0)
    click(150, 203)
    type_keys("cut")
    click(204, 72, 2)
    capture("closing", (930, 335))
    check("Discard unsaved changes?", "button Cancel", "button Discard")
    type_keys(["Escape"])
    capture("canceled", (930, 345))
    xt.XTestFakeMotionEvent(display, -1, 204, 72, 0)
    xt.XTestFakeButtonEvent(display, 1, True, 0)
    sync(.1)
    xt.XTestFakeMotionEvent(display, -1, 365, 72, 0)
    sync(.13)
    xt.XTestFakeButtonEvent(display, 1, False, 0)
    capture("moved", (930, 345))
    check("page tab Chapters", "page tab Notes *", "entry Add a note  cut")
    chord(b"Alt_L", "Left")
    check("page tab Notes *", "page tab Chapters")
    click(93, 240)
    check("• Notes * Pinned, unsaved changes", "button Unpin")
    capture("pinned", (930, 345))
    x.XResizeWindow(display, home, 550, 400)
    sync(.26)
    click(498, 74)
    capture("list", (550, 400))
    check("button Credits")
    click(54, 253)
    capture("hidden", (550, 400))
    check("heading Credits")
    close(home)
    if process.wait(timeout=4) != 0:
        raise RuntimeError("Unexpected exit status")


if os.getenv("PLASMA_WORKBENCH"):
    exec(compile(Path("scripts/native/workbench.py").read_text(), "scripts/native/workbench.py", "exec"))
    exercises = workbench
else:
    exercises = (tabs, lifecycle, quick_open, document_board, inbox, sources, code, project, console, preview, alerts, compact_without_manager, tray)

failed = []
try:
    for exercise in exercises:
        if exercise == tray:
            manager_window = manager()
        with subprocess.Popen(["build/panes-gallery"]) as process:
            try:
                exercise()
                print(exercise.__name__, "passed")
            except Exception:
                if not os.getenv("PLASMA_WORKBENCH"):
                    raise
                import sys
                sys.excepthook(*sys.exc_info())
                capture("failed-" + exercise.__name__, (930,480))
                failed.append(exercise.__name__)
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=4)
                    except subprocess.TimeoutExpired:
                        process.kill()
finally:
    x.XCloseDisplay(display)
if failed:
    raise AssertionError(f"Failed tools {failed}")
print("Passed", len(exercises), "private window exercises.")
