"""Private gallery, XTest and AT-SPI checks of text selection."""
import subprocess
import time
from gi.repository import Atspi
from contracts import node, observe, target
from toggle import Speech

region = 'Release notes'
first = 'Mixer 2.4'
body = 'Each channel now remembers'
last = 'Settings from version 1'


def verify(h, mode):
    Atspi.init()
    try:
        theme = 'dark' if mode == 'speech' else mode
        code = {'dark': 1000, 'light': 1101, 'contrast': 1200}[theme]
        h.path.parent.mkdir(parents=True, exist_ok=True)
        h.path.write_text(f"{code}\n")
        with h.launch(h.reader) as (proc, stats, startup):
            root = h.until(h.app, 'registration')
            exercise(h, root, theme, mode == 'speech', proc, stats)
    finally:
        Atspi.exit()


def exercise(h, root, theme, speech, proc, stats):
    out = h.out.parent/'selection'
    out.mkdir(parents=True, exist_ok=True)
    role, state = Atspi.Role, Atspi.StateType
    button, toggle = role.PUSH_BUTTON, role.TOGGLE_BUTTON

    def click(name, kind=button):
        h.control(*target(h, root, name, kind))

    def has(name, flag, kind=button):
        return node(h, root, name, kind).get_state_set().contains(flag)

    def keys(*names):
        for key in names:
            h.control(key)

    def named(prefix):
        return [n for n in h.tree(root) if (n.get_name() or '').startswith(prefix)]

    def extents(prefix):
        items = named(prefix)
        assert len(items) == 1, (prefix, [(n.get_name(), n.get_role_name()) for n in items])
        return Atspi.Component.get_extents(items[0], Atspi.CoordType.WINDOW)

    def copied():
        """The clipboard must have an owner after Copy."""
        try:
            h.control('unowned')
        except subprocess.CalledProcessError as e:
            assert e.returncode == 7, e.returncode
        else:
            raise AssertionError('nothing copied')

    click('Text field')
    click('Inputs')
    for narrow in (False, True):
        if narrow:
            h.control('narrow')
            h.drain(.35)
        box = (0, 0, 480, 470) if narrow else (0, 0, 820, 486)
        for compact in (False, True):
            if has('Compact density', state.PRESSED, toggle) != compact:
                click('Compact density', toggle)
            tag = '-'.join((theme, 'narrow' if narrow else 'wide', 'compact' if compact else 'regular'))

            def capture(stage):
                h.grab(box).save(out/f'{tag}-{stage}.png')

            click('Notes')
            h.drain(.2)
            if speech:
                for n in h.tree(root):
                    print(n.get_role_name(), repr(n.get_name()), repr(n.get_description()), flush=True)
                h.drain(.8)
                voice = Speech()
                try:
                    keys('Shift+Tab')
                    h.drain(1)
                    print('away', voice.read(), flush=True)
                    keys('Tab')
                    h.drain(1.2)
                    entered = voice.read()
                    print('entered', entered, flush=True)
                    keys('Ctrl+a', 'Ctrl+c')
                    h.drain(1.2)
                    done = voice.read()
                    print('copy', done, flush=True)
                    assert region in ' '.join(entered), entered
                    assert 'Copied' in ' '.join(done), done
                finally:
                    voice.log.close()
                return
            # Readers get whole paragraphs, and the region holds focus.
            focused = [n for n in h.tree(root) if n.get_state_set().contains(state.FOCUSED)]
            assert len(focused) == 1 and region in (focused[0].get_name(), focused[0].get_description()), \
                [(n.get_name(), n.get_role_name()) for n in focused]
            assert len(named(body)) == 1 and named(body)[0].get_name().endswith('when it returns.')
            assert not has('Copy', state.ENABLED)
            capture('caret')
            r = extents(body)
            y = r.y+8
            if not narrow and not compact:
                # Ctrl+C without a selection leaves the clipboard alone.
                h.control('unowned')
                keys('Ctrl+c')
                h.control('unowned')
            # Drag across the caption into the paragraph.
            top = extents('Released 14')
            h.control(top.x+30, top.y+6, r.x+150, y+20)
            assert has('Copy', state.ENABLED)
            capture('drag')
            # Double click selects a word. Triple click selects the paragraph.
            h.drain(.6)
            h.control(r.x+60, y)
            h.drain(.6)
            assert not has('Copy', state.ENABLED)
            for clicks in (2, 3):
                h.drain(.7)
                multi(h, r.x+60, y, clicks)
                assert has('Copy', state.ENABLED)
                capture('word' if clicks == 2 else 'paragraph')
            keys('Escape')
            assert not has('Copy', state.ENABLED)
            keys('Shift+Right')
            assert has('Copy', state.ENABLED)
            click('Select all')
            capture('all')
            keys('Ctrl+c')
            node(h, root, 'Copied', button)
            copied()
            keys('Right')
            node(h, root, 'Copy', button)
            h.drain(.2)
            # The caret sits at the end of the text, so its paragraph must show.
            e = extents(last)
            assert e.y >= 0 and e.y+e.height <= box[3], (tag, e.y, e.height)
            capture('end')
            if not narrow and not compact:
                keys('Ctrl+Home')
                h.drain(.4)
                idle = observe(h, proc, stats, lambda: time.sleep(3))
                active = observe(h, proc, stats, lambda: keys(*(['Shift+Right']*8)))
                print(theme, 'idle', idle, '8 moves', active, flush=True)
                assert not (idle.presents or idle.failures or idle.present_ns), idle
                assert idle.process_ns * 100 < idle.elapsed_ns, idle
                assert 8 <= active.presents <= 24 and not active.failures, active
            keys('Ctrl+Home')
            h.drain(.2)
            keys('Shift+Tab')
            assert has('Done', state.FOCUSED)
            keys('space')
            assert has('Notes', state.FOCUSED)
            print(tag, 'passed', flush=True)


def multi(h, x, y, clicks):
    """Press quickly enough for the host to count the clicks."""
    procs = [str(h.home/'control'), 'Plasma UI for Blood', 'multi', str(x), str(y), str(clicks)]
    subprocess.run(procs, check=True)
    h.drain(.2)
