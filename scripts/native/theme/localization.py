"""Verify translated native names and keyboard behavior through the private reader."""
from pathlib import Path
import time
from gi.repository import Atspi


def verify(h, baseline=None):
    output = h.out.parent/"localization"
    output.mkdir(exist_ok=True)
    binary = Path(baseline).resolve(strict=True) if baseline else h.reader
    Atspi.init()
    for name,code,color in [("dark",1000,h.dark),("light",1101,h.light)]:
        h.path.parent.mkdir(parents=True,exist_ok=True)
        h.path.write_text(f"{code}\n")
        with h.launch(binary) as (_,stats,_):
            h.expect(color)
            root = h.until(h.app,"registration")

            def rect(label):
                node = h.until(lambda: h.setting(root,label),label)
                return Atspi.Component.get_extents(node,Atspi.CoordType.WINDOW)

            def click(label):
                r = rect(label)
                h.control(r.x+r.width//2,r.y+r.height//2)

            def names(*expected):
                labels = [n.get_name() for n in h.tree(root)]
                missing = [n for n in expected if n not in labels]
                assert not missing,(missing,labels[60:120])

            def focus(label,role=Atspi.Role.PUSH_BUTTON):
                found = [(n.get_name(),n.get_role()) for n in h.tree(root)
                         if n.get_state_set().contains(Atspi.StateType.FOCUSED)]
                assert found==[(label,role)],(label,found)

            def save(page,small=False):
                box = (0,0,480,470) if small else (0,0,820,486)
                h.grab(box).save(output/f"{page}-{name}.png")

            click("Device picker")
            save("before" if baseline else "after")
            if baseline:
                names("Studio USB keyboard  /  event4")
            else:
                click("Languages")
                names("8 apps","12/07/2026","12.35 MB")
                click("Studio Monitor")
                focus("Search apps",Atspi.Role.ENTRY)
                save("english")
                for key in "stu":
                    h.control(key)
                names("2 apps","Podcast Studio")
                h.control("Ctrl+l")
                focus("Apps suchen",Atspi.Role.ENTRY)
                names("2 Apps","07.12.2026","12,35 MB","1–2 von 2")
                save("german")
                h.control("Ctrl+l")
                focus("Szukaj aplikacji",Atspi.Role.ENTRY)
                names("2 aplikacje","12,35 MB","1–2 z 2")
                h.control("Down")
                focus("Studio Monitor")
                h.control("Down")
                focus("Podcast Studio")
                h.control("Return")
                focus("Podcast Studio")
                names("8 aplikacji")
                click("Right to left")
                click("Podcast Studio")
                focus("Szukaj aplikacji",Atspi.Role.ENTRY)
                save("polish-rtl")
                h.control("narrow")
                focus("Szukaj aplikacji",Atspi.Role.ENTRY)
                save("narrow-rtl",True)
                for key in "pod":
                    h.control(key)
                names("1 aplikacja","Podcast Studio","1–1 z 1")
                h.control("z")
                names("0 aplikacji","Brak wyników")
                h.control("Escape")
                focus("Podcast Studio")
                click("Wstecz")
                focus("Zurück")
                names("Deutsch")
                names("8 Apps","12,35 MB")
                click("Right to left")
                click("Podcast Studio")
                focus("Apps suchen",Atspi.Role.ENTRY)
                save("narrow-ltr",True)
                r = rect("Podcast Studio")
                assert r.x>=0 and r.x+r.width<=480 and r.y+r.height<=448 and r.height>=24
                h.control("Escape")
                for _ in range(3):
                    h.control("Ctrl+l")
                names("Français","Décembre 2026")
                names("8 apps","07/12/2026","12,35 Mo")
                click("Podcast Studio")
                focus("Chercher une app",Atspi.Role.ENTRY)
                save("narrow-french",True)
                h.drain(.6)
                start = stats()
                time.sleep(3)
                delta = [b-a for a,b in zip(start,stats())]
                print(name,"3s idle presents, failures, wakes, timeouts, calls, bytes",delta,flush=True)
                assert delta[0]==delta[1]==0
                click("Languages")
                names("Studio USB keyboard  /  event4")
                assert h.path.read_text()==f"{code}\n"
        h.until(lambda: not h.app(),"close")
    Atspi.exit()


def device_probe(h):
    """Open the original device editor in both builds. Verify the results on every edit."""
    h.control(68,308)
    h.control(315,132)

    def results():
        # First result area only. The blinking cursor is outside the crop.
        return h.grab((202,185,530,216)).tobytes()

    full = results()
    h.control("c")
    filtered = results()
    assert full != filtered, "device results did not change"
    h.control("BackSpace")
    assert results() == full, "full list did not return"

    def edits():
        for key, expected in [("c",filtered), ("BackSpace",full)]:
            h.sp.run([h.home/"control","Plasma UI for Blood",key],check=True)
            h.until(lambda: results()==expected,"device results on "+key)
    return edits
