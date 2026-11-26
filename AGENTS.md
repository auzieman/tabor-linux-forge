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
