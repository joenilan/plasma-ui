"""Private gallery, XTest and AT-SPI checks of the pages behind More."""
import time
from gi.repository import Atspi
from contracts import node, observe, target
from toggle import Speech


class Page:
    def __init__(self, h, root):
        self.h, self.root = h, root

    def at(self, name, kind=Atspi.Role.PUSH_BUTTON):
        return node(self.h, self.root, name, kind)

    def click(self, name, kind=Atspi.Role.PUSH_BUTTON):
        self.h.control(*target(self.h, self.root, name, kind))

    def has(self, name, flag, kind=Atspi.Role.PUSH_BUTTON):
        return self.at(name, kind).get_state_set().contains(flag)

    def absent(self, name):
        self.h.until(lambda: name not in [n.get_name() for n in self.h.tree(self.root)], f'no {name}')

    def focused(self, name, kind=Atspi.Role.PUSH_BUTTON):
        self.h.until(lambda: self.has(name, Atspi.StateType.FOCUSED, kind), f'focus {name}')

    def value(self, name, number):
        item = self.at(name, Atspi.Role.SLIDER)
        self.h.until(lambda: Atspi.Value.get_current_value(item) == number, f'{name} {number}')


def accordion(p, capture):
    opened, enabled = Atspi.StateType.EXPANDED, Atspi.StateType.ENABLED
    box, toggle = Atspi.Role.CHECK_BOX, Atspi.Role.TOGGLE_BUTTON
    assert p.has('Input', opened) and not p.has('Network', opened)
    p.at('Monitor input', box)
    capture('open')
    p.click('Lock output', toggle)
    assert not p.has('Output', enabled)
    p.click('Network')
    p.absent('Monitor input')
    assert p.has('Network', opened) and not p.has('Input', opened)
    p.h.control('Up')
    p.focused('Input')
    capture('locked')
    p.h.control('space')
    p.at('Monitor input', box)
    p.click('Session details')
    assert p.has('Session details', opened)
    capture('details')


def interval(p, capture):
    kind = Atspi.Role.SLIDER
    p.value('Loop start', 25)
    p.value('Loop end', 75)
    capture('ready')
    assert Atspi.Component.grab_focus(p.at('Loop start', kind))
    p.focused('Loop start', kind)
    p.h.control('End')
    p.value('Loop start', 70)
    p.value('Loop end', 75)
    p.h.control('Tab')
    p.focused('Loop end', kind)
    p.h.control('Up')
    p.value('Loop end', 76)
    capture('moved')


def say_accordion(p, say):
    p.focused('Input')
    assert 'expanded' in say('focus')
    assert 'collapsed' in say('close', 'space')
    words = say('next', 'Down')
    assert 'output' in words and 'collapsed' in words


def say_interval(p, say):
    assert Atspi.Component.grab_focus(p.at('Loop start', Atspi.Role.SLIDER))
    words = say('lower')
    assert 'loop start' in words and '25 s' in words
    assert '26 s' in say('step', 'Up')
    words = say('upper', 'Tab')
    assert 'loop end' in words and '75 s' in words


def colors(p, capture):
    kind = Atspi.Role.SLIDER
    p.at('Saturation and value')
    p.value('Alpha', 192)
    capture('ready')
    p.click('Color swatches')
    p.h.control('Home')
    p.h.control('Right')
    assert Atspi.Component.grab_focus(p.at('Alpha', kind))
    p.focused('Alpha', kind)
    p.h.control('End')
    p.value('Alpha', 255)
    p.h.until(lambda: any(n.get_name().startswith('#A99CF4   Contrast') for n in p.h.tree(p.root)), 'contrast')
    capture('changed')


def rating(p, capture):
    kind, toggle = Atspi.Role.SLIDER, Atspi.Role.TOGGLE_BUTTON
    p.value('Sound quality', 3)
    capture('three')
    assert Atspi.Component.grab_focus(p.at('Sound quality', kind))
    p.h.control('End')
    p.value('Sound quality', 5)
    p.h.control('Down')
    p.value('Sound quality', 4)
    capture('focus')
    p.h.control('Delete')
    p.value('Sound quality', 0)
    p.click('Read only', toggle)
    capture('read-only')


def pages(p, capture):
    chosen = Atspi.StateType.SELECTED
    assert p.has('Page 1', chosen) and not p.has('Previous page', Atspi.StateType.ENABLED)
    capture('first')
    p.click('Page 5')
    p.click('Next page')
    p.h.until(lambda: p.has('Page 6', chosen), 'page 6')
    capture('middle')
    p.click('Page 42')
    assert not p.has('Next page', Atspi.StateType.ENABLED)
    capture('last')


def path(p, capture):
    link = Atspi.Role.LINK
    capture('collapsed')
    p.click('Show ancestors')
    p.at('December', link)
    capture('open')
    p.click('Recordings', link)
    p.absent('December')
    p.at('Library', link)
    capture('visited')


def steps(p, capture):
    toggle = Atspi.Role.TOGGLE_BUTTON
    assert p.has('Input', Atspi.StateType.SELECTED) and not p.has('Finish', Atspi.StateType.ENABLED)
    capture('across')
    p.click('Test')
    assert p.has('Test', Atspi.StateType.SELECTED)
    if p.has('Vertical', Atspi.StateType.ENABLED, toggle):
        p.click('Vertical', toggle)
    capture('down')


def scroll(p, capture):
    names = [n for n in p.h.tree(p.root) if n.get_name() == 'Audio routes' and n.get_role() == Atspi.Role.SLIDER]
    assert len(names) == 2, len(names)
    down, across = names
    value = Atspi.Value.get_current_value
    capture('start')
    p.click('Audio routes')
    for key, bar, want in (('End', down, 1), ('Right', across, 1), ('Home', down, 0)):
        before = value(bar)
        p.h.control(key)
        p.h.until(lambda: (value(bar) > before) if want else value(bar) == 0, key)
        if key == 'Right':
            capture('moved')


def status_bar(p, capture):
    enabled = Atspi.StateType.ENABLED
    capture('connected')
    p.click('Mute mic')
    p.focused('Unmute mic')
    capture('muted')
    p.click('Disconnect')
    p.at('Reconnect')
    assert not p.has('Unmute mic', enabled)
    capture('lost')
    p.click('Reconnect')
    p.at('Disconnect')
    assert p.has('Unmute mic', enabled)


def say_status_bar(p, say):
    assert Atspi.Component.grab_focus(p.at('Mute mic'))
    assert 'mute mic' in say('action')
    assert Atspi.Component.grab_focus(p.at('Disconnect'))
    say('button')
    assert 'beacn mic disconnected' in say('lost', 'space')


def toolbar(p, capture):
    opened, enabled = Atspi.StateType.EXPANDED, Atspi.StateType.ENABLED
    box = Atspi.Role.CHECK_BOX
    assert not p.has('Edit', enabled) and not p.has('Record', enabled)
    capture('ready')
    p.click('File')
    p.at('New', Atspi.Role.MENU_ITEM)
    assert p.has('File', opened)
    capture('menu')
    # Arrows move between open menus and skip the disabled one.
    p.h.control('Right')
    p.at('Mixer', Atspi.Role.MENU_ITEM)
    p.absent('Export')
    p.h.control('Escape')
    p.absent('Mixer')
    p.focused('View')
    # The binding belongs to the logical command even when Loop is in More.
    for _ in range(2):
        p.h.control('Ctrl+Shift+l')
        p.at('Loop', Atspi.Role.LABEL)
        p.focused('View')
    p.click('Use vertical toolbar')
    p.at('Use horizontal toolbar')
    p.click('Mute', box)
    p.h.until(lambda: p.has('Mute', Atspi.StateType.CHECKED, box), 'mute')
    capture('vertical')
    p.click('Use horizontal toolbar')
    p.at('Use vertical toolbar')


def say_toolbar(p, say):
    assert Atspi.Component.grab_focus(p.at('File'))
    assert 'file' in say('menu')
    assert 'view' in say('next', 'Right')
    assert 'mixer' in say('open', 'Down')
    assert 'view' in say('close', 'Escape')


def tree(p, capture):
    capture('ready')
    p.h.control(*spot(p, 'Microphone'))
    p.h.control('Down')
    capture('moved')
    p.h.control('Return')
    p.h.until(lambda: any(n.get_name() == 'Opened audio' for n in p.h.tree(p.root)), 'opened')
    p.h.control('Left')
    p.h.control('Left')
    p.absent('Microphone')
    capture('closed')


def spot(p, name):
    """The middle of a passive label."""
    item = next(n for n in p.h.tree(p.root) if n.get_name() == name)
    box = Atspi.Component.get_extents(item, Atspi.CoordType.WINDOW)
    return box.x+box.width//2, box.y+box.height//2


def say_tree(p, say):
    p.h.control(*spot(p, 'Microphone'))
    words = say('row')
    assert 'microphone' in words and 'level 2' in words
    assert 'headphones' in say('next', 'Down')
    assert 'collapsed' in say('close', 'Left', 'Left')


def rows(p, capture):
    toggle, row = Atspi.Role.TOGGLE_BUTTON, Atspi.Role.LIST_ITEM

    def shown(name):
        p.h.until(lambda: any(name in (n.get_name(), n.get_description()) for n in p.h.tree(p.root)), name)
    shown('Track 2')
    capture('ready')
    p.click('Reveal track 500000')
    shown('Track 500000')
    capture('revealed')
    p.click('Even', toggle)
    shown('Track 500000')
    p.click('Loading', toggle)
    p.absent('Track 500000')
    capture('loading')
    p.click('Loading', toggle)
    shown('Track 500000')


def say_rows(p, say):
    assert Atspi.Component.grab_focus(p.at('Loading', Atspi.Role.TOGGLE_BUTTON))
    say('options')
    words = say('list', 'Tab')
    assert 'tracks' in words
    words = say('next', 'Down')
    assert 'track 2' in words and '1000000' in words


def workspace(p, capture):
    chosen = Atspi.StateType.SELECTED
    assert p.has('Tracks', chosen) and not p.has('Live', Atspi.StateType.ENABLED)
    capture('ready')
    p.click('Mixer')
    p.h.until(lambda: p.has('Mixer', chosen), 'mixer')
    handle = p.at('Sources', Atspi.Role.SLIDER)
    before = Atspi.Value.get_current_value(handle)
    assert Atspi.Component.grab_focus(handle)
    p.focused('Sources', Atspi.Role.SLIDER)
    p.h.control('Right')

    def moved(way):
        return (Atspi.Value.get_current_value(p.at('Sources', Atspi.Role.SLIDER))-before)*way > 0
    p.h.until(lambda: moved(1), 'wider')
    p.h.control('Home')
    p.h.until(lambda: moved(-1), 'collapsed')
    capture('collapsed')
    p.h.control('Return')
    p.click('Toggle navigation')
    p.click('Mixer')
    capture('icons')
    p.click('Toggle navigation')


def say_workspace(p, say):
    assert Atspi.Component.grab_focus(p.at('Tracks'))
    words = say('entry')
    assert 'tracks' in words
    assert 'mixer' in say('next', 'Down')
    assert Atspi.Component.grab_focus(p.at('Sources', Atspi.Role.SLIDER))
    assert 'sources' in say('handle')
    say('resize', 'Right')


def navigation(p, capture):
    opened = Atspi.StateType.EXPANDED
    assert not p.has('Cloud', Atspi.StateType.ENABLED)
    p.at('View albums')
    capture('ready')
    p.click('Browse')
    p.at('All albums')
    assert p.has('Browse', opened)
    if p.narrow:
        def bounds(name):
            return Atspi.Component.get_extents(p.at(name), Atspi.CoordType.WINDOW)

        left, right = bounds('All albums'), bounds('All tracks')
        assert left.y == right.y and left.x + left.width < right.x
        assert left.y + left.height < bounds('Replace with albums').y
        last = bounds('Recent tracks')
        assert last.height >= 24 and last.y + last.height <= 448
    capture('panel')
    p.h.control('Escape')
    p.absent('All albums')
    p.focused('Browse')
    # Back returns focus to the control that opened the page.
    p.click('Recent tracks')
    p.focused('Return to Library')
    capture('pushed')
    p.click('Back to Library')
    p.focused('Recent tracks')
    p.click('Saved')
    p.click('Saved albums')
    p.focused('View tracks')
    p.absent('Saved albums')
    p.click('Start over')
    p.at('View albums')


def say_navigation(p, say):
    assert Atspi.Component.grab_focus(p.at('Browse'))
    assert 'browse' in say('trigger')
    assert 'expanded' in say('open', 'space')
    assert 'all albums' in say('enter', 'Tab')
    assert 'browse' in say('close', 'Escape')
    assert Atspi.Component.grab_focus(p.at('View albums'))
    say('link')
    assert 'view tracks' in say('push', 'space')
    assert 'view albums' in say('back', 'Alt+Left')


def code(p, capture):
    capture('ready')
    names = {n.get_name() for n in p.h.tree(p.root)}
    assert {'added', 'removed'} <= names, names
    p.click('Copy')
    p.click('Next change')
    p.h.until(lambda: any(n.get_name() == 'change 2 of 2' for n in p.h.tree(p.root)), 'change 2')
    p.click('Expand')
    p.at('Collapse')
    capture('expanded')
    p.click('Collapse')
    p.at('Expand')
    # The copied mark ends after two seconds. Idle is measured after that.
    p.h.drain(2.2)


def say_code(p, say):
    p.click('Copy')
    assert 'code copied' in say('copy')
    assert Atspi.Component.grab_focus(p.at('Next change'))
    assert 'next change' in say('button')
    assert 'change 2 of 2' in say('next', 'space')


def conversation(p, capture):
    capture('ready')
    name = 'Second take · Studio vocals · Café session final master.wav'
    p.click(f'Retry {name}')
    p.at(f'Open {name}')
    p.click('Receive message')
    p.at('Continue reply')
    capture('received')
    p.click('Continue reply')
    p.h.until(lambda: not p.has('Continue reply', Atspi.StateType.ENABLED), 'complete')
    assert Atspi.Component.grab_focus(p.at('Conversation'))
    p.h.control('Home')
    p.at('Jump to latest')
    p.h.drain(.3)
    capture('earlier')
    p.click('Jump to latest')
    p.absent('Jump to latest')


def say_conversation(p, say):
    assert Atspi.Component.grab_focus(p.at('Receive message'))
    say('button')
    assert 'new message' in say('receive', 'space')
    assert 'reply complete' in say('finish', 'space')
    assert Atspi.Component.grab_focus(p.at('Conversation'))
    assert 'conversation' in say('list')


def say_colors(p, say):
    p.at('Color swatches')
    assert Atspi.Component.grab_focus(p.at('Color swatches'))
    words = say('swatches')
    assert 'color swatches' in words and '1 of 8' in words
    assert '2 of 8' in say('next', 'Right')
    assert Atspi.Component.grab_focus(p.at('Saturation and value'))
    assert 'saturation' in say('plane')


def say_rating(p, say):
    assert Atspi.Component.grab_focus(p.at('Sound quality', Atspi.Role.SLIDER))
    words = say('rating')
    assert 'sound quality' in words and '3 of 5' in words
    assert '4 of 5' in say('up', 'Up')
    assert 'unrated' in say('clear', 'Delete')


def say_pages(p, say):
    assert Atspi.Component.grab_focus(p.at('Page 1'))
    words = say('page')
    assert 'page 1' in words and 'current page' in words
    assert 'page 2' in say('tab', 'Tab')


def say_path(p, say):
    assert Atspi.Component.grab_focus(p.at('Library', Atspi.Role.LINK))
    words = say('ancestor')
    assert 'library' in words and 'link' in words
    assert 'show ancestors' in say('more', 'Tab')


def say_scroll(p, say):
    assert Atspi.Component.grab_focus(p.at('Audio routes'))
    assert 'audio routes' in say('area')


def say_steps(p, say):
    assert Atspi.Component.grab_focus(p.at('Room'))
    words = say('step')
    assert 'room' in words and 'complete' in words
    words = say('current', 'Tab')
    assert 'input' in words and 'current' in words


def agent(p, capture):
    enabled, opened = Atspi.StateType.ENABLED, Atspi.StateType.EXPANDED
    capture('ready')
    p.click('Approve Save draft')
    p.absent('Approve Save draft')
    p.focused('Save draft')
    p.click('Save draft')
    p.h.until(lambda: p.has('Save draft', opened), 'tool open')
    p.h.control(*spot(p, 'Build'))
    p.click('Retry Build')
    p.absent('Retry Build')
    capture('retried')
    assert not p.has('Move up Proofread', enabled)
    p.click('Move down Proofread')
    p.focused('Cancel Proofread')
    p.h.until(lambda: p.has('Move up Proofread', enabled), 'moved')
    p.click('Cancel Proofread')
    p.absent('Cancel Proofread')
    p.focused('Cancel Export')
    capture('queue')


def say_agent(p, say):
    p.h.control(*spot(p, 'Read notes'))
    words = say('plan')
    assert 'read notes' in words and 'done' in words
    words = say('next', 'Down')
    assert 'build' in words and 'failed' in words
    assert Atspi.Component.grab_focus(p.at('Approve Save draft'))
    assert 'approve save draft' in say('approve')
    words = say('approved', 'space')
    assert 'save draft' in words and 'approved' in words
    assert Atspi.Component.grab_focus(p.at('Cancel Proofread'))
    assert 'cancel proofread' in say('queue')
    assert 'cancel export' in say('cancel', 'space')


def results(p, capture):
    enabled = Atspi.StateType.ENABLED

    def shown(text):
        p.h.until(lambda: any(text in (n.get_name() or '') for n in p.h.tree(p.root)), text)

    def turn(title):
        p.click('Next result section')
        shown(title)
    p.click('Libraries')
    shown('Library · dispatch')
    p.click('Copy Range error')
    shown('Stack copy requested')
    capture('stack')
    turn('Test results')
    p.click('Failed only')
    p.absent('Mixer / Mute')
    p.click('All tests')
    p.h.control(*spot(p, 'Mixer / Gain'))
    shown('Expected 100')
    capture('tests')
    turn('Terminal')
    p.h.control(*spot(p, 'Check gain'))
    p.h.until(lambda: p.has('Follow', enabled), 'follow')
    capture('terminal')
    turn('Subagent')
    p.click('Result Audio review')
    shown('One gain error')
    p.click('Stop Audio review')
    p.h.until(lambda: not p.has('Stop Audio review', enabled), 'stopped')
    capture('subagent')
    turn('Trace')
    p.h.control(*spot(p, 'Mix / Load'))
    shown('Read two tracks')
    capture('trace')


def say_results(p, say):
    p.h.control(*spot(p, 'set_gain'))
    words = say('frame')
    assert 'set_gain' in words and '1 of 2' in words
    assert 'apply' in say('next', 'Down')
    assert Atspi.Component.grab_focus(p.at('Next result section'))
    say('tests', 'space')
    p.h.control(*spot(p, 'Mixer / Gain'))
    words = say('test')
    assert 'failed' in words and 'expected 100' in words
    p.click('Next result section')
    p.h.control(*spot(p, 'Check gain'))
    assert 'check gain' in say('terminal')
    p.click('Next result section')
    assert Atspi.Component.grab_focus(p.at('Stop Audio review'))
    assert 'stop audio review' in say('subagent')
    p.click('Next result section')
    p.h.control(*spot(p, 'Mix / Load'))
    assert 'mix / load' in say('trace')


def prompt(p, capture):
    enabled, entry = Atspi.StateType.ENABLED, Atspi.Role.ENTRY
    assert not p.has('Submit', enabled)
    capture('blank')
    p.click('List edits')
    p.focused('Message', entry)
    # The suggestion fills the draft. Typing and Enter reach the editor.
    p.h.until(lambda: p.has('Submit', enabled), 'ready')
    p.h.control('End')
    p.h.control('Shift+Return')
    p.h.control('a')
    p.h.drain(.2)
    text = Atspi.Text.get_text(p.at('Message', entry), 0, -1)
    assert text == 'List edits\na', repr(text)
    capture('draft')
    p.h.control('Return')
    p.at('Stop')
    assert Atspi.Text.get_character_count(p.at('Message', entry)) == 0
    p.click('Stop')
    p.at('Submit')
    p.click('Model')
    capture('context')
    p.click('Model · Fern')
    p.at('Find model', entry)
    assert not p.has('Reed · Mosswell', enabled)
    capture('models')
    p.click('Kite · Skyloft')
    p.focused('Model · Kite')
    p.click('Refs')
    p.click('[1]')
    p.at('Open Mix log')
    capture('citation')
    p.h.control('Escape')
    p.focused('[1]')
    p.click('Saves')
    p.click('Restore First take')
    p.focused('Cancel First take')
    capture('checkpoint')
    p.click('Confirm First take')
    p.at('Restore Final mix')


def say_prompt(p, say):
    assert Atspi.Component.grab_focus(p.at('Summarize'))
    assert 'summarize' in say('idea')
    assert 'list edits' in say('next', 'Right')
    assert 'message' in say('draft', 'space')
    p.click('Model')
    assert Atspi.Component.grab_focus(p.at('Model · Fern'))
    say('model')
    assert 'find model' in say('search', 'space')
    assert 'fern' in say('first', 'Tab')
    p.click('Refs')
    assert Atspi.Component.grab_focus(p.at('[1]'))
    assert 'mix log' in say('citation')
    assert 'open mix log' in say('preview', 'space')
    p.click('Saves')
    assert Atspi.Component.grab_focus(p.at('Restore First take'))
    assert 'restore first take' in say('restore')
    assert 'cancel first take' in say('ask', 'space')


def chat(p, capture):
    enabled, entry = Atspi.StateType.ENABLED, Atspi.Role.ENTRY
    p.at('Retry 10:16')
    capture('failed')
    p.click('Attach')
    p.at('Remove take-2.wav')
    assert Atspi.Component.grab_focus(p.at('Message', entry))
    p.focused('Message', entry)
    p.h.control('a')
    p.h.until(lambda: p.has('Submit', enabled), 'ready')
    capture('draft')
    p.h.control('Return')
    p.at('Stop')
    assert not p.has('Retry 10:16', enabled)
    assert Atspi.Text.get_character_count(p.at('Message', entry)) == 0
    p.h.drain(1)
    capture('streaming')
    p.click('Stop')
    p.at('Submit')
    p.focused('Message', entry)
    p.at('Open take-2.wav')
    capture('stopped')
    # Focus brings the older message back into view.
    assert Atspi.Component.grab_focus(p.at('Retry 10:16'))
    p.focused('Retry 10:16')
    p.h.drain(.3)
    p.click('Retry 10:16')
    p.at('Stop')
    # The whole reply arrives, then the prompt is ready again.
    p.h.drain(7)
    p.at('Submit')
    p.absent('Stop')
    capture('complete')


def say_chat(p, say):
    entry = Atspi.Role.ENTRY
    assert Atspi.Component.grab_focus(p.at('Message', entry))
    assert 'message' in say('draft')
    assert Atspi.Component.grab_focus(p.at('Retry 10:16'))
    assert 'retry 10:16' in say('retry')
    say('sent', 'space')
    p.focused('Message', entry)
    assert Atspi.Component.grab_focus(p.at('Stop'))
    assert 'stop' in say('stop')


def settings(p, capture):
    enabled, entry = Atspi.StateType.ENABLED, Atspi.Role.ENTRY
    toggle = Atspi.Role.CHECK_BOX
    p.at('Reset all')
    assert not p.has('Reset all', enabled)
    capture('defaults')
    p.click('Sounds', toggle)
    p.h.until(lambda: not p.has('Louder', enabled), 'blocked')
    p.h.until(lambda: [n.get_name() for n in p.h.tree(p.root)].count('Turn on Sounds first') == 2, 'reasons')
    capture('blocked')
    p.click('Reset Sounds')
    p.focused('Sounds', toggle)
    p.absent('Reset Sounds')
    p.h.until(lambda: p.has('Louder', enabled), 'unblocked')
    p.click('Louder')
    p.at('80%', Atspi.Role.LABEL)
    p.click('Reset all')
    p.focused('Undo reset')
    p.at('70%', Atspi.Role.LABEL)
    capture('reset')
    p.h.control('Return')
    p.at('80%', Atspi.Role.LABEL)
    p.focused('Search settings', entry)
    for key in 'beta':
        p.h.control(key)
    p.at('2 of 6 settings', Atspi.Role.LABEL)
    p.absent('Sounds')
    p.at('Automatic updates', toggle)
    capture('search')
    p.click('Clear search')
    p.at('Sounds', toggle)
    p.focused('Search settings', entry)


def say_settings(p, say):
    toggle = Atspi.Role.CHECK_BOX
    assert Atspi.Component.grab_focus(p.at('Sounds', toggle))
    assert 'sounds' in say('sounds')
    say('off', 'space')
    assert Atspi.Component.grab_focus(p.at('Reset Sounds'))
    assert 'reset sounds' in say('reset')


def carousel(p, capture):
    enabled = Atspi.StateType.ENABLED
    p.at('Next slide')
    assert not p.has('Previous slide', enabled)
    capture('first')
    # Playing on its own, it reaches the next slide after five seconds.
    p.h.control('motion', 5, 5)
    p.h.until(lambda: p.has('Previous slide', enabled), 'autoplay')
    p.click('Pause slideshow')
    p.at('Play slideshow')
    capture('paused')
    for _ in range(2):
        p.click('Next slide')
    p.h.until(lambda: not p.has('Next slide', enabled), 'last')
    p.h.drain(.3)
    p.h.control('Home')
    p.h.until(lambda: not p.has('Previous slide', enabled), 'home')
    capture('markers')


def say_carousel(p, say):
    assert Atspi.Component.grab_focus(p.at('Next slide'))
    assert 'next slide' in say('next')
    say('moved', 'space')


def questionnaire(p, capture):
    entry, box, radio = Atspi.Role.ENTRY, Atspi.Role.CHECK_BOX, Atspi.Role.RADIO_BUTTON
    p.at('WAV', radio)
    capture('single')
    p.click('Next')
    p.at('Choose one answer.', Atspi.Role.LABEL)
    p.focused('WAV', radio)
    capture('error')
    p.click('MP3', radio)
    p.click('Next')
    p.focused('Voice', box)
    p.h.control('space')
    p.h.until(lambda: p.has('Voice', Atspi.StateType.CHECKED, box), 'voice')
    capture('multiple')
    p.click('Next')
    p.focused('Mix name', entry)
    for key in 'mix':
        p.h.control(key)
    p.h.control('Return')
    p.focused('Notes', entry)
    capture('text')
    p.click('Skip')
    p.focused('Edit File format')
    capture('review')
    p.click('Edit Tracks')
    p.focused('Voice', box)
    p.click('Next')
    p.focused('Edit Tracks')
    p.click('Submit')
    p.focused('Start again')
    capture('submitted')
    p.h.control('Return')
    p.focused('WAV', radio)


def say_questionnaire(p, say):
    radio = Atspi.Role.RADIO_BUTTON
    assert Atspi.Component.grab_focus(p.at('WAV', radio))
    assert 'wav' in say('first')
    assert Atspi.Component.grab_focus(p.at('Next'))
    say('next')
    assert 'choose one answer' in say('error', 'space')


def select(p, capture):
    opened = Atspi.StateType.EXPANDED
    empty, voice = 'Music audio, Choose an option', 'Call audio, Choose an option'
    capture('set')
    p.click(empty)
    p.focused('Speakers, Desk')
    assert not p.has('Monitor, Desk', Atspi.StateType.ENABLED)
    p.h.control('Down')
    p.focused('Headphones, Desk')
    capture('open')
    p.h.control('s')
    p.focused('Soundbar, Studio')
    p.h.control('Escape')
    p.focused(empty)
    p.absent('Soundbar, Studio')
    p.h.control('Return')
    p.focused('Speakers, Desk')
    p.click('Headset, Studio')
    p.focused('Music audio, Headset')
    p.click('Music audio, Headset')
    p.focused('Headset, Studio')
    # A click elsewhere closes the list and keeps the choice.
    p.h.control(*((470, 400) if p.narrow else (780, 440)))
    p.absent('Headset, Studio')
    assert not p.has('Music audio, Headset', opened)
    assert Atspi.Component.grab_focus(p.at(voice))
    p.focused(voice)
    p.h.control('Down')
    p.focused('Call audio, Speakers')
    p.h.control('m')
    p.focused('Call audio, Mixer')
    p.click('Call audio, Mixer')
    p.focused('Mixer, Studio')
    capture('compact')
    p.h.control('Escape')
    p.focused('Call audio, Mixer')


def say_select(p, say):
    assert Atspi.Component.grab_focus(p.at('Music audio, Choose an option'))
    assert 'music audio, choose an option' in say('trigger')
    words = say('open', 'Return')
    assert 'speakers' in words and '1 of 6' in words
    assert '3 of 6' in say('next', 'Down')
    assert 'headphones' in say('pick', 'Return')
    assert 'choose a call device' in say('error', 'Tab')
    say('compact', 'Down')


def combobox(p, capture):
    field = Atspi.Role.ENTRY
    capture('set')
    p.click('Show')
    capture('loading')
    p.at('Voice')
    p.focused('Find tracks', field)
    p.h.control('Down')
    capture('open')
    p.h.control('Return')
    p.absent('Voice')
    p.at('Remove Drums')
    p.focused('Find tracks', field)
    for key in 'pi':
        p.h.control(key)
    p.at('Piano')
    p.absent('Drums')
    p.h.control('Return')
    p.at('Remove Piano')
    capture('tags')
    for key in 'harp':
        p.h.control(key)
    p.at('Create harp')
    capture('create')
    p.h.control('Return')
    p.at('Remove harp')
    p.h.control('BackSpace')
    p.absent('Remove harp')
    for key in 'fail':
        p.h.control(key)
    p.at('Retry')
    capture('failed')
    p.h.control('Escape')
    p.absent('Retry')
    p.focused('Find tracks', field)
    p.h.control('Escape')
    p.click('Remove Piano')
    p.absent('Remove Piano')


def say_combobox(p, say):
    field = Atspi.Role.ENTRY
    assert Atspi.Component.grab_focus(p.at('Find tracks', field))
    assert 'find tracks' in say('field')
    assert 'voice' in say('open', 'Down')
    assert 'drums' in say('next', 'Down')
    assert 'drums selected' in say('pick', 'Return')


def date_picker(p, capture):
    entry, day = Atspi.Role.ENTRY, Atspi.Role.TABLE_CELL
    capture('set')
    p.click('Pick range')
    p.focused('February 20, 2024', day)
    assert not p.has('February 25, 2024', Atspi.StateType.ENABLED, day)
    table = p.at('February 2024', Atspi.Role.TABLE)
    assert Atspi.Table.get_n_rows(table) == 5 and Atspi.Table.get_n_columns(table) == 7
    cell = Atspi.Table.get_accessible_at(table, 3, 2)
    assert cell.get_name() == 'February 20, 2024' and cell.get_n_actions() == 1
    assert Atspi.Table.get_column_header(table, 2).get_name() == 'Tuesday'
    p.h.control('Right')
    p.focused('February 21, 2024', day)
    p.h.control('Return')
    for _ in range(2):
        p.h.control('Down')
    p.focused('March 6, 2024', day)
    capture('range')
    p.h.control('Escape')
    p.focused('Pick range')
    assert Atspi.Text.get_text(p.at('Start day', entry), 0, -1) == '20'
    p.h.control('Return')
    p.focused('February 20, 2024', day)
    p.click('Next month')
    p.at('March 20, 2024', day)
    p.click('Previous month')
    p.click('February 12, 2024', day)
    p.click('February 16, 2024', day)
    p.focused('Pick range')
    assert Atspi.Text.get_text(p.at('Start day', entry), 0, -1) == '12'
    assert Atspi.Text.get_text(p.at('End day', entry), 0, -1) == '16'
    p.click('Last 7 days')
    p.h.until(lambda: Atspi.Text.get_text(p.at('Start day', entry), 0, -1) == '23', 'preset')
    p.click('Pick date')
    p.focused('February 29, 2024', day)
    capture('day')
    p.h.control('Escape')
    p.click('Clear date')
    capture('cleared')


def say_date_picker(p, say):
    assert Atspi.Component.grab_focus(p.at('Pick date'))
    assert 'pick date' in say('trigger')
    heard = say('open', 'Return')
    assert 'february 29, 2024' in heard and 'table' in heard, heard
    assert 'february 28, 2024' in say('day', 'Left')
    say('close', 'Escape')


def chart(p, capture):
    plot = Atspi.Role.IMAGE
    for i, stage in enumerate(('line', 'area', 'bars', 'pie', 'donut', 'candles')):
        name = 'Minutes per day' if stage in ('pie', 'donut') else 'Daily price' if stage == 'candles' else 'Daily levels'
        assert Atspi.Component.grab_focus(p.at(name, plot))
        p.focused(name, plot)
        p.h.control('Home')
        for _ in range(3):
            p.h.control('Right')
        item = p.at(name, plot)
        p.h.until(lambda: 'Thu' in (item.get_description() or ''), f'{stage} Thu')
        capture(stage)
        p.click('Next chart')
    p.at('Daily levels', plot)
    # Blood shows focus only when it arrives from the keyboard.
    p.h.control('Tab')
    p.focused('Daily levels', plot)
    capture('focus')


def say_chart(p, say):
    assert Atspi.Component.grab_focus(p.at('Daily levels', Atspi.Role.IMAGE))
    assert 'daily levels' in say('plot')
    assert 'wed' in say('next', 'Right')


def grid_layout(p, capture):
    name = 'Move Tempo'
    p.at(name)
    capture('board')
    if not p.has(name, Atspi.StateType.ENABLED):
        p.at('Widen to edit the layout', Atspi.Role.LABEL)
        return
    top = lambda: p.at(name).get_extents(Atspi.CoordType.WINDOW).y
    y = top()
    assert Atspi.Component.grab_focus(p.at(name))
    p.focused(name)
    p.h.control('Return')
    p.h.control('Down')
    p.at('Tempo, column 3, row 2, 1 wide, 1 tall', Atspi.Role.LABEL)
    capture('moving')
    p.h.control('Escape')
    p.h.until(lambda: top() == y, 'cancelled')
    p.focused(name)
    p.h.control('Return')
    p.h.control('Down')
    p.h.control('Return')
    p.h.until(lambda: top() > y + 40, 'moved')
    capture('placed')
    p.h.control('Return')
    p.h.control('Up')
    p.h.control('Return')
    p.h.until(lambda: top() == y, 'returned')


def time_field(p, capture):
    entry, label = Atspi.Role.ENTRY, Atspi.Role.LABEL
    p.at('Reminder at 2:30:00 PM. Quiet from 10:00 PM.', label)
    capture('set')
    p.click('Clear: Reminder')
    p.focused('Reminder, hour', entry)
    capture('empty')
    for key, part in (('9', 'minute'), ('4', 'minute'), ('5', 'second'), ('3', 'second')):
        p.h.control(key)
        p.focused(f'Reminder, {part}', entry)
    p.h.control('0')
    p.at('Reminder at 9:45:30 AM. Quiet from 10:00 PM.', label)
    p.h.control('p')
    p.at('Reminder at 9:45:30 PM. Quiet from 10:00 PM.', label)
    capture('typed')
    assert Atspi.Component.grab_focus(p.at('Quiet from, minute', entry))
    p.focused('Quiet from, minute', entry)
    p.h.control('Tab')
    p.h.control('a')
    p.at('Choose a time from 6:00 PM to 6:00 AM.', label)
    capture('limit')
    p.h.control('p')
    p.at('Reminder at 9:45:30 PM. Quiet from 10:00 PM.', label)
    p.click('12-hour', Atspi.Role.TOGGLE_BUTTON)
    p.at('Reminder at 21:45:30. Quiet from 22:00.', label)
    capture('24-hour')
    p.click('12-hour', Atspi.Role.TOGGLE_BUTTON)
    p.click('Clear: Reminder')
    for key in '1100':
        p.h.control(key)
    p.h.control('0')
    p.h.control('0')
    p.h.control('p')
    p.at('Reminder at 11:00:00 PM. Quiet from 10:00 PM.', label)


def say_time_field(p, say):
    entry = Atspi.Role.ENTRY
    assert Atspi.Component.grab_focus(p.at('Reminder, hour', entry))
    assert 'reminder, hour' in say('hour')
    say('up', 'Up')
    say('minute', 'Tab')
    assert 'reminder, second' in say('second', 'Tab')
    assert 'day period' in say('period', 'Tab')
    say('morning', 'a')


def say_grid_layout(p, say):
    assert Atspi.Component.grab_focus(p.at('Move Tempo'))
    assert 'move tempo' in say('handle')
    say('start', 'Return')
    assert 'row 2' in say('down', 'Down')
    say('cancel', 'Escape')


def transfer(p, capture):
    label = Atspi.Role.LABEL
    status = lambda text: p.at(text, label)
    place = lambda name: p.at(name).get_extents(Atspi.CoordType.WINDOW)
    home = place('Move Intro')
    capture('ready')
    # Pick up and put down by keyboard, then bring it back to the top.
    assert Atspi.Component.grab_focus(p.at('Move Intro'))
    p.focused('Move Intro')
    p.h.control('Return')
    p.h.control('Right')
    status('Move Intro to Set, position 1 of 2')
    capture('keyboard')
    p.h.control('Return')
    status('Moved Intro to Set, position 1')
    p.focused('Move Intro')
    for key in ('Return', 'Left', 'Home', 'Return'):
        p.h.control(key)
    status('Moved Intro to Shelf, position 1')
    p.h.until(lambda: place('Move Intro').y == home.y, 'returned')
    # Notes refuse tracks, so there is no list past Set.
    p.h.control('Return')
    p.h.control('Escape')
    status('Move cancelled')
    p.focused('Move Intro')
    if p.narrow:
        return
    x, y = home.x+home.width//2, home.y+home.height//2
    outro, lyrics = place('Move Outro'), place('Move Lyrics')
    p.h.control('hold', x, y)
    p.h.control('motion', x+30, y+6)
    p.h.control('motion', outro.x+40, outro.y+outro.height+4)
    status('Move Intro to Set, position 2 of 2')
    capture('pointer')
    p.h.control('motion', lyrics.x+40, lyrics.y+10)
    status("Notes can't take Intro")
    capture('refused')
    p.h.control('release')
    status('Move cancelled')
    assert place('Move Intro').x == home.x


def say_transfer(p, say):
    assert Atspi.Component.grab_focus(p.at('Move Drums'))
    assert 'move drums' in say('item')
    assert 'position 2 of 3' in say('pick up', 'Return')
    assert 'set, position 2 of 2' in say('next list', 'Right')
    say('cancel', 'Escape')


def title_bar(p, capture):
    label, toggle = Atspi.Role.LABEL, Atspi.Role.CHECK_BOX
    p.at('Active window', label)
    capture('ready')
    p.click('Maximize window')
    p.at('Maximized', label)
    capture('maximized')
    p.click('Restore window')
    p.at('Active window', label)
    p.click('Active window', toggle)
    p.at('Inactive window', label)
    capture('inactive')
    p.click('Active window', toggle)
    p.click('Swap control sides')
    capture('swapped')
    p.click('Swap control sides')
    assert Atspi.Component.grab_focus(p.at('Minimize window'))
    p.h.control('Tab')
    p.focused('Maximize window')
    capture('focus')
    p.click('Full screen', toggle)
    p.at('Full screen', label)
    p.click('Full screen', toggle)
    p.click('Minimize window')
    p.focused('Show window')
    p.h.control('Return')
    p.focused('Minimize window')
    p.click('Close window')
    p.focused('Reopen window')
    p.h.control('Return')
    p.focused('Close window')


def say_title_bar(p, say):
    assert Atspi.Component.grab_focus(p.at('Minimize window'))
    assert 'minimize window' in say('minimize')
    assert 'maximize window' in say('next', 'Tab')
    assert 'close window' in say('last', 'Tab')
    assert 'reopen window' in say('closed', 'Return')


def dock(p, capture):
    place = lambda name: p.at(name).get_extents(Atspi.CoordType.WINDOW)
    home = place('Move Mix')
    capture('ready')
    assert Atspi.Component.grab_focus(p.at('Move Mix'))
    p.focused('Move Mix')
    p.h.control('Return')
    p.h.control('Right')
    capture('moving')
    p.h.control('Escape')
    p.focused('Move Mix')
    assert place('Move Mix').x == home.x
    p.click('Close Mix')
    p.at('Reopen Mix')
    capture('closed')
    p.click('Reopen Mix')
    p.at('Close Mix')
    p.absent('Reopen Mix')


def say_dock(p, say):
    assert Atspi.Component.grab_focus(p.at('Move Mix'))
    assert 'move mix' in say('move')
    assert 'mix' in say('pick up', 'Return')
    say('next', 'Right')
    say('cancel', 'Escape')
    assert 'close mix' in say('tool', 'Tab')


def text_view(p, capture):
    label = Atspi.Role.LABEL
    p.at('Select text to copy.', label)
    capture('ready')
    p.click('Mix guide, link 1', Atspi.Role.LINK)
    p.at('https://example.org/mix', label)
    capture('link')
    # Check native pointer capture and the exact X11 clipboard, including
    # table separators and the visible label of a link crossed by the drag.
    first = Atspi.Component.get_extents(p.at('Leave room for peaks.', label), Atspi.CoordType.WINDOW)
    last = Atspi.Component.get_extents(p.at('gain = -6', label), Atspi.CoordType.WINDOW)
    a = (first.x+1, first.y+first.height//2)
    z = (last.x+last.width-2, last.y+last.height//2)
    expected = "Leave room for peaks.\nTrack\tPeak\nVoice\t-6 dB\nMix guide\ngain = -6"
    p.h.control(*a, *z)
    capture('across')
    p.h.control('Ctrl+c')
    p.h.control('held', expected)
    # Change the clipboard before the reverse drag to catch a missed copy.
    p.click('Sound check', Atspi.Role.HEADING)
    p.h.control('Ctrl+a')
    capture('selected')
    p.h.control('Ctrl+c')
    p.at('Copied', label)
    p.h.control('held', 'Sound check')
    p.h.control(*z, *a)
    p.h.control('Ctrl+c')
    p.h.control('held', expected)


def say_text_view(p, say):
    p.click('Sound check', Atspi.Role.HEADING)
    assert 'sound check' in say('heading')
    assert 'voice first' in say('text', 'Tab')


def editor(p, capture):
    entry = Atspi.Role.ENTRY
    field = lambda: next(n for n in p.h.tree(p.root) if n.get_role() == entry and n.get_name().startswith('Mixer code'))
    text = lambda: Atspi.Text.get_text(field(), 0, -1)
    enabled = Atspi.StateType.ENABLED
    before = text()
    assert before.startswith('fn mix()'), repr(before)
    capture('ready')
    p.click('Find gain')
    p.h.until(lambda: field().get_state_set().contains(Atspi.StateType.FOCUSED), 'editor focus')
    capture('found')
    p.h.control('x')
    p.h.until(lambda: 'let x = 2' in text(), 'typed')
    capture('typed')
    p.click('Undo')
    p.h.until(lambda: text() == before, 'undone')
    p.h.until(lambda: p.has('Redo', enabled), 'redo')
    p.click('Read only')
    p.h.control('x')
    p.h.drain(.2)
    assert text() == before
    p.click('Enable edits')
    p.at('Read only')
    # Tab indents, so Escape lets the next Tab leave.
    p.h.control('Escape')
    p.h.control('Tab')
    p.focused('Read only')


def say_editor(p, say):
    p.click('Find gain')
    assert 'mixer code' in say('find')
    say('down', 'Down')


def command_pages(p, capture):
    entry, enabled = Atspi.Role.ENTRY, Atspi.StateType.ENABLED
    p.click('Search commands')
    p.focused('Search commands', entry)
    p.at('Audio output')
    capture('open')
    p.h.control('Down')
    p.h.control('Return')
    p.focused('Find a device', entry)
    p.at('Speakers')
    assert not p.has('Headset', enabled)
    capture('nested')
    p.h.control('BackSpace')
    p.focused('Search commands', entry)
    p.at('Audio output')
    for key in 'fail':
        p.h.control(key)
    p.at('Retry')
    capture('failed')
    p.h.control('Return')
    p.at('Start recording')
    p.click('Mute audio')
    p.focused('Search commands')
    p.at('Mute audio', Atspi.Role.LABEL)


def say_command_pages(p, say):
    assert Atspi.Component.grab_focus(p.at('Search commands'))
    say('opener')
    assert 'mute audio' in say('open', 'Return')
    assert 'opens page' in say('next', 'Down')
    assert 'speakers' in say('nested', 'Return')
    say('close', 'Escape')


def grid_roles(p, rows, columns, row, cell):
    # Counts cover the whole table. Only drawn rows have cells.
    table = next(n for n in p.h.tree(p.root) if n.get_role() == Atspi.Role.TABLE)
    grid = table.get_table_iface()
    assert (grid.get_n_rows(), grid.get_n_columns()) == (rows, columns), (grid.get_n_rows(), grid.get_n_columns())
    found = grid.get_accessible_at(row, 0)
    assert found.get_role() == Atspi.Role.TABLE_CELL and found.get_name() == cell, found.get_name()
    assert tuple(Atspi.TableCell.get_position(found.get_table_cell()))[-2:] == (row, 0)
    assert found.get_parent().get_role() == Atspi.Role.TABLE_ROW
    heads = Atspi.TableCell.get_column_header_cells(found.get_table_cell())
    assert [n.get_role() for n in heads] == [Atspi.Role.TABLE_COLUMN_HEADER]
    assert heads[0].get_name() == grid.get_column_description(0)
    return grid


def data_table(p, capture):
    label, item = Atspi.Role.LABEL, Atspi.Role.TABLE_ROW
    capture('ready')
    grid = grid_roles(p, 10, 4, 0, 'Voice')
    assert grid.get_column_description(0) == 'Track' and grid.get_accessible_at(9, 0) is None
    # A narrow column shortens its cells. Return restores the width.
    assert Atspi.Component.grab_focus(p.at('Resize Track', Atspi.Role.SLIDER))
    p.focused('Resize Track', Atspi.Role.SLIDER)
    p.h.control('Home')
    p.value('Resize Track', 84)
    capture('narrowed')
    p.h.control('Return')
    p.value('Resize Track', 132)
    p.click('Sort by Track')
    p.at('Bass', label)
    p.click('Bass', label)
    p.h.until(lambda: any(n.get_role() == item and n.get_state_set().contains(Atspi.StateType.SELECTED)
                          for n in p.h.tree(p.root)), 'selected row')
    capture('sorted')
    p.click('Copy')
    p.at('Copied', label)
    # End brings the last column in and the first stays.
    p.click('Drums', label)
    p.h.control('End')
    p.at('Sort by Bus')
    p.at('Sort by Track')
    capture('scrolled')
    p.click('State filter')
    p.at('6 tracks', label)
    capture('filtered')


def say_data_table(p, say):
    p.click('Voice', Atspi.Role.LABEL)
    words = say('rows')
    assert 'voice' in words and 'row 1 of 10' in words
    words = say('next', 'Down')
    assert words.count('upright piano') == 1 and 'row 2 of 10' in words
    assert 'state, mute' in say('across', 'Right')
    # Orca ignores a description much like the last one, so these are announced.
    words = say('back', 'Up')
    assert words.count('row 1 of 10') == 1, words
    words = say('again', 'Down')
    assert words.count('row 2 of 10') == 1, words
    assert say('select', 'space').count('selected') == 1
    assert Atspi.Component.grab_focus(p.at('Sort by Track'))
    say('header')
    assert 'ascending' in say('sort', 'Return')
    assert Atspi.Component.grab_focus(p.at('State filter'))
    say('filter')
    assert '6 tracks' in say('filtered', 'Return')


def file_drop(p, capture):
    p.click('Browse Image')
    p.at('Image accepted 1', Atspi.Role.LABEL)
    p.focused('Browse Image')
    p.h.control('Tab')
    p.focused('Browse Notes')
    p.h.control('Return')
    p.at('Notes accepted 1', Atspi.Role.LABEL)
    capture('accepted')


def say_file_drop(p, say):
    assert Atspi.Component.grab_focus(p.at('Browse Image'))
    assert 'browse image' in say('image')
    assert 'browse notes' in say('notes', 'Tab')


def platform(p, capture):
    p.at('Set 125%')
    p.at('Hide for 2 s')
    capture('ready')
    if not p.narrow:
        p.click('Set 125%')
        p.at('Set 100%')
        p.h.control('Return')
        p.at('Set 125%')
        p.click('Hide for 2 s')
        p.h.control('unmapped')
        before = p.stats()
        p.h.drain(.8)
        after = p.stats()
        print('hidden presents, failures, poll returns, timeouts',
              [b-a for a, b in zip(before[:4], after[:4])], flush=True)
        assert before[:2] == after[:2]
        p.h.drain(1.3)
        p.h.control('mapped')
        kind = Atspi.Role.CHECK_BOX
        p.click('Refuse next close', kind)
        assert p.has('Refuse next close', Atspi.StateType.CHECKED, kind)
        p.h.control()
        assert not p.has('Refuse next close', Atspi.StateType.CHECKED, kind)
        p.at('Hide for 2 s')


def say_platform(p, say):
    assert Atspi.Component.grab_focus(p.at('Set 125%'))
    assert '125' in say('zoom')
    assert 'hide' in say('hide', 'Tab')


def speech_sample(p, capture):
    p.click('Dictate')
    p.click('Deny')
    p.click('Retry')
    p.click('Allow')
    p.focused('Cancel')
    capture('listening')
    p.click('Pause')
    p.click('Resume')
    p.h.control('Escape')
    p.focused('Dictate')
    p.h.control('Return')
    p.focused('Allow')
    p.h.control('Return')
    p.click('Finish')
    p.at('Dictate')
    p.click('Read aloud')
    p.click('Next sentence')
    p.click('Next sentence')
    p.focused('Dictate')


def say_sample(p, say):
    assert Atspi.Component.grab_focus(p.at('Dictate'))
    assert 'dictate' in say('focus')
    assert 'allow' in say('permission', 'Return')
    assert 'cancel' in say('listening', 'Return')


PAGES = {'Accordion': (accordion, say_accordion), 'Range Slider': (interval, say_interval),
         'Color Picker': (colors, say_colors), 'Rating': (rating, say_rating),
         'Pagination': (pages, say_pages), 'Breadcrumb': (path, say_path), 'Stepper': (steps, say_steps),
         'Scroll Area': (scroll, say_scroll), 'Status Bar': (status_bar, say_status_bar),
         'Toolbar': (toolbar, say_toolbar), 'Tree': (tree, say_tree), 'Virtual List': (rows, say_rows),
         'Workspace': (workspace, say_workspace),
         'Navigation': (navigation, say_navigation),
         'Code & Diff': (code, say_code),
         'Conversation': (conversation, say_conversation),
         'Agent Steps': (agent, say_agent), 'Results': (results, say_results),
         'Prompt': (prompt, say_prompt), 'Chat': (chat, say_chat),
         'Settings': (settings, say_settings), 'Carousel': (carousel, say_carousel),
         'Questionnaire': (questionnaire, say_questionnaire),
         'Grid Layout': (grid_layout, say_grid_layout),
         'Time Field': (time_field, say_time_field),
         'Select': (select, say_select), 'Combobox': (combobox, say_combobox),
         'Date Picker': (date_picker, say_date_picker), 'Chart': (chart, say_chart),
         'Drag & Drop': (transfer, say_transfer), 'Title Bar': (title_bar, say_title_bar),
         'Dock': (dock, say_dock), 'Text View': (text_view, say_text_view), 'Editor': (editor, say_editor),
         'Command Pages': (command_pages, say_command_pages),
         'Data Table': (data_table, say_data_table),
         'Platform': (platform, say_platform), 'Speech': (speech_sample, say_sample),
         'File Drop': (file_drop, say_file_drop)}


# Every page as listed in the window, kept when only some are checked.
order = []


def verify(h, mode, only=()):
    # Name pages to check just those while working on them.
    unknown = [name for name in only if name not in PAGES]
    assert not unknown, unknown
    order.extend(PAGES)
    for name in [name for name in PAGES if only and name not in only]:
        del PAGES[name]
    Atspi.init()
    try:
        theme = 'dark' if mode == 'speech' else mode
        h.path.parent.mkdir(parents=True, exist_ok=True)
        code = {'dark': 1000, 'light': 1101, 'contrast': 1200}[theme]
        h.path.write_text(f"{code}\n")
        with h.launch(h.reader) as (proc, stats, _):
            p = Page(h, h.until(h.app, 'registration'))
            p.stats = stats
            p.click('Slider & Toggle')
            p.click('More')
            if mode == 'speech':
                speak(h, p)
            else:
                windows(h, p, theme, proc, stats)
    finally:
        Atspi.exit()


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
        for name, (_, check) in PAGES.items():
            p.click(name)
            p.absent('More')
            if name == 'Accordion':
                assert Atspi.Component.grab_focus(p.at('Input'))
            check(p, say)
            p.click('Back')
            h.drain(.8)
            voice.read()
    finally:
        voice.log.close()


def windows(h, p, theme, proc, stats):
    toggle = Atspi.Role.TOGGLE_BUTTON
    for narrow in (False, True):
        if narrow:
            h.control('narrow')
            h.drain(.35)
        p.narrow = narrow
        box = (0, 0, 480, 470) if narrow else (0, 0, 820, 486)
        for compact in (False, True):
            if p.has('Compact density', Atspi.StateType.PRESSED, toggle) != compact:
                p.click('Compact density', toggle)
            tag = '-'.join((theme, 'narrow' if narrow else 'wide', 'compact' if compact else 'regular'))
            first_visible = 0
            for name, (check, _) in PAGES.items():
                slug = name.lower().replace(' & ', '-').replace(' ', '-')
                out = h.out.parent/slug
                out.mkdir(parents=True, exist_ok=True)
                if narrow:
                    # The narrow list scrolls, and focus brings an entry into view.
                    # An entry past the next row refuses it, so walk there row by row.
                    for step in [*order[first_visible:order.index(name):2], name]:
                        assert Atspi.Component.grab_focus(p.at(step))
                        p.focused(step)
                    first_visible = order.index(name)
                    h.control('Return')
                else:
                    p.click(name)
                p.absent('More')
                check(p, lambda stage: h.grab(box).save(out/f'{tag}-{stage}.png'))
                if not narrow and not compact:
                    idle = observe(h, proc, stats, lambda: time.sleep(3))
                    print(theme, slug, 'idle', idle, flush=True)
                    assert not (idle.presents or idle.failures or idle.present_ns), idle
                p.click('Back')
                p.focused(name)
            # Leave and return so each combination starts from fresh examples.
            p.click('Back')
            p.focused('More')
            p.click('More')
            print(tag, 'passed', flush=True)
