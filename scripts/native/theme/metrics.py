"""Text comparison in a private native window with an external AT-SPI client."""
from pathlib import Path
from gi.repository import Atspi


def label(h, root, text):
    nodes = [n for n in h.tree(root) if n.get_name() == text]
    assert len(nodes) == 1, (text,len(nodes))
    n = nodes[0]
    bounds = Atspi.Component.get_extents(n,Atspi.CoordType.WINDOW)
    print(text, n.get_role_name(), bounds.x, bounds.y, bounds.width, bounds.height, flush=True)
    assert n.get_role() == Atspi.Role.LABEL and bounds.width > 0 and bounds.height > 0
    return bounds


def fixture(h):
    output = h.out.parent/"text"
    output.mkdir(exist_ok=True)
    Atspi.init()
    for mode, code in [("dark",1000),("light",1101),("contrast",1200)]:
        h.path.parent.mkdir(parents=True,exist_ok=True)
        h.path.write_text(f"{code}\n")
        with h.launch(Path("build/native/text-fixture")):
            root = h.until(h.app,"registration")
            h.drain(.45)
            launch, mixed, latin = [label(h, root, text) for text in
                                     ["Launch 🚀", "קיצורים · Shortcuts", "Shortcuts"]]
            assert mixed.width > latin.width and mixed.y >= launch.y + launch.height
            assert mixed.y + mixed.height <= latin.y and mixed.x + mixed.width <= 480
            h.grab((0,0,480,210)).save(output/f"fixture-{mode}.png")
        h.until(lambda: not h.app(),"close")
    Atspi.exit()


def verify(h,baseline=None):
    output = h.out.parent/"text"
    output.mkdir(exist_ok=True)
    binary = Path(baseline).resolve(strict=True) if baseline else h.reader
    Atspi.init()
    for mode,code in [("dark",1000),("light",1101)]:
        h.path.parent.mkdir(parents=True,exist_ok=True)
        h.path.write_text(f"{code}\n")
        with h.launch(binary) as (_,stats,_):
            root = h.until(h.app,"registration")

            def click(name):
                node=h.until(lambda: h.setting(root,name),name)
                r=Atspi.Component.get_extents(node,Atspi.CoordType.WINDOW)
                h.control(r.x+r.width//2,r.y+r.height//2)

            def capture(name,narrow=False):
                box=(0,0,480,470) if narrow else (0,0,820,486)
                h.grab(box).save(output/f"{name}-{mode}.png")

            def check(width):
                a = label(h,root,"Launch 🚀")
                b = label(h,root,"קיצורים · Shortcuts")
                c = label(h,root,"Studio notes for Café — 👩‍💻 Edit the session, check the mix and save a copy. The original text stays available to screen readers, even when the preview is cut short.")
                names = [x.get_name() for x in h.tree(root)]
                for r in [a,b,c]:
                    assert 0 <= r.x < r.x+r.width <= width and r.y+r.height<=448
                    assert f"{r.width} × {r.height} pt" in names, names[-20:]
                assert a.y+a.height<=b.y and b.y+b.height<=c.y
                return a,b,c

            click("Text field")
            label(h,root,"Required")
            capture("before" if baseline else "after")
            if not baseline:
                click("Typography")
                capture("regular")
                a,b,c=check(820)
                click("100%")
                h.control("Right")
                h.active(root,"125%")
                mid,_,_=check(820)
                h.control("Right")
                h.active(root,"150%")
                large,_,_=check(820)
                assert a.width < mid.width < large.width
                h.control("narrow")
                h.active(root,"150%")
                capture("scaled",True)
                _,_,long=check(480)
                h.control("Tab")
                h.control("space")
                capture("single",True)
                _,_,short=check(480)
                assert long.height > short.height
                h.control("Shift+Tab")
                h.active(root,"150%")
                h.control("Left")
                h.active(root,"125%")
                click("Reset")
                first,_,_=check(480)
                assert a.width==first.width
                h.drain(.5)
                start=stats()
                h.time.sleep(3)
                idle=[b-a for a,b in zip(start,stats())]
                print(mode,"idle",idle,flush=True)
                assert idle[0]==idle[1]==0
                click("Typography")
                click("Typography")
                check(480)
                assert h.path.read_text()==f"{code}\n"
        h.until(lambda: not h.app(),"close")
    Atspi.exit()


def changes(h, box, forward, backward):
    def pixels():
        return h.grab(box).tobytes()

    full = pixels()
    h.control(forward)
    changed = pixels()
    assert full != changed, "no visible change"
    h.control(backward)
    assert pixels() == full, "original pixels did not return"

    def edits():
        for key, expected in [(forward,changed),(backward,full)]:
            h.sp.run([h.home/"control","Plasma UI for Blood",key],check=True)
            h.until(lambda: pixels()==expected,"text pixels on "+key)
    return edits


def field_probe(h):
    h.control(68,259)
    h.control(339,141)
    h.control("End")
    return changes(h,(260,133,315,151),"x","BackSpace")


def limit_probe(h):
    h.control(68,259)
    h.control(762,63)
    h.control(763,107)
    h.control("space")
    return changes(h,(204,283,552,313),"space","space")


def startup(h, baseline, *, accessible=False, process_cpu=False):
    """Reverse launch order on alternate pairs to check noisy startup data."""
    builds = [("before", Path(baseline).resolve(strict=True)), ("after", h.reader if accessible else h.plain)]
    h.path.unlink(missing_ok=True)
    if process_cpu:
        import ctypes
        import time
        libc = ctypes.CDLL(None)
        clock = ctypes.c_int()
        builds.reverse()
    for run in range(11):
        for name,exe in builds:
            with h.launch(exe) as (proc,_,elapsed):
                suffix = ""
                if process_cpu:
                    assert libc.clock_getcpuclockid(proc.pid, ctypes.byref(clock)) == 0
                    suffix = f",{time.clock_gettime_ns(clock.value)/1e6:.3f}"
                h.expect(h.dark)
                if run:
                    print(f"{run},{name},{elapsed:.3f}{suffix}",flush=True)
        builds.reverse()
