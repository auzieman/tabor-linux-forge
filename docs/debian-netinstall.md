# Debian netinstall media with remote access

The deliverable is complete netinstall media for the Trixie powerpcspe port,
including Debian Installer, rescue facilities and the normally installed base.
The [netinstall profile](../profiles/debian-netinstall.json) records the scope.
The [base profile](../profiles/debian-base-image.json) remains the installed-system
milestone; passing it does not alone qualify an installer image.

Use Debian's installer/package workflows for hardware detection, localization,
networking, archive setup, interactive disk setup, base installation, accounts,
package selection, kernel/boot setup, diagnostics and rescue. Review the actual
installer source/build configuration and udeb closure for this port. Existing
target .deb counts do not establish that installer components have been built.

Debian documents these components in its
[Trixie installation guide](https://www.debian.org/releases/trixie/amd64/ch06s03.en.html)
and remote/preseed configuration in the
[preconfiguration reference](https://www.debian.org/releases/trixie/amd64/apbs04.en.html).
Those pages describe the workflow; their amd64 bootloader examples require
replacement with reviewed A1222/U-Boot integration. Establish actual powerpcspe
component availability from the selected source metadata and built artifacts.

Keep the established remoting behavior: automatic network/SSH startup, privately
injected operator public keys, reviewed key-only administrative access for lab
images, console connection details and useful diagnostics. Use Debian Installer
network-console for installer remoting and packaged OpenSSH/PAM for the installed
system. The earlier skinny rescue SSH build is historical boot evidence; the
installed system uses normal packaged authentication/session support. Each
instance gets independent host keys and machine identity. Public artifacts carry
configuration templates, with authentication supplied outside version control.
Existing remote desktop capability follows the software X/E package layer.

First close and configure the base packages, then qualify the installer udebs and
platform boot path. In QEMU, boot the installer, install onto a separate disposable
disk, boot that disk and verify login, SSH, signed apt installation and reboot
persistence. Repeat on explicitly selected A1222 test media with independent
physical evidence. Standard partitioning is in scope; AmigaOS resizing remains
separate future filesystem work. Retain current working media and rollback.

Current status: scope recorded; installed base closure, installer source/build
qualification and end-to-end installation acceptance remain open.

## Build target authority

Netinst is an installer/media build target, not one target metapackage. Use the
frozen debian-installer source's build/pkg-lists together with its architecture
and image configuration for installer udebs, and debian-cd for media composition.
The installed root is a separate closure from debootstrap suite rules and
Essential/Required metadata; tasksel's standard task is additional userland,
not a replacement installer specification. Freeze these actual input lists and
map them to archive availability and source producers before widening builds.
Current hand-selected base seeds are useful runtime checks, not a complete
Debian Installer package manifest or evidence of netinst readiness.

References: https://wiki.debian.org/DebianInstaller/Build and
https://www.debian.org/CD/netinst/ . Actual build inputs must be pinned to the
frozen source versions; current documentation URLs are explanatory references.
