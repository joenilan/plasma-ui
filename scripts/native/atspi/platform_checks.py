"""Private bus loss, registry loss, native multi-window routing and Wayland."""
from contextlib import contextmanager, ExitStack
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import time
import gi
from reconnect import snapshot

gi.require_version('Atspi', '2.0')
from gi.repository import Atspi, GLib

home = Path.home()
assert __debug__ and os.environ['PLASMA_PRIVATE_ATSPI'] == '1'
assert home == Path(os.environ['XDG_RUNTIME_DIR']) and str(home) in os.environ['DBUS_SESSION_BUS_ADDRESS']
libexec = Path(os.environ['ATSPI_LIBEXEC'])
out = Path('build/native')


@contextmanager
def child(*cmd, **kw):
    proc = sp.Popen(cmd, **kw)
    try:
        yield proc
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=4)
            except sp.TimeoutExpired:
                proc.kill()
                proc.wait()


def wait_for(get, name, timeout=10):
    until = time.monotonic() + timeout
    while time.monotonic() < until:
        while GLib.MainContext.default().iteration(False):
            pass
        result = get()
        if result:
            return result
        time.sleep(.04)
    raise AssertionError(f'Timed out waiting for {name}')


def registry(stack):
    proc = stack.enter_context(child(libexec/'at-spi2-registryd'))
    sp.run(['gdbus', 'wait', '--address', os.environ['AT_SPI_BUS_ADDRESS'],
            '--timeout', '5', 'org.a11y.atspi.Registry'], check=True)
    return proc


def control(*args):
    sp.run([home/'control', *args], check=True)


def read_tree(proc):
    def read():
        assert proc.poll() is None
        result = sp.run([sys.executable, '-B', Path(__file__).with_name('reconnect.py')],
                        capture_output=True, timeout=8, text=True)
        if result.returncode:
            if 'not enough values to unpack' in result.stderr:
                return None
            raise AssertionError(result.stderr)
        rows = json.loads(result.stdout)
        if any(r[2] == 'Session active' for r in rows):
            return rows
    return wait_for(read, 'independent reader snapshot')


def recovery():
    address = f'unix:path={home}/test-bus'
    os.environ['AT_SPI_BUS_ADDRESS'] = address
    with child(out/'accessible') as proc:
        # Navigate while the configured bus is missing. A later connection
        # must publish this page without an input event or another draw.
        wait_for(lambda: sp.run([home/'control','Plasma UI for Blood','68','235']).returncode == 0, 'offline input')
        time.sleep(.55)
        for attempt in range(2):
            with ExitStack() as bus:
                daemon = bus.enter_context(child('dbus-daemon', '--config-file='+str(home/'bus.conf'),
                    '--nofork', '--address='+address, '--print-address=1', stdout=sp.PIPE))
                assert daemon.stdout.readline()
                reg = registry(bus)
                start = time.monotonic()
                current = read_tree(proc)
                print('External reader', len(current), 'nodes, snapshot after registry ready',
                      round(time.monotonic()-start, 3), 's')
                if not attempt:
                    original = current
                    reg.terminate()
                    reg.wait(timeout=5)
                    time.sleep(.4)
                    registry(bus)
                    assert read_tree(proc) == original
                    print('Registry-only restart matched')
                else:
                    assert current == original
                    print('Full bus restart matched, same application process')
                    sp.run([sys.executable, '-B', Path(__file__).with_name('values.py')],
                           check=True, timeout=25)
                    control('Plasma UI for Blood')
                    assert proc.wait(timeout=6) == 0
                daemon.terminate()
                daemon.wait(timeout=5)
            time.sleep(.55)
    del os.environ['AT_SPI_BUS_ADDRESS']


def children(obj):
    return [obj.get_child_at_index(i) for i in range(obj.get_child_count())]


def find(obj, name, description=None):
    if obj.get_name() == name and (description is None or obj.get_description() == description):
        return obj
    for node in children(obj):
        if node and (result := find(node, name, description)):
            return result


def press(obj, name):
    button = wait_for(lambda: find(obj, name), name)
    assert button.get_n_actions() == 1 and button.do_action(0)


def registered(proc, count):
    def lookup():
        assert proc.poll() is None
        apps = [x for x in children(Atspi.get_desktop(0)) if x and x.get_name() == 'Plasma UI for Blood']
        if len(apps) == 1 and apps[0].get_child_count() == count:
            return apps[0]
    return wait_for(lookup, 'application registration')


def windows(env):
    with child(out/'windows', env=env) as proc:
        root = registered(proc, 2)
        frames = {x.get_name(): x for x in children(root)}
        assert set(frames) == {'First','Second'}
        a, b = frames['First'], frames['Second']
        press(a, 'Button')
        press(a, 'Add item')
        wait_for(lambda: find(a, 'Items: 1'), 'first action')
        assert not find(b, 'Add item')
        press(b, 'Button')
        wait_for(lambda: find(b, 'Items: 0'), 'independent second window')
        press(b, 'Slider & Toggle')
        amount = wait_for(lambda: find(b, 'Amount'), 'RTL slider')
        assert Atspi.Value.get_minimum_increment(amount) == .25
        Atspi.Value.set_current_value(amount, 1.17)
        wait_for(lambda: Atspi.Value.get_current_value(amount) == 1.25, 'RTL write')
        Atspi.Value.set_current_value(amount, 2.0)
        assert Atspi.Value.get_current_value(amount) == 1.25
        press(b, 'Remove slider')
        # Wait for libatspi to evict the retired subtree before walking it.
        wait_for(lambda: amount.get_state_set().contains(Atspi.StateType.DEFUNCT), 'slider retirement')
        wait_for(lambda: find(b, 'Items: 0'), 'removal with pending write')
        print('RTL fractional write and removal with queued write passed')
        # Exercise the reader in a second window while the first is sampling.
        press(a, 'Input Overlay')
        press(a, 'Start demo')
        wait_for(lambda: find(a, 'Stop demo'), 'active sample window')
        control('Second', 'Tab')
        def focus():
            return [name for _, _, name, focused in json.loads(snapshot(b)) if focused]
        focused = wait_for(focus, 'keyboard focus in quiet window')
        assert len(focused) == 1, focused
        # Read the changing branch directly. A whole-tree snapshot while
        # siblings are being replaced would race their removal.
        def rate():
            def current(node):
                label = node.get_name()
                if label and label.endswith(' evt/s') and label[0].isdigit():
                    return label
                for child in children(node):
                    if child and (value := current(child)):
                        return value
            return current(a)
        first_rate = wait_for(rate, 'activity')
        wait_for(lambda: (value := rate()) and value != first_rate, 'next activity reading')
        time.sleep(1.5)
        assert focus() == focused and find(b, 'Items: 0')
        press(a, 'Stop demo')
        wait_for(lambda: find(a, 'Start demo'), 'settled sample window')
        print('Reader focus remained on', focused, 'during independent demo ticks')
        # Give both windows the same IDs and opener, then nest only the
        # first and retire it while its child still owns the layer.
        for frame in (a, b):
            press(frame, 'Focus management')
            projects = wait_for(lambda: find(frame, 'Manage', 'Projects'), 'Projects action')
            assert projects.do_action(0)
            wait_for(lambda: find(frame, 'Disable view'), 'managed layer')
        press(a, 'Remove view…')
        wait_for(lambda: find(a, 'Cancel'), 'nested confirmation')
        assert not find(a, 'Disable view') and find(b, 'Disable view') and not find(b, 'Cancel')
        snapshot(root)
        control('First')
        wait_for(lambda: root.get_child_count() == 1, 'retirement of first frame')
        assert children(root) == [b] and b.get_index_in_parent() == 0
        assert find(b, 'Disable view') and not find(b, 'Cancel')
        press(b, 'Close')
        projects = wait_for(lambda: find(b, 'Manage', 'Projects'), 'surviving opener')
        wait_for(lambda: projects.get_state_set().contains(Atspi.StateType.FOCUSED), 'surviving focus return')
        print('Same-path dialogs isolated through nested close and window teardown')
        press(b, 'Button')
        press(b, 'Add item')
        wait_for(lambda: find(b, 'Items: 1'), 'survivor action')
        snapshot(root)
        control('Second')
        assert proc.wait(timeout=6) == 0
        print('Independent native frames, same control IDs, close and survivor routing passed')


def wayland(env):
    with child(out/'accessible', env=env) as proc:
        root = registered(proc, 1)
        frame, = children(root)
        press(frame, 'Button')
        button = wait_for(lambda: find(frame, 'Add item'), 'button')
        for node in (frame, button):
            local = Atspi.Component.get_extents(node, Atspi.CoordType.WINDOW)
            screen = Atspi.Component.get_extents(node, Atspi.CoordType.SCREEN)
            assert local.x >= 0 and local.y >= 0 and local.width > 0 and local.height > 0
            assert (screen.x,screen.y) == (-2**31,-2**31)
            assert (local.width,local.height) == (screen.width,screen.height)
            assert Atspi.Component.contains(node,local.x,local.y,Atspi.CoordType.WINDOW)
            assert not Atspi.Component.contains(node,0,0,Atspi.CoordType.SCREEN)
            print(node.get_name(), 'Wayland window rectangle', local.x, local.y, local.width, local.height)
        assert button.do_action(0)
        wait_for(lambda: find(frame, 'Items: 1'), 'Wayland action')
        snapshot(root)
        print('Wayland local geometry, unavailable global origin and action passed')


with ExitStack() as stack:
    is_x = os.getenv('PLASMA_PRIVATE_XVFB') == '1'
    if is_x:
        assert os.getenv('DISPLAY') and not os.getenv('WAYLAND_DISPLAY')
        recovery()
    else:
        assert not os.getenv('DISPLAY') and not os.getenv('WAYLAND_DISPLAY')
        stack.enter_context(child('kwin_wayland','--virtual','--no-lockscreen','--no-global-shortcuts',
                                  '--no-kactivities','--width','1280','--height','1024',
                                  '--socket','plasma-test', stdout=sp.DEVNULL, stderr=sp.DEVNULL))
        wait_for(lambda: (home/'plasma-test').is_socket(), 'private Wayland socket')
        os.environ['WAYLAND_DISPLAY'] = 'plasma-test'
    # Only the reader and registry receive the address. The unmodified
    # executable discovers the bus on its private session.
    env = dict(os.environ)
    if is_x:
        late = stack.enter_context(child(out/'accessible', env=env))
        wait_for(lambda: sp.run([home/'control','Plasma UI for Blood','68','235']).returncode == 0, 'late service input')
        time.sleep(.4)
    stack.enter_context(child(libexec/'at-spi-bus-launcher','--launch-immediately'))
    sp.run(['gdbus','wait','--session','--timeout','5','org.a11y.Bus'],check=True)
    reply = sp.check_output(['gdbus','call','--session','--dest','org.a11y.Bus','--object-path',
                             '/org/a11y/bus','--method','org.a11y.Bus.GetAddress'],text=True)
    os.environ['AT_SPI_BUS_ADDRESS'] = reply.split("'")[1]
    registry(stack)
    Atspi.init()
    try:
        if is_x:
            late_root = registered(late, 1)
            wait_for(lambda: find(late_root, 'Session active'), 'late service snapshot')
            control('Plasma UI for Blood')
            assert late.wait(timeout=6) == 0
            wait_for(lambda: late_root not in children(Atspi.get_desktop(0)), 'first application exit')
            print('Late session service discovery preserved the offline page')
            windows(env)
        else:
            wayland(env)
    finally:
        Atspi.exit()
