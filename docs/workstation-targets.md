# Workstation delivery targets

The [2026-11-19 app-pass reconciliation](../exports/apps-build-passes-20261119/README.md)
records pinned one-source EFL, Terminology, Geany, GIMP and LibreOffice build
plans and the first missing Debian dependencies from targeted dose audits. The
[physical A1222 EFL check](builds/e-physical-xorg-20261119/README.md) confirms
derf's two byte-order corrections with a process-local diagnostic; an accepted
patched Debian package and installed-system retest remain the E gate.

The [selected targets](../profiles/workstation-targets.json) cover the user's
X11, Enlightenment, Terminology, browser, Zed, Geany, GIMP and office request.
The installed workstation is the deliverable. Compiler and library results are
prerequisites, not substitutes for launching these applications.

First assemble the normally configured Debian console/network/apt/SSH base.
Continue independent ready desktop/library builds while that installation is
validated. Then install X11/E/Terminology, followed by Geany, GIMP and office
applications using apt. Verify each layer in QEMU and retain separate physical
A1222 checks. Software rendering is sufficient for the first workstation.

Frozen authenticated Debian source metadata identifies Geany2.0-2,
GIMP3.0.4-3+deb13u11 and LibreOffice4:25.2.3-2+deb13u8. Source intake for these
three is pinned and cached in the authoritative toolchain project; it does not establish
build or runtime acceptance. LibreOffice's Architecture includes powerpcspe.
Its existing Debian architecture/profile handling must be reviewed rather than
adding a new target Java port by default. Keep the normal packages and notices.

The browser and Zed remain explicit requested ports. Firefox ESR's frozen
Build-Depends include Rust/Cargo and LLVM, requiring a target-support review.
Midori was absent from the inspected frozen source indexes. Debian's source
named zed is an OCaml library and must not be confused with the requested editor.
Do not promise those builds or silently substitute an unrelated package.

Track shared blockers at their owner. The current OpenSSL failure is an actual
GCC14 SPE register-clearing ICE, reproduced in two lines of C; the candidate
compiler correction retains Debian hardening. The libssh coinstallation conflict
has a genuine e2fsprogs binary rebuild in progress. These are separate from
missing application dependency producers and must not trigger application rewrites.
