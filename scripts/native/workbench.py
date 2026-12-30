"""Private Documents window tools, using panes.py's XTest and AT-SPI helpers."""
from atspi.speech import Speech


def point(name, index=0):
    report = tree(name)
    coords = [line.split()[1:] for line in report.splitlines() if line.startswith("LOCATION ")]
    assert len(coords) > index, (name, report)
    return tuple(map(int, coords[index]))


def press(name, index=0):
    click(*point(name, index))


def open_tool(name):
    home = lookup(b"Documents")
    position(home, 0)
    chord(b"Control_L", "g")
    check("STUDIO TOOLS", "focused Channel grid")
    labels = {"tracks": "Channel grid", "schedule": "Schedule", "insights": "Insights",
              "rules": "Rules and presets", "events": "Timeline and goals", "operations": "Control room",
              "settings": "Preferences", "broadcast": "Control desk", "transport": "Clip timeline",
              "artwork": "Artwork", "design": "Overlay designer", "patch": "Layers and routing"}
    press(labels[name])
    return home


def tracks():
    home = open_tool("tracks")
    check("Studio", "Level 1, collapsed")
    reader = Speech()
    type_keys(["Return"])
    sync(.4)
    type_keys(["Down"])
    sync(.8)
    words = reader.read()
    reader.log.close()
    assert any("Mic A" in w for w in words) and any("Level 2" in w for w in words), words
    print("grid speech", words)
    check("Level 1, expanded", "Mic A", "Level 2, collapsed", "focused")
    type_keys(["Return"])
    check("Input 1", "Voice")
    capture("tracks", (930,480))
    press("Channel")
    check("Guitar", "Mic A", "Input 1")
    press("▾ Mic A")
    assert "Input 1" not in tree()
    press("Gain 0–100")
    type_keys(["7","1"])
    press("Stage")
    press("▸ Mic B")
    press("Gain 0–100")
    chord(b"Control_L","a")
    type_keys(["1","0","1"])
    press("Stage")
    check("2 staged","Error")
    press("Gain 0–100")
    chord(b"Control_L","a")
    type_keys(["2","5"])
    press("Stage")
    press("Apply batch")
    check("Mic A","71","Mic B","25","Reject batch")
    capture("tracks-batch",(930,480))
    press("Reject batch")
    check("Mic A","42","Mic B","50","Rolled back")
    press("Swap")
    press("Widen")
    press("Save layout")
    press("Swap")
    press("Restore")
    check("Channel","Bus","Gain")
    press("Filter channels")
    type_keys(["m","i","c"])
    press("Filter bus")
    type_keys(["m"])
    report = tree()
    assert "Mic A" in report and "Mic B" not in report and "Guitar" not in report, report
    press("▸ Mic A")
    type_keys(["Left"])
    check("Level 1, collapsed","focused")
    type_keys(["Escape"])
    check("focused Channel grid")
    close(home)


def rules():
    home = open_tool("rules")
    press("Learn")
    press("Control 2 (in use)")
    check("Saved: Control 1","Control already assigned")
    type_keys(["Escape"])
    check("Capture canceled")
    press("Learn")
    press("Control 3")
    check("Saved: Control 3")
    press("Above")
    press("Range: 10 to 20")
    press("Between")
    press("Above")
    chord(b"Alt_L","Down")
    check("Rule 202","Rule 101","focused Between","Minimum must")
    press("Broadcast")
    press("Gain: 75")
    press("Mix: 25")
    check("Gain: 60 (override)", "Mix: 60 (override)")
    capture("rules",(930,480))
    press("Restore group")
    check("Parameters restored","Gain: 75","Mix: 25")
    close(home)


def schedule():
    home = open_tool("schedule")
    check("focused US dates", "November 3, 2024", "America/New_York", "Ambiguous", "selected Sunday")
    type_keys(["Return", "Tab"])
    check("UK dates", "focused Local time, hour", "3 November 2024", "Ambiguous")
    type_keys(["Up"])
    check("3 November 2024", "America/New_York", "Unavailable", "maintenance")
    capture("schedule-zone", (930, 480))
    type_keys(["Up", "Tab", "Tab", "Tab"])
    check("Available", "focused Monday")
    type_keys(["Return"])
    check("selected Monday", "selected Sunday", "NEXT OCCURRENCES",
          "4 November 2024 at 03:30", "10 November 2024 at 03:30", "studio closed")
    capture("schedule-week", (930, 480))
    type_keys(["Tab"] * 9)
    check("focused Skip date")
    type_keys(["Return"])
    check("selected Monday", "selected Sunday", "focused Restore date", "NEXT OCCURRENCES",
          "4 November 2024 at 03:30", "11 November 2024 at 03:30", "17 November 2024 at 03:30")
    type_keys(["Return"])
    check("focused Skip date", "NEXT OCCURRENCES", "10 November 2024 at 03:30", "studio closed")
    type_keys(["Escape"])
    close(home)
    assert process.wait(timeout=4) == 0


def insights():
    home = open_tool("insights")
    check("12:00–12:08", "Current 7", "Up 3", "focused Interval start", "Interval end")
    type_keys(["Right", "Right", "Tab", "Left"])
    check("12:02–12:07", "Current unavailable", "focused Interval end")
    type_keys(["Tab", "Return"])
    check("12:04–12:08", "Down 2")
    type_keys(["Tab", "Tab", "Return"])
    check("12:04–12:08", "focused Reset", "12:09 added")
    type_keys(["Return"])
    check("12:00–12:09", "Current 10")
    drag_row(24, 72, 133, 72)
    check("12:02–12:09", "Up 10")
    click(400, 145)
    check("Cursor 12:05", "Nearest 9 at 12:04", "Guest", "Cursor 12:05", "Nearest 1 at 12:05")
    type_keys(["Tab", "Left"])
    check("Cursor 12:04", "Nearest 9 at 12:04", "Guest", "Cursor 12:04", "Nearest 6 at 12:03")
    capture("insights", (930, 480))
    type_keys(["Tab", "Right"])
    check("Desk, 12:02, 0, normal", "focused 0")
    type_keys(["Down"])
    check("Guest, 12:02, missing", "focused —")
    type_keys(["Right", "Right"])
    check("Guest, 12:06, 8, high", "focused 8 !")
    type_keys(["Escape"])
    assert "Desk history" not in tree()
    close(home)
    assert process.wait(timeout=4) == 0


def events():
    home = open_tool("events")
    type_keys(["Return"])
    check("Failure · monitor", "Mix ready")
    type_keys(["Return"])
    check("focused 10:00   Failure")
    press("Previous failure")
    check("focused 09:05   Failure")
    press("Silver sessions")
    chord(b"Control_L", "a")
    type_keys(["2","0"])
    press("Save goal")
    check("Choose a whole")
    press("Silver sessions")
    chord(b"Control_L", "a")
    type_keys(["1","5"])
    press("Save goal")
    check("15 sessions · Silver earned")
    press("Setup")
    type_keys(["Down","Down","Down"])
    check("selected Mix", "Check each channel")
    press("Expand setup")
    check("selected Mix", "Collapse setup", "Check each channel")
    capture("timeline",(930,480))
    press("Export")
    check("selected Export","Set the filename")
    click(*point("Set the filename."), 4)
    check("selected Mix")
    close(home)


def operations():
    home = open_tool("operations")
    check("2 of 3 complete", "focused Retry guest audio", "Blocked · no input")
    reader = Speech()
    type_keys(["Return"])
    press("Complete retry")
    sync(.8)
    words = reader.read()
    reader.log.close()
    print("Single retry",words)
    assert sum("Guest audio recovered" in word for word in words) == 1, words
    check("3 of 3 complete","focused Guest audio complete")
    for name in ["Check for updates","Receive version","Download","Receive half","Cancel download"]:
        press(name)
    check("Studio 1.1","Canceled")
    for name in ["Retry download","Network error","Retry download","Receive half","Finish download"]:
        press(name)
    check("Ready to restart")
    press("Join call")
    press("Mute guest")
    check("Sam · Guest · Muted", "Unmute guest")
    press("Leave call")
    check("Sam · Offline","Sam left")
    assert "Unmute guest" not in tree()
    press("Connect mic")
    press("Go live")
    press("Advance")
    check("2 seconds","Abort")
    capture("operations",(930,480))
    press("Abort")
    check("Cleaning up")
    press("Finish cleanup")
    check("Cleanup complete","Go live")
    close(home)


def settings():
    home = open_tool("settings")
    type_keys(list("mic"))
    check("Input device", "Noise reduction")
    press("Noise reduction")
    check("Processing", "Requires input device")
    press("Enable")
    press("Enable")
    type_keys(["Escape"])
    check("mic","focused Noise reduction")
    press("Search sections, keywords or dependencies")
    chord(b"Control_L","a")
    type_keys(list("theme"))
    press("Color preview")
    press("Preview light")
    before = capture("preview-light",(930,480))
    check("Light preview")
    press("Preview contrast")
    check("Contrast preview")
    press("Cancel preview")
    check("focused Preview light", "Current theme")
    after = capture("preview-canceled",(930,480))
    assert before.getpixel((24,158)) != after.getpixel((24,158))
    assert before.getpixel((6,6)) == after.getpixel((6,6))
    close(home)


def broadcast():
    home = open_tool("broadcast")
    check("focused Desk gain")
    type_keys(["Up"])
    check("51 percent")
    # Keep a real pointer captured while external state supersedes the fader.
    x0, y0 = point("Desk gain")
    xt.XTestFakeMotionEvent(display, -1, x0, y0, 0)
    xt.XTestFakeButtonEvent(display, 1, True, 0)
    sync()
    type_keys(["F6"])
    xt.XTestFakeMotionEvent(display, -1, x0, y0+49, 0)
    xt.XTestFakeButtonEvent(display, 1, False, 0)
    sync()
    check("80 percent")
    press("Mute")
    check("Unmute")
    press("Take")
    press("Prepare")
    press("Take")
    press("Late reply")
    check("Preview Slides","Live Desk","Pending")
    press("Confirm take")
    check("Live Slides")
    press("Resume")
    press("2× speed")
    press("+1 s")
    check("1 s elapsed","Start with the desk.")
    press("Pause")
    press("Channel cue")
    press("Larger")
    press("+30 s")
    press("Countdown")
    x.XResizeWindow(display,home,850,465)
    sync()
    check("59 s remaining","Check both channels.")
    press("Resume")
    press("+30 s")
    check("29 s remaining","End of script.")
    press("Next outcome")
    check("Outcome · News")
    capture("broadcast",(850,465))
    close(home)


def transport():
    home = open_tool("transport")
    check("20 s", "40 s buffered")
    press("Playback update")
    check("25 s", "50 s buffered")
    press("Scrub")
    type_keys(["Right"])
    check("Seek pending")
    press("Reject seek")
    check("25 s", "Seek rejected")
    press("Scrub")
    type_keys(["Right"])
    press("Accept seek")
    check("35 s", "50 s buffered")
    press("Zoom in")
    check("Zoom out", "35 s")
    # Advance both trims and a keyframe using the keyboard.
    for label, x0, key, expected in [("Video in",140,"Right",5),("Audio out",890,"Left",55),("Audio marker",640,"Right",45)]:
        click(x0, point(label)[1])
        type_keys([key])
        check(f"focused {label}", f"range {label} {expected}.0")
    capture("clips",(930,480))
    press("Library")
    press("Reverse order")
    press("Load artwork")
    check("Live feed","Field notes","selected City lights")
    capture("library",(930,480))
    press("City lights")
    check("35 s")
    press("Library")
    press("Live feed")
    check("Duration unknown", "seeking unavailable")
    close(home)


def artwork():
    home = open_tool("artwork")
    check("focused Fit","16 × 9 px","2400%")
    first = capture("artwork",(930,480))
    # From Fit, past the other tools, to the picture. Its edge must show.
    type_keys(["Tab"]*5)
    check("focused Artwork inspector")
    ring = capture("artwork-focus",(930,480))
    long = [y for y in range(480) if sum(1 for x in range(930)
            if (lambda c: c[2] > 150 and c[1] > 130 and c[0] < 120)(ring.getpixel((x,y)))) > 400]
    assert len(long) >= 2, ("no focus edge around the picture",long)
    assert first.getpixel((355,260)) != first.getpixel((355,90)), "missing bottom row"
    click(350,180,4)
    check("3000%")
    drag_row(340,180,380,190)
    type_keys(["Right"])
    pan = capture("artwork-pan",(930,480))
    assert first.crop((310,90,450,245)).tobytes() != pan.crop((310,90,450,245)).tobytes()
    press("Actual")
    check("100%")
    press("Fit")
    check("2644%")
    press("Before visible")
    type_keys(["Right"])
    check("51 percent")
    x0,y0 = point("Before visible")
    drag_row(x0,y0,x0+100,y0)
    assert "51 percent" not in tree()
    press("Hide after")
    check("After unavailable")
    press("Copy PNG")
    sync(.35)
    check("PNG copied")
    import sys
    client = """
import gi,sys
gi.require_version("Gtk","3.0")
from gi.repository import Gtk,Gdk,GdkPixbuf
c = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
mode = sys.argv[1]
if mode == "read":
    assert c.wait_is_target_available(Gdk.Atom.intern("image/png",False))
    i = c.wait_for_image()
    assert (i.get_width(),i.get_height()) == (16,9)
    assert len(set(i.get_pixels())) > 5
    sys.exit(0)
if mode == "text":
    c.set_text("no bitmap",-1)
else:
    i = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB,True,8,int(mode),4)
    i.fill(0x116699ff)
    c.set_image(i)
Gdk.flush()
print("ready",flush=True)
Gtk.main()
"""
    command = [sys.executable,"-Bu","-c",client]
    subprocess.run(command+["read"],check=True,timeout=6)
    for kind,status in [("6","PNG received"),("17","Image too large"),("text","Unsupported image")]:
        with subprocess.Popen(command+[kind],stdout=subprocess.PIPE,text=True) as provider:
            try:
                import select
                assert select.select([provider.stdout],[],[],4)[0] and provider.stdout.readline().strip()=="ready"
                press("Paste PNG")
                sync(.5)
                check("6 × 4 px",status)
                shot = capture("clipboard-"+kind,(930,480))
                assert shot.getpixel((465,175)) == (17,102,153), shot.getpixel((465,175))
            finally:
                provider.terminate()
    close(home)


def design():
    home = open_tool("design")
    check("Object transform","160 × 80")
    capture("design",(930,480))
    x0,y0 = point("Object transform")
    drag_row(x0,y0,x0+33,y0+15)
    check("Center 32, 16")
    press("Frame")
    check("198%")
    press("Reset")
    drag_row(x0+80,y0,x0+100,y0)
    check("180 × 80")
    press("Lock ratio")
    press("Crop")
    drag_row(x0-80,y0,x0-62,y0)
    check("162 × 72")
    press("Reset")
    drag_row(x0,y0-62,x0+62,y0)
    check("90°")
    press("Right")
    press("Save")
    press("Down")
    press("16:9")
    press("Restore")
    check("1440 × 1080","Label 120, 40")
    x1,y1 = point("Overlay label")
    click(x1-43,y1)
    type_keys(["x"])
    report = tree()
    label = next(line for line in report.splitlines() if line.startswith("entry Overlay label"))
    assert "x" in label and not label.endswith("x") and "xStudio" not in label, label
    type_keys(["Escape"])
    check("Overlay label","Studio","Undo 0")
    press("Overlay label")
    chord(b"Control_L","a")
    type_keys(list("signal"))
    press("Commit")
    check("Overlay label","signal","Undo 1")
    capture("design-label",(930,480))
    press("Undo")
    check("Overlay label","Studio","Undo 0")
    close(home)


def patch():
    home = open_tool("patch")
    check("focused Caption")
    chord(b"Alt_L","Down")
    check("button Sticker", "focused Caption", "Layer moved")
    press("To root")
    press("In foreground")
    press("Foreground")
    press("In caption")
    check("focused Foreground", "circular hierarchy")
    press("Lock")
    press("Hide")
    check("focused Foreground","Hidden","Locked","button Sticker","Hidden","Locked")
    press("Unlock")
    press("Show")
    press("Microphone")
    check("focused Master audio","Preview · microphone to master")
    capture("routing-preview",(930,480))
    press("Monitor video")
    check("Incompatible")
    press("Microphone")
    press("Remove master")
    check("Offline","Master disconnected")
    press("Restore master")
    type_keys(["Return"])
    check("focused Master audio","Preview · microphone")
    type_keys(["Return"])
    check("Connected · microphone")
    press("Undo route")
    check("Route removed")
    press("Microphone")
    press("Master audio")
    check("Connected · microphone")
    capture("patch",(930,480))
    close(home)


def choose_appearance(mode, density):
    # Ctrl+G starts on the first tool. Traverse the header as a keyboard user.
    check("focused Channel grid")
    for _ in range(3):
        chord(b"Shift_L", "Tab")
    check("focused Theme · Dark")
    for _ in range(("Dark", "Light", "High contrast").index(mode)):
        type_keys(["space"])
    check("focused Theme · " + mode)
    type_keys(["Tab"])
    check("focused Density · Regular")
    if density == "Compact":
        type_keys(["space"])
        check("focused Density · Compact")
    type_keys(["Tab", "Tab"])
    check("focused Channel grid")


def focus_edge(shot, boxes, target, mode):
    # At 1x check the painted edge of the actual AT-SPI target. A focus
    # announcement alone can pass even when a clipped stack hides its ring.
    match = next(box for box in boxes if box.endswith(target))
    left, top, width, _ = map(int, match.split()[1:5])
    ink = (0, 108, 121) if mode == "Light" else (0, 229, 255)
    painted = sum(shot.getpixel((x, top)) == ink for x in range(left, left + width))
    return painted > width / 2


def check_appearance(name, shot, boxes, mode, density):
    background = {"Dark": (11, 11, 11), "Light": (244, 245, 247), "High contrast": (0, 0, 0)}
    assert shot.getpixel((2, 2)) == background[mode], (name, shot.getpixel((2, 2)))
    for box in boxes:
        left, top, width, height = map(int, box.split()[1:5])
        if box.split()[5] == "button":
            assert min(width, height) >= 24, (name, box)
    targets = {"menu": "button Channel grid", "tracks": "button ▸ Studio",
               "heatmap": "button 8 !", "design": "image Object transform"}
    if name in targets:
        assert focus_edge(shot, boxes, targets[name], mode), (mode, density, name)
    if name == "menu":
        tile = next(b for b in boxes if b.endswith("button Channel grid"))
        assert int(tile.split()[4]) == (30 if density == "Compact" else 38), tile
    if name == "preflight":
        launch = next(b for b in boxes if b.endswith("button Go live"))
        x, y, w, h = map(int, launch.split()[1:5])
        accent = {"Dark": (169, 156, 244), "Light": (98, 76, 202), "High contrast": (199, 186, 255)}
        assert shot.getpixel((x + 6, y + h // 2)) == accent[mode], (mode, launch)
    if name == "expanded":
        # An unspecified button fill can render near-black even on light
        # surfaces. Check inside the unselected leaf, clear of its label.
        leaf = next(b for b in boxes if b.endswith("button ▸ Mic B"))
        x, y, w, h = map(int, leaf.split()[1:5])
        assert shot.getpixel((x + w - 8, y + h // 2)) == background[mode], (mode, leaf)
    if name == "heatmap":
        highs = [b for b in boxes if b.endswith("button 8 !")]
        assert len(highs) == 1, highs
        assert int(highs[0].split()[4]) == (24 if density == "Compact" else 28), highs


def narrow():
    """Follow keyboard focus through all tools at the minimum Documents size."""
    size = (540, 400)
    home = lookup(b"Documents")
    position(home, 0)
    x.XResizeWindow(display, home, *size)
    sync(.35)
    chord(b"Control_L", "g")
    variant = os.getenv("PLASMA_STUDIO_APPEARANCE", "dark-regular")
    theme, spacing = variant.split("-")
    mode = {"dark": "Dark", "light": "Light", "contrast": "High contrast"}[theme]
    density = {"compact": "Compact", "regular": "Regular"}[spacing]
    choose_appearance(mode, density)
    failures = []

    def inspect(name):
        shot = capture("small-" + name, size)
        report = tree(bounds=True)
        boxes = [line for line in report.splitlines() if line.startswith("BOUNDS ")]
        assert boxes, report
        check_appearance(name, shot, boxes, mode, density)
        for box in boxes:
            left, top, width, height = map(int, box.split()[1:5])
            if min(left, top) < 0 or min(width, height) <= 0 or left+width > size[0] or top+height > size[1]:
                failures.append((name, box))
                print("Clipped", name, box)
        return boxes

    inspect("menu")
    for tool in tools:
        name = tool.__name__
        menu_focus = next(line for line in tree().splitlines() if line.startswith("focused "))
        type_keys(["Return"])
        boxes = inspect(name)
        if tool is tracks:
            type_keys(["Return"])
            type_keys(["Down"])
            type_keys(["Return"])
            press("Widen")
            check("Input 1")
            inspect("expanded")
            press("Gain")
            check("selected Gain")
            inspect("sorted")
        elif tool is schedule:
            type_keys(["Tab", "Up"])
            check("Unavailable", "maintenance")
            inspect("maintenance")
        elif tool is insights:
            press("Desk history")
            type_keys(["Tab", "Tab", "Down", "Right", "Right"])
            sync(.5)
            reader = Speech()
            try:
                type_keys(["Right"])
                check("focused 8 !")
                sync(.7)
                words = reader.read()
                print("Heatmap speech", words)
                assert "Guest, 12:06, 8, high" in " ".join(words), words
            finally:
                reader.log.close()
            inspect("heatmap")
            press("Add 12:09")
            check("12:09 added")
            inspect("appended")
        elif tool is rules:
            press("Learn")
            inspect("learn")
            press("Cancel")
        elif tool is events:
            type_keys(["Return"])
            type_keys(["Return"])
            press("Previous failure")
            check("focused 09:05   Failure")
            inspect("log")
        elif tool is operations:
            for button in ("Check for updates", "Receive version", "Download", "Receive half",
                           "Join call", "Connect mic"):
                press(button)
            inspect("preflight")
            press("Go live")
            check("Finish download", "Mute guest", "Abort")
            inspect("live")
            # In-bounds controls can still ellipsize. Each download button
            # needs at least as much space as its full-width stacked label.
            def download_widths():
                return {name: int(line.split()[3]) for line in tree(bounds=True).splitlines()
                        if line.startswith("BOUNDS ") for name in
                        ("Finish download", "Cancel download", "Network error") if line.endswith("button " + name)}
            press("Advance")
            check("focused Advance")
            stacked = download_widths()
            assert len(stacked) == 3, stacked
            for width in (863, 864, 930):
                x.XResizeWindow(display, home, width, size[1])
                sync(.3)
                columns = download_widths()
                assert all(columns[name] >= w for name, w in stacked.items()), (width, stacked, columns)
                check("focused Advance")
            x.XResizeWindow(display, home, *size)
            sync(.3)
            press("Abort")
            press("Finish cleanup")
            check("Cleanup complete")
            inspect("cleanup")
        elif tool is settings:
            press("Color preview")
            press("Preview contrast")
            inspect("theme")
            type_keys(["Escape"])
            check("focused Color preview")
        elif tool is broadcast:
            press("Take")
            reader = Speech()
            try:
                press("Segments")
                check("focused Next segment")
                sync(.65)
                words = reader.read()
                print("Segment chart speech", words)
                assert "Next segment" in " ".join(words), words
            finally:
                reader.log.close()
            type_keys(["Right"])
            press("Next outcome")
            check("Outcome · News")
            inspect("segments")
            type_keys(["Escape"])
            check("Pending", "focused Desk gain")
            inspect("pending")
        elif tool is transport:
            check("0–50 s", "10–60 s")
            press("Zoom in")
            assert "0–50 s" not in tree()
            inspect("zoom")
            press("Zoom out")
            press("Library")
            press("Load artwork")
            inspect("library")
            type_keys(["Escape"])
        elif tool is design:
            check("focused Object transform")
            type_keys(["Tab"])
            check("focused Overlay label")
            shot = ImageGrab.grab(bbox=(0, 0, *size), xdisplay=os.environ["DISPLAY"]).convert("RGB")
            assert not focus_edge(shot, boxes, "image Object transform", mode)
            chord(b"Shift_L", "Tab")
            check("focused Object transform")
            press("Right")
            check("pressed Snap", "Label 120, 40")
            for mode_name in ("Crop", "Lock ratio", "Snap"):
                press(mode_name)
            check("pressed Crop", "pressed Lock ratio")
            assert "pressed Snap" not in tree()
            inspect("modes")
        elif tool is patch:
            press("Sticker")
            press("In caption")
            check("Layer placed")
            inspect("nested")
        type_keys(["Escape"])
        check("STUDIO TOOLS", menu_focus)
        print(name, "returned to", menu_focus)
        type_keys(["Tab"])
    type_keys(["Escape"])
    check("focused Quick open")
    x.XResizeWindow(display, home, 930, 480)
    sync(.35)
    press("Tools")
    check("Theme · " + mode, "Density · " + density, "focused Channel grid")
    type_keys(["Escape"])
    check("focused Tools")
    close(home)
    assert not failures, failures


tools = (tracks,schedule,insights,rules,events,operations,settings,broadcast,transport,artwork,design,patch)
workbench = [f for f in (*tools, narrow) if not os.getenv("PLASMA_TOOL") or f.__name__ in os.environ["PLASMA_TOOL"].split(",")]
assert workbench
