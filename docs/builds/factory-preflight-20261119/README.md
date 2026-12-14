# Factory preparation checkpoint — 2026-11-19

Normal source builds now request both architecture-specific and independent
outputs. Their receipts compare actual binaries with the DSC Package-List for
the host architecture; missing development or data binaries make the source
incomplete. Explicit binary NMUs remain architecture-specific and need matching
independent outputs separately. Bootstrap/profile omissions are not a complete
source set. Distribution admission rejects receipts lacking verified complete
binary-set evidence; existing artifacts are preserved for dependency use.

Dependency audits now include package-override dependencies and retain
Build-Depends-Indep for full builds. `build-requests.json` records the patched
source metadata hash, version, profiles, host architecture and binary mode.
The new `probe-reviewed-build-requests.py` consumes that document rather than
asking APT to reselect an upstream source by name.

A representative GStreamer 1.26.2-2+spe2 audit passed with native introspection
and the repaired Rust support in its package pool. Its reviewed APT simulation
also passed and selected native Rust 1.85.1+dfsg1-1+deb13u1 with
`tabor-rust-spe-cross 1.85.1+spe2`. This verifies one request, not the entire
application closure. The next source revision explicitly requires that Rust
support version and runs compile/link checks for unwind, abort and test modes
inside its actual sbuild environment before the main build.

The repaired Rust package contains libtest and a panic_abort runtime built with
abort semantics. The package passed the full SPE Rust unwind/threads/atomics
qualification on the physical A1222. Separate abort-mode smoke and a one-case
test harness also passed on the board and under e500v2 QEMU. Inspection verified
132 archive object members as ELF32 big-endian PowerPC. Packaging and repair
recipes are retained under the toolchain's `packaging/rust-spe-cross/`.
The package build receipt SHA-256 is
`66503df8c28f0ed94578eb24239ceeaabfa995c8dc6225f956424be493aa5668`.
This cross-support package is a build-host input, not a native target compiler.

The producer wave `demo-preflight-complete-20261119-001` supersedes the earlier
waiting pass, retains the newly pinned source producers and includes Chromium
native-tool and Avahi native-Python fixes. It has started source preparation;
no new app build or install success is claimed by this checkpoint.

Post-build accounting recovery verified the retained GStreamer 1.26.2-2+spe3
outputs without recompilation: all six declared binaries are present (including
development and introspection outputs), and inspection passed 18 ELF files as
ELF32 big-endian PowerPC. The original failed receipt is preserved alongside
the corrected receipt and recovery provenance. This is server package
qualification, not A1222 installation. The recovery recipe is retained in
`scripts/recover-sbuild-accounting.py` and accepts only this specific accounting
failure after successful sbuild, with package hash verification and payload
inspection before promoting the receipt. Avahi recovery keeps profile omissions
explicit; it is not a complete distribution source set.


The follow-on `demo-preflight-complete-20261119-003` stopped before compilation
because strict source reuse rejected EFL receipts that had lost quilt metadata.
The maintained controller now records a rejected reuse candidate and prepares
that source again. Workers preserve quilt provenance when a Debian metadata
patch follows the quilt series. No source verification was weakened.

Submission `demo-preflight-complete-20261119-004` uses the same maintained plan,
expanded from 63 to 101 sources with 38 detected producers already pinned in the
inventory. All their cached source files were present; workers still verify
archive hashes. It includes a binutils packaging correction adding powerpcspe
to the generated native package set and source control metadata. The patch
applies to the pinned Debian packaging; compilation qualification is pending.
The plan and patch are retained in `exports/demo-app-factory-20261119/`.
E-UAE with GUI and Amiga-style interactive aliases are recorded as requested
ports in the workstation targets; neither is yet a submitted source build.

R730 throughput review: the build host reported 40 logical CPUs and approximately
120 GiB available memory, with load around 2. The maintained follow-on plan now
permits eight dependency-ready source workers with four jobs each, using the
existing per-worker CPU and memory bounds (up to 32 CPU jobs and 64 GiB across
eight normal workers). This is build-host scheduling, not target runtime tuning.
The active immutable pass retains its existing bounds; the new pass waits for
it to finish. Dependency setup and source/architecture failures can still leave
slots unoccupied. Concurrency changes do not resolve those blockers.

The selected plan now contains 113 sources: twelve additional cached app/utility
sources (nano, xterm, terminology, sudo, pciutils, x11-apps, x11-utils,
x11-xserver-utils, mpv, dosfstools, ntfs-3g and parted) join the 101-source wave.
All source cache paths were present; the standard worker verifies their hashes.
Submission 006 replaces only the waiting 005 submission and preserves active
004. It keeps eight workers/four jobs and artifact reuse; queued source names
are not claims that these packages need rebuilding or are dependency-ready.

A separate bounded intake service is resolving and caching the 108 remaining
detected producer candidates through the existing frozen-source planner/cache
scripts. All 108 names occur in the retained frozen source indexes. The explicit
source-to-consumer reasons are retained in `pending-producer-intake.json` in the
factory export directory. Intake must finish with verified archive locks before
these producers can enter the build inventory; they are not yet submitted builds.

All 108 additional producer archives completed hash-verified intake. Their exact
source versions, file URLs and hashes are now retained in
`profiles/detected-producer-sources-20261119.lock.json` in both repositories.
The build inventory and maintained plan now include them: 221 selected sources,
eight workers with four jobs each. Submission 007 replaces only the waiting 006
pass; active 004 remains untouched. Debian readiness still gates dispatch, and
normal complete source outputs remain required. The active 004 worker reports
binutils compilation/package generation successful; package-set and consumer
admission evidence remain distinct from this checkpoint statement.


Overnight follow-on `overnight-mass-20261119-001` selects 628 pinned cached
sources, including a separate native independent-data stage for 38 sources.
The maintained controller passes `--indep-only` to the audit and selects the
existing native indep worker mode for that stage; target builds retain normal
arch-any plus arch-all output. Compiler/libc/alternative compiler qualification
holds and existing scope holds remain explicit in `overnight.json`.
The pass permits ten workers with four jobs each and normal 8 GiB worker caps,
up to 40 CPU jobs and 80 GiB worker memory, after active pass 008 finishes.

The previous eight-worker launch was blocked by a dispatcher maximum of four.
The dispatcher and submission preflight now agree on the supported 1..12 range;
three regression tests exercise eight simultaneous workers, refill stopping and
invalid limits. Active pass 008 reached eight worker processes after the repair.

Disk review found approximately 689 GiB free on the build filesystem. Two exited
Forge smoke containers were removed after retaining inspect metadata and logs;
their bind-mounted outputs, images, volumes and all build/source caches remain.
Active sbuild temporary roots were preserved.


Chromium's LLVM chain exposed Z3 Java build-tool architecture qualifiers.
The Z3 patch requests Javahelper/JDK as native tools without removing Java/JNI
or Python bindings. The prepared 4.13.3-1+spe1 DSC passed the complete Debian
dependency audit, and a separate one-worker/four-job qualification build runs
alongside the mass batch. The overnight plan excludes duplicate Z3 scheduling.

OpenJDK 21.0.13+9-1~deb13u2 sources were acquired and hash-verified. The explicit
powerpcspe port candidate adds its ordinary package architecture/CPU mapping,
uses the packaging's existing non-HotSpot Zero selection and requests a native
cross-bootstrap JDK. The default-Java candidate maps powerpcspe to Java 21/ppc;
a make evaluation confirms those values. These patches apply to pinned Debian
sources; OpenJDK compilation and physical runtime acceptance remain unproven.
The waiting overnight pass is replaced by 002 with these candidates, retaining
ten workers/four jobs and the active mass pass. No target Java availability or
Chromium build success is claimed.


The overnight dispatcher now reopens dependency-install/coinstallation failures
when a successful producer emits one of their recorded dependency names (or a
matching Debian virtual Provide). It then runs Debian's audit again; the helper
is only a retry trigger, never the dependency solver. Unrelated producers and
unchanged source/compiler/packaging failures do not trigger a retry. Attempts
retain separate specs, logs and output directories, and latest-result summaries
supersede resolved historical failures while retaining their evidence. Eight
retry-policy tests and three dispatch tests pass. The new progression path is
included in overnight submission 004; full runtime qualification is pending.
The active mass pass and bounded Z3 build retain their immutable inputs.
Metadata/cache controllers receive 4 GiB caps for the broad inventory.
