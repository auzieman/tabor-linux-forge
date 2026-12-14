# Debian desktop reference, 2026-11-16

Captured using the R730 Trixie APT indexes without changing the server's installed
packages. `server-enlightenment.log` selects 262 additions; `complete-desktop.log`
resolves 603 packages with an empty dpkg status, Recommends enabled, and explicit
Xorg/LightDM/audio seeds. Versions describe the reference, not automatic approval
to replace frozen SPE source versions. No amd64 payload is installed on SPE.

`a1222-comparison.json` records 233 matching installed names, 370 missing binaries,
and 185 source names absent from the selected build registry. Presence does not
prove matching build features or runtime behavior. All missing entries remain
requirements; architecture-specific entries require explicit mappings.

Eleven packages were installed through APT in this session. `apt-get check` and
`dpkg --audit` passed. Spot checks found setuid bits retained for su/passwd/mount,
1777 tmp/var-tmp/dev-shm, 0700 root runtime, and video/render device ownership.
This is not a complete file metadata audit. ALSA reports no sound cards; only
its timer device exists. Kernel audio support remains a separate open blocker.

Initial 22-source run vm132-gap-20261116-001 failed before compilation because
concurrency 8 exceeded the existing controller limit of 4. Corrected run
vm132-gap-20261116-002 uses four workers; consult its receipt for current results.
The remaining reference sources are backlog, not claimed as submitted or built.

## Full fall-through submission

User authorized all missing desktop sources plus their Debian build requirements.
`submit-fallthrough.py` is the recorded orchestration for
`desktop-full-20261116-001`. It selects 256 source producers for the 370 missing
reference binaries, acquires hash-pinned sources, runs the existing Debian
source dependency audit/intake, and adds discovered prerequisite producers.
It builds pure architecture-independent packages with the existing native `-A`
runner before the cross batch. Four workers are used under existing job bounds.
The current vm132-gap-20261116-002 run is allowed to finish first.

Remote service: tabor-desktop-full-intake. Its preparation receipt is under
work/desktop-full-20261116-001-prep; cross and independent receipts are under
work/desktop-full-20261116-001 and work/desktop-full-indep-20261116-001.
Acquisition failures and missing sources stay in the preparation receipt;
normal build failures and Debian dependency blockers stay in the build receipts.
Submission does not mean successful builds, installed packages, or a fixed desktop.

## Incremental target installation

User requests installation after each completed wave, prioritizing base packages.
The seven successful cross-build receipts and each transferred binary hash were
verified before transfer. APT installed x11-session-utils, xdg-user-dirs,
desktop-file-utils and shared-mime-info, plus retained GCC14 libglib2.0-0t64 and
archive libxml2. Maintainer scripts and triggers completed; dpkg audit and
APT dependency checks passed. Target logs: /root/desktop-wave-001-install.log.

A second wave installs alsa-topology-conf, alsa-ucm-conf, fonts-droid-fallback,
fonts-quicksand, hicolor-icon-theme and iso-codes from verified independent
build receipts. Target log: /root/desktop-data-wave-001-install.log.
Pending installation blockers: gtk-update-icon-cache for Adwaita, groff-base
for man-db/x11-apps, cpp for x11-xserver-utils, xfonts-encodings for xfonts-utils
and URW fonts. Unavailable Recommends remain required backlog (including
libglib2.0-data and fonts-noto-mono); no dependency checks were bypassed.

## Blocker check and cache repair

The independent wave produced 24 successful sources; xfonts-100dpi and
xfonts-75dpi failed during dependency installation. Their declared font build
requirements did not include asciidoc, but the installed sbuild dummy did.
The shared archive pool contained sbuild-build-depends-*_0.invalid.0 packages,
whose filenames collide across jobs. Canonical apt_archive_cache.py now excludes
all sbuild-build-depends-* from exchange in either direction. A regression check
verified ordinary archives still transfer while generated dummy packages do not.
Old cache evidence and running snapshots were preserved. A fresh two-font retry
snapshot is submitted as tabor-font-cache-retry and waits for desktop-full to end.

At inspection the cross queue had four running and 76 ready sources, plus 128
Debian dependency-blocked sources. The largest common blocker was the genuine
binutils-powerpc-linux-gnuspe dependency of gobject-introspection (27 sources).
Other shared prerequisites include libogg-dev, libavahi-client-dev, GTK3,
libGLU/freeglut, libsndfile and FFTW (the latter blocks alsa-utils).
The compiler package identity blocker remains unresolved; no dummy dependency
substitute or removal of introspection requirements is accepted as a fix.

## Completed-wave installation and X restart

Installed 13 additional packages through APT: fonts-urw-base35,
linux-sysctl-defaults, lsb-base, pci.ids, poppler-data, sgml-base, usb.ids,
xfonts-base, xfonts-encodings, xfonts-scalable, xfonts-utils, xml-core,
xorg-docs-core. Hashes were checked against successful source receipts.
APT check and dpkg audit passed; normal triggers completed. The other staged
packages still require GTK icon-cache/RSVG, Perl iconv, groff-base or cpp.

Restarted tabor-e-test (Xorg and E) as requested. Ran elementary_test using
software_x11 and E's actual D-Bus session address. Visual inspection still
showed desktop imagery inside the Elementary client; xterm rendered normally.
This wave did not fix rendering. Stopped the transient diagnostic client and
left the restarted desktop running. Target log:
/root/desktop-completed-wave-install.log.
