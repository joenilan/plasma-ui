"""Private gallery, XTest and AT-SPI checks of the sign-in code."""
import subprocess
import time
from gi.repository import Atspi
from contracts import node, observe, target
from toggle import Speech

label = 'Six-digit code'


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
    out = h.out.parent/'otp'
    out.mkdir(parents=True, exist_ok=True)
    role, state = Atspi.Role, Atspi.StateType
    button, toggle, entry, secret = role.PUSH_BUTTON, role.TOGGLE_BUTTON, role.ENTRY, role.PASSWORD_TEXT

    def click(name, kind=button):
        h.control(*target(h, root, name, kind))

    def has(name, flag, kind=button):
        return node(h, root, name, kind).get_state_set().contains(flag)

    def keys(*names):
        for key in names:
            h.control(key)

    def shows(text, kind=entry, focused=True):
        item = node(h, root, label, kind)
        actual = Atspi.Text.get_text(item, 0, -1)
        assert actual == text, (actual, text)
        assert item.get_state_set().contains(state.FOCUSED) == focused

    def slot(i, kind=entry):
        # Six square slots, two groups of three.
        r = Atspi.Component.get_extents(node(h, root, label, kind), Atspi.CoordType.WINDOW)
        size = (r.width-40)/6
        h.control(round(r.x+size*(i+.5)+6*i+(10 if i > 2 else 0)), round(r.y+r.height/2))

    def message(text):
        node(h, root, text, role.LABEL)

    def painted(text):
        # Every slot has an edge. Only the active one has the focus colour, on all four sides.
        r = Atspi.Component.get_extents(node(h, root, label, entry), Atspi.CoordType.WINDOW)
        image = h.grab((r.x-5, r.y-5, r.x+r.width+5, r.y+r.height+5)).convert('RGB')
        size, middle = (r.width-40)/6, image.height//2
        focus = (0, 108, 121) if theme == 'light' else (0, 229, 255)

        def lit(points):
            return any(all(abs(a-b) < 40 for a, b in zip(image.getpixel(p), focus)) for p in points)

        edged = []
        for i in range(6):
            left = 5+size*i+6*i+(10 if i > 2 else 0)
            x, near = round(left+size/2), range(-1, 3)
            assert len({image.getpixel((round(left+dx), middle)) for dx in range(-1, 4)}) > 1, i
            sides = [lit([(round(left)+d, middle) for d in near]), lit([(round(left+size)-1-d, middle) for d in near]),
                lit([(x, 5+d) for d in near]), lit([(x, image.height-6-d) for d in near])]
            assert all(sides) or not any(sides), (i, sides)
            if all(sides):
                edged.append(i)
            if i < len(text):
                # The digit sits in the middle of its slot.
                inside = image.crop((round(left)+3, 8, round(left+size)-3, image.height-8)).convert('L')
                fill = inside.getpixel((0, 0))
                ink = inside.point([255 if abs(c-fill) > 60 else 0 for c in range(256)]).getbbox()
                off = (ink[0]+ink[2]-inside.width)/2, (ink[1]+ink[3]-inside.height)/2
                assert max(map(abs, off)) <= 2.5, (i, off)
        assert edged == [len(text)], edged
        # The page outside the slots stays clear: no second ring.
        assert len({image.getpixel((x, 2)) for x in range(image.width)}) == 1, 'outer ring shows'
        for x in range(image.width):
            c = image.getpixel((x, middle))
            assert c[2] <= c[0]+80 or c[2] <= c[1]+40, 'native selection shows'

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

            click('Sign-in code')
            shows('')
            if speech:
                h.drain(.8)
                voice = Speech()
                try:
                    keys('1', '2')
                    h.drain(.75)
                    click('Verify')
                    h.drain(1.2)
                    print('open', voice.read(), flush=True)
                    click('Hide digits', toggle)
                    h.drain(.75)
                    voice.read()
                    click(label, role.LABEL)
                    h.drain(1)
                    keys('End', '7')
                    h.drain(1)
                    hidden = voice.read()
                    print('hidden', hidden, flush=True)
                    transcript = ' '.join(voice.utterances)
                    for phrase in (label, 'Enter all six digits', 'invalid entry', 'password'):
                        assert phrase in transcript, transcript
                    spoken = ' '.join(hidden)
                    assert not any(c in spoken for c in '0123456789'), hidden
                finally:
                    voice.log.close()
                return
            assert has(label, state.REQUIRED, entry)
            capture('empty')
            # Typing, movement, replacement and deletion.
            keys('1', '2', '3', '4')
            shows('1234')
            # The drawn digits repeat the editor and stay out of the tree.
            assert not [n for n in h.tree(root) if n.get_name() in ('1', '2', '3', '4', '\u2022')]
            capture('partial')
            painted('1234')
            keys('Home', '9')
            shows('9234')
            keys('Left', 'Delete')
            shows('234')
            keys('End', 'BackSpace')
            shows('23')
            keys('x')
            message('Use six digits. Spaces and dashes are fine.')
            assert has(label, state.INVALID_ENTRY, entry)
            shows('23')
            keys('4')
            assert not has(label, state.INVALID_ENTRY, entry)
            slot(1)
            keys('8')
            shows('284')
            slot(5)
            keys('5')
            shows('2845')
            # A malformed paste keeps the digits. A full one is checked.
            h.control('paste', '12a456')
            message('Use six digits. Spaces and dashes are fine.')
            shows('2845')
            h.control('paste', '111 111')
            message("That code didn't match. Try again.")
            shows('111111')
            assert has(label, state.INVALID_ENTRY, entry)
            capture('mismatch')
            keys('Ctrl+z')
            shows('111111')
            # Masked digits never reach the reader or the clipboard.
            click('Hide digits', toggle)
            click(label, role.LABEL)
            shows('******', secret)
            capture('masked')
            h.control('unowned')
            keys('Ctrl+a', 'Ctrl+c')
            h.control('unowned')
            keys('Ctrl+x')
            h.control('unowned')
            shows('******', secret)
            click('Hide digits', toggle)
            click(label, role.LABEL)
            shows('111111')
            if not narrow and not compact:
                idle = observe(h, proc, stats, lambda: time.sleep(3))
                active = observe(h, proc, stats, lambda: keys(*(['Left', 'Right']*4)))
                print(theme, 'idle', idle, '8 moves', active, flush=True)
                assert not (idle.presents or idle.failures or idle.present_ns), idle
                assert idle.process_ns * 100 < idle.elapsed_ns, idle
                assert 8 <= active.presents <= 16 and not active.failures, active
            keys('Ctrl+a', '2', '4', '6', '8', '1', '0')
            message('Code accepted.')
            assert not has(label, state.ENABLED, entry)
            assert has('Start over', state.FOCUSED)
            capture('accepted')
            keys('space')
            shows('')
            keys('Shift+Tab')
            assert has('Done', state.FOCUSED)
            keys('Tab', '1', 'Tab')
            assert has('Verify', state.FOCUSED)
            click('Verify')
            message('Enter all six digits.')
            shows('1')
            # An unmasked copy does claim the clipboard, so the check above works.
            if narrow and compact:
                keys('Ctrl+a', 'Ctrl+c')
                try:
                    h.control('unowned')
                except subprocess.CalledProcessError as e:
                    assert e.returncode == 7
                else:
                    raise AssertionError('unmasked copy')
            click('Done')
            assert has('Sign-in code', state.FOCUSED)
            print(tag, 'passed', flush=True)
