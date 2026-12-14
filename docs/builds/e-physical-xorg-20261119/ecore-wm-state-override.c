#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <X11/Xutil.h>
#include <dlfcn.h>

typedef int (*state_get_fn)(unsigned int);
int ecore_x_icccm_state_get(unsigned int win)
{
    static state_get_fn original;
    if (!original) original = (state_get_fn)dlsym(RTLD_NEXT, "ecore_x_icccm_state_get");
    Display *d = XOpenDisplay(0);
    if (!d) return original ? original(win) : -1;
    Atom wm_state = XInternAtom(d, "WM_STATE", False), type = None;
    int format = 0;
    unsigned long count = 0, after = 0;
    unsigned char *data = 0;
    int result = XGetWindowProperty(d, win, wm_state, 0, 2, False, wm_state,
                                    &type, &format, &count, &after, &data);
    int state = -1;
    if (result == Success && type == wm_state && format == 32 && count == 2 && data) {
        long value = ((long *)data)[0];
        if (value == WithdrawnState) state = 0;
        else if (value == NormalState) state = 1;
        else if (value == IconicState) state = 2;
    }
    if (data) XFree(data);
    XCloseDisplay(d);
    return state;
}
