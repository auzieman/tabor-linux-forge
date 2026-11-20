# Cumulative archive selection — 2026-11-20

Goal: one pinned (Trixie snapshot `20261102T220000Z`) cumulative repository with
the newest clean build of each source, replacing per-run copies.

`tools/select-archive-inputs.py` applies the archive builder's own
`check_receipt` (pinned toolchain copy `tabor-role-preflight-20261120-001/project`,
identical to the laptop checkout) and selects the highest version per source.

| Strict selection (`manifest.json`) | |
|---|---|
| Sources admitted | 54 (207 binaries) |
| Rejected: no `package_set.complete` field | 753 receipts |
| Rejected: bootstrap/build-root, staged, not GCC14 | 21, 4, 14 |
| Inputs of the board's `headless-20261115-002` still admitted | 0 of 250 |

The completeness field only exists in receipts written after the 2026-11-19 full
binary set rule. `completeness-recheck.json` evaluates the newest otherwise-clean
build of each remaining source against Debian's `Package-List` with
`scripts/binary_package_completeness.py`, and the compiler with
`matches_qualified_compiler`:

| Newest build of source | GCC14 qualified | Not GCC14 |
|---|---|---|
| Complete per Debian Package-List | 130 | 63 |
| Missing only `Architecture: all` outputs | 95 | 16 |
| Missing only `-udeb` outputs | 62 | 15 |
| Missing other arch-specific outputs | 20 | 8 |
| Source absent from frozen metadata | 7 | |

Admitting the recheck results needs the builder to accept a recorded completeness
proof for receipts that predate the field (receipts stay immutable). `Architecture:
all` gaps fit the builder's existing `frozen-debian-architecture-all` input kind.
Whether `-udeb` outputs are required for the apt repository (they matter for the
netinstall image) is an open policy decision. Non-GCC14 and arch-specific gaps need
rebuilds.
