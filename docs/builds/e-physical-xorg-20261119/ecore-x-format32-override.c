/* Diagnostic process-local implementation of derf's two format-32 reads.
 * This is not an EFL package or a replacement for the reviewed quilt series. */
#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <X11/Xutil.h>
#include <dlfcn.h>

static Display *display_get(void)
{
    typedef Display *(*display_get_fn)(void);
    display_get_fn fn = (display_get_fn)dlsym(RTLD_DEFAULT, "ecore_x_display_get");
    return fn ? fn() : 0;
}

int ecore_x_icccm_state_get(unsigned int win)
{
    Display *d = display_get();
    if (!d) return -1;
    Atom property = XInternAtom(d, "WM_STATE", False), type = None;
    int format = 0;
    unsigned long count = 0, after = 0;
    unsigned char *data = 0;
    int state = -1;
    if (XGetWindowProperty(d, win, property, 0, 2, False, property,
                           &type, &format, &count, &after, &data) == Success &&
        type == property && format == 32 && count == 2 && data) {
        long value = ((long *)data)[0];
        if (value == WithdrawnState) state = 0;
        else if (value == NormalState) state = 1;
        else if (value == IconicState) state = 2;
    }
    if (data) XFree(data);
    return state;
}

int ecore_x_dnd_version_get(unsigned int win)
{
    Display *d = display_get();
    if (!d) return 0;
    Atom property = XInternAtom(d, "XdndAware", False), type = None;
    int format = 0;
    unsigned long count = 0, after = 0;
    unsigned char *data = 0;
    int version = 0;
    if (XGetWindowProperty(d, win, property, 0, 1, False, XA_ATOM,
                           &type, &format, &count, &after, &data) == Success &&
        type == XA_ATOM && format == 32 && count == 1 && data)
        version = (int)((unsigned long *)data)[0];
    if (data) XFree(data);
    return version;
}
