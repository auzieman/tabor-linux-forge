# QEMU references for progressive boot validation

Reviewed 2026-11-14:
[Amiga-news: Installation guide for AmigaOS 4.1 under QEMU 8](https://www.amiga-news.de/en/news/AN-2023-03-00113-EN.html)
(26 March 2023). No existing reference to this article was found in the checked
Forge/toolchain Markdown and JSON notes.

The article demonstrates a complete installation onto a persistent virtual disk,
followed by booting that installed system. It also identifies concrete emulated
device prerequisites: SM501 graphics support, PCI interrupt routing for RTL8139
networking, and matching guest drivers. These are useful reminders to validate
our actual virtual devices and a second boot, rather than treating an emulator
launch or package count as completion.

Its machine is **Pegasos II**, running **AmigaOS 4.1**, with a firmware ROM and
AmigaOS-specific driver/update requirements. Its reported 2D acceleration and
16-bit display workaround describe that configuration. They do not establish
A1222/P1022 SPE compatibility, Polaris acceleration, or a Debian pixel-format fix.
The article explicitly reports no 3D acceleration in that setup.

For our target, the primary reference is
[QEMU's ppce500 platform documentation](https://www.qemu.org/docs/master/system/ppc/ppce500.html):
it documents e500v2 CPU support, generated device trees, UART, PCI/VirtIO,
networking, and direct kernel/initramfs boot. Keep `-M ppce500 -cpu e500v2` for
SPE validation. Do not substitute Pegasos II merely to obtain a graphical window.

Current implementation: noVNC displays QEMU's virtual serial console for the
GCC14 diagnostic Bash guest. This is usable before X exists; it does not imply
a configured Debian base or an X/E desktop. Promote the viewer to the installed
base and later graphical session only after those guests are actually usable.
The base acceptance remains normal package configuration, console/PAM, apt,
network/SSH, persistent storage, shutdown and repeat boot.
