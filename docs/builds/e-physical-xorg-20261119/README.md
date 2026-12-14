# EFL WM_STATE validation on the installed A1222 — 2026-11-19

Derf's reviewed source candidate is toolchain commit
`ed7addb2340dde59486c3b4c19158b43f92ff8c9`, with EFL quilt series
SHA-256 `ef82c8f1bf2794bde1622ee812a996e08b43f5b625155ed80831e492268dbc72`.

The installed A1222 reproduces the empty Elementary window under its physical
Xorg `:0` session. With Enlightenment 0.27.1 running, `elementary_test` from
installed EFL 1.28.1-1+spe6 showed its E frame but no client content:
[baseline.png](baseline.png). The X server screenshot showed wallpaper through
the client area.

The same installed `elementary_test` rendered its labels, list and buttons when
started with `LD_PRELOAD` of [ecore-wm-state-override.c](ecore-wm-state-override.c):
[wm-state-corrected.png](wm-state-corrected.png). The override changes only
`ecore_x_icccm_state_get` for that process. It reads Xlib's format-32
`WM_STATE` as `((long *)data)[0]`, the same correction as derf's EFL patch 0001.
The source is included to distinguish this runtime diagnostic from a rebuilt
Debian library. It was compiled with the GCC 14.2.0 SPE5 cross compiler and
the e500v2/SPE ABI flags. The compiled override's SHA-256 was
`be13501f814d11d2469d3b7f59e496d3d2990695ea9148ac431beb92935eb9dc`.

The installed `libecore_x.so.1.28.1` remained
`998aa110eed9f75643e6fd375808073071fc707c932f1d481b27792708883160`
before and after the test. The complete Xorg PPM captures remained on the board
under `/tmp/e-runtime-verify-20261119/` with SHA-256
`5a56c19620dd08d162dd3e7d7dcade69120a7fe9f51051917fde1c5a1cef0a05`
(baseline) and `9e668ef55b13f061eeb2862eff1175dca19525f384c1c19c8c1bb7464da4ca59`
(corrected). The two PNGs here are corresponding 550×550 crops.

The test started E on the pre-existing Xorg/xterm session, launched
`elementary_test` once without and once with the process-local override, and
captured both states through XGetImage. It then exited E and the test client.
The pre-existing Xorg/xterm session was still running. No installed package was
changed.

This is physical-hardware behavioral validation of the WM_STATE fix, not an
accepted Debian package or a full E desktop retest. Next, build the pinned EFL
patch series as a normal Debian package, install its reviewed runtime through
APT, and repeat Elementary, Terminology and E's own dialogs on the board. The
second patch in the series corrects the analogous `XdndAware` version read; an
actual drag-and-drop operation still needs validation.

## Bounded follow-up: both corrections on physical Xorg

The process-local test bundle was copied over SSH to the A1222 at
`/opt/tabor-e-derf-validation-20261119/`. It contains
[the two-function override](ecore-x-format32-override.c),
[the XDND readback probe](dnd-probe.c), [the X server pixel probe](x8-shot.c),
[the noninteractive board run script](run-on-board.sh), and
[the GCC14 diagnostic build script](build-diagnostics.sh). The latter takes the
qualified compiler and an X11 development stage as arguments; it reproduced
the deployed binary hashes exactly. The board script checks the installed
`libecore_x` hash before running, refuses to disturb an existing E process,
captures results in a timestamped `/tmp/e-derf-validation-*` directory, and
exits its own E and client processes afterward.

The 2026-11-19 run produced `/tmp/e-derf-validation-20261119T163001Z/`.
With the unmodified installed EFL library, the XDND probe read raw format-32
value 5 but `ecore_x_dnd_version_get` returned 0 (exit 1). With the override,
it returned 5 (exit 0). The override binary SHA-256 was
`3c8408590aece56989805bca8032815420f24c1f3425ba966fce5403431f3285`.
The original installed library hash remained unchanged.

The same run started E, `elementary_test`, and E's file manager with the
correction; [the physical display capture](derf-both-corrections.png) shows
both client interiors painted. The complete 1920×1080 XGetImage capture has
SHA-256 `28e93b1b530950cf43993d1fba34bb985bbe007f6e5feff876b032f7795222fd`.
The E log contained only its version check, and the Elementary log was empty;
the selected error log had zero lines. After cleanup, only the original
Xorg/xterm session remained.

Remaining gates are an actual Debian EFL package build with derf's two patches,
installation of its reviewed runtime on the A1222, and a retest without
`LD_PRELOAD`. Terminology is not installed on this image, so its physical Xorg
test is still pending. The XDND version readback passes, but a drag-and-drop
interaction has not yet been tested. The override is only a diagnostic: its
XDND implementation does not retain EFL's drag-state version cache.
