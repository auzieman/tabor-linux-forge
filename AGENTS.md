# Tabor Linux Forge

Read README.md, docs/trixie-spe-baseline.md and
.agents/skills/tabor-port-pipeline/SKILL.md for distribution work.

This repository consumes reviewed exports from amigaos-toolchain_patch, the
source of truth for compiler/runtime/kernel/driver development. Keep exact
source, patch, configuration and artifact hashes with each export. Do not
silently fork the toolchain or describe an unpinned reference as reproducible.

The distribution target is Trixie powerpcspe using GCC14, not the GCC8 bootstrap.
Preserve historical artifacts and vendor notices. Keep source preparation,
compilation, target execution and physical hardware acceptance distinct.

Use standard Debian package/build mechanisms. Run heavy work on the build
server, not the laptop. Follow the current user priority and keep the selected
factory closure moving; a small regression qualifies a shared fix without
replacing the requested batch with repeated one-package experiments.
Preserve caches and completed artifacts. No automatic publication or push.

Include .agents/skills and .agents/prompts in reviewed GitHub exports. Exclude
credentials, machine-local configuration, logs, SDK binaries and private paths.

Dependency output rule (user, 2026-11-19): every dependency source build must
produce and retain every applicable Debian binary, including all development
packages and matching Architecture: all data. Request arch-any and arch-all by
default. Preserve package splits and index all outputs together; do not filter
packages to a runtime allowlist. A build missing declared outputs is incomplete,
even if compilation passed. Bootstrap/profile/arch-only passes require explicit
completion tracking and a later full build; never silently call them complete.

Factory focus: use the maintained plan/registry, group shared blockers, and
check existing artifacts/indexes before rebuilding. Preflight the actual patched
source, profiles, full binary mode and package pool; include override dependencies.
Add compile/link probes for doubtful compiler/runtime capabilities. Preserve
useful active jobs and immutable submissions; verify corrections reach the next
snapshot. Report preparation, compilation, indexing and installed/hardware results
accurately. Do not create a new factory script or dated plan for each retry.

Recurring build failures: search the issue log in
docs/build-requirements-reconciliation.md and the maintained source overrides
before preparing a retry. Update the existing issue with the new evidence.
Carry the verified fix into the maintained patch, package inputs, or preflight
that owns it. Check that the next frozen submission actually includes the fix
and rerun the affected dependency checks with its exact package pool. Record
the receipt and any remaining integration work in the same issue entry.

Progress gate: before submitting another app wave, retain a machine-readable
review of the whole selected batch's detected dependency gaps using patched
DSCs, Build-Depends-Indep and registry overrides. Map each gap to an existing
artifact/index issue, a queued producer, native-tool correction, or explicit
unresolved intake/architecture blocker; include sources absent from the audit.
Track incomplete binary sets separately. Compare with the preceding review:
name newly accepted complete source sets, remaining gaps and regressions.
A queued run alone does not establish progress. Do not repeat successful
compilation after a post-build accounting failure: verify retained hashes and
payloads, preserve the failed receipt and recover accounting when possible.

Target performance: treat the board, not the build server, as the runtime budget.
Consult Forge docs/target-performance.md and profiles/target-performance.json.
Review CPU/ISA/endian assumptions, memory use, CPU-heavy thread pools and latency
for requested workloads; preserve normal features and security hardening. Use
qualified compiler defaults, not blanket -O3/fast-math/LTO/native flags. Require
physical before/after evidence for performance claims. Share applicable fixes
across boards, with separate ISA/ABI profiles and hardware qualification.

PPC reference-first repairs (user, 2026-11-27): for failed application and
library builds, inspect the matching successful PPC32 package and its Debian
source rules, patches and configuration in the R730 X5000/Debian Ports mirror
before inventing a workaround or declaring an architecture limitation. Let the
proven recipe guide the SPE adaptation; compare exact versions and preserve our
qualified ABI and verified graphics fixes. Recover already built dev/data outputs
and indexing errors before recompiling. Mirror binaries are reference evidence,
not assumed SPE-compatible installation candidates. Record concrete differences
and verify the corrected frozen source/build request, not merely queued activity.

# Debian Ports & Cross-Compilation Protocol (MANDATORY)

For Debian package or source work, complete the discovery below **before editing** `debian/*`, upstream source, patches, build profiles or dependency metadata. Run the commands in the exact selected source tree and actual clean sbuild/chroot environment or against its frozen package indexes, not just the R730 host. Record the commands, source/version, profiles, host/target roles and results. If an environment lacks a required facility, report it accurately and inspect the corresponding qualified build root; do not silently assume it is missing from the factory.

## 1. Discover before changes

Set `TARGET_ARCH` to the requested Debian target (for the A1222, `powerpcspe`); verify it in the selected port and the qualified GCC14 SDK. Do not guess compiler prefixes, multiarch paths, dependency names or architecture compatibility.

```sh
dpkg --print-architecture
dpkg --print-foreign-architectures
apt-cache policy
dpkg-architecture -a"$TARGET_ARCH"
dpkg-architecture -a"$TARGET_ARCH" -qDEB_HOST_GNU_TYPE
dpkg-architecture -a"$TARGET_ARCH" -qDEB_HOST_MULTIARCH
apt-cache policy "crossbuild-essential-$TARGET_ARCH"
apt-get build-dep -s -a "$TARGET_ARCH" .
```

Inspect `debian/control`, the matching `.dsc` `Build-Depends*`/`Package-List`, `debian/rules`, source patches and exact feature flags. Also run `dpkg-checkbuilddeps -a"$TARGET_ARCH" -Pcross,nocheck` in the source tree, noting it checks the **current dpkg database**, not an unmounted cross chroot. Use `-B` for an intentional architecture-only check and document the separate Architecture:all outputs. Check `dpkg-query -W`, `apt-cache policy <package>`, `apt-cache show <package>` and `apt-cache show "<package>:$TARGET_ARCH"` as applicable; inspect `Provides`, versions and Multi-Arch metadata. Consult the qualified local archive, retained receipts and frozen Trixie/debian-ports indexes before claiming a dependency is unbuilt. `apt-cache policy` shows configured sources and priorities; separately verify authenticated `InRelease`/keyring evidence, architecture coverage and the factory's frozen lock.

For application/library failures, compare the matching Uncle Bob Debian 8 source package, installed package records and config/rules, plus the X5000/ports mirror and already-banked fixes. Treat these as evidence and adapt to the qualified target ABI; do not assume an older binary is compatible. Identify the exact requested feature and explain each additional dependency and its host/target role. Run cheap targeted preflights first. Never start producer chains solely on a first unexplained solver result.

## 2. Cross toolchain and dependency resolution

Use Debian's qualified `crossbuild-essential-$TARGET_ARCH` and package-managed clean build roots. The normal commands, **only in the reviewed intended build root after checking simulation and factory/lock policies**, are:

```sh
apt-get install -y "crossbuild-essential-$TARGET_ARCH"
apt-get build-dep -a "$TARGET_ARCH" -y .
# A specific declared or verified target library, when warranted:
apt-get install -y "<package>:$TARGET_ARCH"
apt-file search -a "$TARGET_ARCH" '<missing-file>'
```

`apt-file` requires an available, up-to-date index. `mk-build-deps -a "$TARGET_ARCH" -i -r -t 'apt-get --no-install-recommends -y'` is an alternative **inside the approved build root**, not on the laptop or production board. Do not install blindly, mutate the host's architecture/repositories, or bypass frozen metadata. The R730 can lack foreign-architecture registration outside sbuild; do not add it to the host as a reflex.

Tools that **execute on the build machine** need a valid build-architecture resolution; use `:native` when needed and supported. Target-linked libraries need target-architecture resolution. Check `Multi-Arch: foreign`, `same`, `allowed`, qualifiers and Debian's actual solver before editing: unqualified does not always mean target, and adding `:native` indiscriminately can break valid dependencies. Separate generated host tools from target libraries and verify coinstallation versions.

## 3. Inspect and scope before building

Use `dh_auto_configure --no-act` from the correct prepared source/build context and inspect `debian/rules` plus its conditional profiles to identify the actual commands and selected features. `dpkg-buildpackage -T <target>` **executes** a rules target; this server's `dpkg-buildpackage` does not support `--dry-run`. Do not present an unsupported `--dry-run` command as an inspection. Confirm exact native tools, target `.pc` files, sysroot, source/patch hashes, profiles, package outputs and the resolved configuration before launching compilation.

The standard reviewed cross-build form is:

```sh
DEB_BUILD_OPTIONS=nocheck dpkg-buildpackage -a"$TARGET_ARCH" -Pcross,nocheck -us -uc -b
```

Apply `cross,nocheck` to cross builds unless the user explicitly directs a different qualified test; `DEB_BUILD_OPTIONS=nocheck` also suppresses tests that honor it. Profiles affect only dependencies annotated for them, and test execution under QEMU is a separate explicit acceptance step. Scope the source, features, binary outputs, job resources and target to the request; avoid automatic feature discovery that pulls unrelated dependency chains. Full package completeness requires every applicable architecture-dependent and architecture-independent output; label split/profile builds and any omitted features as debt until reconciled.

## 4. Factory command reference (literal; run these, do not improvise)

Everything runs on `ssh tabor-r730-build`, factory root
`F=/srv/data1/tabor-build/linux-live-001`. Nothing heavy on the laptop.
`TARGET_ARCH=powerpcspe`. The R730 host has no foreign arch registered;
the frozen indexes inside each audit dir (`NativePackages`, `SpePackages`,
`Sources`) are the solver universe. Do not write a replacement solver;
these tools already exist.

**A. What is running, and what died, before you do anything:**

```sh
systemctl list-units --all 'tabor-*' --no-pager          # failed units included
ps aux | grep -E 'sbuild|tetris|dose' | grep -v grep
grep -nE '^Status|ABORT|Received TERM|error:' $F/work/<dir>/sbuild.log | tail
```

A receipt `"status": "sbuild-running"` with no live process is a dead build;
read the log tail. `Received TERM` = someone stopped it; that is not a failure
of the recipe.

**B. Was it already built? (check before calling anything missing):**

```sh
find $F/work /srv/data3/tabor-archive -maxdepth 3 -name '<binpkg>_*_powerpcspe.deb'
ls -d $F/work/*<source>*                                  # every prior attempt
python3 -c 'import json,sys;r=json.load(open(sys.argv[1]));print(r["status"],r.get("build_profiles"))' $F/work/<dir>/receipt.json
```

**C. All gaps at once, not one per round.** dose explains one minimal reason
per source; repeating "audit → one gap → producer → audit" is the loop to avoid.

First answer "what is missing, what is already available" the Debian way, in a
disposable container that sees exactly the board's apt view (minutes, not
rounds). It also captures every available dependency .deb for the build image
(see docs/repository-setup.md):

```sh
# SPE_REPO = the board's real apt view: archive/snapshots/cumulative-* plus the
# runtime-wave-pulse, desktop-overlay and runtime-wave-002 overlays. The SDK repo
# carries only the toolchain package, not tabor-spe-libgcc-s1/libatomic1.
sh scripts/apt-cross-deps-container.sh IMAGE SPE_REPO SDK_REPO CACHE OUT src1 src2 ...
python3 scripts/report-apt-probe.py --target SRC --output OUT/SRC-apt.json -- \
  apt-get --simulate --no-install-recommends -a powerpcspe -P cross,nocheck,nodoc build-dep SRC
# Missing binary -> its Debian source (Source field), probe that source, repeat
# until nothing new: that is the complete build list. Then build in order.
```

Use the dose commands below to explain a specific gap against a frozen audit.
`app-closure-audit.py` is whole-archive planning only; never run it over a
partial pool (it treats every gap as a source to build and explodes into
rustc/gcc/llvm/mingw tails: 241 sources for MATE on 2026-11-29).

```sh
# Direct gaps of a source against an audit's frozen pool (exact factory flags):
cd $F/work/<audit-dir>
dose-builddebcheck --deb-native-arch=amd64 --deb-host-arch=powerpcspe \
  --deb-profiles=cross,nocheck,nodoc --deb-emulate-sbuild --failures --explain \
  NativePackages SpePackages Sources
# Add --deb-drop-b-d-indep ONLY for an intentional arch-only pass.

# Whole transitive layer-by-layer closure (reverse build order), dose-based:
#   scratch dir with published/*Packages + targets.json {"sources":[...]}
#   (layout example: /srv/data1/tabor-build/scratch-closure-workstation-002)
cd <scratch> && python3 <forge>/tools/app-closure-audit.py > closure.json
```

**D. Debian's own answers inside a prepared source tree:**

```sh
dpkg-architecture -apowerpcspe -qDEB_HOST_GNU_TYPE        # powerpc-linux-gnuspe
dpkg-architecture -apowerpcspe -qDEB_HOST_MULTIARCH
dpkg-architecture -apowerpcspe -i'linux-any'; echo $?      # evaluate [arch] qualifiers
dpkg-checkbuilddeps -apowerpcspe -Pcross,nocheck           # -B = arch-only; uses current dpkg DB
grep -nE 'auto_features|-D[a-z0-9_-]+=|ifeq|ifneq|DEB_HOST_ARCH' debian/rules
dh_auto_configure --no-act                                 # NO dpkg-buildpackage --dry-run here
```

**E. Reference recipes, checked before inventing anything:**

```sh
xzcat /srv/data3/x5000-mirror/debian-ports/Packages.xz | grep -A25 '^Package: <bin>$'  # ppc32 BE ports
ls /srv/data3/x5000-mirror/debian-ports/src/                # ports sources (webkit2gtk-2.52.6, efl, librsvg, ...)
ls /srv/data3/x5000-mirror/reference/uncle-bob-src/         # Uncle Bob Debian 8 SPE sources
ls /srv/data3/x5000-mirror/reference/midori/                # Midori 7.0 Debian pkg, v9, port/
# Uncle Bob installed state: loop-mount Tabor_debian_8_powerpcspe_5.img READ-ONLY, then
dpkg --admindir=<mnt>/var/lib/dpkg -s <pkg>; dpkg --admindir=<mnt>/var/lib/dpkg -L <pkg>
grep -n -i '<source>' docs/build-requirements-reconciliation.md docs/port-recipes.md
```

If ports `powerpc` builds a package, it is not an architecture limit. Use its
recipe, not a workaround.

**F. Do not stop a build that resolved.** If the audit passed and sbuild is
installing build-deps, let it reach configure. Debian defaults in `debian/rules`
(for example gst `-Dauto_features=enabled`, which Debian pairs with arch
`-D...=disabled` lines) are the recipe, not scope creep. Read the rules first.
Precedent: `tetris-gst-good-20261128b` (+spe4) resolved all deps and was
killed by hand during dependency install.

**G. When something fails, escalate in this order and no other (user, 2026-11-28):**

1. **X5000 attempted ports first:** `/srv/data3/x5000-mirror/builds/`,
   `/srv/data3/x5000-mirror/reference/` (Uncle Bob sources, Midori,
   TenFourFox), `/srv/data3/x5000-mirror/review/`. Diff their rules/configs and
   patches against ours.
2. **Then the distribution:** Debian ports `powerpc` binaries and sources
   (`/srv/data3/x5000-mirror/debian-ports/`), then the Trixie source's own
   `debian/rules`, profiles and patches.
3. **Then write an explicit configuration:** fixed `-D`/`--enable`/`--disable`
   arguments in `debian/rules` (`override_dh_auto_configure`), a CMake
   initial-cache or Meson options entry carried as a quilt patch. Every option
   is named and justified by the feature list. **No autoconf, no autoreconf,
   no feature auto-discovery** to "see what turns on".

**H. Need before rebuild.** A source is rebuilt only with a written reason:
(a) a named A1222 consumer calls a specific element/library/API (cite the
file:line or CMake/Meson check), and (b) no successful receipt with that
binary set already exists (B). Identical rebuilds of complete sets (libva,
libvpx, dav1d, gstreamer1.0) are waste, not progress.

## Hard prohibitions

1. Never run `./configure`, `cmake`, `meson` or `make` outside `dpkg-buildpackage` / `debian/rules`. The user additionally prohibits running autoconf and prohibits unscoped `make all`; no blanket feature probes or unattended producer intake.
2. Never manually set `CC`, `CXX`, `LD` or `PKG_CONFIG_PATH` except for a documented broken upstream build system in `override_dh_auto_configure`, deriving target values from `dpkg-architecture` (including `DEB_HOST_GNU_TYPE` / `DEB_HOST_MULTIARCH`) and validating host/target roles.
3. Never directly modify upstream source without recording the change as a Debian quilt patch (`quilt new`, `quilt add`, `quilt refresh`, `debian/patches/series`). Preserve immutable source inputs and patch hashes, and reconcile any factory-specific patch mechanism with this rule.

User priorities and explicit session instructions take precedence. Confirm actual configure output, build results, package completeness, QEMU execution and physical A1222/GPU acceptance separately; do not claim that a queued job, source preparation or QEMU run proves runtime performance.
