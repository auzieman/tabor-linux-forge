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


### Firefox PPC32 XPTCall indirect variants (2026-11-26)

Observed configured 153.6.0esr +spe8 source still calls removed
`nsXPTCVariant::IsPtrData()` and `ptr`. Reproduced original compiler
errors with the generated compile database and qualified GCC14 SPE compiler.
Candidate `patches/firefox-esr/0001-ppc32-modern-indirect-variants.patch`
uses current `IsIndirect()` / `&val` semantics, matching PPC64/x86_64.
Patched caller and unchanged reverse stub compile against real configured
headers. Existing warnings remain; no warning policy weakened. The probe
omits clang-only `-ferror-limit=0` and `-Winvalid-utf8` from generated flags;
the maintained GCC build flags still need separate reconciliation.

Static e500v2 QEMU marshalling probe passed indirect pointer and JS-value
addresses, float/double/u64 register placement and scalar stack spill.
This tests the C++ helper, not assembly invocation, reverse dispatch, or
browser startup. Source-root `mozinfo.json` remains a separate workbench
blocker. Running snapshot untouched. Patch is retained but not yet wired
into the maintained server source override or a frozen submission; next
submission must include it and record its hash before a full build.
Local evidence: `build-reviews/firefox-qwen-20261126/legacy-source/` in
the workstation Projects directory (compile logs, probe and exact diff).

Follow-up validation (2026-11-26): real `xptcinvoke_asm_ppc_linux.S` linked
with patched helper and real configured Firefox headers. `NS_InvokeByIndex`
called a C++ virtual receiver with ten mixed u32/float/double/u64/indirect
arguments. Receiver checked all values, indirect storage address, stack-spilled
arguments, invocation flag and NS_OK return. Static GCC14 SPE executable
passed e500v2 QEMU, exit 0. Evidence: `assembly-probe.cpp` and
`assembly-validation.txt` in the local review directory. Reverse dispatch,
real JS integration, complete browser build and hardware acceptance remain open.

### Existing AlpinE app queue reconciliation (2026-11-26)

Assigns: existing `tetris-assigns-20261126c` banks fuse3 complete. pyfuse3
3.4.0-3+spe1 fails in `debian/rules clean`, through pybuild/setup.py clean,
before compilation: pkg-config cannot find fuse3.pc. The same sbuild log
explicitly installs and configures `libfuse3-dev:powerpcspe 3.17.2-3`.
This is NOT evidence of an unavailable FUSE library or unsupported target.
Next inspect setup.py's clean-time probe and pkg-config executable/search
paths under the exact cross environment before changing dependencies.
The controller's compile-error classification obscures the failure stage.

E-Jamz: source packaging exists, gst-plugins-base1.0 is banked complete.
Repeated mpg123 failures r04-r06 say `Prepared source patch/version differs`,
a frozen-input reconciliation problem, not an application compilation error.
2026-11-27: r04 (+spe1) compiled fully and failed only at dpkg-gensymbols: the
symbols files exclude the unsuffixed LFS symbols for `!powerpc` but not
`!powerpcspe`. The registry spec was later moved to +spe3 (patch fbd14bc0,
covers libmpg123 and libsyn123), but r05/r06 were launched with
`work/mpg123-20261126-003-prepare` (+spe2 receipt), hence the mismatch.
`work/mpg123-20261126-004-prepare` is the +spe3 map (differs only in mpg123);
the same tetris tag was resumed against it as unit
`tabor-tetris-ejamz-gst-20261126d-r07`. Shared class: any Debian symbols file
whose arch qualifier names `powerpc` without `powerpcspe` fails the same way.
Legacy reference: the Debian 8 powerpcspe image (`Tabor_debian_8_powerpcspe_5.img`)
shipped mpg123 1.20.1, openal-soft 1.15.1 (libc only), libvisual 0.4.0, libtheora,
SDL 1.2 and SDL2, GStreamer 1.4.4 base/good and gtksourceview2 for SPE.
FFmpeg's cleancss arch-all role needs actual generator-invocation inspection.
Do not duplicate queues or discard already qualified outputs.

E-Control and Enaptic remain existing intake entries. No E-Control compiler
failure was established. Enaptic's APT plan exists but no APT bridge is yet
implemented; do not describe it as an existing bridge needing SPE fixes.
Qwen reviewed the concrete evidence; useful diagnostic suggestions retained
locally in build-reviews/app-queue-review. Its claims of an existing APT
bridge and a literal controller FUSE-unsupported message were unsupported;
review rather than copy those conclusions.

### Native QEMU retry preparation (2026-11-26)

User authorized isolated native retries, including multiple guests if useful.
Booted a disposable overlay of the preserved Tabor GCC-test guest on R730,
unit `tabor-native-retry-20261126`, 2 CPUs/2GiB guest RAM, CPUQuota200%,
MemoryMax3G and 30-minute runtime bound. Original guest image and existing
Firefox cross objects untouched. Guest confirms ppc/powerpcspe.
Native preflight executed: gcc, g++, Python3, Rust/Cargo and Node are absent;
make is not in PATH (a hand-built make exists under /srv/build/tools).
Installed pkg-config exists. The inspected gcc-powerpc-linux-gnuspe all
package contains documentation, not a native compiler. Guest disk is only
2GiB with about1.4GiB free. Native full builds therefore did not start.
Interrupted dpkg configuration was resumed noninteractively inside the overlay;
see retained final audit for its outcome.

Fresh Firefox +spe8 source extracted successfully from pinned DSC in an
independent server directory; verified XPTCall patch applied, exit0.
A candidate explicit native mozconfig selects obj-native-powerpcspe, native
CC/CXX and SPE triplets. This config has NOT passed native configure.
Preparation receipt pins DSC and patch SHA256; no cross-generated artifacts
were copied. Required next gate is a qualified native SPE compiler/build-tool
set and adequate guest disk space, rather than duplicate unready guests.
Local evidence: build-reviews/native-retry-20261126. Server run directory:
/home/owner/tabor-native-retry-20261126.

### X5000 human browser-build comparison (2026-11-27)

Purpose: identify missing PPC32 source/configuration handling, not merely
collect binaries. Christian Zigotzky's own browser repository is
chzigotzky/Web-Browsers-and-Suites-for-Linux-PPC, distinct from wicknix's
frontend releases. Its inspected latest SeaLion release is SeaLion_v35.0.0,
with a linux-powerpc binary and UXP RB_20260914 linkage. The earlier
33.4.0 result was only the latest PPC asset in wicknix's release listing.

Human PPC32 recipe (Hyperion thread t=4931, start=20) explicitly selects
gcc/g++ -m32, equal powerpc-linux-gnu host/target, Python2/autoconf2.13
for that historical UXP, GTK2, selected system libraries and feature flags.
It explicitly stages big-endian icudt63b.dat into the object/package trees.
Later notes (start=100, June2026) say to use UXP's Python3-compatible mach
instead of SeaLion's older launcher. These are version-specific source/tool
contracts; do not copy obsolete flags into modern ESR or remove Firefox
features without justification. Recipe compilation on X5000/40 reported
121:03.81; our target ABI remains SPE, not classic powerpc-linux-gnu.

Current missing-patch evidence remains the verified XPTCall caller/header
incompatibility and its separately validated candidate repair. Other missing
PPC32 patches are not established until the actual engine source can be
compared. Upstream frontend's .mozconfig at 33.4.0 targets Mac x86_64,
so it is not the PPC builder's recipe. No platform gitlink was present at
that tag; do not invent a pinned engine commit from .gitmodules alone.
UXP has moved from the stale GitHub URL to repo.palemoon.org. Raw-file
requests returned bot-challenge HTML; renamed as *.blocked.html rather
than counting them as source. Real Git-host mirror retry is running in
x5000-maintainer-source-sync. Mirror artifacts/provenance on R730 at
/srv/data3/x5000-mirror.

### SeaLion/UXP reproduction requested (2026-11-27)

User requested recompiling the mirrored older PPC browser as a comparison
while retaining the newer Firefox objective. R730 job
`x5000-sealion-34-3-build` launched, CPUQuota400%, MemoryMax6G, four make
jobs, with logs and state under
`/srv/data3/x5000-mirror/builds/sealion-34.3-spe/`.
Frontend 34.3.0 commit 0f2f7d1cb24291d04328428acb11572911c539b6;
UXP RB_20260602 commit 26c44d48694c04f339626ad88fef2e0a4ead31e3.
Fresh source and obj-spe-reproduction; disposable overlay uses existing
Firefox dependency root as lowerdir, leaving it unchanged. UXP Python3
mach replaces the obsolete frontend launcher as documented by the builder.
This is an SPE adaptation using qualified GCC14 and existing GTK3 target
libraries, not an exact reproduction of classic-PPC/GTK2 binaries. Original
recipe feature choices are retained explicitly in mozconfig; config SHA256
and deliberate differences are in plan.json. Initial dependency check
requests native autoconf2.13 and target dbus-glib development support via APT
inside the disposable overlay. Source preparation alone is not compilation.
Follow configure/build/package receipts before claiming success; target
execution and physical browser acceptance remain separate.

### Hardware-specific build direction reaffirmed (2026-11-27)

Build for A1222/P1022 e500v2 SPE and agreed workloads, not generic Linux
hardware coverage. Review defaults, detected capabilities, backends and extra
producers before expanding dependencies. Keep X5000 as a distinct future
profile. Browser acceptance is Google search and YouTube video/audio playback.
User authorized --disable-npapi; SeaLion retry r5 launched with a fresh objdir,
previous configure-only directory preserved. Runtime acceptance remains open.

## 2026-11-27: SeaLion 34.3 SPE built and packaged

R730 `/srv/data3/x5000-mirror/builds/sealion-34.3-spe/`, status
`compiled-and-packaged-not-runtime-qualified`. Artifact
`source/obj-spe-reproduction/dist/sealion-34.3.0.linux-gnuspe-powerpc.tar.xz`
sha256 e74566d0f73385ab50984a133e638e18de5ddd2f813275d9204714e79ab9d18d.
libxul ABI tags match the pool's glibc/libstdc++/GTK3; no classic FPU opcodes.

Both PPC32 releases (33.4, 35.0) shipped GTK2; our GTK3 + `--disable-npapi`
path was never exercised by those builders and needed two retained patches:
- `atk-bridge-link.patch` (r5): with NPAPI off libxul links GTK3 directly, and
  ppc32 ld rejects the weak `atk_bridge_adaptor_init` under `-z defs`; link
  `atk-bridge-2.0` explicitly (GTK3 already depends on it).
- `no-npapi-package-manifest.patch` (r6): plugin-container and libmozgtk are
  only built with MOZ_ENABLE_NPAPI; guard their manifest entries the same way.
Failed receipts kept as failed-link-libxul-r5.json and
failed-package-manifest-r6.json. Mozconfig has `--disable-pulseaudio` (ALSA
cubeb). Next: install on the board, Google search plus YouTube video/audio.

## 2026-11-27: Basilisk packaging recovered

Compilation passed; packaging failed on content_geckomediaplugins.xpt.
The engine builds dom/media/gmp only under MOZ_GMP, which is empty in this
build. Guarded the manifest entry with MOZ_GMP; retained patch under
patches/basilisk/0001-guard-gmp-xpt-manifest.patch and the server inputs.
Packaging-only retry passed (return code 0), preserving the original failed
receipt. Artifact: source/obj-spe/dist/
basilisk-20261127173230.linux-gnuspe-powerpc.tar.xz in the existing
R730 x5000-mirror/builds/basilisk-2026.11.01-spe directory.
Target installation and browser launch remain unverified.

## 2026-11-27: Combined Xorg/Enlightenment acceleration remains unqualified

User requires accelerated X11 clients and Enlightenment together, with correct
cursor, menus and surfaces. Do not trade one layer for the other or interpret
renderer strings as visual acceptance. Board rebooted into e2e-023 (FUSE);
this kernel update did not establish a cursor/render fix. Xorg logs glamor
on RX550/RadeonSI and E logs RadeonSI ES2.0 using staged be5 Mesa/EFL.
Xorg maps staged Mesa libEGL/libgbm with system libglamoregl.
User reports pointer disappears over xterm/Basilisk. A bounded SWcursor=true
trial caused E menu artifacts; reverted to retained original config and
restarted desktop. No cursor fix accepted. Need source-level cursor/surface
sharing and damage investigation against exact installed build receipts,
then physical combined X11/E validation. Avoid further speculative session
restarts or disabling acceleration as a final fix.

### Cursor visibility test and app status, 2026-11-27

Board E config use_e_cursor changed from 1 to 0 with backup
/home/tabor/.e/e/config/standard/e.cfg.before-gray-xcursor. Installed user
TaborGray Xcursor theme: 32px medium-gray arrow/dark outline, Adwaita fallback,
selected via ~/.icons/default/index.theme. Session restarted. Xorg glamor
and E RadeonSI remain active, ShadowFB=false, SWcursor workaround absent.
Physical cursor visibility/artifact acceptance still pending.
Mousepad batch state records gtksourceview4, libxfce4ui and mousepad done;
Mousepad runtime, library, development and debug packages retained with
ELF/hash inspection. Board APT delivery not yet established.
Firefox spe16 fails MOZBUILD evaluation at media/libjpeg/libjpeg-config.mozbuild
line 28: str(CONFIG[CC]) uses unavailable str builtin in mozbuild sandbox.
No retry submitted in this status check. No active package compiler found.

## User priority update 2026-11-27

Park Firefox remediation: Basilisk is the current browser. Prioritize useful
apps from existing X5000 repo analogues and measured Basilisk performance.
Do not resume Firefox builds or expand browser dependencies without a new
user request. Preserve its failed receipts and existing fixes.

## 2026-11-27 app delivery checkpoint

Maintained publish-cumulative workflow delivered signed cumulative-20261127-001
to board and updated APT. mpg123 plus five dependencies installed; native
mpg123 --version returns 1.32.10; dpkg -C clean. Audio playback untested.
Mousepad now has APT candidate 0.6.3-1+spe1 but libxfce4ui-2-0 absent.
Retained r08 libxfce4ui receipt is incomplete: missing libxfce4ui-glade,
although common/dev/runtime/utils/GIR outputs exist. Admission correctly
excludes incomplete source. Complete the owning libxfce4ui packaging output
before republishing; do not rebuild successful Mousepad or bypass admission.
Earlier JavaScript engine confirmed: Duktape 2.7.0-2 runtime/dev artifacts.
This does not supply Basilisk SpiderMonkey JIT. Browser work remains deferred.

## 2026-11-27: PPC reference recipes drive app repairs

User directs that matching successful PPC package source recipes and resolved
configuration guide failed SPE builds before inventing port fixes or declaring
hardware limitations. Compare exact versions; the mirror indexes are mixed Debian
Ports metadata, not a complete Debian 8 distribution. Classic PPC binaries remain
reference artifacts, not SPE installation candidates.

Mousepad delivery blocker was profile accounting, not missing Glade compilation.
Retained libxfce4ui 4.20.1-1+spe2 DSC explicitly excludes libxfce4ui-glade under
pkg.libxfce4ui.noglade. Verified all six package hashes and ELF payload inspection;
original receipt preserved as receipt-before-profile-accounting-recovery.json.
The maintained package_set now accepts explicit active profiles, records excluded
binaries, preserves all applicable runtime/dev/data requirements, and fails closed
on unimplemented compound profile syntax. Nine accounting tests pass. Worker
retains server factory_paths.lexical containment fix for relocated storage.
Signed cumulative-20261127-002 delivered through existing workflow. Mousepad plus
22 dependencies installed by normal APT, no removals/upgrades; native --version
reports 0.6.3, dpkg -C clean, no missing linked libraries. Mousepad launched as
tabor in existing E/X session (tabor-mousepad-check.service active). Physical
window appearance and editing acceptance remain pending; no desktop restart.

pyfuse3 3.4.0-3 clean failure: upstream setup.py hardcodes plain pkg-config.
Prepared +spe2 source honors PKG_CONFIG in all three invocations; Debian rules
export the target-tuple wrapper during clean as well as build. Native Python tools
and target Python development libraries retained. Upstream edit is a hashed quilt
patch, metadata change is source_patch. Successful prepared DSC SHA256:
c10f2fcce13195146121474e488a1636234347d07833e08886521f3cc83cbd13.
Full dependency audit and role preflight passed. Initial worker failed before
sbuild due to stale local resolve-based containment copied over server lexical
fix; original failure preserved, corrected worker uses same completed audit and
source. Current worker service: tabor-pyfuse3-worker-recovery. Do not claim built
until successful receipt and payload inspection exist.

E-Jamz fresh full dependency audit: direct gap libefl-all-dev. Retained SPE EFL
+spe9 dev packages exist, but maintained prior_versions_not_indexed rule excludes
all +spe variants to avoid native-tool Multi-Arch version conflicts. E-Jamz
actually runs native edje_cc, so merely admitting target tools is not a valid fix.
Need coinstallable EFL/native-tools recipe with verified GL patches retained.
EFL +spe9 also excludes efl-doc under nodoc; keep documentation completion debt
explicit rather than calling it a full normal distribution build.

Reference source artifacts and audit retained on R730 under
/srv/data3/x5000-mirror/debian-ports/src and APP-BLOCKER-AUDIT.txt. WebKit 2.52.6
includes JavaScriptCore runtime/dev/tools, Cairo big-endian path, C-loop JS on PPC,
and graphics integration. Our recorded 2.54 attempt is a different source version.
libical3 3.0.20-3 Debian rules have native generator import, but our exact older
rules already do this too: actual remaining failure is gtk-doc scanner linking
SPE libraries with native gcc. Do not misreport native generator import as a newly
identified missing fix. No browser performance conclusion established by this audit.

### Repair execution follow-up

pyfuse3 +spe2 cross build successful at 2026-11-27T21:10:44Z; runtime and
Architecture:all documentation packages retained under
work/pyfuse3-recipe-worker-recovery-pyfuse3. Standard worker and payload inspection
completed successfully. Source map and dependency audit retained. Signed archive
refresh is running via the maintained publish-cumulative workflow.

EFL reference packaging 1.29.0-2 retrieved and hash-checked against its DSC;
Debian requires matching versions for native EFL generators in cross builds.
Prepared our 1.28.1-1 source, preserving Debian version for Multi-Arch coinstallation
and all five verified GL/endian patches from +spe9. Prepared DSC SHA256
8c3cad2c3853992c07d2de14569a239bfcd887f6d5181784dcb351152504c5c2.
Current selected app closure: efl, ejamz, libheif, ffmpeg, libcaca. Full audits
confirmed efl -> libheif-dev -> libavcodec-dev, not an EFL compile failure.
Existing libcaca cycle-breaking source patch is selected in the frozen request;
its optional image-loader completion debt remains explicit in registry.
Matching successful PPC libheif 1.23.7-2 Debian rules/patches retained as reference;
we do not replace our pinned source version merely because the reference is newer.

libical3 source correction follows Debian output-sensitive ICAL_BUILD_DOCS
selection. Existing gtk-doc compiler-driver quilt patch retained. Paired arch-only
and native indep passes dispatched through maintained workflow, both dependency
and role audits passed before build-root staging. Do not claim complete until
both successful matching receipts exist. Prepared DSC SHA256
6b5b1067a1de413442a96bb369fc56628dfd4beb850a3686bea5835de05be766.

### Accepted repairs and corrected codec request

libical3 BOTH passes succeeded: target arch-only build finished
2026-11-27T21:25:55Z and native documentation finished 21:24:23Z. Matching
3.0.20-1 receipts under work/tetris-libical-recipe-repair-r01-libical3 and
work/tetris-libical-recipe-docs-r01-libical3; standard payload inspection passed.
The source set is ready to pair for archive admission, including documentation.

Signed cumulative-20261127-004 carries pyfuse3 plus six authenticated frozen
Architecture:all Python runtime packages. tools/publish-cumulative.py --all-seeds
exposes the existing frozen cache for actual runtime gaps (python3-trio here).
Board installed python3-pyfuse3 3.4.0-3+spe2 and Trio 0.29.0; both import natively,
/dev/fuse present, dpkg -C clean. Assigns app integration itself is not validated.

Codec r03 still used original libcaca metadata because its retained patched
receipt was absent from prepared-sources. Corrected map explicitly pins
work/libcaca-20261127-001-source-libcaca/receipt.json. E-Jamz source also needed
libedje-bin:native -> unqualified (Multi-Arch:foreign native tool), and tuple
PKG_CONFIG for its custom Elementary/GStreamer compilation/linking. Prepared
0.1.1-1~tabor1+spe1; patches, override and packaging template retained locally.
Full r04 audit: libcaca ready; ffmpeg needs libcaca-dev, libheif needs
libavcodec-dev, EFL needs libheif-dev, E-Jamz needs libefl-all-dev. No blind
producer expansion; libcaca now in standard build, remaining selected consumers
rechecked by same controller. Service tabor-tetris-efl-codec-inputs-fixed.

Maintained audit now rejects configured patched sources missing from its source
map before index/pool work and verifies selected patch/version and quilt series.
Server smoke proof /tmp/tabor-patched-source-guard-proof confirms original missing
libcaca-map defect fails immediately. Source change is local for next reviewed
snapshot; running immutable codec snapshot remains untouched.

### libcaca fallback compiler defect and runtime closure review

Correct patched-source r04 audit admitted libcaca. Compilation then exposed
src/common-image.c calling private _caca_alloc2d without a declaration in the
no-Imlib2 fallback path. Helper is hidden/internal, so exposing a prototype is
insufficient. +spe2 quilt patch uses a local checked calloc helper, preserving
zero-size/overflow rejection and zero initialization; removed redundant memset.
Native fixture compiles the actual modified loader and passes zero-size,
SIZE_MAX overflow, and zero-fill boundary checks. Original failed build retained.
New prepared DSC SHA256 2e563719cbc802777830c4cb5dcf75ebc39aa9d2fd42edaecbbf17f5961b1992.
Current codec retry service tabor-tetris-libcaca-allocator-fixed uses this source.
13 accounting/prepared-source integrity tests pass on server Python (no skips).

Runtime plugin closure audited separately with guard deployed in immutable
app-recipe-repair-runtime. libopenmpt was dependency-ready and dispatched;
BlueZ development producer was already prepared and is separately audited.
All active missing -dev candidates were reduced by Debian architecture/profile
semantics and mapped through frozen NativePackages, including flite-dev provided
by flite1-dev from source flite. Inactive Qt and little-endian-only dependencies
are not added. Machine-readable review:
work/tetris-ejamz-runtime-repair-r01-audit/active-runtime-producer-review.json.
23 registered independent runtime producers are now audited together by
service tabor-tetris-runtime-producers. Their patched inputs are present in the
source map; only dose/APT-qualified requests may compile. Concurrency remains
within four total source workers; no existing desktop restart or public push.

### Audio recovery and legacy comparison (2026-11-29)

The earlier `gst-good-20261128` audit failed a prepared-source patch/version
check. Its later `20261128b` +spe4 retry received TERM during dependency setup,
before Meson; its old `sbuild-running` receipt is stale, not evidence of an
active compiler. Recovery `tabor-audio-gst-good-20261129` reused the verified
+spe4 patch/source map and completed the full expected binary package set.
Retained source build: `work/tetris-audio-gst-good-20261129-r01-gst-plugins-good1.0`.
The good package contains `libgstequalizer.so`, `libgstpulseaudio.so`, and
`libgstautodetect.so`; source receipt and payload hashes were checked.

Board APT simulation still rejects full installation: retained Theora, gudev,
shout and soup artifacts were staged, but GLib networking is unavailable.
Its fresh audit stops at libproxy-dev; the retained libproxy recipe normally
requires JavaScriptCore. Do not describe the plugin package as installed.
For a reversible runtime check, only the verified audio modules were staged in
`/opt/tabor-audio-plugin-test-20261129/plugins`; E-Jamz +spe3 was unpacked in
`/opt/ejamz-test-20261129`. The isolated launch changes neither dpkg state nor
global GStreamer paths. A tabor-owned silent equalizer/resampler/PulseAudio
pipeline exited 0. E-Jamz's existing verification then played local SaxStory.ogg,
advanced position, paused/resumed, and passed presets, theme, and flat-EQ checks
(exit 0). Logs: `/tmp/ejamz-audio-pipeline-check.log` and
`/tmp/ejamz-playback-verification-20261129.log`. A separate normal test window
and `E-Jamz Audio Test.desktop` launcher remain available. Audible quality is
not independently accepted by these checks.

Uncle Bob's preserved image was inspected read-only: installed player is
Audacious 3.5-2 with plugins 3.5-1, not Audacity. MATE settings/media components
are present. Debian 8 Audacity 2.0.6-2 and Audacious 3.5-2 packaging were separately
cached under `x5000-mirror/reference/uncle-bob-src`; Debian-tar SHA256 was checked
against each DSC (not a new signature/authentication claim). No legacy binaries
or runtime libraries were imported into the board.

Audacity 3.7.3+dfsg-1 was explicitly cached from authenticated frozen Sources,
registered in immutable `submissions/audio-apps-20261129`, and fully audited.
The first solver gap is FFmpeg's libavcodec-dev. Direct gap review mapped MIDI,
DSP, LV2 UI, wxWidgets and RapidJSON requirements before bounded source intake.
LV2 and PortMidi completed full package sets; other accepted producers continue
under `tabor-audio-apps-20261129`. Qt-backed Suil and WebKit/GStreamer-bad-backed
wxWidgets remain explicit consumers with unresolved dependencies; normal
features were not silently removed. Audacity itself has not compiled or run.

The later `audio-apps-repaired-20261129` submission restores already-retained
Lilv native-Sphinx and Chromaprint stage1/native-Docutils patches with matching
prepared-source proofs. `tabor-audio-lilv-repaired-20261129` uses the Lilv repair.
The fresh Chromaprint stage1 audit passed; the standard batch is queued under
`tabor-audio-chromaprint-stage1-20261129`, followed conditionally by normal
FFmpeg/full Chromaprint recovery. Stage1 carries required-full-rebuild debt and
is not final archive acceptance. No broad automatic producer intake was enabled.

No MATE session build or desktop switch was performed. Marco without compositing
is a possible smaller graphics control; current repaint failures do not establish
that Enlightenment exceeds the hardware budget. Keep window-manager comparison
separate from Xorg/Mesa/DRI3 and per-application painting acceptance.

Audio recovery follow-up: PortSMF and libsbsms have now also completed full
package sets, alongside LV2 and PortMidi. RapidJSON is Architecture:all and is
being handled by a separate native data-package pass, not a fake target compile.
The first restored Lilv recipe still missed `sphinxygen:native`; the first
Chromaprint dispatch was correctly held because Docutils is Multi-Arch:foreign
and must be unqualified, not `python3-docutils:native`. No compile occurred for
those held attempts. Fresh source packages applied successfully under immutable
`audio-apps-hosttools-fixed-20261129`: Lilv patch SHA256
28bcf930fee7bbc5267ac0bceef61aa8866abe14306a30c295afc9f48cc990dc and Chromaprint
ad852ad8ab405f6b3aad198474f110111ebc9e76d3c390ab0cdfdfe3571b2d66. The corrected
patches/specs are retained in this repository as well as on the server; the fresh
full/explicit-stage1 audit is `tabor-audio-hosttools-audit-20261129`. Require its
role/solver gates and fresh recipe hashes before another dispatch. The earlier
bootstrap-and-full-recovery unit failed its guard and did not start FFmpeg.

The corrected source preparations completed successfully as
`work/audio-hosttools-fixed-{lilv,chromaprint}-20261129-r02`. Fresh combined audit
`audio-hosttools-fixed-audit-20261129` has no cross-role holds: Chromaprint stage1
is solver-ready; normal Lilv now waits only on libsratom-dev. The standard batch
was resubmitted as `tabor-audio-chromaprint-hosttools-20261129` with the corrected
proofs. Only a successful Chromaprint bootstrap dispatch can advance its chained
normal FFmpeg/full Chromaprint/Lilv/Sratom/Audacity recovery controller. Qt and
WebKit consumers remain held; no unrestricted producer intake or final archive
admission of stage1 outputs was enabled.

## OpenArena renderer defaults on powerpcspe

The board's desktop launched OpenArena without inheriting
`GALLIUM_THREAD=0`. A user-local launcher was a useful recovery, but it was
outside the package. [The pinned OpenArena profile](../profiles/sbuild/openarena.json)
now applies the setting in the normal client wrapper for the powerpcspe
build. The wrapper defaults to the fixed-function OpenGL renderer and
disables the RadeonSI threaded context unless the caller supplies a value.
An explicit renderer argument can still override the default. Both menu
and terminal launches use this entry point. Server and other architecture
wrappers keep their existing defaults.

The Debian source is `0.8.8+dfsg-8` from the frozen Trixie snapshot. The
patched version is `0.8.8+dfsg-8+tabor1`. The identical Forge patch is also
retained in the R730 ladder inputs. The native build and launcher acceptance
check are retained in `/srv/build/openarena-packaged.R60rwY`. The physical
short-run captures before packaging did not reproduce the reported
distortion, so the affected scene remains the visual acceptance check.
