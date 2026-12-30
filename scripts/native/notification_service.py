"""Test-only freedesktop service on the isolated window suite bus."""
import json
import os
import sys

from gi.repository import Gio, GLib

if os.getenv("PLASMA_PRIVATE_XVFB") != "1" or os.getenv("PLASMA_PRIVATE_ATSPI") != "1":
    raise SystemExit("Private session required")

name = "org.freedesktop.Notifications"
path = "/org/freedesktop/Notifications"
xml = """<node><interface name="org.freedesktop.Notifications">
<method name="Notify">
<arg type="s"/><arg type="u"/><arg type="s"/><arg type="s"/><arg type="s"/>
<arg type="as"/><arg type="a{sv}"/><arg type="i"/><arg type="u" direction="out"/>
</method>
<method name="CloseNotification"><arg type="u"/></method>
<signal name="ActionInvoked"><arg type="u"/><arg type="s"/></signal>
</interface></node>"""
bus = Gio.bus_get_sync(Gio.BusType.SESSION)
counter = 0


def invoke(connection, sender, object_path, interface_name, method, parameters, call):
    global counter
    if method == "Notify":
        counter += 1
        print(json.dumps(parameters.unpack()), flush=True)
        call.return_value(GLib.Variant("(u)", (counter,)))
    else:
        call.return_value(None)


def signal(source, condition):
    command = sys.stdin.readline().strip()
    if not command:
        loop.quit()
        return False
    bus.emit_signal(None, path, name, "ActionInvoked", GLib.Variant("(us)", (int(command), "default")))
    return True


info = Gio.DBusNodeInfo.new_for_xml(xml)
bus.register_object(path, info.interfaces[0], invoke)
reply = bus.call_sync("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus",
                      "RequestName", GLib.Variant("(su)", (name, 4)), None, 0, 3000)
assert reply.unpack() == (1,)
loop = GLib.MainLoop()
GLib.io_add_watch(sys.stdin, GLib.IO_IN | GLib.IO_HUP, signal)
print("ready", flush=True)
loop.run()
