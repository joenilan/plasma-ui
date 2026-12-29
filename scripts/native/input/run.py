import os
from pathlib import Path
import subprocess
import time

home = Path.home()
wayland = 'WAYLAND_DISPLAY' in os.environ
log = home / 'events'
drive = subprocess.Popen([home / 'drive'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)


offset = (0, 0)


def send(op, finger=0, x=0, y=0):
    if wayland and op in (4, 5):
        x += offset[0]
        y += offset[1]
    print(op, finger, x, y, file=drive.stdin, flush=True)
    assert drive.stdout.readline().strip() == 'ok'


def key(code):
    send(10, code, 1)
    send(10, code)


def wait_for(pattern, start=0):
    for _ in range(100):
        assert gallery.poll() is None
        for line in log.read_text()[start:].splitlines():
            if (line.endswith(pattern) if pattern.startswith("focus=") else line.startswith(pattern)):
                return line
        time.sleep(.025)
    raise AssertionError(pattern)


def point(line):
    return tuple(map(int, line.split()[1:3]))


def mark():
    time.sleep(.15)
    return len(log.read_text())


if wayland:
    # Authenticating adds the virtual touch device to KWin's seat.
    # Complete one round trip before the gallery binds it.
    key(1)
    time.sleep(.2)
    caps = next(line for line in subprocess.check_output(['wayland-info'], text=True).splitlines()
                if 'capabilities:' in line)
    assert 'touch' in caps, caps
gallery = subprocess.Popen(['build/input/gallery'], stderr=log.open('w'))

try:
    row = point(wait_for('row '))
    time.sleep(.45)
    if wayland:
        # KWin starts at output center. The surface may sit under a title bar.
        move = wait_for('event 3 0 ').split()
        offset = (480 - int(move[3])//16, 360 - int(move[4])//16)
        send(4, 1, *row)
        time.sleep(.08)
        send(6, 1)
    else:
        send(9, 0, *row)
        send(2, 0, 1)
        time.sleep(.65)
        send(2)
    wait_for('focus=true note=Opened Meeting notes')
    start = mark()
    key(127)
    wait_for("event 7 0 1114112 ", start)
    assert wait_for('item ', start).endswith('focus=true')
    start = mark()
    key(1)
    wait_for('focus=true note=Opened Meeting notes', start)
    print('KWin tap' if wayland else 'XTEST mouse hold', 'Menu, Escape and focus passed')
    if wayland:
        start = mark()
        send(4, 1, *row)
        item = point(wait_for('item ', start))
        events = log.read_text()[start:].splitlines()
        down = next(int(l.split()[-1]) for l in events if l.startswith("event 4 0 "))
        right = next(int(l.split()[-1]) for l in events if l.startswith("event 4 65536 "))
        elapsed = (right-down)/1e6
        assert 490 <= elapsed < 1000, elapsed
        print(f"Secondary press at {elapsed:.1f} ms")
        send(6, 1)
        start = mark()
        send(4, 1, *item)
        send(6, 1)
        wait_for('focus=true note=Open', start)
        print('hold, lift, pick Open and focus passed')
        for action in ['drag', 'cancel', 'second finger']:
            start = mark()
            send(4, 1, *row)
            wait_for('event 4 0 ', start)
            if action == 'drag':
                send(5, 1, row[0], row[1]+100)
                time.sleep(.65)
                send(6, 1)
                wait_for('event 5 0 ', start)
                assert 'event 3 0 ' in log.read_text()[start:].split('event 4 0 ')[-1]
            else:
                if action == 'cancel':
                    send(7)
                else:
                    send(4, 2, row[0]+40, row[1])
                    send(6, 1)
                    send(6, 2)
                wait_for(f'event {0x504C0001} ', start)
            end = mark()
            trace = log.read_text()[start:end]
            assert 'item ' not in trace and 'Opened ' not in trace
            if action != 'drag':
                assert 'event 5 ' not in trace
            print(action, 'passed')
except Exception:
    print("\n".join(l for l in log.read_text().splitlines() if any(k in l for k in ("touch","capabilities","row ","item ","event "))))
    raise
finally:
    for p in [gallery, drive]:
        p.terminate()
        p.wait()
