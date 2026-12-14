# Source checkouts and build workflow

The distribution and the platform toolchain are separate projects. Clone both:

```sh
git clone https://github.com/auzieman/tabor-linux-forge.git
git clone https://github.com/auzieman/amigaos-toolchain_patch.git
```

Forge owns the distribution's package inventory, Debian packaging, build
configuration, checkpoints and image work. `amigaos-toolchain_patch` owns the
GCC/SPE toolchain, runtime, kernel and driver development; its reviewed source
and build exports supply Forge. Read each repository's `README.md` and
`AGENTS.md` before using its development workflow.

A release or reproducible build must record exact commits for **both** trees and
hashes for its source locks, patches, configuration, SDK and outputs. Merely
cloning default branches does not reproduce a build. The older baseline pin in
[trixie-spe-baseline.md](trixie-spe-baseline.md) is historical: it does not
identify the current lab's complete, uncommitted work or an SDK export. The
current lab pipeline includes changes not yet published in either checkout.
Do not substitute a branch name or the commits checked out on one machine for a
qualified release manifest.

## Docker entry point

See [Docker factory](docker-factory.md) for the Compose intake, persistent
workspace, reviewed input mounts and the current build replay limits.

## Current build arrangement

The lab uses a frozen Debian Trixie snapshot, a qualified GCC14 SPE SDK and
Debian source packages. The existing worker implementation is still in the
toolchain working tree: `scripts/submit-port-build.py`,
`scripts/run-port-build.py`, `scripts/run-ready-sbuild-batch.py`,
`scripts/audit-sbuild-dependencies.py` and `scripts/run-sbuild-package.py`.
It uses Debian metadata, dose, sbuild and APT to identify and build eligible
sources. The submitter currently depends on lab-specific remote helpers and
retained build-server inputs; it is not a generic Docker Desktop entry point.
See [Debian port factory](debian-port-factory.md) for ownership and checkpoint
requirements.

Forge contains the Debian container definition in `docker/debian/Dockerfile`,
the side-container build-dependency probe in `scripts/apt-cross-deps-container.sh`,
and `scripts/replay-debian-build.py`. The image defaults to a mutable
`debian:trixie-slim` tag; provide a reviewed digest for a reproducible export.
The Dockerfile, the complete SDK, source locks, package indexes, worker inputs
and receipts still need to be tied together and validated from a clean checkout
before claiming a portable one-command build.

`scripts/report-apt-probe.py` records an APT simulation as JSON: selected binary
versions and architectures, errors, removals and comparisons with exact version
constraints. For example, **inside an environment already configured with the
same indexes and architectures as the intended build**:

```sh
python3 scripts/report-apt-probe.py --target example \
  --constraint 'rustc:amd64=1.85.1+dfsg1-1+deb13u1' \
  --output /results/example-apt.json -- \
  apt-get --simulate --no-install-recommends build-dep example
```

Replace the example and constraint with the selected source and reviewed
policy. The report captures what APT proposes; it does not impose version
constraints, establish package availability for another environment, install
packages, or automatically schedule builds. This script is a reviewed copy of
the lab implementation, SHA-256
`03402900ae56084d29b533e77b8190dd745bacb7b33d9e0edb6a799cb124abca`.

The current build pipeline can retain successful packages and failure receipts,
but automatic cumulative APT checkpoint publication and automatic application
of probe-based version decisions remain unfinished. Keep development packages
and architecture-independent data alongside their matching runtime outputs;
check actual Debian dependencies before calling an app installable. Compilation,
installation and physical GPU acceptance are separate results.
