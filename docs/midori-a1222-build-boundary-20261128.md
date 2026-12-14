# Midori on A1222: build boundary — 2026-11-28

The deliverable is a working and responsive Midori browser on the A1222, including JavaScript, graphics, and video. JavaScriptCore and WebKit are stages toward that browser, not replacement deliverables. Preserve existing graphics work and use the Debian 8, X5000 and Debian PPC recipes as references; don't launch broad dependency rebuilds or assume an index omission means an artifact does not exist.

## Existing browser work

R730 `/srv/data3/x5000-mirror/reference/midori/` retains classic Midori 9 source, an in-progress `port/` and `0001-webkit2gtk-4.1-libsoup3.patch` (SHA256 `7cddeeeb9554f70daf0e667e725562e240498aa32c9cb132a661e86c9fea2e7f`). Its current CMake requires host Vala >= 0.30, CMake, intltool/pkg-config, and target sqlite3 >= 3.6.19, gio-2.0 >= 2.46.2, libsoup-3.0 >= 3.0, GTK3 >= 3.12, webkit2gtk-4.1 >= 2.16.6, gcr-ui-3 >= 2.32, libpeas-gtk-1.0, json-glib >= 0.12, and libarchive. It references local WebKit/JSC 4.1 Vala API files. Source actually uses Peas in core code; don't drop it just to satisfy configure. This is a retained in-progress port, not a verified successful build.

## Existing target audit index

The 2026-11-27 WebKit audit `SpePackages` includes target development packages for sqlite3, GLib/GIO, libsoup3, GTK3, JSON-GLib and libarchive; its `NativePackages` includes valac, cmake, pkgconf, intltool and gettext. The same index does not list `libgcr-3-dev`, `libpeas-dev`, `libwebkit2gtk-4.1-dev`, or `libjavascriptcoregtk-4.1-dev`. Index absence is a lead, not proof of no built artifact; look in retained receipts, package provides, alternate version/name and frozen Trixie metadata. Confirm selected `.pc` versions and complete transitive closure in the exact target sysroot plus native tool roles before dispatch.

## Engine stages and acceptance

Retained Debian PPC WebKitGTK 2.52.6 source has 32-bit GCC configuration and an existing big-endian Cairo path; source audit only, no qualified target build. Prepared 2.54 adds big-endian Skia patches. Compare both with Uncle Bob's source and choose the exact WebKit/JavaScriptCore source and version for the browser, preserving security and functional requirements. Do not assert 2.52 or 2.54 is built without a receipt. JSC-only may isolate compiler/bytecode checks, but does not supply Midori's WebKit view and is not browser completion. The current 32-bit C-loop baseline is not final acceptable JavaScript performance; plan SPE interpreter/JIT work and GPU/video enablement as explicit measured milestones.

Before compiling: record requested features, native/target versions, actual `.pc` paths, required modules, package output/completeness and source/patch provenance; use `dpkg`/`apt` and retained artifacts; verify exact scoped arguments and a small preflight. No autoconf and no unscoped `make all`. The browser's real acceptance is a Midori window rendering pages and executing JavaScript, audio/video on the board, and measured responsiveness and graphics path. QEMU checks are preliminary, not proof of hardware GPU acceleration.

## WebKit readiness check

### 2026-11-29: signed Cairo reference and desktop comparison

The current reviewed browser source is Debian WebKitGTK `2.52.6-1+spe1`,
prepared in R730 `work/webkit-cairo-reviewed-prepare-20261129`. The original
DSC signature verifies with Debian maintainer key
`62BC2E81004ACE51CC6058B3000C8462ED02D802`; input hashes are pinned in
`profiles/webkit-cairo-reviewed.lock.json`. The packaging patch
`patches/webkit2gtk/0005-cairo-cloop-gtk3-reference.patch` has SHA256
`751ba9732652a94fafef8e631431f596c010fa3dad8a8e6272992054ed493b62`.
It uses the retained upstream big-endian Cairo path, CLoop with JIT/DFG/FTL
and WebAssembly disabled, GTK3/API 4.1, and video/Web Audio/WebGL build support.
Ordinary codec, speech and gamepad dependencies are retained. GTK4 and docs
under `nodoc` remain explicit debt. No 2.54 Skia patches or recovered Quasar
machine code are applied. Source preparation and a Debian-rules dry run passed;
this is not a successful engine configure or compile.

The fresh dependency audit has no host/target role holds and reports missing
`libjxl-dev`. Its producer's repaired source resolves, but the next batch guard
rejects `doxygen:native` and `graphviz:native`; both frozen native records are
`Multi-Arch: foreign`. A follow-up immutable submission,
`webkit-cairo-hosttools-20261129`, restores their unqualified dependencies;
JPEG XL `+spe3` source preparation succeeded and its dependency-first
JPEG XL/WebKit driver is running under `tabor-webkit-cairo-hosttools`.
No successful codec or engine build is claimed yet.

The user's legacy-desktop reference is now checked directly: the Debian 8
image's saved session is MATE and its installed Marco, MATE, panel, session
manager and Caja binaries are `powerpcspe`. They use GTK2, not GTK3. The old
Xorg configuration selects `radeon` and disables `ColorTiling2D`; that Device
driver cannot be copied unchanged onto Polaris. The old Marco ARGB shadow fix
is already present in the retained current Marco source. The five reviewed
legacy Debian rules do not contain explicit SPE CPU flags; the qualified
toolchain/ABI and actual compiler invocation must supply that evidence.
`profiles/mate-legacy-reference.json` retains rules, patch lists and comparisons.

`scripts/build-mate-plank.py` drives the existing source intake, preparation,
dependency audit and tetris workers; it does not implement another solver or
compiler. `profiles/mate-plank-desktop.json` selects 15 desktop sources and nine
reviewed prerequisite producers, four jobs per source, two concurrent source
workers and no unrestricted producer intake. Native macro/documentation tools
build first. Every applicable binary, development package and architecture-all
output is retained. Incomplete/bootstrapped sets cannot enter the delivery
bundle, and the bundle checks reject hash mismatches and host-architecture
binaries. The user directed use of the legacy Debian recipes and Debian's own
build process; their `autogen.sh` regeneration is limited to the disposable
sbuild roots, not manual Autoconf invocation on the host.

All 24 selected sources prepared successfully. The driver, plans, legacy
comparison and both source caches are also staged at
`/home/tabor/build-plans/mate-plank` on the board, with all 72 archived inputs
SHA256-verified. This does not establish native-build readiness: gcc, g++ and
dpkg-buildpackage are absent and `/srv/build` is mounted read-only. Builds run
on the R730. MATE installation, a non-composited Marco session and Plank
transparency still require hardware acceptance.

As checked 2026-11-28, WebKit 2.54 +spe3 is patched/prepared, not compiled: the last full package audit did not resolve OpenJPEG. No resolved WebKit CMake configuration or browser runtime acceptance exists. A separate isolated audit-only submission `webkit-scope-review-20261128` sets OpenJPEG's existing `pkg.openjpeg2.noapache` profile and corrects the audit request label for `--arch-only`; the transient service `tabor-webkit-openjpeg-scoped-audit-20261128` was started to evaluate that one source without compiler or automatic producer builds. The audit's result and any excluded package debt must be reviewed before starting a build. This is an OpenJPEG input check, not a JavaScriptCore compile or a completed Midori/WebKit build.
