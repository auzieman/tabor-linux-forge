# Workstation app build closure — 2026-11-20

`tools/app-closure-audit.py` run on the R730 in a scratch directory (removed
afterwards) against what the A1222 actually uses: the signed snapshot
`headless-20261115-002` plus the board's `tabor-desktop-overlay` and
`tabor-runtime-wave-002`. Debian metadata: snapshot `20261102T220000Z`.
Targets: `profiles/workstation-targets.json` plus chromium and galculator
(`targets.json`).

Result: **750 sources** in the closure; the round cap (120) was reached in a
pure Rust-crate tail, so the full closure is slightly larger. 321 of the 750
are `rust-*` crate sources, pulled by `rustc` (chromium, gcc-14), `rust-rav1e`
(chafa, libgd2) and `rust-cargo-c` (librsvg).

## Shared GTK front (highest app yield)

galculator, geany, mousepad, pcmanfm, ristretto and xdg-desktop-portal-gtk all
need the same set first: harfbuzz, pango1.0, libthai, libdatrie, at-spi2-core,
libepoxy, libcloudproviders, gtk+3.0 (plus xfconf/libxfce4util/libxfce4ui and
startup-notification for the Xfce apps). The board's desktop is EFL; apart
from glib none of these are installed or present among the 2,645 distinct
`.deb` files on the R730, so this front has never been built.

## Existing build outputs

The R730 holds 985,536 `.deb` files but only 2,645 distinct ones (about 2,225
binary names); 1,125 binaries are published to the board. 118 closure sources
already have an accepted build in the work tree (`work-index-20261120`) that is
not in the published archive.

## Heavy tails to treat as separate decisions

| Pulled in by | Source | Via |
|---|---|---|
| chromium | llvm-toolchain-19, rustc, esbuild (Go + nodejs) | toolchain ports |
| evince | texlive-bin | Build-Depends-Indep documentation |
| apr-util | postgresql-17, mariadb | DB driver modules |
| mpi-defaults/mpich | rocm-hipamd, slurm-wlm | fftw3 MPI variants |
| libcanberra → samba | gcc-mingw-w64 | Windows cross tools |
| libjpeg-turbo | openjdk-21 | Java bindings |

## Assumptions

- `crossbuild-essential-powerpcspe` stubbed as the Forge GCC14 SPE SDK.
- Profiles `cross,nocheck`; Build-Depends-Indep included (AGENTS.md rule).
- Debian `Architecture: all` binaries are used unchanged.
- 158 native `Multi-Arch: same` versions were aligned to the board's rebuilt
  versions **for analysis only**. In real builds these are coinstallation
  conflicts that need genuine Debian binary rebuilds (Forge policy).
- 33 sources still report native/host conflicts on build tools (python3, perl,
  gcc, g++, binutils); this is the cross-role class covered by
  `docs/cross-build-roles.md`.
- Sources in the closure are assumed to build with Debian's binary splits.

## Against everything already built (`closure-vs-all-built-*.json`)

Rerun with the 2,065 distinct built powerpcspe `.deb` files on the R730 counted as
available (one copy each, indexed with dpkg-scanpackages), plus Firefox ESR:
**566 sources**: 290 `rust-*` crates (entered only through librsvg, rav1e/libgd2,
jpeg-xl and firefox-esr) and **276 other sources**. Dropping Build-Depends-Indep
gives 576, i.e. no saving. chromium (still in `targets.json`) alone pulls in
llvm-toolchain-19, rustc, gcc-14 and glibc. Heavy chains via optional features:
samba (libcanberra, pipewire, pulseaudio), qtbase via gpgme1.0, webkit2gtk via
libproxy, MPI/ROCm via fftw3/mpich, texlive via sphinx/dvipng.
