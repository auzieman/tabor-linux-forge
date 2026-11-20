# R730 work-tree index — 2026-11-20

Read-only snapshot of `/srv/data1/tabor-build/linux-live-001/work` produced by
`tools/index-work-tree.py` (piped over SSH; nothing written on the server).
No build process was running at observation, after the 06:16 reboot.

| Measure | Count |
|---|---|
| Work directories | 3,603 (164 without a receipt) |
| Source packages named in receipts | 500 |
| With at least one build retaining `.deb` payloads | 476 |
| Without one | 24 (3 of those are probe receipts keyed by `.deb` filename) |
| Attempts superseded by a later accepted build of the same version | 1,212 |
| Receipts claiming in-flight work with nothing running (stale) | 54 |

The work tree holds 876G of the 1.1T used on `/srv/data1`.

## Limits of this index

- "Accepted" means a build-status receipt with retained `.deb` hashes. It does
  not check the AGENTS.md full-binary-set rule (every declared binary, `-dev`
  and matching `Architecture: all`), compiler generation, or target install.
- "Superseded" means an older attempt at the same package/version; it is a
  candidate for archiving after review, not a deletion list.
- Stale receipts were not edited. `configured` is treated as a terminal state
  (amdgpu/GFX experiments), not in-flight.

## Packages without an accepted build

acpi-support, apr, at-spi2-core, chromium, ejamz, harfbuzz, heimdal, lensfun,
libbrotli1, libfakeroot, libimagequant, libnvme, libsndfile, libthai,
libvidstab, libwebm, libxvmc, llvm-toolchain-19, openjdk-21, qrencode,
vulkan-loader. See `work-index.json` → `packages` for attempts and last status.
