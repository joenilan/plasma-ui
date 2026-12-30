"""A fresh libatspi client with no prior events or object cache."""
import json
import os
import gi

gi.require_version('Atspi', '2.0')
from gi.repository import Atspi


def snapshot(app):
    rows = []

    def visit(obj, depth):
        assert depth < 30
        rows.append((depth, obj.get_role_name(), obj.get_name(),
                     obj.get_state_set().contains(Atspi.StateType.FOCUSED)))
        for i in range(obj.get_child_count()):
            child = obj.get_child_at_index(i)
            assert child and child.get_parent() == obj and child.get_index_in_parent() == i
            visit(child, depth+1)

    visit(app, 0)
    return json.dumps(rows)


if __name__ == '__main__':
    assert os.environ['PLASMA_PRIVATE_ATSPI'] == os.environ['PLASMA_PRIVATE_XVFB'] == '1'
    assert os.environ['AT_SPI_BUS_ADDRESS'] and not os.getenv('WAYLAND_DISPLAY')
    Atspi.init()
    desktop = Atspi.get_desktop(0)
    apps = [desktop.get_child_at_index(i) for i in range(desktop.get_child_count())]
    gallery, = [app for app in apps if app and app.get_name() == 'Plasma UI for Blood']
    print(snapshot(gallery))
    Atspi.exit()
