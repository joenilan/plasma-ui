// Exactly one application is open in this isolated, window-manager-free X server.
#include <X11/Xlib.h>
#include <X11/extensions/XTest.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
int main(int argc, char **argv) {
    if (!getenv("PLASMA_PRIVATE_XVFB") || (argc < 2 || argc > 6)) return 1;
    Display *d = XOpenDisplay(NULL);
    if (!d) return 2;
    Window root = DefaultRootWindow(d), parent, *wins, win = None;
    unsigned n;
    if (!XQueryTree(d,root,&root,&parent,&wins,&n)) return 3;
    for (unsigned i=0;i<n;i++) {
        char *title = NULL;
        if (XFetchName(d,wins[i],&title) && title && strstr(title,argv[1])) win=wins[i];
        if (title) XFree(title);
    }
    XFree(wins);
    if (!win) return 4;
    if (argc == 3 && (!strcmp(argv[2],"mapped") || !strcmp(argv[2],"unmapped"))) {
        XWindowAttributes a;
        if (!XGetWindowAttributes(d,win,&a)) return 8;
        int want = !strcmp(argv[2],"mapped") ? IsViewable : IsUnmapped;
        XCloseDisplay(d);
        return a.map_state == want ? 0 : 9;
    }
    if (argc == 5 && !strcmp(argv[2],"hold")) {
        XSetInputFocus(d,win,RevertToParent,CurrentTime);
        XTestFakeMotionEvent(d,-1,atoi(argv[3]),atoi(argv[4]),0);
        XTestFakeButtonEvent(d,1,True,30);
    } else if (argc == 5 && !strcmp(argv[2],"motion")) {
        XTestFakeMotionEvent(d,-1,atoi(argv[3]),atoi(argv[4]),0);
    } else if (argc == 3 && !strcmp(argv[2],"release")) {
        XTestFakeButtonEvent(d,1,False,0);
    } else if (argc == 3 && !strcmp(argv[2],"blur")) {
        XSetInputFocus(d,root,RevertToParent,CurrentTime);
    } else if (argc == 5 && (!strcmp(argv[2],"ctrl") || !strcmp(argv[2],"shift"))) {
        KeyCode mod = XKeysymToKeycode(d,XStringToKeysym(!strcmp(argv[2],"ctrl") ? "Control_L" : "Shift_L"));
        if (!mod) return 5;
        XSetInputFocus(d,win,RevertToParent,CurrentTime);
        XTestFakeKeyEvent(d,mod,True,0);
        XTestFakeMotionEvent(d,-1,atoi(argv[3]),atoi(argv[4]),20);
        XTestFakeButtonEvent(d,1,True,30);
        XTestFakeButtonEvent(d,1,False,40);
        XTestFakeKeyEvent(d,mod,False,20);
    } else if (argc == 5 && !strcmp(argv[2],"resize")) {
        int w = atoi(argv[3]), h = atoi(argv[4]);
        if (w <= 0 || w > DisplayWidth(d,DefaultScreen(d)) ||
            h <= 0 || h > DisplayHeight(d,DefaultScreen(d))) return 6;
        XResizeWindow(d,win,(unsigned)w,(unsigned)h);
    } else if (argc == 4 && !strcmp(argv[2],"paste")) {
        // Own CLIPBOARD for one real Ctrl+V, then release it.
        Atom clip = XInternAtom(d,"CLIPBOARD",False), utf8 = XInternAtom(d,"UTF8_STRING",False);
        Window owner = XCreateSimpleWindow(d,root,0,0,1,1,0,0,0);
        KeyCode mod = XKeysymToKeycode(d,XStringToKeysym("Control_L")), v = XKeysymToKeycode(d,XStringToKeysym("v"));
        XSetSelectionOwner(d,clip,owner,CurrentTime);
        XSetInputFocus(d,win,RevertToParent,CurrentTime);
        XTestFakeKeyEvent(d,mod,True,10);
        XTestFakeKeyEvent(d,v,True,10);
        XTestFakeKeyEvent(d,v,False,10);
        XTestFakeKeyEvent(d,mod,False,10);
        XSync(d,False);
        XEvent ask;
        int tries = 3000;
        while (!XCheckTypedWindowEvent(d,owner,SelectionRequest,&ask) && --tries) usleep(1000);
        if (!tries) return 8;
        XSelectionRequestEvent *r = &ask.xselectionrequest;
        if (r->target != utf8 || r->property == None) return 9;
        XChangeProperty(d,r->requestor,r->property,utf8,8,PropModeReplace,(unsigned char *)argv[3],(int)strlen(argv[3]));
        XEvent reply = {.xselection = {.type=SelectionNotify,.requestor=r->requestor,.selection=clip,
            .target=utf8,.property=r->property,.time=r->time}};
        XSendEvent(d,r->requestor,False,NoEventMask,&reply);
        XSync(d,False);
        XDestroyWindow(d,owner);
    } else if (argc == 6 && !strcmp(argv[2],"multi")) {
        // x y count: repeated clicks in one place, fast enough to count together.
        XSetInputFocus(d,win,RevertToParent,CurrentTime);
        XTestFakeMotionEvent(d,-1,atoi(argv[3]),atoi(argv[4]),0);
        for (int i = atoi(argv[5]); i > 0; i--) {
            XTestFakeButtonEvent(d,1,True,40);
            XTestFakeButtonEvent(d,1,False,40);
        }
    } else if (argc == 4 && !strcmp(argv[2],"held")) {
        // The clipboard must hold exactly this text.
        Atom clip = XInternAtom(d,"CLIPBOARD",False), utf8 = XInternAtom(d,"UTF8_STRING",False), type;
        Window asker = XCreateSimpleWindow(d,root,0,0,1,1,0,0,0);
        XConvertSelection(d,clip,utf8,utf8,asker,CurrentTime);
        XSync(d,False);
        XEvent got;
        int tries = 3000;
        while (!XCheckTypedWindowEvent(d,asker,SelectionNotify,&got) && --tries) usleep(1000);
        if (!tries || got.xselection.property == None) return 8;
        int format;
        unsigned long count, left;
        unsigned char *text = NULL;
        if (XGetWindowProperty(d,asker,utf8,0,1024,False,AnyPropertyType,&type,&format,&count,&left,&text) || !text) return 9;
        if (left || count != strlen(argv[3]) || memcmp(text,argv[3],count)) return 10;
        XFree(text);
        XDestroyWindow(d,asker);
    } else if (argc == 3 && !strcmp(argv[2],"unowned")) {
        // Copying must not have claimed the clipboard.
        if (XGetSelectionOwner(d,XInternAtom(d,"CLIPBOARD",False)) != None) return 7;
    } else if (argc >= 4) {
        // x y [button] for a click or wheel notch, x y endX endY for a drag.
        int button = argc == 5 ? atoi(argv[4]) : 1;
        XSetInputFocus(d,win,RevertToParent,CurrentTime);
        XTestFakeMotionEvent(d,-1,atoi(argv[2]),atoi(argv[3]),0);
        XTestFakeButtonEvent(d,button,True,30);
        if (argc == 6)
            XTestFakeMotionEvent(d,-1,atoi(argv[4]),atoi(argv[5]),100);
        XTestFakeButtonEvent(d,button,False,60);
        XTestFakeMotionEvent(d,-1,1,1,30);
    } else if (argc == 3 && !strcmp(argv[2],"narrow")) {
        XResizeWindow(d,win,480,470);
    } else if (argc == 3) {
        const char *name = argv[2];
        const char *modifier = NULL;
        KeyCode extra = 0;
        if (!strncmp(name,"Ctrl+Shift+",11)) { name += 5; extra = XKeysymToKeycode(d,XStringToKeysym("Control_L")); }
        if (!strncmp(name,"Shift+",6)) { name += 6; modifier = "Shift_L"; }
        else if (!strncmp(name,"Ctrl+",5)) { name += 5; modifier = "Control_L"; }
        else if (!strncmp(name,"Alt+",4)) { name += 4; modifier = "Alt_L"; }
        KeyCode key = XKeysymToKeycode(d,XStringToKeysym(name));
        KeyCode mod = modifier ? XKeysymToKeycode(d,XStringToKeysym(modifier)) : 0;
        if (!key || (modifier && !mod)) return 5;
        XSetInputFocus(d,win,RevertToParent,CurrentTime);
        if (extra) XTestFakeKeyEvent(d,extra,True,10);
        if (mod) XTestFakeKeyEvent(d,mod,True,10);
        XTestFakeKeyEvent(d,key,True,10);
        XTestFakeKeyEvent(d,key,False,10);
        if (mod) XTestFakeKeyEvent(d,mod,False,10);
        if (extra) XTestFakeKeyEvent(d,extra,False,10);
    } else {
        XEvent e = {0};
        e.xclient.type = ClientMessage;
        e.xclient.window = win;
        e.xclient.message_type = XInternAtom(d,"WM_PROTOCOLS",False);
        e.xclient.format = 32;
        e.xclient.data.l[0] = XInternAtom(d,"WM_DELETE_WINDOW",False);
        XSendEvent(d,win,False,NoEventMask,&e);
    }
    XSync(d,False);
    XCloseDisplay(d);
}
