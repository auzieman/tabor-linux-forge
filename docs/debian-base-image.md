# Installed base for the Debian netinstall media

The [Debian port factory](debian-port-factory.md) describes the shared build and
resume workflow. This image retains normal Debian paths and package lifecycle.

Build a Trixie powerpcspe filesystem that subsequent X11, Enlightenment and
utility packages can install into through apt. This is the installed-system
foundation of the [full netinstall deliverable](debian-netinstall.md).
The [base profile](../profiles/debian-base-image.json) selects the package seeds;
Debian apt resolves their runtime Depends and Pre-Depends. Do not turn the full
workstation build-dependency inventory into the base installation manifest.

The selected seeds' names were checked against the retained frozen Debian
binary metadata. That establishes valid names and source producers, not that
SPE builds or installation are ready. Let the signed target archive choose
its reviewed versions; never install amd64/ppc64el libraries into this root.

## Build and assembly sequence

1. Qualify and package the GCC14 SPE SDK and target runtimes. Register them in
   clean Debian build roots. Reject GCC8/unknown compiler identity as final output.
2. Prioritize the sources producing Essential/minbase and the profile's selected
   binaries. Derive additional producers from Debian metadata when actually
   missing. Preserve accepted source/cache work and supported bootstrap profiles.
3. Publish verified target packages into the signed archive's main component.
   Keep build-root-only bootstrap providers out of the final installation pool.
4. Use mmdebstrap's normal minbase variant for powerpcspe, including the profile's
   seeds. Execute target configuration through a qualified e500v2 QEMU environment
   on the build server. Keep maintainer scripts and triggers enabled. Do not use
   fake dpkg state, --force-depends, unsigned repositories or raw .so copying.
5. First assemble a fresh directory/file image on the server. Validate package
   state and boot under QEMU before writing a new physical boot candidate.
   Retain the known-working board kernel/DTB/boot-script rollback separately.
6. Verify the acceptance checks listed in the profile. Generate fresh per-install
   SSH host keys; never embed the builder's keys or private account configuration.

Networking starts with ifupdown/iproute2/dhcpcd-base; systemd supplies init and
udev supplies device setup. Keep interface configuration independent of fixed
lab addresses. Console access must remain usable if networking fails.

The base includes PAM, account/password utilities, debconf, Perl needed by
package setup, filesystem/mount utilities and normal initramfs generation.
Keep Debian's PAM service configuration and package-owned scripts. Verify an
actual console login and account-management operation in each installed instance;
the existence of PAM libraries alone is not sufficient. Record clean package
configuration, triggers, conffile handling and an upgrade/install transaction.
Port changes belong in reviewed architecture/toolchain/board source packages,
while apt/dpkg and Debian package scripts retain their normal responsibilities.

## Current prerequisite and boundary

GCC14 SDK/runtime packaging and clean build-root qualification have passed their
recorded checks. The SDK SPE5 register-clearing correction passes the complete
OpenSSL Debian build with hardening retained. Reviewed successful SPE3/SPE4
artifacts are reused where source/profile/patch/inspection checks still match.
The 217-source workstation factory has restarted. Full systemd and the patched
glibc standard-build configuration still require their recorded package closure
work. The base filesystem has not been assembled or boot-accepted.

The explicit console/network seeds ifupdown, iproute2, dhcpcd-base, less and nano
have frozen source pins and verified server caches in the authoritative toolchain
workspace. The [workstation selection](workstation-targets.md) includes the
X/E/Terminology stack, Geany, GIMP and office tools, with browser/Zed reviews
retained. Source selection does not establish installed runtime acceptance.

Once the base passes, install software X11 and Enlightenment as another package
layer. Retain 3D work for later community patch integration. Debian Installer is
part of the netinstall deliverable. AmigaOS partition resizing remains separate
future work; base assembly itself does not perform partition writes.

## Progressive QEMU and PNY installations

Start base assembly as soon as its runtime closure resolves; do not wait for the
whole workstation queue. This persistent system grows through apt; its base
acceptance is one milestone within the complete Debian Installer media work.

Use the same signed archive and base package manifest for both installations.
QEMU needs an e500v2-compatible machine/kernel and the qualified SPE execution
path; the PNY needs the retained A1222 kernel, DTB and boot script. Do not copy
QEMU boot parameters onto the board. Retain the existing PNY FAT/ext4 layout and
known-working physical boot files until a new candidate passes its checks.

Inside the configured QEMU guest, run
`sh check-installed-base.sh` from [the guest check](../scripts/check-installed-base.sh)
as root and save its output off the guest. Also verify console login, an external
SSH login, a signed `apt-get update` and installation/configuration of an
additional available package. Reboot and repeat the checks. These checks execute
in the installed system; package extraction or host-side inspection is insufficient.

Populate the PNY from the accepted package manifest, keeping its own filesystem
UUIDs and board boot configuration. Generate independent machine IDs and SSH
host keys for each installed instance. After physical boot, repeat the guest
check and remote login/package-install/reboot checks. Record QEMU and physical
results separately. Keep credentials outside images and version control.

Once both bases work, install the desktop-session layer from
[the workstation profile](../profiles/workstation-targets.json) progressively:
X/input/fonts, then Enlightenment and Terminology, then utilities and apps.
Keep persistent roots and apt caches; do not regenerate either installation for
each new package. Software rendering remains an accepted desktop path.
