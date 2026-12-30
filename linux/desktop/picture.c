// Small PNG selections on a private X connection. Pump on the UI thread.
// No INCR transfers or other MIME types. A rejected paste leaves the caller's pixels intact.
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#if __has_include(<png.h>) && __has_include(<X11/Xlib.h>)
#include <dlfcn.h>
#include <time.h>
#include <png.h>
#include <X11/Xlib.h>
#include <X11/Xatom.h>

#define XL(X) X(XOpenDisplay) X(XCloseDisplay) X(XCreateSimpleWindow) X(XInternAtom) X(XSetSelectionOwner) X(XGetSelectionOwner) X(XChangeProperty) X(XSendEvent) X(XConvertSelection) X(XNextEvent) X(XPending) X(XFlush) X(XFree) X(XGetWindowProperty) X(XDeleteProperty)
#define PNG_API(X) X(png_image_begin_read_from_memory) X(png_image_finish_read) X(png_image_write_to_memory) X(png_image_free)
#define FIELD(fn) __typeof__(&fn) fn;
#define LIMIT (192u * 1024u)
static _Thread_local struct {
    void *x, *png;
    XL(FIELD)
    PNG_API(FIELD)
    Display *display;
    Window window;
    Atom clipboard, targets, type, data;
    uint8_t *encoded;
    size_t size;
    uint64_t deadline;
} pic;

static uint64_t picture_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (uint64_t)t.tv_sec * 1000 + t.tv_nsec / 1000000;
}

static void picture_close(void) {
    if (pic.display) pic.XCloseDisplay(pic.display);
    if (pic.png) dlclose(pic.png);
    if (pic.x) dlclose(pic.x);
    free(pic.encoded);
    memset(&pic, 0, sizeof pic);
}

static int picture_open(void) {
    if (pic.display) return 1;
    if (!getenv("DISPLAY") || getenv("WAYLAND_DISPLAY")) return 0;
    pic.x = dlopen("libX11.so.6",RTLD_NOW|RTLD_LOCAL);
    pic.png = dlopen("libpng16.so.16",RTLD_NOW|RTLD_LOCAL);
    if (!pic.x || !pic.png) goto fail;
#define LOAD_X(fn) if (!(pic.fn = dlsym(pic.x,#fn))) goto fail;
#define LOAD_PNG(fn) if (!(pic.fn = dlsym(pic.png,#fn))) goto fail;
    XL(LOAD_X)
    PNG_API(LOAD_PNG)
    Display *d = pic.display = pic.XOpenDisplay(NULL);
    if (!d) goto fail;
    pic.window = pic.XCreateSimpleWindow(d, DefaultRootWindow(d),0,0,1,1,0,0,0);
    pic.clipboard = pic.XInternAtom(d,"CLIPBOARD",False);
    pic.targets = pic.XInternAtom(d,"TARGETS",False);
    pic.type = pic.XInternAtom(d,"image/png",False);
    pic.data = pic.XInternAtom(d,"PLASMA_PNG",False);
    return 1;
fail:
    picture_close();
    return 0;
}

static int picture_encode(uint32_t w,uint32_t h,uint8_t *bytes,uint64_t cap) {
    if (!w || !h || w > 4096 || h > 4096 || (uint64_t)w*h*4 > cap) return 0;
    png_image image = {.version=PNG_IMAGE_VERSION,.width=w,.height=h,.format=PNG_FORMAT_RGBA};
    size_t n = LIMIT;
    uint8_t *buffer = malloc(n);
    if (!buffer) return 0;
    int ok = pic.png_image_write_to_memory(&image,buffer,&n,0,bytes,0,NULL);
    pic.png_image_free(&image);
    if (!ok) { free(buffer); return 0; }
    pic.XSetSelectionOwner(pic.display,pic.clipboard,pic.window,CurrentTime);
    if (pic.XGetSelectionOwner(pic.display,pic.clipboard) != pic.window) { free(buffer); return 0; }
    free(pic.encoded);
    pic.encoded = buffer;
    pic.size = n;
    return 1;
}

static void picture_reply(XSelectionRequestEvent *r) {
    Display *d = pic.display;
    XEvent e = {0};
    e.xselection = (XSelectionEvent){ .type=SelectionNotify,.display=d,.requestor=r->requestor,
        .selection=r->selection,.target=r->target,.time=r->time,.property=None };
    Atom dest = r->property == None ? r->target : r->property;
    if (r->selection == pic.clipboard && pic.size && r->owner == pic.window) {
        if (r->target == pic.targets) {
            Atom types[] = {pic.targets,pic.type};
            pic.XChangeProperty(d,r->requestor,dest,XA_ATOM,32,PropModeReplace,(unsigned char*)types,2);
            e.xselection.property = dest;
        } else if (r->target == pic.type) {
            pic.XChangeProperty(d,r->requestor,dest,pic.type,8,PropModeReplace,pic.encoded,(int)pic.size);
            e.xselection.property = dest;
        }
    }
    pic.XSendEvent(d,r->requestor,False,0,&e);
    pic.XFlush(d);
}

static uint32_t picture_read(uint32_t maxw,uint32_t maxh,uint8_t *bytes,uint64_t cap) {
    Atom type = 0;
    int format = 0;
    unsigned long n=0, more=0;
    unsigned char *data=NULL;
    uint32_t result=3;
    png_image im = {.version=PNG_IMAGE_VERSION};
    if (pic.XGetWindowProperty(pic.display,pic.window,pic.data,0,LIMIT/4,True,pic.type,&type,&format,&n,&more,&data) != Success ||
        type!=pic.type || format!=8 || more || !data || !n || n>LIMIT) goto done;
    if (!pic.png_image_begin_read_from_memory(&im,data,n)) goto done;
    if (!im.width || !im.height || im.width>4096 || im.height>4096 || im.width>maxw || im.height>maxh ||
        (uint64_t)im.width*im.height*4>cap) { result=4; goto done; }
    im.format=PNG_FORMAT_RGBA;
    size_t size=PNG_IMAGE_SIZE(im);
    uint8_t *temp=malloc(size);
    if (!temp) goto done;
    if (pic.png_image_finish_read(&im,NULL,temp,0,NULL)) {
        memcpy(bytes,temp,size);
        result=(im.width<<16)|im.height;
    }
    free(temp);
done:
    if (data) pic.XFree(data);
    pic.png_image_free(&im);
    return result;
}

uint32_t plasma_desktop_picture(uint32_t op,uint32_t w,uint32_t h,uint8_t *bytes,uint64_t cap) {
    if (op==3) { picture_close(); return 0; }
    if (!op && !pic.display) return 0;
    if (!picture_open()) return 3;
    if (op==1) return picture_encode(w,h,bytes,cap) ? 1 : 3;
    if (op==2 && !pic.deadline) {
        pic.XDeleteProperty(pic.display,pic.window,pic.data);
        pic.XConvertSelection(pic.display,pic.clipboard,pic.type,pic.data,pic.window,CurrentTime);
        pic.XFlush(pic.display);
        pic.deadline=picture_ms()+2000;
    }
    for (unsigned i=0;i<64 && pic.XPending(pic.display);i++) {
        XEvent e;
        pic.XNextEvent(pic.display,&e);
        if (e.type==SelectionRequest) picture_reply(&e.xselectionrequest);
        if (e.type==SelectionClear && pic.XGetSelectionOwner(pic.display,pic.clipboard)!=pic.window) {
            free(pic.encoded); pic.encoded=NULL; pic.size=0;
        }
        if (e.type==SelectionNotify && pic.deadline && e.xselection.requestor==pic.window &&
            e.xselection.target==pic.type && e.xselection.selection==pic.clipboard) {
            pic.deadline=0;
            return e.xselection.property==pic.data ? picture_read(w,h,bytes,cap) : 3;
        }
    }
    if (pic.deadline && picture_ms()>=pic.deadline) { pic.deadline=0; return 3; }
    return pic.deadline ? 2 : 0;
}
#else
uint32_t plasma_desktop_picture(uint32_t op,uint32_t w,uint32_t h,uint8_t *bytes,uint64_t cap) {
    (void)w;(void)h;(void)bytes;(void)cap;
    return op==1 || op==2 ? 3 : 0;
}
#endif
