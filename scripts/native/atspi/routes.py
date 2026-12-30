"""Inspect the private desktop's routing switches from a fresh AT-SPI client."""
import os
import sys

if os.getenv("PLASMA_PRIVATE_XVFB") != "1" or os.getenv("PLASMA_PRIVATE_ATSPI") != "1":
    raise SystemExit("Use scripts/test-desktop --reader")

import gi
gi.require_version("Atspi", "2.0")
from gi.repository import Atspi


def walk(node):
    yield node
    for index in range(node.get_child_count()):
        child = node.get_child_at_index(index)
        if child:
            yield from walk(child)


def check(offline):
    switches = [node for node in walk(Atspi.get_desktop(0)) if node.get_role() == Atspi.Role.CHECK_BOX]
    routes = {node.get_name(): node for node in switches}
    expected = {f"{source} → {bus}" for source in ("Microphone", "Music", "Voice chat", "Desktop")
                for bus in ("Live", "Record", "Monitor", "Preview")}
    if len(switches) != len(expected) or set(routes) != expected:
        raise RuntimeError(f"Expected 16 distinct source and bus pairs, found {list(routes)}")
    focused = []
    for name, node in routes.items():
        has = node.get_state_set().contains
        if has(Atspi.StateType.FOCUSED):
            focused.append(name)
        music = name.startswith("Music → ")
        enabled = not (offline and music)
        if has(Atspi.StateType.ENABLED) != enabled or has(Atspi.StateType.FOCUSABLE) != enabled:
            raise RuntimeError(f"Unexpected availability of {name}")
        if music:
            if (node.get_description() == "Offline") != offline:
                raise RuntimeError(f"Stale connection description on {name}")
            if has(Atspi.StateType.CHECKED) != (name in ("Music → Record", "Music → Monitor")):
                raise RuntimeError(f"Lost routing state on {name}")
    target = "Voice chat → Live" if offline else "Music → Record"
    if focused != [target]:
        raise RuntimeError(f"Expected focus on {target}, found {focused}")


Atspi.init()
try:
    check(sys.argv[1] == "offline")
finally:
    Atspi.exit()
