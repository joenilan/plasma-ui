"""Read and write the gallery through a fresh AT-SPI client."""
import os
import time
import gi

gi.require_version('Atspi', '2.0')
from gi.repository import Atspi, GLib

assert __debug__ and os.environ['PLASMA_PRIVATE_XVFB'] == '1'
assert os.environ['PLASMA_PRIVATE_ATSPI'] == '1'


def walk(node):
    yield node
    for i in range(node.get_child_count()):
        child = node.get_child_at_index(i)
        if child:
            yield from walk(child)


def drain():
    end = time.monotonic() + .18
    while time.monotonic() < end:
        while GLib.MainContext.default().iteration(False):
            pass
        time.sleep(.005)


def find(name, role):
    for _ in range(12):
        drain()
        for node in walk(Atspi.get_desktop(0)):
            if node.get_role() == role and node.get_name() == name:
                return node
    raise AssertionError((name, [n.get_name() for n in walk(Atspi.get_desktop(0))]))


def press(name):
    assert find(name, Atspi.Role.PUSH_BUTTON).do_action(0)


def write(name, value, expected, step=1, role=Atspi.Role.SLIDER):
    n = find(name, role)
    assert Atspi.Value.get_minimum_increment(n) == step, (name, Atspi.Value.get_minimum_increment(n))
    Atspi.Value.set_current_value(n, value)
    for _ in range(8):
        drain()
        actual = Atspi.Value.get_current_value(n)
        if actual == expected:
            break
    assert actual == expected, (name, value, actual, expected)
    print('Value', name, value, actual)


Atspi.init()
try:
    press('Slider & Toggle')
    write('Voice', -17.4, -17)
    write('Voice', -100, -60)
    write('Monitor', -10, -36)
    write('Balance', 80, 50)
    press('More')
    press('Range Slider')
    write('Loop start', 99, 70)
    write('Loop start', 31.5, 32)
    write('Loop end', -5, 37)
    press('Back')
    press('Workspace')
    write('Sources', 85, 85, 4)
    press('Text field')
    press('Inputs')
    press('Channel form')
    write('Gain (dB)', -3.3, -3.5, .5, Atspi.Role.SPIN_BUTTON)
finally:
    Atspi.exit()
