# Target performance policy

Tabor ports Debian software to the board's resource and instruction-set limits.
Build-server capacity is not a target runtime assumption. The machine-readable
policy is [target-performance.json](../profiles/target-performance.json).

The physical A1222 reported two e500v2 CPUs at approximately 1.2 GHz, 8192 MB
installed memory and an approximately 8 GiB swap partition on 2026-11-19.
Available memory changes with workloads; do not treat installed memory as a
per-application budget. The 32-bit address space also constrains individual
processes independently of total RAM. Swap capacity does not establish latency.

For the A1222 desktop, target X11 and prioritize USB peripherals. The expected
dual-boot setup has limited AmigaOS support for add-in cards. Bluetooth and
Wayland are low priorities for desktop validation on this board.

The desktop should cover everyday work on one machine: Wi-Fi with USB adapters
as the peripheral baseline, plain-text and code editing, desktop publishing,
reasonably current web browsing, music playback, emulation, and games that run
poorly under AmigaOS. Mousepad and Geany are near-term editor targets. Zed is
also of interest. Validate each workload on the physical A1222 as packages
become available, including playback with real media and responsiveness in
representative browser, publishing, emulator, and game sessions.

Use the physical A1222 for selected native builds and runtime checks that
benefit from real SPE hardware. Keep the source, output, and log directories
on the PNY ext4 volume mounted at `/srv/build`. Copy completed package sets,
build logs, and their checksums back to the R730 for retention and indexing.
Check free space before dispatching a native build. The R730 remains the
cross-build worker for the active GTK3 chain while native GCC is unavailable
on the board.

For a package stopped by cross-build assumptions, use the physical A1222
as the preferred retry environment and a full-system SPE QEMU guest as the
fallback. Establish native compiler, build tools, and Debian build
dependencies there before dispatch. Keep ordinary compilation defects
attached to their source and retain completed artifacts on the R730.

## Package and runtime review

For apps and shared libraries, check instruction-set detection, endian handling,
alignment, atomics, SIMD dispatch and compiler assumptions. Preserve the qualified
SPE ABI. A portable scalar fallback must be correct where no qualified optimized
path exists; x86/AltiVec paths are not substitutes for SPE. Retain normal Debian
features and security hardening. Compiler, runtime, kernel and driver fixes stay
in the authoritative toolchain repository; Forge retains package patches and
runtime settings with their source pins and rationale.

Bound CPU-heavy runtime worker pools by the target's available CPUs and memory.
Review nested thread pools, spin loops, polling, busy waits and repeated copies
when profiling identifies them. Preserve UI and audio responsiveness under load.
Do not globally force every application to two threads: I/O workloads differ,
and each application needs its own supported settings and measurements.

Prioritize the requested desktop workloads: editor startup and typing latency;
browser startup, JavaScript and page scrolling with bounded tab workloads;
GStreamer audio playback without underruns; and compositor frame pacing.
Validated GPU rendering can reduce CPU rendering work, but must pass correctness
and stability checks. Preserve the software fallback until then. Review background
services and caches against actual use without silently disabling features.

## Qualification of a performance change

Physical sample on 2026-11-23 with the 1920x1080 60 Hz desktop showed
Enlightenment using 158% of one CPU over five seconds, Xorg 14%, Terminology
12.4%, and Galculator 0%. The contemporaneous vmstat sample showed 1–9%
idle CPU, zero I/O wait, and no swapping. About 7.4 GiB RAM was available.
Xorg explicitly selected `AccelMethod none`, `ShadowFB true`, and disabled
glamor. This identifies desktop rendering/activity as the first tuning
candidate. Compare a settled desktop with terminal output paused, then
measure compositor effects, frame pacing, and rendering choices individually.
Keep these samples distinct from idle measurements and GPU qualification.

Keep the current working package as a baseline. Record exact source, patch,
compiler, flags, package hashes, kernel and rendering mode. Compare the same
workload on the physical target: elapsed time, CPU use, peak memory, swap activity
and relevant latency or dropped frames. Include idle behavior when changing
polling or services. Report regressions as well as wins; QEMU and R730 timings
cannot establish board performance. Small correctness probes may precede builds.

Use qualified toolchain defaults and Debian package defaults until a change has
evidence. No global -O3, fast-math, LTO, architecture substitution or -march=native.
Consider per-package tuning, link-time optimization or specialized routines only
when supported by the toolchain and justified by measured benefit. Keep fixes
reproducible, scoped and reversible, and rebuild consumers when ABI requires it.

Across A-EON boards, share applicable resource-efficiency and portability fixes.
Maintain separate CPU/ISA/ABI profiles and hardware acceptance; common vendor
origin does not imply binary compatibility or identical acceleration support.

This policy is guidance for subsequent package qualification. It does not claim
that runtime tuning is already applied or that accelerated compositing works.
