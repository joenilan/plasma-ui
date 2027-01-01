"""Keyboard, pointer and capture smoke test for the isolated desktop example."""
import ctypes as C
import os
from pathlib import Path
import subprocess
import time

from PIL import ImageGrab, ImageChops

if os.getenv("PLASMA_PRIVATE_XVFB") != "1" or os.getenv("WAYLAND_DISPLAY"):
    raise SystemExit("Use scripts/test-desktop on its private display.")

out = Path("build/desktop-check")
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
    sync(0.24)
    shot = ImageGrab.grab(bbox=(0, 0, *size), xdisplay=os.environ["DISPLAY"]).convert("RGB")
    shot.save(out / (name + ".png"))
    return shot


def changed(before, after, box):
    # Require an area wider than a blinking caret or a focus edge.
    diff = ImageChops.difference(before.crop(box), after.crop(box)).getbbox()
    if not diff or diff[2] - diff[0] < 12 or diff[3] - diff[1] < 6:
        raise RuntimeError(f"Missing visual transition in {box}")


def find_window(process):
    for _ in range(100):
        if process.poll() is not None:
            raise RuntimeError("Desktop exited before displaying a window")
        count = C.c_uint()
        windows = C.POINTER(C.c_ulong)()
        parent, origin = C.c_ulong(), C.c_ulong()
        x.XQueryTree(display, root, C.byref(origin), C.byref(parent), C.byref(windows), C.byref(count))
        try:
            for index in range(count.value):
                window = C.c_ulong(windows[index])
                title = C.c_char_p()
                if x.XFetchName(display, window, C.byref(title)):
                    try:
                        if title.value and b"Desktop" in title.value:
                            return window
                    finally:
                        x.XFree(title)
        finally:
            if windows:
                x.XFree(windows)
        sync(0.1)
    raise RuntimeError("No desktop window")


def reader_check():
    import gi
    gi.require_version("Atspi", "2.0")
    from gi.repository import Atspi, GLib
    from atspi.speech import Speech

    def walk(obj):
        yield obj
        for index in range(obj.get_child_count()):
            child = obj.get_child_at_index(index)
            if child:
                yield from walk(child)

    Atspi.init()
    reader = Speech()
    try:
        # The preview button has focus. Tab to Remove and activate it.
        type_keys(["Tab"])
        sync(.45)
        reader.read()
        type_keys(["space"])
        sync(1.1)
        context = GLib.MainContext.default()
        while context.iteration(False):
            pass
        nodes = list(walk(Atspi.get_desktop(0)))
        focused = [n.get_name() for n in nodes if n.get_state_set().contains(Atspi.StateType.FOCUSED)]
        spoken = reader.read()
        print("After removal, AT-SPI focus", focused, "Orca", spoken)
        expected = "Pin 1002, 1 of 9999"
        if expected not in focused or expected not in " ".join(spoken):
            raise RuntimeError("Focus and speech did not follow the surviving message")
        if any("list with" in word.lower() for word in spoken):
            raise RuntimeError("Orca announced the mounted row count as the total")
        if not any(n.get_role() == Atspi.Role.SCROLL_PANE and n.get_name() == "History" for n in nodes):
            raise RuntimeError("Missing named history viewport")
        if any(n.get_name() == "Remove message 1001" for n in nodes):
            raise RuntimeError("Deleted action remained in the reader tree")
        if reader.audio.stat().st_size <= reader.start:
            raise RuntimeError("No audio reached the private reader sink")
    finally:
        reader.log.close()
        Atspi.exit()


def paste_text(value):
    # Tk owns only this private X server's CLIPBOARD. Pump selection requests
    # until the Blood field has had time to receive the UTF-8 data.
    import tkinter
    owner = tkinter.Tk()
    owner.withdraw()
    try:
        owner.clipboard_clear()
        owner.clipboard_append(value)
        owner.update()
        ctrl = x.XKeysymToKeycode(display, x.XStringToKeysym(b"Control_L"))
        xt.XTestFakeKeyEvent(display, ctrl, True, 0)
        key = x.XKeysymToKeycode(display, x.XStringToKeysym(b"v"))
        xt.XTestFakeKeyEvent(display, key, True, 0)
        xt.XTestFakeKeyEvent(display, key, False, 0)
        xt.XTestFakeKeyEvent(display, ctrl, False, 0)
        for _ in range(125):
            sync(.002)
            owner.update()
    finally:
        owner.destroy()


def exercise_files(window):
    # Scratchpad uses its own draft. Nothing is read from the file system.
    click(100, 670)
    click(390, 831)
    type_keys(["Down", "Right"])
    sync(.72)
    wide = capture("art-picker")
    x.XResizeWindow(display, window, 570, 470)
    sync(.38)
    capture("art-picker-small", (570, 470))
    x.XResizeWindow(display, window, 1360, 880)
    sync(.38)
    type_keys(["Return"])
    sync(.78)
    first = capture("image-ready")
    changed(wide, first, (395, 560, 1270, 691))
    click(514, 771)
    paste_text("file:///tmp/Blue hour.png")
    offer = capture("file-offer")
    changed(first, offer, (1030, 706, 1325, 745))
    click(1121, 725)
    sync(.78)
    both = capture("file-pair")
    changed(first, both, (381, 673, 543, 708))
    click(1245, 727)
    moved = capture("file-moved")
    # The composer shadow is slightly stronger on the lower row. Compare
    # the number glyphs independently of that change in the background.
    def file_id(shot, top):
        return shot.crop((376, top, 407, top+30)).convert("L").point(lambda v: 255 if v > 90 else 0)

    before_id = file_id(both, 675)
    if ImageChops.difference(before_id, file_id(moved, 675)).getbbox() is None:
        raise RuntimeError("Duplicate names did not swap by file ID")
    click(1313, 691)
    removed = capture("file-removed")
    if ImageChops.difference(before_id, file_id(removed, 711)).getbbox():
        raise RuntimeError("Removed the wrong duplicate")
    click(390, 831)
    type_keys("night")
    type_keys(["Down", "Return"])
    sync(.83)
    failed = capture("file-failed")
    click(1202, 727)
    sync(.85)
    retried = capture("file-retried")
    changed(failed, retried, (1170, 711, 1234, 740))
    ready = (375, 674, 1234, 706)
    if ImageChops.difference(failed.crop(ready), retried.crop(ready)).getbbox():
        raise RuntimeError("Retry changed the ready neighbor")
    click(514, 771)
    paste_text("/tmp/voice.png")
    click(1229, 726)
    inserted = capture("file-inserted")
    changed(retried, inserted, (383, 759, 649, 789))
    click(1313, 691)
    click(1313, 727)
    click(105, 148)


def exercise_appearance(window):
    # Select the pending generic serif before the host binds its face slot.
    click(121, 722)
    click(458, 240)
    pending = capture("family-pending")
    sync(2.55)
    loaded = capture("family-loaded")
    changed(pending, loaded, (820, 145, 1050, 220))
    # Only the face and availability may change. The requested name stays put.
    same = (824, 342, 950, 368)
    if ImageChops.difference(pending.crop(same), loaded.crop(same)).getbbox():
        raise RuntimeError("Loading a font changed the requested family")
    click(514, 78)
    capture("spectrum")
    size = (570, 470)
    x.XResizeWindow(display, window, *size)
    sync(.35)
    wheel = capture("small-wheel", size)
    strip = (323, 241, 520, 264)
    click(152, 190)
    neutral = capture("wheel-center", size)
    changed(wheel, neutral, strip)
    pixel = neutral.getpixel((395, 250))
    if max(pixel) - min(pixel) > 1:
        raise RuntimeError("Wheel center was not neutral")
    click(29, 370)
    type_keys(["Right"])
    blue = capture("wheel-blue", size)
    changed(wheel, blue, strip)
    if blue.getpixel((395, 250)) != blue.getpixel((64, 370)):
        raise RuntimeError("Keyboard selection missed the second sample")
    click(71, 65)
    capture("small-families", size)
    click(232, 66)
    click(88, 104)
    sync(.7)
    failed = capture("preset-retry", size)
    click(88, 130)
    sync(.7)
    click(88, 130)
    first = capture("preset-first", size)
    changed(failed, first, (48, 118, 235, 144))
    changed(blue, first, strip)
    click(88, 161)
    sync(.7)
    click(88, 183)
    second = capture("preset-second", size)
    changed(first, second, strip)
    changed(first, second, (311, 132, 510, 179))
    changed(first, second, (12, 185, 218, 234))
    x.XResizeWindow(display, window, 1360, 880)
    sync(.35)
    click(105, 148)


def verify_account_tree(revealed):
    if os.getenv("PLASMA_PRIVATE_ATSPI") != "1":
        return
    # A new reader avoids testing a stale, cached accessibility tree.
    result = subprocess.run(["python3", "-B", "-c", """
import gi
gi.require_version("Atspi", "2.0")
from gi.repository import Atspi
def walk(obj):
    print(obj.get_name() or "", obj.get_description() or "")
    for i in range(obj.get_child_count()):
        child = obj.get_child_at_index(i)
        if child:
            walk(child)
Atspi.init()
try:
    walk(Atspi.get_desktop(0))
finally:
    Atspi.exit()
"""], check=True, text=True, stdout=subprocess.PIPE, timeout=4)
    if revealed:
        if "studio@example.org" not in result.stdout:
            raise RuntimeError("Missing explicitly revealed account in AT-SPI")
    elif "Identity hidden" not in result.stdout or "@example.org" in result.stdout:
        raise RuntimeError("Concealed account missing or exposed in AT-SPI")
    print("AT-SPI account presentation verified", "revealed" if revealed else "concealed")


def exercise_route_reader():
    """Start on Microphone → Live after the pointer toggle."""
    from atspi.speech import Speech

    reader = Speech()

    def hear(key, *expected):
        reader.read()
        type_keys([key])
        deadline = time.monotonic() + 2
        spoken = []
        while time.monotonic() < deadline:
            spoken.extend(reader.read())
            if all(word in spoken for word in expected):
                print("Routing", key, spoken)
                return
            sync(.05)
        raise RuntimeError(f"Route announcement after {key}: expected {expected}, heard {spoken}")

    try:
        hear("Tab", "Microphone → Record", "check box not checked.")
        hear("space", "checked")
        hear("space", "not checked")
        for state in ("offline", "online"):
            click(403, 285)  # Disconnect or reconnect Music.
            click(1210, 142)  # Last switch before the Music row.
            if state == "offline":
                hear("Tab", "Voice chat → Live", "check box checked.")
            else:
                hear("Tab", "Music → Live", "check box not checked.")
                hear("Tab", "Music → Record", "check box checked.")
            # Use a fresh client for each snapshot to exclude cached state.
            subprocess.run(["python3", "-B", "scripts/native/atspi/routes.py", state],
                           check=True, timeout=5)
    finally:
        reader.log.close()


def exercise_setup(window):
    size = (570, 470)
    click(120, 770)
    capture("setup-wide")
    x.XResizeWindow(display, window, *size)
    sync(.4)
    empty = capture("wizard", size)
    click(64, 302)
    invalid = capture("wizard-empty", size)
    changed(empty, invalid, (30, 289, 250, 343))
    # Each failed submission puts focus on the first invalid field.
    type_keys("studio")
    click(64, 302)
    type_keys("mix")
    filled = capture("wizard-filled", size)
    changed(empty, filled, (35, 153, 176, 174))
    changed(empty, filled, (35, 219, 176, 239))
    click(64, 302)
    xt.XTestFakeMotionEvent(display, -1, 488, 204, 0)
    sync()
    before = capture("wizard-account", size)
    verify_account_tree(False)
    click(488, 204)
    revealed = capture("wizard-reveal", size)
    verify_account_tree(True)
    click(144, 166)
    xt.XTestFakeMotionEvent(display, -1, 488, 204, 0)
    sync()
    hidden = capture("wizard-hidden", size)
    verify_account_tree(False)
    for box in ((70, 189, 360, 220), (36, 234, 360, 256)):
        changed(before, revealed, box)
        if ImageChops.difference(before.crop(box), hidden.crop(box)).getbbox():
            raise RuntimeError("The account switch did not restore concealed text")
    click(178, 280)
    type_keys("mix")
    type_keys(["Return"])
    question = capture("wizard-question", size)
    type_keys(["space"])
    click(131, 278)
    review = capture("wizard-submit", size)
    changed(question, review, (32, 135, 439, 249))
    click(65, 266)
    changed(review, capture("wizard-completed", size), (32, 123, 490, 290))
    x.XResizeWindow(display, window, 1360, 880)
    sync(.35)
    click(105, 148)


def exercise_window_buttons():
    """The icon buttons show a hover fill and one cyan focus edge."""
    row = (1262, 4, 1356, 38)

    def cyan(shot):
        return sum(1 for r, g, b in shot.crop(row).getdata() if b > 150 and g > 130 and r < 120)

    xt.XTestFakeMotionEvent(display, -1, 700, 500, 0)
    rest = capture("window-buttons")
    xt.XTestFakeMotionEvent(display, -1, 1279, 21, 0)
    changed(rest, capture("window-buttons-hover"), (1264, 6, 1294, 36))
    xt.XTestFakeMotionEvent(display, -1, 700, 500, 0)
    sync()
    if cyan(rest):
        raise RuntimeError("A window button showed focus at rest")
    for _ in range(60):
        type_keys(["Tab"])
        shot = ImageGrab.grab(bbox=(0, 0, 1360, 880), xdisplay=os.environ["DISPLAY"]).convert("RGB")
        if cyan(shot) > 40:
            capture("window-buttons-focus")
            break
    else:
        raise RuntimeError("No window button showed a focus edge")
    click(105, 148)


def exercise(process):
    window = find_window(process)
    sync(1)
    x.XSetInputFocus(display, window, 2, 0)
    exercise_appearance(window)
    exercise_setup(window)
    exercise_files(window)
    exercise_window_buttons()
    home = capture("conversation")
    click(95, 212)
    history = capture("history")
    changed(home, history, (390, 100, 1280, 700))
    click(1318, 95)
    changed(history, capture("pinned"), (1230, 70, 1350, 125))
    click(1160, 95)
    placeholder = capture("loading")
    sync(.7)
    loaded = capture("artwork")
    changed(placeholder, loaded, (365, 167, 596, 271))
    if os.getenv("PLASMA_PRIVATE_ATSPI") == "1":
        reader_check()
    else:
        type_keys(["Tab", "space"])
    removed = capture("removed")
    changed(loaded, removed, (365, 167, 596, 271))
    type_keys(["space"])
    changed(removed, capture("neighbor"), (1230, 70, 1350, 125))
    x.XResizeWindow(display, window, 620, 570)
    capture("history-narrow", (620, 570))
    x.XResizeWindow(display, window, 1360, 880)
    sync(.3)
    click(710, 310, 5)
    original = capture("reading")
    click(1266, 57)
    type_keys("artwork")
    preview = capture("matches")
    changed(original, preview, (420, 43, 1320, 72))
    type_keys(["Down", "Return"])
    sync(1.15)
    jumped = capture("revealed")
    changed(preview, jumped, (360, 750, 1090, 826))  # artwork opens at the bottom
    click(1266, 57)  # save the second result
    type_keys(["Escape"])
    restored = capture("restored")
    rows = (360, 78, 1070, 808)
    if ImageChops.difference(original.crop(rows), restored.crop(rows)).getbbox():
        raise RuntimeError("Clearing the search did not restore the archive")
    click(1115, 57)
    recalled = capture("recalled")
    status = (518, 45, 779, 67)
    if ImageChops.difference(jumped.crop(status), recalled.crop(status)).getbbox():
        raise RuntimeError("Restore search lost the saved result")
    click(100, 615)
    review = capture("review")
    click(472, 196)
    click(500, 240)
    xt.XTestFakeMotionEvent(display, -1, 1230, 78, 0)
    expanded = capture("expanded")
    changed(review, expanded, (430, 227, 860, 480))
    click(1230, 78)
    decision = capture("decision")
    changed(expanded, decision, (432, 138, 859, 228))
    type_keys(["Escape"])
    dismissed = capture("dismissed")
    if ImageChops.difference(expanded.crop((430, 146, 860, 475)), dismissed.crop((430, 146, 860, 475))).getbbox():
        raise RuntimeError("Dismissal changed the review group")
    click(100, 669)
    empty = capture("labels")
    click(600, 137)
    paste_text("mix, bad name, mix")
    capture("pasted")
    type_keys(["Return"])
    entered = capture("entered")
    changed(empty, entered, (434, 147, 1120, 245))
    reader = None
    if os.getenv("PLASMA_PRIVATE_ATSPI") == "1":
        from atspi.speech import Speech
        reader = Speech()
    type_keys(["Up"])
    selected = capture("label-target")
    if reader:
        sync(.8)
        spoken = reader.read()
        try:
            print("Token position", spoken)
            if "mix, 3 of 3" not in " ".join(spoken):
                raise RuntimeError("Missing duplicate label position")
            # Tab from the final token through the draft to the hold button.
            # Check the spoken prompt before confirming any destructive action.
            for key, expected in (("Tab", "Add labels"), ("Tab", "Hold to clear labels"),
                                  ("space", "Confirm clear"), ("Escape", "Hold to clear labels"),
                                  ("Return", "Confirm clear"), ("space", "Add labels")):
                type_keys([key])
                sync(.7)
                spoken = reader.read()
                print("Label confirmation", key, spoken)
                if expected not in " ".join(spoken):
                    raise RuntimeError(f"Missing announcement after {key}: {expected}")
        finally:
            reader.log.close()
        changed(selected, capture("keyboard-cleared"), (441, 161, 845, 218))
        # Restore the same fixture for the deletion and pointer checks.
        paste_text("mix, bad name, mix")
        # Up targets the new list. Wait for its rows before sending that key.
        type_keys(["Return"])
        area = (442, 130, 770, 180)
        for _ in range(40):
            visible = ImageGrab.grab(bbox=area, xdisplay=os.environ["DISPLAY"]).convert("RGB")
            if ImageChops.difference(visible, entered.crop(area)).getbbox() is None:
                break
            sync(.05)
        else:
            raise RuntimeError("Restored labels did not appear")
        type_keys(["Up"])
        selected = capture("label-restored")
    type_keys(["Delete"])
    changed(selected, capture("label-removed"), (434, 190, 1170, 279))
    # Releasing early and leaving the button are both cancellation paths.
    click(491, 260)
    xt.XTestFakeMotionEvent(display, -1, 491, 260, 0)
    xt.XTestFakeButtonEvent(display, 1, True, 0)
    sync(.22)
    xt.XTestFakeMotionEvent(display, -1, 769, 260, 0)
    sync(.9)
    xt.XTestFakeButtonEvent(display, 1, False, 0)
    canceled = capture("clear-canceled")
    xt.XTestFakeMotionEvent(display, -1, 491, 260, 0)
    xt.XTestFakeButtonEvent(display, 1, True, 0)
    sync(.18)
    holding = capture("clearing")
    sync(.68)
    xt.XTestFakeButtonEvent(display, 1, False, 0)
    cleared = capture("labels-cleared")
    changed(canceled, cleared, (441, 161, 845, 218))
    click(99, 326)
    matrix = capture("routing")
    click(563, 144)
    changed(matrix, capture("toggled"), (490, 127, 658, 161))
    if os.getenv("PLASMA_PRIVATE_ATSPI") == "1":
        exercise_route_reader()
    click(99, 383)
    studio = capture("studio")
    # Scrub the label with a captured pointer. Escape rolls back a live preview.
    xt.XTestFakeMotionEvent(display, -1, 476, 449, 0)
    xt.XTestFakeButtonEvent(display, 1, True, 0)
    sync(.1)
    xt.XTestFakeMotionEvent(display, -1, 536, 449, 0)
    gain = capture("scrub")
    changed(studio, gain, (370, 411, 449, 491))
    type_keys(["Escape"])
    xt.XTestFakeButtonEvent(display, 1, False, 0)
    reverted = capture("scrub-reverted")
    knob = (375, 412, 448, 489)
    if ImageChops.difference(studio.crop(knob), reverted.crop(knob)).getbbox():
        raise RuntimeError("Escape left a gain preview applied")
    # Check the waveform itself, independently of the footer button label.
    region = (630, 116, 840, 212)
    previous = studio
    for accent in ("blue", "mint", "amber", "rose", "lilac"):
        click(154, 850)
        current = capture("studio-" + accent)
        changed(previous, current, region)
        previous = current
    if ImageChops.difference(studio.crop(region), previous.crop(region)).getbbox():
        raise RuntimeError("Cycling the five accents did not restore the original waveform")
    click(1175, 74)
    right = capture("right-channel")
    changed(studio, right, (380, 108, 1290, 230))
    click(1250, 74)
    zoomed = capture("zoomed")
    changed(right, zoomed, (380, 108, 1290, 230))
    # The position of the thumbs in full-clip coordinates must not drift.
    if ImageChops.difference(right.crop((390, 291, 1300, 321)),
                             zoomed.crop((390, 291, 1300, 321))).getbbox():
        raise RuntimeError("Zoom shifted the selected region")
    click(104, 436)
    click(422, 154)
    click(422, 182)
    selected_levels = capture("selected-levels")
    click(678, 277)
    mixed = capture("mixed-levels")
    changed(selected_levels, mixed, (380, 306, 845, 375))
    type_keys("41")
    type_keys(["Return"])
    levels = capture("levels-applied")
    for y in (144, 173):
        changed(selected_levels, levels, (548, y, 627, y+20))
    output = (664, 142, 806, 245)
    if ImageChops.difference(selected_levels.crop(output), levels.crop(output)).getbbox():
        raise RuntimeError("Gain edit changed the output column")
    capture("levels")
    click(396, 277)
    changed(levels, capture("editing"), (360, 300, 780, 475))
    click(105, 148)
    click(512, 775)
    type_keys("hello")
    type_keys(["Return"])
    sent = capture("sent")
    # No click between submissions. Losing the editor on submit breaks this.
    type_keys("second")
    working = capture("working")
    changed(sent, working, (370, 756, 890, 807))
    type_keys(["Return"])
    queued = capture("queued")
    changed(working, queued, (400, 564, 1180, 709))
    click(1112, 829)
    capture("picker")
    click(32, 850)
    capture("light")
    click(32, 850)
    x.XResizeWindow(display, window, 620, 570)
    capture("contrast", (620, 570))
    # Switch back to dark and narrow a focused field. No click after returning.
    x.XResizeWindow(display, window, 1360, 880)
    sync(.3)
    click(32, 850)
    click(512, 775)
    type_keys("work")
    x.XResizeWindow(display, window, 620, 570)
    narrow = capture("narrow-draft", (620, 570))
    click(45, 20)
    rail = capture("narrow-threads", (620, 570))
    # The one-pixel guide includes each four-point seam within a group.
    for start, end in ((131, 243), (299, 467)):
        guide = rail.crop((22, start, 23, end))
        if len(guide.getcolors() or []) != 1 or guide.getpixel((0, 0)) == rail.getpixel((21, start)):
            raise AssertionError(f"Missing or broken project guide at {start}")
    if rail.getpixel((22, 245)) != rail.getpixel((21, 245)):
        raise AssertionError("Guide crossed into another project")
    changed(narrow, rail, (30, 95, 560, 360))
    type_keys(["space"])
    resumed = capture("resumed", (620, 570))
    changed(rail, resumed, (30, 95, 560, 360))
    type_keys("bench")
    continued = capture("continued", (620, 570))
    changed(resumed, continued, (30, 448, 295, 492))
    # A real Ctrl+Shift+Return sends the draft immediately while busy.
    modifiers = [x.XKeysymToKeycode(display, x.XStringToKeysym(key))
                 for key in (b"Control_L", b"Shift_L")]
    for code in modifiers:
        xt.XTestFakeKeyEvent(display, code, True, 0)
    type_keys(["Return"])
    for code in reversed(modifiers):
        xt.XTestFakeKeyEvent(display, code, False, 0)
    changed(continued, capture("immediate", (620, 570)), (30, 448, 295, 492))
    click(45, 20)
    x.XResizeWindow(display, window, 1360, 880)
    capture("split-again")
    if process.poll() is not None:
        raise RuntimeError("Desktop exited during test")
    print(f"Private desktop transitions passed. Captures in {out.resolve()}")


with subprocess.Popen(["build/desktop-gallery"]) as process:
    try:
        exercise(process)
    finally:
        process.terminate()
        try:
            process.wait(timeout=4)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
        x.XCloseDisplay(display)
