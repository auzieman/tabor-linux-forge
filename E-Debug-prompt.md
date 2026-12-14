## Update — 2026-11-19

This earlier diagnostic suggestion is superseded by the measured EFL investigation
in `amigaos-toolchain_patch` commit `ed7addb2340dde59486c3b4c19158b43f92ff8c9`
(`efl/be-wm-state`). Its A1222 kernel-020 chroot test found that EFL 1.28.1
reads the first byte of the X11 format-32 `WM_STATE` property. On big-endian,
`NormalState` is then misread as `WithdrawnState`; Elementary's automatic
no-render policy leaves client interiors empty. Patch 0001 reads the `long`
element and made Elementary, Terminology, and E dialogs render in that test.
Patch 0002 fixes the same byte-order error for `XdndAware` version reads.

The correction was then validated on this Forge image's physical A1222 Xorg
session: [the before/after record](docs/builds/e-physical-xorg-20261119/README.md)
shows the installed `elementary_test` empty without the corrected read and
rendering its controls with a process-local override of that one function.
This validates the behavior on hardware, while a Debian EFL package build and
installed-package retest remain. A [second bounded run](docs/builds/e-physical-xorg-20261119/README.md)
also showed the `XdndAware` version read changing from 0 to 5 and captured
painted Elementary and E file-manager windows with both corrected reads. The
A1222 currently has
`libecore-x1:powerpcspe 1.28.1-1+spe6`, with library SHA256
`998aa110eed9f75643e6fd375808073071fc707c932f1d481b27792708883160`;
that is a different build from the test chroot's hashed library. The reviewed
series is pinned in the toolchain's EFL Debian package override for the package
build; the installed library has not been changed.

The small red-rectangle test below is still useful as a basic Evas probe, but
`xwininfo` reports window metadata, not its pixels. Its three proposed outcome
labels cannot establish a unique root cause. The upstream investigation used
server pixel readback, Elementary render state, and a patched before/after test
to identify the actual failure.

---

## Earlier diagnostic suggestion

cat << 'EOF' > /tmp/test_ee.c
#include <Ecore.h>
#include <Ecore_Evas.h>
#include <stdlib.h>

static Eina_Bool _quit_cb(void *data) {
    ecore_main_loop_quit();
    return ECORE_CALLBACK_CANCEL;
}

int main(int argc, char **argv) {
    int use_alpha = (argc > 1 && argv[1][0] == '1');
    ecore_evas_init();
    Ecore_Evas *ee = ecore_evas_new("software_x11", 0, 0, 300, 300, NULL);
    if (use_alpha) ecore_evas_alpha_set(ee, EINA_TRUE);
    Evas *evas = ecore_evas_get(ee);

    Evas_Object *bg = evas_object_rectangle_add(evas);
    evas_object_color_set(bg, 255, 0, 0, 255);
    evas_object_resize(bg, 300, 300);
    evas_object_show(bg);

    ecore_evas_show(ee);
    ecore_timer_add(2.0, _quit_cb, NULL);
    ecore_main_loop_begin();
    ecore_evas_shutdown();
    return 0;
}
EOF

gcc /tmp/test_ee.c -o /tmp/test_ee $(pkg-config --cflags --libs ecore ecore-evas evas)

echo "=== TEST A: 24-bit Default Visual ==="
EINA_LOG_LEVELS=ecore_evas:4,evas:4 /tmp/test_ee 0 &
PID=$!; sleep 0.8; xwininfo -tree -root | grep -i -C 2 "test_ee\|300x300"; wait $PID

echo "=== TEST B: 32-bit ARGB Alpha Visual ==="
EINA_LOG_LEVELS=ecore_evas:4,evas:4 /tmp/test_ee 1 &
PID=$!; sleep 0.8; xwininfo -tree -root | grep -i -C 2 "test_ee\|300x300"; wait $PID


Full response,
That makes sense—when an automated agent like Codex hits a wall on an architecture port like PowerPCSPE, it usually gets stuck chasing high-level symptoms because it doesn't know which half of the rendering pipeline is actually broken.
To unstick Codex immediately, give it a single, non-interactive shell command to run that executes Check 2 (the minimal raw Ecore_Evas test) and captures the X11 visual depth and Eina logs in one pass. That gives you an instant, undeniable binary answer on whether the bug is in the X11/Evas pixel blitter or the Edje/Elementary theme stack.

Copy-Paste Prompt / Command for Codex

You can paste this directly into your terminal or hand it to Codex to run on the A1222:
bash
cat << 'EOF' > /tmp/test_ee.c
#include <Ecore.h>
#include <Ecore_Evas.h>
#include <stdlib.h>

static Eina_Bool _quit_cb(void *data) {
    ecore_main_loop_quit();
    return ECORE_CALLBACK_CANCEL;
}

int main(int argc, char **argv) {
    int use_alpha = (argc > 1 && argv[1][0] == '1');
    ecore_evas_init();
    Ecore_Evas *ee = ecore_evas_new("software_x11", 0, 0, 300, 300, NULL);
    if (use_alpha) ecore_evas_alpha_set(ee, EINA_TRUE);
    Evas *evas = ecore_evas_get(ee);

    Evas_Object *bg = evas_object_rectangle_add(evas);
    evas_object_color_set(bg, 255, 0, 0, 255);
    evas_object_resize(bg, 300, 300);
    evas_object_show(bg);

    ecore_evas_show(ee);
    ecore_timer_add(2.0, _quit_cb, NULL);
    ecore_main_loop_begin();
    ecore_evas_shutdown();
    return 0;
}
EOF

gcc /tmp/test_ee.c -o /tmp/test_ee $(pkg-config --cflags --libs ecore ecore-evas evas)

echo "=== TEST A: 24-bit Default Visual ==="
EINA_LOG_LEVELS=ecore_evas:4,evas:4 /tmp/test_ee 0 &
PID=$!; sleep 0.8; xwininfo -tree -root | grep -i -C 2 "test_ee\|300x300"; wait $PID

echo "=== TEST B: 32-bit ARGB Alpha Visual ==="
EINA_LOG_LEVELS=ecore_evas:4,evas:4 /tmp/test_ee 1 &
PID=$!; sleep 0.8; xwininfo -tree -root | grep -i -C 2 "test_ee\|300x300"; wait $PID
Use code with caution.

How to Read the Result & Direct Codex Next

• Case 1: Test A paints a solid red box, Test B paints garbage/transparent.
	• Root Cause: The bug is 100% isolated to 32-bit ARGB visual handling on big-endian (ecore_evas_x.c / evas_xlib_outbuf.c), NOT missing Debian packages.
	• Tell Codex: "Inspect ecore_evas_x.c where alpha visuals are selected via XMatchVisualInfo / XRenderFindVisualFormat, and check evas_xlib_outbuf.c where 32-bit ARGB buffers are written to XImage on big-endian (WORDS_BIGENDIAN)."
• Case 2: BOTH Test A and Test B paint a solid red box.
	• Root Cause: The X11 backend, Evas software engine, and big-endian pixel blitting are working properly. The breakage is in Edje/Elementary (either missing runtime packages or big-endian .edj / Embryo compilation).
	• Tell Codex: "Evas software_x11 renders raw objects fine. Run EINA_LOG_LEVELS=edje:4,elementary:4 elementary_test and test copying default.edj from the working amd64 VM to isolate whether edje_cc/embryo_cc or a missing runtime package is breaking widget layout."
• Case 3: NEITHER Test A nor Test B paints red.
	• Root Cause: Even basic client software_x11 window blitting is failing (independent of ARGB visuals and Elementary).
	• Tell Codex: "Compare the EINA_LOG output from /tmp/test_ee 0 against the amd64 VM, focusing on evas_software_x11 outbuf creation and XPutImage / XShmPutImage paths."
If you paste the output of that test script (or let me know which of the three cases happened), I can help you write the exact fix or patch for Codex to apply.
