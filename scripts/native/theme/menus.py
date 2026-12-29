"""Private gallery, XTest and AT-SPI checks of menus, split buttons and context menus."""
import time
from gi.repository import Atspi
from contracts import observe
from more import Page
from toggle import Speech

TOGGLE, MENU = Atspi.Role.TOGGLE_BUTTON, Atspi.Role.MENU
ITEM, CHECK, RADIO = Atspi.Role.MENU_ITEM, Atspi.Role.CHECK_MENU_ITEM, Atspi.Role.RADIO_MENU_ITEM


def outline(p, name, *entries):
    """The menu holds its entries and headings directly."""
    menu = p.at(name, MENU)
    found = [menu.get_child_at_index(i) for i in range(menu.get_child_count())]
    found = [(n.get_name(), n.get_role()) for n in found]
    assert found == list(entries), found


def verify(h, mode):
    Atspi.init()
    try:
        theme = 'dark' if mode == 'speech' else mode
        h.path.parent.mkdir(parents=True, exist_ok=True)
        h.path.write_text(f"{ {'dark': 1000, 'light': 1101, 'contrast': 1200}[theme] }\n")
        with h.launch(h.reader) as (proc, stats, _):
            p = Page(h, h.until(h.app, 'registration'))
            p.click('Button')
            p.click('Menus', TOGGLE)
            p.at('More ways to save')
            if mode == 'speech':
                speak(h, p)
            else:
                windows(h, p, theme, proc, stats)
    finally:
        Atspi.exit()


def noted(p, words):
    p.h.until(lambda: any(n.get_name() == words for n in p.h.tree(p.root)), words)


def speak(h, p):
    voice = Speech()
    try:
        def say(what, *keys):
            for key in keys:
                h.control(key)
            h.drain(1.2)
            words = ' '.join(voice.read()).lower()
            print(what, words, flush=True)
            return words
        assert Atspi.Component.grab_focus(p.at('Edit'))
        assert 'edit' in say('button')
        assert 'undo' in say('open', 'Down')
        words = say('check', 'Down')
        assert 'wrap lines' in words and 'checked' in words, words
        words = say('submenu', 'Down')
        assert 'insert' in words and 'popup' in words and 'submenu' not in words, words
        assert 'date' in say('enter', 'Right')
        assert 'insert' in say('leave', 'Left')
        assert 'edit' in say('close', 'Escape')
        assert Atspi.Component.grab_focus(p.at('Save'))
        assert 'save' in say('action')
        assert 'more ways to save' in say('arrow', 'Tab')
        assert 'save as copy' in say('split', 'Down')
        assert 'more ways to save' in say('close split', 'Escape')
        assert Atspi.Component.grab_focus(p.at('Reading list'))
        assert 'reading list' in say('row')
        assert 'open' in say('context', 'Shift+F10')
        assert 'reading list' in say('close context', 'Escape')
        assert Atspi.Component.grab_focus(p.at('Options'))
        say('options')
        words = say('dialog', 'Return')
        assert 'note options' in words and 'newest first' in words, words
        words = say('dialog menu', 'Down')
        assert 'sort notes' in words and 'menu' in words and 'newest first' in words, words
        words = say('dialog next', 'Down')
        assert 'oldest first' in words and 'not selected' in words and 'unchecked' not in words, words
        assert 'newest first' in say('dialog close menu', 'Escape')
        assert 'options' in say('close dialog', 'Escape')
        p.click('Keyboard navigation')
        p.click('Command palette', TOGGLE)
        opener = 'Search commands   Ctrl K'
        assert Atspi.Component.grab_focus(p.at(opener))
        say('palette button')
        words = say('palette', 'Return')
        assert 'commands' in words and 'new note' in words, words
        words = say('palette next', 'Down')
        assert 'open recent' in words and '2 of 15' in words, words
        words = say('palette disabled', 'Down', 'Down', 'Down')
        assert 'zoom in' in words, words
        assert 'zoom in' in say('palette run', 'Return')
    finally:
        voice.log.close()


def windows(h, p, theme, proc, stats):
    out = h.out.parent/'menus'
    out.mkdir(parents=True, exist_ok=True)
    chosen = 0
    for narrow in (False, True):
        if narrow:
            h.control('narrow')
            h.drain(.35)
        box = (0, 0, 480, 470) if narrow else (0, 0, 820, 486)
        for compact in (False, True):
            if p.has('Compact density', Atspi.StateType.PRESSED, TOGGLE) != compact:
                p.click('Compact density', TOGGLE)
            tag = '-'.join((theme, 'narrow' if narrow else 'wide', 'compact' if compact else 'regular'))

            def capture(stage):
                h.control('motion', 5, 5)
                h.grab(box).save(out/f'{tag}-{stage}.png')
            capture('ready')
            p.click('Save')
            noted(p, 'Saved')
            p.click('More ways to save')
            p.focused('Save as copy', ITEM)
            outline(p, 'More ways to save', ('Save as copy', ITEM), ('Save as template', ITEM), ('Export as text', ITEM))
            capture('split')
            h.control('Down')
            h.control('Return')
            noted(p, 'Save as template')
            p.focused('More ways to save')
            p.click('Edit')
            p.focused('Undo', ITEM)
            outline(p, 'Edit', ('Undo', ITEM), ('Redo', ITEM), ('Wrap lines', CHECK), ('Insert', ITEM),
                    ('SORT BY', Atspi.Role.HEADING), ('Name', RADIO), ('Date changed', RADIO))
            assert p.has('Insert', Atspi.StateType.HAS_POPUP, ITEM) and p.has('Name', Atspi.StateType.CHECKED, RADIO)
            capture('edit')
            h.control('Escape')
            p.focused('Edit')
            assert Atspi.Component.grab_focus(p.at('Reading list'))
            h.control('Shift+F10')
            p.focused('Open', ITEM)
            capture('context')
            h.control('Escape')
            p.focused('Reading list')
            # A menu inside a dialog. Each Escape closes one layer.
            p.click('Options')
            sort = ('Newest first', 'Oldest first', 'By name')[chosen]
            p.focused(sort)
            h.control('Down')
            p.focused('Newest first', RADIO)
            for key in ('End', 'Right'):
                h.control(key)
            p.focused('By folder', CHECK)
            capture('dialog')
            h.control('Escape')
            p.focused('Group', ITEM)
            h.control('Escape')
            p.focused(sort)
            h.control('Down')
            chosen = (chosen+1) % 3
            sort = ('Newest first', 'Oldest first', 'By name')[chosen]
            p.click(sort, RADIO)
            p.focused(sort)
            h.control('Escape')
            p.focused('Options')
            if not narrow and not compact:
                idle = observe(h, proc, stats, lambda: time.sleep(3))
                print(theme, 'idle', idle, flush=True)
                assert not (idle.presents or idle.failures or idle.present_ns), idle
            print(tag, 'passed', flush=True)
