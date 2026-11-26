# Declared build requirements reconciliation — 2026-11-14

The selected base, X11 and Enlightenment lists remain the outer goal. Missing
producer scheduling was incomplete even though source metadata and solver
reports were retained.

`scripts/catalog-build-requirements.py` records every active Build-Depends and
Build-Depends-Arch alternative for a selected source queue. Dpkg::Deps reduces
architecture restrictions and build profiles. The catalog maps native binary
metadata to source producers and compares native/target package inventories.
Inventory presence does not establish version constraints or coinstallation;
Debian dose and sbuild/APT remain the readiness authorities. Native generator,
compiler, bootstrap and alternative-provider cases still require their normal
Debian metadata and review. This catalog is an audit, not a replacement solver.

The first remote catalog processed 66 selected sources and 1,225 dependency
groups. Fifteen omitted base/bootstrap prerequisite producers were placed ahead
of the existing targets in a follow-up request: systemtap, subunit, mpich,
libmaxminddb, protobuf-c, liburcu, libuv1, apparmor, parted, ell, libical3,
libconfuse, duktape, libtpms and uthash. Compiler/Rust candidates are retained
for separate foundation review rather than automatically changing the toolchain.

The follow-up prepares sources while the current queue runs, then waits for its
controller to finish before dispatch. Actual package readiness and up to four
bounded workers remain governed by the existing Debian build pipeline. No new
package build, full transitive closure, installed root or boot acceptance is
claimed by creating this request. Reconcile the new producers' own declared
requirements and actual results before reporting the remaining dependency gap.

## Open build issues — 2026-11-22

| Issue | Verified result | Remaining work |
|---|---|---|
| Xfce build tools pull target Python into a native documentation build | `libxfce4util` uses `xfce4-dev-tools:native`. The patched source passed the dependency solver and built all five packages. Receipt `xfce4util-native-tools-20261122-001`. | Carry the dependency fix into the maintained build inputs and audit Xfconf with the full libxfce4util package set. |
| JBIG version mismatch in libavif's multiarch build root | Native JBIG was `2.1-6.1+b2` and SPE was `2.1-6.1`. The matching SPE rebuild produced five packages, then libavif built all five of its packages. Receipts `jbigkit-multiarch-20261122-001` and `libavif-for-sane-20261122-003`. | Add the verified libavif set to the libgd audit. |
| Hspell outputs missing from Enchant's submitted package pool | Adding the existing Hspell receipt let Enchant build all six packages. Receipt `enchant-for-desktop-20261122-002`. | Include the full Enchant set in the next desktop audit. |
| Read-only GCC14 SDK mount lost on reboot | The foundation helper verified the pinned manifest and restored the mount. SVT-AV1 then built all three packages. Receipt `svt-av1-for-sane-20261122-002`. | Run foundation preflight before dispatch after a host reboot. |
| SANE, colord, and GTK3 | Argyll built all four packages. Full Colord still stops at `libsane-dev`. The temporary source `colord-nosane-bootstrap-20261122-001` passed the cross-build solver with the four Argyll outputs and the pinned cross-build dependency. | Use the bootstrap only in an isolated build pool. Keep it out of the board archive, rebuild full Colord with scanner integration, and recheck GTK3 and app installation against the complete package set. |
| GtkSourceView 4 and Gspell | The Mousepad closure audit found `libgtksourceview-4-dev` missing and Gspell waiting on `libgtksourceview-4-doc`. | Intake and audit the full GtkSourceView 4 source, then use both outputs for dependent builds. |

Receipt IDs refer to R730 run directories. Successful package receipts establish build and payload verification. Target installation remains pending. The retained solver reports are `sane-closure-review-20261122-001` and `mousepad-build-closure-20261122-001`. Before dispatch, compare the patched source, native/SPE versions, and input receipt set used by the solver with the frozen worker submission. Recheck consumers whenever the package pool changes.

The Colord bootstrap linked `libcolord.so.2`; packaging is waiting on ICC
generation. Inspect the complete process tree when diagnosing a stalled
profile. The waiting `cd-create-profile` parent can show no CPU time while
its Argyll `colprof` child consumes a core. The R730 sbuild workers showed
that pattern under user-mode QEMU. The physical A1222 also showed the
pattern for the hash-verified FOGRA27L input and SPE generator. The
physical run also timed out at 180 seconds. At 132 seconds elapsed,
`colprof` had accumulated 126 seconds of CPU time. The physical test
inputs and generated Argyll `.ti3` are retained under
`/srv/build/src/colord-probe` on the A1222. A timeout alone does not
distinguish slow computation from a defect in the profile calculation.

The scanner-free Colord sbuild completed in 2h11m13s and produced all ten
declared binaries plus three debug packages. Native amd64 Argyll also
generated the exact FOGRA27L profile in 32 seconds. The GTK3 follow-up then
reported a Cairo Multi-Arch conflict. Native Pango tooling requires amd64
Cairo `1.18.4-1+b1`, while the SPE development package requires SPE Cairo
`1.18.4-1`. The SPE binNMU retry is `cairo-gtk3-bin-nmu-20261123-001`;
its GTK3 follow-up rechecks the solver after the matching outputs appear.
That retry produced all four previously built Cairo binaries at
`1.18.4-1+b1`. The refreshed GTK3 solver cleared the Cairo conflict and
reported the next Pango runtime mismatch, `libthai0` at `0.1.29-2+b1` on
amd64 versus `0.1.29-2` on SPE. The matching SPE rebuild is
`libthai-gtk3-bin-nmu-20261123-001`.

The libthai rebuild cleared the solver conflict. The first GTK3 worker
used an older package index than the successful solver run, so APT
could not find the SPE LCMS2 and JBIG runtimes. The retry
`gtk3-exact-pool-20261123-002` adds the full retained LCMS2 and JBIG
sets and records the hash of the mounted package index. The GTK3
solver passed against that index before the new worker was launched.

2026-11-25 accounting recovery: the retained GTK3 worker completed successfully
but had no standard factory receipt. Its changes-file SHA256 records, all
15 outputs (including documentation and the udeb), and 101 ELF payloads were
verified without recompilation. The new receipt and payload inspection remain
in `work/gtk3-exact-pool-20261123-002`. The earlier failed GTK attempt remains
unchanged. The existing Colord bootstrap likewise recovered all 13 outputs
and 22 ELF payloads in `work/colord-nosane-bootstrap-20261122-001`; its receipt
explicitly retains `bootstrap=true`, `required_full_rebuild=true` and the
scanner-integration debt. Its use remains scoped to an explicit dependency
input in `submissions/gtk-app-recovery-20261125-001/project`, not automatic
final-archive admission. The board already reports this bootstrap version;
this recovery performed no Colord deployment. Fresh full-output app audit:
`work/real-app-preflight-20261125-001`; selected Geany, NetSurf, Audacious and
Mousepad. Audit/queue preparation does not establish compilation or install
acceptance. Full Colord and source dependencies remain open.

The follow-up desktop preflight is retained on the R730 in
`submissions/desktop-library-preflight-20261122-001/`. Reusing the native
`xfce4-dev-tools` correction and admitting the complete libxfce4util set made
Xfconf pass the solver. Full build submitted as
`xfconf-native-tools-20261122-001`. Admitting libavif moved libgd's first
reported blocker to `libheif-dev`. The pinned libheif preflight stopped at
`libavcodec-dev`. Keep the HEIF support in the full libgd build.

FFmpeg's retained `ffmpeg-doc` package is complete. The architecture-specific
library packages remain outstanding. The preflight uses the previously patched
FFmpeg source and records the first architecture-specific solver failure
(`ladspa-sdk`) alongside the broader direct dependency candidates in
`ffmpeg-direct-candidates.json`. The candidate list needs architecture,
profile, native-tool, and version review before dispatch.

The ready-build queue now flags solver conflicts between native and target
instances of the same package for evaluation. It retains both versions and
architectures so the operator can distinguish a version mismatch such as JBIG
from an incompatible host-tool selection such as Xfce's Python dependency.
Reopening a dependency failure still requires related package output and a
fresh solver check. Apply any reviewed correction in the maintained source
or build inputs before rerunning the build.

The FFmpeg audio branch exposed a cycle through libsndfile, mpg123, JACK,
and libsamplerate. The libsamplerate configure checks and package install lists
show that FFTW and libsndfile are used by tests and unshipped examples. The
patched dependency audit passed with both requirements conditional on
`nocheck`. The full library and development output build was submitted as
`libsamplerate-audio-cycle-20261122-001`. Verify both package payloads before
using them to re-audit JACK. PulseAudio has a separate BlueZ development
dependency.

Xfconf completed successfully and produced `libxfconf-0-dev`. Libvidstab
reached compilation and failed at `omp.h` using the current frozen SDK.
The R730 retains a separately tested OpenMP-capable GCC14 SPE SDK candidate
(`14.2.0+spe6`). Verify and admit that compiler and its matching runtime
through the SDK foundation before retrying libvidstab. Keep OpenMP enabled.

The failed libvidstab receipt pins `14.2.0+spe5` (package SHA-256
`26ffb70b80ed99a56a5a8f091efb40162d61786ed00a0e138dea90228c746f3f`).
The staged OpenMP candidate in the R730's `openmp-sdk-package.reDrF4/clean-package`
contains both `omp.h` and `libgomp.so.1.0.0` (package SHA-256
`8a0d7d5406864abd63ab02b47814c7f9bc276a8dffb090602bc02e238bca6a5a`).
The staging log records `workers=2 sum=3`. A fresh extraction of that exact
Debian package on the R730 (`openmp-verify.KKWFFE`) compiled and linked a
two-worker reduction with plain `-fopenmp`. The resulting ELF requires
`libgomp.so.1` and passed under `qemu-ppc -cpu e500v2` with the extracted
SDK's sysroot and runtime. Select by package and receipt
hash, since earlier Forge work also used the `spe6` label. Admission still
requires a clean factory root compile/link and a matching target runtime
package, followed by a full libvidstab build and binary-set check.
The same scratch run extracted the retained `libvidstab_1.1.0-2.dsc` and
compiled the previously failing `src/motiondetect.c` with the recorded
build flags and OpenMP enabled. The object is ELF32 big-endian PowerPC and
references `GOMP_parallel`. This establishes the compiler-side regression
result. The complete Debian build still needs the factory runtime integration.

The November 22 `SpePackages-after-jack-theora` pool contains
`libavif-dev`. The retained reports from the same preflight directory
identify missing `libheif-dev` for libgd2 and `libavcodec-dev` for
libheif. FFmpeg's arch-only check flags `ladspa-sdk`; its full check
flags `cleancss`. The LADSPA producer needs `libsndfile1-dev`, and
libsndfile needs `libmpg123-dev`. After JACK was added, the mpg123
consumer recheck flags `libopenal-dev`. Check the full producer
requests against the selected package pool before dispatching them.

Libsamplerate then built and passed payload inspection for both shipped
packages, including `libsamplerate0-dev`. Re-auditing consumers with those
outputs made JACK pass dependency resolution. Full build submitted as
`jackd2-after-samplerate-20261122-001`. PulseAudio still needs
`libbluetooth-dev`.

E-Jamz and Mousepad are the two consumer checks. The existing EFL SPE
packages used `tabor-minimal`; full EFL still needs GStreamer base development
files. GStreamer base preflight first failed on Theora. Theora's normal pass
needs SDL 1.2 compatibility for tools and has a separate Cairo coinstallation
conflict in its TeX documentation dependencies. The Debian
`pkg.libtheora.nosdl` architecture-only pass cleared the solver and was
submitted as `theora-bootstrap-for-gstreamer-20261122-001`. Track the SDL
tools and documentation as outstanding full-build work. Xfconf is complete;
the Xfce UI library still needs GTK3 introspection development files.

The completed JACK and Theora library outputs were added to the consumer
recheck. mpg123 now stops at `libopenal-dev`, whose producer needs PipeWire
development files. GStreamer base now stops at `libvisual-0.4-dev`.
Libvisual's SDL requirement comes from its shipped `lv-tool-0.4` and
unshipped examples. Its library can be built separately only if the omitted
tool is tracked and receives a full follow-up build. The solver reports are
`consumer-recheck-report.yaml` and `visual-openal-report.yaml` in the retained
desktop preflight directory.

The historical desktop audit's 64 development package names were reconciled
against exact SPE filenames, native archive source mappings, and matching
R730 receipts. The retained result is `desktop-dev-artifact-review.json` in
the desktop preflight submission. Six exact SPE binaries were found,
including the minimal-profile EFL and bootstrap Theora packages. Treat
package alternatives and architecture restrictions separately in the solver.
The FFmpeg docs receipt is independent-only. Source preparation and old
`sbuild-running` receipts do not establish current worker activity.

## 2026-11-26: archive symlinks, SDK mount, arch-all roles, build IDs

Old work directories were moved to `/srv/data3/tabor-archive` on 2026-11-25
and symlinked back into `work/`. Every script that resolved a receipt path
before checking containment then rejected legitimate inputs: the audit, then
`run-sbuild-package.py`. Containment is now lexical (`scripts/factory_paths.py`,
toolchain `e5aea0e`, `3e7ad5e`). A server reboot drops the shared SDK's
read-only bind mount, and every wrapper then stops at "Shared SDK must have
exactly one mount". Tetris now restores it through `ensure_read_only` before
each wave (forge `8e6f485`).

Syncing the R730 submission from git dropped an R730-only explicit input from
`profiles/sbuild/libx11.json`: the colord no-SANE bootstrap receipt. libcolord2
left the pool, so libgtk-3-0t64 and every GTK3 consumer became uninstallable
(firefox-esr preflight 010). The entry is now in git (`bfb5dff`). Before
syncing a snapshot, diff the submission against git and carry its extra
entries back first.

Architecture: all build-machine helpers without Multi-Arch need explicit
`:native` qualifiers: Devel::CheckLib for libxml-parser-perl, and
bs4/cssselect/html5lib/sphinx-autoapi for lxml. cython3 is Architecture: any
but not Multi-Arch: foreign; it is a build-machine compiler, so lxml takes
`cython3:native` (lxml +spe2) rather than building cython for the target.
Tetris also maps virtual dependencies through Provides now, for example
`gir1.2-soup-3.0-dev` from libsoup-3.0-dev (forge `cb9c1f8`).

The SPE GCC does not default to `--build-id`, while Debian's GCC is built
with `--enable-linker-build-id`. openjdk-21's -dbg packaging assumes build IDs
and failed at `dh_missing` after a complete compile. openjdk-21 +spe3 links
with `-Wl,--build-id`. Outstanding: make `--build-id` the toolchain default,
and ship `powerpc-linux-gnuspe-gcc-14`/`g++-14` aliases (openjdk-21 +spe2 had
to patch its versioned CC).

webkit2gtk 2.54 is gated to little-endian in Debian. The big-endian port is
in progress as a quilt series; see the toolchain's
`docs/builds/webkit-be-20261126/README.md`. Only the GTK3 (4.1 API) flavour is
built until gtk4 is ported. libical3 (needed for libopenmpt) fails at link: a
build-machine generator links the powerpcspe libical. llvm-toolchain-19 is
blocked by binutils `+spe1` making libsframe1 non-coinstallable with native.
librsvg (for netsurf) needs the Rust cross build.
