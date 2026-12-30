"""Compare reading order, screen geometry and focus on the private Linux bridge."""
from pathlib import Path
import time
from gi.repository import Atspi


def verify(h, baseline=None):
    output = h.out.parent/"direction"
    output.mkdir(exist_ok=True)
    binary = Path(baseline).resolve(strict=True) if baseline else h.reader
    prefix = "before-" if baseline else ""
    Atspi.init()
    tools = ["Select","Move","Erase","Draw"]
    for name, code, color in [("dark",1000,h.dark), ("light",1101,h.light)]:
        h.path.parent.mkdir(parents=True,exist_ok=True)
        h.path.write_text(f"{code}\n")
        with h.launch(binary) as (_,stats,_):
            h.expect(color)
            root = h.until(h.app,"registration")

            def find(label):
                return h.until(lambda: h.setting(root,label),label)

            def rect(label):
                r = Atspi.Component.get_extents(find(label),Atspi.CoordType.WINDOW)
                return r.x,r.y,r.width,r.height

            def click(label):
                x,y,w,height = rect(label)
                h.control(x+w//2,y+height//2)

            def state(label,flag):
                return find(label).get_state_set().contains(flag)

            def focused(label):
                actual = [n.get_name() for n in h.tree(root) if n.get_state_set().contains(Atspi.StateType.FOCUSED)]
                assert actual == [label],(actual,label)

            def check(rtl,small):
                order = [n.get_name() for n in h.tree(root) if n.get_role()==Atspi.Role.PUSH_BUTTON and n.get_name() in tools]
                boxes = [rect(n) for n in tools]
                print(prefix,name,small,rtl,order,boxes,flush=True)
                if not baseline:
                    assert order==tools
                    assert find("Right to left").get_role() == Atspi.Role.TOGGLE_BUTTON
                    assert state("Right to left",Atspi.StateType.PRESSED)==rtl
                    if rtl:
                        labels = [n.get_name() for n in h.tree(root)]
                        assert labels.index("קיצורים") < labels.index("SHORTCUTS")
                for x,y,w,height in boxes:
                    assert x>=0 and y>=0 and w>=24 and x+w<=(480 if small else 820)
                    assert height==(24 if code%10 else 28)
                physical = boxes[::-1] if rtl else boxes
                assert all(a[0]+a[2]<=b[0]+1 for a,b in zip(physical,physical[1:]))
                assert not state("Erase",Atspi.StateType.ENABLED)

            def save(rtl,small):
                size = "narrow-" if small else ""
                flow = "rtl" if rtl else "ltr"
                h.grab((0,0,480,470) if small else (0,0,820,486)).save(output/f"{prefix}{size}{flow}-{name}.png")

            click("Keyboard navigation")
            for small in [False,True]:
                if small:
                    h.control("narrow")
                for rtl in [False,True]:
                    if rtl or small:
                        click(("LTR" if rtl else "RTL") if baseline else "Right to left")
                    check(rtl,small)
                    h.control("Ctrl+k")
                    h.control("Home")
                    focused("Select")
                    forward = "Left" if rtl else "Right"
                    h.control(forward)
                    focused("Move")
                    save(rtl,small)
                    h.control(forward)
                    focused("Draw")
                    h.control("Tab")
                    focused("Horizontal")
                    h.control("Shift+Tab")
                    focused("Draw")
                    click("Move")
                    assert state("Move",Atspi.StateType.SELECTED)
                    click("Erase")
                    assert state("Move",Atspi.StateType.SELECTED)
                    h.control("Alt+s")
                    assert state("Select",Atspi.StateType.SELECTED)
            h.drain(.45)
            start = stats()
            time.sleep(3)
            delta = [b-a for a,b in zip(start,stats())]
            print(prefix,name,"3s presents, failures, wakes, timeouts, calls, bytes",delta,flush=True)
            assert delta[0]==delta[1]==0
            assert h.path.read_text()==f"{code}\n"
        h.until(lambda: not h.app(),"close")
    Atspi.exit()


def measure(h, baseline):
    """Compare plain release processes on the RTL sample, including presentation."""
    old = Path(baseline).resolve(strict=True)
    for run in range(1,4):
        for binary,name in [(old,"before"),(h.plain,"after")]:
            h.path.unlink(missing_ok=True)
            with h.launch(binary) as (proc,stats,startup):
                h.drain(1.2)
                h.expect(h.dark)
                h.control(68,427)

                def selected(rtl):
                    x = 710 if rtl else 225
                    h.until(lambda: h.grab((x,92,x+1,93)).getpixel((0,0))[:3]==(169,156,244),"selected edge")

                selected(False)
                h.control(784,181)
                selected(True)
                for rtl in (False,True):
                    h.control("space")
                    selected(rtl)
                clock = h.ctypes.c_int()
                assert h.ctypes.CDLL(None).clock_getcpuclockid(proc.pid,h.ctypes.byref(clock))==0

                def sample():
                    return time.monotonic_ns(),time.clock_gettime_ns(clock.value),*stats()

                h.drain(.45)
                start = sample()
                time.sleep(5)
                ns,cpu,frames,failed,wakes,expired,calls,size = [b-a for a,b in zip(start,sample())]
                stat = Path("/proc")/str(proc.pid)/"status"
                rss = int(stat.read_text().split("VmRSS:")[1].split()[0])
                assert frames==failed==0 and 0<wakes<=4
                start = sample()
                for _ in range(10):
                    for rtl in (False,True):
                        h.sp.run([h.home/"control","Plasma UI for Blood","space"],check=True)
                        selected(rtl)
                h.drain(.18)
                _,ticks,changed,errors,_,_,allocs,amount = [b-a for a,b in zip(start,sample())]
                assert changed>=20 and errors==0
                print(h.json.dumps(dict(name=name,run=run,startup_ms=round(startup,3),rss_kib=rss,
                    seconds=round(ns/1e9,5),cpu_pct=round(100*cpu/ns,5),presents=frames,failed=failed,
                    wakes=wakes,timeouts=expired,allocs=calls,bytes=size,changes=20,
                    cpu_us_per_change=round(ticks/20000,2),edit_frames=changed,edit_allocs=allocs,
                    edit_bytes=amount)),flush=True)
