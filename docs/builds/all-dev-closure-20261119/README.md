# All pinned development dependencies — 2026-11-19

## Archive-wide factory goal

The user's requirement is every applicable Debian development package, not
only the dependencies of the currently requested desktop applications. A
successful source build must retain its development outputs alongside runtime
outputs, including separately built `Architecture: all` outputs where Debian
requires them. Missing producers should be inventoried, queued when their
authenticated source inputs are ready, or recorded with a specific blocker.
Use shared fixes across the queue and package fixes where needed; retry after
relevant inputs change and retain successful artifacts and dependency-ready
checkpoints for the local APT repository.

The current 504-source plan is not archive-wide. A fresh inventory of the
frozen native Debian binary index found 12,621 distinct `-dev` binary names
from 10,952 candidate source producers; 390 of those producers occur in the
current plan and 10,562 do not. These are index candidates, not a claim that
all are applicable to powerpcspe or that the index covers source-only and
other-architecture outputs. The retained R730 catalog is
`work/debian-dev-producer-catalog-20261119.json`; regenerate it using
`scripts/catalog-debian-dev-producers.py`. Index SHA-256 is
`88bb21aab3eb8656c2255bdcbe9bd767c1fe939015760969f0d0610cb2edc597`
and the compared plan SHA-256 is
`43c114b799551aa5e0875b1f085efa87d158c10df51f02beadc3c70c3c71d5de`.
Authenticated Sources intake, architecture/profile checks, automated retry
and local APT checkpoint integration remain necessary before this goal is met.

The user selected a broad factory pass for **all development dependencies**, not
another single missing `-dev` package. The toolchain builder currently has 506
source candidates with exact source locks. The reviewed broad plan selects 500
of them, caps compilation at two workers and two jobs per source, reuses
qualified accepted receipts, and asks Debian dose to identify each ready wave.
The [manifest](manifest.json) records every selected source version, DSC SHA-256,
source-lock path and lock SHA-256. The exact toolchain plan is
`profiles/sbuild/all-pinned-dev-closure-20261119.json` (SHA-256
`0d5ec1e78e4a145755b6e71ae123b33c6e899a2a8efe7488a99ec88705c8c02d`).
This is the **pinned inventory**, not a claim that Debian's entire Trixie
`-dev` universe is already pinned or built.

The pinned source metadata names 746 distinct `-dev` binary candidates from
386 of the 500 selected sources. The [candidate map](dev-candidates.json)
records the source-to-binary relationship and the exact `Sources` SHA-256.
Its `Binary` fields include outputs that may be restricted by architecture or
build profile; only a matching built package receipt can satisfy a build.

Six catalog sources remain excluded by the toolchain scope policy: `apache2`,
`apr`, `gem2deb`, `ruby3.3`, `sphinx` and `systemtap`. The manifest preserves
their individual reasons. Source intake is still required for observed gaps
outside the 506-source inventory, including `libdecor-0`, `gspell` and `gegl`.
The metadata audit must report further missing producers and architecture-only
outputs; a successful cross build does not prove that an accompanying
`Architecture: all` data or development package exists.

The first broad controller was submitted as
`all-pinned-dev-closure-20261119-001`, behind the active three-source
`fftw3`/`avahi`/`tiff` producer run. It was **stopped while waiting**, before
source preparation or package dispatch, because a known shared sbuild resolver
failure would misclassify many consumers. Its receipt may retain
`waiting-for-prior-run`, but the systemd unit is inactive. The qualified
`tabor-spe-toolchain:amd64 (= 14.2.0+spe5)` payload is present on the R730 and
mounted read-only into build roots; it is absent from the sbuild package
resolver's universe. In the GStreamer core receipt, `dh-sequence-gir` reaches
target `gobject-introspection`, then `binutils-powerpc-linux-gnuspe`, whose
exact SDK package dependency is unsatisfied. Repair the SDK's Debian package
visibility without inventing a false provider, then run a representative
normal sbuild and resume the broad plan. Do not treat an unchanged GStreamer
retry as useful evidence.

The separate `all-pinned-dev-audit-20261119-001` completed as a metadata-only
R730 audit of all 500 selected sources. It uses the frozen signed native index
and verified SPE package receipts; it performed no compilation or target
installation. Dose reported 359 source requests ready and 136 broken; five
selected sources did not appear in the cross-build report and require an
architecture/build-profile check. The [direct gap file](direct-dev-gap-candidates.json)
lists 1,023 missing `-dev` alternative groups across the source metadata.
These groups contain 451 distinct `-dev` names; 148 map to a pinned producer
in this inventory and 303 do not. The [gap summary](gap-summary.json) ranks
them by affected consumer count. These are candidate gaps, not 1,023 independent
blockers: alternatives, architecture restrictions and build profiles need
Debian dose review. Also, dose readiness does not catch the known SDK-index
failure inside sbuild. Review these before dispatching the broad build.

A preflight of the staged R730 source cache found all 1,615 files for the 500
selected sources present with their pinned sizes. The normal source-preparation
step still must verify their SHA-256 hashes before any build.

The bounded `fftw3`/`avahi`/`tiff` producer pass finished without a new
package: `fftw3` needs target `gfortran`; `tiff` needs `libjbig-dev`; `avahi`
hit the shared SDK resolver failure during sbuild dependency installation.
The SDK is installed in the frozen root's dpkg database, and the exact SDK
package is in the frozen repository used to create that root. The toolchain
worker now verifies the package and index hashes and mounts that repository
for sbuild APT resolution. A single GStreamer core pass
(`apps-factory-gstreamer-sdk-index-20261119-001`) is testing this change before
the broad build is released.

The first shared GIR retry built `gsettings-desktop-schemas`; four other
sources progressed past the missing native `g-ir-compiler` but failed later.
Three attempted target introspection helpers under QEMU and received SIGILL;
`at-spi2-core` could not find `GLib-2.0.gir`. A three-source retry configured
with QEMU's `e500v2` CPU is queued as
`factory-gir-e500-retry-20261119-001`, behind
`factory-desktop-recheck-20261119-002`. This is a test, not yet a proven
solution. The desktop recheck also corrects source-preparation defaults to
include each package's own cache settings. No desktop application is implied
installed by either run.

In the e500 retry, `json-glib` and `libgudev` subsequently built; `libxmlb`
was still running at the check. Sources for `libdecor-0 0.2.2-2`,
`gspell 1.14.0-2`, `gegl 1:0.4.62-2+deb13u2`, and the requested
`pluma 1.26.1-2.1` were cached from frozen authenticated Debian source
metadata and added to the toolchain builder inventory. The source lock is
`profiles/desktop-missing-producers-20261119.lock.json` (SHA-256
`84de0e4982ed35a3da174b3cff2782b261298379850b2b08af154cf453edee44`), and
the staged producer plan is `profiles/sbuild/factory-desktop-producers-20261119.json`
(SHA-256 `68cc43dc058df6f28ca8e3a764e5a6c56c49bf8f5fe03820554ddaf17caf62b4`).
The producer plan was submitted as `factory-desktop-producers-20261119-001`;
the desktop app recheck `factory-desktop-apps-20261119-003` is queued after it.
Source intake does not prove build readiness or package installation. Midori
was not present in the frozen index.

The first Mesa RadeonSI audit exposed a shared pool error: it rejected existing
Mesa outputs solely because the new source version differed, including
`libglx-mesa0` required through the already-built `libva-dev` dependency chain.
The audit now retains prior-version dependency providers only when they have an
accepted GCC14 compiler identity, a matching successful payload-inspection
receipt and no bootstrap-only status. Debian dose/apt retain responsibility for
version and dependency selection. A separate R730 Mesa metadata audit with
that change completed and reported Mesa ready; this is not a package build or
runtime validation. Target cross-build helpers now default to QEMU `e500v2`,
matching the successful GIR retry.

The `all-pinned-factory-reconciled-20261119-001` run selects 504 pinned
sources, including the four new desktop sources, with the shared pool and CPU
changes. `mesa-radeonsi-factory-20261119-003` is queued after it; both retain
two-build-job worker limits. As with other queued successors, the predecessor
wait has a 12-hour timeout. Check their receipts and the app APT repository
before calling a package available to the board.

On the follow-up, the GStreamer sbuild no longer reported the missing SDK
package, but still failed dependency installation; this does not establish a
successful SDK fix or build. The broad plan was then started as
`all-pinned-dev-factory-20261119-002`. Its foundation preflight passed and
source preparation began. The controller skips failed or dependency-blocked
packages and re-audits after completed waves, but currently stops dispatch on
any failure before sbuild starts, even if that failure is source-specific.
Review that behavior and the receipt after the first wave. The plan covers
the pinned catalog, not yet every source in the Debian archive.
