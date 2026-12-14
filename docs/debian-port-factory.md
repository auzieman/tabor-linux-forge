# Debian port factory

Tabor's factory builds the selected frozen Trixie sources for powerpcspe with
GCC14, publishes verified Debian packages, and assembles a normally configured
Debian installation. Keep Debian filesystem paths, package splits, maintainer
scripts, triggers, dependency relations and service setup. The architecture
patches belong in the authoritative toolchain repository.

AUZiX supplied useful workflow ideas: explicit source inputs, persistent caches,
input-based artifact reuse, bounded jobs and retained stage results. Its APK
backend, alternate filesystem layout, path rewriting and lifecycle translation
are not part of this factory. No AUZiX code or private machine configuration was
copied into Tabor by this review.

The [workstation targets](workstation-targets.md) retain the selected desktop,
application, browser and office goals through each factory round.

## Existing implementation owners

Forge owns the distribution package inventory, factory operation, checkpoints
and APT repository. The existing R730 scripts currently live in the toolchain
working tree and remain the running implementation while that ownership is
consolidated. The toolchain project owns compiler, runtime and platform fixes;
consume pinned exports from it rather than creating a second compiler fork.

| Operation | Existing owner |
| --- | --- |
| Frozen sources and supported package exceptions | Source locks, `profiles/images/debian-package-builder.json`, `profiles/port-package-overrides.json` |
| GCC14 qualification and clean build roots | `profiles/compiler-policy.json`, pinned SDK/root receipts |
| Selected source manifest | `profiles/sbuild/demo-preflight-complete-20261119.json` |
| Input checks and immutable job submission | `scripts/submit-port-build.py`, `scripts/patch_series_preflight.py` |
| Dependency readiness, profiles and coinstallation | Debian dose via `scripts/audit-sbuild-dependencies.py` |
| Package dependency installation and build | Debian sbuild/apt/dpkg-buildpackage via `scripts/run-sbuild-package.py` |
| Bounded ready-job dispatch and retained failures | `scripts/run-ready-sbuild-batch.py`, `scripts/bounded_build_dispatch.py` |
| Exact compiler-qualified artifact reuse and stage continuation | `scripts/run-port-build.py` |
| Base-image package seeds and acceptance | `profiles/debian-base-image.json`, [base image contract](debian-base-image.md) |

## Checkpoint repository

Each factory checkpoint should add successful, eligible package outputs to a
persistent APT repository, retaining previous packages and the receipt, source
and compiler provenance for each binary. Index all package splits, including
`Architecture: all` outputs when actually built. Failed, bootstrap-only or
uninspected artifacts remain in the fallout rather than the distribution
repository. Debian APT owns dependency selection; an indexed package is not a
claim that its dependency closure installs or that hardware validation passed.

The existing `build-private-apt-archive.py` on the R730 already creates signed
APT snapshots from explicit receipt-pinned artifacts. It is not yet connected
to automatic factory checkpoints or a live board-accessible endpoint. The
A1222 currently uses a signed local archive and separate local overlays, so
new R730 artifacts do not appear after `apt update` without a transfer and
index update. Connect the factory's successful receipts to a cumulative signed
checkpoint and deliver it over a board-reachable path; then validate `apt update`,
`apt search` and an installation simulation on the A1222 before calling the
workflow operational. Preserve the board's existing archive during migration.

## Continuous operation

1. Validate source/patch pins and qualified GCC14 inputs before dispatch.
2. Let Debian determine which selected source dependency sets are installable.
   Start up to four independent ready jobs, each with four CPUs/6GiB on the
   build server. Refill idle slots from that ready set. Record queued and
   running states separately.
3. Retain inspected successful artifacts and hashes. Reuse matching accepted
   outputs; preserve source and download caches between disposable roots.
4. Continue independent packages after source failures. Stop new dispatches
   after a shared setup failure; allow active workers to finish and retain logs.
   Retry deterministic failures after relevant inputs change, not under a new
   run name alone.
5. Recompute readiness with Debian after the current ready set completes.
   Use source-supported bootstrap profiles for demonstrated cycles, then build
   the required full packages. Handle Multi-Arch version conflicts through
   reviewed genuine Debian binary rebuilds, never rewritten package metadata.
6. Assemble the selected runtime closure using apt/dpkg and normal package
   configuration. Validate console, apt and SSH before installing X11/E.

The worker-refill change passes focused scheduler tests; its first real queued
submission is `port-gcc14-workstation-blockers-20261113-004`. Existing submission003
is immutable. OpenSSL full-package qualification for SDK SPE5 has passed. The217-source
workstation factory has restarted; full systemd still needs its actual dependency
producers, and base-image installation has not passed yet. A running
factory and a completed installable distribution are separate milestones.


Completed GCC14 artifacts can be reused across explicitly reviewed,
ABI-compatible compile-error fixes. The toolchain policy names the accepted SDK
receipt hashes; source/profile/patch/binary revision and payload checks still
apply. New compilation uses the latest qualified SDK. A compiler update alone
must not trigger an archive-wide rebuild of unaffected successful packages.

Compiler migration preflight checks SDK policy, native SDK input, foundation
lock and the exact Debian cross-build adapter together. Shared SDK mount setup
uses the same locked exact-mount check for root creation and package workers,
so repeated preparation does not stack bind mounts.

## Validated server patterns retained in Forge

The shared output-accounting, prepared-source verification and reviewed APT
probe helpers are retained in `scripts/`, with hashes in
`exports/demo-app-factory-20261119/shared-helpers.json`. Source reuse verifies
receipt, patch/version, DSC and every source member hash before skipping
preparation. The active server controller and worker consume this helper;
Forge replay does not yet consume prepared-source reuse. This is a partial
workflow import, not a standalone export of the server build environment.

The output checker accepts both raw DSC text and python-debian's parsed
Package-List mappings. A real Avahi source/package check verified 17 outputs
and retained seven profile omissions as completion debt. Compilation succeeded;
the old worker failed during post-build accounting. Retained packages are not
yet admitted or installed. The regression tests cover parsed mappings as well
as missing development and independent outputs.

The maintained server plan includes desktop apps and their selected producers.
The follow-on submission `demo-preflight-complete-20261119-003` waits behind
`demo-preflight-complete-20261119-001`, includes these fixes and verified source
reuse, and retains bounded worker concurrency. No new application installation
or accelerated compositing result is implied.

For the recurring native-interpreter/target-development split, use the
[Python cross-build role preflight](cross-build-roles.md).
