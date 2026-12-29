"""Private gallery, XTest and AT-SPI checks of labels and navigation."""
import time
from gi.repository import Atspi
from contracts import node, observe, target
from toggle import Speech


def verify(h, speech):
    Atspi.init()
    try:
        for theme, code in [('dark', 1000), ('light', 1101), ('contrast', 1200)]:
            h.path.parent.mkdir(parents=True, exist_ok=True)
            h.path.write_text(f"{code}\n")
            with h.launch(h.reader) as (proc, stats, startup):
                root = h.until(h.app, 'registration')
                exercise(h, root, theme, speech, proc, stats)
            if speech:
                break
            h.until(lambda: not h.app(), 'exit')
    finally:
        Atspi.exit()


def exercise(h, root, theme, speech, proc, stats):
    out = h.out.parent/'labels'
    out.mkdir(parents=True, exist_ok=True)
    button, toggle, link = Atspi.Role.PUSH_BUTTON, Atspi.Role.TOGGLE_BUTTON, Atspi.Role.LINK
    label, heading = Atspi.Role.LABEL, Atspi.Role.HEADING
    state = Atspi.StateType

    def click(name, role=button):
        h.control(*target(h, root, name, role))

    def has(name, role, flag):
        return node(h, root, name, role).get_state_set().contains(flag)

    def focused(name, role=button):
        assert has(name, role, state.FOCUSED), name

    def passive(name, role=label):
        item = node(h, root, name, role)
        assert 'Action' not in item.get_interfaces(), name
        assert not item.get_state_set().contains(state.FOCUSABLE), name

    click('Status')
    # The small sorted table on this page reports its cells the same way.
    node(h, root, 'Archive', Atspi.Role.TABLE_CELL)
    table = next(n for n in h.tree(root) if n.get_role() == Atspi.Role.TABLE).get_table_iface()
    assert (table.get_n_rows(), table.get_n_columns()) == (6, 3)
    assert [table.get_accessible_at(1, i).get_name() for i in range(3)] == ['Backup', 'Ready', '208']
    assert [table.get_column_description(i) for i in range(3)] == ['Job', 'State', 'Files']
    if speech:
        owner = next(n for n in h.tree(root) if n.get_role() == Atspi.Role.TABLE)
        voice = Speech()
        try:
            assert Atspi.Component.grab_focus(owner)
            for key, said in [(None, 'table with 6 rows 3 columns'), ('Down', 'job, archive, 1 / 6'),
                              ('Right', 'state, ready, 1 / 6'), ('Down', 'state, ready, 2 / 6'), ('Up', 'state, ready, 1 / 6'),
                              ('Up', 'sort by state'), ('Return', 'sort by state ascending'),
                              ('Return', 'sort by state descending')]:
                if key:
                    h.control(key)
                h.drain(1.2)
                words = ' '.join(voice.read()).lower()
                print('table', key, words, flush=True)
                assert words.count(said) == 1, (said, words)
        finally:
            voice.log.close()
    for narrow in (False, True):
        if narrow:
            h.control('narrow')
            h.drain(.35)
        tag = theme + ('-narrow' if narrow else '-wide')
        box = (0, 0, 480, 470) if narrow else (0, 0, 820, 486)

        def capture(stage):
            h.grab(box).save(out/f'{tag}-{stage}.png')

        click('Labels')
        focused('Mark read')
        if speech:
            h.drain(.65)
            voice = Speech()
            try:
                for key, name in [('Tab', 'Voice'), ('Tab', 'Remove voice'), ('Return', 'Music'),
                                  ('Tab', 'View mix notes'), ('Return', 'Return to mix'),
                                  ('Return', 'View mix notes')]:
                    h.control(key)
                    h.drain(.65)
                    words = voice.read()
                    print(key, words, flush=True)
                    assert words.count(name) == 1, (name, words)
                    if name in ('View mix notes', 'Return to mix'):
                        assert any('link' in word.lower() for word in words), words
            finally:
                voice.log.close()
            return

        capture('unread')
        passive('Studio session', heading)
        for name in ('Ready', 'Unread notes: 128', 'Control + M', 'Command + M'):
            passive(name)
        target(h, root, 'Archive', link, enabled=False)
        target(h, root, 'Aux', toggle, enabled=False)
        assert not has('View mix notes', link, state.VISITED)
        assert has('Voice', toggle, state.PRESSED)
        h.control('space')
        focused('Mark unread')
        passive('Unread notes: 0')
        h.control('Tab')
        focused('Voice', toggle)
        h.control('space')
        assert not has('Voice', toggle, state.PRESSED)
        h.control('Tab')
        focused('Remove voice')
        h.control('Return')
        focused('Music', toggle)
        h.control('Ctrl+m')
        assert has('Music', toggle, state.PRESSED)
        passive('On air')
        capture('removed')
        if not narrow:
            h.drain(.35)
            idle = observe(h, proc, stats, lambda: time.sleep(3))
            active = observe(h, proc, stats, lambda: [h.control('space') for _ in range(8)])
            print(theme, 'idle', idle, '8 toggles', active, flush=True)
            assert not (idle.presents or idle.failures or idle.present_ns), idle
            assert 0 < idle.wakes <= 3 and idle.process_ns * 100 < idle.elapsed_ns, idle
            assert 8 <= active.presents <= 16 and not active.failures, active
        h.control('Tab')
        focused('View mix notes', link)
        assert node(h, root, 'View mix notes', link).do_action(0)
        h.drain(.3)
        focused('Return to mix', link)
        passive('Mix notes', heading)
        passive('Monitor setup', heading)
        passive('monitor = [voice, music]')
        capture('notes')
        h.control('Return')
        focused('View mix notes', link)
        assert has('View mix notes', link, state.VISITED)
        capture('visited')
        click('Add voice')
        focused('Voice', toggle)
        click('Voice', toggle)
        assert has('Voice', toggle, state.PRESSED)
        click('View mix notes', link)
        click('Return to mix', link)
        click('Back')
        focused('Labels')
        print(tag, 'passed', flush=True)
