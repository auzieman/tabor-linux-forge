# Installed-base manifest reconciliation

The explicit base manifest has 28 seeds. Frozen native Debian APT resolves those plus Essential/Required metadata to 139 package roles:116 appear in the signed SPE archive,23 need review. This is an amd64 reference inventory with unmodified authenticated metadata; package presence does not prove SPE dependency coinstallation. The complete installer udeb/configuration gate remains separate.

| Package | Producer | Finding |
|---|---|---|
| cpio | cpio | missing |
| dracut-install | dracut | missing |
| gcc-14-base | gcc-14 | Review native-reference-only role against custom SPE runtime dependencies; no automatic GCC source rebuild |
| hostname | hostname | missing |
| initramfs-tools-bin | initramfs-tools | missing |
| klibc-utils | klibc | missing |
| libapparmor1 | apparmor | Only bootstrap outputs retained; final rebuild needed |
| libklibc | klibc | missing |
| libproc2-0 | procps | missing |
| libseccomp2 | libseccomp | Qualified GCC14 output omitted; reuse receipt |
| libsemanage-common | libsemanage | Import/reuse authenticated Architecture:all package |
| libsystemd-shared | systemd | Stage1 side repository only; full rebuild still required |
| libsystemd0 | systemd | Stage1 side repository only; full rebuild still required |
| libtext-charwidth-perl | libtext-charwidth-perl | missing |
| libudev1 | systemd | Stage1 side repository only; full rebuild still required |
| ncurses-base | ncurses | Import/reuse authenticated Architecture:all package |
| procps | procps | missing |
| sqv | rust-sequoia-sqv | missing |
| systemd | systemd | Stage1 side repository only; full rebuild still required |
| systemd-sysv | systemd | Stage1 side repository only; full rebuild still required |
| sysvinit-utils | sysvinit | missing |
| tzdata | tzdata | Import/reuse authenticated Architecture:all package |
| udev | systemd | Stage1 side repository only; full rebuild still required |

Recovery work: authenticated all-package caching for libsemanage-common,ncurses-base,tzdata; retained libseccomp receipt added to next archive manifest. Source intake selects the actual missing producers and the frozen debian-installer/debian-cd sources for their authoritative lists. Source intake alone is not a successful build.

Runtime proof already passed: corrected GCC14 libc configures essentials and loads Perl FileHandle/Debconf. The last full base attempt then failed actual APT dependency resolution. Keep that install log as the target dependency check; do not equate this reference role count with a ready netinst image.

## User-supplied standard inventory

All121 exact entries are retained in profiles/debian-standard-base.json.
Direct comparison:57 published,9 retained for review,51 absent from the archive
and retained receipts,4 explicit architecture/platform mappings. These are
direct inventory counts, not a complete recursive target dependency solve.
The standard Architecture:all import job is running. The first bounded
source batch selects cpio,hostname,libtext-charwidth-perl,procps through
normal Debian readiness/build mechanisms with SDK6.

The consolidated standard import recovered34 authenticated Architecture:all
packages with no download failures. Signed archive publication is in progress,
including the retained GCC14 libseccomp output and libsemanage-common. The first
compiled batch passed updated SDK6 adapter-source consistency preflight and is
being processed by the normal controller. These actions do not yet establish
that all51 initially missing direct entries are published.

## Unattended target-list run

User explicitly requested the complete base, X11 and Enlightenment lists be
queued and attempted while away, retaining fallout for later review. New
compilation uses GCC14 SPE6/root009 and matching cross-build adapter13.
Four package workers remain the maximum; frozen hash-verified sources are
reused and original copyright files retained. The desktop source preparation
job follows the base controller, then X11 and the Enlightenment stage in order.
Normal full Debian recipes are selected; historical minimal-demo Eeze feature
disabling and GCC8 runtime payloads are not silently propagated. Their patches
remain available for a demonstrated corresponding source failure.
