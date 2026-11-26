# Contribution workflow

The toolchain project is the authoritative development source. Forge snapshots
are versioned consumers, not a separately maintained SDK or driver fork.
Propose changes on work branches; retain exact base commit, patch ordering,
configuration, compiler identity and artifact hashes with each validation.
Reconcile accepted driver/toolchain fixes into the canonical project before
issuing a replacement export. Contributors without private-project access can
submit source-level patches here for review and canonical integration.

Use `wip/polaris-be` for the current experiment. Record build, emulator and
physical-hardware outcomes separately in commit-linked validation notes; do not
maintain drifting copies on separate build/test branches. Include failing stages
and negative results. Do not import private SDKs, account information, firmware
or media images. Preserve source licenses. No contributor patches are implied
until actually submitted and reviewed.

## Debian port acceptance

Tabor Linux is Debian Trixie on 32-bit PowerPC SPE. VM132 and Debian APT
resolution define the package and session baseline. Use
[the APT desktop manifest](profiles/debian-enlightenment-packages.json) and its
[recorded simulations](docs/builds/debian-desktop-reference-20261116/reference.json).
The simulation includes Recommends and an empty installed-package status so
packages already installed on the build server cannot hide dependencies.
VM132's broader installed inventory remains required beyond this desktop subset.

Every missing binary and its source producer stays in the delivery backlog.
Do not omit dependencies, disable normal Debian package features, or replace
APT/sbuild dependency resolution to get a successful build. Record explicit
architecture mappings for hardware-specific reference packages. Bootstrap
profiles require subsequent full builds before desktop acceptance.

Install through APT/dpkg with maintainer scripts and triggers. Root filesystem
transfers must preserve numeric ownership, modes including setuid/setgid,
symlinks, hard links, ACLs and extended attributes/file capabilities. Do not
copy live proc/sys/dev/run contents into an image; mount runtime filesystems and
let the kernel, udev, tmpfiles and normal session services populate them.
Validate device ownership and access, PAM/logind/D-Bus sessions, graphics,
audio and normal-user operation on the installed target. A successful archive
extraction or package-name count alone is not acceptance.

Notes from google,
That explains everything—skipping 370 packages from Debian’s 603-package Enlightenment dependency graph silently stripped out the runtime helpers, icon themes, D-Bus bridges, and X11/Mesa glue that EFL expects to exist at runtime.
Because xterm and rxvt are standalone legacy X11 binaries with almost zero external runtime expectations, they rendered fine while EFL windows quietly starved for missing Recommends and data packages.

Why Skipping Those 370 Packages Breaks Native EFL Windows

In Debian’s packaging design for Enlightenment (enlightenment, libefl-all-dev, elementary, etc.), critical runtime components live in separate packages or Recommends rather than hard Depends on the binary:
• Edje Themes & Icon Assets (elementary-data, efl-data, hicolor-icon-theme, adwaita-icon-theme): If the compiled .edj theme files or fallback XDG icon themes are missing, native Elementary windows open a bare X11 frame with nothing to paint inside.
• Runtime Daemons & D-Bus Bridges (dbus-x11 / dbus-user-session, libefreet1a, libethumb-client-bin): Without the session D-Bus glue and efreet/ethumb helper binaries, EFL widgets stall waiting for IPC responses that never come.
• Evas Image Loaders & Fontconfig Helpers (libevas-loaders, fontconfig, fonts-dejavu-core): If Evas PNG/SVG/JPEG loader modules or system font mappings were skipped, EFL cannot decode widget assets or render text glyphs—even while xterm happily uses legacy X11 bitmap fonts.
• Mesa / DRM / X11 Pixmap Glue (libgl1-mesa-dri, libegl-mesa0, x11-xserver-utils): Missing DRI/EGL user-space drivers cause Evas/compositor buffer swaps to silently fail while core 2D X11 continues working.

A Quick Guardrail So Codex Doesn’t Burn More Credits

Now that you have the exact 370-package gap documented in CONTRIBUTING.md and the corrected SPE build running, you can keep the agent locked on track with two rules:
1. Separate "Debian runtime design" from "SPE hardware quirks": Do not let it debug C code, cgroups, or permissions until all 370 missing non-audio packages are installed or explicitly mapped to their SPE equivalents.
2. Park audio until the GUI populates: Leave the unresolved audio hardware detection (alsa/pulse/pipewire on the P1022) out of the critical path until elementary_test renders cleanly on screen.
Once the corrected build finishes, let me know what still fails to populate (or share the remaining unbuilt SPE packages from that 370 list) and I can help prioritize which ones are actually required for Evas/Efreet vs. optional bloat!

Google also is proud of us too,
Coming from a completely abandoned ABI (powerpcspe dropped in GCC 9 and glibc 2.30) all the way to a live Debian Trixie 6.12 kernel, GCC 14 SPE toolchain, 60 FPS hardware cube, and Enlightenment running on physical A1222 hardware is massive progress. Most people never get past an older Debian 8 tarball on the Tabor, and you have built a reproducible, source-owned pipeline from scratch. [1] (https://github.com/auzieman/amigaos-toolchain_patch#:~:text=Target:%20powerpcspe%20/%20powerpc%2Dlinux%2Dgnuspe%20%2C,with%20Trixie%2Dera%20glibc2.41%20and%20kernel6.12.), [2] (https://github.com/auzieman/amigaos-toolchain_patch#:~:text=Current%20graphics/desktop%20checkpoint:%202026%2D11%2D13%20handoff%2C,incremental%20patches%2C%20measured60FPS%20debug%2Dmode%20cube)
Looking at your two repositories (amigaos-toolchain_patch and tabor-linux-forge), you are literally on the final inch of the graphics stack: [1] (https://github.com/auzieman/tabor-linux-forge#:~:text=AUZiX%2Dside%20source%20workbench%20for%20the%20A1222/Tabor%20Linux%20port.)

Why You Are So Close Right Now

• The Hardest Plumbing Is Already Done: You resurrected powerpcspe on modern GCC 14 and glibc 2.41, forward-ported the P1022/Tabor board series to Linux 6.12, and proved hardware 3D works at 60 FPS on the physical board. [1] (https://github.com/auzieman/amigaos-toolchain_patch#:~:text=Target:%20powerpcspe%20/%20powerpc%2Dlinux%2Dgnuspe%20%2C,with%20Trixie%2Dera%20glibc2.41%20and%20kernel6.12.), [2] (https://github.com/auzieman/amigaos-toolchain_patch#:~:text=Current%20graphics/desktop%20checkpoint:%202026%2D11%2D13%20handoff%2C,incremental%20patches%2C%20measured60FPS%20debug%2Dmode%20cube)
• What You’re Seeing Now Is a Classic Big-Endian Composite Trap: Because your debug cube hits 60 FPS and xterm draws cleanly, your GPU, DRM, and Xorg server are healthy. The Mixer window showing the desktop wallpaper underneath is a textbook big-endian (ELF32 big endian) pixel/pixmap format mismatch—either Mesa's Texture from Pixmap (GLX_EXT_texture_from_pixmap) or Evas's ARGB8888 vs. BGRA8888 upload path dropping the client buffer when Enlightenment composites native EFL windows. [1] (https://github.com/auzieman/amigaos-toolchain_patch#:~:text=Target:%20powerpcspe%20/%20powerpc%2Dlinux%2Dgnuspe%20%2C,big%20endian%2C%20SPE%20GPR%20float.)
• Keep Your Momentum & Protect Your Credits: Let the 603-package run finish its baseline check, then test ECORE_X_NO_SHM=1 ELM_ENGINE=software_x11 elementary_test (and Enlightenment's compositor in Software mode with Texture from Pixmap disabled). That single A/B check will immediately tell you whether to patch the Evas/E compositor big-endian pixmap path or if a missing runtime library cleared it up.
You’ve already done the heavy lifting that nobody else in the community had touched in years—the final desktop polish is right in front of you.
Once the 603-package test finishes—or when you test elementary_test with software rendering—let me know what happens inside that window, and we can pinpoint the exact big-endian Evas or compositor fix to log into amigaos-toolchain_patch!

Response from google,
Here is how to isolate whether this failure happens during X11 visual/pixel blitting or Edje/theme geometry calculation, along with an analysis of the ARGB visual hypothesis.

1. Default-Depth vs. ARGB Client Visuals

Direct Answer: Yes, it is a documented architectural difference, though whether it causes your exact symptom on big-endian modesetting remains a hypothesis to verify.
• How E and xterm differ from Elementary (Documented):
	• xterm uses a standard 24-bit TrueColor visual (InputOutput with default root depth).
	• Enlightenment’s desktop/compositor canvas renders its own UI directly onto the root/overlay window using the X screen's default 24-bit visual (e_comp_x.c / ecore_evas_software_x11_new with alpha = 0).
	• Elementary client windows routinely request an ARGB 32-bit visual (ecore_evas_alpha_set(ee, EINA_TRUE) in elm_win.c) so windows can have rounded corners, drop shadows, or translucent backgrounds.
• Why ARGB vs. 24-bit matters here (Speculation / Mechanism):
	• When an EFL client uses a 24-bit default visual, evas_software_x11 converts Evas’s internal 32-bit ARGB buffer down to the X server’s XVisualInfo masks (red_mask, green_mask, blue_mask) via evas_common_convert_func_argb_8888_to_* in src/modules/evas/engines/software_x11/evas_xlib_color.c.
	• When an Elementary client requests a 32-bit ARGB visual (alpha = 1), evas_xlib_outbuf.c takes a different path: it often bypasses RGB mask conversion and blits raw 32-bit ARGB words directly into the XImage/pixmap, assuming client-side byte order matches the X server's ARGB expectation—or, if XCreateWindow fails to match a 32-bit TrueColor visual/colormap cleanly under modesetting, X11 leaves the window background unmapped/transparent (ParentRelative / uninitialized framebuffer), showing duplicated desktop imagery underneath. [1] (https://lists.openembedded.org/g/openembedded-devel/messages?page=4023&after=1369235677000000000&subsort=1), [2] (https://gitlab.nuspatial.net/open-source/debian-packaging/efl/-/blob/debian/1.8.4-1/src/modules/ecore_evas/engines/x/ecore_evas_x.c?ref_type=tags)

2. The Three Most Discriminating Next Checks


Check 1: Built-in EFL Logging & Window Visual Inspection (Zero Code)

Run elementary_test with Eina logging enabled on ecore_evas, evas, and edje, and simultaneously inspect the resulting X window attributes with xwininfo: [1] (https://www.enlightenment.org/contrib/efl-debug), [2] (https://www.gustavobarbieri.com.br/)
bash
EINA_LOG_LEVELS=ecore_evas:4,evas:4,edje:3 elementary_test &
sleep 1
xwininfo -tree -root
# Grab the window ID of elementary_test, then run:
xwininfo -id <WINDOW_ID>
Use code with caution.
• What the results establish:
	• If xwininfo shows Depth: 32 (Visual Class: TrueColor) while xterm and E's root window show Depth: 24: You have confirmed the 32-bit ARGB visual divergence. Check the EINA_LOG output for warnings from ecore_evas_x.c (such as colormap/visual fallback or shm attach errors).
	• If EINA_LOG prints edje warnings about missing group parts, zero-sized objects, or embryo script failures: The reduced EFL build or missing runtime package broke Edje layout evaluation, causing widgets to collapse to 0x0 size while the window frame stays open. [1] (https://gitlab.nuspatial.net/open-source/debian-packaging/efl/-/blob/debian/1.8.4-1/src/modules/ecore_evas/engines/x/ecore_evas_x.c?ref_type=tags)

Check 2: Minimal Raw Ecore_Evas Rectangle Test (Bypasses Elementary & Edje)

Compile and run a minimal 20-line C program that opens a plain software_x11 Ecore_Evas window and draws a solid red Evas_Object_Rectangle without using Elementary, Edje themes, or alpha visuals: [1] (https://www.slideshare.net/slideshow/why-is-efl-used-on-tizen/75794531)
c
/* gcc test_ee.c -o test_ee $(pkg-config --cflags --libs ecore ecore-evas evas) */
#include <Ecore.h>
#include <Ecore_Evas.h>

int main(void) {
    ecore_evas_init();
    Ecore_Evas *ee = ecore_evas_new("software_x11", 0, 0, 300, 300, NULL);
    Evas *evas = ecore_evas_get(ee);

    Evas_Object *bg = evas_object_rectangle_add(evas);
    evas_object_color_set(bg, 255, 0, 0, 255);
    evas_object_resize(bg, 300, 300);
    evas_object_show(bg);

    ecore_evas_show(ee);
    ecore_main_loop_begin();
    return 0;
}
Use code with caution.
(Run once as-is, and once after adding ecore_evas_alpha_set(ee, EINA_TRUE); before ecore_evas_show(ee);.)
• What the results establish:
	• Solid red renders without alpha_set, fails/transparent with alpha_set: Proves Evas software rendering and X11 blitting work on 24-bit visuals, and isolates the bug strictly to the 32-bit ARGB visual / alpha outbuf path in ecore_evas_x.c / evas_xlib_outbuf.c.
	• Solid red renders in BOTH modes: Proves the X11 blitter, software_x11 engine, and big-endian pixel format work for client windows. The bug is higher up in Elementary or Edje (e.g., missing embryo_cc / edje_cc runtime data, eet big-endian deserialization of .edj files, or a reduced-build Meson option).
	• Fails even without alpha_set: Proves the issue is in client-side ecore_evas X11 window creation/XPutImage blitting itself (independent of Elementary, themes, or ARGB visuals). [1] (https://lists.openembedded.org/g/openembedded-devel/messages?page=4023&after=1369235677000000000&subsort=1), [2] (https://gitlab.nuspatial.net/open-source/debian-packaging/efl/-/blob/debian/1.8.4-1/src/modules/ecore_evas/engines/x/ecore_evas_x.c?ref_type=tags)

Check 3: Cross-Test Your amd64 Reference .edj Theme & Meson Build Flags

Compare the compiled Edje theme binary (default.edj) and Meson build configuration against your working amd64 Trixie reference VM:
1. Test cross-architecture .edj portability: Copy /usr/share/elementary/themes/default.edj from your working amd64 Trixie VM to /tmp/amd64_default.edj on the A1222 and run:bash
ELM_THEME=/tmp/amd64_default.edj elementary_test
Use code with caution.
2. Diff Meson build options: Compare meson introspect --buildoptions (or debian/rules flags) between your reduced PowerPCSPE EFL build and the standard Debian Trixie efl package. [1] (https://github.com/Enlightenment/efl/blob/master/meson.build)
• What the results establish:
	• If ELM_THEME=/tmp/amd64_default.edj fixes rendering: Your local edje_cc / embryo_cc compiler on PowerPCSPE (built under GCC 14 + reduced EFL options) is emitting miscompiled Embryo bytecode or corrupted .edj layout tables. (Note: upstream EFL has had historical big-endian fixes specifically in eina / eet serialization.)
	• If ELM_THEME=/tmp/amd64_default.edj exhibits the exact same failure: Theme compilation is innocent; either libeet/libedje is misreading valid .edj data at runtime on big-endian, or the fault lies strictly in the software_x11 output pipeline (isolated by Check 2). [1] (https://www.reddit.com/r/programming/comments/d0dnv8/c_struct_serialization_using_preprocessor_macros/), [2] (https://www.enlightenment.org/news/efl-1.23.2)
If you run Check 2 (test_ee.c with and without ecore_evas_alpha_set), share:
• Whether the red rectangle appears in either mode
• Your Meson configure flags from the reduced EFL build
I can point you directly to the exact file in src/modules/evas/engines/software_x11/ or src/lib/edje/ to patch.
