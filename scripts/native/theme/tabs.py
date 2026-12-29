"""Private gallery, XTest and AT-SPI checks of the vertical tabs and their panel."""
import time
from gi.repository import Atspi
from contracts import node, observe, target
from toggle import Speech

NAMES = ['General', 'Devices', 'Accounts', 'Advanced']


def verify(h, mode):
    Atspi.init()
    try:
        theme = 'dark' if mode == 'speech' else mode
        h.path.parent.mkdir(parents=True, exist_ok=True)
        code = {'dark': 1000, 'light': 1101, 'contrast': 1200}[theme]
        h.path.write_text(f"{code}\n")
        with h.launch(h.reader) as (proc, stats, _):
            root = h.until(h.app, 'registration')
            h.control(*target(h, root, 'Segmented control', Atspi.Role.PUSH_BUTTON))
            if mode == 'speech':
                speak(h, root)
            else:
                windows(h, root, theme, proc, stats)
    finally:
        Atspi.exit()


def related(item, kind):
    return [r.get_target(i) for r in item.get_relation_set() if r.get_relation_type() == kind
            for i in range(r.get_n_targets())]


def windows(h, root, theme, proc, stats):
    out = h.out.parent/'tabs'
    out.mkdir(parents=True, exist_ok=True)
    role, state, link = Atspi.Role, Atspi.StateType, Atspi.RelationType

    def has(name, flag, kind=role.PAGE_TAB):
        return node(h, root, name, kind).get_state_set().contains(flag)

    def focused(name, kind=role.PAGE_TAB):
        h.until(lambda: has(name, state.FOCUSED, kind), f'focus {name}')

    def opened(name):
        # The list holds the tabs directly, and only the open one has a panel.
        h.until(lambda: has(name, state.SELECTED), f'select {name}')
        strip = next(n for n in h.tree(root) if n.get_role() == role.PAGE_TAB_LIST)
        assert strip.get_state_set().contains(state.VERTICAL)
        tabs = [strip.get_child_at_index(i) for i in range(strip.get_child_count())]
        assert [t.get_name() for t in tabs] == NAMES
        assert [t.get_role() for t in tabs] == [role.PAGE_TAB]*4
        assert [t.get_index_in_parent() for t in tabs] == [0, 1, 2, 3]
        assert [t.get_state_set().contains(state.SELECTED) for t in tabs] == [n == name for n in NAMES]
        assert [t.get_state_set().contains(state.ENABLED) for t in tabs] == [True, True, False, True]
        boxes = [Atspi.Component.get_extents(t, Atspi.CoordType.WINDOW) for t in tabs]
        assert all(a.y+a.height <= b.y and a.x == b.x for a, b in zip(boxes, boxes[1:]))
        panels = [[p.get_name() for p in related(t, link.CONTROLLER_FOR)] for t in tabs]
        assert panels == [[name] if n == name else [] for n in NAMES], panels
        panel = related(tabs[NAMES.index(name)], link.CONTROLLER_FOR)[0]
        assert panel.get_role() == role.PANEL
        assert [t.get_name() for t in related(panel, link.CONTROLLED_BY)] == [name]

    for narrow in (False, True):
        if narrow:
            h.control('narrow')
            h.drain(.35)
        box = (0, 0, 480, 470) if narrow else (0, 0, 820, 486)
        for compact in (False, True):
            if has('Compact density', state.PRESSED, role.TOGGLE_BUTTON) != compact:
                h.control(*target(h, root, 'Compact density', role.TOGGLE_BUTTON))
            tag = '-'.join((theme, 'narrow' if narrow else 'wide', 'compact' if compact else 'regular'))
            opened('General')
            h.control(*target(h, root, 'General', role.PAGE_TAB))
            focused('General')
            # Manual: the arrows move focus only, past the disabled tab.
            h.control('Down')
            h.control('Down')
            focused('Advanced')
            opened('General')
            h.grab(box).save(out/f'{tag}-moved.png')
            h.control('Return')
            opened('Advanced')
            h.control('Tab')
            focused('Back to General', role.PUSH_BUTTON)
            h.control('Shift+Tab')
            focused('Advanced')
            h.grab(box).save(out/f'{tag}-opened.png')
            # An assistive press on another tab.
            assert node(h, root, 'Devices', role.PAGE_TAB).do_action(0)
            opened('Devices')
            if not narrow and not compact:
                idle = observe(h, proc, stats, lambda: time.sleep(3))
                print(theme, 'idle', idle, flush=True)
                assert not (idle.presents or idle.failures or idle.present_ns), idle
            h.control(*target(h, root, 'Back to General', role.PUSH_BUTTON))
            opened('General')
            print(tag, 'passed', flush=True)


def speak(h, root):
    voice = Speech()
    try:
        def say(what, *keys):
            for key in keys:
                h.control(key)
            h.drain(1.2)
            words = ' '.join(voice.read()).lower()
            print(what, '|', words, flush=True)
            return words
        assert Atspi.Component.grab_focus(node(h, root, 'Manual', Atspi.Role.PUSH_BUTTON))
        say('before')
        words = say('enter', 'Tab')
        assert 'general' in words and 'page tab' in words and '1 of 4' in words
        words = say('next', 'Down')
        assert 'devices' in words and 'page tab' in words and '2 of 4' in words
        words = say('past the disabled tab', 'Down')
        assert 'advanced' in words and '4 of 4' in words
        # Orca speaks a selection made with Space, not one made with Return.
        assert 'selected' in say('open', 'space')
        words = say('into the panel', 'Tab')
        assert words.index('advanced') < words.index('panel') < words.index('back to general')
        words = say('back to the tab', 'Shift+Tab')
        assert 'advanced' in words and 'page tab' in words
    finally:
        voice.log.close()
