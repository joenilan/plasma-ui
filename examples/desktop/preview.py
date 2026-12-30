#!/usr/bin/env python3
"""Attach an offline VTE to a Plasma preview socket. No PTY, shell or network."""
import ctypes as C
import sys

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("Vte", "2.91")
from gi.repository import Gdk, Gtk, Vte


class ClientMessage(C.Structure):
    _fields_ = [('type', C.c_int), ('serial', C.c_ulong), ('send_event', C.c_int), ('display', C.c_void_p),
                ('window', C.c_ulong), ('message_type', C.c_ulong), ('format', C.c_int), ('data', C.c_long * 5),
                ('padding', C.c_long * 16)]


def receive(widget, event):
    if event.keyval in (Gdk.KEY_Tab, Gdk.KEY_ISO_Left_Tab):
        # VTE normally consumes Tab. Explicitly traverse the XEmbed boundary.
        msg = ClientMessage()
        msg.type, msg.display, msg.window = 33, display.value, socket
        msg.message_type, msg.format = x.XInternAtom(display, b"_XEMBED", False), 32
        msg.data[0] = event.time
        msg.data[1] = 7 if event.state & Gdk.ModifierType.SHIFT_MASK else 6
        x.XSendEvent(display, C.c_ulong(socket), False, 0, C.byref(msg))
        x.XFlush(display)
        return True
    char = chr(Gdk.keyval_to_unicode(event.keyval))
    if char.isprintable():
        terminal.feed(char.encode())
        print("Input received", flush=True)
        return True
    return False


socket = int(sys.argv[1])
if not 0 < socket < 2**32:
    raise SystemExit("Supply a Plasma preview socket ID.")
x = C.CDLL("libX11.so.6")
x.XOpenDisplay.restype = C.c_void_p
display = C.c_void_p(x.XOpenDisplay(None))
if not display:
    raise SystemExit("X11 unavailable")
plug = Gtk.Plug.new(socket)
terminal = Vte.Terminal()
terminal.set_size(32, 5)
plug.connect("key-press-event", receive)
plug.add(terminal)
plug.connect("destroy", Gtk.main_quit)
plug.show_all()
terminal.feed(b"VTE  |  Offline preview\r\n\r\nType here to test input. Tab returns to Plasma.\r\n> ")
terminal.grab_focus()
Gtk.main()
x.XCloseDisplay(display)
