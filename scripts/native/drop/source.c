// Real X11 selection owner. Each case uses a fresh connection.
#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static Display *d;
static Window src, dst;
static Atom atom(const char *name) { return XInternAtom(d, name, False); }

static Window target(void) {
    Window root, parent, *children;
    unsigned count;
    assert(XQueryTree(d, DefaultRootWindow(d), &root, &parent, &children, &count));
    Window found = None;
    for (unsigned i = 0; i < count; i++) {
        Atom type;
        int bits;
        unsigned long n, after;
        unsigned char *data = NULL;
        XGetWindowProperty(d, children[i], atom("XdndAware"), 0, 1, False, XA_ATOM,
                           &type, &bits, &n, &after, &data);
        if (n && bits == 32 && *(long *)data == 5) found = children[i];
        XFree(data);
    }
    XFree(children);
    return found;
}

static void send_msg(const char *name, long b, long c, long e, long f) {
    XEvent ev = {.xclient = {.type=ClientMessage, .window=dst, .message_type=atom(name),
        .format=32, .data.l={src,b,c,e,f}}};
    XSendEvent(d, dst, False, 0, &ev);
    XFlush(d);
}

static XEvent next(int kind) {
    XEvent ev;
    do XNextEvent(d, &ev); while (ev.type != kind);
    return ev;
}

enum test { DIRECT, LIST, INCREMENTAL, DIE, LEAVE, BAD, HUGE, STALL };
static void run(enum test test, int version) {
    d = XOpenDisplay(NULL);
    assert(d);
    while (!(dst = target())) usleep(20000);
    src = XCreateSimpleWindow(d, DefaultRootWindow(d), 0, 0, 1, 1, 0, 0, 0);
    Atom mime = atom("text/uri-list"), copy = atom("XdndActionCopy");
    XSetSelectionOwner(d, atom("XdndSelection"), src, CurrentTime);
    if (test == LIST) {
        Atom types[] = {XA_STRING, mime};
        XChangeProperty(d, src, atom("XdndTypeList"), XA_ATOM, 32, PropModeReplace, (void *)types, 2);
    }
    send_msg("XdndEnter", (version<<24) | (test == LIST), test == LIST ? XA_STRING : mime, 0, 0);
    int x, y;
    Window child;
    XTranslateCoordinates(d, dst, DefaultRootWindow(d), 24, 31, &x, &y, &child);
    send_msg("XdndPosition", 0, (x<<16)|y, 0, test == LEAVE ? atom("XdndActionMove") : copy);
    XEvent status = next(ClientMessage);
    assert(status.xclient.message_type == atom("XdndStatus"));
    assert(status.xclient.data.l[1] == (test == LEAVE ? 2 : 3));
    if (test == LEAVE) { send_msg("XdndLeave",0,0,0,0); goto done; }
    assert((Atom)status.xclient.data.l[4] == copy);
    send_msg("XdndDrop",0,0,0,0);
    XSelectionRequestEvent req = next(SelectionRequest).xselectionrequest;
    assert(req.requestor == dst && req.target == mime && req.selection == atom("XdndSelection"));
    if (test == DIE) goto done;
    if (test != STALL) {
        static const char huge[65537] = {0};
        const char *data = test == BAD ? "file://remote/bad" : "file:///tmp/one%20two.txt\r\n";
        long len = strlen(data);
        if (test == INCREMENTAL) {
            XSelectInput(d, dst, PropertyChangeMask);
            XChangeProperty(d, dst, req.property, atom("INCR"), 32, PropModeReplace, (void *)&len, 1);
        } else XChangeProperty(d, dst, req.property, mime, 8, PropModeReplace,
                                (void *)(test == HUGE ? huge : data), test == HUGE ? (int)sizeof huge : (int)len);
        XEvent reply = {.xselection = {.type=SelectionNotify, .requestor=dst, .selection=req.selection,
            .target=mime, .property=req.property, .time=req.time}};
        XSendEvent(d, dst, False, 0, &reply);
        if (test == INCREMENTAL) {
            for (long i = 0;;) {
                XPropertyEvent p;
                do p = next(PropertyNotify).xproperty; while (p.atom != req.property || p.state != PropertyDelete);
                int size = len-i < 7 ? (int)(len-i) : 7;
                XChangeProperty(d, dst, req.property, mime, 8, PropModeReplace, (void *)(data+i), size);
                if (!size) break;
                i += size;
            }
        }
    }
    XEvent end = next(ClientMessage);
    assert(end.xclient.message_type == atom("XdndFinished"));
    int accepted = version == 5 && test <= INCREMENTAL;
    assert(end.xclient.data.l[1] == accepted);
    assert((Atom)end.xclient.data.l[2] == (accepted ? copy : None));
done:
    XCloseDisplay(d);
    printf("XDND v%d case %d passed\n", version, test);
}

int main(void) {
    run(DIRECT, 3);
    run(LIST, 4);
    run(DIE, 5);
    run(LEAVE, 5);
    run(BAD, 5);
    run(HUGE, 5);
    run(STALL, 5);
    run(INCREMENTAL, 5);
}
