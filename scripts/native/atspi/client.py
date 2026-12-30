"""External AT-SPI reader. No inspection of in-process Blood state."""
import os
from pathlib import Path
import subprocess as sp
import sys
import time
import gi
from reconnect import snapshot
from speech import Speech

gi.require_version('Atspi', '2.0')
from gi.repository import Atspi, GLib, Gio

if not __debug__:
    raise RuntimeError('The AT-SPI test requires Python assertions')
assert os.environ['PLASMA_PRIVATE_ATSPI'] == '1' and os.environ['PLASMA_PRIVATE_XVFB'] == '1'
assert not os.getenv('WAYLAND_DISPLAY')
session = Gio.bus_get_sync(Gio.BusType.SESSION)
address, = session.call_sync('org.a11y.Bus', '/org/a11y/bus', 'org.a11y.Bus', 'GetAddress',
                             None, GLib.VariantType.new('(s)'), Gio.DBusCallFlags.NONE, 5000, None).unpack()
assert address and address != os.environ['DBUS_SESSION_BUS_ADDRESS']
# Check wire data independently of libatspi's event decoding. The stock
# adapter only sends three arguments on the session bus.
bus = Gio.DBusConnection.new_for_address_sync(
    address, Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION,
    None, None)
payloads = set()
wire_events = {'StateChanged', 'ChildrenChanged', 'Announcement', 'TextChanged',
               'TextCaretMoved', 'TextSelectionChanged'}


def signal(_connection, _sender, _path, _interface, member, args):
    if member in wire_events:
        payloads.add((member, args.get_type_string()))


bus.signal_subscribe(None, 'org.a11y.atspi.Event.Object', None, None, None, Gio.DBusSignalFlags.NONE, signal)
Atspi.init()
context = GLib.MainContext.default()
desktop = Atspi.get_desktop(0)
events = []
announcements = []
field_events = []
entry = None
sample = 'Aé🚀e\u0301Z'
edited = 'Aqe\u0301Z'
# Character offsets are code points. A single Left traverses e + acute.
field_steps = {
    'hint': ('linux-gaming', 12, None),
    'selected': ('linux-gaming', 12, (0, 12)),
    'error': ('', 0, None),
    'repeat': (' ', 1, None),
    'corrected': (' x', 2, None),
    'unicode': (sample, 6, None),
    'caret': (sample, 1, None),
    'forward': (sample, 3, (1, 3)),
    'replace': (edited, 2, None),
    'reverse': (edited, 2, (2, 5)),
    'blurred': (edited, -1, None),
    'refocused': (edited, 5, None),
    'unchanged': (edited, 5, None),
    'bidi': ('ab אבג cd', 9, None),
    'split': ('ab אבג cd', 4, (1, 4)),
}


def observe(event, *_):
    events.append((event.type, event.detail1))
    if event.type.startswith('object:text-') and event.source == entry:
        field_events.append((event.type[7:], event.detail1, event.detail2, event.any_data))
    if event.type == 'object:announcement':
        announcements.append((event.any_data, event.detail1))
        print('announcement', announcements[-1], flush=True)


listener = Atspi.EventListener.new(observe)
for kind in ['window:activate', 'window:deactivate', 'window:destroy',
             'object:state-changed:focused', 'object:state-changed:checked', 'object:children-changed',
             'object:announcement', 'object:text-changed', 'object:text-caret-moved',
             'object:text-selection-changed']:
    assert listener.register(kind)


def drain(seconds):
    end = time.monotonic()+seconds
    while time.monotonic() < end:
        while context.iteration(False):
            pass
        time.sleep(.01)


def tree(obj, depth=0):
    assert depth < 30
    yield obj
    for i in range(obj.get_child_count()):
        child = obj.get_child_at_index(i)
        if child:
            yield from tree(child, depth+1)


def state(obj, flag):
    return obj.get_state_set().contains(flag)


def reconnect(root):
    current = snapshot(root)
    fresh = sp.check_output([sys.executable, '-B', Path(__file__).with_name('reconnect.py')],
                            timeout=10, text=True)
    assert fresh.strip() == current, 'New reader sees a different tree'
    print('New reader matched traversal, parents, roles, names and focus')


def action_checks():
    # The XTest driver has not started. Only accessibility actions can change
    # pages, increment the counter or open and dismiss the modal.
    until = time.monotonic() + 12
    while True:
        drain(.25)
        apps = (desktop.get_child_at_index(i) for i in range(desktop.get_child_count()))
        root = next((x for x in apps if x and x.get_name() == 'Plasma UI for Blood'), None)
        if root and root.get_child_count():
            break
        assert time.monotonic() < until, 'Private gallery did not register'

    def buttons():
        drain(.3)
        return {node.get_name(): node for node in tree(root) if node.get_role() == Atspi.Role.PUSH_BUTTON}

    def press(node):
        assert node.get_n_actions() == 1 and node.get_localized_name(0) == 'click'
        assert node.do_action(0), node.get_name()

    def assert_items(count):
        drain(.4)
        labels = [node.get_name() for node in tree(root) if node.get_role() == Atspi.Role.LABEL]
        assert [s for s in labels if s.startswith('Items: ')] == [f'Items: {count}'], labels

    def reject_old(node):
        try:
            assert not node.do_action(0)
        except GLib.Error as error:
            # The bridge may already have unregistered the defunct object.
            assert state(node, Atspi.StateType.DEFUNCT), error

    sp.run([sys.executable, "-B", Path(__file__).with_name("values.py")], check=True, timeout=25)
    press(buttons()['Button'])
    page = buttons()
    add = page['Add item']
    locked = page['Unavailable']
    assert not state(locked, Atspi.StateType.ENABLED)
    assert locked.get_n_actions() == 0
    # This ATK bridge can acknowledge even an invalid request. Both buttons
    # would increment the same counter if either press reached the application.
    print('Disabled and invalid request acknowledgements', locked.do_action(0), add.do_action(1))
    assert_items(0)
    press(add)
    assert_items(1)
    press(page['Confirmation'])
    review = buttons()
    assert 'Add item' not in review
    reject_old(add)
    press(review['Review test…'])
    modal = buttons()
    assert set(modal) == {'Cancel', 'Start test'}, sorted(modal)
    reconnect(root)
    reject_old(review['Button'])
    assert set(buttons()) == {'Cancel', 'Start test'}
    press(modal['Cancel'])
    press(buttons()['Button'])
    assert_items(1)
    press(buttons()['Appearance'])
    print('AT-SPI only: exactly one item, disabled, invalid, stale and modal checks passed', flush=True)
    return root


def check_note(note):
    assert entry.get_name() == 'Source name', entry.get_name()
    related = [relation.get_target(i) for relation in entry.get_relation_set()
               if relation.get_relation_type() == Atspi.RelationType.DESCRIBED_BY
               for i in range(relation.get_n_targets())]
    names = [x.get_name() for x in related]
    assert names == [note], names


def box(node, space=Atspi.CoordType.WINDOW):
    r = Atspi.Component.get_extents(node, space)
    return r.x, r.y, r.width, r.height


def check_window(nodes, step):
    frame, = [n for n in nodes if n.get_role() == Atspi.Role.FRAME]
    assert 'Component' in frame.get_interfaces()
    assert state(frame, Atspi.StateType.ACTIVE) == (step != 'inactive')
    if step == 'inactive':
        assert not any(state(n, Atspi.StateType.FOCUSED) for n in nodes)
    moved = step in ('inactive', 'moved')
    left, top, w, h = (71, 49, 880, 540) if moved else (0, 0, 820, 486)
    assert box(frame) == (0, 0, w, h), box(frame)
    assert box(frame, Atspi.CoordType.SCREEN) == (left, top, w, h)
    switches = [n for n in nodes if n.get_role() == Atspi.Role.CHECK_BOX]
    assert [n.get_name() for n in switches] == ['Keyboard', 'Session active']
    for item in switches:
        x, y, width, height = box(item)
        assert width > 0 and height > 0 and 0 <= x < w and 0 <= y < h
        assert box(item, Atspi.CoordType.SCREEN) == (left+x, top+y, width, height)
        assert Atspi.Component.contains(item, x, y, Atspi.CoordType.WINDOW)
        assert not Atspi.Component.contains(item, x+width, y, Atspi.CoordType.WINDOW)
        assert item.get_parent().get_child_at_index(item.get_index_in_parent()) == item
    print('window', step, box(frame, Atspi.CoordType.SCREEN), [box(n) for n in switches])
    if step == 'restored':
        assert Atspi.Component.grab_focus(switches[0])
        drain(.3)
        assert state(switches[0], Atspi.StateType.FOCUSED)
        assert state(switches[0], Atspi.StateType.CHECKED)


def check_entry(step):
    value, caret, selection = field_steps[step]
    text = Atspi.Text
    actual = text.get_text(entry, 0, -1)
    length = text.get_character_count(entry)
    position = text.get_caret_offset(entry)
    count = text.get_n_selections(entry)
    span = None
    if count:
        r = text.get_selection(entry, 0)
        span = (r.start_offset, r.end_offset)
    drain(.08)
    print('field', step, repr(actual), length, position, span, field_events, flush=True)
    assert length == len(value) and actual == value
    assert position == caret and span == selection and count == int(selection is not None)
    assert state(entry, Atspi.StateType.FOCUSED) == (step != 'blurred')
    if selection:
        assert text.get_text(entry, *span) == value[slice(*span)]
    if step in ('bidi', 'split'):
        x, y, w, h = box(entry)
        assert 0 <= x < x + w <= 820 and 0 <= y < y + h <= 486
        if step == 'split':
            assert text.get_text(entry, *span) == 'b א'
            assert any(e[0] == 'text-selection-changed' for e in field_events)
    if step == 'unicode':
        assert [text.get_character_at_offset(entry, i) for i in range(length)] == list(map(ord, value))
        assert text.get_text(entry, 1, 3) == 'é🚀'
        assert text.get_text(entry, 3, 5) == 'e\u0301'
    if step == 'replace':
        changes = [e for e in field_events if e[0].startswith('text-changed:')]
        assert changes == [('text-changed:delete', 1, 2, 'é🚀'),
                           ('text-changed:insert', 1, 1, 'q')], changes
    if step in ('caret', 'forward', 'reverse', 'selected', 'blurred', 'refocused', 'unchanged'):
        assert not any(e[0].startswith('text-changed:') for e in field_events)
    if step in ('caret', 'forward', 'replace', 'refocused'):
        assert any(e[:2] == ('text-caret-moved', caret) for e in field_events)
    if step in ('selected', 'forward', 'replace', 'reverse', 'blurred'):
        assert any(e[0] == 'text-selection-changed' for e in field_events)
    if step == 'unchanged':
        assert not field_events
    field_events.clear()


def capture(step):
    if step in ('forward', 'error', 'locked', 'split') and (theme := os.environ.get('PLASMA_ATSPI_CAPTURE')):
        from PIL import ImageGrab
        assert theme in ('dark', 'light')
        out = Path('docs/screenshots/bridge')
        out.mkdir(parents=True, exist_ok=True)
        frame = ImageGrab.grab(bbox=(0, 0, 820, 486), xdisplay=os.environ['DISPLAY'])
        assert frame.getpixel((1, 1))[:3] == ((11, 11, 11) if theme == 'dark' else (244, 245, 247))
        name = {'split': 'bidi', 'forward': 'selection', 'error': 'validation', 'locked': 'switches'}[step]
        frame.save(out / f'{theme}-{name}.png')
        if step == 'split':
            # Above the ink, blue selection must cover b+space and alef,
            # leaving the two intervening Hebrew letters unselected.
            from itertools import groupby
            x, y, width, height = box(entry)
            band = frame.crop((x + 4, y + 4, x + width - 4, y + 5))
            spans = []
            left = 0
            for selected, pixels in groupby((band.getpixel((i, 0)) for i in range(band.width)), lambda rgb: rgb[2] - rgb[0] > 24):
                length = len(list(pixels))
                if selected and length >= 4:
                    spans.append((left, left + length))
                left += length
            print('Selection bands', spans, flush=True)
            assert len(spans) == 2 and spans[1][0] - spans[0][1] >= 4, spans


def check(step):
    global entry
    drain(.35)
    if step in field_steps and step != 'hint':
        check_entry(step)
        note = 'Error: Enter a source name.' if step in ('error', 'repeat') else 'Use the same name in OBS.'
        check_note(note)
        assert len(announcements) == (0 if step == 'selected' else 1), announcements
        return
    applications = [desktop.get_child_at_index(i) for i in range(desktop.get_child_count())]
    app = next((x for x in applications if x and x.get_name() == 'Plasma UI for Blood'), None)
    assert app, f'No Plasma UI for Blood application in {[x.get_name() for x in applications if x]}'
    assert app.get_role() == Atspi.Role.APPLICATION
    nodes = list(tree(app))
    if step in ('moved', 'filtered', 'picked'):
        reconnect(app)
    assert any(x.get_role() == Atspi.Role.FRAME for x in nodes)
    print(step, 'count', len(nodes), 'events', len(events), flush=True)
    for node in nodes:
        if node.get_role() in (Atspi.Role.CHECK_BOX, Atspi.Role.ENTRY) or state(node, Atspi.StateType.FOCUSED):
            print(node.get_role_name(), node.get_name(), 'focused', state(node, Atspi.StateType.FOCUSED),
                  'checked', state(node, Atspi.StateType.CHECKED), 'enabled', state(node, Atspi.StateType.ENABLED), flush=True)
    if step in ('switches', 'inactive', 'moved', 'restored'):
        check_window(nodes, step)
    if step in ('switches','focused','locked'):
        switches = {x.get_name(): x for x in nodes if x.get_role() == Atspi.Role.CHECK_BOX}
        assert 'Keyboard' in switches and 'Session active' in switches
        assert state(switches['Keyboard'], Atspi.StateType.CHECKED) == (step == 'switches')
        assert state(switches['Keyboard'], Atspi.StateType.ENABLED) == (step != 'locked')
        assert state(switches['Session active'], Atspi.StateType.CHECKED) == (step == 'locked')
        if step != 'switches':
            assert state(switches['Session active'], Atspi.StateType.FOCUSED)
    elif step in ('filtered','picked'):
        assert not any(x.get_name() == 'Session active' for x in nodes)
        focused = [x for x in nodes if state(x, Atspi.StateType.FOCUSED)]
        assert len(focused) == 1 and focused[0].get_role() == Atspi.Role.PUSH_BUTTON
        assert focused[0].get_name() == 'Clavier mécanique sans fil · Édition internationale avec pavé numérique  /  event147'
        assert any(x.get_role() == Atspi.Role.ENTRY and x.get_name() == 'Filter devices'
                   for x in nodes) == (step == 'filtered')
    elif step in ('mixed','all'):
        switches = {x.get_name(): x for x in nodes if x.get_role() == Atspi.Role.CHECK_BOX}
        parent = switches['Select all']
        assert state(parent, Atspi.StateType.FOCUSED)
        assert state(parent, Atspi.StateType.INDETERMINATE) == (step == 'mixed')
        assert state(parent, Atspi.StateType.CHECKED) == (step == 'all')
        assert not state(switches['Protected files'], Atspi.StateType.ENABLED)
    elif step == 'typography':
        focused = [x for x in nodes if state(x, Atspi.StateType.FOCUSED)]
        assert len(focused) == 1 and focused[0].get_role() == Atspi.Role.TOGGLE_BUTTON
        assert focused[0].get_name() == 'Typography'
        assert not state(focused[0], Atspi.StateType.PRESSED)
        assert not state(focused[0], Atspi.StateType.CHECKED)
    elif step == 'hint':
        focused = [x for x in nodes if state(x, Atspi.StateType.FOCUSED)]
        assert len(focused) == 1 and focused[0].get_role() == Atspi.Role.ENTRY
        entry = focused[0]
        check_note('Use the same name in OBS.')
        assert not announcements
        for node in nodes:
            assert ('Text' in node.get_interfaces()) == (node.get_role() == Atspi.Role.ENTRY)
        check_entry(step)
    elif step in ('status','changed'):
        assert not any(x.get_role() == Atspi.Role.ENTRY and x.get_name() == 'Source name' for x in nodes)
        assert state(entry, Atspi.StateType.DEFUNCT)
        try:
            assert not Atspi.Text.get_text(entry, 0, -1)
        except GLib.Error:
            pass  # Removal can also unregister the path entirely.
        assert len(announcements) == (2 if step == 'status' else 3), announcements


out = Path('build/native')
app = sp.Popen([out/'accessible'])
drive = None
try:
    root = action_checks()
    speech = Speech() if os.getenv('PLASMA_ORCA') == '1' else None
    drive = sp.Popen([out/'drive','atspi'], stdin=sp.PIPE, stdout=sp.PIPE, text=True)
    for step in ('switches','inactive','moved','restored','focused','locked','filtered','picked','mixed','all',
                 'typography',*field_steps,'status','changed'):
        assert drive.stdout.readline().strip() == step
        check(step)
        capture(step)
        if speech:
            speech.check(step)
        drive.stdin.write('\n')
        drive.stdin.flush()
    assert drive.wait(timeout=5) == app.wait(timeout=5) == 0
    drain(.3)
    if speech:
        speech.finish()
    assert not any(desktop.get_child_at_index(i) == root for i in range(desktop.get_child_count()))
    assert {'window:activate', 'window:deactivate', 'window:destroy'} <= {k for k, _ in events}
    print('event kinds', sorted({kind for kind, _ in events}))
    assert ('object:state-changed:focused',1) in events
    assert ('object:state-changed:checked',1) in events
    assert any(kind == 'object:children-changed:remove' for kind,_ in events)
    print('accessibility bus payloads', sorted(payloads))
    assert payloads == {(kind, '(siiva{sv})') for kind in wire_events}
    assert announcements == [('Enter a source name.', Atspi.Live.ASSERTIVE),
                              ('Connected', Atspi.Live.POLITE), ('Connecting', Atspi.Live.POLITE)]
    print('Independent AT-SPI checks passed')
finally:
    for proc in (drive, app):
        if proc is not None and proc.poll() is None:
            proc.kill()
            proc.wait()
