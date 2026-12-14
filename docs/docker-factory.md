# Docker factory: current entry point

The Forge checkout provides a persistent workspace and a disposable Debian
Trixie intake container. On a Docker host with the Compose plugin (including
Docker Desktop), edit [factory/targets.txt](../factory/targets.txt), then run:

```sh
./scripts/factory.sh build
./scripts/factory.sh up
```

The default wave includes GStreamer, Geany, Pluma, Mesa demos and Chromium.
The command downloads source packages from the frozen Debian snapshot, asks
APT to simulate cross build dependencies for each source, and continues after
individual failures. `work/factory/cache/sources/` holds downloads;
`work/factory/runs/<timestamp>/` contains a receipt, per-source logs and APT
JSON reports. A nonzero exit or `completed-with-fallout` means at least one
source or dependency check failed. Intake does not compile packages.

An optional attempt to install the build dependencies in a disposable container
uses the same persistent package cache:

```sh
./scripts/factory.sh install-deps
```

For SPE-aware results, provide directories containing genuine APT indexes and
packages for the target and the reviewed SDK. The directories are mounted
read-only; local `file:` repositories are treated as trusted inputs, so use only
archives you have verified:

```sh
export TABOR_SPE_REPO=/absolute/path/to/spe-apt-repository
export TABOR_SDK_REPO=/absolute/path/to/sdk-apt-repository
./scripts/factory.sh up
```

Without those repositories the default empty directories allow Debian source
intake, but missing powerpcspe dependencies are expected. The default native
snapshot is `20261102T220000Z`; set `TABOR_DEBIAN_SNAPSHOT` only to a reviewed
snapshot. For a reproducible image, set `TABOR_DEBIAN_IMAGE` to a verified
Debian image digest. `TABOR_WORK_DIR` and `TABOR_TARGETS_FILE` select a different
persistent workspace and target file. The container runs APT as root and may
create root-owned files in the workspace on Linux.

The slim base initially lacks CA certificates. The Dockerfile bootstraps them
over HTTP using Debian's signed snapshot metadata, then switches to HTTPS; it
also selects APT from that snapshot to avoid mixing it with a newer mutable
base image's APT. A pinned, snapshot-compatible base image is preferable for a
release build.

## Reviewed build replay

The existing sbuild replay can consume a separately prepared, hash-verified
GCC14 powerpcspe export containing `manifest.json` and its pinned build root,
qualification and Debian sources:

```sh
export TABOR_EXPORT_DIR=/absolute/path/to/reviewed-export
./scripts/factory.sh replay my-run
```

Results go under `work/factory/replays/my-run/`. The replay validates hashes,
uses sbuild and keeps failures for the remaining sources. This Compose replay
has **not yet been validated end to end**: its unshare build-root backend also
requires compatible host/container user namespace support. A portable reviewed
SDK/build-root export is not yet supplied by the repositories, so a clean clone
alone cannot run it. Normal replays request both architecture-specific and `Architecture: all`
packages. Explicit binary-NMU requests remain architecture-specific and require
matching independently built data outputs before the source is complete.

The intake and replay do not yet automatically schedule dependency producers,
retry after package changes, or publish cumulative APT checkpoints. Those are
still needed to match the full R730 workflow. In particular, an APT simulation
is not evidence that a target package compiled or runs on an A1222. E-Jamz is
not a Debian archive source and requires the separately packaged source intake.

## Probe an audited patched request

After the updated toolchain audit produces `build-requests.json`, supply the
entire audit directory and the corresponding package repositories:

```sh
export TABOR_AUDIT_DIR=/absolute/path/to/audit
./scripts/factory.sh build
./scripts/factory.sh reviewed-probe
```

This mode checks the audit receipt and request hashes, then asks APT about the
recorded patched DSC metadata with its actual profiles and binary mode. It
writes the probe receipts under the persistent run directory. It does not
reselect an unpatched source from the archive. A representative invocation of
the reviewed-request probe passed in a Docker container on the R730; the updated
Compose path has not been tested there because that host lacks Compose.
