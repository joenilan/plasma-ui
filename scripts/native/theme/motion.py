"""Real X11 input and an independent AT-SPI client on the private display."""
from pathlib import Path
from gi.repository import Atspi


def verify(h, baseline=None):
    folder = h.out.parent/"motion"
    folder.mkdir(exist_ok=True)
    binary = Path(baseline).resolve(strict=True) if baseline else h.reader
    Atspi.init()
    for name,code in [("dark",1000),("light",1100)]:
        h.path.parent.mkdir(parents=True,exist_ok=True)
        h.path.write_text(f"{code}\n")
        with h.launch(binary) as (_,stats,_):
            root = h.until(h.app,"reader")
            box = (0,0,820,486)

            def find(label):
                return h.until(lambda: next((n for n in h.tree(root) if n.get_name()==label),None),label)

            def bounds(label):
                r = Atspi.Component.get_extents(find(label),Atspi.CoordType.WINDOW)
                assert 0 <= r.x < r.x+r.width <= box[2] and 0 <= r.y < r.y+r.height <= box[3]-22
                return r

            def click(label):
                r = bounds(label)
                h.control(r.x+r.width//2,r.y+r.height//2)

            def capture(tag):
                h.grab(box).save(folder/f"{tag}-{name}.png")

            def checked(on,focus=True):
                switch = find("Loop outro")
                assert switch.get_role() == Atspi.Role.CHECK_BOX
                state = switch.get_state_set()
                assert state.contains(Atspi.StateType.CHECKED) == on
                if focus:
                    assert state.contains(Atspi.StateType.FOCUSED)
                find("Outro selected" if on else "Intro selected")

            def press():
                h.sp.run([h.home/"control","Plasma UI for Blood","space"],check=True)

            click("Switch")
            find("Keyboard")
            capture("before" if baseline else "after")
            if not baseline:
                click("Motion")
                checked(False,False)
                for label in ["Full","Reduced","Instant","Loop outro","250 ms"]:
                    r = bounds(label)
                    print(name,label,r.x,r.y,r.width,r.height)
                click("Loop outro")
                h.drain(.25)
                checked(True)
                capture("outro")
                r = bounds("Loop outro")
                area = (r.x,r.y+r.height+20,r.x+r.width,r.y+r.height+55)
                outro = h.grab(area).tobytes()
                h.control("Return")
                h.drain(.2)
                checked(False)
                capture("intro")
                intro = h.grab(area).tobytes()
                start = stats()
                # Keep AT-SPI enumeration and PNG compression out of the
                # timed interval. Require a genuine intermediate picture and
                # release both Space events before one 250 ms trip can finish.
                switch = find("Loop outro")
                then = h.time.monotonic()
                press()
                h.drain(.085)
                snapshot = h.grab(box)
                mid = snapshot.crop(area).tobytes()
                state = switch.get_state_set()
                assert state.contains(Atspi.StateType.FOCUSED) and state.contains(Atspi.StateType.CHECKED)
                press()
                elapsed = h.time.monotonic()-then
                assert elapsed < .23 and mid not in (intro,outro), elapsed
                snapshot.save(folder/f"moving-{name}.png")
                h.drain(.45)
                checked(False)
                assert h.grab(area).tobytes()==intro and intro != mid
                moved = stats()[0]-start[0]
                assert moved>=4
                print(name,"interrupted",moved,round(elapsed*1000,1),"ms")
                click("Full")
                h.control("Right")
                h.active(root,"Reduced")
                find("0 ms")
                h.control("narrow")
                box = (0,0,480,470)
                click("Compact density")
                for label in ["Motion","Compact density","Reset","Full","Reduced","Instant","Loop outro","0 ms"]:
                    r = bounds(label)
                    print(name,"compact",label,r.x,r.y,r.width,r.height)
                click("Loop outro")
                checked(True)
                h.control("space")
                checked(False)
                capture("reduced")
                click("Reduced")
                h.control("Right")
                h.active(root,"Instant")
                h.control("Tab")
                h.control("space")
                checked(True)
                capture("instant")
                h.drain(.5)
                start = stats()
                h.time.sleep(3)
                idle = [b-a for a,b in zip(start,stats())]
                assert idle[0]==idle[1]==0
                print(name,"idle",idle)
                click("Reset")
                checked(False,False)
                find("250 ms")
                click("Motion")
                find("Session active")
        h.until(lambda: not h.app(),"close")
    Atspi.exit()


def changes(h, box):
    # Gate on exact endpoint pixels rather than a nominal delay or frame count.
    # Establish both references with keyboard focus visible. Pointer and
    # keyboard activation do not have the same focused style.
    h.control("space")
    h.drain(.25)
    intro = h.grab(box).tobytes()
    h.control("space")
    h.drain(.25)
    outro = h.grab(box).tobytes()
    assert intro != outro

    def reach(expected):
        h.sp.run([h.home/"control","Plasma UI for Blood","space"],check=True)
        h.until(lambda: h.grab(box).tobytes()==expected,"settled pixels")

    reach(intro)
    def pair():
        reach(outro)
        reach(intro)
    return pair


def original(h):
    h.control(68,235)
    h.control(294,121)
    return changes(h,(769,113,798,127))


def loop(h, reduced=False):
    h.control(68,235)
    h.control(638,20)
    if reduced:
        h.control(268,108)
    h.control(300,150)
    h.drain(.3)
    return changes(h,(193,192,804,262))


def presentation(h, exe, name, run, probe):
    # Independent run with the timing hook enabled. Only count time on the
    # calling thread inside the present call. Waiting and GPU time are excluded.
    h.path.unlink(missing_ok=True)
    with h.launch(exe) as (proc,stats,_):
        h.drain(.6)
        pair = probe(h)
        h.drain(.4)
        clock = h.ctypes.c_int()
        assert h.ctypes.CDLL(None).clock_getcpuclockid(proc.pid,h.ctypes.byref(clock))==0

        def sample():
            return (h.time.clock_gettime_ns(clock.value),*stats())

        start = sample()
        for _ in range(10):
            pair()
        h.drain(.15)
        cpu,frames,failed,_,_,_,_,present = [b-a for a,b in zip(start,sample())]
        assert frames >= 20 and failed==0 and 0 < present <= cpu
        print(f"{run},{name},20,{frames},{cpu},{present}",flush=True)


def measure(h, baseline, run, present=False):
    before = Path(baseline).resolve(strict=True)
    cases = [(before,"before",original),(h.plain,"after",original),
             (h.plain,"full",loop),(h.plain,"reduced",lambda api:loop(api,True))]
    if run%2==0:
        cases.reverse()
    for exe,name,probe in cases:
        if present:
            presentation(h,exe,name,run,probe)
        else:
            h.measure(exe,name,run,probe)
