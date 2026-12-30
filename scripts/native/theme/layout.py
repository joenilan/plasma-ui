"""Read actual inner widths at a sidebar breakpoint on a private display."""
from gi.repository import Atspi


def verify(h):
    Atspi.init()
    for name, code in [("Regular",1000),("Compact",1101)]:
        h.path.parent.mkdir(parents=True,exist_ok=True)
        h.path.write_text(f"{code}\n")
        with h.launch(h.reader) as (_,stats,_):
            root = h.until(h.app,"registration")

            def find(label):
                return h.until(lambda: next((n for n in h.tree(root) if n.get_name()==label),None),label)

            def rect(node):
                return Atspi.Component.get_extents(node,Atspi.CoordType.WINDOW)

            for label in ["Switch","Motion","Loop outro"]:
                r = rect(find(label))
                h.control(r.x+r.width//2,r.y+r.height//2)
            h.drain(.35)
            h.control("space")
            h.drain(.35)
            switch = find("Loop outro")
            frame = next(n for n in h.tree(root) if n.get_role()==Atspi.Role.FRAME)
            seen = {}
            for width in [820,680,679,480,679,680,820]:
                h.control("resize",width,470)
                h.until(lambda: rect(frame).width==width,"frame resize")
                state = switch.get_state_set()
                assert state.contains(Atspi.StateType.FOCUSED) and not state.contains(Atspi.StateType.CHECKED)
                r = rect(switch)
                bounds = (r.x,r.y,r.width,r.height)
                assert 0 <= r.x < r.x+r.width <= width and 0 <= r.y < r.y+r.height <= 448
                assert seen.setdefault(width,bounds)==bounds
                print(name,width,*bounds)
            assert seen[680][2] >= seen[679][2],seen
            h.drain(.35)
            start = stats()
            h.time.sleep(3)
            idle = [b-a for a,b in zip(start,stats())]
            print(name,"settled",idle)
            assert idle[0]==idle[1]==0
        h.until(lambda: not h.app(),"close")
    Atspi.exit()


def adaptive(h, baseline=None):
    from pathlib import Path

    folder = h.out.parent/"layout"
    folder.mkdir(exist_ok=True)
    binary = Path(baseline).resolve(strict=True) if baseline else h.reader
    rev = "before" if baseline else "after"
    Atspi.init()
    for name,code in [("dark",1000),("light",1101)]:
        h.path.parent.mkdir(parents=True,exist_ok=True)
        h.path.write_text(f"{code}\n")
        with h.launch(binary) as (_,stats,_):
            root = h.until(h.app,"registration")
            frame = next(n for n in h.tree(root) if n.get_role()==Atspi.Role.FRAME)
            def find(label,role=Atspi.Role.PUSH_BUTTON):
                return h.until(lambda: next((n for n in h.tree(root) if n.get_name()==label
                        and n.get_role()==role),None),label)

            def rect(node):
                return Atspi.Component.get_extents(node,Atspi.CoordType.WINDOW)

            def resize(width):
                h.control("resize",width,470)
                h.until(lambda: rect(frame).width==width,"resize")

            def click(label):
                r = rect(find(label))
                h.control(r.x+r.width//2,r.y+r.height//2)

            def save(tag):
                b = rect(frame)
                h.grab((0,0,b.width,b.height)).save(folder/f"{rev}-{tag}-{name}.png")

            click("Device picker")
            trigger = find("Studio USB keyboard  /  event4")
            mouse = find("None available")
            for width in [480,660]:
                resize(width)
                save(f"picker-{width}")
                a,b=rect(trigger),rect(mouse)
                print(name,width,"picker",a.x,a.y,a.width,b.x,b.y,b.width)
                assert not mouse.get_state_set().contains(Atspi.StateType.ENABLED)
                if not baseline:
                    assert (a.y==b.y)==(width==660)
                    assert 24 <= min(a.height,b.height) and b.x+b.width<=width
            if not baseline:
                click("Picker")
                h.control("Right")
                h.active(root,"Layout")
                for width in [480,660]:
                    resize(width)
                    h.active(root,"Layout")
                    find("Stacked" if width==480 else "Two columns",Atspi.Role.LABEL)
                    save(f"code-{width}")
                h.control("Left")
                h.active(root,"Picker")
            click("Studio USB keyboard  /  event4")
            field=find("Filter devices",Atspi.Role.ENTRY)
            for key in "147":
                h.control(key)
            for width in [679,680,480,660]:
                resize(width)
                assert field.get_state_set().contains(Atspi.StateType.FOCUSED)
                assert Atspi.Text.get_text(field,0,-1)=="147"
                result = find("Clavier mécanique sans fil · Édition internationale avec pavé numérique  /  event147")
                b = rect(result)
                assert 0 < b.width and b.x+b.width<=width and b.y+b.height<=448
            save("filter-660")
            h.control("Escape")
            assert trigger.get_state_set().contains(Atspi.StateType.FOCUSED)
            click("Input Overlay")
            keys = find("Keyboard",Atspi.Role.CHECK_BOX)
            pointer = find("Mouse",Atspi.Role.CHECK_BOX)
            click("Reset")
            h.control("Tab")
            for width in [480,660]:
                resize(width)
                a,b=rect(keys),rect(pointer)
                print(name,width,"session",a.x,a.y,a.width,b.x,b.y,b.width)
                assert keys.get_state_set().contains(Atspi.StateType.FOCUSED)
                if not baseline:
                    assert (a.y==b.y)==(width==660)
                save(f"session-{width}")
            h.control("Tab")
            assert pointer.get_state_set().contains(Atspi.StateType.FOCUSED)
            h.control("Shift+Tab")
            assert keys.get_state_set().contains(Atspi.StateType.FOCUSED)
            for width in [480,660]:
                resize(width)
                a = rect(keys)
                before = keys.get_state_set().contains(Atspi.StateType.CHECKED)
                h.control(a.x+a.width-1,a.y+a.height//2)
                assert keys.get_state_set().contains(Atspi.StateType.CHECKED)!=before
            h.drain(.5)
            start = stats()
            h.time.sleep(3)
            idle = [b-a for a,b in zip(start,stats())]
            print(name,"settled",idle)
            assert idle[0]==idle[1]==0
        h.until(lambda: not h.app(),"close")
    Atspi.exit()


def resize_pair(h, boundary):
    h.control(68,307)
    widths = [679,680] if boundary else [600,820]
    # Include the right edge. With a one-point resize most pixels can stay
    # unchanged. A real switch between the two images is required every time.
    box = (156,88,min(widths),190)
    ends = []
    for width in widths:
        h.control("resize",width,470)
        ends.append(h.grab(box).tobytes())
    assert ends[0]!=ends[1]

    def edits():
        for width,expected in zip(widths,ends):
            h.sp.run([h.home/"control","Plasma UI for Blood","resize",str(width),"470"],check=True)
            h.until(lambda: h.grab(box).tobytes()==expected,f"rendered at {width}")
    edits()
    return edits


def measure(h, baseline, run):
    from pathlib import Path
    builds = [(Path(baseline).resolve(strict=True),"before"),(h.plain,"after")]
    if run%2==0:
        builds.reverse()
    for boundary in [False,True]:
        for exe,name in builds:
            h.measure(exe,name+("-edge" if boundary else "-wide"),run,
                      lambda api: resize_pair(api,boundary))


def scale(h):
    from pathlib import Path
    folder = h.out.parent/"layout"
    folder.mkdir(exist_ok=True)
    for name,code in [("dark",1000),("light",1101)]:
        h.path.parent.mkdir(parents=True,exist_ok=True)
        h.path.write_text(f"{code}\n")
        with h.launch(Path("build/native/layout-scale")) as (_,stats,_):
            h.drain(.5)
            for width in [660,480,660]:
                h.control("resize",width*5//4,600)
                h.drain(.2)
                shot=h.grab((0,0,width*5//4,600))
                shot.save(folder/f"scaled-{width}-{name}.png")
                divider = 211 if width==660 else 190
                colors = [(11,11,11),(36,36,36),(18,18,18)] if name=="dark" else [
                    (244,245,247),(225,227,231),(255,255,255)]
                observed = [shot.getpixel((divider+dx,400)) for dx in (-1,0,1)]
                assert observed==colors,observed
                print(name,width,"divider",divider,"pixels",observed)
                # Real pointer input at 125% must reach the scaled trigger.
                # The lower filter row appears only after a successful click.
                h.control(315,162)
                opened = h.grab((0,0,width*5//4,600))
                area = (256,210,492,286)
                assert opened.crop(area).tobytes()!=shot.crop(area).tobytes()
                h.control("Escape")
                assert h.grab(area).tobytes()==shot.crop(area).tobytes()
            h.drain(.4)
            start=stats()
            h.time.sleep(3)
            assert stats()[0:2]==start[0:2]
