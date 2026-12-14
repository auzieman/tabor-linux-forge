# Workstation dependency review

The selected workstation intake is `profiles/workstation-apps.json`, with the
APT source-name list in `factory/workstation-targets.txt`. It covers office,
editors, calculator, browser, music/photos, image/PDF viewing, archives, files,
sound controls and media. The initial November 20 results are retained in
`exports/workstation-review-20261120/apt-intake.json`.

Run the existing factory with that targets file. `--metadata-only` resolves
source URIs and simulates build dependencies without downloading archives;
normal intake still retains downloaded sources. Both use authenticated frozen
Debian indexes. No build or installation is implied by a successful simulation.

## Qualification layers

Source-name intake discovers Debian packaging requirements and missing intake.
It does not qualify our patched requests or the newest retained package pool.
In particular, upstream Chromium currently requests LLVM 22 while the maintained
port recipe selects LLVM 19. E-Jamz uses our existing custom Debian recipe.
The frozen Debian `zed` source is the unrelated OCaml library at
https://github.com/ocaml-community/zed. Do not queue its dependencies as those
of the requested Zed editor.

The Zed editor needs pinned upstream source and a reviewed Debian recipe.
Its [Linux documentation](https://zed.dev/docs/linux) describes source builds
for architectures outside its supplied x86-64/AArch64 binaries and Vulkan GPU
requirements. SPE Rust/code generation, 32-bit/big-endian correctness and physical
Vulkan acceptance remain explicit port gates, not ordinary missing packages.

Use the maintained audit on the actual prepared/patched DSCs, profiles, all
applicable binary modes and overrides against retained verified packages.
Audit independent data builds with native host architecture. The dependency
catalog enumerates every active declared group and maps producer candidates;
its inventory-presence result is not version/coinstallation readiness. Debian
APT/dose remain authoritative. Include role holds, version mismatch candidates,
sources absent from requests, incomplete output sets and previous successful
receipts in the pre-dispatch review.

## Factory readiness

The current engine supports bounded concurrent workers, complete binary output
accounting, retained artifacts and progress-driven dependency retries. That is
not yet a qualified standalone Forge export: worker implementation still partly
lives in the toolchain repository, SDK export is incomplete, and board archive
delivery needs qualification. A ready producer may be dispatched after its actual
request passes; a source-name probe alone must not release an entire app wave.

## November 20 retained results

The full selected plan contains 590 cross requests and 38 independent requests.
The catalogs enumerate 7,378 active dependency groups; 1,564 cross-build groups
have no inventory candidate under their qualifiers. These presence gaps are not
1,564 distinct packages. All selected sources have a recorded request.

The combined solver reports 411 source requests installable and 217 blocked.
Four of those 411 have separate Python-role holds. Installability includes
previously built sources and is not permission to rerun successful compilation.
The solver's reported blocked reasons map to 135 selected producer/index reviews,
77 unresolved producer intake/architecture reviews and five coinstallation
corrections; complete declared groups remain in the catalogs because a solver
explanation need not expose every gap at once.

Seven requested app sources are outside the existing selected plan: Ephoto,
Evince, File Roller, Galculator, Pavucontrol, Thunar and the requested Zed editor.
Their intake is retained; no claim is made that they have joined a qualified build
wave. The 63 complete overnight target source sets are preserved, with no new
completed target compilation during this dependency review. Native Z3 is a
separate complete companion build. See `batch-review.json` for the common-scope
comparison with the preceding audit and hashes of input evidence.
