/* Ecore_X XDND version readback without build-time EFL development headers. */
#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <dlfcn.h>
#include <stdio.h>

int main(void)
{
    void *lib = dlopen("libecore_x.so.1", RTLD_NOW | RTLD_GLOBAL);
    if (!lib) { fprintf(stderr, "%s\n", dlerror()); return 2; }
    int (*init)(const char *) = dlsym(lib, "ecore_x_init");
    unsigned int (*window_new)(unsigned int, int, int, int, int) = dlsym(lib, "ecore_x_window_new");
    void (*aware_set)(unsigned int, int) = dlsym(lib, "ecore_x_dnd_aware_set");
    void (*sync)(void) = dlsym(lib, "ecore_x_sync");
    Display *(*display_get)(void) = dlsym(lib, "ecore_x_display_get");
    int (*version_get)(unsigned int) = dlsym(RTLD_DEFAULT, "ecore_x_dnd_version_get");
    void (*window_free)(unsigned int) = dlsym(lib, "ecore_x_window_free");
    int (*shutdown)(void) = dlsym(lib, "ecore_x_shutdown");
    if (!init || !window_new || !aware_set || !sync || !display_get ||
        !version_get || !window_free || !shutdown) return 3;
    if (!init(0)) return 4;
    unsigned int win = window_new(0, 0, 0, 64, 64);
    aware_set(win, 1);
    sync();
    Display *d = display_get();
    Atom property = XInternAtom(d, "XdndAware", False), type = None;
    int format = 0;
    unsigned long count = 0, after = 0;
    unsigned char *data = 0;
    XGetWindowProperty(d, win, property, 0, 1, False, XA_ATOM,
                       &type, &format, &count, &after, &data);
    int version = version_get(win);
    printf("raw_format=%d raw_value=%ld ecore_version=%d expected=5\n",
           format, data ? ((long *)data)[0] : -1L, version);
    if (data) XFree(data);
    window_free(win);
    shutdown();
    return version == 5 ? 0 : 1;
}
