---
name: tabor-port-pipeline
description: Operate and improve the Tabor Linux Forge Debian Trixie powerpcspe package factory, dependency preparation, complete package checkpoints and A1222 validation. Use the toolchain project for compiler, runtime, kernel and driver fixes.
---
Follow the user's current priority. Do not reset a working desktop to an older
base-image milestone or turn an app request into an infrastructure redesign.
Read AGENTS.md and the relevant current checkpoint; dated prose is historical.
Use live processes, submitted inputs and retained receipts to establish status.

## Factory operating loop

1. Reconcile the active and queued submissions, last completed fallout and
   accepted outputs. Verify whether a reported missing package already exists,
   whether its version/architecture matches, and whether an index or admission
   rule excluded it. Do not rebuild a successful source just to rediscover it.
2. Maintain one current source plan and override registry. Group failures by
   shared producer and stage. Use authenticated frozen Debian metadata to map
   binary requirements to source packages and prepare the selected dependency
   closure, including development packages. New producers join that plan;
   dated snapshots retain history rather than becoming new build engines.
3. Preflight the actual patched DSC, profiles, arch-any/arch-all mode, native
   tools, target libraries, Build-Conflicts and retained package pool together.
   Use the recorded build-request JSON and APT/dose; an upstream source-name
   probe or unpatched metadata does not qualify a changed build request.
   Keep qualified compiler/runtime versions consistent with the snapshot.
4. Add small compile/link checks when an existing compiler/support package's
   functionality is in doubt. APT checks metadata, not compiler capabilities.
   Check generators run on the build host and target libraries retain the SPE
   architecture. Correct shared metadata or producer defects at their source.
5. Dispatch ready producers and independent apps through the existing bounded
   server workflow. Refill available slots, retain failures and caches, and
   recheck consumers after accepted producers change. Fix a demonstrated shared
   blocker before another equivalent wave. Retry-limit changes require a
   reviewed reason; increasing a limit is not itself a fix.
6. Retain and index every applicable binary from each source: runtime, -dev,
   tools, and matching Architecture: all data. Compare Debian's declared binary
   list with actual outputs. Missing outputs mean an incomplete source build.
   A profile/bootstrap/binary-NMU pass must keep an explicit completion debt
   and receive its required full/data pass. Do not disable normal features to
   disguise missing producers or declare a partial package split complete.
7. Checkpoint eligible complete outputs into the existing APT archive workflow.
   Verify dependency installation and target use before claiming apps ready.
   If checkpoint delivery is unfinished, report that fact; a server-side .deb
   is not automatically available to the board's apt.

## Ownership and evidence

Forge owns the distribution workflow, package inventory, packaging and image
assembly. The running worker implementation still has parts in the toolchain
tree; improve the maintained implementation and capture reviewed exports in
Forge rather than inventing a parallel planner. See docs/debian-port-factory.md
and docs/docker-factory.md when changing those interfaces. Compiler/runtime/
kernel/driver development stays authoritative in amigaos-toolchain_patch.

Target: P1022/e500v2 powerpcspe, powerpc-linux-gnuspe, ELF32 big endian, GCC14.
Preserve the qualified SPE/long-double ABI; no AltiVec or classic FPR substitution.
Keep the frozen source, patch, configuration, compiler and artifact hashes.
Use normal Debian paths, sbuild/apt/dpkg and clean disposable roots with
persistent caches. Run heavy work on the build server, not the laptop.

Running submissions are immutable. Verify each correction is in the next
submitted snapshot. Supersede only a confirmed waiting submission, retaining
its record; do not stop useful active jobs to shuffle the queue. Keep existing
qualified artifacts and root/cache machinery unless evidence requires a change.

Status updates name actual accepted outputs, actual build activity, grouped
blockers and the next action. Distinguish source preparation, dependency setup,
compilation, packaging, indexing, installation, QEMU and physical acceptance.
An active service, queued name or readiness result is not compilation progress.

For base/installer work, consult docs/debian-base-image.md and
profiles/debian-netinstall.json. For AlpinE app/art intake, consult
docs/alpine-desktop-port.md; port sources into Debian packages. Install target
roots through apt/dpkg with normal services and maintainer scripts. Preserve
vendor notices and historical evidence. Include .agents skills/prompts in
reviewed exports; exclude credentials, local setup, bulk logs and SDK binaries.
Publication/push requires the user's request.

## Evidence required before another app pass

 before submitting another app wave, retain a machine-readable
review of the whole selected batch's detected dependency gaps using patched
DSCs, Build-Depends-Indep and registry overrides. Map each gap to an existing
artifact/index issue, a queued producer, native-tool correction, or explicit
unresolved intake/architecture blocker; include sources absent from the audit.
Track incomplete binary sets separately. Compare with the preceding review:
name newly accepted complete source sets, remaining gaps and regressions.
A queued run alone does not establish progress. Do not repeat successful
compilation after a post-build accounting failure: verify retained hashes and
payloads, preserve the failed receipt and recover accounting when possible.

## Hardware-aware package qualification

Target performance: treat the board, not the build server, as the runtime budget.
Consult Forge docs/target-performance.md and profiles/target-performance.json.
Review CPU/ISA/endian assumptions, memory use, CPU-heavy thread pools and latency
for requested workloads; preserve normal features and security hardening. Use
qualified compiler defaults, not blanket -O3/fast-math/LTO/native flags. Require
physical before/after evidence for performance claims. Share applicable fixes
across boards, with separate ISA/ABI profiles and hardware qualification.

Recurring Python split: cross-build audit must run `cross_build_roles.py` on
active patched dependencies, including independent outputs. A target
`python3-dev` wrapper also pulls a target interpreter; review native
`python3-dev:native` plus target `libpython3-dev` (and versioned equivalents)
before dispatch. Preserve version constraints and bindings. Resolve the
hash-pinned role hold or record a source-specific justified exception; never
silently disable the binding. See Forge `docs/cross-build-roles.md`.
