"""Real XTest events, with a private AT-SPI connection per revision and theme."""
from gi.repository import Atspi
from contracts import node


def interactions(h, root, folder, name, baseline, click, focus, sample):
    rev = "before" if baseline else "after"

    def buttons():
        return [x.get_name() for x in h.tree(root) if x.get_role() == Atspi.Role.PUSH_BUTTON]

    def dialog(expected):
        items = [(x.get_name(), x.get_description() or "") for x in h.tree(root)
                 if x.get_role() == Atspi.Role.DIALOG]
        assert items == [(expected, "")], (expected, items)

    for narrow in (False, True):
        size = "narrow" if narrow else "wide"
        if narrow:
            h.control("narrow")
            h.drain(.5)

        def capture(tag):
            box = (0, 0, 480, 470) if narrow else (0, 0, 820, 486)
            h.grab(box).save(folder/f"{rev}-{tag}-{size}-{name}.png")

        click("Show tip")
        focus("Dismiss tip")
        capture("tip")
        if baseline:
            click("Open shortcuts")
        else:
            names = buttons()
            assert names.index("Hide tip") < names.index("Dismiss tip") < names.index("See groups"), names
            h.control("Tab")
            focus("See groups")
            h.control("Return")
        focus("Close")
        assert "Dismiss tip" not in buttons()
        click("Navigation")
        focus("Close")
        capture("detail")
        if not baseline:
            assert buttons() == ["Close", "Pin group"], buttons()
            h.control("Tab")
            focus("Pin group")
            h.control("space")
            focus("Cancel")
            assert buttons() == ["Close", "Cancel", "Pin"], buttons()
            dialog("Pin Navigation?")
            capture("confirm")
            if not narrow:
                sample("confirmation", ["Tab", "Shift+Tab"])
                focus("Cancel")
            h.control("Shift+Tab")
            focus("Close")
            h.control("Shift+Tab")
            focus("Pin")
            h.control(12, 102)
            focus("Pin group")
            h.control("Return")
            h.control("Return")
            focus("Pin group")
            h.control("Return")
            h.control("Tab")
            h.control("Return")
            focus("Unpin group")
            capture("pinned")
            click("Unpin group")
            focus("Cancel")
            dialog("Unpin Navigation?")
            click("Unpin")
            focus("Pin group")
        h.control("Escape")
        focus("Navigation")
        h.control("Escape")
        if not baseline:
            focus("See groups")
            h.control("Escape")
            focus("Show tip")
            click("Show tip")
            click("Open shortcuts")
            h.control("Escape")
            assert "Dismiss tip" not in buttons()
        focus("Open shortcuts")

    # The Confirmation gallery uses Alert Dialog. The stack uses ordinary dialogs.
    if not baseline:
        click("Confirmation")
        click("Review test…")
        focus("Cancel")
        node(h, root, "Start a test session?", Atspi.Role.ALERT)
        h.control("Escape")
        focus("Review test…")


def speech(h):
    """Verify actual Orca utterances during keyboard traversal and unwind."""
    import sys
    from pathlib import Path
    from contracts import target
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"atspi"))
    from speech import Speech
    Atspi.init()
    try:
        with h.launch(h.reader):
            root = h.until(h.app, "registration")
            for label in ("Focus trap", "Show tip"):
                h.control(*target(h, root, label, Atspi.Role.PUSH_BUTTON))
                h.drain(.7)
            stream = Speech()
            try:
                for key, name in [
                    ("Tab", "See groups"), ("Return", "Close"), ("Tab", "Navigation"),
                    ("Return", "Close"), ("Tab", "Pin group"), ("Return", "Cancel"),
                    ("Tab", "Pin"), ("Escape", "Pin group"), ("Escape", "Navigation"),
                    ("Escape", "See groups"), ("Escape", "Show tip"),
                ]:
                    h.control(key)
                    h.drain(.68)
                    spoken = stream.read()
                    print(key, name, spoken)
                    focused = [x.get_name() for x in h.tree(root)
                               if x.get_state_set().contains(Atspi.StateType.FOCUSED)]
                    assert focused == [name], focused
                    assert spoken.count(name) == 1, (name, spoken)
                    if name == "Cancel":
                        assert spoken.count("Pin Navigation?") == 1 and "dialog" in spoken, spoken
                        assert spoken.index("Pin Navigation?") < spoken.index("Cancel"), spoken
            finally:
                stream.log.close()
    finally:
        Atspi.exit()
