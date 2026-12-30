// XTest on an isolated 1x Xvfb display. No interaction with the user's session.
#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <X11/extensions/XTest.h>
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static Display *d;
static Window win;
static int x0, y0;

static long now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1000000000L + t.tv_nsec;
}

static unsigned pixel(int x, int y) {
    XImage *im = XGetImage(d, win, x, y, 1, 1, AllPlanes, ZPixmap);
    assert(im);
    unsigned color = XGetPixel(im, 0, 0) & 0xffffff;
    XDestroyImage(im);
    return color;
}

static void ready(void) {
    Window root = DefaultRootWindow(d), parent, *wins;
    for (int i = 0; i < 2000; ++i) {
        if (!win) {
            unsigned n;
            XQueryTree(d, root, &root, &parent, &wins, &n);
            for (unsigned j = 0; j < n; j++) {
                char *title = NULL;
                if (XFetchName(d, wins[j], &title) && !strcmp(title, "Plasma UI for Blood")) win = wins[j];
                if (title) XFree(title);
            }
            XFree(wins);
        }
        XWindowAttributes a;
        if (win && XGetWindowAttributes(d, win, &a) && a.map_state == IsViewable &&
            a.width == 820 && a.height == 486 && pixel(679,149) == 0xa99cf4) {
            x0 = a.x;
            y0 = a.y;
            XSetInputFocus(d, win, RevertToParent, CurrentTime);
            return;
        }
        usleep(5000);
    }
    fprintf(stderr, "Gallery first paint timed out\n");
    exit(2);
}

static void settle(void) {
    XSync(d, False);
    usleep(180000);
}

static void button(int n) {
    XTestFakeButtonEvent(d, n, True, 0);
    XTestFakeButtonEvent(d, n, False, 0);
}

static void click(int x, int y) {
    XTestFakeMotionEvent(d, -1, x0+x, y0+y, 0);
    button(1);
    XTestFakeMotionEvent(d, -1, 1, 1, 0);
    settle();
}

static void key(const char *name) {
    KeyCode code = XKeysymToKeycode(d, XStringToKeysym(name));
    assert(code);
    XTestFakeKeyEvent(d, code, True, 0);
    XTestFakeKeyEvent(d, code, False, 0);
}

static void edit(int i) {
    key(i % 2 ? "BackSpace" : "c");
    XFlush(d);
}

// Observe the first selected row losing and regaining its fill after filtering.
static void latency(void) {
    for (int i = 0; i < 44; i++) {
        unsigned expected = i % 2 ? 0x2c2c2c : 0x202020;
        assert(pixel(200,205) == (i % 2 ? 0x202020 : 0x2c2c2c));
        long start = now();
        edit(i);
        while (pixel(200,205) != expected) {
            assert(now()-start < 2000000000L);
            usleep(200);
        }
        if (i >= 4) printf("pixel %ld\n", now()-start);
        usleep(22000);
    }
}

static void pace(const char *name) {
    long start = now();
    for (int i = 0; i < 84; i++) {
        long deadline = start + i * 1000000000L / 60;
        struct timespec t = {deadline/1000000000L, deadline%1000000000L};
        clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &t, NULL);
        if (i >= 12) printf("request %s %ld\n", name, now());
        if (!strcmp(name, "resize")) XResizeWindow(d, win, 820-4*abs(i%64-32), 486);
        else if (!strcmp(name, "scroll")) button(5);
        else edit(i);
        XFlush(d);
    }
    settle();
    printf("end %s %ld\n", name, now());
}

static void capture(int x, int y, unsigned expected) {
    settle();
    assert(pixel(x,y) == expected);
    printf("%lu\n", win);
    fflush(stdout);
    if (getchar() == EOF) exit(3);
}

// Synchronize test-owned input with an external AT-SPI client.
static void checkpoint(const char *name) {
    settle();
    puts(name);
    fflush(stdout);
    if (getchar() == EOF) exit(3);
}

static void chord(const char *modifier, const char *name) {
    KeyCode mod = XKeysymToKeycode(d, XStringToKeysym(modifier));
    assert(mod);
    XTestFakeKeyEvent(d, mod, True, 0);
    key(name);
    XTestFakeKeyEvent(d, mod, False, 0);
}

// Own CLIPBOARD only on the test display. Serve the actual X11 paste request
// so the field, selection and change event travel through the native editor.
static void paste_fixture(const char *sample) {
    Atom clip = XInternAtom(d, "CLIPBOARD", False);
    Atom utf8 = XInternAtom(d, "UTF8_STRING", False);
    Window owner = XCreateSimpleWindow(d, DefaultRootWindow(d), 0, 0, 1, 1, 0, 0, 0);
    XSetSelectionOwner(d, clip, owner, CurrentTime);
    assert(XGetSelectionOwner(d, clip) == owner);
    chord("Control_L", "v");
    XFlush(d);
    XEvent req = {0};
    long until = now() + 3000000000L;
    while (!XCheckTypedWindowEvent(d, owner, SelectionRequest, &req)) {
        assert(now() < until);
        usleep(1000);
    }
    XSelectionRequestEvent *r = &req.xselectionrequest;
    assert(r->target == utf8 && r->selection == clip && r->property != None);
    XChangeProperty(d, r->requestor, r->property, utf8, 8, PropModeReplace,
                    (const unsigned char *)sample, (int)strlen(sample));
    XEvent reply = {.xselection = {
        .type = SelectionNotify, .requestor = r->requestor, .selection = clip,
        .target = utf8, .property = r->property, .time = r->time
    }};
    XSendEvent(d, r->requestor, False, NoEventMask, &reply);
    XSync(d, False);
    XDestroyWindow(d, owner);
}

static void accessible_steps(void) {
    const char *theme = getenv("PLASMA_ATSPI_CAPTURE");
    if (theme && !strcmp(theme, "light")) click(681,101);
    click(68,235);
    checkpoint("switches");
    XSetInputFocus(d, DefaultRootWindow(d), RevertToParent, CurrentTime);
    XMoveResizeWindow(d, win, 71, 49, 880, 540);
    checkpoint("inactive");
    XSetInputFocus(d, win, RevertToParent, CurrentTime);
    checkpoint("moved");
    XMoveResizeWindow(d, win, x0, y0, 820, 486);
    checkpoint("restored");
    click(300,120);
    key("Tab");
    checkpoint("focused");
    key("space");
    checkpoint("locked");
    click(68,307);
    click(258,134);
    for (const char *p = "clavier"; *p; ++p) {
        char k[2] = {*p, 0};
        key(k);
        XFlush(d);
        usleep(40000);
    }
    key("Tab");
    settle();
    key("End");
    checkpoint("filtered");
    key("Return");
    checkpoint("picked");
    click(68,187);
    click(775,20);
    key("Tab");
    checkpoint("mixed");
    key("space");
    checkpoint("all");
    click(68,259);
    click(775,20);
    key("Tab");
    checkpoint("typography");
    key("Tab");
    checkpoint("hint");
    chord("Control_L", "a");
    checkpoint("selected");
    key("BackSpace");
    checkpoint("error");
    key("space"); // Still invalid. Do not repeat the error.
    checkpoint("repeat");
    key("x");
    checkpoint("corrected");
    chord("Control_L", "a");
    settle();
    paste_fixture("Aé🚀e\u0301Z");
    checkpoint("unicode");
    key("Home");
    key("Right");
    checkpoint("caret");
    chord("Shift_L", "Right");
    chord("Shift_L", "Right");
    checkpoint("forward");
    key("q");
    checkpoint("replace");
    key("End");
    chord("Shift_L", "Left");
    chord("Shift_L", "Left");
    checkpoint("reverse");
    key("Tab");
    checkpoint("blurred");
    chord("Shift_L", "Tab");
    key("End");
    checkpoint("refocused");
    key("Right");
    checkpoint("unchanged");
    chord("Control_L", "a");
    settle();
    paste_fixture("ab אבג cd");
    checkpoint("bidi");
    key("Home");
    key("Right");
    for (int i = 0; i < 3; ++i) chord("Shift_L", "Right");
    checkpoint("split");
    click(68,283);
    checkpoint("status");
    click(775,20);
    key("Tab");
    key("Return");
    checkpoint("changed");
}

int main(int argc, char **argv) {
    if (argc != 2 || !getenv("PLASMA_PRIVATE_XVFB") || getenv("WAYLAND_DISPLAY")) return 1;
    d = XOpenDisplay(NULL);
    assert(d);
    ready();
    if (!strcmp(argv[1], "atspi")) {
        accessible_steps();
    } else {
        if (!strcmp(argv[1], "light")) click(681,101);
        click(68,307);
        click(258,134);
        if (!strcmp(argv[1], "compare")) {
            XTestFakeMotionEvent(d, -1, x0+280, y0+217, 0);
            settle();
            for (int i = 0; i < 13; ++i) {
                button(i < 9 ? 5 : 4);
                settle();
                XImage *im = XGetImage(d, win, 0, 0, 820, 486, AllPlanes, ZPixmap);
                assert(im && im->bits_per_pixel == 32);
                assert(fwrite(im->data, im->bytes_per_line, 486, stdout) == 486);
                XDestroyImage(im);
            }
        } else if (!strcmp(argv[1], "plain")) latency();
        else if (!strcmp(argv[1], "light") || !strcmp(argv[1], "dark")) {
            int light = !strcmp(argv[1], "light");
            unsigned ring = light ? 0x006c79 : 0x00e5ff;
            for (const char *p = "clavier"; *p; ++p) {
                char k[2] = {*p, 0};
                key(k);
                XFlush(d);
                usleep(40000);
            }
            key("Tab");
            settle();
            key("End");
            capture(196,340,ring);
            key("Return");
            settle();
            key("Return");
            settle();
            key("Escape");
            capture(193,141,ring);
            click(68,235);
            click(300,120);
            key("Tab");
            capture(193,175,ring);
            click(68,163);
            key("Tab");
            capture(7,198,ring);
            click(68,187);
            click(760,20);
            key("Tab");
            capture(193,127,ring);
            click(68,97);
            click(light ? 681 : 620, 101);
            for (int i = 0; i < (light ? 2 : 3); i++) {
                key("Tab");
                settle();
            }
            capture(665,146,light ? 0xffffff : 0x16121f);
        } else {
            latency();
            pace("filter");
            pace("resize");
            XResizeWindow(d, win, 820, 486);
            settle();
            XTestFakeMotionEvent(d, -1, x0+280, y0+217, 0);
            settle();
            pace("scroll");
        }
    }
    XEvent e = {0};
    e.xclient.type = ClientMessage;
    e.xclient.window = win;
    e.xclient.message_type = XInternAtom(d, "WM_PROTOCOLS", False);
    e.xclient.format = 32;
    e.xclient.data.l[0] = XInternAtom(d, "WM_DELETE_WINDOW", False);
    XSendEvent(d, win, False, NoEventMask, &e);
    XSync(d, False);
    XCloseDisplay(d);
}
