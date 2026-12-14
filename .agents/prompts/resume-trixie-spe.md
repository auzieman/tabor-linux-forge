## Claude handoff — 2026-11-27

User priority: working desktop applications, with newer Firefox still the main
browser objective. An older proven PPC browser/Office release is a useful real
deliverable while newer versions are repaired. Treat these as existing Linux
packages being adapted to our Trixie/SPE baseline, not speculative new ports.

### Corrections to the approach

Platform direction reaffirmed 2026-11-27 (user says established yesterday):
build intentionally for A1222/P1022 e500v2, PPC32 big-endian SPE, its actual GPU,
X11/Enlightenment desktop and measured CPU/RAM budget. Generic Linux hardware
coverage is not the build specification. Inspect configuration defaults and
resolved probes before accepting extra backends, optional features or producers.
Preserve agreed functionality; do not equate targeted with arbitrarily stripped.
X5000/e5500 is a separate future hardware profile sharing applicable fixes.
Browser acceptance priority: Google search and actual YouTube video/audio;
verify runtime/site/codec behavior, not merely a successful build or page load.
User explicitly authorized disabling NPAPI; the isolated SeaLion build restarted
as x5000-sealion-34-3-build-r5 with --disable-npapi. Previous failed configure
objdir retained as obj-failed-npapi. Recheck current receipt/log before claiming
activity; older sections below describe the failure preceding that retry.

- Inventory retained artifacts, package payloads, indexes and receipts before
  claiming a prerequisite is unbuilt. There is about a terabyte of build history
  across R730 data volumes. One old QEMU guest and the Nov15 archive snapshot
  are NOT the complete build inventory. Rust and build-tool work already exist.
  Determine exact host executable architecture, target ABI and qualified version
  from artifacts; installation gaps do not justify rebuilding producers.
- Read configure/Make/CMake/Meson logic and the exact failed probe. Explicitly
  review host/target tools, architecture/endianness, cached paths, defaults and
  resolved feature choices. Do not let make-all/autoconfiguration expand scope.
- Compare the user's legacy shipped package set with ours: every extra producer
  needs an actual dependency/tool/feature explanation. The functional reference
  is older Debian8-era desktop coverage; the distribution baseline stays pinned
  Trixie/GCC14/SPE. Version drift is not established by disk usage alone.
- Read old human build notes and distro source packaging before inventing fixes.
  Archive existing failures and source versions; do not delete or mass-clobber.
- Use local Qwen/Port Monkey for bounded second opinions with actual logs/code,
  configuration and earlier attempts. Review its assertions. It previously
  misread a runtime probe as static analysis and hallucinated an existing APT
  bridge. Model agreement is not a test. Last Qwen health probe after reboot
  could not connect to localhost:8080; do not claim consultation is available.

### Newer Firefox ESR — finish retained work

R730 `/srv/data1/tabor-workbench/firefox/`: last checked log still ends at
2026-11-26 16:05 with Mach rejecting source/object directory equality. Resolve
source-root mozinfo.json production and conflicting bootstrap/configured objdir
usage before resuming. A surviving process previously sat idle; a PID is not
compilation progress. Recheck live state after server reboot.

Verified PPC32 XPTCall fix:
`patches/firefox-esr/0001-ppc32-modern-indirect-variants.patch` updates removed
IsPtrData()/ptr semantics to IsIndirect()/&val, matching maintained callers.
Original fails against actual headers; patched caller and existing reverse stub
compile with qualified GCC14 SPE. Helper probe AND real NS_InvokeByIndex
assembly virtual-call probe pass e500v2 QEMU with mixed scalar/float/double/u64,
indirect addresses and register/stack overflow. Reverse runtime dispatch, actual
JS integration and browser runtime remain unqualified. Preserve the tested fix;
it has not been integrated into the maintained factory override/frozen retry.
Evidence: workstation Projects/build-reviews/firefox-qwen-20261126/legacy-source.

Fresh +spe8 source with that patch applied is also staged at R730
`/home/owner/tabor-native-retry-20261126/firefox-source`; extraction/patch exit0.
Separate candidate native mozconfig selects obj-native-powerpcspe. Native guest
preflight only showed tools absent FROM THAT GUEST. Do not repeat the unsupported
claim that they have not been built. Guest recovery completed, final dpkg audit
clean. Any switch to native requires a separate objdir and real native-tool
inventory; cross objects must remain untouched. No native Firefox build ran.

### Older browser reproduction — currently stopped at configure

R730 `/srv/data3/x5000-mirror/builds/sealion-34.3-spe/` owns plan.json,
receipt.json, build.log, run.py, mozconfig, configure-option-audit.json,
python3-launcher.patch and preserved failed receipts. Latest service attempt:
`x5000-sealion-34-3-build-r4`; FAILED at configure, not currently compiling.

Sources: SeaLion34.3.0 frontend 0f2f7d1cb24291d04328428acb11572911c539b6;
UXP RB_20260602, 26c44d48694c04f339626ad88fef2e0a4ead31e3.
This is SeaLion/UXP, not Firefox ESR. SPE cross adaptation of human recipe:
qualified GCC14, GTK3 target libs, four jobs/4CPUs/6GiB, isolated objdir and
disposable overlay over existing Firefox dependency root (lower root unchanged).

Resolved startup issues: pinned native autoconf2.13_2.13-69_all.deb installed
only inside overlay; existing target dbus-glib dev package installed through APT;
UXP Python3 mach used; frontend configure Python selector and removed imp import
fixed with retained patch. Audited source declarations: removed obsolete
--disable-eme and --disable-gconf switches. Other recipe choices are explicit.

CURRENT EXACT BLOCKER: GTK3 configure checks PASS. Enabled NPAPI plugin IPC
additionally requests GTK2. `platform/old-configure.in` around2220 and
`platform/dom/plugins/ipc/moz.build` show why. Check retained GTK2 packages first.
Alternatively deliberately select a no-NPAPI browser if appropriate; do not
silently remove features or fake gtk2 pkg-config metadata with GTK3. GTK3 is not
ABI-compatible with GTK2. No engine compile failure has been established yet.
Do not clobber the newer Firefox tree. Runner preserves source on retry, but
inspect before rerunning; it still rechecks APT dependencies. It stages explicit
big-endian icudt63b.dat before packaging if the compressed source data exists.

### X5000 mirror, kernel and boot work

R730 `/srv/data3/x5000-mirror/` NOW contains actual data, not just a planned path:
kernels.git, SeaLion.git, UXP-palemoon.git; downloads/ has kernel e5500 image and
SeaLion33.4/35.0 PPC32 binaries; sources/ has kernel source/configs, SeaLion
frontend tar and UXP RB_20260914 tar (1.15GB). Manifests record hashes/revisions.
The frontend tar HEAD is34.3.0; do not claim an exact35.0 source match.
Correct builder repository: chzigotzky/Web-Browsers-and-Suites-for-Linux-PPC.
Latest inspected PPC release there is SeaLion_v35.0.0. Wicknix's33.4 assets alone
were an incomplete search. Actual UXP Git host is repo.palemoon.org; stale
GitHub engine link failed, corrected full engine mirror succeeded. Raw requests
returned bot-challenge HTML; *.blocked.html is NOT source.

Read `docs/x5000-kernel-and-boot-review.md` and R730
`review/kernel-v7.4.0-rc4/manifest.json`. X5000 e5500 kernel is64-bit big-endian
with32-bit compat. Configs4.19/5.10/6.12/7.4 inspected select Radeon and disable
AMDGPU: no Polaris support established there. Git history contains Radeon
framebuffer format, GEM and encoder fixes later upstreamed. Compare their
presence in our exact source, rather than copying absent/upstreamed patches.
Preserve our work with derfs as the Polaris reference; no independent historical
first-ever claim established. Scanout and GPU acceleration are separate results.

X5000 support is a future deliverable, so retain board configs/DTS and PCI,
DPAA and shared DRM lessons. Current v7.4.0-rc4 e5500 uImage header/payload CRCs
pass; P5020/P5040 DTBs and exact associated config retained. Do not substitute
Cyrus assets for Tabor. Historical blog boot commands contain transcription
errors; use verified filenames/addresses/root identity and real firmware state.
User wants Linux Boot menu to boot, but exact board for that change remains
unconfirmed. No firmware/media/default boot changes or saveenv performed.

### Existing AlpinE apps — already in intake/queues

These are OUR running native EFL applications on AlpinE x86. Reuse their sources,
interfaces and already built libraries. Do not create duplicate queue engines.
- Assigns: tetris-assigns-20261126c banks fuse3. pyfuse3 fails in CLEAN, before
  compilation: setup.py hardcodes plain pkg-config; libfuse3-dev:powerpcspe
  3.17.2-3 was installed in that exact sbuild log. Inspect cross search paths
  and clean-time probing, not an imagined lack of FUSE support.
- E-Jamz: source packaging exists and gst-plugins-base1.0 is banked. Repeated
  mpg123 failures say Prepared source patch/version differs before compilation.
  Reconcile frozen source/registry; do not blindly retry. FFmpeg cleancss
  Architecture:all role needs invocation-based native-tool review.
- E-Control: already in intake; native EFL UI exists, Debian service/provider
  integration needs actual inspection. No compiler failure demonstrated.
- Enaptic: existing `docs/enaptic-apt-port.md` already selects native APT/dpkg
  only for Tabor. Preserve AlpinE APK/Flatpak source support. APT bridge is not
  implemented; native solver/preview/authenticated apply adaptation is real work,
  not a whole new UI or a command-name substitution.

Do not claim old stopped queues are live. Reconcile receipt, package-pool and
process state. The detailed issue ledger is
`docs/build-requirements-reconciliation.md`. No commits or publication performed.

---

Use $tabor-port-pipeline. Continue the user's current Trixie powerpcspe/GCC14
priority; do not restart an old base-image or graphics milestone from this prompt.

First reconcile real server processes, active/queued submission receipts, the
last fallout and eligible package outputs. Consult the relevant latest checkpoint
and toolchain compiler policy for current state; dates and queued names do not
prove activity. Preserve working board sessions, caches and accepted artifacts.

Use the maintained factory plan and registry. Resolve shared producers from
frozen Debian metadata, check for existing matching outputs, and preflight the
patched DSC, profiles, full binary mode and actual package pool. Include native
build tools and target libraries in their proper roles. Qualify doubtful
compiler/support functionality with a small compile/link check before consumers.

Every dependency source must include runtime, development and matching data
outputs. Missing declared binaries leave an explicit incomplete-source debt.
Bootstrap/profile/binary-NMU passes require their completion passes. Recheck
consumers as accepted producers land; keep independent ready work moving under
the server limits. Do not manufacture progress with new run IDs, retry-limit
increases, repeated consumer attempts or new one-off factory scripts.

Capture fixes and exact provenance in the owning repository and the next
immutable submission. Keep source preparation, compilation, APT availability,
installed apps and physical GPU acceptance distinct. Report actual progress
and the earliest grouped blockers. No automatic push or publication.

Before resubmission, follow the AGENTS.md progress gate: retain the full-batch
machine-readable gap review, account for unaudited sources and incomplete sets,
and compare accepted outputs/gaps with the previous review. Recover verified
post-build accounting failures without recompiling. Report unresolved intake
and architecture blockers explicitly; queue activity alone is not progress.

## Physical desktop connection verified 2026-11-27

From the Codex Flatpak environment use the laptop native SSH client:
`flatpak-spawn --host ssh root@192.168.1.249` (default host identity).
Direct sandbox SSH with the VM key, BKC key, or OS4 key failed; do not
repeat those authentication probes. Native laptop SSH succeeded.
Board uses APT with file archives under /srv/tabor-archive,
/srv/tabor-cumulative/current and desktop/runtime overlays.
Kernel running at inspection: e2e-022. Boot script already selects
e2e-023 with e2e-022 load fallback; 023 kernel, DTB and modules exist.
No reboot performed during this inspection.

## User priority update 2026-11-27

Park Firefox remediation: Basilisk is the current browser. Prioritize useful
apps from existing X5000 repo analogues and measured Basilisk performance.
Do not resume Firefox builds or expand browser dependencies without a new
user request. Preserve its failed receipts and existing fixes.
